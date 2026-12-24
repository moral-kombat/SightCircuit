"""Measure in SteamVR's own picture how well the app's boxes sit on the things, without display.

The seventeenth command (work-order item L38). The owner asked for it on
2026-12-24: "Can't we use that display now to troubleshoot and assess how well
the boxes are drawn as a troubleshooting and diagnostic tool?" SteamVR
publishes the wearer's view, the room with our boxes in it, as a virtual video
device (the mirror). Run beside the app, this command looks at that picture for
a bounded time and reports numbers: how often a box is on its thing, how far
off the boxes are, how late they are when the head turns
(``sightcircuit.hud.box_check``).

It is the bounded mirror recognition without display that ``gates.py`` names
as a confirmed use, and it opens no gate. It shows nothing, changes nothing in
the app and has no way to save a picture: its report is all it leaves. Without
``--capture`` it reads device metadata only and opens nothing.
"""
import argparse
import json
import os
from pathlib import Path
import sys
import time

if not __package__:  # Run as a file (self-spawned worker): import the package beside this one.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from sightcircuit.convert import buffer_bgr
from sightcircuit.detection import DETECTORS, create_detector, describe
from sightcircuit.errors import SightCircuitError
from sightcircuit.hud.box_check import BoxCheck
from sightcircuit.hud.boxes import Alignment, parse_alignment
from sightcircuit.pipeline import TimingSample
from sightcircuit.runtime import coredump
from sightcircuit.sources.mirror import capture, launch
from sightcircuit.sources.mirror_device import discover

JUDGE = "yolox-nano"  # The better of the recognizers: here it is the judge, whichever one the app runs with.
MAX_SECONDS, DEFAULT_SECONDS = 60, 30
MAX_FPS = 10  # Reads a second, the most ``capture`` allows: how fast the room moves is measured from one to the next.
NICE = 10  # How far the worker steps back behind the app.
EXTRA_SECONDS = 30  # Beyond the look, for loading the recognizer and for the sums at the end, on a busy headset.
SCOPE = ("Composited mirror only: the boxes as one eye's picture shows them, against a recognizer's own; source "
         "identity, image freshness and what the wearer sees with both eyes unverified")


def new_report():
    return {"report_kind": "steamvr_box_check", "schema_version": 1, "status": "not_started", "cleanup_ok": True,
            "images_saved": False, "display_started": False, "overlay_requested": False,
            "physical_camera_identity": "unverified", "camera_timestamps_available": False, "scope": SCOPE,
            **coredump.status()}


def _worker(job, seconds, outputs, progress, stop, *, backend_factory=None, detector_factory=None):
    """The supervised worker (``sources.mirror.run_worker``): look for ``seconds``, then the numbers; the report.

    ``outputs`` is always empty: this command has none. The detector loads
    before the source opens, so without its model nothing is read. ``capture``
    calls ``on_frame`` in its own loop: a slow look means fewer reads, never a
    queue of old pictures. Whatever was looked at is reported, also when the
    run was stopped or failed; ``status`` says which. An injected
    ``detector_factory`` replaces ``job["detector"]`` and is not described.
    """
    report, looks = dict(new_report(), phase="loading_detector"), TimingSample()
    try:
        progress(report.copy())
        # Before the recognizer loads: its threads take over the priority of the one that starts them.
        report["worker_nice"] = os.nice(NICE)
        detector = create_detector(job["detector"]) if detector_factory is None else detector_factory()
        if detector_factory is None:
            report["detector"] = describe(detector)
        check = BoxCheck(detector)

        def on_frame(data, fmt, _number, observed_ns):
            picture = buffer_bgr(data, fmt["fourcc"], fmt["width"], fmt["height"], fmt["stride_bytes"])
            started = time.monotonic()
            try:
                check.look(picture, observed_ns / 1e9)
            except Exception as error:  # Named here: ``capture`` would call it a failed acquisition.
                raise SightCircuitError("look_failed", f"{type(error).__name__}: {error}") from error
            looks.add((time.monotonic() - started) * 1000)

        report["phase"] = "looking"
        captured, _ = capture(job["candidate"], seconds, stop,
                              lambda snapshot: progress(dict(report, capture=snapshot, look_ms=looks.report())),
                              backend_factory=backend_factory, on_frame=on_frame, max_fps=MAX_FPS)
        # The source is closed. Everything below is arithmetic on numbers.
        report.update(phase="closed", capture=captured, cleanup_ok=captured["cleanup_ok"], look_ms=looks.report(),
                      status=captured["status"])
        if captured["status"] == "captured":
            report["status"] = "checked" if looks.count else "no_frames"
        elif captured["status"] == "error":
            report.update({name: captured[name] for name in ("reason", "error") if name in captured})
        if looks.count:
            report["boxes"] = check.report(Alignment(**job["alignment"]) if job["alignment"] else None)
    except Exception as error:
        report.update(status="error", reason=getattr(error, "reason", "worker_failed"), error=str(error))
    return report


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--capture", action="store_true",
                        help="Opt in to looking at the mirror for a bounded time; default only discovers metadata")
    # No defaults here: a flag that would do nothing without --capture is refused, not ignored.
    parser.add_argument("--device", help="Verified SteamVR virtual node; no physical fallback")
    parser.add_argument("--seconds", type=int, choices=range(1, MAX_SECONDS + 1), metavar=f"1..{MAX_SECONDS}",
                        help=f"How long to look (default {DEFAULT_SECONDS})")
    parser.add_argument("--detector", choices=DETECTORS,
                        help=f"The recognizer that judges where the things are (default {JUDGE}); "
                             "it need not be the app's")
    parser.add_argument("--alignment", metavar="SX,SY,OX,OY,TURN",
                        help="The app's own --alignment in this run; with it the report names one to try next")
    return parser


def main(argv=None):
    coredump.forbid_core_files()  # First: this command's worker holds frames from a live source.
    parser = build_parser()
    args = parser.parse_args(argv)
    given = (args.device, args.seconds, args.detector, args.alignment)
    if not args.capture and any(value is not None for value in given):
        parser.error("--device, --seconds, --detector and --alignment require --capture")
    try:
        alignment = parse_alignment(args.alignment).report() if args.alignment is not None else None
    except ValueError as error:
        parser.error(str(error))
    discovery = discover()
    report = dict(new_report(), status="discovery_only", discovery=discovery, exit_code=0)
    if args.capture:
        seconds, detector = args.seconds or DEFAULT_SECONDS, args.detector or JUDGE
        report = launch(report, discovery, args.device, seconds, worker=_worker, report_factory=new_report,
                        success_status="checked", timeout=seconds + EXTRA_SECONDS,
                        job=lambda candidate: {"candidate": candidate, "detector": detector, "alignment": alignment},
                        fields={"detector_requested": detector, "alignment_given": alignment})
    print(json.dumps(report, indent=2))
    for sentence in report.get("boxes", {}).get("summary", ()):  # Seen also when the report goes to a file.
        print(sentence, file=sys.stderr)
    return report["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
