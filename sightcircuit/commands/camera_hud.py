"""The camera HUD: object names from the left SDK camera on the fixed HUD tile, bounded and gated.

The fifteenth command (work-order item L9). Eight modes, exactly one per run:

``--validate`` runs the whole path with nothing real in it: the camera
helper's fake build as the producer (refused unless ``--describe`` says
``backend: fake``, before it is asked to export anything), a scripted
detector, the stage, and the bridge in validation, which displays nothing;
then the synthetic rows on the validation bridge with one stop. It needs no
record, no terminal and no camera, and is what CI runs.

``--synthetic-rows`` is the driver of device step L-D3: a counter row five
times a second into the bridge's ``--fixed-hud`` mode for ``--seconds``, with
``--stops`` scheduled stops in which no frame and no hide request is sent
(the client's keepalive writes one show request per stop, which the bridge
answers ``no_image``), so the bridge's own expiry is observed. The camera is never opened and no detector is loaded.

``--synthetic-boxes`` is the panel's synthetic step under an L-D3 record that
names the panel: the orientation scene through the same driver.
``--synthetic-targets`` is step B4 (owner decision of 2026-11-28): one plain
target box at a time on the panel, centre, left, right, up and down, each for
``--dwell-seconds``, through the same driver under a record for B4, which
never serves the other synthetic modes nor they it. The wearer holds the
bottle inside each target while ``camera_guide --script targets`` records,
without display, where it is in the camera's picture.
``--synthetic-picture`` is step L-D2's canary (owner decision of 2026-11-28,
item L21): the letterboxed public seed picture (the one documented picture,
``still_panel.DEFAULT_IMAGE_ID``, verified by its SHA-256 before it is decoded) on
the panel through the same driver, under a record for L-D2 that never serves
the other modes nor they it. The picture is opaque and covers the middle of
the view; no camera is opened and nothing is detected.
``--solve-alignment DISPLAY_REPORT RECOGNITION_REPORT`` is offline: it joins
the two reports on the host monotonic clock and prints the panel's footprint
in the camera's frame and the alignment numbers (``hud/alignment_solver.py``),
for the footprint and for ``--region`` with ``--rotation``. It launches
nothing and needs no record.

``--camera`` is the driver of steps L-D4, L-D5 and LIVE: the left camera
through ``CameraHudStage`` (detector, rows or boxes, tile, one observed frame
per result) for at most the step's bound (``scope.STEPS``: 40, 100 and 1800
seconds), and within it for at most the record's own ``max_seconds``. LIVE
(work-order item L32, the owner's answer of 2026-12-22, "Yes, up to 30
minutes") is the running program: the same run under the same record, gates,
presence watch and notices, with no cue, no mark and no target verdict; it
ends at the wearer's Stop, when the headset comes off, or on its bound.
``--layout`` names what it draws: the strip
(the default) or the box panel, on which a box and a name are drawn for
each detection through ``--alignment``, the wearer's five numbers (the
project's own, never the SDK's calibration; neutral is ``1,1,0,0,0``).
``--region`` and ``--rotation`` give the detector a rectangle of the frame,
turned by quarter turns, for either layout. The layout, the region, the
rotation and the alignment are each compared with the run's scope record
before anything is launched; a difference is a refusal and leaves the record
unspent.

Gates. Every gate stays closed and this command opens none; every report
carries ``gates.claims()``, all false. The two device modes are gated use:
real HUD output, and for ``--camera`` also camera input to the display. Each
is refused before the helper or the bridge is launched unless a one-run scope
record verifies (``runtime/scope.py``): ``--scope-record`` names the record
the Frame manager staged for one approved step and ``--manifest`` the
checkpoint manifest it is bound to. ``--camera`` also names its step
(``--step``), and the record must be for that step. The run's seconds are
bound to what runs: the client ends real output itself when they are over,
and the stage and the helper are bounded within them. Naming them permits nothing, their
content does; the opt-in flags (``--allow-hud-output``,
``--allow-camera-input``) are required and permit nothing either. The record
is a procedural control against mistakes, not a cryptographic one. The device
modes launch only the bridge and the helper at the paths the manifest hashes;
there is no option to name another.

``--window`` (work-order item L20, part 1) puts the headset window
(``hud/display_window.py``) in front of ``--synthetic-boxes`` or of
``--camera --step L-D4`` / ``L-D5`` / ``LIVE`` on the box panel, so the wearer
runs the step alone: the notices in full in their window variants, Start in place of
the typed yes, Stop in place of Ctrl-C, cues as text, the wearer's answers
as buttons, the start hold and the after-run watch. The run is in a second
process of this command (``--window-worker``), which checks the same
arguments with ``prepare`` and runs the same ``execute``: the same scope,
verified and consumed after Start and before anything is launched, and the
same driver. It is not a seventh mode and adds no capability. Part 2
puts ``--synthetic-picture`` (L-D2) and ``--synthetic-targets`` (B4) in the
window with their camera run beside them under one Start
(``--allow-camera-input --camera-report PATH``): ``CameraHalf``, which is
``camera_guide``'s own worker, the camera run without display with its own
export notice, bounds, presence watch and core-file protection, started
only once the display's worker has spent its record and the bridge has
presented the first update; Stop ends both, the display first, and either
half failing ends both, each report saved to its own file. After the run the
window shows the canary's counts or the alignment solver's staging line.
Step LIVE's window is the app's own (work-order item L33,
``hud/app_window.py``): the same window with its own pages, look and words,
and the boxes of a LIVE run are drawn in that look (item L35, ``hud/box_neon.py``)
and glide from one result to the next (item L36, ``hud/box_glide.py``); every
other step draws them plain, once a result.
With ``--next-record`` (one more one-run record for each further run, staged
beforehand like the first) its last page can offer Start again; ``AppRuns``
says when, and no record is spent before its own run's Start.

``--app`` (work-order item L45) is what the app's icon opens: a launch screen
(``hud/app_launch.py``) with the choices of a run and Start, and behind it any
number of ordinary ``--camera --step LIVE`` runs, one after the other. By the
owner's decision of 2026-12-27 the wearer's press on Start approves the one
run it starts: ``AppLaunch.prepare`` then writes that run's own scope record
(``runtime/app_start.py``, the only use of it) and makes every check that a run
by window makes before its window opens. Nothing is written or launched before
the press, and the run's worker verifies and spends the record as it does the
Frame manager's.

The informed start (``camera/confirmation.py``). A device mode prints its
notices on the terminal, the helper's export notice and the display notice
for ``--camera``, and requires the operator's exact typed ``yes`` on an
interactive stdin. The typed answer starts this one run. It is not an
approval, creates no scope record and opens nothing: without a verifying
record the run is refused whatever was typed.

Supervision and stops. The helper runs under the supervision primitive
(``CameraHelperSource.drive``, on the main thread). In both device modes,
from the typed ``yes`` until the report is printed, SIGINT, SIGTERM, SIGHUP
and SIGQUIT are recorded and never raised (``guard.cancellation``, the
primitive's record-and-poll policy): the run stops at the next poll, its
teardown finishes, and the report is the run's own, ``cancelled``, however
many signals arrive; the previous handlers are restored afterwards. A
terminal's Ctrl-C also reaches the bridge, which retires by itself; that is
a cancelled run with a clean bridge, not a client failure. G2's green-input
abort is the operator's: at any green input or passthrough change the
operator presses Ctrl-C and the tile is taken down. Nothing here routes
through ``ReplayWorker`` or the live runner.

Reports hold counts, labels, timings and format metadata; never a pixel, a
still or a calibration value. The ``--camera`` report is the stage's report
plus this command's blocks (``command``, ``scope_record``, ``marks``,
``target``, ``timebase``); labels and their display intervals are Camera
Data under the SDK agreement, saved only where the operator names
``--report``. ``--target-label`` adds the verdict of acceptance row G10 for
that class: named for at least 90% of a contiguous 60-second window with no
gap over 2 seconds, from the bridge's own lines. Cues and key marks are
``camera_recognize``'s (``camera/marks.py``): a turn away is marked
``out_of_view``, the return ``in_view``, the removal ``remove``.

Nothing here has run on the Frame. A device run is a step with its own
approval, staged by the Frame manager; see ``docs/guides/camera-hud.md``.
"""
import argparse
from dataclasses import dataclass, replace
import functools
import hashlib
import json
import math
import contextlib
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import traceback

if not __package__:  # Run as a file: import the package beside this one.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sightcircuit import gates
from sightcircuit.camera import confirmation, contract, marks, presence, presence_standin
from sightcircuit.camera import guide as guidance
from sightcircuit.camera import guided_run, recognition_report
from sightcircuit.camera import region as regions
from sightcircuit.detection import (DEFAULT_DETECTOR, DETECTORS, POC_THRESHOLD, class_names, create_detector,
                                    sure_scores)
from sightcircuit.errors import SightCircuitError
from sightcircuit.frame import Detection, DetectionResult
from sightcircuit.hud import (alignment_solver, app_words, camera_stage, display_guide, still_panel, synthetic_boxes,
                              synthetic_picture, synthetic_rows, synthetic_targets)
from sightcircuit.hud.box_glide import SOFT
from sightcircuit.hud.boxes import Alignment, parse_alignment
from sightcircuit.hud.camera import ORIENTATIONS
from sightcircuit.hud.camera_stage import CAMERA_INPUT_REFUSAL, CameraHudStage
from sightcircuit.hud.contract import (BRIDGE_READY_WAIT_SECONDS, COPIED_PICTURES_SECONDS, FIXED_LAYOUTS, HUD_CONFIG,
                                       fixed_layout)
from sightcircuit.labels import canonical
from sightcircuit.observed_frames import FIXED_HUD_REFUSAL, LAYOUT_REFUSAL, ObservedFrameClient
from sightcircuit.overlay import DEFAULT_BRIDGE
from sightcircuit.runtime import app_start, coredump, guard, headset, manifest, run_guard, scope, sensors, window_worker
from sightcircuit.sources import camera_helper
from sightcircuit.sources.camera_helper import CameraHelperSource

RUNNER = scope.RUNNER  # The name a scope record must carry for this command.
VALIDATION_KIND = "camera_hud_validation"
# The camera mode's bound: the export contract's (v4, 1800 s). Each step bounds its own runs further
# (``step_seconds``: 40 s for L-D4, 100 s for L-D5, 1800 s for LIVE), and a record's ``max_seconds`` further still.
MAX_SECONDS = contract.LIMITS["max_seconds"][1]
# The step with no cue, no mark and no target verdict (item L32): the run goes on until Stop, removal or its bound.
LIVE_STEP = "LIVE"
MAX_FPS, DEFAULT_FPS = 10, 5
# The app's own two rates (item L36): how often the camera is looked at, the owner's choice of 2026-12-24 between 5 and 8
# ("8 a second", E119), and how many pictures a second are drawn while its boxes glide.
LIVE_FPS, LIVE_PICTURES = 8, 30
LIVE_DETECTOR = "yolox-nano"  # Its model: 80 kinds of things, the owner's choice after session 3 (work-order item L40).
CAMERA_STEPS = tuple(step for step, (source, _) in scope.STEPS.items() if source == scope.CAMERA_LEFT)
# The synthetic steps by name: the rows and the boxes run under L-D3, the alignment targets under B4, the canary's
# picture under L-D2. Each mode asks its scope for its own step, and a record names one step, so a record for one
# never runs another.
SYNTHETIC_STEP, TARGETS_STEP, PICTURE_STEP = "L-D3", "B4", "L-D2"
assert all(scope.STEPS[step][0] == scope.SYNTHETIC for step in (SYNTHETIC_STEP, TARGETS_STEP, PICTURE_STEP))
# The synthetic rows' scope and client bound: the schedule's seconds plus this, for the bridge's start (its
# connect budget) and the last update's answer. The client ends real output itself when the sum is over, so
# ``--seconds`` plus this must fit the record's bound.
SYNTHETIC_ALLOWANCE_SECONDS = 10
MAX_SYNTHETIC_SECONDS = synthetic_rows.MAX_SECONDS - SYNTHETIC_ALLOWANCE_SECONDS  # 110 under an L-D3 record.
MAX_PICTURE_SECONDS = synthetic_picture.MAX_SECONDS - SYNTHETIC_ALLOWANCE_SECONDS  # 170 under an L-D2 record.
# How long the helper's supervision waits for the pipeline to attach. The pipeline opens its sink first, which
# starts the bridge and may take the bridge's whole ready wait, so the attach time covers that with a margin.
ATTACH_SECONDS = BRIDGE_READY_WAIT_SECONDS + 5.0
REPORT_INVALID = "camera_hud_report_field_invalid"
ERROR_BLOCKS = {"report_kind": None, "schema_version": None, "status": None, "reason": None,
                **dict.fromkeys(gates.claims()), "report_replaced": None,
                "command": None, "scope_record": None, "cleanup": ("source_ok", "bridge_ok", "ok")}
# Acceptance row G10: the label named for at least 90% of a contiguous 60 s window with no gap over 2 s.
G10_WINDOW = {"window_seconds": 60.0, "fraction": 0.9, "max_gap_seconds": 2.0}
FAKE_HELPER = "artifacts/camera-helper-fake/sightcircuit-camera-helper-fake"  # scripts/build_camera_helper.sh --fake
DESCRIBE_TIMEOUT_SECONDS = 10
MAX_REPORTED_MARKS = 32  # Marks repeated in the report; the count covers them all.
# The stage's report is at most ``camera_stage.MAX_REPORT_BYTES`` (65,536 since item L32); this command's blocks may
# add 20,480 more, so the cap follows the stage's.
MAX_REPORT_BYTES = camera_stage.MAX_REPORT_BYTES + 20_480


# The validation's window parts, by flow: each of the window's flows offscreen on the validation bridge.
WINDOW_PARTS = {display_guide.FLOW_BOXES: "window_boxes", display_guide.FLOW_L_D4: "window_l_d4",
                display_guide.FLOW_L_D5: "window_l_d5", display_guide.FLOW_LIVE: "window_live",
                display_guide.FLOW_CANARY: "window_canary", display_guide.FLOW_TARGETS: "window_targets"}
assert tuple(WINDOW_PARTS) == display_guide.FLOWS


def look_of(step, layout):
    """How a camera step's boxes are drawn: in the app's look in step LIVE, plain in every other step (work-order item
    L35). The strip has no boxes."""
    return camera_stage.NEON if step == LIVE_STEP and layout is not HUD_CONFIG else camera_stage.PLAIN


def pictures_of(step, layout, asked=None):
    """How many pictures a second a camera step draws while its boxes glide: ``asked`` or the app's own number in the
    app's look, 0 (each result drawn once) in every other step (work-order item L36)."""
    if look_of(step, layout) != camera_stage.NEON:
        return 0
    return LIVE_PICTURES if asked is None else asked


def sure_of(step, layout, detector, pictures, one_colour=False):
    """The two scores that part a camera step's sure boxes, cyan, from its unsure ones, white (``detection.sure_scores``),
    or None where all boxes have one colour: in every step but LIVE, where each result is drawn once, and when the caller asks for
    ``one_colour`` (work-order item L40)."""
    if one_colour or not pictures or look_of(step, layout) != camera_stage.NEON:
        return None
    return sure_scores(detector)


def strength_of(step, layout, pictures, no_strength=False):
    """Whether a camera step writes after each name how strong its match is, in per cent (the owner's wish of 2027-01-01,
    work-order item L48): step LIVE on the box panel, unless each result is drawn once or the caller asks for
    ``no_strength``."""
    return bool(pictures) and not no_strength and look_of(step, layout) == camera_stage.NEON


def detector_of(step, asked=None):
    """The model a camera step names things with: ``asked``, or step LIVE's own (the owner's choice of 2026-12-24, after
    session 3; work-order item L40), or the project's default in every other step."""
    return asked or (LIVE_DETECTOR if step == LIVE_STEP else DEFAULT_DETECTOR)


def step_seconds(step):
    """The longest ``--seconds`` of a camera step: the step's own bound (``scope.STEPS``), inside the mode's."""
    return min(MAX_SECONDS, scope.STEPS[step][1])
# The validate mode's strip and panel passes end on their own progress: once the stage has processed
# ``VALIDATION_FRAMES`` frames of the stand-in camera, however long the first frame took. The helper's own bound is
# only the backstop. Until 2026-12-03 it was the end (6 frames in 3 s): a first frame of about two seconds then
# left the pass with nothing sent, the rest of the six emitted meanwhile and too old to show
# (``camera_path_failed``), seen as one-off failures of a first run in three cloud sessions; what stalled those first
# frames is not shown. One more pass, ``camera_end``, ends as a device run ends, on the helper's own bound of
# ``VALIDATION_END_LIMITS`` frames (its time bound only the backstop), and is judged on that end, not on frames shown.
VALIDATION_FRAMES = 6
VALIDATION_LIMITS = {"fps": 5, "max_seconds": 20, "max_frames": 100}
VALIDATION_END_LIMITS = {"fps": 5, "max_seconds": 20, "max_frames": 6}
# What each camera part also says of its pass's own progress, so that a failed part explains itself wherever it ran.
PASS_COUNTS = ("frames_processed", "stale_inputs_skipped", "stale_results_skipped", "processing_ms_max", "prime_ms")
VALIDATION_ROWS = {"seconds": 6, "stops": 1, "stop_seconds": 2.0}
# What the fake backend is asked for: its NV12 scenario through the CPU pixel path, which needs no GPU.
VALIDATION_HELPER_ARGS = ("--fake-scenario", "export_nv12", "--pixel-path", "cpu_linear")
CAMERA_DATA_STATEMENT = "labels_and_display_intervals_are_camera_data"
COMMAND_KEYS = ("name", "mode", "exit_code", "confirmation", "refusal", "remedy", "seconds_requested",
                "fps_requested", "max_frames_requested", "stops_requested", "detector", "report_saved_by_operator",
                "camera_data", *coredump.FIELDS)
# The operator's next step for a refusal whose cause is a helper not rebuilt from this checkout; the report keeps no
# free text, so this identifier stands for docs/reference/camera-helper.md, "Build".
REBUILD_HELPER_REASONS = ("contract_digest_mismatch", "unsupported_version")
REMEDY_REBUILD_HELPER = "rebuild_camera_helper"
SCOPE_KEYS = ("status", "refusal", "consumed", "requested_runner", "requested_step", "requested_source",
              "requested_layout", "step", "source", "run_id", "revision", "manifest_sha256", "deadline_utc",
              "max_seconds", "approval", "hud_config_id", "hud_config_sha256", "region", "rotation", "alignment",
              "presence_watch")
# The validate mode's view for the box panel: the centre half of the frame turned a quarter turn (E103's view; the
# stand-in's frames have no right way up) and the neutral alignment.
VALIDATION_REGION = regions.Region(0.25, 0.25, 0.75, 0.75, rotation=90)
# The validate mode's presence end: a longer run of the stand-in camera, and the watcher stand-in's standby signal
# asked for by the run itself, when the detector is given the frame after the first one it answered
# (``PresenceEndDetector``): the helper is then running and a tile has been sent, whatever the host's speed. A
# signal, a loss or a stop that lands while the helper is still starting is another case and not a clean end: the
# helper is ended by its supervision (``helper_exit``), the run's cleanup is not confirmed and its exit code is 1.
VALIDATION_PRESENCE_LIMITS = {"fps": 5, "max_seconds": 4, "max_frames": 15}
VALIDATION_STANDBY_AFTER_DETECTIONS = 1
VALIDATION_BOXES = {"seconds": 4, "stops": 1, "stop_seconds": 2.0}
# The targets (item B4): the shortest plan the driver takes, a whole cycle at the least dwell, its stop and one more
# target. A megabyte per update, as the boxes.
VALIDATION_TARGETS = {"seconds": 20, "dwell_seconds": 3.0, "stop_seconds": 2.0}
# The canary's picture (item L21): the seed picture's megabyte at 5 Hz, and one stop in which it must expire.
VALIDATION_PICTURE = {"seconds": 5, "stops": 1, "stop_seconds": 2.0}
SEED_IMAGES_MISSING = "seed_images_missing_run_evaluate_detectors_fetch"  # Its part's reason, and the validation's.
COMMAND_BLOCKS = {"command": COMMAND_KEYS, "scope_record": SCOPE_KEYS}
ERROR_BLOCKS.update(COMMAND_BLOCKS)
CAMERA_BLOCKS = {
    **camera_stage.REPORT_BLOCKS, **COMMAND_BLOCKS,
    "marks": ("cues_requested", "cues_not_reached", "mark_labels_requested", "key_marks_enabled", "key_presses",
              "key_listener_error", "marks_dropped", "recorded_count", "recorded_not_reported", "recorded",
              "first_frame"),
    "target": ("label", "rule", "window_seconds", "fraction", "max_gap_seconds", "found", "window_start_seconds",
               "named_fraction", "longest_gap_seconds", "void", "basis", "physical_display_observed"),
    "timebase": ("monotonic_clock", "wall_clock", "wall_clock_derivation", "frame_time", "cue_origin", "anchor",
                 "anchor_at_report", "wall_clock_step_ns"),
}
SYNTHETIC_BLOCKS = {**synthetic_rows.REPORT_BLOCKS, **COMMAND_BLOCKS}
TARGETS_BLOCKS = {**synthetic_targets.REPORT_BLOCKS, **COMMAND_BLOCKS}
PICTURE_BLOCKS = {**synthetic_picture.REPORT_BLOCKS, **COMMAND_BLOCKS}
WINDOW_PART = ("status", "reason", "flow", "ended_by", "confirmation", "answers_recorded", "cues_shown",
               "watch_state", "complete", "ok")
