"""The box panel's alignment from the targets run: two reports in, the numbers out (work-order item B4).

Offline: no device, no camera, no bridge. ``solve`` reads the report of a
``camera_hud --synthetic-targets`` run (the display) and the report of the
``camera_guide --script targets`` run made beside it (the recognition), joins
them on the host monotonic clock, and fits where the panel falls in the
camera's picture. It writes nothing; ``camera_hud --solve-alignment`` prints
what it returns.

The join. The display report's ``segments`` block gives, per shown target,
the bridge's ``presented_ns`` of its first and last update. The recognition
report's per-frame records (``detections``) give ``observed_ns``, the host
monotonic time at which the helper acquired the frame (the frame header's
``monotonic_ns``), and ``target``, the best box of the run's target label
with its ``centre_fraction`` over the whole frame as exported, unturned. The
acquire time is the only per-frame time the report holds; the exposure lies
a few milliseconds before it, well inside the margins. A frame counts for a
target when the target is present in it and its ``observed_ns`` lies in
``[first + settle, last - end]``: ``SETTLE_SECONDS`` for the arm to move to
the new place and steady, ``END_SECONDS`` so that a frame taken as the box
moves on is not counted. Segments of the same target in later cycles pool.

Per target: the frames used, the median of the target's centre turned by
``rotation`` into the upright picture (``boxes.turned``, the mapping's own
convention), and the spread, the median absolute deviation on each axis.

The fit. Per axis, by least squares over the five targets, panel position as
a straight line of upright camera position, ``panel = a + b * upright``.
Where panel fractions 0 and 1 fall is the panel's footprint in the upright
picture; turned back, it is a region of the raw frame for which the
alignment is neutral (``1,1,0,0,0``). For a region ``G`` whose upright
rectangle spans ``[g0, g1]`` on an axis, the alignment that puts each
upright position where the line says is ``scale = b * (g1 - g0)`` and
``offset = a - 0.5 + b * g0 + scale / 2``, turn 0 (``boxes.panel_point``'s
formula solved for its numbers). It is given for the footprint clipped to
the frame and for a region named with ``region``.

Refusals, by name: a target with fewer than ``MIN_FRAMES`` frames, a spread
over ``MAX_SPREAD``, places not evenly spaced (``SPACING_BOUND``) or middle
targets that disagree (``MIDDLE_BOUND``) on an axis, a rotation that looks
a quarter or a half turn off, a degenerate or mirrored fit, a region too
small for ``Region`` and numbers outside ``Alignment``'s limits. Both inputs
are files from a device: their sizes are bounded, they are parsed
defensively (``read_report``), every field read is checked for its type and
range, neither may be a validation run (unless ``accept_validation``), and
their clock anchors must agree (``MAX_ANCHOR_DIFFERENCE_NS``). The camera run
must be ``recognized``; the display run must have ended on its schedule or a
stop, and is solved from its intact segments (``display_segments``). The
solution names both files by SHA-256 and size, and the segments it skipped.

What five matches cannot show. With three places per axis, an end target held
outward looks exactly like a wider footprint: the checks refuse some such
runs, never all (an end held 0.10 of the panel outward passes in about 40 of
100 runs). So the solver does not claim to refuse it. Instead its
``landing_estimate`` gives two estimates, each within the targets' span and at
the panel's edge: ``expected_if_held_well``, a model's 95th percentile when
every target was held within the assumed precision (``EXPECTED_FACTORS``),
and ``worst_if_one_target_held_off``, the worst landing error consistent with
the matches when any one target may have been held off unnoticed by up to
``FREE_TARGET_LIMIT`` and the other four within the precision
(``worst_landing``). Neither gates the solve: ``for_scope_record`` follows
the consistency checks, because the first displayed boxes (L-D4, L-D5) are
the check of an alignment. A worst case larger than the bottle's size on the
panel is said in ``caution``, and ``staging`` puts both in one line.
"""
import hashlib
import json
import math
import os
import stat
import statistics

from ..camera.region import MIN_FRACTION, ROTATIONS, Region
from .boxes import Alignment, turned
from .camera_stage import HOST_CLOCK
from .synthetic_targets import REPORT_KIND as DISPLAY_KIND
from .synthetic_rows import UPDATE_HZ
from .synthetic_targets import TARGET_PARTS, TARGET_SIZE, TARGETS, target_fractions

__all__ = ("END_SECONDS", "MAX_ANCHOR_DIFFERENCE_NS", "MAX_DISPLAY_BYTES", "MAX_RECOGNITION_BYTES", "MAX_SPREAD",
           "MIDDLE_BOUND", "MIN_FRAMES", "REPORT_KIND", "SETTLE_SECONDS", "SLACK", "SPACING_BOUND", "read_report",
           "solve")

