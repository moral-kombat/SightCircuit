"""Alignment targets on the box panel: the synthetic boxes' driver, one plain target at a time (work-order item B4).

The owner's decision of 2026-11-28 ("Yes go with B"): the box panel's
alignment is found by matching, not by nudging a live box. The headset shows
a plain target box, written here and derived from no camera, at five known
places of the panel in turn; the wearer holds the bottle so that it just
fills the target from top to bottom, and a camera run without display
(``camera_guide --script targets``) records where the bottle is in the
camera's picture. ``alignment_solver`` computes the alignment from the two
reports afterwards. Nothing camera-derived is displayed in this step.

``SyntheticTargets`` is ``SyntheticBoxes``' driver (``SyntheticRows``) with
another picture and another plan, and nothing else: the same observed-frame
path at five updates a second, the same deadlines (each update is observed
when it is drawn and expires one second later), the same expiry observed in
each stop, the same end and the same report, plus one block. No camera is
opened, no detector is loaded and no presence watch is held.

The plan. Targets in the order of ``TARGETS`` (centre, left, right, up,
down), each shown for ``dwell_seconds`` (``DWELL_SECONDS`` by default, within
``DWELL_LIMITS``), round again until the run's bound: only whole segments
are shown, and at least one whole cycle must fit. After each whole cycle
that more segments follow, a stop of ``stop_seconds`` in which no frame is
sent, so the panel must go blank by the bridge's own expiry, exactly as in
the synthetic boxes' stops, and the wearer can lower the arm. A plan must
hold at least one stop (``STOPS_REFUSAL``). The driver runs under step B4
(``STEP``) and refuses a scope that asks for any other.

The picture. One box, ``TARGET_SIZE`` of the panel, centred on the target's
place, named by its place (``centre``, ``left``, ...), drawn by the
contract's own renderer (``box_render.draw_boxes``).

The size. The target is the bottle's own size at the holding distance, and
the wearer moves the bottle nearer or farther until it just fills the box
from top to bottom (owner's coordinator, 2026-11-28), which also fixes the
distance and so the parallax. The panel is 0.9 m wide at 0.75 m
(``BoxPanelConfig``). The target is 20/64 of the panel high (0.3125, 160
pixels): a 22 cm bottle fills it on the panel's plane at
0.22 * 0.75 / (0.9 * 0.3125) = 0.59 m, arm's length. A 7 cm bottle at that
distance is 0.07 * 0.75 / (0.59 * 0.9) = 0.099 of the panel wide, 6.4/64,
so the target is 7/64 wide (0.109, 56 pixels). The up and down targets span
0.094 to 0.406 and 0.594 to 0.906 of the panel's height, leaving room for
the name above each. Sixty-fourths keep every edge on a whole pixel of the
512-pixel panel.

The report's ``segments`` block, for the solver: per shown segment the
target's name, its box in panel fractions and the host monotonic
nanoseconds (the bridge's ``presented_ns``, the clock of ``Frame.observed_ns``)
of the first and last update the bridge presented for it, with the count.
What a headset displayed is not known here.
"""
import time

from ..runtime.scope import STEPS
from .box_render import draw_boxes
from .contract import BOX_PANEL_CONFIG, PanelBox, row_label
from .synthetic_rows import MAX_STOP_SECONDS, MIN_STOP_SECONDS, REPORT_BLOCKS, UPDATE_HZ, SyntheticRows

__all__ = ("DWELL_LIMITS", "DWELL_SECONDS", "MAX_SECONDS", "REPORT_BLOCKS", "REPORT_KIND", "SEGMENT_KEYS", "STEP",
           "STOPS_REFUSAL", "TARGETS", "TARGET_SIZE", "SyntheticTargets", "target_box", "target_fractions",
           "targets_schedule")