PAIRED_PART = (*WINDOW_PART[:-1], "camera_status", "camera_script", "camera_report_saved", "camera_validation_only",
               "camera_presence_armed", "camera_started_after_display", "ended_pair", "canary_frames",
               "alignment_status", "ok")
SYNTHETIC_PART = ("status", "reason", "bridge_mode", "requested", "acknowledged_presented", "stops_reached",
                  "stops_expired", "stops_within_bound", "bridge_cleanup_ok", "complete", "ok")
VALIDATION_BLOCKS = {
    "report_kind": None, "schema_version": None, "status": None, "reason": None, **dict.fromkeys(gates.claims()),
    "validation_only": None, "images_saved": None, "pixels_in_report": None, "camera_opened": None,
    "command": COMMAND_KEYS,
    "helper": ("backend", "fake", "build_dirty", "sdk_release", "contract"),
    "camera": ("status", "reason", "bridge_mode", "frames_emitted", "frames_sent", "acknowledged_presented",
               "labels", "expiries", "tile_already_down", "presence_armed", "source_cleanup_ok", "bridge_cleanup_ok",
               *PASS_COUNTS, "ok"),
    "camera_panel": ("status", "reason", "bridge_mode", "layout_id", "update_bytes", "region_rotation",
                     "frames_emitted", "frames_sent", "frames_between", "acknowledged_presented", "results_sent",
                     "boxes_sent", "labels", "expiries",
                     "tile_already_down", "presence_armed", "source_cleanup_ok", "bridge_cleanup_ok", *PASS_COUNTS,
                     "ok"),
    # The strip once more, ended by the helper's own bound as a device run ends: judged on that end.
    "camera_end": ("status", "reason", "bridge_mode", "end_reason", "helper_exit_code", "export_status",
                   "export_signal", "termination_requested", "termination_forced", "frames_exported",
                   "frames_emitted", "frames_sent", "presence_armed", "source_cleanup_ok", "bridge_cleanup_ok",
                   *PASS_COUNTS, "ok"),
    # The watch ending a displayed run: the watcher stand-in's standby signal, the end by name and the hide's times.
    "presence_end": ("status", "reason", "bridge_mode", "watcher", "armed", "ended_run", "ending_signal", "frames_sent",
                     "hide_written_after_signal_ms", "bridge_hide_after_signal_ms", "tile_already_down",
                     "watcher_cleanup_ok", "source_cleanup_ok", "bridge_cleanup_ok", "ok"),
    "synthetic_rows": SYNTHETIC_PART,
    "synthetic_boxes": SYNTHETIC_PART,
    "synthetic_targets": (*SYNTHETIC_PART, "segments", "targets_shown"),
    "synthetic_picture": (*SYNTHETIC_PART, "seed_id", "tile_sha256", "presented", "presented_span_ms"),
    # The headset window's flows (item L20), offscreen, against the validation bridge and the fake helper.
    "window_boxes": WINDOW_PART, "window_l_d4": WINDOW_PART, "window_l_d5": WINDOW_PART, "window_live": WINDOW_PART,
    # Part 2: the canary's picture and the targets, each with its camera half (the fake helper) under one Start.
    "window_canary": PAIRED_PART, "window_targets": PAIRED_PART,
}