REPORT_KIND = "camera_hud_alignment_solution"
RECOGNITION_KIND, TARGETS_SCRIPT = "camera_recognition", "targets"  # ``camera_recognize``'s kind, the guide's script.
SETTLE_SECONDS = 1.5  # From a target's first presentation: about a second to move the arm, half a second to steady.
END_SECONDS = 0.25  # Before its last presentation: a frame taken as the box moves on is not counted.
# At five frames a second a 4 s dwell leaves 2.05 s, ten frames; five is half of that, and enough for a median that
# one stray frame cannot move. The shortest dwell the display takes (3 s) leaves 1.05 s, five frames.
MIN_FRAMES = 5
# The median absolute deviation on each axis, in fractions of the upright picture: a held bottle at arm's length
# moves about a centimetre, under 0.01 of a picture over 60 degrees wide; 0.05 is a bottle not held still or two
# places mixed.
MAX_SPREAD = 0.05
MIN_UPRIGHT_SPAN = 0.02  # The targets' upright positions on an axis spread less than this: the fit is degenerate.
# The slack, per axis in panel fractions: how far the bottle's centre is from the target's when the wearer has done
# what the notice asks. The target is the bottle's own size at the holding distance and the wearer moves the bottle
# nearer or farther until it just fills the box from top to bottom, so the slack is not geometry but how well a person
# can fit an object to a box: 0.03 of the panel on each axis, uniform. An assumption, to be checked against the first
# device run's spreads and residuals.
SLACK = (0.03, 0.03)
# What five matches can show (residuals cannot: with three places per axis the two end targets carry leverage 0.7,
# so the line follows an end held off and its residual stays small). On each axis the three places (the low end, the
# mean of the three targets that share the middle coordinate, the high end) must be evenly spaced, and the three
# middle targets must agree with each other; both are measured in panel fractions, the camera's scale taken from
# the two ends ((high - low) / 0.5).
# Evenly spaced: the middle's offset from the ends' midpoint is mean(h_mid) - (h_low + h_high) / 2 for holding
# offsets h. Each h uniform within +-slack has variance slack**2 / 3, so the offset's is slack**2 * (1/9 + 1/6) =
# 5 slack**2 / 18, a standard deviation of 0.527 slack, plus the medians' noise; its 99th percentile, two-sided, is
# about 1.32 slack (simulated). The bound is 1.32 slack on both axes, 0.0396. It refuses an end held 0.10 of the panel
# off outward only about half the time (54 to 61 in 100 in the seeded table): five matches cannot tell that from a
# wider footprint, which is why the worst-case landing estimate exists.
SPACING_BOUND = tuple(round(1.32 * slack, 4) for slack in SLACK)
# The middle agree: three offsets within +-slack differ by at most 2 slack; the ends' scale (itself off by up to
# 2 slack in 0.5) and the medians' noise widen that to about 2.5 slack: 0.075. A middle target held 0.10 off is
# refused in about 96 runs in 100 (the seeded table), not always.
MIDDLE_BOUND = tuple(round(2.5 * slack, 4) for slack in SLACK)
# A rotation a quarter turn off is called so only when the direct lines fit worse than this (root mean square, in
# panel fractions): far beyond any honest holding.
ROTATION_MIN_DIRECT_RMS = 0.05
# A display run that ended on its schedule or on a stop; ``cancelled`` and ``error`` stay refused
# (``display_segments`` says why).
USABLE_DISPLAY_STATUSES = ("completed", "stopped")
MAX_SEGMENT_UPDATES = 50  # Ten seconds at 5 Hz, the longest dwell.
# How far the one target five matches cannot check may have been held off: the target's width plus the assumed
# precision, 7/64 + 0.03 = 0.139. Further off than its own width, a bottle visibly misses its box (on y it sticks out
# by more than a third of its height), so a wearer who does what the notice asks does not hold it there.
FREE_TARGET_LIMIT = TARGET_SIZE[0] / TARGET_PARTS + SLACK[0]
# The bottle's size on the panel at the holding distance: a box the object's own size overlaps the object while its
# centre is less than that away. 0.0994 on x (0.07 * 0.75 / (0.587 * 0.9)) and 0.3125 on y (it fills the target's
# height). A worst case larger than this on an axis is said as a caution in the solution; it refuses nothing.
BOTTLE_ON_PANEL = (round(0.07 * 0.75 / (0.22 * 0.75 / (0.9 * TARGET_SIZE[1] / TARGET_PARTS)) / 0.9, 4),
                   TARGET_SIZE[1] / TARGET_PARTS)
