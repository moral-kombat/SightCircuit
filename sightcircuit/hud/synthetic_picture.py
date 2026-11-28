"""The canary's public picture on the box panel: the synthetic rows' driver, showing one seed image (item L21).

Device step L-D2 shows a public test picture of horses where the boxes will
later be drawn, while a camera run without display checks that the camera does
not see what the headset displays. The owner decided on 2026-11-28 ("Yes,
record and notice (Recommended)") that the canary, whose picture covers the
middle of the view, runs under a one-run scope record and a notice like every
other displayed step. ``SyntheticPicture`` is how it does: ``SyntheticBoxes``'
driver (``SyntheticRows``) with another picture, its own step and nothing
else. The same observed-frame path at five updates a second, a megabyte
each; the same deadlines (each update is observed when it is drawn and expires
one second later), so the picture is gone about a second after updates stop,
however they stop: at the end, in a scheduled stop, or because the driver
froze, by the bridge's own expiry. The same end and the same report, plus one
block. No camera is opened, no detector is loaded and no presence watch is
held.

The picture. One image of the committed seed manifest
(``evaluation/seed.json``), named by its id and verified by its SHA-256
before it is decoded, letterboxed into the panel by ``still_panel.seed_tile``
exactly as that function builds it: the picture fully opaque, the bars
transparent. It is built once, when the driver is made, so an unknown or
tampered image is refused before anything is launched; and the driver then
builds its report once, unstarted, through the report's own checks, so that
nothing a finished run's report would refuse is displayed first. There is no path,
source or device argument; ``directory`` is ``seed_tile``'s own, for tests.

The plan. ``picture_schedule``: the synthetic rows' schedule under this
step's bound, ``MAX_SECONDS`` (L-D2's 180 s). Stops are allowed and not
required: the canary's acceptance asks for the picture to stay up, and a
stop shows the bridge's expiry as the other synthetic steps do. The driver
runs under step L-D2 (``STEP``) and refuses a scope that asks for any other.

The report's ``picture`` block: what was shown (the seed id and its SHA-256,
the picture's size in the panel, the tile's digest, the layout id and
digest; not the manifest's labels, whose entries may be nested lists of
alternatives that a report cannot hold), the host monotonic nanoseconds (the bridge's
``presented_ns``, the clock of ``Frame.observed_ns``) of the first and the
last update the bridge presented, and a clock anchor like the targets', so
that a camera run's report can be tied to this one in time. The updates
acknowledged and replaced are the ``updates`` block's. What a headset
displayed is not known here.
"""
import time

from ..runtime.scope import STEPS
from .contract import BOX_PANEL_CONFIG, config_digest
from .still_panel import DEFAULT_IMAGE_ID, SEED_DOWNLOADS, seed_tile
from .synthetic_rows import REPORT_BLOCKS, SyntheticRows, schedule

__all__ = ("MAX_SECONDS", "PICTURE_KEYS", "REPORT_BLOCKS", "REPORT_KIND", "STEP", "SyntheticPicture",
           "picture_schedule")

REPORT_KIND = "camera_hud_synthetic_picture"
STEP = "L-D2"  # The device step the picture runs under, and no other mode.
MAX_SECONDS = STEPS[STEP][1]  # That step's record bound (180 s).
PICTURE_KEYS = ("kind", "seed_id", "sha256", "fit", "picture_px", "tile_sha256", "opaque_picture",
                "layout_id", "layout_sha256", "presented", "first_presented_ns", "last_presented_ns", "timebase",
                "basis", "anchor")
REPORT_BLOCKS = {**REPORT_BLOCKS, "picture": PICTURE_KEYS}


def picture_schedule(seconds, stops, stop_seconds):
    """The synthetic rows' schedule under L-D2's bound; refuses a run over ``MAX_SECONDS`` by this driver's name."""
    if type(seconds) is not int or not 1 <= seconds <= MAX_SECONDS:
        raise ValueError("synthetic_picture_seconds_out_of_range")
    return schedule(seconds, stops, stop_seconds, max_seconds=MAX_SECONDS)


class SyntheticPicture(SyntheticRows):
    """One bounded run of the seed picture into the bridge's observed-frame path, stops optional.

    ``client`` is an ``ObservedFrameClient`` that names the box panel, not
    started. ``image_id`` is an id of the seed manifest; the rest is
    ``SyntheticRows``. The picture is built and verified here, before
    ``run`` can launch anything.
    """
    LAYOUT, KIND, PICTURE, BLOCKS, STEP = BOX_PANEL_CONFIG, REPORT_KIND, "public_seed_picture", REPORT_BLOCKS, STEP

    def __init__(self, client, *, image_id=DEFAULT_IMAGE_ID, stops=0, directory=SEED_DOWNLOADS, **options):
        if getattr(client, "layout", None) is not BOX_PANEL_CONFIG:
            raise ValueError("synthetic_picture_client_layout_mismatch")  # The bridge would be launched for the strip.
        # The verified seed image, letterboxed for the panel: the bytes every update sends, nothing else.
        self.rgba, self.source = seed_tile(image_id, directory=directory, layout=BOX_PANEL_CONFIG)
        if len(self.rgba) != BOX_PANEL_CONFIG.width_px * BOX_PANEL_CONFIG.height_px * 4:
            raise ValueError("synthetic_rows_tile_size_mismatch")
        super().__init__(client, stops=stops, config=BOX_PANEL_CONFIG, **options)
        self.report()  # The whole report path, picture block included, before ``run`` can launch anything.

    def _plan(self, seconds, stops, stop_seconds):
        return picture_schedule(seconds, stops, stop_seconds)

    def _tile(self, number):
        return self.config.width_px, self.config.height_px, self.rgba

    def _blocks(self, withheld):
        from .camera_stage import HOST_CLOCK
        times = [entry["presented_ns"] for entry in self.client.presented.values()
                 if type(entry.get("presented_ns")) is int]
        # One host monotonic time and the wall-clock time read with it, as the targets' report carries: timing
        # metadata only, so that a camera run's report can be tied to this one.
        anchor = {"monotonic_ns": time.monotonic_ns(), "utc_ns": time.time_ns()}
        source = self.source
        return {"picture": {
            "kind": source["kind"], "seed_id": source["id"], "sha256": source["sha256"], "fit": source["fit"],
            "picture_px": list(source["picture_px"]), "tile_sha256": source["tile_sha256"], "opaque_picture": True,
            "layout_id": self.config.layout_id, "layout_sha256": config_digest(self.config),
            "presented": len(times), "first_presented_ns": min(times) if times else None,
            "last_presented_ns": max(times) if times else None, "timebase": HOST_CLOCK,
            "basis": "bridge_presented_ns", "anchor": anchor}}