class ValidationDetector:
    """The validate mode's detector: one fixed box named ``bottle`` for every frame; it never reads a pixel."""
    name, runtime, classes = "validation-scripted", "none", ("bottle",)

    def detect(self, image, threshold):
        height, width = image.shape[:2]
        return DetectionResult((Detection("bottle", 0.9, (width // 8, height // 8, width // 2, height // 2)),), 0.0)


class PresenceEndDetector(ValidationDetector):
    """The validation's detector for the pass its watch must end: it asks the watcher stand-in for the standby.

    ``trigger`` is the file the stand-in looks for at each heartbeat
    (``presence_standin.install(standby_trigger=...)``). It is created when
    a frame arrives after ``VALIDATION_STANDBY_AFTER_DETECTIONS`` were
    answered, so the signal follows the run's own progress: no delay is
    guessed and nothing polls.
    """

    def __init__(self, trigger):
        self.trigger, self.answered = Path(trigger), 0

    def detect(self, image, threshold):
        if self.answered == VALIDATION_STANDBY_AFTER_DETECTIONS:
            self.trigger.touch()
        self.answered += 1
        return super().detect(image, threshold)


def pinned(path):
    """A file of the checkout the scope record is bound to, at its manifest path."""
    return Path(scope.ROOT) / path


def command_block(mode, **fields):
    block = dict.fromkeys(COMMAND_KEYS)
    block.update(name=RUNNER, mode=mode, exit_code=1, report_saved_by_operator=False, **coredump.status(), **fields)
    return block


def error_report(kind, mode, reason, *, command=None, run_scope=None, cleanup=None):
    """The short report that stands in for one that did not fit its schema: what failed, and what must not be
    lost with it (the command's block, the scope's, and the cleanup verdicts)."""
    command = command_block(mode) if command is None else command
    command.update(refusal="report_invalid", exit_code=1)
    reason = reason if type(reason) is str and camera_stage.IDENTIFIER.match(reason) else REPORT_INVALID
    return camera_stage.check_report(
        {"report_kind": kind, "schema_version": 1, "status": "error", "reason": reason, **gates.claims(),
         "report_replaced": True, "command": command, "scope_record": None if run_scope is None else run_scope.report(),
         "cleanup": cleanup}, ERROR_BLOCKS, MAX_REPORT_BYTES)


def finish(report, blocks, mode, *, run_scope=None, cleanup=None):
    """Check the report against its schema; a report that does not fit is replaced by one that says so."""
    try:
        return camera_stage.check_report(report, blocks, MAX_REPORT_BYTES)
    except ValueError as error:
        return error_report(report.get("report_kind"), mode, str(error), command=report.get("command"),
                            run_scope=run_scope, cleanup=cleanup)


@contextlib.contextmanager
def relayed_stop(recorded, window_stop=None):
    """A stop event that is set once ``recorded`` (``guard.cancellation``'s list) holds a signal, or once
    ``window_stop`` (the headset window's Stop, an event) is set.

    The relay is a thread that looks every 50 ms and is joined when the
    block ends, so it leaves nothing behind. The event is a real
    ``threading.Event``, which the stage, the pipeline and the helper's
    supervision wait on.
    """
    stop, done = threading.Event(), threading.Event()

    def relay():
        while not done.wait(RecordedStop.POLL_SECONDS):
            if recorded or (window_stop is not None and window_stop.is_set()):
                stop.set()
                return
    thread = threading.Thread(target=relay, name="camera-hud-signal-relay", daemon=True)
    thread.start()
    try:
        yield stop
    finally:
        done.set()
        thread.join(2.0)


def runtime_dir_refusal():
    """Why the helper would refuse its lock directory, or None: the helper's own rule, checked before the record
    is spent. ``XDG_RUNTIME_DIR`` must be set, absolute, without a trailing ``/``, ``/.`` or ``/..``, and a
    directory (not a link) owned by this user with mode 0700."""
    value = os.environ.get("XDG_RUNTIME_DIR")
    if not value:
        return "helper_runtime_dir_missing"
    if not value.startswith("/") or value.endswith(("/", "/.", "/..")):
        return "helper_runtime_dir_invalid"
    try:
        status = os.stat(value, follow_symlinks=False)
    except OSError:
        return "helper_runtime_dir_invalid"
    if not stat.S_ISDIR(status.st_mode) or status.st_uid != os.getuid() or stat.S_IMODE(status.st_mode) != 0o700:
        return "helper_runtime_dir_invalid"
    return None


def report_path_refusal(path):
    """Why ``--report PATH`` cannot be written, or None: a new ``.json`` path in an existing directory."""
    target = Path(path).expanduser()
    if target.suffix.lower() != ".json":
        return "--report needs a .json path"
    if not target.parent.is_dir():
        return f"--report: {target.parent} is not an existing directory"
    if target.exists() or target.is_symlink():
        return f"--report: {target} already exists; a report is never overwritten"
    return None


def record_consulted(report):
    """Whether the run got as far as its scope record: verified, refused by its content, or spent."""
    block = report.get("scope_record") or {}
    return block.get("consumed") is True or block.get("status") in ("granted", "refused")


class RecordedStop:
    """The synthetic rows' stop: set once a signal was recorded (``guard.cancellation``), or by ``set``.

    Event-like (``is_set``, ``set``, ``wait``) and polled every ``POLL_SECONDS``, so it needs no thread and no
    descriptor and leaves nothing behind when the run is over.
    """
    POLL_SECONDS = 0.05

    def __init__(self, recorded, window_stop=None):
        self.recorded, self._set, self.window_stop = recorded, False, window_stop

    def is_set(self):
        return self._set or bool(self.recorded) or (self.window_stop is not None and self.window_stop.is_set())

    def set(self):
        self._set = True

    def wait(self, timeout=None):
        deadline = None if timeout is None else time.monotonic() + timeout
        while not self.is_set():
            remaining = self.POLL_SECONDS if deadline is None else deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(self.POLL_SECONDS, remaining))
        return self.is_set()


STOP_BUTTON = "stop_button"  # A run the headset window's Stop ended: ``cancelled`` with this reason.


def on_first_presented(client, callback):
    """Call ``callback()`` once, at the bridge's first ``frame_presented`` line, beside the client's own listener.

    The headset window's answers wait for it (the review of #133): nothing is asked before something is shown. The
    callback receives nothing; it learns only that the bridge presented a frame.
    """
    if callback is None:
        return
    inner, fired = client.listener, []

    def listener(event, **fields):
        if inner is not None:
            inner(event, **fields)
        line = fields.get("line")
        if not fired and event == "bridge_line" and isinstance(line, dict) and line.get("event") == "frame_presented":
            fired.append(True)
            callback()
    client.listener = listener


@dataclass(frozen=True)
class Prepared:
    """A device mode's checked arguments: what the informed start shows and the run that follows it."""
    mode: str
    blocks: dict
    kind: str
    notices: tuple
    bounds: str
    ask: object
    execute: object
    synthetic: object
    seconds: int
    cues: tuple
    step: object
    layout_id: object
    # The run's scope as ``execute`` builds it (a new, unconsulted ``RunScope`` per call); None for the validation.
    make_scope: object = None
    one_colour: bool = False  # A camera run whose boxes do not tell sure from unsure (``sure_of``).


def window_ended(report, window_stop, confirmed_by):
    """A run's report as the headset window's run states it: its informed start, and a Stop as its own end.

    Without a window (``window_stop`` None) the report is returned unchanged.
    A run that stopped because Stop was pressed is ``cancelled`` with reason
    ``stop_button`` (a signal keeps ``signal``), exit code 1.
    """
    if window_stop is None:
        return report
    command = report.get("command") or {}
    if confirmed_by is not None and "confirmation" in command:  # The window's Start is this run's informed start.
        command["confirmation"] = confirmed_by
    if window_stop.is_set() and report.get("status") in ("stopped", "cancelled") and report.get("reason") != "signal":
        report.update(status="cancelled", reason=STOP_BUTTON)
        command["exit_code"] = 1
    return report


def scope_refusal(run_scope):
    """Why a gate refused, for the report: the scope's own reason, or that a site's preconditions failed."""
    if run_scope is None:
        return "scope_record_required"
    if run_scope.refusal in (None, "scope_revoked"):  # Refused before the record was consulted, then given back.
        return "site_preconditions_failed"
    return run_scope.refusal


def output_bound(run_scope):
    """The real-output client's own bound: the scope's seconds, which the client enforces by ending output."""
    seconds = getattr(run_scope, "seconds", None)
    return seconds if type(seconds) in (int, float) and 0 < seconds < float("inf") else None


def bridge_usable(binary):
    return Path(binary).is_file() and os.access(binary, os.X_OK)


# ---- the camera mode ------------------------------------------------------------------------------------------------

def marks_block(session, withheld):
    recorded = session.marks()
    report = session.report()
    return {"cues_requested": report["cues_requested"], "cues_not_reached": report["cues_not_reached"],
            "mark_labels_requested": [{"label": label} for label in report["mark_labels_requested"]],
            "key_marks_enabled": report["key_marks_enabled"], "key_presses": report["key_presses"],
            "key_listener_error": camera_stage._identifier(report["key_listener_error"], None),
            "marks_dropped": report["marks_dropped"], "recorded_count": len(recorded),
            "recorded_not_reported": max(0, len(recorded) - MAX_REPORTED_MARKS),
            "recorded": camera_stage.report_value(recorded[:MAX_REPORTED_MARKS], withheld),
            "first_frame": None if session.origin_ns is None else session.clock.stamp(session.origin_ns)}


def target_block(report, label):
    """The G10 window rule for ``label`` over the stage report's own intervals; ``void`` says why there is none."""
    block = {"label": label, "rule": "g10_named_in_window", **G10_WINDOW, "found": None,
             "window_start_seconds": None, "named_fraction": None, "longest_gap_seconds": None, "void": None,
             "basis": "bridge_frame_presented_hide_show_and_expiry_lines", "physical_display_observed": False}
    try:
        block.update(camera_stage.named_in_window(report, label, **G10_WINDOW))
    except (ValueError, KeyError, TypeError) as error:
        block["void"] = camera_stage._identifier(str(error), "camera_hud_window_unavailable")
    return block


def exit_code(report, signals=()):
    """0 for a run that ended on its bound or on the wearer's removal with clean cleanup; 128 + the signal for a
    cancelled run (the recorded one, else the helper's supervision's, else SIGINT); else 1."""
    if report["status"] in ("completed", "presence_ended") and (report.get("cleanup") or {}).get("ok") is True:
        return 0
    if report["status"] != "cancelled":
        return 1
    number = signals[0] if signals else ((report.get("source") or {}).get("export") or {}).get("signal")
    return 128 + (number if type(number) is int and 0 < number < 65 else signal.SIGINT)


def run_camera(limits, *, run_scope=None, helper=None, bridge=None, detector=DEFAULT_DETECTOR, detector_factory=None,
               threshold=POC_THRESHOLD, directions=True, orientation="identity", target_label=None, cues=(),
               mark_labels=(), key_fd=None, terminal=None, confirmed=False, validation_only=False, client_env=None,
               extra_args=(), stop=None, signals=None, mode="camera", layout=HUD_CONFIG, region=None, alignment=None,
               presence_watcher=None, on_first_frame=None, pipeline_frames=None, box_look=camera_stage.PLAIN,
               pictures_per_second=0, box_sure=None, glide=1.0, box_strength=False):
    """One bounded camera HUD run; returns the report (the stage's plus this command's blocks). Main thread only.

    ``layout`` is the fixed layout the run draws for (the strip unless the
    box panel is named), ``region`` the ``Region`` the detector is given and
    ``alignment`` the panel's ``Alignment``; the stage and the client are
    built from them, and a device run's ``run_scope`` must have been asked
    for the same, or the sites refuse. ``box_look`` is how the panel's boxes
    are drawn (``camera_stage.BOX_LOOKS``) and ``pictures_per_second`` how
    often at most while they glide from one result to the next (0: each
    result is drawn once), ``glide`` how softly (1: as built); ``box_sure``
    the two scores that part sure boxes, cyan, from unsure ones, white (None:
    all have one colour), and ``box_strength`` whether each name has the
    strength of its match after it. The report says all five.

    ``pipeline_frames`` ends the run once the stage has processed that many frames (``completed``,
    ``max_frames``), the helper's own limits then being only its backstop: the validation's passes, which must not
    depend on how long the host takes to start the path. A device run never names it (refused): it ends on the
    helper's bound, as before.

    ``presence_watcher`` is the watcher the run's presence watch launches.
    A device run always holds the watch (owner decision of 2026-11-25) and
    launches the watcher the checkpoint manifest pins; the validation names
    a stand-in. The stage arms the watch after the record's check and before
    the bridge or the helper is launched: a run whose watch cannot be armed
    ends there, ``presence_watch_not_armed``, and its record is spent.

    ``run_scope`` is the ``RunScope`` of a device run (None in validation,
    where nothing is displayed). ``helper`` and ``bridge`` default to the
    files the checkpoint manifest hashes; the permission sites refuse real
    output with any other. ``confirmed`` is the terminal confirmation's
    result, passed to the helper as its parent's confirmation. Everything
    cheap is checked before the stage runs, because the stage's first act in
    real output after its ``prime`` (which launches nothing and spends
    nothing) is the record check, which consumes the record: the helper
    and the bridge exist, the detector loads, the target label is one of its
    classes, and for a device run the helper's lock directory is one it
    accepts. A refusal by a gate ends ``refused`` with the gate's reason and
    the scope's own; nothing was launched. ``signals`` is the list
    ``guard.cancellation`` records into, for a caller that covers the whole
    run with it: a recorded signal makes the run ``cancelled`` and the report
    is still the run's own.
    """
    if pipeline_frames is not None and not validation_only:
        raise ValueError("camera_hud_pipeline_frames_validation_only")
    cues, mark_labels = marks.check_cues(cues), marks.check_mark_labels(mark_labels)
    helper = pinned(manifest.CAMERA_HELPER) if helper is None else helper
    bridge = (DEFAULT_BRIDGE if validation_only else pinned(manifest.BRIDGE)) if bridge is None else bridge
    if presence_watcher is None and not validation_only:
        presence_watcher = pinned(manifest.PRESENCE_WATCHER)  # No displayed camera run without the watch.
    stop = threading.Event() if stop is None else stop  # The watch sets it; the stage and the helper wait on it.
    clock = marks.Clock()
    seen_frame = []

    def first_frame(frame):
        """Each frame's acquire time to the marks (the cues' origin), and ``on_first_frame()`` once, at the first
        frame the stage took, whatever it held: the headset window learns only that the camera is running."""
        session.first_frame(frame.observed_ns)
        if on_first_frame is not None and not seen_frame:
            seen_frame.append(True)
            on_first_frame()
    session = marks.MarkSession(clock, cues, mark_labels, key_fd, sys.stderr if terminal is None else terminal)
    command = command_block(mode, confirmation=confirmation.OPERATOR_TERMINAL if confirmed else None,
                            seconds_requested=limits.get("max_seconds"), fps_requested=limits.get("fps"),
                            max_frames_requested=limits.get("max_frames"),
                            detector=detector if detector_factory is None else None,
                            camera_data=CAMERA_DATA_STATEMENT)
    signals = [] if signals is None else signals
    source = CameraHelperSource(helper, limits, confirmed=confirmed, extra_args=extra_args,
                                attach_seconds=ATTACH_SECONDS)
    # The strip's client names no layout, so its bridge is launched exactly as it always was.
    client = ObservedFrameClient(bridge, validation_only=validation_only, env=client_env, scope=run_scope,
                                 max_output_seconds=None if validation_only else output_bound(run_scope),
                                 layout=None if layout is HUD_CONFIG else layout,
                                 copied_seconds=COPIED_PICTURES_SECONDS)  # Up to thirty pictures a second, for long.
    refusal = model = None
    try:
        camera_helper.helper_path(helper)
    except SightCircuitError as error:
        refusal = error.reason
    if refusal is None and not bridge_usable(bridge):
        refusal = "overlay_bridge_missing"
    if refusal is None and presence_watcher is not None:
        try:
            camera_helper.helper_path(presence_watcher)
        except SightCircuitError as error:
            refusal = "presence_watcher_" + error.reason.removeprefix("helper_")
    if refusal is None and not validation_only:
        refusal = runtime_dir_refusal()
    if refusal is None:
        try:
            model = detector_factory() if detector_factory is not None else create_detector(detector)
        except Exception:
            refusal = "detector_unavailable"
    if refusal is None and target_label is not None and target_label not in model.classes:
        refusal = "target_label_unknown"

    # No mark is recorded after the ending signal, as in the run without display.
    watch = None if presence_watcher is None else presence.PresenceWatch(
        presence_watcher, limits["max_seconds"], stop, on_signal=session.freeze)
    stage = CameraHudStage(source, model, client, threshold=threshold, directions=directions, orientation=orientation,
                           max_fps=limits["fps"], seconds=limits["max_seconds"], config=layout, region=region,
                           max_frames=0 if pipeline_frames is None else pipeline_frames,
                           alignment=alignment, on_frame=lambda frame: first_frame(frame),
                           target_label=target_label if refusal is None else None, signalled=lambda: bool(signals),
                           watch=watch, box_look=box_look, pictures_per_second=pictures_per_second, box_sure=box_sure,
                           glide=glide, box_strength=box_strength)
    status = invalid = None
    if refusal is not None:
        status = ("error", refusal)
    else:
        session.start()
        try:
            stage.run(stop)
        except ValueError as error:
            if str(error) in (FIXED_HUD_REFUSAL, LAYOUT_REFUSAL, CAMERA_INPUT_REFUSAL):
                status = ("refused", str(error))  # A gate refused: nothing was launched.
                refusal = scope_refusal(run_scope)
            elif str(error).startswith(REPORT_INVALID):
                invalid = str(error)  # The run happened; only its report did not fit.
            else:
                raise
        finally:
            session.stop()
    cleanup = {"source_ok": source.cleanup_ok is True or stage._nothing_launched,
               "bridge_ok": camera_stage.bridge_cleanup_ok(stage._bridge_report, stage.client)}
    cleanup["ok"] = cleanup["source_ok"] and cleanup["bridge_ok"] and (watch is None or watch.cleanup_ok)
    try:
        report = stage.report() if invalid is None else None
    except ValueError as error:
        invalid = str(error)
    if invalid is not None:
        return error_report(camera_stage.REPORT_KIND, mode, invalid, command=command, run_scope=run_scope, cleanup=cleanup)
    if status is not None:
        report.update(status=status[0], reason=status[1])
    elif signals and report["status"] in ("stopped", "cancelled"):
        report.update(status="cancelled", reason="signal")
    command["refusal"] = refusal
    withheld = [report["fields_withheld"]]
    report.update(command=command, scope_record=None if run_scope is None else run_scope.report(),
                  marks=marks_block(session, withheld), timebase=camera_stage.report_value(clock.report(), withheld),
                  target=None if target_label is None or status is not None else target_block(report, target_label))
    report["fields_withheld"] = withheld[0]
    command["exit_code"] = exit_code(report, signals)
    if report["reason"] in REBUILD_HELPER_REASONS or (report.get("source") or {}).get("reason") in REBUILD_HELPER_REASONS:
        command["remedy"] = REMEDY_REBUILD_HELPER
    return finish(report, CAMERA_BLOCKS, mode, run_scope=run_scope, cleanup=cleanup)


# ---- the synthetic rows ---------------------------------------------------------------------------------------------

def run_synthetic_rows(seconds, *, stops=3, stop_seconds=3.0, run_scope=None, bridge=None, confirmed=False,
                       validation_only=False, client_env=None, stop=None, mode="synthetic_rows", boxes=False,
                       targets=False, dwell_seconds=synthetic_targets.DWELL_SECONDS, picture=False,
                       image_id=still_panel.DEFAULT_IMAGE_ID, on_presented=None):
    """One bounded run of counter rows with scheduled stops; returns the report. The camera is never opened.

    With ``boxes`` the same driver draws the orientation scene on the box
    panel (``synthetic_boxes``): the client names that layout and a device
    run's record must name it too. With ``targets`` it draws the alignment
    targets on the panel (``synthetic_targets``), each for ``dwell_seconds``,
    with a stop after each whole cycle (``stops`` is not used). With
    ``picture`` it shows seed image ``image_id`` on the panel
    (``synthetic_picture``); the image is verified when the driver is made, so
    an unknown or tampered one raises before anything is launched. No presence
    watch is held by any: a synthetic run shows nothing that came from a camera.
    """
    bridge = (DEFAULT_BRIDGE if validation_only else pinned(manifest.BRIDGE)) if bridge is None else bridge
    command = command_block(mode, confirmation=confirmation.OPERATOR_TERMINAL if confirmed else None,
                            seconds_requested=seconds, fps_requested=synthetic_rows.UPDATE_HZ, stops_requested=stops)
    client = ObservedFrameClient(bridge, validation_only=validation_only, env=client_env, scope=run_scope,
                                 max_output_seconds=None if validation_only else output_bound(run_scope),
                                 layout=camera_stage.box_layout() if boxes or targets or picture else None)
    if picture:
        try:
            driver = synthetic_picture.SyntheticPicture(client, image_id=image_id, seconds=seconds, stops=stops,
                                                        stop_seconds=stop_seconds)
        except (OSError, ValueError) as error:
            # The picture changed (or went) since the command checked it: refused by name, with nothing launched and
            # the record unspent, as before the typed answer.
            reason = (SEED_IMAGES_MISSING if isinstance(error, FileNotFoundError) else
                      camera_stage._identifier(str(error).split(":")[0], "still_panel_seed_image_unreadable"))
            report = refused_before_start(mode, reason, PICTURE_BLOCKS, synthetic_picture.REPORT_KIND)
            report["command"].update(confirmation=command["confirmation"], seconds_requested=seconds,
                                     fps_requested=synthetic_rows.UPDATE_HZ, stops_requested=stops)
            return finish(report, PICTURE_BLOCKS, mode)
    elif targets:
        driver = synthetic_targets.SyntheticTargets(client, seconds=seconds, dwell_seconds=dwell_seconds,
                                                    stop_seconds=stop_seconds)
        command["stops_requested"] = driver.stops
    else:
        driver = (synthetic_boxes.SyntheticBoxes if boxes else synthetic_rows.SyntheticRows)(
            client, seconds=seconds, stops=stops, stop_seconds=stop_seconds)
    blocks = {**driver.BLOCKS, **COMMAND_BLOCKS}
    on_first_presented(client, on_presented)
    status = None
    if not bridge_usable(bridge):
        status, command["refusal"] = ("error", "overlay_bridge_missing"), "overlay_bridge_missing"
    else:
        try:
            driver.run(stop)
        except ValueError as error:
            if str(error).startswith(REPORT_INVALID):
                pass  # The run happened; its report is asked for again below and replaced there.
            elif str(error) == synthetic_rows.STEP_REFUSAL:
                # The driver's own step is not the one the scope asks for: refused before the record was read.
                status, command["refusal"] = ("refused", str(error)), str(error)
            elif str(error) not in (FIXED_HUD_REFUSAL, LAYOUT_REFUSAL):
                raise
            else:
                status = ("refused", str(error))  # The gate refused: the bridge was not launched.
                client.withdraw()  # A refused run gives its scope back: nothing can start under it later.
                command["refusal"] = scope_refusal(run_scope)
    bridge_ok = camera_stage.bridge_cleanup_ok(driver._bridge_report, client) or driver.bridge_left_on_stop
    cleanup = {"bridge_ok": bridge_ok, "ok": bridge_ok}
    try:
        report = driver.report()
    except ValueError as error:
        if not str(error).startswith(REPORT_INVALID):
            raise
        return error_report(driver.KIND, mode, str(error), command=command, run_scope=run_scope,
                            cleanup=cleanup)
    if status is not None:
        report.update(status=status[0], reason=status[1])
    report.update(command=command, scope_record=None if run_scope is None else run_scope.report())
    command["exit_code"] = 0 if report["complete"] else 1
    recorded = getattr(stop, "recorded", None)
    if recorded and report["status"] == "stopped":  # A signal stopped it: say so, as the camera mode does.
        report.update(status="cancelled", reason="signal")
        command["exit_code"] = 128 + recorded[0]
    return finish(report, blocks, mode, run_scope=run_scope, cleanup=cleanup)


# ---- the alignment from a targets run -------------------------------------------------------------------------------

def solve_alignment(display_path, recognition_path, *, rotation=0, region=None, accept_validation=False):
    """``alignment_solver.solve`` on two report files, with this command's block; offline, nothing is launched."""
    command = command_block("solve_alignment")
    reports, files = {}, {}
    for name, path, limit in (("display", display_path, alignment_solver.MAX_DISPLAY_BYTES),
                              ("recognition", recognition_path, alignment_solver.MAX_RECOGNITION_BYTES)):
        try:
            reports[name], files[name] = alignment_solver.read_report(path, limit)
        except alignment_solver.SolveRefused as refusal:
            reports[name] = {"report_kind": None}
            command["refusal"] = command["refusal"] or f"{name}_report_{refusal}"
    report = alignment_solver.solve(reports["display"], reports["recognition"], rotation=rotation, region=region,
                                    accept_validation=accept_validation, inputs=files)
    if command["refusal"] is not None:
        report.update(status="refused", refusals=[command["refusal"]], targets=[])
    # A rehearsal (validation reports, ``--accept-validation-reports``) ends 0 as a solve does; its status and
    # ``for_scope_record`` say its numbers are not for a scope record.
    command["exit_code"] = 0 if report["status"] in ("solved", "rehearsal_solved") else 1
    report.update(gates.claims())
    report["command"] = command
    return report


# ---- the validate mode ----------------------------------------------------------------------------------------------

def describe_helper(binary):
    """The helper's ``--describe`` record: build facts only, no connect, no camera, no confirmation; or None."""
    try:
        completed = subprocess.run([camera_helper.helper_path(binary), "--describe"], capture_output=True, text=True,
                                   stdin=subprocess.DEVNULL, timeout=DESCRIBE_TIMEOUT_SECONDS)
        lines = [json.loads(line) for line in completed.stdout.splitlines() if line.startswith("{")]
    except (OSError, ValueError, subprocess.TimeoutExpired, SightCircuitError):
        return None
    return next((line for line in lines if isinstance(line, dict) and line.get("event") == "describe"), None)


def _positive(value):
    return type(value) is int and value > 0


def pass_counts(stage):
    """A camera pass's own progress, for its part (``PASS_COUNTS``): the frames its stage processed, the inputs and
    results it dropped as too old, its largest processing time and its ``prime`` before the launch, in ms. Counts
    and timings only."""
    pipeline, timings = stage.get("pipeline") or {}, stage.get("timings") or {}
    return {"frames_processed": pipeline.get("frames_processed"),
            "stale_inputs_skipped": pipeline.get("stale_inputs_skipped"),
            "stale_results_skipped": pipeline.get("stale_results_skipped"),
            "processing_ms_max": (timings.get("processing_ms") or {}).get("max"),
            "prime_ms": (timings.get("prime_ms") or {}).get("max")}


def end_part(bounded):
    """The ``camera_end`` part, from the report of the strip pass the helper's own bound ends (``bounded``).

    ``ok`` only when the run ended as a device run ends: ``completed`` with
    ``max_frames``, the source ``completed`` on the helper's own ``max_frames``
    end, the helper exiting 0 with no signal, its supervision saying the
    termination was neither requested nor forced (``source.export.supervision``),
    the export ``exported`` with exactly ``VALIDATION_END_LIMITS['max_frames']``
    frames, the cleanup good and the watch armed. Each condition is its own:
    the part's table test spoils each alone. Frames sent are reported, not
    required: on a slow start the pass may send none and still pass, as it is
    judged on how it ended.
    """
    frames, cleanup, source = bounded.get("frames") or {}, bounded.get("cleanup") or {}, bounded.get("source") or {}
    export = source.get("export") or {}
    supervision = export.get("supervision") or {}
    part = {"status": bounded["status"], "reason": bounded["reason"], "bridge_mode": bounded.get("bridge_mode"),
            "end_reason": source.get("end_reason"), "helper_exit_code": source.get("helper_exit_code"),
            "export_status": export.get("status"), "export_signal": export.get("signal"),
            "termination_requested": supervision.get("worker_termination_requested"),
            "termination_forced": supervision.get("worker_forced_termination"),
            "frames_exported": export.get("frames_read"), "frames_emitted": source.get("frames_emitted"),
            "frames_sent": frames.get("sent"), "presence_armed": (bounded.get("presence_watch") or {}).get("armed"),
            "source_cleanup_ok": cleanup.get("source_ok"), "bridge_cleanup_ok": cleanup.get("bridge_ok"),
            **pass_counts(bounded)}
    part["ok"] = ((bounded["status"], bounded["reason"]) == ("completed", "max_frames")
                  and source.get("status") == "completed" and part["end_reason"] == "max_frames"
                  and part["helper_exit_code"] == 0 and part["export_signal"] is None
                  and part["termination_requested"] is False and part["termination_forced"] is False
                  and part["export_status"] == "exported"
                  and part["frames_exported"] == VALIDATION_END_LIMITS["max_frames"]
                  and cleanup.get("ok") is True and bounded.get("validation_only") is True
                  and part["presence_armed"] is True)
    return part


def panel_part(boxed, panel):
    """The box panel's validation part, decided from its camera pass's report (``boxed``) and the layout it ran on
    (``panel``) alone: the part ``validate`` reports, with ``ok`` true only when the pass completed clean and its
    boxes block is there and agrees with its frames block."""
    frames, cleanup, source = boxed.get("frames") or {}, boxed.get("cleanup") or {}, boxed.get("source") or {}
    config, counted = boxed.get("config") or {}, boxed.get("boxes")
    counted = counted if isinstance(counted, dict) else {}  # A missing block is a failed part, not an empty one.
    camera_panel = {
        "status": boxed["status"], "reason": boxed["reason"], "bridge_mode": boxed.get("bridge_mode"),
        "layout_id": config.get("hud_config_id"), "update_bytes": config.get("update_bytes"),
        "region_rotation": (boxed.get("view") or {}).get("rotation"),
        "frames_emitted": source.get("frames_emitted"), "frames_sent": frames.get("sent"),
        "frames_between": frames.get("between"), "acknowledged_presented": frames.get("acknowledged_presented"),
        "results_sent": counted.get("results_sent"), "boxes_sent": counted.get("boxes_sent"),
        "labels": [{"label": row["label"], "spells": row["spells"]} for row in (boxed.get("labels") or {}).get("rows", [])],
        "expiries": (boxed.get("frame_expired") or {}).get("count"),
        "tile_already_down": (boxed.get("end") or {}).get("tile_already_down"),
        "presence_armed": (boxed.get("presence_watch") or {}).get("armed"),
        "source_cleanup_ok": cleanup.get("source_ok"), "bridge_cleanup_ok": cleanup.get("bridge_ok"),
        **pass_counts(boxed)}
    camera_panel["ok"] = (
        boxed["status"] == "completed" and cleanup.get("ok") is True and boxed.get("validation_only") is True
        and camera_panel["presence_armed"] is True
        and config.get("hud_config_id") == panel.layout_id
        and config.get("update_bytes") == panel.width_px * panel.height_px * 4
        and (frames.get("sent") or 0) > 0 and frames.get("acknowledged_presented") == frames.get("sent")
        # The boxes block is there and agrees with the frames block: every result the client accepted
        # (``submitted``; the run's last may be withdrawn unwritten when the end comes, so not ``sent``; less the
        # pictures drawn between two results) carried the one scripted box.
        and _positive(counted.get("results_sent"))
        and counted.get("results_sent") == (frames.get("submitted") or 0) - (frames.get("between") or 0)
        and counted.get("boxes_sent") == counted.get("results_sent")
        and counted.get("boxes_selected") == counted.get("results_counted")
        and [row["label"] for row in camera_panel["labels"]] == ["bottle"])
    return camera_panel


# The validation's parts in the report's order, each with the reason the validation gives when it did not pass.
VALIDATION_PARTS = (("camera", "camera_path_failed"), ("camera_panel", "camera_panel_path_failed"),
                    ("camera_end", "camera_end_failed"),
                    ("presence_end", "presence_path_failed"), ("synthetic_rows", "synthetic_rows_failed"),
                    ("synthetic_boxes", "synthetic_boxes_failed"), ("synthetic_targets", "synthetic_targets_failed"),
                    ("synthetic_picture", "synthetic_picture_failed"), ("window_boxes", "window_boxes_failed"),
                    ("window_l_d4", "window_l_d4_failed"), ("window_l_d5", "window_l_d5_failed"),
                    ("window_live", "window_live_failed"),
                    ("window_canary", "window_canary_failed"), ("window_targets", "window_targets_failed"))


def failed_parts(report):
    """The reasons of the validation's parts that did not pass, in the report's order; a part that is missing
    did not pass."""
    return [reason for name, reason in VALIDATION_PARTS if (report.get(name) or {}).get("ok") is not True]


def validate(helper=None, bridge=None):
    """The whole path with nothing real in it: the fake helper, a scripted detector, the validation bridge.

    The helper must say ``backend: fake`` in its ``--describe`` record
    before it is asked to export anything; any other helper is refused
    without being launched for an export, so this mode can never open a
    camera. The fake keeps its lock in ``XDG_RUNTIME_DIR``; it gets a
    temporary one for the run, and the variable is restored afterwards.
    Returns the validation report; ``validated`` when both parts ran clean.
    """
    helper = Path(guard.ROOT) / FAKE_HELPER if helper is None else helper
    bridge = DEFAULT_BRIDGE if bridge is None else bridge
    command = command_block("validate", detector=ValidationDetector.name)
    report = {"report_kind": VALIDATION_KIND, "schema_version": 11, "status": "validation_failed", "reason": None,
              **gates.claims(), "validation_only": True, "images_saved": False, "pixels_in_report": False,
              "camera_opened": False, "command": command, "helper": None, "camera": None, "camera_panel": None,
              "camera_end": None,
              "presence_end": None, "synthetic_rows": None, "synthetic_boxes": None, "synthetic_targets": None,
              "synthetic_picture": None, "window_boxes": None, "window_l_d4": None, "window_l_d5": None,
              "window_live": None, "window_canary": None, "window_targets": None}
    refused = coredump.apply_or_refuse()  # Applied here, as a live run applies it: refused by name when it cannot hold.
    command.update(coredump.status())  # The state after applying, on either path.
    if refused:
        report["reason"] = command["refusal"] = coredump.REFUSAL
        return finish(report, VALIDATION_BLOCKS, "validate")
    described = describe_helper(helper)
    fake = described is not None and described.get("backend") == "fake" and described.get("sdk_release") is None
    report["helper"] = {"backend": camera_stage._identifier((described or {}).get("backend"), None), "fake": fake,
                        "build_dirty": (described or {}).get("build_dirty"),
                        "sdk_release": None if fake else "withheld",
                        "contract": camera_stage._identifier((described or {}).get("contract"), None)}
    if not fake:
        report["reason"] = command["refusal"] = "validate_requires_fake_helper"
        return finish(report, VALIDATION_BLOCKS, "validate")
    if not bridge_usable(bridge):
        report["reason"] = command["refusal"] = "overlay_bridge_missing"
        return finish(report, VALIDATION_BLOCKS, "validate")
    # The fake backend has no camera and no wearer: its parent's confirmation is this check that it is the fake.
    previous = os.environ.get("XDG_RUNTIME_DIR")
    panel = camera_stage.box_layout()  # By what it is, never by its place in the contract's list.
    with tempfile.TemporaryDirectory(prefix="sightcircuit-camera-hud-validate-") as runtime_directory, \
            tempfile.TemporaryDirectory(prefix="sightcircuit-camera-hud-watcher-") as watcher_directory:
        os.environ["XDG_RUNTIME_DIR"] = runtime_directory
        # The presence watcher needs a running SteamVR, which a validation has not: its stand-in speaks the
        # watcher's protocol and nothing else (``presence_standin``). Every camera pass runs with the watch armed.
        standin = presence_standin.install(watcher_directory)
        common = dict(helper=helper, bridge=bridge, detector_factory=ValidationDetector, confirmed=True,
                      validation_only=True, extra_args=VALIDATION_HELPER_ARGS, target_label="bottle", mode="validate")
        try:
            stage = run_camera(VALIDATION_LIMITS, presence_watcher=standin, pipeline_frames=VALIDATION_FRAMES,
                               **common)
            # The same path for the box panel, through a region turned a quarter turn: a megabyte per update, in the
            # app's look. The windows' runs below draw each step's boxes in that step's own.
            boxed = run_camera(VALIDATION_LIMITS, presence_watcher=standin, layout=panel, region=VALIDATION_REGION,
                               pipeline_frames=VALIDATION_FRAMES, alignment=Alignment(),
                               box_look=look_of(LIVE_STEP, panel), pictures_per_second=pictures_of(LIVE_STEP, panel),
                               box_sure=sure_of(LIVE_STEP, panel, LIVE_DETECTOR, LIVE_PICTURES),
                               box_strength=strength_of(LIVE_STEP, panel, LIVE_PICTURES), **common)
            # The strip once more, ended by the helper's own bound, as every device run ends.
            bounded = run_camera(VALIDATION_END_LIMITS, presence_watcher=standin, **common)
            # And a run the watch ends: the stand-in writes SteamVR's standby signal, the tile comes down.
            trigger = Path(watcher_directory) / "standby-now"
            ended = run_camera(VALIDATION_PRESENCE_LIMITS, presence_watcher=presence_standin.install(
                watcher_directory, standby_trigger=trigger),
                **dict(common, detector_factory=lambda: PresenceEndDetector(trigger)))
            # The headset window's flows (item L20), offscreen: each display worker runs on the validation bridge, and
            # each paired flow's camera half on the fake helper with the watcher's stand-in.
            windows = {flow: validate_window(flow, helper, bridge, standin) for flow in display_guide.FLOWS}
        finally:
            if previous is None:
                os.environ.pop("XDG_RUNTIME_DIR", None)
            else:
                os.environ["XDG_RUNTIME_DIR"] = previous
    frames, cleanup, source = stage.get("frames") or {}, stage.get("cleanup") or {}, stage.get("source") or {}
    camera = {"status": stage["status"], "reason": stage["reason"], "bridge_mode": stage.get("bridge_mode"),
              "frames_emitted": source.get("frames_emitted"), "frames_sent": frames.get("sent"),
              "acknowledged_presented": frames.get("acknowledged_presented"),
              "labels": [{"label": row["label"], "spells": row["spells"]} for row in (stage.get("labels") or {}).get("rows", [])],
              "expiries": (stage.get("frame_expired") or {}).get("count"),
              "tile_already_down": (stage.get("end") or {}).get("tile_already_down"),
              "presence_armed": (stage.get("presence_watch") or {}).get("armed"),
              "source_cleanup_ok": cleanup.get("source_ok"), "bridge_cleanup_ok": cleanup.get("bridge_ok"),
              **pass_counts(stage)}
    camera["ok"] = (stage["status"] == "completed" and cleanup.get("ok") is True and stage.get("validation_only") is True
                    and camera["presence_armed"] is True
                    and (frames.get("sent") or 0) > 0 and frames.get("acknowledged_presented") == frames.get("sent")
                    and [row["label"] for row in camera["labels"]] == ["bottle"])
    report["camera"] = camera
    report["camera_panel"] = panel_part(boxed, panel)
    report["camera_end"] = end_part(bounded)
    watch, frames, cleanup = ended.get("presence_watch") or {}, ended.get("frames") or {}, ended.get("cleanup") or {}
    presence_end = {
        "status": ended["status"], "reason": ended["reason"], "bridge_mode": ended.get("bridge_mode"),
        "watcher": "stand_in", "armed": watch.get("armed"), "ended_run": watch.get("ended_run"),
        "ending_signal": watch.get("ending_signal"), "frames_sent": frames.get("sent"),
        "hide_written_after_signal_ms": watch.get("hide_written_after_signal_ms"),
        "bridge_hide_after_signal_ms": watch.get("bridge_hide_after_signal_ms"),
        "tile_already_down": (ended.get("end") or {}).get("tile_already_down"),
        "watcher_cleanup_ok": watch.get("cleanup_ok"), "source_cleanup_ok": cleanup.get("source_ok"),
        "bridge_cleanup_ok": cleanup.get("bridge_ok")}
    # The end is the watch's, by name, and everything is cleaned up. How long the hide took is reported and is
    # not a pass criterion on a loaded runner. The stand-in is asked for the signal only after a frame was
    # answered, so the part does not depend on how long the helper took to start.
    presence_end["ok"] = ((ended["status"], ended["reason"]) == (presence.STATUS_PRESENCE_ENDED, "standby")
                          and ended.get("validation_only") is True and watch.get("armed") is True
                          and watch.get("ended_run") is True and watch.get("ending_signal") == "enter_standby_event"
                          and cleanup.get("ok") is True and watch.get("cleanup_ok") is True)
    report["presence_end"] = presence_end

    def synthetic_part(run, plan):
        updates, stops = run.get("updates") or {}, run.get("stops") or {}
        return {
            "status": run["status"], "reason": run["reason"], "bridge_mode": run.get("bridge_mode"),
            "requested": updates.get("requested"), "acknowledged_presented": updates.get("acknowledged_presented"),
            "stops_reached": stops.get("reached"), "stops_expired": stops.get("expired"),
            "stops_within_bound": stops.get("within_bound"), "bridge_cleanup_ok": (run.get("cleanup") or {}).get("ok"),
            "complete": run.get("complete"),
            # Expiry timing on a loaded CI runner is not a pass criterion here: the stop must be reached and expire.
            "ok": (run["status"] == "completed" and run.get("validation_only") is True
                   and updates.get("acknowledged_presented") == updates.get("requested")
                   and stops.get("expired") == stops.get("reached") == plan["stops"]
                   and (run.get("cleanup") or {}).get("ok") is True)}
    report["synthetic_rows"] = synthetic_part(
        run_synthetic_rows(validation_only=True, bridge=bridge, mode="validate", **VALIDATION_ROWS), VALIDATION_ROWS)
    # The panel's synthetic step: the orientation scene through the same driver, a megabyte per update.
    report["synthetic_boxes"] = synthetic_part(
        run_synthetic_rows(validation_only=True, bridge=bridge, mode="validate", boxes=True, **VALIDATION_BOXES),
        VALIDATION_BOXES)
    # The alignment targets (item B4) through the same driver: the cycle, its stop and the segments block.
    targets_run = run_synthetic_rows(validation_only=True, bridge=bridge, mode="validate", targets=True,
                                     **VALIDATION_TARGETS)
    plan, names = synthetic_targets.targets_schedule(**VALIDATION_TARGETS)
    events = (targets_run.get("segments") or {}).get("events") or []
    part = synthetic_part(targets_run, {"stops": sum(kind == "stop" for kind, _ in plan)})
    part.update(segments=len(events), targets_shown=[event.get("target") for event in events][:8])
    part["ok"] = (part["ok"] and part["targets_shown"] == names[:8] and len(events) == len(names)
                  and all(event.get("presented") == event.get("updates") for event in events))
    report["synthetic_targets"] = part
    # The canary's picture (item L21) through the same driver: the seed picture, each update its bytes, a stop.
    try:
        picture_run = run_synthetic_rows(validation_only=True, bridge=bridge, mode="validate", picture=True,
                                         **VALIDATION_PICTURE)
    except FileNotFoundError:  # The seed images were never fetched here: the reason says what to run.
        picture_run = {"status": "error", "reason": SEED_IMAGES_MISSING}
    except (OSError, ValueError) as error:  # The seed image is not the manifest's: nothing launched.
        picture_run = {"status": "error", "reason": camera_stage._identifier(str(error).split(":")[0],
                                                                             "synthetic_picture_failed")}
    shown = picture_run.get("picture") or {}
    part = synthetic_part(picture_run, VALIDATION_PICTURE)
    first, last = shown.get("first_presented_ns"), shown.get("last_presented_ns")
    span = round((last - first) / 1e6, 3) if type(first) is int and type(last) is int else None
    part.update(seed_id=shown.get("seed_id"), tile_sha256=shown.get("tile_sha256"), presented=shown.get("presented"),
                presented_span_ms=span)
    part["ok"] = (part["ok"] and shown.get("seed_id") == still_panel.DEFAULT_IMAGE_ID
                  and shown.get("presented") == part["requested"] and span is not None and span > 0)
    report["synthetic_picture"] = part
    for flow, name in WINDOW_PARTS.items():
        report[name] = windows[flow]
    failed = failed_parts(report)
    if not failed:
        report["status"] = "validated"
    else:
        report["reason"] = failed[0]
        if failed[0] == "synthetic_picture_failed" and part["reason"] == SEED_IMAGES_MISSING:
            report["reason"] = SEED_IMAGES_MISSING  # The one cause a preparation step fixes: name it.
    command["exit_code"] = 0 if report["status"] == "validated" else 1
    return finish(report, VALIDATION_BLOCKS, "validate")


# ---- the headset window (item L20) ----------------------------------------------------------------------------------

WINDOW_WORKER_FLAG, WINDOW_WORKER_FD_FLAG = "--window-worker", "--window-worker-fd"

# Each with a value; the worker takes none.
WINDOW_ONLY_OPTIONS = ("--hold-start", "--watch-seconds", "--report", "--next-record")
VALIDATION_WINDOW_LIMITS = {"fps": 5, "max_seconds": 10, "max_frames": 50}
# The camera flows' timelines, shrunk to fit the validation's run: the same cues in the same order.
VALIDATION_WINDOW_SCALE = {display_guide.FLOW_L_D4: 0.2, display_guide.FLOW_L_D5: 0.1}


def validation_cues(flow):
    """The flow's timeline at ``VALIDATION_WINDOW_SCALE``: every cue, in order, inside the validation's run."""
    scale = VALIDATION_WINDOW_SCALE.get(flow)
    return () if scale is None else tuple((round(offset * scale), label) for offset, label in display_guide.cues(flow))
VALIDATION_WINDOW_BOXES = {"seconds": 4, "stops": 1, "stop_seconds": 2.0}
# Part 2's displays: long enough that the camera half (the fake helper, ``VALIDATION_CAMERA_SECONDS``) starts after
# the first update and ends inside them.
VALIDATION_WINDOW_PICTURE = {"seconds": 8, "stops": 0, "stop_seconds": 2.0}
VALIDATION_WINDOW_TARGETS = VALIDATION_TARGETS  # The driver's shortest plan: a whole cycle, its stop, one more.
VALIDATION_CAMERA_SECONDS = 3


def worker_arguments(raw, flow):
    """The command line the window's worker prepares its run from: this one less ``--window`` and its options,
    with L-D5's five places as its cues."""
    kept, skip = [], False
    # A paired flow's camera half is the window's, never the display worker's: its options and its opt-in stay here.
    paired = flow in display_guide.PAIRED_FLOWS
    with_value = WINDOW_ONLY_OPTIONS + (CAMERA_HALF_OPTIONS if paired else ())
    for token in raw:
        if skip:
            skip = False
            continue
        if token == "--window" or (paired and token == "--allow-camera-input"):
            continue
        if token in with_value:
            skip = True
            continue
        if any(token.startswith(option + "=") for option in with_value):
            continue
        kept.append(str(token))
    for cue in display_guide.cue_arguments(flow):
        kept += ["--cue", cue]
    return kept


class CueRelay:
    """The camera run's cue announcements (``marks.MarkSession``'s ``CUE label`` lines) as the worker's cue events.

    Only a label of the closed vocabulary passes; any other text is dropped.
    """

    def __init__(self, emit):
        self.emit = emit

    def write(self, text):
        for line in str(text).splitlines():
            parts = line.strip("\a ").split()
            if len(parts) == 2 and parts[0] == "CUE" and parts[1] in marks.VOCABULARY:
                self.emit({"event": "cue", "label": parts[1]})

    def flush(self):
        pass


def window_worker_main(descriptor, stdin=None, stdout=None):
    """``--window-worker``: one run for the headset window that launched this process.

    Refused, with nothing read and nothing launched, unless the window's
    token is handed over on the inherited descriptor (``window_worker``).
    The first line on stdin is the run: ``{"argv": [...]}``, prepared by
    ``prepare`` exactly as the terminal path prepares it, or for
    ``--validate`` ``{"validation": FLOW, ...}``, which runs only on the
    validation bridge. A later ``{"stop": true}``, or the end of stdin, is
    the window's Stop. On stdout: ``{"event": "cue", "label": L}`` for each
    cue the camera run announces, and at the end the report.
    """
    import json as json_module
    stdin = sys.stdin if stdin is None else stdin
    stdout = sys.stdout if stdout is None else stdout
    lock = threading.Lock()
    token = window_worker.worker_handshake(descriptor)

    def emit(record):
        with lock:
            stdout.write(json_module.dumps(dict(record, token=token)) + "\n")
            stdout.flush()
    unstarted = refused_before_start("window", "window_worker_not_launched_by_window", ERROR_BLOCKS,
                                     "camera_hud_window_worker")
    if token is None:
        emit({"event": "report", "report": unstarted})
        return 1
    window_stop = threading.Event()
    try:
        spec = json_module.loads(stdin.readline())
        if not isinstance(spec, dict):
            raise ValueError("spec")
        if "validation" in spec:
            run, prepared = validation_window_run(spec), validation_prepared(spec["validation"])
        else:
            parser = build_parser()
            args = parser.parse_args([str(item) for item in spec["argv"]])
            if args.window or args.app or args.validate or args.solve_alignment is not None:
                raise ValueError("not a device run")
            prepared = prepare(parser, args)
            display_guide.flow_for(prepared)

            def run(recorded, relay, stop, presented, scopes):
                return prepared.execute(recorded, window_stop=stop, cue_output=relay,
                                        confirmed_by=confirmation.OPERATOR_WINDOW, on_presented=presented,
                                        scopes=scopes)
    except (ValueError, KeyError, TypeError, SystemExit):
        unstarted.update(reason="window_worker_arguments_invalid")
        unstarted["command"]["refusal"] = "window_worker_arguments_invalid"
        emit({"event": "report", "report": unstarted})
        return 1

    def listen():
        try:
            for line in stdin:
                try:
                    message = json_module.loads(line)
                except ValueError:
                    continue
                if isinstance(message, dict) and message.get("stop"):
                    break
        finally:
            window_stop.set()  # A stop line, or the window is gone.
    threading.Thread(target=listen, name="camera-hud-window-worker-input", daemon=True).start()
    relay, scopes = CueRelay(emit), []

    def presented(label):
        emit({"event": "display", "label": label})
    with guard.cancellation() as recorded:
        try:
            report = run(recorded, relay, window_stop, presented, scopes)
        except Exception as error:  # Whatever went wrong, the window gets a report on the mode's own schema.
            report = refused_before_start(prepared.mode, display_guide.WORKER_FAILED, prepared.blocks, prepared.kind)
            report.update(error_type=camera_stage._identifier(type(error).__name__, None))
            report["command"].update(refusal=None, confirmation=confirmation.OPERATOR_WINDOW)
            if scopes and "scope_record" in report:  # The scope the run did establish, spent or not.
                report["scope_record"] = scopes[-1].report()
        emit({"event": "report", "report": report})
    return 0


def validation_window_run(spec):
    """The run of a ``--validate`` window flow: the validation bridge and the fake helper, nothing displayed."""
    flow = spec["validation"]
    if flow not in display_guide.FLOWS:
        raise ValueError("flow")
    helper, bridge, standin = spec["helper"], spec["bridge"], spec["standin"]

    def run(recorded, relay, window_stop, presented, _scopes):
        if flow in (display_guide.FLOW_BOXES, *display_guide.PAIRED_FLOWS):
            options = {display_guide.FLOW_BOXES: dict(boxes=True, **VALIDATION_WINDOW_BOXES),
                       display_guide.FLOW_CANARY: dict(picture=True, **VALIDATION_WINDOW_PICTURE),
                       display_guide.FLOW_TARGETS: dict(targets=True, **VALIDATION_WINDOW_TARGETS)}[flow]
            report = run_synthetic_rows(validation_only=True, bridge=bridge, mode="validate",
                                        stop=RecordedStop(recorded, window_stop),
                                        on_presented=lambda: presented("first_presented"), **options)
        else:
            step, panel = display_guide.STEP_OF[flow], camera_stage.box_layout()
            with relayed_stop(recorded, window_stop) as stop:
                report = run_camera(VALIDATION_WINDOW_LIMITS, helper=helper, bridge=bridge,
                                    detector_factory=ValidationDetector, confirmed=True, validation_only=True,
                                    extra_args=VALIDATION_HELPER_ARGS, mode="validate",
                                    target_label=None if flow == display_guide.FLOW_LIVE else "bottle",
                                    presence_watcher=standin, layout=panel,
                                    region=VALIDATION_REGION, alignment=Alignment(),
                                    box_look=look_of(step, panel), pictures_per_second=pictures_of(step, panel),
                                    box_sure=sure_of(step, panel, LIVE_DETECTOR, LIVE_PICTURES),
                                    box_strength=strength_of(step, panel, LIVE_PICTURES),
                                    cues=validation_cues(flow), on_first_frame=lambda: presented("first_frame"),
                                    terminal=relay, stop=stop, signals=recorded)
        return window_ended(report, window_stop, confirmation.OPERATOR_WINDOW)
    return run


VALIDATION_WINDOW_TIMING = {"guard_seconds": 0.3, "start_dwell_seconds": 0.5, "close_dwell_seconds": 0.3}
VALIDATION_WINDOW_WATCH_SECONDS = 0.5


def validation_prepared(flow):
    """What a device mode's checks would give for ``flow``, for the window's validation: its notices and bounds."""
    if flow == display_guide.FLOW_BOXES:
        return Prepared(mode="validate", blocks=SYNTHETIC_BLOCKS, kind=synthetic_boxes.REPORT_KIND,
                        notices=(confirmation.SYNTHETIC_BOXES_NOTICE,),
                        bounds=confirmation.synthetic_bounds(VALIDATION_WINDOW_BOXES["seconds"],
                                                             synthetic_rows.UPDATE_HZ),
                        ask=None, execute=None, synthetic="--synthetic-boxes",
                        seconds=VALIDATION_WINDOW_BOXES["seconds"], cues=(), step=None, layout_id=None)
    if flow in display_guide.PAIRED_FLOWS:
        picture = flow == display_guide.FLOW_CANARY
        plan = VALIDATION_WINDOW_PICTURE if picture else VALIDATION_WINDOW_TARGETS
        return Prepared(mode="validate", blocks=PICTURE_BLOCKS if picture else TARGETS_BLOCKS,
                        kind=synthetic_picture.REPORT_KIND if picture else synthetic_targets.REPORT_KIND,
                        notices=(confirmation.SYNTHETIC_PICTURE_NOTICE if picture
                                 else confirmation.SYNTHETIC_TARGETS_NOTICE,),
                        bounds=confirmation.synthetic_bounds(plan["seconds"], synthetic_rows.UPDATE_HZ),
                        ask=None, execute=None, synthetic=display_guide.PAIRED[flow][0], seconds=plan["seconds"],
                        cues=(), step=None, layout_id=None)
    return Prepared(mode="validate", blocks=CAMERA_BLOCKS, kind=camera_stage.REPORT_KIND,
                    notices=(contract.EXPORT_NOTICE, confirmation.BOX_DISPLAY_NOTICE),
                    bounds=confirmation.camera_bounds(VALIDATION_WINDOW_LIMITS, (camera_helper.LEFT_CAMERA,)),
                    ask=None, execute=None, synthetic=None, seconds=VALIDATION_WINDOW_LIMITS["max_seconds"],
                    cues=(), step=display_guide.STEP_OF[flow], layout_id=camera_stage.box_layout().layout_id)


def validate_window(flow, helper, bridge, standin):
    """One window flow for ``--validate``: the window offscreen, its worker on the validation bridge; its part."""
    try:
        from sightcircuit.hud import display_window
    except ImportError:
        keys = PAIRED_PART if flow in display_guide.PAIRED_FLOWS else WINDOW_PART
        return {**dict.fromkeys(keys), "status": "error", "flow": flow, "ok": False, "reason": "window_needs_pyside6"}
    # Forced, as camera_guide's validation forces it: whatever the environment names, nothing is put on a display.
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    prepared = validation_prepared(flow)
    paired = flow in display_guide.PAIRED_FLOWS
    with tempfile.TemporaryDirectory(prefix="sightcircuit-camera-hud-paired-") as directory:
        camera = None if not paired else camera_half_config(
            flow, {"region": None, "rotation": 0, "seconds": VALIDATION_CAMERA_SECONDS},
            Path(directory) / "camera.json", helper=helper, watcher=standin, validation=True,
            helper_args=(*guided_run.VALIDATION_HELPER_ARGS, "export_nv12"), scale=guided_run.VALIDATION_SCALE,
            guard_seconds=guided_run.VALIDATION_GUARD_SECONDS)
        config = window_config(prepared, flow, [], watch_seconds=VALIDATION_WINDOW_WATCH_SECONDS, camera=camera,
                               spec={"validation": flow, "helper": str(helper), "bridge": str(bridge),
                                     "standin": str(standin)}, settle_scale=VALIDATION_WINDOW_SCALE.get(flow, 1.0),
                               **VALIDATION_WINDOW_TIMING)
        part = run_validation_window(display_window, config, flow)
        if paired:
            part = paired_part(part, config, camera)
    return part


def paired_part(part, config, camera):
    """A paired flow's validation part: the window's own checks, and the camera half's report saved apart, started
    after the display's first update, ended on its bound, with the canary's counts or the solver's result."""
    saved = guided_run.saved(camera) or {}
    window = (part.pop("_report", None) or {}).get("window") or {}
    paired = window.get("paired") or {}
    guide = saved.get("guide") or {}
    started, first = paired.get("camera_started_ns"), window.get("first_presented_ns")
    canary, alignment = paired.get("canary"), paired.get("alignment")
    part.update(camera_status=saved.get("status"), camera_script=guide.get("script"),
                camera_report_saved=(paired.get("camera_report") or {}).get("saved"),
                camera_validation_only=guide.get("validation_only"),
                camera_presence_armed=(saved.get("presence_watch") or {}).get("armed"),
                camera_started_after_display=(type(started) is int and type(first) is int and started >= first),
                ended_pair=paired.get("ended_pair"),
                canary_frames=None if not isinstance(canary, dict) else canary.get("frames"),
                alignment_status=None if not isinstance(alignment, dict) else alignment.get("status"))
    flow = config.flow
    part["ok"] = (part["ok"] and part["camera_status"] == "recognized" and part["camera_report_saved"] is True
                  and part["camera_script"] == display_guide.PAIRED[flow][1] and part["camera_validation_only"] is True
                  and part["camera_presence_armed"] is True
                  and part["camera_started_after_display"] is True
                  and part["ended_pair"] == display_guide.PAIR_ENDED_TOGETHER
                  and (flow != display_guide.FLOW_CANARY or (part["canary_frames"] or 0) > 0)
                  and (flow != display_guide.FLOW_TARGETS or part["alignment_status"] in ("refused", "rehearsal_solved")))
    return part


def run_validation_window(display_window, config, flow):
    """Drive one validation window and make its part (``WINDOW_PART``); the final report rides along as
    ``_report`` for a paired flow's further checks."""
    view = None
    if flow == display_guide.FLOW_LIVE:  # The app's own window (item L33).
        from sightcircuit.hud.app_window import view
    try:
        report = display_window.drive_validation(config, pause_watch=flow == display_guide.FLOW_L_D4, view=view)
    except ImportError:  # No Qt here (the decoder-only environment): the window's parts cannot run, by name.
        return {**dict.fromkeys(WINDOW_PART), "status": "error", "flow": flow, "ok": False,
                "reason": "window_needs_pyside6"}
    except (TimeoutError, RuntimeError, OSError) as error:
        return {**dict.fromkeys(WINDOW_PART), "status": "error", "flow": flow, "ok": False,
                "reason": camera_stage._identifier(str(error), "window_flow_failed")}
    block = report.get("window") or {}
    watch = block.get("watch") or {}
    part = {"status": report.get("status"), "reason": report.get("reason"), "flow": block.get("flow"),
            "ended_by": block.get("ended_by"), "confirmation": block.get("confirmation"),
            "answers_recorded": block.get("answers_recorded"), "cues_shown": len(block.get("cues_shown") or []),
            "watch_state": watch.get("state"), "complete": report.get("complete")}
    timeline = display_guide.TIMELINES.get(flow, ())
    expected_answers = len(display_guide.FLOW_QUESTIONS[flow]) + sum(1 for entry in timeline if entry[3])
    part["ok"] = (part["status"] == "completed" and part["flow"] == flow and part["ended_by"] == "run"
                  and part["confirmation"] == confirmation.OPERATOR_WINDOW
                  and (report.get("command") or {}).get("confirmation") == confirmation.OPERATOR_WINDOW
                  and part["answers_recorded"] == expected_answers and part["watch_state"] == "held"
                  and part["cues_shown"] == len(timeline)
                  and "unanswered" not in (block.get("final_answers") or {}).values()
                  and (flow != display_guide.FLOW_L_D4 or len(watch.get("pauses") or []) == 1))
    if flow in display_guide.PAIRED_FLOWS:
        part["_report"] = report
    return part


def window_blocks(blocks):
    return {**blocks, "window": (*display_guide.WINDOW_KEYS, display_guide.RUN_GUARD)}


# ---- part 2: the camera half beside the display (item L20, part 2) -----------------------------------------------------

CAMERA_HALF_OPTIONS = ("--camera-report", "--camera-seconds", "--camera-region", "--camera-rotation")


class CameraHalf:
    """The camera half of a paired window flow: ``camera_guide``'s camera run without display, beside the display.

    It is that command's own worker (``camera_guide --worker``, a separate
    process that forbids core files first, runs ``camera_recognize.recognize``
    within that command's bounds, at most 30 s and 300 frames, arms the
    presence watch before the helper is launched and refuses to read the
    camera if the watch cannot be armed), launched by the headset window
    with a token as ``camera_guide``'s window launches it, and told the same
    things: the run (``guided_run.Config.spec``, with the manifest's own
    digests of the helper and the watcher, so that a file that differs from
    them at the launch is refused), the script's marks and a stop. It opens no
    display and never reaches the bridge. Its report is ``camera_guide``'s,
    with that command's ``guide`` block, saved to its own file
    (``--camera-report``) when the window ends; the solver and the canary's
    reading take it as it is. During the run the window shows ``Guide.view``'s
    instruction, a function of the script, the camera reader's ready time and
    the clock, and once the camera run has ended one line saying so; nothing
    the camera run detects is shown or saved by the window before both runs
    have ended.
    """
    WAIT_TEXT = guided_run.INTERRUPTED_TEXT  # camera_guide's words while a helper not proven ended runs out its bound.

    def __init__(self, config, flow, *, worker_factory=None, clock=time.monotonic_ns,
                 patience_seconds=guided_run.WORKER_PATIENCE_SECONDS):
        self.config, self.flow, self.clock = config, flow, clock
        self.worker_factory = worker_factory or (lambda spec, on_event: guided_run.Worker(
            spec, on_event, env=config.worker_env))
        self.patience_ns = int(patience_seconds * 1e9)
        self.worker = self.guide = self.report = self.solution = None
        self.started = self.done = False
        self.started_ns = self.ready_ns = self.stop_ns = self.terminated_ns = self.deadline_ns = None
        self.helper_gone_ns = None
        self.write_error = None  # Why the camera report could not be written, when it could not.

    def start(self, on_event, now_ns):
        """Launch the camera run (once). A launch that fails reaches ``on_event`` as the run's report."""
        if self.started:
            return
        config = self.config
        self.started, self.started_ns = True, now_ns
        self.guide = guidance.Guide(config.script, config.limits["max_seconds"], started_ns=now_ns,
                                    target=config.target, scale=config.scale, guard_ms=config.guard_seconds * 1000)
        arming = guided_run.arming_seconds(config)
        self.deadline_ns = now_ns + int((config.limits["max_seconds"] + guided_run.RUN_MARGIN_SECONDS + arming) * 1e9)
        # As camera_guide's window: a helper whose worker gave no proof of its end is gone by its own bound by then.
        self.helper_gone_ns = now_ns + int(
            (config.limits["max_seconds"] + guided_run.HELPER_GONE_MARGIN_SECONDS + arming) * 1e9)
        try:
            self.worker = self.worker_factory(config.spec(), on_event)
            self.worker.start()
        except (OSError, ValueError) as error:
            self.worker = None
            on_event(("report", dict(guided_run.unstarted_report(config, "guide_worker_not_started"),
                                     confirmation=confirmation.OPERATOR_WINDOW, error=str(error)[:1024])))

    def on_event(self, event, now_ns):
        """The worker's event; True once the half has ended (its report, or its end without one)."""
        if self.done or not self.started:
            return False
        if event[0] == "ready":
            self.ready_ns = event[1]
            self.guide.ready(event[1])
            return False
        if event[0] == "report":
            report = event[1] if isinstance(event[1], dict) else guided_run.interrupted_report(
                self.config, "guide_worker_ended_without_report")
            self.end(report)
            return True
        return False

    def end(self, report, join_seconds=None):
        self.report, self.done = report, True
        if self.guide is not None:
            self.guide.stop()
        if self.worker is not None:
            if join_seconds is None:
                self.worker.close()
            else:
                self.worker.close(join_seconds=join_seconds)

    def clean(self):
        """Whether the half's report confirms the helper's end (``camera_guide``'s rule)."""
        return isinstance(self.report, dict) and guidance.clean_shutdown(self.report)

    def ended_well(self):
        """Whether the half ended on its own, recognized, with the helper's end confirmed: anything else ends both."""
        return self.clean() and self.report.get("status") == "recognized"

    def waiting_for_helper(self, now_ns):
        """Whether the pages after the run wait: the half was started, its helper's end is not confirmed, and the
        helper's own bound has not certainly passed."""
        return (self.started and self.done and not self.clean() and self.helper_gone_ns is not None
                and now_ns < self.helper_gone_ns)

    def instruction(self, now_ns):
        return self.guide.view(now_ns).instruction if self.guide is not None else ""

    def tick(self, now_ns):
        """The script's marks, and the worker's deadlines; True when this tick ended the half (an unresponsive worker)."""
        if not self.started or self.done or self.worker is None:
            return False
        for label, monotonic_ns in self.guide.advance(now_ns):
            self.worker.mark(label, monotonic_ns)
        if self.stop_ns is None and now_ns > self.deadline_ns:
            self.stop(now_ns)
        elif self.stop_ns is not None and self.terminated_ns is None and now_ns > self.stop_ns + self.patience_ns:
            self.terminated_ns = now_ns
            self.worker.terminate()
        elif self.terminated_ns is not None and now_ns > self.terminated_ns + self.patience_ns:
            self.give_up()
            return True
        return False

    def stop(self, now_ns):
        if self.started and not self.done and self.stop_ns is None and self.worker is not None:
            self.stop_ns = now_ns
            self.guide.stop()
            self.worker.stop()

    def give_up(self):
        """A worker that answered neither its stop nor SIGTERM: its report stands as interrupted, the helper's end not
        confirmed. As in ``camera_guide``'s window the worker is never killed: its helper ends on its own bound. The
        reader thread is not waited for, so the display's stop goes out in the same tick."""
        if self.started and not self.done:  # Its stop and SIGTERM were sent before: nothing more is sent.
            self.end(guided_run.interrupted_report(self.config, "guide_worker_unresponsive"), join_seconds=0)

    def not_started(self):
        """The display half ended before the camera half was started: nothing was launched for it."""
        if not self.done:
            self.end(guided_run.unstarted_report(self.config, display_guide.CAMERA_NOT_STARTED))

    def guide_ended_by(self, ended_by):
        """The ``guide`` block's end, in ``camera_guide``'s words: Stop, a signal or a closed window as such when the
        window ended that way and stopped the half; otherwise the helper's own end (``helper``), as camera_guide
        says of a run it did not stop, whatever else ended the display."""
        if not self.started:
            return guidance.ENDED_NOT_STARTED if ended_by != display_guide.ENDED_HOLD_TIMEOUT else \
                guidance.ENDED_HOLD_TIMEOUT
        if self.stop_ns is None:
            return guidance.ENDED_HELPER
        return {display_guide.ENDED_STOP: guidance.ENDED_STOP, display_guide.ENDED_SIGNAL: guidance.ENDED_SIGNAL,
                display_guide.ENDED_CLOSED: guidance.ENDED_WINDOW_CLOSED}.get(ended_by, guidance.ENDED_HELPER)

    def finish(self, display_report, *, watch, starting_state, ended_by, ended_pair, started_ns):
        """Save the camera half's report to its own file and return the window's ``paired`` block.

        The watch is the window's (``watch``: its required seconds, 10 or 30, and what it counted): the ``guide``
        block says it was held once its count began, the seconds counted, and that it was completed only when it
        was answered after counting the window's whole length; its required seconds are the window's.
        """
        config = self.config
        if not self.done:  # The window ended under the half (closed, signalled): it is stopped, its end unconfirmed.
            if self.started:
                self.stop(self.clock())
                self.end(guided_run.interrupted_report(config, "guide_window_ended_during_run"), join_seconds=0)
            else:
                self.not_started()
        report = self.report
        anchor = (report.get("timebase") or {}).get("anchor") if isinstance(report.get("timebase"), dict) else None
        run_clock = None if anchor is None else marks.Clock(anchor["monotonic_ns"], anchor["utc_ns"])
        counted = watch.get("seconds_counted")
        answered = watch.get("state") == guidance.WATCH_HELD and watch.get("answer") is not None
        observations = {"starting_state": starting_state, "passthrough_after": watch.get("answer"),
                        "headset": guidance.HEADSET_NOT_ASKED, "watch_seconds_elapsed": counted,
                        "watch_completed": bool(answered and counted is not None and counted >= watch.get("seconds"))}
        report["guide"] = guidance.guide_block(
            self.guide, script=config.script, started=self.started, ended_by=self.guide_ended_by(ended_by),
            observations=observations, validation_only=config.validation,
            watch=guidance.WATCH_HELD if counted is not None else guidance.WATCH_NOT_STARTED,
            limits_ms={"late_frame_limit_ms": config.late_frame_limit_ms,
                       "removal_end_limit_ms": config.removal_end_limit_ms},
            clock=run_clock, recorded_marks=(report.get("marks") or {}).get("recorded") or (),
            started_ns=self.started_ns)
        report["guide"]["watch_seconds_required"] = watch.get("seconds")  # The window's watch, 10 or 30 s.
        report["guide"]["worker_lines_dropped"] = 0 if self.worker is None else getattr(self.worker, "unexpected_lines", 0)
        report["guide"]["paired_with"] = {"flow": self.flow, "step": display_guide.STEP_OF[self.flow],
                                          "display_start_ns": started_ns}
        data_block = report.setdefault("camera_data", {})
        if isinstance(data_block.get("statement"), str):  # Written where the operator named it: --camera-report.
            data_block["statement"] = data_block["statement"].replace("names with --report", "names with --camera-report")
        data_block.update(report_saved_by_operator=True, report_path=str(config.report_path))
        saved, digest, size = True, None, None
        try:
            recognition_report.write_report(config.report_path, report)
            data = Path(config.report_path).read_bytes()
            digest, size = hashlib.sha256(data).hexdigest(), len(data)
        except (OSError, ValueError) as error:
            saved, self.write_error = False, str(error)[:512] or type(error).__name__
            data_block.update(report_saved_by_operator=False, report_path=None)
            report["exit_code"] = 1
        target = display_guide.PAIRED[self.flow][2]
        canary = alignment = None
        if not self.clean():
            pass  # The helper's end is not confirmed: no counts and no solve are made from what it reported.
        elif self.flow == display_guide.FLOW_CANARY:
            canary = display_guide.canary_counts(display_report, report, target)
        elif isinstance(display_report, dict):
            region = config.region if config.region is not None else regions.WHOLE
            try:
                solution = alignment_solver.solve(display_report, report, rotation=config.rotation, region=region,
                                                  accept_validation=config.validation,
                                                  inputs={"recognition": {"sha256": digest, "bytes": size}})
            except ValueError as error:
                solution = {"status": "refused", "refusals": [camera_stage._identifier(str(error), "solve_failed")]}
            self.solution = solution
            alignment = display_guide.alignment_summary(solution, region, config.rotation)
        derived = canary is not None or alignment is not None
        return {"camera_script": config.script, "camera_target": target,
                "camera_report": {"saved": saved, "sha256": digest, "bytes": size,
                                  "status": camera_stage._identifier(report.get("status"), None),
                                  "reason": camera_stage._identifier(report.get("reason"), None),
                                  "cleanup_ok": report.get("cleanup_ok") if type(report.get("cleanup_ok")) is bool
                                  else None, "helper_launched": display_guide.helper_launched(report)},
                "camera_started_ns": self.started_ns, "camera_ready_ns": self.ready_ns, "ended_pair": ended_pair,
                "canary": canary, "alignment": alignment, "camera_derived": derived,
                "camera_data": display_guide.PAIRED_CAMERA_DATA[self.flow] if derived else None}


def camera_half_config(flow, args, report_path, *, helper, watcher, validation=False, helper_args=(), scale=1.0,
                       env=None, helper_sha256=None, watcher_sha256=None, **timing):
    """``guided_run.Config`` for a paired flow's camera half: the flow's script and target, that command's
    bounds (``guided_run.run_limits``: at most 30 s and 300 frames), the left camera, the region and rotation, and
    the helper's and the watcher's expected SHA-256: on the device path the manifest's own pins (``paired_camera``),
    for ``--validate`` the files' digests taken now."""
    _, script, target = display_guide.PAIRED[flow]
    region = None
    if args["region"] is not None or args["rotation"]:
        region = regions.Region(*(regions.WHOLE if args["region"] is None else args["region"]),
                                rotation=args["rotation"]).fractions
    return guided_run.Config(script=script, helper=str(helper), report_path=Path(report_path),
                               limits=guided_run.run_limits(script, args["seconds"]), target=target,
                               helper_args=tuple(helper_args), validation=validation, presence_watcher=str(watcher),
                               region=region, rotation=args["rotation"], scale=scale, worker_env=dict(env or {}),
                               helper_sha256=helper_sha256 or file_sha256(helper),
                               presence_watcher_sha256=watcher_sha256 or file_sha256(watcher),
                               **timing)


def file_sha256(path):
    """The SHA-256 of the file at ``path``, read once now."""
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def window_config(prepared, flow, worker_argv, *, hold=None, watch_seconds=display_guide.DEFAULT_WATCH_SECONDS,
                  spec=None, env=None, camera=None, **timing):
    """The headset window's configuration for a checked device mode: its notices in their window variants, its
    bounds, the worker's command line, and the command's own report for a run that never started."""
    from sightcircuit.hud import display_window
    blocks = window_blocks(prepared.blocks)

    def unstarted(reason):
        return refused_before_start(prepared.mode, reason, prepared.blocks, prepared.kind)

    def finish_window(report, block, reason):
        """The window's final report: the worker's own report with the window's block when it fits the mode's
        schema; else a report of the window's, status ``error``, that keeps the block and names why (``reason``,
        or ``window_worker_report_invalid`` with the worker's own status and reason in the command block)."""
        # A paired run (item L20 part 2): the camera was opened when the camera half's helper was launched for the
        # export (``paired.camera_report.helper_launched``, from the camera report), not when the half was merely
        # started; the panel showed nothing camera-derived (``camera_derived`` stays about the panel, false).
        # An end the window cannot see into counts as opened: the helper's ready was accepted, or the half was started
        # and its end is unconfirmed (a worker that gave no report, was given up on, or the window ended under it).
        paired = block.get("paired") if isinstance(block.get("paired"), dict) else {}
        camera_report = paired.get("camera_report") if isinstance(paired.get("camera_report"), dict) else {}
        opened = (camera_report.get("helper_launched") is True or paired.get("camera_ready_ns") is not None
                  or (paired.get("camera_started_ns") is not None and camera_report.get("cleanup_ok") is False))
        if report is not None and reason is None:
            # The run's start-up, from its own report (the bridge's ready and the first frame after its launch).
            report = {**report, "window": {**block, "start_up": display_guide.start_up(report)}}
            if opened and "camera_opened" in report:
                report["camera_opened"] = True
            if block.get("started_ns") is not None and isinstance(report.get("command"), dict):
                report["command"] = {**report["command"], "confirmation": confirmation.OPERATOR_WINDOW}
            try:
                return camera_stage.check_report(report, blocks, MAX_REPORT_BYTES)
            except ValueError:
                reason = display_guide.WORKER_REPORT_INVALID
        fallback = unstarted(reason or display_guide.WORKER_NO_REPORT)
        fallback["window"] = block
        if opened and "camera_opened" in fallback:
            fallback["camera_opened"] = True
        command = fallback["command"]
        command.update(confirmation=confirmation.OPERATOR_WINDOW if block.get("started_ns") is not None else None,
                       refusal=None if block.get("started_ns") is not None else command.get("refusal"))
        if report is not None:  # What the worker said, as far as it is an identifier: never prose, never a value.
            worker = report.get("command") if isinstance(report.get("command"), dict) else {}
            command["refusal"] = camera_stage._identifier(report.get("reason"), None) or command["refusal"]
            command["exit_code"] = 1 if type(worker.get("exit_code")) is not int else max(1, worker["exit_code"])
        return finish(fallback, blocks, prepared.mode)
    run_seconds = prepared.seconds + (SYNTHETIC_ALLOWANCE_SECONDS if prepared.synthetic else ATTACH_SECONDS)
    pages, bounds, companion, prefix = window_notices(prepared.notices), prepared.bounds, None, "Bounds: "
    if camera is not None:
        # Part 2: the camera half's export notice first (ending with Next), then the paired page derived from the
        # display's approved notice (``confirmation.paired_window_notice``, approved by the owner on 2026-12-01), with both runs'
        # bounds on one line that names them.
        (notice,) = prepared.notices
        pages = (confirmation.window_notice(contract.EXPORT_NOTICE, last=False),
                 confirmation.paired_window_notice(notice))
        bounds = confirmation.paired_bounds(bounds, confirmation.camera_bounds(camera.limits, (camera.camera,)))
        companion, prefix = CameraHalf(camera, flow), ""
    return display_window.Config(
        flow=flow, notices=pages, companion=companion, bounds_prefix=prefix,
        bounds=bounds, spec={"argv": worker_argv} if spec is None else spec,
        worker_command=[sys.executable, str(Path(__file__).resolve()), WINDOW_WORKER_FLAG],
        unstarted=unstarted, finish=finish_window, hold_start=hold, watch_seconds=watch_seconds,
        run_seconds=run_seconds, plan_seconds=prepared.seconds, worker_env=dict(env or {}), **timing)


def window_notices(notices):
    """The window's pages: each notice in its window variant, every page but the last ending its export notice
    with Next, the last with Start."""
    return tuple(confirmation.window_notice(notice, last=index == len(notices) - 1)
                 for index, notice in enumerate(notices))


def run_in_window(args, prepared, flow, worker_argv, hold, camera=None):
    """``--window``: the headset window in front of the run (with ``camera``, the camera half beside it); its final
    report."""
    from sightcircuit.hud import display_window
    config = window_config(prepared, flow, worker_argv, hold=hold, camera=camera,
                           watch_seconds=(display_guide.DEFAULT_WATCH_SECONDS if args.watch_seconds is None
                                          else args.watch_seconds))
    report = display_window.run_window(config)
    return camera_report_kept(report, config.companion)


MAX_NEXT_RECORDS = 9  # Further approvals one app window takes: ten runs in all.


def with_record(raw, path):
    """The command line ``raw`` with its ``--scope-record`` naming ``path``."""
    changed, take = [], False
    for token in raw:
        if take:
            changed.append(str(path))
        elif token.startswith("--scope-record="):
            changed.append(f"--scope-record={path}")
        else:
            changed.append(token)
        take = token == "--scope-record" and not take
    return changed


def run_report_path(path, index):
    """Where the app window's run ``index`` (0 first) saves its report: ``--report``, then beside it ``-2``, ``-3``."""
    path = Path(path)
    return path if index == 0 else path.with_name(f"{path.stem}-{index + 1}{path.suffix}")


class AppRuns:
    """The runs one app window may make (step LIVE, work-order item L33), one after the other.

    Each run has its own one-run scope record, staged by the Frame manager before the command is started:
    ``--scope-record`` for the first, then every ``--next-record`` in the order given. Nothing here writes, changes
    or reuses a record. A run is prepared from the same command line with only the record changed (``prepare``), so
    its record is checked against exactly what it will show, and is spent by its own worker at its own Start. Its
    report is saved when the run has ended (``after``), beside the first's.

    ``again`` says why no further run can follow: no record is left, the headset's readings forbid it
    (``headset.again_refusal``, against the reading taken before the first run), the next report's place is taken, or
    the next record would be refused now (``RunScope.check``, which spends nothing). ``ready`` says why the run that
    is due may not start now.
    """

    def __init__(self, parser, args, raw, flow, prepared, hold):
        self.parser, self.args, self.raw, self.flow, self.prepared, self.hold = parser, args, raw, flow, prepared, hold
        self.records = (args.scope_record, *(args.next_record or ()))
        self.index, self.exit_code = 0, 0
        self.sampler, self.first = sensors.SensorSampler(), None

    def run_args(self, index):
        return argparse.Namespace(**{**vars(self.args), "scope_record": self.records[index],
                                     "report": run_report_path(self.args.report, index)})

    def read(self):
        reading = headset.read(sampler=self.sampler)
        self.first = self.first or reading
        return reading

    def config(self):
        """The window's configuration for the run that is due. The look around is the operator's for the first run and
        the shorter one after it: a further run follows only a clean one."""
        first = self.index == 0
        seconds = self.args.watch_seconds if first and self.args.watch_seconds is not None else None
        return window_config(
            self.prepared, self.flow, worker_arguments(with_record(self.raw, self.records[self.index]), self.flow),
            hold=self.hold if first else None,
            watch_seconds=display_guide.DEFAULT_WATCH_SECONDS if seconds is None else seconds,
            read_headset=self.read, after=self.after, again=self.again, ready=self.ready,
            run_number=(self.index + 1, len(self.records)), one_colour=self.prepared.one_colour)

    def after(self, report):
        """Save and print the ended run's report; whether it was saved. The command's exit code is its runs' highest."""
        try:
            code = emit(self.run_args(self.index), report, True)
        except OSError:  # Saved or not, it could not be printed: the terminal is gone. The app goes on without it.
            code = max(1, report["command"]["exit_code"])
        self.exit_code = max(self.exit_code, code)
        return report["command"]["report_saved_by_operator"] is True

    def again(self, reading, whole=True):
        """Why no further run can follow now, by name, or None. Without ``whole`` only what ``reading`` says, which
        costs nothing, for a page that looks every few seconds; the record's check hashes every pinned file."""
        if self.index + 1 >= len(self.records):
            return "no_further_approval"
        refusal = headset.again_refusal(self.first, reading)
        if refusal is not None or not whole:
            return refusal
        args = self.run_args(self.index + 1)
        if report_path_refusal(args.report) is not None:
            return "report_place_taken"
        try:
            return prepare(self.parser, args).make_scope().check()
        except SystemExit:  # Something ``prepare`` checks besides the record is gone; it said what, on the terminal.
            return "next_run_not_prepared"

    def ready(self, reading):
        """Why the run that is due may not start now, by name, or None. SteamVR restarted since the app opened stops
        every run; the rest of ``headset.again_refusal`` a further one: before the first the Frame manager reads."""
        if self.index == 0:
            self.first = headset.baseline(self.first, reading)
        refusal = headset.again_refusal(self.first, reading)
        return refusal if self.index > 0 or refusal == "steamvr_restarted" else None

    def following(self):
        """Start again was pressed: the next run's configuration."""
        self.index += 1
        self.prepared = prepare(self.parser, self.run_args(self.index))
        return self.config()


def run_app_window(parser, args, raw, flow, prepared, hold):
    """``--window --step LIVE``: the app (``hud/app_window.py``) until it is closed; the command's exit code."""
    from sightcircuit.hud import app_window
    runs = AppRuns(parser, args, raw, flow, prepared, hold)
    app_window.run_app(runs.config(), runs.following)
    return runs.exit_code


APP_RUNS = "artifacts/camera-hud/app"  # Where the app keeps its runs' records and reports, unless ``--runs`` says.
# How the bridge is asked to hand its pictures over (``SIGHTCIRCUIT_PICTURES``), and how long a run may then be.
APP_PICTURES = {"copies": int(COPIED_PICTURES_SECONDS), "copies-in-turn": int(COPIED_PICTURES_SECONDS),
                "shared": step_seconds(LIVE_STEP), "shared-shown": step_seconds(LIVE_STEP), "vulkan": step_seconds(LIVE_STEP)}
# What ``--app`` takes. Everything else of a run is the launch screen's to ask or the app's to set.
APP_ARGUMENTS = ("app", "manifest", "region", "rotation", "alignment", "layout", "runs", "pictures", "longest", "detector")
START_NOT_PREPARED = "next_run_not_prepared"  # Start could not go on, for a reason that has no name of its own.
RUN_FILE = re.compile(r"(run-\d{8}T\d{6}Z)(?:-record)?\.json")  # A start's record or report (``app_start.stamp``).
MAX_SAVED_REPORT_BYTES = 1 << 20  # More than any report saved here (``MAX_REPORT_BYTES``, indented).
MAX_STARTS_TRIED = 20  # For the newest that says something.
APP_WATCH_SECONDS = 5  # The timed look around, after an end that still has one (the owner, 2026-12-28).
# How long Start rests after the display driver reported an error in a run (item L48). In sessions 4 and 7 the next error
# came 31 to 127 seconds after the last, and in session 4 SteamVR's crash 55 seconds after the third.
APP_RESTS_SECONDS = 120
APP_LOCK = "artifacts/camera-hud/app.lock"  # Held while the app is open: one app at a time in a checkout.
# ``--app``'s own exit codes. No run ends with either: a run's is 0, 1 or 128 + a signal's number (``AppLaunch.after``).
APP_NOT_OPENED, APP_ALREADY_OPEN = 2, 3  # 2 is also argparse's, for arguments that are wrong.


def terminal_note(text):
    """``text`` on stderr if anyone is there: an app opened by its icon may have no terminal."""
    with contextlib.suppress(OSError, ValueError):
        print(text, file=sys.stderr)


def start_error(message):
    """``parser.error`` for a run that is prepared behind the launch screen: no usage text and no exit, but the
    refusal's name, as the checks put it after ``what:``, for the page."""
    named = re.match(r"[^:]+: ((?:[a-z0-9]+_)+[a-z0-9]+)\b", message)
    raise SightCircuitError(named[1] if named else START_NOT_PREPARED, message)


def saved_run_report(path):
    """The camera run's report at ``path``, or None when there is none, it cannot be read, or it is something else."""
    try:
        if path.is_symlink() or not path.is_file():
            return None
        with path.open("rb") as source:
            data = source.read(MAX_SAVED_REPORT_BYTES + 1)
        report = json.loads(data) if len(data) <= MAX_SAVED_REPORT_BYTES else None
    except (OSError, ValueError, RecursionError):
        return None
    return report if isinstance(report, dict) and report.get("report_kind") == camera_stage.REPORT_KIND else None


def last_run_note(directory):
    """What the launch screen says about the newest run in ``directory``, by its files there: that SteamVR stopped, as
    its report says, or that it left no report, which is so when its record was spent: whatever ended it took the app
    too. A start that spent nothing (cancelled before the launch, refused) is passed over."""
    try:
        named = sorted({found[1] for found in map(RUN_FILE.fullmatch, os.listdir(directory)) if found}, reverse=True)
    except OSError:
        return ""
    for name in named[:MAX_STARTS_TRIED]:
        path = Path(directory) / f"{name}.json"
        note = start_note(path, saved_run_report(path))
        if note is not None:
            return note
    return ""


def start_note(path, report):
    """What the launch screen says about the start whose report belongs at ``path``, or None when that start spent
    nothing. A report without its record beside it speaks for itself."""
    said = after_crash(report)
    record, _ = scope.read_record(path.with_name(f"{path.stem}-record.json"))
    if said or (record is None and report is not None):
        return said
    if record is None or not scope.spent(record.get("run_id")):
        return None
    return app_words.AFTER_LOST if report is None else ""


def after_crash(report):
    """What the launch screen says when SteamVR's compositor or server did not outlive the run of ``report``."""
    window = report.get("window") if isinstance(report, dict) else None
    seen = window.get("headset") if isinstance(window, dict) else None
    ended = isinstance(seen, dict) and False in [seen.get(f"{name}_same") for name in headset.MUST_STAY]
    return app_words.AFTER_CRASH if ended else ""


class AppLaunch:
    """What the app's launch screen shows and what its Start does (``--app``, work-order item L45).

    The screen (``hud/app_launch.py``) reads ``rows`` (each ``(name, key, choices, default)`` with choices
    ``(large, small, value)``), ``model``, ``knows`` and ``note``, asks ``refusal`` about a reading of the headset
    (``read``), and calls ``prepare`` once for each press on Start. That press is the approval of the one run it
    starts (the owner's decision of 2026-12-27), so ``prepare`` alone writes a scope record: one a press, for exactly
    the run whose window configuration it returns. Nothing else here writes, and nothing here launches a run. ``rests``
    says for how long Start is to rest: until ``APP_RESTS_SECONDS`` after a display error in a run.
    """

    def __init__(self, parser, args):
        self.args, self.pictures = args, args.pictures or "copies"
        others = [name for name, value in vars(args).items()
                  if name not in APP_ARGUMENTS and value != parser.get_default(name)]
        if others:
            named = ", ".join("--directions or --names-only" if name == "directions" else f"--{name.replace('_', '-')}"
                              for name in others)
            parser.error(f"--app takes no {named}: the launch screen asks for what a run needs, and the app sets the rest")
        missing = [f"--{name}" for name in ("manifest", "region", "rotation", "alignment") if getattr(args, name) is None]
        if missing:
            parser.error(f"--app needs {', '.join(missing)}")
        self.manifest = Path(os.path.abspath(args.manifest.expanduser()))
        if not self.manifest.is_file():
            parser.error(f"--manifest: {self.manifest} is not a file")
        self.layout = camera_stage.box_layout() if args.layout is None else fixed_layout(args.layout)
        if self.layout is HUD_CONFIG:
            parser.error("--app draws boxes: --layout must be the box panel's")
        most = APP_PICTURES[self.pictures]
        self.longest = most if args.longest is None else args.longest
        if not app_words.TIMES[0] <= self.longest <= most:
            parser.error(f"--longest must be {app_words.TIMES[0]}..{most} with --pictures {self.pictures}")
        times = app_words.time_choices(self.longest)
        self.rows = (
            ("TIME", "seconds", times, 0 if most == APP_PICTURES["copies"] else len(times) - 1),
            ("COLOURS", "one_colour", (("CYAN + WHITE", "sure and not sure", False), ("ALL CYAN", "one colour", True)), 0),
            ("MOVES", "glide", app_words.MOVES, 0),
            ("NAMES", "no_strength", (("CAT 87%", "how strong a match", False), ("CAT", "the name alone", True)), 0))
        self.detector = detector_of(LIVE_STEP, args.detector)
        self.model = self.detector.upper()
        self.knows = tuple(dict.fromkeys(canonical(name) for name in class_names(self.detector)))
        usual = {key: choices[default][2] for _, key, choices, default in self.rows}
        prepare(parser, parser.parse_args(self.run_arguments(usual, "none", "none")))  # The view's own rules, once now.
        self.runs = Path(os.path.abspath(pinned(APP_RUNS) if args.runs is None else args.runs.expanduser()))
        try:
            self.runs.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            parser.error(f"--runs: {self.runs} cannot be made ({type(error).__name__})")
        if not os.access(self.runs, os.W_OK | os.X_OK):
            parser.error(f"--runs: {self.runs} cannot be written to")
        self.note = last_run_note(self.runs)
        self.sampler, self.first = sensors.SensorSampler(), None
        self.ended, self.exit_code = 0, 0  # Runs that have ended, and the highest of their exit codes.
        self.rests_until = None  # On the monotonic clock, after a run with a display error.

    def run_arguments(self, choice, record, report):
        """The command line of the run that ``choice`` asks for: an ordinary LIVE run's."""
        return ["--camera", "--allow-camera-input", "--allow-hud-output", "--scope-record", str(record), "--manifest",
                str(self.manifest), "--step", LIVE_STEP, "--seconds", str(choice["seconds"]), "--layout",
                self.layout.layout_id, "--region", self.args.region, "--rotation", str(self.args.rotation), "--alignment",
                self.args.alignment, "--detector", self.detector, "--glide", str(choice["glide"]),
                *(["--one-colour"] if choice["one_colour"] else []),
                *(["--no-strength"] if choice["no_strength"] else []), "--report", str(report)]

    def read(self):
        """A reading of the headset; the first is what later ones are judged against."""
        reading = headset.read(sampler=self.sampler)
        self.first = self.first or reading
        return reading

    def refusal(self, reading):
        """Why Start may not go on now, by name, or None. SteamVR restarted since the app opened and a headset that
        slows itself always refuse; SteamVR's processes that cannot be read, only after a run. A missing charger never
        does: the owner uses the app on battery. Last, the rest after a display error."""
        return self.again(reading) or ("display_rests" if self.rests() else None)

    def rests(self):
        """For how many more seconds Start rests after a display error; 0 when it does not."""
        return 0 if self.rests_until is None else max(0, self.rests_until - time.monotonic())

    def again(self, reading, _whole=True):
        """Why no further start may follow now, by name, or None, the rest aside: the launch screen waits for that, with
        its Start. That press will approve the next run and write its record."""
        if not self.ended:
            self.first = headset.baseline(self.first, reading)
        refusal = headset.again_refusal(self.first, reading)
        if refusal == "steamvr_not_read" and not self.ended:
            return "headset_throttled" if reading is not None and reading.get("throttled") is True else None
        return None if refusal == "charger_off" else refusal

    def prepare(self, choice):
        """Start was pressed, which approves this one run: ``(its window's configuration, None)``, or ``(None, name)``
        with nothing launched. Takes seconds (the record's check hashes every pinned file), so the page calls it on a
        thread."""
        try:
            return self.approved_run(choice), None
        except (Exception, SystemExit) as error:  # Never a traceback in the wearer's face.
            name = error.reason if isinstance(error, SightCircuitError) else START_NOT_PREPARED
            terminal_note(f"Start refused ({name}): {type(error).__name__}: {error}")
            return None, name

    def approved_run(self, choice):
        """The run of this press: its arguments checked, then its record written, then everything ``--window`` checks
        before a LIVE window opens (``pinned_preflight``). Raises for whatever is in the way."""
        for _, key, choices, _ in self.rows:
            if choice[key] not in [value for _, _, value in choices]:
                raise SightCircuitError(START_NOT_PREPARED, f"{key} {choice[key]!r} is not on the launch screen")
        named = app_start.stamp()
        report = self.runs / f"run-{named}.json"
        if report_path_refusal(report) is not None:
            raise SightCircuitError("report_place_taken", report_path_refusal(report))
        parser = build_parser()
        parser.error = start_error
        raw = self.run_arguments(choice, self.runs / f"run-{named}-record.json", report)
        args = parser.parse_args(raw)
        prepared = prepare(parser, args)
        record = app_start.record(
            self.runs, named=named, seconds=choice["seconds"], manifest=self.manifest, layout=self.layout,
            region=regions.parse_region(self.args.region), rotation=self.args.rotation,
            alignment=parse_alignment(self.args.alignment).report())
        if Path(record) != args.scope_record:
            raise SightCircuitError(START_NOT_PREPARED, f"the record is at {record}, not at {args.scope_record}")
        refusal = prepared.make_scope().check()
        if refusal is not None:
            raise SightCircuitError(refusal, "the run's own check of its record")
        pinned_preflight(parser, args, prepared, pinned(manifest.CAMERA_HELPER), None, "the camera run")
        watched = run_guard.RunGuard()
        config = window_config(
            prepared, display_guide.FLOW_LIVE, worker_arguments(raw, display_guide.FLOW_LIVE),
            env={"SIGHTCIRCUIT_PICTURES": self.pictures}, read_headset=self.read,
            after=functools.partial(self.after, report, watched=watched), again=self.again,
            one_colour=prepared.one_colour, watch_seconds=APP_WATCH_SECONDS, run_guard=watched)
        # The owner approved these two lines, on the page with Start, in place of the notices' pages.
        return replace(config, notices=("\n".join(confirmation.LAUNCH_NOTICE),))

    def after(self, path, report, watched=None):
        """Save the ended run's report at ``path``; whether it was saved. It is printed only when it was not, on stderr
        (the icon's log), so that it is not lost. ``watched`` is the run's guard: after a display error Start rests from
        when that was noticed, however long the wearer then takes to answer the page after the run."""
        self.ended += 1
        window = report.get("window")
        said = window.get("run_guard") if isinstance(window, dict) else None
        if isinstance(said, dict) and said.get("noticed") == run_guard.DISPLAY_ERROR:
            noticed_at = getattr(watched, "noticed_at", None)
            self.rests_until = (time.monotonic() if noticed_at is None else noticed_at) + APP_RESTS_SECONDS
        note = start_note(path, report)
        self.note = self.note if note is None else note  # A start that spent nothing leaves what the run before it left.
        saved = save_report(path, report)
        if not saved:
            terminal_note(json.dumps(report, indent=2))
        code = report["command"]["exit_code"]
        self.exit_code = max(self.exit_code, code if code == 0 or code > 128 else 1)
        return saved


def app_lock():
    """The descriptor whose lock says that this checkout's app is open. ``BlockingIOError`` when another holds it. No
    process started from here inherits it, so it is gone with the app, however the app ends."""
    import fcntl
    path = pinned(APP_LOCK)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o600)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BaseException:
        os.close(descriptor)
        raise
    return descriptor


def run_launched_app(parser, args):
    """``--app``: the launch screen and its runs until the app is closed; the highest exit code of the runs, or one of
    the app's own (``APP_NOT_OPENED``, ``APP_ALREADY_OPEN``) after a line on stderr."""
    try:
        lock = app_lock()  # Before anything is read: what the last run left is not to be judged while one is on.
    except BlockingIOError:
        terminal_note("SightCircuit is already open.")
        return APP_ALREADY_OPEN
    except OSError as error:
        terminal_note(f"The app did not open: {pinned(APP_LOCK)} cannot be locked ({error})")
        return APP_NOT_OPENED
    try:
        launch = AppLaunch(parser, args)
        # Without a display Qt ends the process itself, with no error to catch.
        if sys.platform.startswith("linux") and not any(map(os.environ.get, ("DISPLAY", "WAYLAND_DISPLAY",
                                                                             "QT_QPA_PLATFORM"))):
            raise RuntimeError("there is no display to open it on")
        from sightcircuit.hud import app_launch
        app_launch.run_launched(launch)
        return launch.exit_code
    except Exception as error:
        place = traceback.extract_tb(error.__traceback__)[-1]
        terminal_note(f"The app could not open or go on: {type(error).__name__}: {' '.join(str(error).split())} "
                      f"({Path(place.filename).name}:{place.lineno})")
        return APP_NOT_OPENED
    finally:
        os.close(lock)


def camera_report_kept(report, companion):
    """After a paired window: a camera report that could not be written is not lost. It goes to the terminal
    (stderr, after a line saying why; stdout stays the display report) and the command's exit code is at least 1."""
    if companion is None or companion.write_error is None:
        return report
    print(f"Camera report not written to {companion.config.report_path}: {companion.write_error}. "
          "It follows on this terminal.", file=sys.stderr)
    print(json.dumps(companion.report, indent=2), file=sys.stderr)
    command = report.get("command") if isinstance(report.get("command"), dict) else None
    if command is not None:
        command["exit_code"] = max(1, command.get("exit_code") or 0)
    return report


# ---- the command line -----------------------------------------------------------------------------------------------

def write_report(path, report):
    """Write the report to a new ``.json`` file the operator named; refuses to overwrite anything."""
    target = Path(path).expanduser()
    if target.suffix.lower() != ".json" or not target.parent.is_dir() or target.exists() or target.is_symlink():
        raise ValueError("--report needs a new .json path in an existing directory")
    descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC, 0o644)
    with os.fdopen(descriptor, "w") as output:
        json.dump(report, output, indent=2)
        output.write("\n")
    return str(target)


def save_report(path, report):
    """Save the report, which says itself that the operator's action saved it; whether it was."""
    report["command"]["report_saved_by_operator"] = True
    try:
        write_report(path, report)
    except (OSError, ValueError) as error:
        report["command"].update(report_saved_by_operator=False, exit_code=1)
        terminal_note(f"Report not written: {error}")
    return report["command"]["report_saved_by_operator"]


def emit(args, report, save):
    """Save the report where the operator named, if this run's report is to be saved, and print it; the exit code."""
    if args.report is not None and save:  # The operator's explicit action to save the report; the file says so.
        save_report(args.report, report)
    print(json.dumps(report, indent=2))
    return report["command"]["exit_code"]


def refused_before_start(mode, reason, blocks, kind):
    """A report for a run that never began (no terminal, a declined answer, a signal before the start)."""
    report = dict.fromkeys(blocks)
    report.update(report_kind=kind, schema_version=1, status="error", reason=reason, **gates.claims(),
                  command=command_block(mode, refusal=reason))
    for name, value in (("validation_only", False), ("images_saved", False), ("pixels_in_report", False),
                        ("physical_display_observed", False), ("fields_withheld", 0), ("camera_opened", False),
                        ("camera_derived", False), ("complete", False),
                        ("bridge_mode", "--fixed-hud")):
        if name in blocks:
            report[name] = value
    return report


def build_parser():
    # No abbreviations: the window's worker is handed this command line less the window's own options, removed by
    # their exact spellings, so an abbreviated option must never be taken (the review of #133).
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--validate", action="store_true",
                       help="The fake helper, a scripted detector and the validation bridge: nothing real, nothing displayed")
    modes.add_argument("--synthetic-rows", action="store_true",
                       help="Device step L-D3: a counter row at 5 Hz on the fixed HUD with scheduled stops; no camera")
    modes.add_argument("--synthetic-boxes", action="store_true",
                       help="The panel's synthetic step: five named boxes at 5 Hz on the box panel with scheduled "
                            "stops; no camera")
    modes.add_argument("--synthetic-targets", action="store_true",
                       help="Step B4: one alignment target at a time on the box panel (centre, left, right, up, "
                            "down), a stop after each cycle; no camera")
    modes.add_argument("--synthetic-picture", action="store_true",
                       help="Step L-D2's canary: the public seed picture at 5 Hz on the box panel, opaque over the "
                            "middle of the view (run seated); no camera")
    modes.add_argument("--solve-alignment", nargs=2, type=Path, metavar=("DISPLAY_REPORT", "RECOGNITION_REPORT"),
                       help="Offline: the panel's alignment from a --synthetic-targets report and the camera_guide "
                            "--script targets report made beside it; nothing is launched")
    modes.add_argument("--camera", action="store_true",
                       help="Device steps L-D4, L-D5 and LIVE: names from the left camera on the fixed HUD, at most "
                            "the step's bound (40, 100 and 1800 s)")
    modes.add_argument("--app", action="store_true",
                       help=f"What the app's icon opens: a launch screen whose Start approves and starts one --camera "
                            f"--step {LIVE_STEP} run at a time; needs --manifest, --region, --rotation and --alignment, "
                            "and takes --layout, --detector, --runs, --pictures and --longest")
    parser.add_argument("--runs", type=Path, metavar="DIR",
                        help=f"--app: where its runs' records and reports are kept (default {APP_RUNS} in the checkout; "
                             "made if missing)")
    parser.add_argument("--pictures", choices=tuple(APP_PICTURES),
                        help="--app: how the boxes' pictures are handed to SteamVR (default copies)")
    parser.add_argument("--longest", type=int, metavar="SECONDS",
                        help=f"--app: the longest run the launch screen offers, from {app_words.TIMES[0]} (default and most: "
                             f"{APP_PICTURES['copies']} with copies, in turn or not, {APP_PICTURES['shared']} with any other way)")
    parser.add_argument("--allow-hud-output", action="store_true",
                        help="Opt in to real HUD output; required by both device modes and permits nothing by itself")
    parser.add_argument("--allow-camera-input", action="store_true",
                        help="Opt in to launching the camera helper (Camera Data); required by --camera, permits nothing by itself")
    parser.add_argument("--scope-record", type=Path, metavar="PATH",
                        help="The one-run scope record the Frame manager staged for this approved step")
    parser.add_argument("--next-record", type=Path, action="append", metavar="PATH",
                        help="--window with --step LIVE: a further one-run scope record, for Start again in the app; "
                             f"repeatable, at most {MAX_NEXT_RECORDS}, used in the order given, each for one run whose "
                             "report is saved beside --report's with -2, -3 and so on added to its name")
    parser.add_argument("--manifest", type=Path, metavar="PATH",
                        help="The checkpoint manifest the record is bound to; it must carry the camera HUD's group and verify")
    parser.add_argument("--step", choices=CAMERA_STEPS,
                        help="--camera: the device step this run is; the record must be for the same step")
    parser.add_argument("--seconds", type=int, metavar="SECONDS",
                        help=f"The run's bound: for --camera 1 to the step's bound (at most {MAX_SECONDS}), up to {MAX_SYNTHETIC_SECONDS} "
                             f"for --synthetic-rows, --synthetic-boxes and --synthetic-targets, up to "
                             f"{MAX_PICTURE_SECONDS} for --synthetic-picture (each record's bound less "
                             f"{SYNTHETIC_ALLOWANCE_SECONDS} s for the bridge's start); the record's own bound is "
                             "checked too")
    parser.add_argument("--fps", type=int, choices=range(1, MAX_FPS + 1), metavar=f"1..{MAX_FPS}",
                        help=f"--camera: frames a second the helper exports (default {DEFAULT_FPS}; {LIVE_FPS} for "
                             f"--step {LIVE_STEP})")
    parser.add_argument("--pictures-per-second", type=int, choices=range(camera_stage.MAX_PICTURES_PER_SECOND + 1),
                        metavar=f"0..{camera_stage.MAX_PICTURES_PER_SECOND}",
                        help=f"--step {LIVE_STEP} on the box panel: how many pictures a second are drawn at most while "
                             f"the boxes glide from one result to the next (default {LIVE_PICTURES}; 0 draws each "
                             "result once)")
    parser.add_argument("--glide", type=float, metavar="TIMES",
                        help=f"--step {LIVE_STEP} on the box panel: how softly the boxes glide: they take so many times "
                             f"as long to settle as built (default 1; {SOFT[0]:g} to {SOFT[1]:g}). The softer, the "
                             "further they trail behind")
    parser.add_argument("--one-colour", action="store_true",
                        help=f"--step {LIVE_STEP} on the box panel: draw every box in cyan; without it a box the model "
                             "is not sure of is white")
    parser.add_argument("--no-strength", action="store_true",
                        help=f"--step {LIVE_STEP} on the box panel: write the names alone; without it each has the "
                             "strength of its match after it, in per cent")
    parser.add_argument("--stops", type=int, metavar=f"0..{synthetic_rows.MAX_STOPS}",
                        help="--synthetic-rows, --synthetic-boxes, --synthetic-picture: scheduled stops in which no "
                             "frame is sent (default 3; 0 for --synthetic-picture)")
    parser.add_argument("--stop-seconds", type=float, metavar="SECONDS",
                        help="--synthetic-rows: the length of each stop (default 3)")
    parser.add_argument("--dwell-seconds", type=float, metavar="SECONDS",
                        help=f"--synthetic-targets: how long each target is shown (default "
                             f"{synthetic_targets.DWELL_SECONDS:g}, {synthetic_targets.DWELL_LIMITS[0]:g} to "
                             f"{synthetic_targets.DWELL_LIMITS[1]:g})")
    rows = parser.add_mutually_exclusive_group()
    rows.add_argument("--directions", dest="directions", action="store_const", const=True, default=None,
                      help="--camera: rows carry the coarse arrow from the box position (owner decision 3)")
    rows.add_argument("--names-only", dest="directions", action="store_const", const=False,
                      help="--camera: rows carry names only")
    parser.add_argument("--orientation", choices=sorted(ORIENTATIONS),
                        help="--camera: the camera image's orientation relative to the view, as the device step measured it")
    parser.add_argument("--layout", choices=[layout.layout_id for layout in FIXED_LAYOUTS],
                        help=f"--camera: the fixed layout the run draws for (default {HUD_CONFIG.layout_id}, the "
                             "strip); the record must name the same")
    parser.add_argument("--region", metavar="X0,Y0,X1,Y1",
                        help="--camera: the region of the frame the detector is given, as fractions (default: the "
                             "whole frame); the record must name the same")
    parser.add_argument("--rotation", type=int, choices=regions.ROTATIONS,
                        help="--camera: the clockwise quarter turn applied to the region (default 0); the record "
                             "must name the same")
    parser.add_argument("--alignment", metavar="SX,SY,OX,OY,TURN",
                        help="--camera on the box panel, required there: the wearer's alignment, the project's own "
                             "five numbers (neutral is 1,1,0,0,0); the record must name the same")
    parser.add_argument("--accept-validation-reports", action="store_true",
                        help="--solve-alignment, for tests and rehearsals only: solve reports of validation runs "
                             "(nothing displayed, no camera); the solution says so either way")
    parser.add_argument("--detector", choices=DETECTORS, help=f"--camera: the model (default {DEFAULT_DETECTOR}; "
                        f"{LIVE_DETECTOR} for --step {LIVE_STEP})")
    parser.add_argument("--threshold", type=float, help=f"--camera: the detection threshold (default {POC_THRESHOLD})")
    parser.add_argument("--target-label", metavar="CLASS",
                        help="--camera: a class of the detector for the report's G10 window verdict")
    parser.add_argument("--cue", action="append", default=[], metavar="SECONDS:LABEL",
                        help="--camera: print LABEL with a bell SECONDS after the first frame and record the mark; "
                             f"labels: {', '.join(marks.VOCABULARY)}")
    parser.add_argument("--key-marks", action="store_true",
                        help=f"--camera: record a mark ({marks.KEY_LABEL}) for each Enter on the terminal during the run")
    parser.add_argument("--mark-labels", default="", metavar="LABEL,LABEL",
                        help="--camera: labels successive Enter presses record; implies --key-marks")
    parser.add_argument("--helper", type=Path,
                        help="--validate only: a fake-backend helper (default: the --fake build under artifacts/)")
    parser.add_argument("--report", type=Path, help="New .json file for the report; saving it is your action (Camera Data)")
    parser.add_argument("--window", action="store_true",
                        help="--synthetic-boxes, --synthetic-picture or --synthetic-targets (each of the last two with "
                             "its camera run beside it, --camera-report), or --camera --step L-D4/L-D5/LIVE on the box "
                             "panel: the headset window (item L20) in place of the terminal: Start for the typed yes, "
                             "Stop for Ctrl-C, the wearer's answers as buttons; needs --report")
    parser.add_argument("--hold-start", type=Path, metavar="PATH",
                        help="--window: Start stays off until the Frame manager creates PATH (touch PATH)")
    parser.add_argument("--camera-report", type=Path, metavar="PATH",
                        help="--window with --synthetic-picture or --synthetic-targets: a new .json file for the "
                             "camera run beside the display (camera_guide's report); needs --allow-camera-input")
    parser.add_argument("--camera-seconds", type=int, choices=range(1, guided_run.MAX_SECONDS + 1),
                        metavar=f"1..{guided_run.MAX_SECONDS}",
                        help=f"--camera-report: the camera run's bound (default {guided_run.MAX_SECONDS})")
    parser.add_argument("--camera-region", metavar="X0,Y0,X1,Y1",
                        help="--camera-report: the region of the frame the camera run's detector is given")
    parser.add_argument("--camera-rotation", type=int, choices=regions.ROTATIONS,
                        help="--camera-report: the clockwise quarter turn of that region (default 0)")
    parser.add_argument("--watch-seconds", type=int, metavar="SECONDS",
                        help=f"--window: the passthrough watch after the run, "
                             f"{' or '.join(str(s) for s in display_guide.WATCH_SECONDS)} "
                             f"(default {display_guide.DEFAULT_WATCH_SECONDS})")
    return parser


