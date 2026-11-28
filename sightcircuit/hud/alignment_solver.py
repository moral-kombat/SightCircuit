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

It judges nothing else. Refusals, by name: a target with fewer than
``MIN_FRAMES`` frames, a spread over ``MAX_SPREAD``, a degenerate or mirrored
fit, a region too small for ``Region`` and numbers outside ``Alignment``'s
limits. Both inputs are files from a device: their sizes are bounded and they
are parsed defensively (``read_report``).
"""
import json
import math
import os
import stat
import statistics

from ..camera.region import MIN_FRACTION, ROTATIONS, Region
from .boxes import Alignment, turned
from .camera_stage import HOST_CLOCK
from .synthetic_targets import REPORT_KIND as DISPLAY_KIND
from .synthetic_targets import TARGETS

__all__ = ("END_SECONDS", "MAX_DISPLAY_BYTES", "MAX_RECOGNITION_BYTES", "MAX_SPREAD", "MIN_FRAMES", "REPORT_KIND",
           "SETTLE_SECONDS", "read_report", "solve")

REPORT_KIND = "camera_hud_alignment_solution"
RECOGNITION_KIND, TARGETS_SCRIPT = "camera_recognition", "targets"  # ``camera_recognize``'s kind, the guide's script.
SETTLE_SECONDS = 1.5  # From a target's first presentation: about a second to move the arm, half a second to steady.
END_SECONDS = 0.25  # Before its last presentation: a frame taken as the box moves on is not counted.
# At five frames a second a 4 s dwell leaves about 2.25 s, eleven frames; five is half of that, and enough for a
# median that one stray frame cannot move.
MIN_FRAMES = 5
# The median absolute deviation on each axis, in fractions of the upright picture: a held bottle at arm's length
# moves about a centimetre, under 0.01 of a picture over 60 degrees wide; 0.05 is a bottle not held still or two
# places mixed.
MAX_SPREAD = 0.05
MIN_UPRIGHT_SPAN = 0.02  # The targets' upright positions on an axis spread less than this: the fit is degenerate.
MAX_DISPLAY_BYTES = 1 << 20  # The display report is at most about 60 kB (``camera_hud.MAX_REPORT_BYTES``).
MAX_RECOGNITION_BYTES = 16 << 20  # 300 frames with their detections and the run's summaries.
MAX_FRAMES = 4096  # Per-frame records read; ``camera_recognize`` writes at most 300.
MAX_SEGMENTS = 256
TOLERANCE = 1e-9


class SolveRefused(Exception):
    """An input the solver cannot use: its reason is a name."""


def read_report(path, max_bytes):
    """A report file as a ``dict``, or ``SolveRefused``: not a regular file, larger than ``max_bytes``, not
    strict JSON (no NaN or infinity, no duplicate keys), or nested too deeply."""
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
    return report


def _ns(value):
    return value if type(value) is int and 0 <= value < 1 << 63 else None


def _fraction(value):
    return float(value) if type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 1 else None


def display_segments(report):
    """``[(target, (centre_x, centre_y), first_ns, last_ns)]`` from a display report, or ``SolveRefused``."""
    if report.get("report_kind") != DISPLAY_KIND:
        raise SolveRefused("display_report_kind_invalid")
    block = report.get("segments")
    if type(block) is not dict or block.get("timebase") != HOST_CLOCK or type(block.get("events")) is not list:
        raise SolveRefused("display_report_segments_invalid")
    names, segments = dict(TARGETS), []
    for event in block["events"][:MAX_SEGMENTS]:
        box = event.get("box_fraction") if type(event) is dict else None
        corners = [_fraction(box.get(key)) for key in ("x0", "y0", "x1", "y1")] if type(box) is dict else [None]
        if type(event) is not dict or event.get("target") not in names or None in corners:
            raise SolveRefused("display_report_segment_invalid")
        first, last = _ns(event.get("first_presented_ns")), _ns(event.get("last_presented_ns"))
        if first is None or last is None:
            continue  # Never presented: nothing to join.
        if last < first:
            raise SolveRefused("display_report_segment_invalid")
        segments.append((event["target"], ((corners[0] + corners[2]) / 2, (corners[1] + corners[3]) / 2), first, last))
    if len(block["events"]) > MAX_SEGMENTS:
        raise SolveRefused("display_report_too_many_segments")
    return segments


def recognition_frames(report):
    """``[(observed_ns, (x, y))]`` of the frames in which the target is present, or ``SolveRefused``."""
    if report.get("report_kind") != RECOGNITION_KIND:
        raise SolveRefused("recognition_report_kind_invalid")
    guide = report.get("guide")
    if type(guide) is not dict or guide.get("script") != TARGETS_SCRIPT:
        raise SolveRefused("recognition_report_not_targets")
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
    return frames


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
        return text, numbers, "alignment_outside_limits"
    return text, {name: round(value, 6) for name, value in numbers.items()}, None


def solve(display, recognition, *, rotation=0, region=None, settle_seconds=SETTLE_SECONDS, end_seconds=END_SECONDS,
          min_frames=MIN_FRAMES, max_spread=MAX_SPREAD):
    """The solution as a report (``dict``) from the two parsed reports; never raises for their content.

    ``rotation`` is the quarter turn the camera run that uses the alignment
    will give its region; ``region`` (four raw fractions) is a region for
    which the numbers are wanted besides the footprint's.
    """
    if rotation not in ROTATIONS or type(rotation) is not int:
        raise ValueError("a rotation is 0, 90, 180 or 270 degrees")
    if region is not None:
        region = Region(*region, rotation=rotation).fractions
    result = {"report_kind": REPORT_KIND, "schema_version": 1, "status": "refused", "refusals": [],
              "rotation": rotation, "region": None if region is None else region_text(region),
              "join": {"timebase": HOST_CLOCK, "display_time": "bridge_presented_ns",
                       "recognition_time": "observed_ns_host_monotonic_at_acquire",
                       "settle_seconds": settle_seconds, "end_seconds": end_seconds, "min_frames": min_frames,
                       "max_spread": max_spread, "spread": "median_absolute_deviation_upright_fraction"},
              "targets": [], "fit": None, "footprint": None, "clipped": None, "given": None}
    refusals = result["refusals"]
    try:
        segments, frames = display_segments(display), recognition_frames(recognition)
    except SolveRefused as refusal:
        refusals.append(str(refusal))
        return result
    matches = {}
    for name, centre in TARGETS:
        windows = [(first + int(settle_seconds * 1e9), last - int(end_seconds * 1e9))
                   for target, _, first, last in segments if target == name]
        shown = [box for target, box, _, _ in segments if target == name]
        used = [turned(*point, rotation) for observed, point in frames
                if any(low <= observed <= high for low, high in windows)]
        entry = {"target": name, "panel_centre": {"x": centre[0], "y": centre[1]}, "segments": len(windows),
                 "frames_used": len(used), "median_upright": None, "spread": None, "residual": None}
        if shown and any(abs(box[0] - centre[0]) > 0.01 or abs(box[1] - centre[1]) > 0.01 for box in shown):
            refusals.append(f"target_{name}_not_where_named")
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
        result["targets"].append(entry)
    if len(matches) < len(TARGETS):
        return result
    fit, spans = {}, {}
    for axis, index in (("x", 0), ("y", 1)):
        line, spans[axis] = _line([(median[index], centre[index]) for centre, median in matches.values()])
        if line is None:
            refusals.append(f"fit_{axis}_degenerate")
        elif line[1] <= 0:
            refusals.append(f"fit_{axis}_mirrored")  # No positive scale and quarter turn can mirror one axis.
        fit[axis] = line
    if refusals:
        return result
    result["fit"] = {axis: {"intercept": round(a, 6), "slope": round(b, 6), "upright_span": round(spans[axis], 6)}
                     for axis, (a, b) in fit.items()}
    for entry in result["targets"]:
        centre, median = matches[entry["target"]]
        entry["residual"] = {axis: round(fit[axis][0] + fit[axis][1] * median[index] - centre[index], 6)
                             for axis, index in (("x", 0), ("y", 1))}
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
    result["status"] = "solved" if not refusals else "refused"
    return result
