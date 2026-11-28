"""Alignment targets on the box panel: the synthetic boxes' driver, one plain target at a time (work-order item B4).

The owner's decision of 2026-11-28 ("Yes go with B"): the box panel's
alignment is found by matching, not by nudging a live box. The headset shows
a plain target box, written here and derived from no camera, at five known
places of the panel in turn; the wearer holds the bottle at arm's length so
that it sits inside the target, and a camera run without display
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
the synthetic boxes' stops, and the wearer can lower the arm.

The picture. One box, ``TARGET_SIZE`` of the panel, centred on the target's
place, named by its place (``centre``, ``left``, ...), drawn by the
contract's own renderer (``box_render.draw_boxes``).

The size. The panel is 0.9 m wide at 0.75 m (``BoxPanelConfig``). A bottle
of about 7 by 22 cm held at arm's length, taken as 0.6 m, appears on the
panel's plane 0.75 / 0.6 = 1.25 times as large: 8.75 by 27.5 cm, or 0.097
by 0.306 of the panel. The target is 10/64 by 28/64 (0.156 by 0.4375, 80 by
224 pixels): about 1.6 and 1.4 times that, so the bottle fits with room on
every side, at the up and down places too (their targets span 0.031 to
0.469 and 0.531 to 0.969 of the panel's height), and it still fits if the
arm holds the bottle as far as the panel (0.078 by 0.293). Sixty-fourths
keep every edge on a whole pixel of the 512-pixel panel.

The report's ``segments`` block, for the solver: per shown segment the
target's name, its box in panel fractions and the host monotonic
nanoseconds (the bridge's ``presented_ns``, the clock of ``Frame.observed_ns``)
of the first and last update the bridge presented for it, with the count.
What a headset displayed is not known here.
"""
from .box_render import draw_boxes
from .contract import BOX_PANEL_CONFIG, PanelBox, row_label
from .synthetic_rows import MAX_SECONDS, MAX_STOP_SECONDS, MIN_STOP_SECONDS, REPORT_BLOCKS, UPDATE_HZ, SyntheticRows

__all__ = ("DWELL_LIMITS", "DWELL_SECONDS", "REPORT_BLOCKS", "REPORT_KIND", "SEGMENT_KEYS", "TARGETS", "TARGET_SIZE",
           "SyntheticTargets", "target_box", "targets_schedule")

REPORT_KIND = "camera_hud_synthetic_targets"
# name -> the target's centre in panel fractions (x right, y down). The order is the cycle's.
TARGETS = (("centre", (0.5, 0.5)), ("left", (0.25, 0.5)), ("right", (0.75, 0.5)), ("up", (0.5, 0.25)),
           ("down", (0.5, 0.75)))
TARGET_PARTS = 64
TARGET_SIZE = (10, 28)  # Width and height in sixty-fourths of the panel: upright, bottle-shaped (see above).
DWELL_SECONDS = 4.0  # Long enough to move the arm (the solver's settle margin is 1.5 s) and hold it about 2 s.
DWELL_LIMITS = (2.0, 10.0)  # Below two seconds no frame survives the settle margin; above ten the arm tires.
SEGMENT_KEYS = ("index", "target", "label", "box_fraction", "updates", "presented", "first_presented_ns",
                "last_presented_ns")
MAX_SEGMENTS = int(MAX_SECONDS / DWELL_LIMITS[0])  # 60: the block's bound.
REPORT_BLOCKS = {**REPORT_BLOCKS, "segments": ("count", "dwell_seconds", "timebase", "basis", "events")}


def target_box(name, config=BOX_PANEL_CONFIG):
    """The target ``name``'s box: ``(x0, y0, x1, y1)`` in whole panel pixels of ``config``."""
    centre = dict(TARGETS)[name]
    width, height = config.width_px, config.height_px
    half_w, half_h = TARGET_SIZE[0] * width // (2 * TARGET_PARTS), TARGET_SIZE[1] * height // (2 * TARGET_PARTS)
    x, y = round(centre[0] * width), round(centre[1] * height)
    return x - half_w, y - half_h, x + half_w, y + half_h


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
    return plan, names


class SyntheticTargets(SyntheticRows):
    """One bounded run of the alignment targets into the bridge's observed-frame path.

    ``client`` is an ``ObservedFrameClient`` that names the box panel, not
    started. ``dwell_seconds`` and ``stop_seconds`` lay out the plan
    (``targets_schedule``); the rest is ``SyntheticRows``.
    """
    LAYOUT, KIND, PICTURE, BLOCKS = BOX_PANEL_CONFIG, REPORT_KIND, "alignment_targets", REPORT_BLOCKS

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
        """Per shown segment: the target, its box in panel fractions and the bridge's first and last presentation."""
        width, height = self.config.width_px, self.config.height_px
        presented = self.client.presented
        events = []
        for index, (first, last) in enumerate(self.segment_updates):
            if self.last_frame_id is None or first > self.last_frame_id:
                break  # Not reached: the run ended before this segment's first update.
            times = [presented[number]["presented_ns"] for number in range(first, last + 1) if number in presented]
            name = self.names[index]
            x0, y0, x1, y1 = target_box(name, self.config)
            events.append({"index": index + 1, "target": name, "label": row_label(name),
                           "box_fraction": {"x0": x0 / width, "y0": y0 / height, "x1": x1 / width, "y1": y1 / height},
                           "updates": last - first + 1, "presented": len(times),
                           "first_presented_ns": min(times) if times else None,
                           "last_presented_ns": max(times) if times else None})
        return events[:MAX_SEGMENTS]

    def _blocks(self, withheld):
        from .camera_stage import HOST_CLOCK
        return {"segments": {"count": len(self.segment_updates), "dwell_seconds": self.dwell_seconds,
                             "timebase": HOST_CLOCK, "basis": "bridge_presented_ns", "events": self.segments()}}