def argument_groups(args):
    """``(camera_only, rows_only, device_only)``: whether any argument of each group was given."""
    camera_only = (args.allow_camera_input or args.directions is not None or args.orientation or args.target_label
                   or args.cue or args.key_marks or args.mark_labels or args.step or args.fps is not None
                   or args.detector is not None or args.threshold is not None or args.layout is not None
                   or args.region is not None or args.rotation is not None or args.alignment is not None
                   or args.pictures_per_second is not None or args.glide is not None or args.one_colour
                   or args.no_strength)
    rows_only = args.stops is not None or args.stop_seconds is not None or args.dwell_seconds is not None
    device_only = args.allow_hud_output or args.scope_record or args.manifest or args.seconds
    return camera_only, rows_only, device_only


def prepare(parser, args):
    """Every check of a device mode's arguments, before anything is asked, read or launched; a ``Prepared``.

    ``parser.error`` reports what is wrong. The terminal path and the headset
    window's worker both call this, and both run the returned ``execute``:
    one place builds the scope and calls the driver, whoever started the run.
    """
    camera_only, rows_only, _ = argument_groups(args)
    cues = mark_labels = ()
    image_id = stops = stop_seconds = dwell_seconds = layout = region = alignment = None
    detector = threshold = limits = pictures = sure = None
    if args.helper is not None:
        parser.error("--helper is for --validate; a device run launches the helper the manifest pins")
    if not args.allow_hud_output:
        parser.error("--allow-hud-output is required for a device mode (or use --validate)")
    if args.scope_record is None or args.manifest is None or args.seconds is None:
        parser.error("--scope-record, --manifest and --seconds are required for a device mode")
    synthetic = ("--synthetic-rows" if args.synthetic_rows else "--synthetic-boxes" if args.synthetic_boxes else
                 "--synthetic-targets" if args.synthetic_targets else
                 "--synthetic-picture" if args.synthetic_picture else None)
    if synthetic:
        if camera_only:
            parser.error(f"{synthetic} never opens the camera and takes no camera arguments")
        longest, bound = ((MAX_PICTURE_SECONDS, synthetic_picture.MAX_SECONDS) if args.synthetic_picture else
                          (MAX_SYNTHETIC_SECONDS, synthetic_rows.MAX_SECONDS))
        if not 1 <= args.seconds <= longest:
            parser.error(f"--seconds must be 1..{longest} for {synthetic}: its record allows "
                         f"{bound} s and {SYNTHETIC_ALLOWANCE_SECONDS} s are the bridge's start")
        if args.synthetic_targets and args.stops is not None:
            parser.error("--synthetic-targets takes no --stops: a stop follows each whole cycle of targets")
        if not args.synthetic_targets and args.dwell_seconds is not None:
            parser.error("--dwell-seconds belongs to --synthetic-targets")
        stops = (0 if args.synthetic_picture else 3) if args.stops is None else args.stops
        image_id = still_panel.DEFAULT_IMAGE_ID  # The one picture L-D2 shows; its record does not name another.
        dwell_seconds = synthetic_targets.DWELL_SECONDS if args.dwell_seconds is None else args.dwell_seconds
        if args.synthetic_boxes and stops < 1:
            # The centre box counts only after the first stop: without one a frozen picture looks live.
            parser.error(f"{synthetic_boxes.STOPS_REFUSAL}: --synthetic-boxes needs --stops 1 or more; the "
                         "counter that tells a live picture from a frozen one starts after the first stop")
        stop_seconds = 3.0 if args.stop_seconds is None else args.stop_seconds
        try:
            if args.synthetic_targets:
                synthetic_targets.targets_schedule(args.seconds, dwell_seconds, stop_seconds)
            elif args.synthetic_picture:
                synthetic_picture.picture_schedule(args.seconds, stops, stop_seconds)
            else:
                synthetic_rows.schedule(args.seconds, stops, stop_seconds)
        except ValueError as error:
            parser.error(str(error))
        blocks, kind, mode = SYNTHETIC_BLOCKS, synthetic_rows.REPORT_KIND, "synthetic_rows"
        if args.synthetic_boxes:
            kind, mode = synthetic_boxes.REPORT_KIND, "synthetic_boxes"
        elif args.synthetic_targets:
            blocks, kind, mode = TARGETS_BLOCKS, synthetic_targets.REPORT_KIND, "synthetic_targets"
        elif args.synthetic_picture:
            blocks, kind, mode = PICTURE_BLOCKS, synthetic_picture.REPORT_KIND, "synthetic_picture"
            try:  # The picture and the whole report path are checked before anything is asked, read or launched.
                synthetic_picture.SyntheticPicture(
                    ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True, layout=camera_stage.box_layout()),
                    image_id=image_id, seconds=args.seconds, stops=stops, stop_seconds=stop_seconds)
            except (OSError, ValueError) as error:
                parser.error(f"--synthetic-picture: {error}")
    else:
        if args.dwell_seconds is not None:
            parser.error("--dwell-seconds belongs to --synthetic-targets")
        if rows_only:
            parser.error("--stops and --stop-seconds belong to --synthetic-rows, --synthetic-boxes and "
                         "--synthetic-picture")
        if not args.allow_camera_input:
            parser.error("--allow-camera-input is required to launch the camera helper")
        if args.step is None:
            parser.error(f"--camera needs --step ({', '.join(CAMERA_STEPS[:-1])} or {CAMERA_STEPS[-1]}): the record "
                         "must be for the step that runs")
        if not 1 <= args.seconds <= step_seconds(args.step):
            parser.error(f"--seconds must be 1..{step_seconds(args.step)} for --camera --step {args.step}")
        if args.step == LIVE_STEP and (args.cue or args.key_marks or args.mark_labels
                                       or args.target_label is not None):
            parser.error(f"--step {LIVE_STEP} runs until Stop, removal or its bound: no --cue, --key-marks, "
                         "--mark-labels or --target-label")
        layout = HUD_CONFIG if args.layout is None else fixed_layout(args.layout)
        alignment = None
        if layout is HUD_CONFIG:
            if args.directions is None or args.orientation is None:
                parser.error("--camera needs --directions or --names-only, and --orientation: neither has a default")
            if args.alignment is not None:
                parser.error("--alignment belongs to the box panel; the strip's rows take none")
        else:
            if args.directions is not None or args.orientation is not None:
                parser.error("--directions, --names-only and --orientation belong to the strip; the box panel "
                             "draws a box where the object is")
            if args.alignment is None:
                parser.error("--camera on the box panel needs --alignment: it has no default (neutral is 1,1,0,0,0)")
            try:
                alignment = parse_alignment(args.alignment)
            except ValueError as error:
                parser.error(str(error))
        try:
            region = regions.Region(*(regions.WHOLE if args.region is None else regions.parse_region(args.region)),
                                    rotation=0 if args.rotation is None else args.rotation)
        except ValueError as error:
            parser.error(f"--region: {error}")
        fps = (LIVE_FPS if args.step == LIVE_STEP else DEFAULT_FPS) if args.fps is None else args.fps
        if args.pictures_per_second is not None and look_of(args.step, layout) != camera_stage.NEON:
            parser.error(f"--pictures-per-second belongs to --step {LIVE_STEP} on the box panel")
        if args.one_colour and look_of(args.step, layout) != camera_stage.NEON:
            parser.error(f"--one-colour belongs to --step {LIVE_STEP} on the box panel")
        if args.no_strength and look_of(args.step, layout) != camera_stage.NEON:
            parser.error(f"--no-strength belongs to --step {LIVE_STEP} on the box panel")
        if args.glide is not None and look_of(args.step, layout) != camera_stage.NEON:
            parser.error(f"--glide belongs to --step {LIVE_STEP} on the box panel")
        pictures = pictures_of(args.step, layout, args.pictures_per_second)
        glide = 1.0 if args.glide is None else args.glide
        if not SOFT[0] <= glide <= SOFT[1]:
            parser.error(f"--glide takes {SOFT[0]:g} to {SOFT[1]:g}")
        if glide != 1 and not pictures:
            parser.error("--glide needs boxes that glide, and with --pictures-per-second 0 they do not")
        detector = detector_of(args.step, args.detector)
        sure = sure_of(args.step, layout, detector, pictures, args.one_colour)
        strength = strength_of(args.step, layout, pictures, args.no_strength)
        threshold = POC_THRESHOLD if args.threshold is None else args.threshold
        try:
            cues = marks.check_cues(marks.parse_cue(text, args.seconds) for text in args.cue)
            mark_labels = marks.check_mark_labels(item for item in args.mark_labels.split(",") if args.mark_labels)
        except ValueError as error:
            parser.error(str(error))
        if args.target_label is not None and args.target_label not in class_names(detector):
            parser.error(f"--target-label must be a class of {detector}: {', '.join(class_names(detector))}")
        limits = {"fps": fps, "max_seconds": args.seconds, "max_frames": args.seconds * fps}
        blocks, kind, mode = CAMERA_BLOCKS, camera_stage.REPORT_KIND, "camera"

    notices, picture_options = None, {}
    if args.synthetic_rows:
        notices = (confirmation.SYNTHETIC_NOTICE,)
    elif args.synthetic_boxes:
        notices = (confirmation.SYNTHETIC_BOXES_NOTICE,)
    elif args.synthetic_targets:
        notices = (confirmation.SYNTHETIC_TARGETS_NOTICE,)
    elif args.synthetic_picture:
        notices, picture_options = (confirmation.SYNTHETIC_PICTURE_NOTICE,), {"picture": image_id, "stops": stops}
    if synthetic:
        bounds = confirmation.synthetic_bounds(args.seconds, synthetic_rows.UPDATE_HZ, **picture_options)
    else:
        notices = (contract.EXPORT_NOTICE,
                   confirmation.DISPLAY_NOTICE if layout is HUD_CONFIG else confirmation.BOX_DISPLAY_NOTICE)
        bounds = confirmation.camera_bounds(limits, (camera_helper.LEFT_CAMERA,))

    def ask_on_terminal():
        """The terminal's informed start: the notices, the bounds and the typed answer; None when confirmed."""
        if synthetic:
            return confirmation.confirm_synthetic_rows(args.seconds, synthetic_rows.UPDATE_HZ, notice=notices[0],
                                                       **picture_options)
        return confirmation.confirm_on_terminal(limits, (camera_helper.LEFT_CAMERA,), notices=notices[1:])

    def make_scope():
        """The run's scope, built from exactly what the run is built from: the one ``execute`` asks, and the one the
        headset window's pre-check asks without consuming (``RunScope.check``)."""
        if synthetic:
            # The boxes' record names the panel, the rows' the strip: a record for one never runs the other.
            # The targets and the picture ask for their own steps: an L-D3 record never runs them, nor a B4
            # or an L-D2 record anything but its own mode.
            panel = args.synthetic_boxes or args.synthetic_targets or args.synthetic_picture
            step = (TARGETS_STEP if args.synthetic_targets else PICTURE_STEP if args.synthetic_picture else
                    SYNTHETIC_STEP)
            return scope.RunScope(args.scope_record, args.manifest, runner=RUNNER, step=step, source=scope.SYNTHETIC,
                                  seconds=args.seconds + SYNTHETIC_ALLOWANCE_SECONDS,
                                  **({"hud_config": camera_stage.box_layout()} if panel else {}))
        # The scope is asked for exactly what the stage is built from; each is compared with the
        # record before anything is launched (the scope's steps 1 and 3, which consume nothing).
        return scope.RunScope(args.scope_record, args.manifest, runner=RUNNER, step=args.step,
                              source=scope.CAMERA_LEFT, seconds=args.seconds, hud_config=layout,
                              region=list(region.fractions), rotation=region.rotation,
                              alignment=None if alignment is None else alignment.report(),
                              presence_watch=True)  # Always: the run holds the watch.

    def execute(recorded, *, window_stop=None, terminal=None, cue_output=None, confirmed_by=None, on_presented=None,
                scopes=None):
        """The run itself, after the informed start: the scope verified and consumed, then the driver.

        ``recorded`` is ``guard.cancellation``'s list. ``window_stop`` (an
        event) is the headset window's Stop, which ends the run as a signal
        does; ``cue_output`` takes the camera run's cue announcements in place
        of the terminal; ``confirmed_by`` names the informed start in the
        report (the terminal's typed answer unless the window's Start).
        ``on_presented(label)`` is called once, content-free: a synthetic run's
        first frame the bridge presented (``first_presented``), a camera run's
        first frame the stage took whatever it held (``first_frame``);
        ``scopes`` (a list) receives the run's ``RunScope`` as soon as it is
        built, so that a caller whose run fails after it can still report it.
        """
        if synthetic:
            run_scope = make_scope()
            if scopes is not None:
                scopes.append(run_scope)
            stop = RecordedStop(recorded, window_stop)
            report = run_synthetic_rows(args.seconds, stops=stops, stop_seconds=stop_seconds,
                                        run_scope=run_scope, confirmed=True, stop=stop,
                                        boxes=args.synthetic_boxes, targets=args.synthetic_targets,
                                        dwell_seconds=dwell_seconds, picture=args.synthetic_picture,
                                        image_id=image_id, mode=mode,
                                        on_presented=on_presented and (lambda: on_presented("first_presented")))
        else:
            run_scope = make_scope()
            if scopes is not None:
                scopes.append(run_scope)
            with relayed_stop(recorded, window_stop) as stop:
                report = run_camera(limits, run_scope=run_scope, detector=detector, threshold=threshold,
                                    layout=layout, region=region, alignment=alignment,
                                    box_look=look_of(args.step, layout), pictures_per_second=pictures, box_sure=sure,
                                    glide=glide, box_strength=strength,
                                    directions=True if args.directions is None else args.directions,
                                    orientation="identity" if args.orientation is None else args.orientation,
                                    target_label=args.target_label, cues=cues, mark_labels=mark_labels,
                                    key_fd=(marks.terminal_fd() if (args.key_marks or mark_labels) and window_stop is None
                                            else None),
                                    terminal=cue_output, confirmed=True, stop=stop, signals=recorded,
                                    on_first_frame=on_presented and (lambda: on_presented("first_frame")))
        return window_ended(report, window_stop, confirmed_by)

    return Prepared(mode=mode, blocks=blocks, kind=kind, notices=notices, bounds=bounds, ask=ask_on_terminal,
                    execute=execute, synthetic=synthetic, seconds=args.seconds, cues=tuple(cues if not synthetic else ()),
                    step=None if synthetic else args.step, layout_id=None if synthetic else layout.layout_id,
                    make_scope=make_scope, one_colour=not synthetic and sure is None)