PANEL_WIDTH_CM = 90.0  # The panel's plane is 0.9 m wide (and as tall) at 0.75 m: a panel fraction times this.
# The expected landing error under honest holding, as a model's 95th percentile. The line's error at panel place P is
# e0 + e1 (P - 0.5), e0 and e1 independent with standard deviations sigma / sqrt(5) and sigma / sqrt(0.125) for the
# places 0.25, 0.5 x 3, 0.75 (sigma one target's error: its holding, uniform within the precision, slack**2 / 3, and
# its median's own noise). The worst over P = 0.5 +- d is |e0| + d |e1|; its 95th percentile under the normal model
# is 1.86 sigma for the targets' span (d = 0.25) and 3.19 sigma for the whole panel (d = 0.5) (1.72 and 3.02 for
# uniform holding without noise, so the normal model is the more cautious).
EXPECTED_FACTORS = {"span": 1.86, "edge": 3.19}
# The two reports' clock anchors (each a monotonic time and the wall-clock time read with it): their offsets differ
# by the realtime clock's corrections between the runs, milliseconds within one sitting, and by the time between the
# boots across a reboot, which is far more than this.
MAX_ANCHOR_DIFFERENCE_NS = 2_000_000_000
# With the rotation a quarter turn off, panel x follows upright y and panel y upright x: refused as such when the
# crossed lines fit at least this many times better than the direct ones (and the direct ones fit badly).
ROTATION_EVIDENCE = 2.0
MAX_DISPLAY_BYTES = 1 << 20  # The display report is at most 86,016 bytes (``camera_hud.MAX_REPORT_BYTES``).
MAX_RECOGNITION_BYTES = 16 << 20  # 300 frames with their detections and the run's summaries.
MAX_FRAMES = 4096  # Per-frame records read; ``camera_recognize`` writes at most 300.
MAX_SEGMENTS = 256
TOLERANCE = 1e-9


class SolveRefused(Exception):
    """An input the solver cannot use: its reason is a name."""


