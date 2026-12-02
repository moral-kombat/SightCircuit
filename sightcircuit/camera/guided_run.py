"""The guided camera run's run side, without its window: its arguments, its bounds, its worker and its reports.

``camera_guide``'s window (item L13) and, since work-order item L20 part 2,
``camera_hud``'s headset window both put a camera run without display in
front of the wearer: ``camera_hud`` beside the canary's picture and the
alignment targets, under one Start. The run itself is ``camera_guide``'s
worker in both (``camera_guide --worker``, launched by path with a token on
an inherited descriptor; it forbids core files first, runs
``camera_recognize.recognize`` within that command's bounds and arms the
presence watch before the helper when one is named). What both windows need
of it is here, moved out of ``camera_guide`` so that no command imports
another: the run's ``Config`` and what the worker is told
(``Config.spec``), the bounds (``run_limits``), the window's handle on the
worker (``Worker``), its deadlines, and the reports of a run that did not
start or whose worker gave none. ``camera_guide`` keeps every name. Nothing
here opens a camera, a bridge or a window, and nothing lifts a gate.
"""
from dataclasses import dataclass, field
import json
from pathlib import Path
import signal
import sys

from sightcircuit.camera import guide as guidance
from sightcircuit.camera import marks, presence, recognition_report
from sightcircuit.camera.confirmation import OPERATOR_WINDOW
from sightcircuit.detection import DEFAULT_DETECTOR, POC_THRESHOLD
from sightcircuit.runtime import window_worker
from sightcircuit.sources import camera_helper

COMMAND = Path(__file__).resolve().parents[1] / "commands" / "camera_guide.py"  # Whose ``--worker`` runs the run.
MAX_SECONDS, MAX_FRAMES, MAX_FPS = recognition_report.MAX_SECONDS, recognition_report.MAX_FRAMES, recognition_report.MAX_FPS
DEFAULT_FPS = recognition_report.DEFAULT_FPS
DEFAULT_TARGET = "bottle"
LEFT_CAMERA = camera_helper.LEFT_CAMERA
GUARD_SECONDS = guidance.GUARD_MS / 1000  # A button is dead for this long after it appears.
START_DWELL_SECONDS = 5.0  # The notice is on the screen this long before Start can be clicked.
CLOSE_DWELL_SECONDS = 3.0  # The result is on the screen this long before Close can be clicked.
# After Stop, or past the run's own deadline, how long the window waits for the worker's report before it sends the
# worker SIGTERM, and then before it gives up and reports that. The worker is never killed: its helper is its own.
WORKER_PATIENCE_SECONDS = 25.0
RUN_MARGIN_SECONDS = camera_helper.LAUNCH_MARGIN_SECONDS + 20  # Beyond max_seconds: the launch, the detector, the joins.
# From the Start click, when a helper whose worker died is gone by its own bound and the reader's watchdog.
HELPER_GONE_MARGIN_SECONDS = camera_helper.LAUNCH_MARGIN_SECONDS
WORKER_FLAG, WORKER_FD_FLAG = "--worker", "--worker-fd"
# What a terminal sends the worker's process group beyond SIGINT, SIGTERM and SIGQUIT: the worker stays in its
# window's group (a Ctrl-C or a hang-up to the group reaches it, as #142's endings need), so it takes these two like
# SIGTERM around its run. It is launched with them blocked (the mask survives exec), so one that arrives before its
# handlers are in is held, not acted on by default (a suspension, or an end without a report), and is delivered to
# them once the run begins; they are blocked again after the run. What the worker launches inherits neither.
WORKER_TERMINAL_SIGNALS = tuple(getattr(signal, name) for name in ("SIGHUP", "SIGTSTP") if hasattr(signal, name))
INTERRUPTED_TEXT = "The run was interrupted. Please wait until the camera reader is certain to have ended"
VALIDATION_SCALE = 0.06  # A four-second step is 0.24 s.
VALIDATION_GUARD_SECONDS = 0.3
VALIDATION_HELPER_ARGS = ("--pixel-path", "cpu_linear", "--fake-scenario")