def paired_camera(parser, args):
    """The camera half's ``guided_run.Config`` for a paired window flow, every check made before the window opens:
    its report's path (new, writable, not the display's), the region, the helper and the presence watcher at the
    paths the manifest pins, and the helper's lock directory. ``parser.error`` otherwise."""
    flow = display_guide.FLOW_CANARY if args.synthetic_picture else display_guide.FLOW_TARGETS
    try:
        report_path = window_worker.check_report_path(args.camera_report)
    except ValueError as error:
        parser.error(str(error).replace("--report", "--camera-report"))
    if args.report is not None:  # By resolved directory and name: a linked directory cannot make them one file.
        display = Path(args.report).expanduser()
        if (os.path.realpath(display.parent), display.name) == (os.path.realpath(report_path.parent), report_path.name):
            parser.error("--camera-report needs a path of its own, not --report's")
    if flow == display_guide.FLOW_CANARY and args.stops is not None:
        # A pause blanks the picture while the camera runs: its frames would count as frames of the picture alone.
        parser.error("the canary by window takes no --stops: frames in a blank pause would count as the picture's")
    try:
        region = None if args.camera_region is None else regions.parse_region(args.camera_region)
        rotation = 0 if args.camera_rotation is None else args.camera_rotation
        if region is not None or rotation:
            regions.Region(*(regions.WHOLE if region is None else region), rotation=rotation)
    except ValueError as error:
        parser.error(f"--camera-region: {error}")
    try:  # The helper's own rules: an executable outside the checkout, or under the ignored artifacts/.
        helper = camera_helper.helper_path(pinned(manifest.CAMERA_HELPER))
        watcher = camera_helper.helper_path(pinned(manifest.PRESENCE_WATCHER))
    except SightCircuitError as error:
        parser.error(f"the camera half: {error}")
    refusal = runtime_dir_refusal()
    if refusal is not None:
        parser.error(f"the camera half: {refusal}")
    # The digests the camera half's launch is held to: the manifest's own pins for the two files, so that a file
    # changed at any time after the manifest was written, before the window or after, is refused at the launch. The
    # manifest's bytes are read once and must be the manifest the scope record binds (its ``manifest_sha256``, the
    # digest the display's verification at Start compares too), and the pins are taken from those same bytes: a
    # manifest swapped before the window and put back for Start cannot set the camera half's pins.
    digests = paired_pins(parser, args.manifest, args.scope_record)
    config = camera_half_config(flow, {"region": region, "rotation": rotation, "seconds": args.camera_seconds},
                                report_path, helper=helper, watcher=watcher, helper_sha256=digests[0],
                                watcher_sha256=digests[1])
    # The detector, as --camera checks it, before anything is asked and the record spent: one that cannot load, or
    # lacks the flow's class, never shows the panel for nothing.
    try:
        model = create_detector(config.detector)
    except Exception:
        parser.error("the camera half: detector_unavailable")
    if config.target not in model.classes:
        parser.error("the camera half: target_label_unknown")
    return config


