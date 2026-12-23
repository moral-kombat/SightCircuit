"""The camera recognition report's frame: its kind, version, bounds and statements, its empty form and its writer.

Moved here from ``camera_recognize`` (work-order item L20, part 2) so that
``camera_hud``'s headset window can make and save the report of the camera
run it puts beside the canary's picture and the alignment targets without
importing a command: ``camera_guide``'s worker runs that run, and the
window, like ``camera_guide``'s own, writes its report (an unstarted or
interrupted one included) with ``camera_guide``'s block. ``camera_recognize``
keeps every name. Nothing here opens a camera, reads a frame or lifts a gate.
"""
import json
import os
from pathlib import Path

from sightcircuit import gates
from sightcircuit.camera import contract, presence
from sightcircuit.detection import LIVE_INFERENCE_P95_BUDGET_MS
from sightcircuit.hud.contract import MAX_DISPLAY_AGE_MS
from sightcircuit.runtime import coredump

REPORT_KIND = "camera_recognition"
# 2 adds the timebase, wall-clock times, marks, the target and the summaries (item L15). 3 (item L14): with a region
# or a scan a record's ``box_coordinate_space`` may be ``whole_frame_processing_pixels`` (then ``detector_input_size``
# is not the box space; ``box_space_size`` is) and the report may carry ``view`` and ``scan``.
# 4 (item L16, the presence stop): ``presence_watch`` is always present, each removal entry carries the presence
# fields, ``marks.marks_refused_after_end`` exists and the statuses ``presence_ended`` and ``presence_watch_lost`` may occur.
# 5 (2026-12-03, the cold first frame): ``prime_ms``, the conversion's first use paid before anything was launched,
# and the reason ``camera_path_prime_failed``.
SCHEMA_VERSION = 5
PRIME_FAILED = "camera_path_prime_failed"
# The command's bounds (work-order item S7), inside the helper's own (``contract.LIMITS``: 1800 s, 18000 frames).
MAX_SECONDS, MAX_FRAMES = 30, 300
MAX_FPS = contract.LIMITS["fps"][1]
assert MAX_SECONDS <= contract.LIMITS["max_seconds"][1] and MAX_FRAMES <= contract.LIMITS["max_frames"][1]
DEFAULT_FPS = 5
CAMERA_DATA_STATEMENT = (
    "Detections, labels, scores and boxes derived from camera frames are Camera Data under the Arcturus camera SDK "
    "agreement (sections 1 and 3.2); every per-frame record in this report is Camera Data. The owner's consent "
    "decision of 2026-11-09 allows counts, labels, boxes, inference timings and format metadata to be saved locally "
    "and published in evidence; pixels, stills, previews and calibration data are never saved or published. The "
    "report holds no pixels and is written only to the path the operator names with --report, which is the "
    "operator's explicit action to save it.")
GATE_STATEMENT = ("Confirmed use outside the live-input gate (owner decision 2026-11-09, the E48 pattern): bounded, "
                  "no display, no saved image; every gate stays closed and none is lifted")
SCOPE = ("Bounded recognition on frames the camera helper exported; camera identity, clocks and the pixel path are "
         "what the helper declares; no display, no preview, no still; a device run needs the owner's approval")


def new_report(mode):
    return {"report_kind": REPORT_KIND, "schema_version": SCHEMA_VERSION, "mode": mode, "status": "not_started", "exit_code": 1,
            "cleanup_ok": True, "images_saved": False, "pixels_in_report": False, "display_started": False,
            "overlay_requested": False, "source_kind": "arcturus_camera_export", "live_input_verified": False,
            "camera_data": {"detections_are_camera_data": True, "statement": CAMERA_DATA_STATEMENT,
                            "report_saved_by_operator": False, "report_path": None},
            "gate_statement": GATE_STATEMENT, **gates.claims(),
            "frames_received": 0, "frames_processed": 0, "stale_inputs_skipped": 0, "pending_frames_replaced": 0,
            "labels_seen": [], "maximum_pending_frames": 1, "maximum_input_observation_age_ms": MAX_DISPLAY_AGE_MS,
            "inference_p95_budget_ms": LIVE_INFERENCE_P95_BUDGET_MS, "inference_p95_within_budget": None,
            "confidence_is_calibrated_probability": False, "scope": SCOPE,
            "presence_watch": presence.not_requested(), "prime_ms": None, **coredump.status()}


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