REPORT_KIND = "camera_hud_synthetic_targets"
STEP = "B4"  # The device step the targets run under, and no other mode.
MAX_SECONDS = STEPS[STEP][1]  # That step's record bound (120 s).
# A plan without a stop never shows the bridge's own expiry, and its notice's "then again after a pause" would be
# false: refused by name, as the synthetic boxes refuse a run with no stop.
STOPS_REFUSAL = "synthetic_targets_need_a_stop"
# name -> the target's centre in panel fractions (x right, y down). The order is the cycle's.
TARGETS = (("centre", (0.5, 0.5)), ("left", (0.25, 0.5)), ("right", (0.75, 0.5)), ("up", (0.5, 0.25)),
           ("down", (0.5, 0.75)))
TARGET_PARTS = 64
TARGET_SIZE = (7, 20)  # Width and height in sixty-fourths of the panel: the bottle's own size at 0.59 m (see above).
DWELL_SECONDS = 4.0  # Long enough to move the arm (the solver's settle margin is 1.5 s) and hold it about 2 s.
# The least the solver's default margins can join: a segment's updates span the dwell less one period (0.2 s), and
# the join keeps that less 1.5 s at the start and 0.25 s at the end, so 3 s leaves 1.05 s, five frames at 5 Hz, the
# solver's minimum. Above ten seconds the arm tires.
DWELL_LIMITS = (3.0, 10.0)
SEGMENT_KEYS = ("index", "target", "label", "box_fraction", "planned_updates", "updates", "presented",
                "first_presented_ns", "last_presented_ns")
MAX_SEGMENTS = int(MAX_SECONDS / DWELL_LIMITS[0])  # 40: the block's bound.
REPORT_BLOCKS = {**REPORT_BLOCKS,
                 "segments": ("count", "planned", "dwell_seconds", "timebase", "basis", "anchor", "events")}


def target_box(name, config=BOX_PANEL_CONFIG):
    """The target ``name``'s box: ``(x0, y0, x1, y1)`` in whole panel pixels of ``config``."""
    centre = dict(TARGETS)[name]
    width, height = config.width_px, config.height_px
    half_w, half_h = TARGET_SIZE[0] * width // (2 * TARGET_PARTS), TARGET_SIZE[1] * height // (2 * TARGET_PARTS)
    x, y = round(centre[0] * width), round(centre[1] * height)
    return x - half_w, y - half_h, x + half_w, y + half_h


def target_fractions(name, config=BOX_PANEL_CONFIG):
    """The target ``name``'s box in panel fractions, as the report states it and the solver checks it."""
    x0, y0, x1, y1 = target_box(name, config)
    return {"x0": x0 / config.width_px, "y0": y0 / config.height_px, "x1": x1 / config.width_px,
            "y1": y1 / config.height_px}


def targets_schedule(seconds, dwell_seconds, stop_seconds):
    """``[("rows", updates), ..., ("stop", seconds), ...]`` and the target of each rows segment, in order.

    Whole segments of ``dwell_seconds`` cycle through ``TARGETS``; after
    each whole cycle that more segments follow, one stop. Refuses
    (``ValueError``) a run over ``MAX_SECONDS``, a dwell outside
    ``DWELL_LIMITS``, a stop outside the synthetic rows' stop limits, and a
    run too short for one whole cycle.
    """
    if type(seconds) is not int or not 1 <= seconds <= MAX_SECONDS:
        raise ValueError("synthetic_targets_seconds_out_of_range")
    if type(dwell_seconds) not in (int, float) or not DWELL_LIMITS[0] <= dwell_seconds <= DWELL_LIMITS[1]:
        raise ValueError("synthetic_targets_dwell_out_of_range")
    if type(stop_seconds) not in (int, float) or not MIN_STOP_SECONDS <= stop_seconds <= MAX_STOP_SECONDS:
        raise ValueError("synthetic_targets_stop_seconds_out_of_range")
    updates = int(round(dwell_seconds * UPDATE_HZ))
    plan, names, used = [], [], 0.0
    while True:
        if names and len(names) % len(TARGETS) == 0:
            if used + stop_seconds + dwell_seconds > seconds + 1e-9:
                break
            plan.append(("stop", float(stop_seconds)))
            used += stop_seconds
        if used + dwell_seconds > seconds + 1e-9:
            break
        plan.append(("rows", updates))
        names.append(TARGETS[len(names) % len(TARGETS)][0])
        used += dwell_seconds
    if len(names) < len(TARGETS):
        raise ValueError("synthetic_targets_need_one_cycle")
    if not any(kind == "stop" for kind, _ in plan):
        raise ValueError(STOPS_REFUSAL)
    return plan, names