# What may end the pre-window check of a camera window as a cancellation (SIGINT raises KeyboardInterrupt already).
PRE_WINDOW_SIGNALS = tuple(getattr(signal, name) for name in ("SIGTERM", "SIGQUIT", "SIGHUP", "SIGTSTP")
                           if hasattr(signal, name))


def window_helper_check(parser, args, prepared, flow, camera):
    """The camera windows' check of the pinned helper, and for a camera run's window of the pinned presence watcher,
    the last thing before the window opens.

    For a window with a camera half (the canary, the targets) or a camera run
    (L-D4, L-D5, LIVE), and only if the scope record would be granted now
    (``RunScope.check`` on the scope the run will ask, which consumes and
    writes nothing): the pinned helper's file digest against the manifest's
    pin, then its ``--describe`` (offline: no camera, no SteamVR call) against
    this checkout's contract digest, a usage error otherwise
    (``pinned_helper_preflight``). With a record that would not be granted,
    or none, nothing is launched here: the window opens and Start refuses by
    name, as before. A signal while the describe runs ends its group
    (``described_contract_digest``) and returns a ``cancelled`` report with
    exit 128 + the signal; None otherwise.

    For a camera run (L-D4, L-D5, LIVE) the pinned presence watcher is
    checked the same way and for the same reason (item L32, review):
    its file digest against the manifest's pin, then its ``--describe``
    (no SteamVR or SDK call), whose ``seconds_range`` must reach the watch
    this run will ask for (``presence.watch_seconds``). A watcher built
    before the range was raised to 1820 s takes at most 120, and without
    this check a LIVE run over 100 s would find that out only after its
    record was spent (``presence_watch_not_armed``). The camera half of a
    paired flow asks for 50 s at most, which every watcher takes, and is
    left to its launch-time checks. At the terminal there is no such check:
    the watch is armed after the record's check, and a run whose watch
    cannot be armed has spent its record.
    """
    if camera is not None:
        helper, pin, what = camera.helper, camera.helper_sha256, "the camera half"
    elif flow in (display_guide.FLOW_L_D4, display_guide.FLOW_L_D5, display_guide.FLOW_LIVE):
        helper, pin, what = pinned(manifest.CAMERA_HELPER), None, "the camera run"
    else:
        return None  # The synthetic boxes' window launches no helper.
    if prepared.make_scope().check() is not None:
        return None
    previous = {number: signal.signal(number, guard.stop_on_signal) for number in PRE_WINDOW_SIGNALS}
    try:
        pinned_preflight(parser, args, prepared, helper, pin, what)
    except guard.CANCELLATION as error:
        report = refused_before_start(prepared.mode, "signal", prepared.blocks, prepared.kind)
        report.update(status="cancelled")
        report["command"]["exit_code"] = 128 + guard.signal_number(error)
        return report
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)
    return None