@dataclass
class Config:
    """One launch of the window: the run it may start and where its report goes."""
    script: str
    helper: str
    report_path: Path
    limits: dict
    camera: int = LEFT_CAMERA
    target: str = DEFAULT_TARGET
    detector: str = DEFAULT_DETECTOR
    threshold: float = POC_THRESHOLD
    helper_args: tuple = ()
    late_frame_limit_ms: int = marks.LATE_FRAME_LIMIT_MS
    removal_end_limit_ms: int = marks.REMOVAL_END_LIMIT_MS
    # Shorter only in the checks, which run the whole flow in seconds; the command line sets none of these.
    scale: float = 1.0
    watch_seconds: float = guidance.WATCH_SECONDS
    guard_seconds: float = GUARD_SECONDS
    start_dwell_seconds: float = START_DWELL_SECONDS
    close_dwell_seconds: float = CLOSE_DWELL_SECONDS
    validation: bool = False  # The worker uses the scripted detector; never set from the command line of a run.
    presence_watcher: str = None  # The sightcircuit-presence-watcher binary, or None for a run without the watch.
    worker_env: dict = field(default_factory=dict)
    # Item L14. ``region`` is ``(x0, y0, x1, y1)`` as fractions of the frame, or None for the whole frame; the scan
    # script ignores both and takes its own schedule, with every detector of ``scan_detectors`` on each frame.
    region: tuple | None = None
    rotation: int = 0
    scan_detectors: tuple = ()
    # Item L18. The release file's path, or None for a window whose Start is not held; the worker is not told.
    hold_start: Path | None = None
    hold_timeout_seconds: float = guidance.HOLD_TIMEOUT_SECONDS  # Shorter only in the checks.
    # Item L20 part 2: the SHA-256 the helper and the watcher must have (camera_hud's headset window passes the
    # checkpoint manifest's); the worker hands them to the run, which refuses a file that differs at the launch.
    # None in camera_guide's own window, whose spec is then what it was.
    helper_sha256: str | None = None
    presence_watcher_sha256: str | None = None

    def spec(self):
        """What the worker is told: the run's arguments, nothing else."""
        return {"helper": str(self.helper), "limits": dict(self.limits), "camera": self.camera, "target": self.target,
                "detector": self.detector, "threshold": self.threshold, "helper_args": list(self.helper_args),
                "late_frame_limit_ms": self.late_frame_limit_ms, "removal_end_limit_ms": self.removal_end_limit_ms,
                "validation": bool(self.validation), "region": None if self.region is None else list(self.region),
                "rotation": self.rotation,
                "scan_detectors": list(self.scan_detectors) if self.script == guidance.SCRIPT_SCAN else None,
                "presence_watcher": None if self.presence_watcher is None else str(self.presence_watcher),
                **({"helper_sha256": self.helper_sha256} if self.helper_sha256 is not None else {}),
                **({"presence_watcher_sha256": self.presence_watcher_sha256}
                   if self.presence_watcher_sha256 is not None else {})}


def run_limits(script, seconds=None, max_frames=None, fps=DEFAULT_FPS):
    """``{fps, max_seconds, max_frames}`` for a script, inside ``camera_recognize``'s bounds, else ``ValueError``."""
    seconds = guidance.DEFAULT_SECONDS[script] if seconds is None else seconds
    if type(seconds) is not int or not 1 <= seconds <= MAX_SECONDS or type(fps) is not int or not 1 <= fps <= MAX_FPS:
        raise ValueError(f"a run is at most {MAX_SECONDS} seconds at 1 to {MAX_FPS} frames a second")
    max_frames = min(MAX_FRAMES, seconds * fps) if max_frames is None else max_frames
    if type(max_frames) is not int or not 1 <= max_frames <= MAX_FRAMES:
        raise ValueError(f"a run is at most {MAX_FRAMES} frames")
    return {"fps": fps, "max_seconds": seconds, "max_frames": max_frames}


def unstarted_report(config, reason):
    """The report of a launch that started no run: ``camera_recognize``'s shape, nothing launched, no model loaded."""
    report = recognition_report.new_report("recognize")
    report.update(confirmation=None, seconds_requested=config.limits["max_seconds"],
                  max_frames_requested=config.limits["max_frames"], fps_requested=config.limits["fps"],
                  cameras_requested=[config.camera], status="error", reason=reason, phase="closed")
    if config.presence_watcher is not None:  # Named and never launched: requested, not armed, nothing to clean up.
        report["presence_watch"] = presence.unstarted_report()
    return report


def interrupted_report(config, reason):
    """The report the window writes for a started run whose worker gave none: the helper's end is not confirmed.

    Nor is the presence watcher's, when one was named: the block says its state is not known.
    """
    report = dict(unstarted_report(config, reason), confirmation=OPERATOR_WINDOW, cleanup_ok=False)
    if config.presence_watcher is not None:
        report["presence_watch"] = presence.unknown_report()
    return report


def arming_seconds(config):
    """What arming the presence watch may add before the helper is launched: nothing without a watcher."""
    return 0.0 if config.presence_watcher is None else presence.READY_WAIT_SECONDS + presence.STOP_WAIT_SECONDS


class Worker(window_worker.RunWorker):
    """The window's handle on the run's process (``window_worker.RunWorker``), this command's ``--worker`` by default."""

    def __init__(self, spec, on_event, *, env=None, command=None, token=None):
        super().__init__(spec, on_event, env=env, token=token, name="camera-guide-worker",
                         blocked_signals=WORKER_TERMINAL_SIGNALS,
                         command=[sys.executable, str(COMMAND), WORKER_FLAG] if command is None
                         else command, fd_flag=WORKER_FD_FLAG)


def saved(config):
    """The report a flow left at its path, or None."""
    try:
        return json.loads(Path(config.report_path).read_text())
    except (OSError, ValueError):
        return None