class SyntheticTargets(SyntheticRows):
    """One bounded run of the alignment targets into the bridge's observed-frame path.

    ``client`` is an ``ObservedFrameClient`` that names the box panel, not
    started. ``dwell_seconds`` and ``stop_seconds`` lay out the plan
    (``targets_schedule``); the rest is ``SyntheticRows``.
    """
    LAYOUT, KIND, PICTURE, BLOCKS, STEP = BOX_PANEL_CONFIG, REPORT_KIND, "alignment_targets", REPORT_BLOCKS, STEP

    def __init__(self, client, *, seconds, dwell_seconds=DWELL_SECONDS, stop_seconds=3.0, **options):
        if getattr(client, "layout", None) is not BOX_PANEL_CONFIG:
            raise ValueError("synthetic_targets_client_layout_mismatch")  # The bridge would be launched for the strip.
        if "stops" in options:
            raise ValueError("synthetic_targets_stops_follow_the_cycle")
        self.dwell_seconds = dwell_seconds
        super().__init__(client, seconds=seconds, stops=0, stop_seconds=stop_seconds, config=BOX_PANEL_CONFIG,
                         **options)
        self.dwell_seconds = float(dwell_seconds)
        # Update number -> its segment, and each segment's first and last update number.
        self.segment_of, self.segment_updates, number = {}, [], 0
        for kind, value in self.plan:
            if kind == "rows":
                self.segment_updates.append((number + 1, number + value))
                for _ in range(value):
                    number += 1
                    self.segment_of[number] = len(self.segment_updates) - 1
        self.pictures = {name: draw_boxes((PanelBox(row_label(name), 1.0, target_box(name, self.config)),),
                                          self.config).tobytes() for name, _ in TARGETS}

    def _plan(self, seconds, stops, stop_seconds):
        plan, self.names = targets_schedule(seconds, self.dwell_seconds, stop_seconds)
        return plan

    def _tile(self, number):
        rgba = self.pictures[self.names[self.segment_of[number]]]
        if len(rgba) != self.config.width_px * self.config.height_px * 4:
            raise ValueError("synthetic_rows_tile_size_mismatch")
        return self.config.width_px, self.config.height_px, rgba

    def segments(self):
        """Per segment that was sent: the target, its box in panel fractions, the updates planned and sent, how
        many the bridge presented, and its first and last presentation. What happened, not the plan: a run that
        stopped early lists the segments it reached and counts the updates it sent."""
        presented = self.client.presented
        sent_up_to = self.last_frame_id or 0
        events = []
        for index, (first, last) in enumerate(self.segment_updates):
            if first > sent_up_to:
                break  # Not reached: the run ended before this segment's first update.
            sent = range(first, min(last, sent_up_to) + 1)
            times = [presented[number]["presented_ns"] for number in sent if number in presented]
            name = self.names[index]
            events.append({"index": index + 1, "target": name, "label": row_label(name),
                           "box_fraction": target_fractions(name, self.config),
                           "planned_updates": last - first + 1, "updates": len(sent), "presented": len(times),
                           "first_presented_ns": min(times) if times else None,
                           "last_presented_ns": max(times) if times else None})
        return events[:MAX_SEGMENTS]

    def _blocks(self, withheld):
        from .camera_stage import HOST_CLOCK
        events = self.segments()
        # One host monotonic time and the wall-clock time read with it: timing metadata only, so that the solver
        # can tell that this report and the camera run's come from one boot.
        anchor = {"monotonic_ns": time.monotonic_ns(), "utc_ns": time.time_ns()}
        return {"segments": {"count": len(events), "planned": len(self.segment_updates),
                             "dwell_seconds": self.dwell_seconds, "timebase": HOST_CLOCK,
                             "basis": "bridge_presented_ns", "anchor": anchor, "events": events}}