def pinned_preflight(parser, args, prepared, helper, pin, what):
    """The checks of ``window_helper_check`` themselves, on any thread: the pinned helper and, for a camera run
    (``pin`` None: both pins are then the manifest's), the pinned presence watcher. ``parser.error`` otherwise."""
    watcher_pin = None
    if pin is None:
        pin, watcher_pin = paired_pins(parser, args.manifest, args.scope_record, what)
    pinned_helper_preflight(parser, helper, pin, what)
    if watcher_pin is not None:
        pinned_watcher_preflight(parser, pinned(manifest.PRESENCE_WATCHER), watcher_pin, prepared.seconds, what)


def pinned_helper_preflight(parser, helper, pinned_sha256, what):
    """Before any window and before the record is spent: the helper must be the one the record's manifest pins (its
    file digest, compared first, so that no other binary is ever executed), and that helper's ``--describe`` must
    state this checkout's contract digest. ``parser.error`` otherwise: a usage error, nothing shown, the record
    unspent. The launch-time checks (the source's digest, the stage's or the run's contract prefetch) stay."""
    try:
        path = camera_helper.helper_path(helper)
    except SightCircuitError as error:
        parser.error(f"{what}: {error}")
    if camera_helper.helper_digest(path) != pinned_sha256:
        parser.error(f"{what}: helper_digest_mismatch (the helper is not the one the manifest pins; nothing was run)")
    stated, detail = camera_helper.described_contract_digest(path)  # The pinned helper's --describe, and only it.
    from sightcircuit.camera import native
    if stated != native.contract_digest():
        parser.error(f"{what}: {camera_helper.CONTRACT_DIGEST_MISMATCH} ({detail}); rebuild the helper from this "
                     "checkout before its next use")