def read_report(path, max_bytes):
    """A report file as ``(dict, {"sha256", "bytes"})``, or ``SolveRefused``: not a regular file, larger than
    ``max_bytes``, not strict JSON (no NaN or infinity, no duplicate keys), or nested too deeply."""
    def pairs(items):
        keys = [key for key, _ in items]
        if len(set(keys)) != len(keys):
            raise ValueError("duplicate key")
        return dict(items)
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        raise SolveRefused("unreadable") from None
    try:
        with os.fdopen(descriptor, "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise SolveRefused("not_a_file")
            data = source.read(max_bytes + 1)
    except OSError:
        raise SolveRefused("unreadable") from None
    if len(data) > max_bytes:
        raise SolveRefused("too_large")
    try:
        report = json.loads(data.decode("utf-8"), object_pairs_hook=pairs,
                            parse_constant=lambda name: (_ for _ in ()).throw(ValueError(name)))
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise SolveRefused("not_json") from None
    if type(report) is not dict:
        raise SolveRefused("not_an_object")
    return report, {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def _ns(value):
    """A host monotonic time in nanoseconds: a plain non-negative ``int`` below 2**63, else ``None``."""
    return value if type(value) is int and 0 <= value < 1 << 63 else None


def _fraction(value):
    return float(value) if type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 1 else None


def _anchor(anchor):
    """``utc_ns - monotonic_ns`` of an anchor ``{monotonic_ns, utc_ns}`` read at one moment, or ``None``."""
    if type(anchor) is not dict:
        return None
    monotonic, utc = _ns(anchor.get("monotonic_ns")), _ns(anchor.get("utc_ns"))
    return None if monotonic is None or utc is None else utc - monotonic


def display_segments(report, *, accept_validation=False):
    """``(segments, facts)`` from a display report, or ``SolveRefused``.

    ``segments`` is ``[(target, first_ns, last_ns)]`` of the intact ones, in
    time order; ``facts`` holds ``validation_only``, the clock offset of the
    report's anchor, the segments skipped and why, and notes on what the run
    lacked. Only ``null`` means never presented: any other time that is not a
    plain monotonic ``int`` is refused, as is a segment whose target is not the
    plan's for its index (the targets in order, round again), one that begins
    no later than the one before it, and a box that is not the solver's own box
    for its target. A segment that begins inside the previous one's span (a
    late last presentation) is skipped (``overlaps_previous``).

    The solver asks only for what it uses (``segment_intact``). A run that
    ended on its schedule (``completed``) or on a stop (``stopped``) is solved
    from its intact segments whether or not it is ``complete``: a replaced or
    refused update elsewhere, a stop not within its expiry bound or a
    segment cut short costs only the segments it touched, and the solution
    names them. A ``cancelled`` or ``error`` run stays refused: it ended on a
    signal or a failure whose cause the report does not give (a passthrough
    change, a green input, the wearer asking to stop, the bridge failing),
    and the wearer may have stopped holding before the last segment's times.
    """
    if report.get("report_kind") != DISPLAY_KIND:
        raise SolveRefused("display_report_kind_invalid")
    validation = report.get("validation_only")
    if type(validation) is not bool:
        raise SolveRefused("display_report_validation_only_invalid")
    if validation and not accept_validation:
        raise SolveRefused("display_report_validation_only")
    if report.get("status") not in USABLE_DISPLAY_STATUSES:
        raise SolveRefused("display_report_status_not_usable")
    notes = []
    if report.get("complete") is not True:
        notes.append("display_not_complete")
    stops = report.get("stops")
    if type(stops) is dict and stops.get("within_bound") is False:
        notes.append("stops_not_within_bound")
    if report.get("status") == "stopped":
        notes.append("display_stopped_early")
    block = report.get("segments")
    if type(block) is not dict or block.get("timebase") != HOST_CLOCK or type(block.get("events")) is not list:
        raise SolveRefused("display_report_segments_invalid")
    if len(block["events"]) > MAX_SEGMENTS:
        raise SolveRefused("display_report_too_many_segments")
    offset = _anchor(block.get("anchor"))
    if offset is None:
        raise SolveRefused("display_report_anchor_invalid")
    names, segments, skipped, last_seen, last_first, last_index = [name for name, _ in TARGETS], [], [], None, None, 0
    for event in block["events"]:
        if type(event) is not dict or type(event.get("target")) is not str or event["target"] not in names:
            raise SolveRefused("display_report_segment_invalid")
        index = event.get("index")
        if type(index) is not int or not 1 <= index <= MAX_SEGMENTS:
            raise SolveRefused("display_report_segment_invalid")
        if index <= last_index:
            raise SolveRefused("display_report_segments_out_of_order")
        last_index = index
        if event["target"] != names[(index - 1) % len(names)]:
            raise SolveRefused("display_report_segment_not_the_plan")  # The plan cycles the targets in order.
        counts = [event.get(key) for key in ("planned_updates", "updates", "presented")]
        if (any(type(count) is not int for count in counts) or not 1 <= counts[0] <= MAX_SEGMENT_UPDATES
                or not 0 <= counts[2] <= counts[1] <= counts[0]):
            raise SolveRefused("display_report_segment_invalid")
        name, box = event["target"], event.get("box_fraction")
        own = target_fractions(name)
        if (type(box) is not dict or set(box) != {"x0", "y0", "x1", "y1"} or
                any(_fraction(box[key]) is None or abs(box[key] - own[key]) > TOLERANCE for key in own)):
            raise SolveRefused("display_report_segment_box_not_the_targets")
        first, last = event.get("first_presented_ns"), event.get("last_presented_ns")
        if first is None and last is None:
            continue  # Never presented: nothing to join.
        if _ns(first) is None or _ns(last) is None or last < first:
            raise SolveRefused("display_report_segment_time_invalid")
        if last_first is not None and first <= last_first:
            raise SolveRefused("display_report_segments_out_of_order")  # Begins no later than the one before.
        overlaps = last_seen is not None and first <= last_seen
        last_first, last_seen = first, max(last, last_seen or 0)
        # A segment that begins inside the previous one's span (a late last presentation) is skipped, not the solve.
        reason = "overlaps_previous" if overlaps else segment_intact(counts[0], counts[2], last - first)
        if reason is not None:
            skipped.append({"index": index, "target": name, "reason": reason})
            continue
        segments.append((name, first, last))
    return segments, {"validation_only": validation, "clock_offset_ns": offset, "skipped": skipped[:MAX_SEGMENTS],
                      "notes": notes}


def segment_intact(planned, presented, span_ns):
    """Why a segment cannot place frames, or ``None`` when it can.

    The join needs the segment's presented span to stand for the time its target was shown. That holds when at
    most one of its planned updates was not presented (one missing update at either end shortens the span by
    one period, 0.2 s, of the 1.75 s of margins; one missing within it changes nothing) and the span between the
    first and last presentation is the planned cadence's: from (planned - 2) periods less 50 ms to
    (planned - 1) periods plus 250 ms (a late presentation, never a stall). Otherwise the segment is skipped:
    ``updates_missing`` (more than one missing, a segment cut short included) or ``span_off_cadence``.
    """
    period_ns = 1_000_000_000 // UPDATE_HZ
    if presented < planned - 1:
        return "updates_missing"
    if not (planned - 2) * period_ns - 50_000_000 <= span_ns <= (planned - 1) * period_ns + 250_000_000:
        return "span_off_cadence"
    return None


def recognition_frames(report, *, accept_validation=False):
    """``(frames, facts)``: ``[(observed_ns, (x, y))]`` of the frames in which the target is present, and the
    report's ``validation_only`` and clock offset; or ``SolveRefused``."""
    if report.get("report_kind") != RECOGNITION_KIND:
        raise SolveRefused("recognition_report_kind_invalid")
    guide = report.get("guide")
    if type(guide) is not dict or type(guide.get("script")) is not str or guide["script"] != TARGETS_SCRIPT:
        raise SolveRefused("recognition_report_not_targets")
    validation = guide.get("validation_only")
    if type(validation) is not bool:
        raise SolveRefused("recognition_report_validation_only_invalid")
    if validation and not accept_validation:
        raise SolveRefused("recognition_report_validation_only")
    if report.get("status") != "recognized":
        raise SolveRefused("recognition_report_not_recognized")
    timebase = report.get("timebase")
    offset = _anchor(timebase.get("anchor")) if type(timebase) is dict else None
    if offset is None:
        raise SolveRefused("recognition_report_anchor_invalid")
    records = report.get("detections")
    if type(records) is not list or len(records) > MAX_FRAMES:
        raise SolveRefused("recognition_report_frames_invalid")
    frames = []
    for record in records:
        target = record.get("target") if type(record) is dict else None
        observed = _ns(record.get("observed_ns")) if type(record) is dict else None
        if type(target) is not dict or observed is None or type(target.get("present")) is not bool:
            raise SolveRefused("recognition_report_frame_invalid")
        if not target["present"]:
            continue
        centre = target.get("centre_fraction")
        point = [_fraction(value) for value in centre] if type(centre) is list and len(centre) == 2 else [None]
        if None in point:
            raise SolveRefused("recognition_report_frame_invalid")
        frames.append((observed, tuple(point)))
    return frames, {"validation_only": validation, "clock_offset_ns": offset}


def _rms(points):
    """The root mean square residual of the least squares line through ``points`` (about the mean when flat)."""
    xs, ys = [x for x, _ in points], [y for _, y in points]
    mean_x, mean_y = statistics.fmean(xs), statistics.fmean(ys)
    variance = sum((x - mean_x) ** 2 for x in xs)
    slope = 0.0 if variance <= 0 else sum((x - mean_x) * (y - mean_y) for x, y in points) / variance
    return math.sqrt(statistics.fmean((y - mean_y - slope * (x - mean_x)) ** 2 for x, y in points))


def _line(points):
    """Least squares ``(a, b)`` of ``y = a + b * x`` over ``points``, and the spread of the ``x``."""
    xs, ys = [x for x, _ in points], [y for _, y in points]
    mean_x, mean_y = statistics.fmean(xs), statistics.fmean(ys)
    variance = sum((x - mean_x) ** 2 for x in xs)
    span = max(xs) - min(xs)
    if variance <= 0 or span < MIN_UPRIGHT_SPAN:
        return None, span
    slope = sum((x - mean_x) * (y - mean_y) for x, y in points) / variance
    return (mean_y - slope * mean_x, slope), span


def upright_rectangle(region, rotation):
    """The raw region ``(x0, y0, x1, y1)`` as a rectangle of the upright picture turned by ``rotation``."""
    corners = [turned(region[0], region[1], rotation), turned(region[2], region[3], rotation)]
    return (min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners),
            max(c[1] for c in corners))


def raw_region(upright, rotation):
    """The upright rectangle ``(a0, b0, a1, b1)`` turned back into the raw frame."""
    back = (360 - rotation) % 360
    corners = [turned(upright[0], upright[1], back), turned(upright[2], upright[3], back)]
    return (min(c[0] for c in corners), min(c[1] for c in corners), max(c[0] for c in corners),
            max(c[1] for c in corners))


def region_text(region):
    return ",".join(f"{value:.6f}" for value in region)


def alignment_for(region, rotation, fit):
    """The ``Alignment`` numbers for ``region`` (raw fractions) under ``fit``; ``(text, numbers, refusal)``."""
    if min(region[2] - region[0], region[3] - region[1]) < MIN_FRACTION - TOLERANCE:
        return None, None, "region_too_small"
    upright = upright_rectangle(region, rotation)
    numbers = {}
    for axis, low, high in (("x", upright[0], upright[2]), ("y", upright[1], upright[3])):
        a, b = fit[axis]
        scale = b * (high - low)
        numbers[f"scale_{axis}"], numbers[f"offset_{axis}"] = scale, a - 0.5 + b * low + scale / 2
    ordered = [numbers["scale_x"], numbers["scale_y"], numbers["offset_x"], numbers["offset_y"]]
    text = ",".join(f"{value:.6f}" for value in ordered) + ",0"
    try:
        Alignment(*(float(part) for part in text.split(",")[:4]), 0)
    except ValueError:
        refusal = "alignment_outside_limits"
    else:
        refusal = None
    return text, {name: round(value, 6) for name, value in numbers.items()}, refusal


def _vertices(constraints):
    """The vertices of ``{(c, k): k > 0, l <= g(c, k) <= h}`` for ``constraints`` ``[(P, u, s)]``, where each says
    ``u - c - k P`` lies in ``[-s k, s k]``: the corners of the camera mappings ``u = c + k (P + h)``, ``|h| <= s``."""
    lines = []
    for p, u, width in constraints:
        lines += [(1.0, p + width, u), (1.0, p - width, u)]  # c + (P + s) k = u and c + (P - s) k = u.
    found = []
    for first in range(len(lines)):
        for second in range(first + 1, len(lines)):
            (a1, b1, r1), (a2, b2, r2) = lines[first], lines[second]
            determinant = a1 * b2 - a2 * b1
            if abs(determinant) < 1e-12:
                continue
            c, k = (r1 * b2 - r2 * b1) / determinant, (a1 * r2 - a2 * r1) / determinant
            if k > 0 and all(-width * k - 1e-9 <= u - c - k * p <= width * k + 1e-9 for p, u, width in constraints):
                found.append((c, k))
    return found


def worst_landing(points, fit):
    """The worst landing error on one axis, in panel fractions, that these matches allow; ``{"span", "edge"}``.

    ``points`` are the five targets' ``(P, u, s, f)``: the panel place, the median upright place, the precision it
    was held to and how far it may have been held off if it is the one let go (each including its median's own
    noise). ``fit`` is the solver's line ``panel = a + b * upright``. A camera mapping ``u = c + k (P + h)`` is
    consistent with the matches when every target but at most one has ``|h| <= s`` and that one ``|h| <= f``: five
    matches cannot tell an end target held outward from a wider footprint, so one target is let go, whichever it
    is. A bottle truly at panel place ``P`` is then drawn at ``a + b (c + k P)``; the error is linear in ``(c, k)``
    and in ``P``, so its worst lies at a corner of the set of consistent mappings and at an end of the panel
    interval asked: the targets' span (0.25 to 0.75) or the whole panel (0 to 1). The bound is rounded up, so the
    reported number is never below the computed one.

    ``unbounded`` when the set has no far corner: if the five intervals ``[P - w, P + w]`` share a point ``t``,
    every mapping with ``c = -k t`` and ``k`` as large as one likes is consistent (the widths have reached the
    places' spacing, ``0.25`` for neighbours), and nothing bounds the error. ``None`` values without it when no
    mapping is consistent: then more than one target was held off.
    """
    a, b = fit
    corners, unbounded = [], False
    for free in range(len(points)):
        constraints = [(place, upright, held_off if index == free else width)
                       for index, (place, upright, width, held_off) in enumerate(points)]
        if max(place - width for place, _, width in constraints) <= min(place + width for place, _, width in constraints):
            unbounded = True
        corners += _vertices(constraints)
    if unbounded or not corners:
        return {"span": None, "edge": None, "unbounded": unbounded}

    def worst(low, high):
        value = max(abs(a + b * (c + k * place) - place) for c, k in corners for place in (low, high))
        return math.ceil(value * 10_000 - 1e-9) / 10_000
    return {"span": worst(0.25, 0.75), "edge": worst(0.0, 1.0), "unbounded": False}


def solve(display, recognition, *, rotation=0, region=None, settle_seconds=SETTLE_SECONDS, end_seconds=END_SECONDS,
          min_frames=MIN_FRAMES, max_spread=MAX_SPREAD, accept_validation=False, inputs=None):
    """The solution as a report (``dict``) from the two parsed reports; never raises for their content.

    ``rotation`` is the quarter turn the camera run that uses the alignment
    will give its region; ``region`` (four raw fractions) is a region for
    which the numbers are wanted besides the footprint's.
    ``accept_validation`` lets reports of validation runs (nothing displayed,
    no camera) be solved, for tests and rehearsals; the solution states
    ``validation_only`` either way. ``inputs`` (``{"display": {"sha256",
    "bytes"}, "recognition": {...}}``) names the files the reports came from.
    """
    if rotation not in ROTATIONS or type(rotation) is not int:
        raise ValueError("a rotation is 0, 90, 180 or 270 degrees")
    if region is not None:
        region = Region(*region, rotation=rotation).fractions
    inputs = {name: dict((inputs or {}).get(name) or {"sha256": None, "bytes": None}, validation_only=None)
              for name in ("display", "recognition")}
    result = {"report_kind": REPORT_KIND, "schema_version": 2, "status": "refused", "refusals": [],
              "rotation": rotation, "region": None if region is None else region_text(region),
              "inputs": inputs, "accept_validation": bool(accept_validation), "clock_offset_difference_ms": None,
              "join": {"timebase": HOST_CLOCK, "display_time": "bridge_presented_ns",
                       "recognition_time": "observed_ns_host_monotonic_at_acquire",
                       "settle_seconds": settle_seconds, "end_seconds": end_seconds, "min_frames": min_frames,
                       "max_spread": max_spread, "spread": "median_absolute_deviation_upright_fraction",
                       "slack": [round(value, 4) for value in SLACK], "spacing_bound": list(SPACING_BOUND),
                       "middle_bound": list(MIDDLE_BOUND),
                       "max_clock_offset_difference_ms": MAX_ANCHOR_DIFFERENCE_NS / 1e6},
              "targets": [], "fit": None, "checks": None, "landing_estimate": None, "footprint": None, "clipped": None,
              "given": None, "for_scope_record": False, "not_for_scope_record": None, "caution": [], "staging": None,
              "segments_skipped": [], "display_notes": []}
    refusals = result["refusals"]
    try:
        segments, shown = display_segments(display, accept_validation=accept_validation)
        inputs["display"]["validation_only"] = shown["validation_only"]
        result["segments_skipped"], result["display_notes"] = shown["skipped"], shown["notes"]
        frames, seen = recognition_frames(recognition, accept_validation=accept_validation)
        inputs["recognition"]["validation_only"] = seen["validation_only"]
    except SolveRefused as refusal:
        refusals.append(str(refusal))
        return result
    difference = abs(shown["clock_offset_ns"] - seen["clock_offset_ns"])
    result["clock_offset_difference_ms"] = round(difference / 1e6, 3)
    if difference > MAX_ANCHOR_DIFFERENCE_NS:
        refusals.append("reports_not_from_one_boot")
        return result
    matches, matches_spread, matches_frames = {}, {}, {}
    for name, centre in TARGETS:
        windows = [(first + int(settle_seconds * 1e9), last - int(end_seconds * 1e9))
                   for target, first, last in segments if target == name]
        used = [turned(*point, rotation) for observed, point in frames
                if any(low <= observed <= high for low, high in windows)]
        entry = {"target": name, "panel_centre": {"x": centre[0], "y": centre[1]}, "segments": len(windows),
                 "frames_used": len(used), "median_upright": None, "spread": None, "residual": None}
        if len(used) < min_frames:
            refusals.append(f"target_{name}_too_few_frames")
        else:
            median = tuple(statistics.median(point[axis] for point in used) for axis in (0, 1))
            spread = tuple(statistics.median(abs(point[axis] - median[axis]) for point in used) for axis in (0, 1))
            entry.update(median_upright={"x": round(median[0], 6), "y": round(median[1], 6)},
                         spread={"x": round(spread[0], 6), "y": round(spread[1], 6)})
            if max(spread) > max_spread:
                refusals.append(f"target_{name}_spread_too_large")
            matches[name] = (centre, median)
            matches_spread[name], matches_frames[name] = spread, len(used)
        result["targets"].append(entry)
    if len(matches) < len(TARGETS):
        return result
    # A rotation a quarter turn off: the crossed lines explain the matches, the direct ones do not.
    direct = max(_rms([(median[index], centre[index]) for centre, median in matches.values()]) for index in (0, 1))
    crossed = max(_rms([(median[1 - index], centre[index]) for centre, median in matches.values()])
                  for index in (0, 1))
    if direct > ROTATION_MIN_DIRECT_RMS and crossed * ROTATION_EVIDENCE < direct:
        refusals.append("rotation_looks_a_quarter_turn_off")
        return result
    fit, spans = {}, {}
    for axis, index in (("x", 0), ("y", 1)):
        line, spans[axis] = _line([(median[index], centre[index]) for centre, median in matches.values()])
        if line is None:
            refusals.append(f"fit_{axis}_degenerate")
        elif line[1] <= 0:
            refusals.append(f"fit_{axis}_mirrored")  # No positive scale and quarter turn can mirror one axis.
        fit[axis] = line
    if refusals == ["fit_x_mirrored", "fit_y_mirrored"]:
        refusals.append("rotation_looks_a_half_turn_off")  # Both axes backwards is a half turn, not a mirror.
    if refusals:
        return result
    result["fit"] = {axis: {"intercept": round(a, 6), "slope": round(b, 6), "upright_span": round(spans[axis], 6)}
                     for axis, (a, b) in fit.items()}
    for entry in result["targets"]:
        centre, median = matches[entry["target"]]
        entry["residual"] = {axis: round(fit[axis][0] + fit[axis][1] * median[index] - centre[index], 6)
                             for axis, index in (("x", 0), ("y", 1))}
    # What the five matches can show, per axis: the places evenly spaced, the middle targets agreeing.
    result["checks"], expected, worst = {}, {}, {}
    for axis, index in (("x", 0), ("y", 1)):
        low = next(name for name, centre in TARGETS if centre[index] == 0.25)
        high = next(name for name, centre in TARGETS if centre[index] == 0.75)
        middle = [matches[name][1][index] for name, centre in TARGETS if centre[index] == 0.5]
        ends = matches[low][1][index], matches[high][1][index]
        scale = (ends[1] - ends[0]) / 0.5  # Upright fraction per panel fraction, from the ends.
        spacing = (statistics.fmean(middle) - (ends[0] + ends[1]) / 2) / scale
        agreement = (max(middle) - min(middle)) / scale
        result["checks"][axis] = {"spacing": round(spacing, 6), "middle_agreement": round(agreement, 6)}
        if abs(spacing) > SPACING_BOUND[index]:
            refusals.append(f"targets_{axis}_not_evenly_spaced")
        if agreement > MIDDLE_BOUND[index]:
            refusals.append(f"middle_targets_{axis}_disagree")
        # Each target's median's own error: 1.25 times the spread (as a deviation, 1.4826 times the median absolute
        # deviation) over the root of its frames, in panel fractions.
        noise = {name: 1.2533 * 1.4826 * matches_spread[name][index] / math.sqrt(matches_frames[name])
                 * fit[axis][1] for name in matches}
        # Expected, if every target was held well: the model's 95th percentile (``EXPECTED_FACTORS``).
        sigma = math.sqrt(SLACK[index] ** 2 / 3 + max(noise.values()) ** 2)
        expected[axis] = {part: round(factor * sigma, 4) for part, factor in EXPECTED_FACTORS.items()}
        # Worst, if one target was held off unnoticed: every camera mapping consistent with these matches when four
        # targets were held within the precision (widened by three times their medians' own error) and one up to
        # ``FREE_TARGET_LIMIT`` (``worst_landing``).
        points = [(centre[index], matches[name][1][index], SLACK[index] + 3 * noise[name],
                   FREE_TARGET_LIMIT + 3 * noise[name]) for name, centre in TARGETS]
        worst[axis] = worst_landing(points, fit[axis])
        if worst[axis]["unbounded"]:
            refusals.append(f"worst_case_{axis}_unbounded")
    (ax, bx), (ay, by) = fit["x"], fit["y"]
    upright = (-ax / bx, -ay / by, (1 - ax) / bx, (1 - ay) / by)
    footprint = raw_region(upright, rotation)
    inside = all(-TOLERANCE <= value <= 1 + TOLERANCE for value in footprint)
    result["footprint"] = {"upright": {"x0": round(upright[0], 6), "y0": round(upright[1], 6),
                                       "x1": round(upright[2], 6), "y1": round(upright[3], 6)},
                           "region": region_text(footprint), "inside_frame": inside,
                           "neutral_alignment": "1,1,0,0,0"}
    clipped = tuple(min(max(value, 0.0), 1.0) for value in footprint)
    text, numbers, refusal = alignment_for(clipped, rotation, fit)
    result["clipped"] = {"region": region_text(clipped), "rotation": rotation, "alignment": text,
                         "numbers": numbers, "refusal": refusal}
    if refusal is not None:
        refusals.append(f"clipped_{refusal}")
    if region is not None:
        text, numbers, refusal = alignment_for(region, rotation, fit)
        result["given"] = {"region": region_text(region), "rotation": rotation, "alignment": text,
                           "numbers": numbers, "refusal": refusal}
        if refusal is not None:
            refusals.append(f"given_{refusal}")
    rehearsal = bool(shown["validation_only"] or seen["validation_only"])
    # A solve of validation reports is a rehearsal: its strings stay, so the rehearsal can go on, but its own status
    # and ``for_scope_record`` say that its numbers are not for a scope record.
    result["status"] = "refused" if refusals else "rehearsal_solved" if rehearsal else "solved"
    # The gate is the consistency checks: an alignment is trusted because the first displayed boxes check it (L-D4
    # asks whether the box is on, touching or off the bottle; L-D5 asks at five places, "on" at the centre), not
    # because the solver says so. Both estimates are reported either way, and a large worst case is a caution.
    result["for_scope_record"] = result["status"] == "solved"
    result["not_for_scope_record"] = {"refused": "refused", "rehearsal_solved": "validation_reports"}.get(
        result["status"])
    if expected:
        result["landing_estimate"] = landing_block(expected, worst)
        result["caution"] = [f"worst_case_{axis}_over_bottle_size" for index, axis in enumerate("xy")
                             if worst[axis]["span"] is None or worst[axis]["span"] > BOTTLE_ON_PANEL[index]]
        if result["status"] == "solved":
            result["staging"] = staging_line(expected, worst)
    return result


def _cm(value):
    return "unknown" if value is None else f"{value:.3f} ({value * PANEL_WIDTH_CM:.1f} cm)"


def landing_block(expected, worst):
    """The two landing estimates, named so that neither can be taken for the other, each with what it assumes."""
    return {
        "expected_if_held_well": {
            **expected, "quantile": 0.95,
            "assumes": "every target held within the assumed precision (uniform, +-0.03 of the panel) plus each "
                       "median's own noise; a model's 95th percentile, not a guarantee"},
        "worst_if_one_target_held_off": {
            **worst,
            "assumes": "any one target held off unnoticed by up to 0.139 of the panel and the other four within the "
                       "precision; the worst over every camera mapping consistent with the matches"},
        "units": "panel_fractions", "panel_width_cm": PANEL_WIDTH_CM}


def staging_line(expected, worst):
    """The plain verdict for the person staging the next record, the numbers in panel fractions and centimetres."""
    parts = [f"{axis} expected {_cm(expected[axis]['span'])} in the span, {_cm(expected[axis]['edge'])} at the edge; "
             f"worst {_cm(worst[axis]['span'])} in the span, {_cm(worst[axis]['edge'])} at the edge"
             for axis in "xy"]
    return "usable, to be checked by first boxes: " + "; ".join(parts)