WATCHER_RANGE_TOO_SHORT = "presence_watcher_range_too_short"


def pinned_watcher_preflight(parser, watcher, pinned_sha256, seconds, what):
    """Before a camera run's window and before the record is spent: the presence watcher must be the one the
    record's manifest pins (its file digest, compared first, so that no other binary is executed), and its
    ``--describe`` must state a ``--seconds`` range that reaches the watch a run of ``seconds`` asks for.
    ``parser.error`` otherwise: a usage error, nothing shown, the record unspent."""
    try:
        path = camera_helper.helper_path(watcher)
    except SightCircuitError as error:
        parser.error(f"{what}: presence_watcher_{error.reason.removeprefix('helper_')}")
    if camera_helper.helper_digest(path) != pinned_sha256:
        parser.error(f"{what}: presence_watcher_digest_mismatch (the presence watcher is not the one the manifest "
                     "pins; nothing was run)")
    stated, detail = presence.described_seconds_range(path)  # The pinned watcher's --describe, and only it.
    needed = presence.watch_seconds(seconds)
    if stated is None or stated[1] < needed:
        parser.error(f"{what}: {WATCHER_RANGE_TOO_SHORT} ({detail}; this run's watch is {needed} seconds); rebuild "
                     "the presence watcher from this checkout before its next use")


def paired_pins(parser, manifest_path, record_path, what="the camera half"):
    """``(helper_sha256, watcher_sha256)`` from the checkpoint manifest at ``manifest_path``, whose bytes must hash
    to the ``manifest_sha256`` of the scope record at ``record_path``; ``parser.error`` otherwise (named ``what``).
    Nothing is consumed: the record is read, not verified, and the scope verifies it again at the run."""
    record, refusal = scope.read_record(record_path)
    if record is None:
        parser.error(f"{what}: {refusal}")
    try:
        with Path(manifest_path).open("rb") as source:
            data = source.read(manifest.MAX_MANIFEST_BYTES + 1)
    except OSError:
        parser.error(f"{what}: the checkpoint manifest cannot be read")
    if hashlib.sha256(data).hexdigest() != record.get("manifest_sha256"):
        parser.error(f"{what}: scope_manifest_digest_mismatch (the manifest is not the one the record binds)")
    try:
        camera = json.loads(data).get(manifest.CAMERA_GROUP)
        digests = (camera.get(manifest.CAMERA_HELPER), camera.get(manifest.PRESENCE_WATCHER))
    except (ValueError, AttributeError, RecursionError):
        digests = (None, None)
    if not all(type(value) is str and len(value) == 64 for value in digests):
        parser.error(f"{what}: the manifest records no digest for the camera helper and the presence watcher")
    return digests


def check_next_records(parser, args):
    """``--next-record``'s own rules, before anything is asked: only the app takes them, each names a run of its own,
    and every run's report has a free place. The records themselves are checked when their run is due."""
    if not (args.window and args.camera and args.step == LIVE_STEP):
        parser.error(f"--next-record belongs to --window with --camera --step {LIVE_STEP}")
    if len(args.next_record) > MAX_NEXT_RECORDS:
        parser.error(f"--next-record: at most {MAX_NEXT_RECORDS} further records")
    records = [os.path.realpath(path) for path in (args.scope_record, *args.next_record) if path is not None]
    if len(set(records)) != len(records):
        parser.error("--next-record: one record serves one run; name a different record for each")
    for index in range(1, len(args.next_record) + 1) if args.report is not None else ():
        refusal = report_path_refusal(run_report_path(args.report, index))
        if refusal is not None:
            parser.error(refusal)


def main(argv=None):
    coredump.forbid_core_files()  # First: this process can hold frames from a live source.
    raw = [str(item) for item in (sys.argv[1:] if argv is None else argv)]
    if raw[:1] == [WINDOW_WORKER_FLAG]:  # The headset window's run: refused unless its window hands a token.
        worker = argparse.ArgumentParser(prog="camera_hud.py " + WINDOW_WORKER_FLAG)
        worker.add_argument(WINDOW_WORKER_FD_FLAG, type=int, required=True)
        return window_worker_main(worker.parse_args(raw[1:]).window_worker_fd)
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.app:
        return run_launched_app(parser, args)
    if args.runs is not None or args.pictures is not None or args.longest is not None:
        parser.error("--runs, --pictures and --longest belong to --app")
    window_only = args.hold_start is not None or args.watch_seconds is not None
    if window_only and not args.window:
        parser.error("--hold-start and --watch-seconds belong to --window")
    if args.next_record is not None:
        check_next_records(parser, args)
    camera_half = (args.camera_report, args.camera_seconds, args.camera_region, args.camera_rotation)
    paired = args.window and (args.synthetic_picture or args.synthetic_targets)
    if paired and args.camera_report is None:
        parser.error("--window with --synthetic-picture or --synthetic-targets runs its camera run beside the display: "
                     "it needs --camera-report and --allow-camera-input")
    if not paired and any(value is not None for value in camera_half):
        parser.error("--camera-report, --camera-seconds, --camera-region and --camera-rotation belong to --window "
                     "with --synthetic-picture or --synthetic-targets")
    camera = None
    if paired:
        if not args.allow_camera_input:
            parser.error("--camera-report launches the camera helper: --allow-camera-input is required")
        camera = paired_camera(parser, args)
        args.allow_camera_input = False  # The opt-in is the camera half's; the display half is checked without it.
    if args.threshold is not None and (not math.isfinite(args.threshold) or not 0 <= args.threshold <= 1):
        parser.error("--threshold must be between zero and one")
    camera_only, rows_only, device_only = argument_groups(args)
    if args.report is not None:  # Before anything else: a path that cannot be written never costs a run.
        refusal = report_path_refusal(args.report)
        if refusal is not None:
            parser.error(refusal)
    if args.window and (args.validate or args.solve_alignment is not None):
        parser.error("--window belongs to a device mode")
    if args.solve_alignment is not None:
        not_view = (args.allow_camera_input, args.directions is not None, args.orientation, args.target_label, args.cue,
                    args.key_marks, args.mark_labels, args.step, args.fps is not None, args.detector is not None,
                    args.threshold is not None, args.layout is not None, args.alignment is not None, args.helper,
                    args.pictures_per_second is not None, args.glide is not None, args.one_colour, args.no_strength)
        if any(not_view) or rows_only or device_only:
            parser.error("--solve-alignment reads two reports and takes only --region, --rotation, "
                         "--accept-validation-reports and --report")
        try:
            region = None if args.region is None else regions.parse_region(args.region)
            if region is not None:
                regions.Region(*region, rotation=0 if args.rotation is None else args.rotation)
        except ValueError as error:
            parser.error(f"--region: {error}")
        report = solve_alignment(*args.solve_alignment, rotation=0 if args.rotation is None else args.rotation,
                                 region=region, accept_validation=args.accept_validation_reports)
        return emit(args, report, True)
    if args.accept_validation_reports:
        parser.error("--accept-validation-reports belongs to --solve-alignment")
    if args.validate:
        if camera_only or rows_only or device_only:
            parser.error("--validate takes no run arguments")
        report = validate(args.helper)
        save = True
    else:
        hold = None
        if args.window:
            if args.report is None:
                parser.error("--window needs --report: the window always saves the report it ends with")
            if args.cue or args.key_marks or args.mark_labels:
                parser.error("--window shows its own cues and records the wearer's answers: no --cue, --key-marks "
                             "or --mark-labels")
            try:
                display_guide.check_watch_seconds(display_guide.DEFAULT_WATCH_SECONDS if args.watch_seconds is None
                                                  else args.watch_seconds)
                if args.hold_start is not None:
                    hold = window_worker.check_hold_path(args.hold_start, args.report)
            except ValueError as error:
                parser.error(str(error))
            if args.camera and args.step in ("L-D4", "L-D5"):  # The step's timeline, shown as text, recorded as marks.
                args.cue = display_guide.cue_arguments(display_guide.FLOW_L_D4 if args.step == "L-D4"
                                                       else display_guide.FLOW_L_D5)
        prepared = prepare(parser, args)
        if args.window:
            try:
                flow = display_guide.flow_for(prepared)
            except ValueError as error:
                if str(error) == display_guide.WINDOW_L_D5_WAITS:
                    parser.error(f"{error}: L-D5 by window waits for the helper's export contract to allow its 100 s "
                                 "(item L25)")
                parser.error(f"{error}: --window drives --synthetic-boxes, --synthetic-picture and --synthetic-targets "
                             "(each of the last two with its camera run), and --camera --step L-D4, L-D5 or LIVE on the "
                             "box panel")
            cancelled = window_helper_check(parser, args, prepared, flow, camera)
            if cancelled is not None:
                return emit(args, cancelled, False)  # Before the window: nothing ran, the record is unspent.
            if flow == display_guide.FLOW_LIVE:  # The app: its own window, and as many runs as were approved.
                return run_app_window(parser, args, raw, flow, prepared, hold)
            # The headset window (item L20): its Start in place of the typed answer, the same run in a worker.
            report = run_in_window(args, prepared, flow, worker_arguments(raw, flow), hold, camera)
            return emit(args, report, True)  # The window always saves the report it ends with, its block in it.
        report = refused_before_start(prepared.mode, "not_started", prepared.blocks, prepared.kind)
        refusal = None
        with guard.sigterm_cancels():  # The confirmation: a signal here ends a run that never began.
            try:
                refusal = prepared.ask()
                if refusal is not None:  # Nothing is launched, loaded or consulted without the typed answer.
                    report = refused_before_start(prepared.mode, refusal, prepared.blocks, prepared.kind)
            except guard.CANCELLATION as error:
                refusal = "signal"
                report = refused_before_start(prepared.mode, "signal", prepared.blocks, prepared.kind)
                report.update(status="cancelled")
                report["command"]["exit_code"] = 128 + guard.signal_number(error)
        if refusal is None:
            # From here to the report every signal is recorded, never raised: the run stops, its teardown
            # finishes, and the report is the run's own however many signals arrive.
            with guard.cancellation() as recorded:
                report = prepared.execute(recorded)
                # Still inside the guard: a further signal cannot interrupt the saving or the printing.
                return emit(args, report, record_consulted(report))
        # A run that was declined, or refused before its record was consulted, writes no file: the report is on
        # the terminal and the named path stays free for the real run.
        save = record_consulted(report)
    return emit(args, report, save)

if __name__ == "__main__":
    sys.exit(main())
