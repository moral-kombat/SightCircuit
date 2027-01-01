"""``camera_hud``, the fifteenth command (work-order item L9): its three modes, its refusals and its report.

Cloud checks only. The camera is the stand-in producer (``tests/fake_camera_export.py``) or the helper's fake
backend; the display is the validation bridge, which shows nothing, or the bridge's ``--fixed-hud`` mode against
the fake OpenVR runtime that logs its calls. A device mode is reached here only through a test fixture record:
a temporary checkout with its own manifest and ledger (``tests/test_scope_record.py``), whose pinned bridge is
a copy of the bridge built here and whose pinned helper is the stand-in. Nothing in these tests is SteamVR, the
SDK, a headset or a device, and no gate is open before, during or after.
"""
import ast
import builtins
import contextlib
import copy
import importlib.util
import io
import itertools
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from sightcircuit import gates
from sightcircuit.camera import confirmation, contract
from sightcircuit.commands import COMMANDS
from sightcircuit.detection import sure_scores
from sightcircuit.overlay import DEFAULT_BRIDGE
from sightcircuit.runtime import manifest, scope
from sightcircuit.runtime.supervision import RECORD_AND_POLL
from sightcircuit.sources import camera_helper
from tests import fake_camera_export, fake_presence_watcher, fake_vrclient
from tests import test_scope_record as scope_tests

ROOT = Path(__file__).resolve().parents[1]
NUMPY_CV2 = bool(importlib.util.find_spec("numpy") and importlib.util.find_spec("cv2"))
RUNNABLE = sys.platform.startswith("linux") and NUMPY_CV2 and DEFAULT_BRIDGE.is_file()
NEEDS = "Needs Linux, NumPy, OpenCV and scripts/build_overlay_bridge.sh"
if NUMPY_CV2:
    from sightcircuit.commands import camera_hud, camera_recognize
    from sightcircuit.hud import camera_stage, synthetic_rows
ALL_CLOSED = scope_tests.ALL_CLOSED
LIMITS = {"fps": 5, "max_seconds": 3, "max_frames": 15}
MS = 1_000_000
SURE = dict(zip(("unsure_under", "sure_from"), sure_scores("yolox-nano")))  # As a report of the app's states it.
HOST_MARGIN_MS = 150  # This host's scheduling of the bridge; never a claim about the bridge or a headset.


class Terminal:
    """A stand-in for the operator's terminal: interactive, and it types ``answer``."""

    def __init__(self, answer="yes\n"):
        self.answer, self.asked = answer, 0

    def isatty(self):
        return True

    def readline(self):
        self.asked += 1
        return self.answer

    def fileno(self):
        raise OSError("not a descriptor")


def run_main(arguments, stdin=None):
    """``main(arguments)`` with the terminal replaced: ``(exit code, report, what the terminal showed)``."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(sys, "stdin", stdin if stdin is not None else io.StringIO("")):
        try:
            code = camera_hud.main([str(item) for item in arguments])
        except SystemExit as error:
            return error.code, None, err.getvalue()
    return code, json.loads(out.getvalue()), err.getvalue()


class BoundaryTests(unittest.TestCase):
    """What needs no dependency: the command's place among the commands, and what it may import."""

    def test_it_is_the_fifteenth_command_with_a_wrapper_an_entry_point_and_a_manifest_pin(self):
        import tomllib
        # Seventeen commands since ``camera_guide`` (2026-11-19) and ``box_check`` (2026-12-24) took the places after
        # it; this one is still the fifteenth.
        self.assertEqual((len(COMMANDS), COMMANDS[14], COMMANDS[13]), (17, "camera_hud", "camera_recognize"))
        entry_points = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["scripts"]
        self.assertEqual(entry_points["sightcircuit-camera-hud"], "sightcircuit.commands.camera_hud:main")
        self.assertEqual(len(entry_points), 17)
        self.assertTrue((ROOT / "scripts/camera_hud.py").is_file())
        # Its own manifest group: the wrapper beside the helper it launches; the body is in ``modules``.
        self.assertIn("scripts/camera_hud.py", manifest.CAMERA_HUD_FILES)
        self.assertEqual(manifest.CAMERA_HUD_SCRIPTS, ("scripts/build_camera_helper.sh",
                                                       "scripts/build_presence_watcher.sh", "scripts/camera_hud.py",
                                                       "scripts/stage_scope_record.py"))
        self.assertNotIn("scripts/camera_hud.py", manifest.CHECKPOINT_SCRIPTS)
        current, _ = manifest.observe(ROOT, camera_hud=True)  # The group is optional; a scope record requires it.
        self.assertIn("sightcircuit/commands/camera_hud.py", current["modules"])
        self.assertIn("sightcircuit/runtime/scope.py", current["modules"])
        self.assertEqual(sorted(current["camera_hud"]), sorted(manifest.CAMERA_HUD_FILES))

    def test_neither_camera_command_imports_a_command_and_this_one_never_reaches_the_replay_worker_or_the_live_runner(self):
        for name in ("camera_hud", "camera_recognize"):
            tree = ast.parse((ROOT / "sightcircuit/commands" / f"{name}.py").read_text())
            imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
            imported |= {f"{node.module}.{alias.name}" for node in ast.walk(tree)
                         if isinstance(node, ast.ImportFrom) and node.module for alias in node.names}
            imported |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
            with self.subTest(command=name):
                self.assertEqual({item for item in imported if item.startswith(("sightcircuit.commands", "scripts"))},
                                 set())
            if name == "camera_hud":
                for forbidden in ("sightcircuit.runtime.live", "sightcircuit.runtime.synthetic", "sightcircuit.sources.mirror",
                                  "sightcircuit.sources.replay", "sightcircuit.sources.polled"):
                    self.assertFalse([item for item in imported if item.startswith(forbidden)], forbidden)
                used = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
                used |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
                self.assertEqual(used & {"ReplayWorker", "run_pipeline", "run_recognition", "require_synthetic",
                                         "write_record", "getenv", "MirrorSource"}, set())
                self.assertEqual({node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)
                                  and node.name.startswith("confirm")}, set())
        # The informed start is shared, not copied: both camera commands take it from one module.
        recognize = (ROOT / "sightcircuit/commands/camera_recognize.py").read_text()
        self.assertIn("from sightcircuit.camera.confirmation import", recognize)
        self.assertNotIn("def confirm_on_terminal", recognize)

    def test_the_informed_start_prints_the_notices_and_takes_only_the_typed_yes(self):
        limits = {"fps": 5, "max_seconds": 30, "max_frames": 150}
        shown = io.StringIO()
        self.assertIsNone(confirmation.confirm_on_terminal(limits, (0,), stdin=Terminal(), output=shown,
                                                           notices=(confirmation.DISPLAY_NOTICE,)))
        self.assertEqual(shown.getvalue(), contract.EXPORT_NOTICE + "\n" + confirmation.DISPLAY_NOTICE + "\n" +
                         "Bounds: 150 frames, 30 seconds, 5 frames a second, cameras 0.\nType yes to continue: ")
        for notice in (confirmation.DISPLAY_NOTICE, confirmation.BOX_DISPLAY_NOTICE, confirmation.SYNTHETIC_NOTICE,
                       confirmation.SYNTHETIC_PICTURE_NOTICE):
            self.assertIn("it is not an approval and creates no scope record", notice)
            self.assertIn("Ctrl-C", notice)
            self.assertIn("green input", notice)
        # The box panel's notice, as the owner accepted it on 2026-11-25 (owner decision C of item B5), sentence
        # for sentence: a change to any of them is a change the owner is asked about.
        self.assertEqual([sentence.strip() for sentence in confirmation.BOX_DISPLAY_NOTICE.split(". ")], [
            "camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle "
            "of the view in the headset, for the bounds shown below",
            "A box sits on its object only while the head is still; it trails when the head turns",
            "A box is taken down about one second after the camera frame it came from unless a newer frame shows "
            "it again",
            "The panel shows no camera image",
            "The command saves no image; its report holds counts, labels, timings and format metadata, printed on "
            "this terminal and written to a file only if you named --report",
            # The owner's sentence of 2026-11-28 (item L21), worded since 2026-11-30 with the process id, in every
            # display notice after what is saved.
            "The approval record is marked as used (run id, step, time and process id; no camera data)",
            "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks",
            "Typing yes starts this one run; it is not an approval and creates no scope record."])
        # The strip's display notice and the synthetic rows' notice, sentence for sentence (pinned with item L21,
        # which added the owner's sentence to both; nothing else in them changed).
        self.assertEqual([sentence.strip() for sentence in confirmation.DISPLAY_NOTICE.split(". ")], [
            "camera_hud: shows the names of detected objects, with approximate arrows if asked, on a small tile at "
            "the edge of the view in the headset, for the bounds shown below",
            "A name is taken down about one second after the camera frame it came from unless a newer frame shows "
            "it again",
            "The tile shows no camera image",
            "The command saves no image; its report holds counts, labels, timings and format metadata, printed on "
            "this terminal and written to a file only if you named --report",
            "The approval record is marked as used (run id, step, time and process id; no camera data)",
            "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks",
            "Typing yes starts this one run; it is not an approval and creates no scope record."])
        self.assertEqual([sentence.strip() for sentence in confirmation.SYNTHETIC_NOTICE.split(". ")], [
            "camera_hud --synthetic-rows: shows a counter row on a small tile at the edge of the view in the "
            "headset, for the bounds shown below",
            "In any scheduled pause the tile must go blank within about a second",  # The owner, 2026-12-01.
            "No camera is opened and nothing is detected",
            "Nothing is saved but the report of counts and timings, printed on this terminal and written to a file "
            "only if you named --report",
            "The approval record is marked as used (run id, step, time and process id; no camera data)",
            "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks",
            "Typing yes starts this one run; it is not an approval and creates no scope record."])
        shown = io.StringIO()
        self.assertIsNone(confirmation.confirm_on_terminal(limits, (0,), stdin=Terminal(), output=shown,
                                                           notices=(confirmation.BOX_DISPLAY_NOTICE,)))
        self.assertEqual(shown.getvalue(), contract.EXPORT_NOTICE + "\n" + confirmation.BOX_DISPLAY_NOTICE + "\n" +
                         "Bounds: 150 frames, 30 seconds, 5 frames a second, cameras 0.\nType yes to continue: ")
        # The helper's notice is true of a display command that is given --report (revised with this command).
        self.assertIn("a display command shows the names of detected objects in the headset, with approximate arrows "
                      "or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and "
                      "timings)", contract.EXPORT_NOTICE)  # The clause the owner revised on 2026-11-25 for the panel.
        self.assertNotIn("saves nothing", contract.EXPORT_NOTICE)
        self.assertEqual(contract.VERSION, 4)  # The notice and the layout are unchanged; v3 (item L25) and v4 (L32) raised the run limits.
        self.assertIn("No camera is opened", confirmation.SYNTHETIC_NOTICE)
        self.assertIn("shows no camera image", confirmation.DISPLAY_NOTICE)
        # The recognition command's start is byte for byte what it was: the export notice and the bounds.
        shown = io.StringIO()
        self.assertIsNone(confirmation.confirm_on_terminal(limits, (0, 1), stdin=Terminal(), output=shown))
        self.assertEqual(shown.getvalue(), contract.EXPORT_NOTICE + "\nBounds: 150 frames, 30 seconds, 5 frames a "
                         "second, cameras 0,1.\nType yes to continue: ")
        shown = io.StringIO()
        self.assertIsNone(confirmation.confirm_synthetic_rows(90, 5, stdin=Terminal(), output=shown))
        self.assertEqual(shown.getvalue(), confirmation.SYNTHETIC_NOTICE + "\nBounds: 90 seconds, 5 updates a second, "
                         "no camera.\nType yes to continue: ")
        self.assertNotIn(contract.EXPORT_NOTICE, shown.getvalue())
        for answer, refusal in (("no\n", "confirmation_declined"), ("y\n", "confirmation_declined"),
                                ("YES\n", "confirmation_declined"), ("yes please\n", "confirmation_declined"),
                                ("\n", "confirmation_declined"), ("", "confirmation_unavailable")):
            with self.subTest(answer=answer):
                self.assertEqual(confirmation.confirm_synthetic_rows(90, 5, stdin=Terminal(answer), output=io.StringIO()),
                                 refusal)
        shown = io.StringIO()
        self.assertEqual(confirmation.confirm_synthetic_rows(90, 5, stdin=io.StringIO("yes\n"), output=shown),
                         "confirmation_requires_terminal")
        self.assertEqual(shown.getvalue(), "")  # Nothing is printed to a pipe.


@unittest.skipUnless(RUNNABLE, NEEDS)
class ScheduleTests(unittest.TestCase):
    def test_the_schedule_fills_what_the_stops_leave_and_refuses_what_it_cannot_serve(self):
        plan = synthetic_rows.schedule(90, 3, 3.0)
        self.assertEqual(plan, [("rows", 102), ("stop", 3.0), ("rows", 101), ("stop", 3.0), ("rows", 101),
                                ("stop", 3.0), ("rows", 101)])
        self.assertEqual(sum(value for kind, value in plan if kind == "rows"), 405)  # L-D3 asks for at least 375.
        self.assertGreaterEqual(405, 375)
        self.assertEqual(synthetic_rows.schedule(5, 0, 3.0), [("rows", 25)])
        self.assertEqual((synthetic_rows.UPDATE_HZ, synthetic_rows.MAX_SECONDS, synthetic_rows.EXPIRY_BOUND_MS),
                         (5, scope.STEPS["L-D3"][1], 1020.0))
        for arguments, reason in (((0, 0, 3.0), "seconds"), ((121, 3, 3.0), "seconds"), ((90.0, 3, 3.0), "seconds"),
                                  ((90, -1, 3.0), "stops"), ((90, 9, 3.0), "stops"), ((90, 3, 1.9), "stop_seconds"),
                                  ((90, 3, 10.5), "stop_seconds"), ((90, 3, "3"), "stop_seconds")):
            with self.subTest(arguments=arguments), self.assertRaisesRegex(ValueError, f"synthetic_rows_{reason}_out_of_range"):
                synthetic_rows.schedule(*arguments)
        for arguments in ((6, 3, 2.0), (3, 1, 2.0), (10, 8, 2.0)):
            with self.subTest(arguments=arguments), self.assertRaisesRegex(ValueError, "synthetic_rows_schedule_too_short"):
                synthetic_rows.schedule(*arguments)
        self.assertEqual(synthetic_rows.counter_label(7), "count 0007")


@unittest.skipUnless(RUNNABLE, NEEDS)
class SyntheticBoxesTests(unittest.TestCase):
    """The panel's synthetic picture on the validation bridge: no runtime, no camera, nothing displayed."""

    def driver(self, **options):
        from sightcircuit.hud import synthetic_boxes
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG
        from sightcircuit.observed_frames import ObservedFrameClient
        client = ObservedFrameClient(layout=BOX_PANEL_CONFIG)
        driver = synthetic_boxes.SyntheticBoxes(client, **{"seconds": 4, "stops": 1, "stop_seconds": 2.0, **options})
        sent, submit = [], client.submit_observed

        def record(number, observed_ns, expires_ns, width, height, rgba, **more):
            sent.append((number, expires_ns - observed_ns, (width, height), rgba))
            return submit(number, observed_ns, expires_ns, width, height, rgba, **more)
        client.submit_observed = record
        return driver, sent

    def test_the_picture_is_the_orientation_scene_until_the_first_stop_and_then_its_centre_counts(self):
        from sightcircuit.hud import synthetic_boxes
        from sightcircuit.hud.box_render import draw_boxes
        from sightcircuit.hud.box_scenes import orientation_scene
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL, MAX_DISPLAY_AGE_NS, PanelBox
        from sightcircuit.observed_frames import ObservedFrameClient
        driver, sent = self.driver()
        self.assertEqual(driver.plan, [("rows", 5), ("stop", 2.0), ("rows", 5)])
        report = driver.run()
        self.assertEqual((report["report_kind"], report["status"], report["reason"], report["validation_only"],
                          report["camera_opened"], report["camera_derived"], report["config"]["row"],
                          report["config"]["hud_config_id"]),
                         ("camera_hud_synthetic_boxes", "completed", "schedule", True, False, False,
                          "orientation_scene_then_counter", PANEL.layout_id))
        self.assertEqual((report["updates"]["requested"], report["updates"]["acknowledged_presented"],
                          report["stops"]["reached"], report["stops"]["expired"], report["cleanup"]["ok"]),
                         (10, 10, 1, 1, True))
        # Every update is the panel's megabyte, observed when drawn and due one second later, as the rows are.
        self.assertEqual([item[:3] for item in sent], [(number, MAX_DISPLAY_AGE_NS, (512, 512)) for number in range(1, 11)])
        scene = orientation_scene(PANEL)
        still = draw_boxes(scene, PANEL).tobytes()
        self.assertEqual([item[3] == still for item in sent], [True] * 5 + [False] * 5)  # Unchanged until the stop.
        *corners, centre = scene
        for number, _, _, rgba in sent[5:]:  # After it the centre's name is the update's counter; nothing else moves.
            counted = (*corners, PanelBox(synthetic_rows.counter_label(number), centre.confidence, centre.box_xyxy))
            self.assertEqual(rgba, draw_boxes(counted, PANEL).tobytes())
        self.assertEqual(len({item[3] for item in sent}), 6)
        # What the wearer is told (``SYNTHETIC_BOXES_NOTICE``): five boxes, and the largest, which is wider than
        # tall, should appear at the top left.
        def area(box):
            x0, y0, x1, y1 = box.box_xyxy
            return (x1 - x0) * (y1 - y0)
        x0, y0, x1, y1 = scene[0].box_xyxy
        self.assertEqual((len(scene), scene[0].label, max(scene, key=area), x1 - x0 > y1 - y0),
                         (5, "top left", scene[0], True))
        self.assertLess(max(x1, y1), PANEL.width_px // 2)
        # The notice as the owner accepted it on 2026-11-25, with the clearer sentence about the largest box,
        # sentence for sentence: a change to any of them is a change the owner is asked about.
        self.assertEqual([sentence.strip() for sentence in confirmation.SYNTHETIC_BOXES_NOTICE.split(". ")], [
            "camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view "
            "in the headset, for the bounds shown below",
            "In any scheduled pause the panel must go blank within about a second",  # The owner, 2026-12-01.
            "The largest box, which is wider than tall, should appear at the top left",
            "No camera is opened and nothing is detected",
            "Nothing is saved but the report of counts and timings, printed on this terminal and written to a file "
            "only if you named --report",
            "The approval record is marked as used (run id, step, time and process id; no camera data)",
            "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks",
            "Typing yes starts this one run; it is not an approval and creates no scope record."])
        # The driver is the rows' driver with another picture: only for a client that names the panel, and the
        # rows' driver never draws on it.
        self.assertTrue(issubclass(synthetic_boxes.SyntheticBoxes, synthetic_rows.SyntheticRows))
        with self.assertRaisesRegex(ValueError, "^synthetic_boxes_client_layout_mismatch$"):
            synthetic_boxes.SyntheticBoxes(ObservedFrameClient(), seconds=4, stops=1, stop_seconds=2.0)
        with self.assertRaisesRegex(ValueError, "^synthetic_rows_config_not_fixed$"):
            synthetic_rows.SyntheticRows(ObservedFrameClient(layout=PANEL), seconds=4, stops=1, stop_seconds=2.0, config=PANEL)
        # No stop, no counter: a frozen picture could not be told from a live one, so the boxes refuse it by
        # name. The rows count from their first update and still run without a stop.
        with self.assertRaisesRegex(ValueError, "^synthetic_boxes_need_a_stop$"):
            synthetic_boxes.SyntheticBoxes(ObservedFrameClient(layout=PANEL), seconds=4, stops=0, stop_seconds=2.0)
        self.assertEqual(synthetic_rows.SyntheticRows(ObservedFrameClient(), seconds=4, stops=0, stop_seconds=2.0).plan,
                         [("rows", 20)])

    def test_a_stop_ends_the_synthetic_boxes_at_once_with_the_bridge_closed(self):
        import threading
        driver, sent = self.driver(seconds=20)
        stop = threading.Event()
        timer = threading.Timer(0.7, stop.set)
        started = time.monotonic()
        timer.start()
        self.addCleanup(timer.cancel)
        report = driver.run(stop)
        self.assertLess(time.monotonic() - started, 3)
        self.assertEqual((report["status"], report["reason"], report["complete"], report["cleanup"]["ok"]),
                         ("stopped", "stop_requested", False, True))
        self.assertTrue(0 < len(sent) < 10)
        self.assertIsNotNone(driver.client.process.poll())  # The bridge is gone with the run.


@unittest.skipUnless(RUNNABLE, NEEDS)
class ArgumentTests(unittest.TestCase):
    """The parser refuses a device mode that lacks its opt-ins, its record or its explicit choices."""
    DEVICE = ("--allow-hud-output", "--scope-record", "record.json", "--manifest", "manifest.json", "--seconds", "20")
    CAMERA = ("--camera", "--allow-camera-input", *DEVICE, "--names-only", "--orientation", "identity", "--step", "L-D4")
    LIVE_PANEL = ("--camera", "--allow-camera-input", *DEVICE, "--step", "LIVE", "--layout", "head-fixed-box-panel-v1",
                  "--alignment", "1,1,0,0,0")

    def test_argument_refusals(self):
        cases = (
            ((), "one of the arguments --validate --synthetic-rows --synthetic-boxes --synthetic-targets "
                 "--synthetic-picture --solve-alignment --camera --app is required"),
            (("--synthetic-rows", "--synthetic-boxes", *self.DEVICE), "not allowed with"),
            (("--synthetic-boxes", "--camera", *self.DEVICE), "not allowed with"),
            (("--synthetic-boxes", *self.DEVICE[1:]), "--allow-hud-output is required"),
            (("--synthetic-boxes", *self.DEVICE[:5]), "--scope-record, --manifest and --seconds"),
            (("--synthetic-boxes", *self.DEVICE, "--allow-camera-input"), "--synthetic-boxes never opens the camera"),
            (("--synthetic-boxes", *self.DEVICE, "--layout", "head-fixed-box-panel-v1"), "never opens the camera"),
            (("--synthetic-boxes", *self.DEVICE, "--alignment", "1,1,0,0,0"), "never opens the camera"),
            (("--synthetic-boxes", *self.DEVICE, "--region", "0.25,0.25,0.75,0.75"), "never opens the camera"),
            (("--synthetic-boxes", *self.DEVICE, "--rotation", "90"), "never opens the camera"),
            (("--synthetic-boxes", *self.DEVICE, "--step", "L-D4"), "never opens the camera"),
            (("--synthetic-boxes", *self.DEVICE[:-1], "111"), "--seconds must be 1..110 for --synthetic-boxes"),
            (("--synthetic-boxes", *self.DEVICE[:-1], "8"), "synthetic_rows_schedule_too_short"),
            # Without a stop the boxes' counter never appears: refused by name. The rows keep their own rule.
            (("--synthetic-boxes", *self.DEVICE, "--stops", "0"), "synthetic_boxes_need_a_stop"),
            (("--synthetic-boxes", *self.DEVICE, "--helper", "x"), "--helper is for --validate"),
            (("--validate", "--camera"), "not allowed with"),
            (("--validate", "--seconds", "5"), "--validate takes no run arguments"),
            (("--validate", "--allow-hud-output"), "--validate takes no run arguments"),
            (("--validate", "--names-only"), "--validate takes no run arguments"),
            (("--synthetic-rows", *self.DEVICE[1:]), "--allow-hud-output is required"),
            (("--synthetic-rows", "--allow-hud-output", "--seconds", "20"), "--scope-record, --manifest and --seconds"),
            (("--synthetic-rows", *self.DEVICE[:5]), "--scope-record, --manifest and --seconds"),
            (("--synthetic-rows", *self.DEVICE, "--allow-camera-input"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE, "--target-label", "bottle"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE[:-1], "121"), "--seconds must be 1..110 for --synthetic-rows"),
            (("--synthetic-rows", *self.DEVICE[:-1], "111"), "--seconds must be 1..110 for --synthetic-rows"),
            (("--synthetic-rows", *self.DEVICE, "--fps", "5"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE, "--pictures-per-second", "30"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE, "--glide", "1"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE, "--one-colour"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE, "--no-strength"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE, "--detector", "mobilenet-ssd"), "never opens the camera"),
            (("--synthetic-rows", *self.DEVICE, "--threshold", "0.5"), "never opens the camera"),
            ((*self.CAMERA, "--stops", "2"), "--stops and --stop-seconds belong to --synthetic-rows, --synthetic-boxes "
                                             "and --synthetic-picture"),
            ((*self.CAMERA, "--stop-seconds", "3"), "--stops and --stop-seconds belong to --synthetic-rows"),
            (("--validate", "--stops", "1"), "--validate takes no run arguments"),
            ((*self.CAMERA, "--report", "/nonexistent-directory/run.json"), "is not an existing directory"),
            ((*self.CAMERA, "--report", "run.txt"), "--report needs a .json path"),
            ((*self.CAMERA, "--report", str(ROOT / "evaluation/seed.json")),
             "already exists; a report is never overwritten"),
            (("--synthetic-rows", *self.DEVICE[:-1], "8"), "synthetic_rows_schedule_too_short"),
            (("--synthetic-rows", *self.DEVICE, "--helper", "x"), "--helper is for --validate"),
            (("--camera", *self.DEVICE, "--names-only", "--orientation", "identity"), "--allow-camera-input is required"),
            (("--camera", "--allow-camera-input", *self.DEVICE[1:]), "--allow-hud-output is required"),
            (("--camera", "--allow-camera-input", *self.DEVICE, "--names-only", "--orientation", "identity"),
             "--camera needs --step (L-D4, L-D5 or LIVE)"),
            ((*self.CAMERA[:-1], "L-D3"), "invalid choice"),
            (("--synthetic-rows", *self.DEVICE, "--step", "L-D4"), "never opens the camera"),
            (("--camera", "--allow-camera-input", *self.DEVICE, "--step", "L-D4"), "neither has a default"),
            (("--camera", "--allow-camera-input", *self.DEVICE, "--step", "L-D4", "--names-only"), "neither has a default"),
            (("--camera", "--allow-camera-input", *self.DEVICE, "--step", "L-D4", "--orientation", "identity"),
             "neither has a default"),
            ((*self.CAMERA, "--directions"), "not allowed with"),
            ((*self.CAMERA[:-3], "sideways", "--step", "L-D4"), "invalid choice"),
            # Each step bounds its own runs (item L32): L-D4 at 40 s, L-D5 at 100 s, LIVE at 1800 s.
            ((*self.CAMERA[:8], "41", *self.CAMERA[9:]), "--seconds must be 1..40 for --camera --step L-D4"),
            ((*self.CAMERA[:8], "0", *self.CAMERA[9:]), "--seconds must be 1..40 for --camera --step L-D4"),
            ((*self.CAMERA[:8], "101", *self.CAMERA[9:-1], "L-D5"), "--seconds must be 1..100 for --camera --step L-D5"),
            ((*self.CAMERA[:8], "1801", *self.CAMERA[9:-1], "LIVE"), "--seconds must be 1..1800 for --camera --step LIVE"),
            # LIVE runs until Stop, removal or its bound: no cue, no mark and no target verdict.
            ((*self.CAMERA[:-1], "LIVE", "--cue", "5:out_of_view"), "--step LIVE runs until Stop, removal or its bound"),
            ((*self.CAMERA[:-1], "LIVE", "--key-marks"), "no --cue, --key-marks, --mark-labels or --target-label"),
            ((*self.CAMERA[:-1], "LIVE", "--mark-labels", "near"), "--step LIVE runs until Stop, removal or its bound"),
            ((*self.CAMERA[:-1], "LIVE", "--target-label", "bottle"), "--step LIVE runs until Stop, removal or its bound"),
            ((*self.CAMERA, "--target-label", "unicorn"), "--target-label must be a class"),
            ((*self.CAMERA, "--cue", "5:turn_away"), ""),
            ((*self.CAMERA, "--helper", "/tmp/helper"), "--helper is for --validate"),
            ((*self.CAMERA, "--bridge", "/tmp/bridge"), "unrecognized arguments"),
            ((*self.CAMERA, "--cameras", "0,1"), "unrecognized arguments"),
            ((*self.CAMERA, "--threshold", "2"), "--threshold must be between zero and one"),
            # The boxes glide in the app's own run and nowhere else (item L36).
            ((*self.CAMERA, "--pictures-per-second", "30"), "--pictures-per-second belongs to --step LIVE on the box panel"),
            ((*self.CAMERA[:-1], "LIVE", "--pictures-per-second", "0"),
             "--pictures-per-second belongs to --step LIVE on the box panel"),
            ((*self.CAMERA, "--pictures-per-second", "61"), "invalid choice"),
            (("--validate", "--pictures-per-second", "30"), "--validate takes no run arguments"),
            (("--solve-alignment", "a.json", "b.json", "--pictures-per-second", "30"), "--solve-alignment reads two reports"),
            ((*self.CAMERA, "--glide", "1.5"), "--glide belongs to --step LIVE on the box panel"),
            ((*self.CAMERA[:-1], "LIVE", "--glide", "1"), "--glide belongs to --step LIVE on the box panel"),
            *(((*self.LIVE_PANEL, "--glide", times), "--glide takes 0.25 to 4") for times in ("0", "0.2", "4.1", "-1", "nan", "inf")),
            ((*self.LIVE_PANEL, "--glide", "soft"), "invalid float value"),
            ((*self.LIVE_PANEL, "--glide", "2", "--pictures-per-second", "0"), "--glide needs boxes that glide"),
            (("--validate", "--glide", "1"), "--validate takes no run arguments"),
            (("--solve-alignment", "a.json", "b.json", "--glide", "1"), "--solve-alignment reads two reports"),
            # And only there do they have more than one colour (item L40).
            ((*self.CAMERA, "--one-colour"), "--one-colour belongs to --step LIVE on the box panel"),
            ((*self.CAMERA[:-1], "LIVE", "--one-colour"), "--one-colour belongs to --step LIVE on the box panel"),
            (("--validate", "--one-colour"), "--validate takes no run arguments"),
            (("--solve-alignment", "a.json", "b.json", "--one-colour"), "--solve-alignment reads two reports"),
            # Nor does any other step write the strength of a match (item L48).
            ((*self.CAMERA, "--no-strength"), "--no-strength belongs to --step LIVE on the box panel"),
            ((*self.CAMERA[:-1], "LIVE", "--no-strength"), "--no-strength belongs to --step LIVE on the box panel"),
            (("--validate", "--no-strength"), "--validate takes no run arguments"),
            (("--solve-alignment", "a.json", "b.json", "--no-strength"), "--solve-alignment reads two reports"),
        )
        for arguments, message in cases:
            with self.subTest(arguments=arguments[:4], message=message), \
                    mock.patch.object(camera_hud, "run_camera") as camera, \
                    mock.patch.object(camera_hud, "run_synthetic_rows") as rows, \
                    mock.patch.object(camera_hud, "validate") as validate:
                code, report, shown = run_main(arguments, Terminal())
                self.assertEqual((code, report), (2, None))
                self.assertIn(message, shown)
                for called in (camera, rows, validate):
                    called.assert_not_called()

    def test_only_the_app_draws_its_boxes_in_the_apps_look_and_lets_them_glide(self):
        # And only the app looks at the camera 8 times a second unless it is told otherwise (item L36).
        panel = ["--layout", "head-fixed-box-panel-v1", "--alignment", "1,1,0,0,0"]
        strip = ["--names-only", "--orientation", "identity"]
        # There things are named by the recognizer the owner chose, and a box is sure or not by its scores, unless told
        # otherwise (item L40).
        ssd, yolox = "mobilenet-ssd", "yolox-nano"
        self.assertNotEqual(sure_scores(ssd), sure_scores(yolox))
        for step, display, look, pictures, fps, detector, one_colour, glide in (
                ("LIVE", panel, "neon", 30, 8, yolox, False, 1), ("L-D4", panel, "plain", 0, 5, ssd, True, 1),
                ("L-D5", panel, "plain", 0, 5, ssd, True, 1),
                ("LIVE", strip, "plain", 0, 8, yolox, True, 1), ("L-D5", strip, "plain", 0, 5, ssd, True, 1),
                ("L-D5", [*panel, "--detector", yolox], "plain", 0, 5, yolox, True, 1),
                ("LIVE", [*panel, "--pictures-per-second", "0"], "neon", 0, 8, yolox, True, 1),
                ("LIVE", [*panel, "--detector", ssd], "neon", 30, 8, ssd, False, 1),
                ("LIVE", [*panel, "--detector", ssd, "--one-colour"], "neon", 30, 8, ssd, True, 1),
                ("LIVE", [*panel, "--no-strength"], "neon", 30, 8, yolox, False, 1),
                ("LIVE", [*panel, "--glide", "1.5"], "neon", 30, 8, yolox, False, 1.5),
                ("LIVE", [*panel, "--pictures-per-second", "15", "--fps", "5"], "neon", 15, 5, yolox, False, 1)):
            parser = camera_hud.build_parser()
            args = parser.parse_args(["--camera", "--allow-camera-input", "--allow-hud-output", "--manifest", "m",
                                      "--scope-record", "r", "--seconds", "20", "--step", step, *display])
            with self.subTest(step=step, display=display), \
                    mock.patch.object(camera_hud, "run_camera", return_value={}) as run:
                prepared = camera_hud.prepare(parser, args)
                self.assertEqual(prepared.one_colour, one_colour)  # What the app's first page goes by.
                prepared.execute([])
                asked = run.call_args.kwargs
                self.assertEqual((asked["box_look"], asked["pictures_per_second"], asked["detector"], asked["box_sure"],
                                  asked["glide"]), (look, pictures, detector, None if one_colour else sure_scores(detector), glide))
                # Each name has the strength of its match after it where the boxes glide, unless told otherwise (item L48).
                self.assertIs(asked["box_strength"], pictures > 0 and "--no-strength" not in display)
                self.assertEqual(run.call_args.args[0], {"fps": fps, "max_seconds": 20, "max_frames": fps * 20})

    def test_the_command_has_no_option_that_names_another_binary_camera_or_source_for_a_device_mode(self):
        options = {option for action in camera_hud.build_parser()._actions for option in action.option_strings}
        self.assertEqual(options & {"--bridge", "--cameras", "--helper-arg", "--source", "--device", "--mirror",
                                    "--approve", "--yes", "--force", "--no-confirm", "--run-id"}, set())
        # Nor one that names a presence watcher or turns the watch off: a displayed camera run always holds it.
        # The one option that says "watch" is the headset window's passthrough watch after the run (item L20): it
        # takes 10 or 30 seconds and nothing about the presence watcher.
        self.assertEqual({option for option in options if "presence" in option or "watch" in option},
                         {"--watch-seconds"})
        action, = [action for action in camera_hud.build_parser()._actions if "--watch-seconds" in action.option_strings]
        self.assertEqual((action.dest, action.type), ("watch_seconds", int))
        from sightcircuit.hud import display_guide
        self.assertEqual(display_guide.WATCH_SECONDS, (10, 30))
        self.assertLessEqual({"--validate", "--synthetic-rows", "--synthetic-boxes", "--synthetic-targets",
                              "--synthetic-picture",
                              "--solve-alignment", "--dwell-seconds", "--camera", "--allow-hud-output",
                              "--allow-camera-input",
                              "--scope-record", "--manifest", "--seconds", "--step", "--directions", "--names-only",
                              "--orientation", "--target-label", "--cue", "--key-marks", "--mark-labels", "--report",
                              "--app", "--runs", "--pictures", "--longest"},
                             options)
        # L-D2's record does not name a picture, so the mode shows the one documented picture and takes no other.
        self.assertNotIn("--image-id", options)
        self.assertEqual(camera_hud.G10_WINDOW, {"window_seconds": 60.0, "fraction": 0.9, "max_gap_seconds": 2.0})
        # The camera mode's bound is the export contract's (1800 s since item L32; 100 before), and each step's is its own.
        self.assertEqual((camera_hud.MAX_SECONDS, camera_hud.RUNNER), (1800, "camera_hud"))
        self.assertEqual(camera_hud.CAMERA_STEPS, ("L-D4", "L-D5", "LIVE"))
        self.assertEqual([camera_hud.step_seconds(step) for step in camera_hud.CAMERA_STEPS], [40, 100, 1800])
        self.assertEqual(camera_hud.MAX_REPORT_BYTES, 65536 + 20480)


class GuidePages:
    """The camera HUD guide's two pages, read as one text: the operator's page, then the suspended acceptance steps.

    The second page holds most of the commands, and its steps follow the rules of the first. Whoever checks the
    guide (this file and the tests of the windows, the picture, the targets and the app) therefore reads both, so
    every command, pinned sentence and release file is checked wherever it stands.
    """
    def __init__(self, *paths):
        self.paths = paths

    def read_text(self):
        return "\n".join(path.read_text() for path in self.paths)


@unittest.skipUnless(RUNNABLE, NEEDS)
class GuideAndTemplateTests(unittest.TestCase):
    """The guide's commands parse with the real parsers, and the device report template follows the reports."""
    GUIDE = GuidePages(ROOT / "docs/guides/camera-hud.md", ROOT / "docs/guides/camera-hud-steps.md")
    TEMPLATE = ROOT / "docs/templates/camera-hud-device-report.json"

    def commands(self, script, **variables):
        """The arguments of every documented ``script`` command line, in the guide's order.

        A block may set a shell variable on a line of its own (``ROTATION=90``) and use it (``"$ROTATION"``): the
        value is a parameter of the example, so ``variables`` may give another, and the line is expanded as a
        shell would expand it. A variable that no block sets is an error here, as it would be at the terminal.
        """
        import re
        import shlex
        blocks = re.findall(r"```bash\n(.*?)```", self.GUIDE.read_text(), re.S)
        found = []
        for block in blocks:
            values = {}
            for line in block.replace("\\\n", " ").splitlines():
                assignment = re.fullmatch(r"([A-Z_]+)=(\S+)", line.strip())
                if assignment:
                    values[assignment[1]] = str(variables.get(assignment[1], assignment[2]))
                elif script in line:
                    tokens = shlex.split(line.rstrip("&").strip())
                    tokens = [re.sub(r"\$([A-Z_]+)", lambda match: values[match[1]], token) for token in tokens]
                    found.append(tokens[tokens.index(script) + 1:])
        return found

    def test_every_documented_command_parses_and_names_its_opt_ins_record_and_manifest(self):
        from scripts import checkpoint_manifest
        commands = self.commands("scripts/camera_hud.py")
        # The operator's page: validate, and the window's LIVE run on the panel (item L32). The page of the acceptance
        # steps, first by window on the panel (item L20): the synthetic boxes; the canary (L-D2) and the alignment
        # targets (B4), each with its camera run, and the solver on the targets' two reports, which launches nothing
        # (``tests/test_paired_window.py``); L-D4 and L-D5 (``tests/test_display_window.py``). Then the same at the
        # terminal: the boxes, the picture (``tests/test_synthetic_picture.py`` checks it further), the targets and the
        # solver (``tests/test_synthetic_targets.py`` checks both further) and L-D4. Last the strip: the rows, L-D4, L-D5.
        self.assertEqual(len(commands), 16)
        modes = []
        for arguments in commands:
            with self.subTest(arguments=arguments[:1]), contextlib.redirect_stderr(io.StringIO()):
                args = camera_hud.build_parser().parse_args(arguments)
                synthetic = (args.synthetic_rows or args.synthetic_boxes or args.synthetic_targets
                             or args.synthetic_picture)
                modes.append("validate" if args.validate else "rows" if args.synthetic_rows else
                             "boxes" if args.synthetic_boxes else "targets" if args.synthetic_targets else
                             "picture" if args.synthetic_picture else
                             "solve" if args.solve_alignment else "camera" if args.layout is None else "panel")
                if args.solve_alignment:
                    self.assertFalse(args.allow_hud_output or args.scope_record or args.manifest or args.seconds)
                elif not args.validate:
                    self.assertTrue(args.allow_hud_output and args.scope_record and args.manifest and args.report)
                    step = args.scope_record.stem.removeprefix("scope-").removesuffix("-panel")
                    # The panel's examples name their own record and report, so they never meet the strip's.
                    self.assertEqual((args.scope_record.stem.endswith("-panel"), args.report.stem.endswith("-panel")),
                                     (modes[-1] in ("boxes", "panel", "targets", "picture"),) * 2)
                    allowance = camera_hud.SYNTHETIC_ALLOWANCE_SECONDS if synthetic else 0
                    self.assertLessEqual(args.seconds + allowance, scope.STEPS[step][1])  # Within the record's bound.
                    self.assertEqual(args.step, None if synthetic else step)
                if args.camera:
                    self.assertTrue(args.allow_camera_input)
                    # Step LIVE (item L32) is judged on nothing: no target label, no cue, no mark.
                    self.assertEqual(args.target_label, None if args.step == "LIVE" else "bottle")
                    if args.step == "LIVE":
                        self.assertEqual((args.cue, args.key_marks, args.mark_labels, args.seconds), ([], False, "", 600))
                    from sightcircuit.camera import marks
                    marks.check_cues(marks.parse_cue(text, args.seconds) for text in args.cue)
                    marks.check_mark_labels(item for item in args.mark_labels.split(",") if args.mark_labels)
                    if args.layout is None:  # The strip: names only, with the orientation stated.
                        self.assertTrue(args.orientation and args.directions is False)
                        self.assertEqual((args.region, args.rotation, args.alignment), (None, None, None))
                    else:  # The panel: none of the strip's three, and the view of B4's solve (the worked example's).
                        self.assertEqual((args.orientation, args.directions, args.layout, args.region, args.rotation,
                                          args.alignment),
                                         (None, None, "head-fixed-box-panel-v1", "0.07,0.33,0.93,0.97", 90,
                                          "1.093121,0.874402,0.012310,-0.031077,0"))
                if synthetic:
                    self.assertEqual((args.layout, args.region, args.rotation, args.alignment), (None,) * 4)
                if synthetic and not (args.synthetic_targets or args.synthetic_picture):
                    plan = synthetic_rows.schedule(args.seconds, args.stops, args.stop_seconds)
                    self.assertGreaterEqual(sum(value for kind, value in plan if kind == "rows"), 375)  # Row G9.
        self.assertEqual(modes, ["validate", "panel",
                                 "boxes", "picture", "targets", "solve", "panel", "panel",
                                 "boxes", "picture", "targets", "solve", "panel",
                                 "rows", "camera", "camera"])
        # No documented command names a watcher or turns the watch off: there is no such option.
        # (``--watch-seconds`` is the headset window's passthrough watch after the run, 10 or 30 s, not the presence
        # watch; nothing else may say "watch".)
        self.assertFalse([argument for arguments in commands for argument in arguments
                          if "watch" in argument and argument != "--watch-seconds"])
        # The strip's L-D5 command, the guide's last, can pass row G10: under an ideal run (the label up from the
        # bridge's ready until the out_of_view cue, down for the cued pause, up again to the end) a contiguous 60 s
        # window qualifies, even when the bridge takes its whole ready wait and the client's bound ends the run that
        # much early.
        from sightcircuit.camera import marks as camera_marks
        from sightcircuit.hud.contract import BRIDGE_READY_WAIT_SECONDS
        final = camera_hud.build_parser().parse_args(commands[15])
        cued = dict((label, offset_ms / 1000) for offset_ms, label in
                    (camera_marks.parse_cue(text, final.seconds) for text in final.cue))
        self.assertEqual((final.step, final.seconds, sorted(cued)), ("L-D5", 100, ["in_view", "out_of_view"]))
        for late in (0.0, float(BRIDGE_READY_WAIT_SECONDS)):  # The cues count from the first frame.
            ideal = [(late, late + cued["out_of_view"]), (late + cued["in_view"], float(final.seconds))]
            verdict = camera_stage.window_verdict(ideal, float(final.seconds), **camera_hud.G10_WINDOW)
            with self.subTest(bridge_ready_after=late):
                self.assertTrue(verdict["found"], verdict)
                self.assertGreaterEqual(cued["out_of_view"], 60 + 5)  # The pause comes after the window, with margin.
        earlier = camera_stage.window_verdict([(0.0, 40.0), (45.0, 90.0)], 90.0, **camera_hud.G10_WINDOW)
        self.assertFalse(earlier["found"])  # The schedule this replaced: a pause in the middle leaves no window.
        written = []
        for arguments in self.commands("scripts/checkpoint_manifest.py"):
            parsed = checkpoint_manifest.build_parser().parse_args(arguments)
            written += [parsed.camera_hud] if parsed.write is not None else []
        self.assertEqual(written, [True])  # The manifest is written with the camera HUD's group asked for.
        # The preflight (review of #116): the run without display arms the same watcher and asks for no record.
        # Its one documented command goes through ``camera_recognize``'s own parser and argument checks up to
        # the typed answer, which is refused here, so nothing is launched.
        from sightcircuit.camera import presence
        from sightcircuit.commands import camera_recognize
        preflight, = self.commands("scripts/camera_recognize.py")
        self.assertFalse([argument for argument in preflight if "scope" in argument or "manifest" in argument])
        printed = io.StringIO()
        with mock.patch.object(camera_recognize, "confirm_on_terminal", return_value="confirmation_refused") as asked, \
                mock.patch.object(camera_recognize, "recognize", side_effect=AssertionError("run")), \
                contextlib.redirect_stdout(printed), contextlib.redirect_stderr(io.StringIO()):
            code = camera_recognize.main(preflight)
        asked.assert_called_once_with({"fps": 5, "max_seconds": 2, "max_frames": 5}, (0,))
        report = json.loads(printed.getvalue())
        self.assertEqual((code, report["status"], report["reason"], report["cameras_requested"],
                          report["presence_watch"]), (1, "error", "confirmation_refused", [0], presence.unstarted_report()))
        self.assertEqual((preflight[preflight.index("--helper") + 1], preflight[preflight.index("--presence-watcher") + 1]),
                         (manifest.CAMERA_HELPER, manifest.PRESENCE_WATCHER))  # The pinned files, at their paths.
        text = " ".join(self.GUIDE.read_text().split())
        for sentence in ("This guide is a procedure, not an approval.",
                         # What has run on the headset, and that none of it is accepted (up to E124).
                         "Camera boxes have been shown in the headset on seven days: first light on 28 November 2026 "
                         "([E109](../evidence/e109.md)), session 1 on 22 December 2026 ([E118](../evidence/e118.md)), "
                         "sessions 2 and 3 on 24 December 2026 ([E119](../evidence/e119.md), [E120](../evidence/e120.md)), "
                         "session 4 on 25 December ([E121](../evidence/e121.md)), session 5 on 26 December "
                         "([E122](../evidence/e122.md)), session 6 on 28 December ([E123](../evidence/e123.md)) and "
                         "session 7 on 1 January 2027 ([E124](../evidence/e124.md)).",
                         "the longest 7 min 54 s ([E119](../evidence/e119.md), [E120](../evidence/e120.md), [E121](../evidence/e121.md), "
                         "[E122](../evidence/e122.md), [E123](../evidence/e123.md), [E124](../evidence/e124.md)). "
                         "None of it is accepted.",
                         "not a cryptographic one", "No screen showing the Frame's desktop, the replay window or the "
                         "SteamVR mirror may be in the cameras' view", "no software path in this checkout touches it",
                         "white service LED", "its seconds count from then", "G2 recovery ready",
                         "It is not an approval, it creates no record and it opens nothing",
                         # The watch, the panel's steps and the helper's rebuild (work-order item B5).
                         "Every `--camera` run holds the presence watch, on either layout",
                         "A run whose watch cannot be armed has therefore spent its record",
                         "It holds no presence watch, because nothing it shows came from a camera",
                         "The run ends by itself at its bound and on Ctrl-C exactly as `--synthetic-rows` does",
                         "the Frame manager replaces them with the solve's, in the staging command and the run command alike",
                         # The one rule on old helpers. It took the place of two dated ones, for the helpers of before
                         # 2026-11-25 and for the version 3 helpers of before the watch sentence of 2026-11-30; the
                         # helper reference, below, keeps those.
                         "A helper built from an earlier revision must be rebuilt before its next use",
                         "a helper built from another contract text is refused by name until it is rebuilt "
                         "(`contract_digest_mismatch`",
                         "On the box panel, the synthetic boxes (L-D3) and camera boxes have run on the Frame; the canary's "
                         "picture (L-D2) and the alignment targets (B4) have not, and no step on the panel has been accepted."):
            self.assertIn(sentence, text)
        self.assertIn("(guides/camera-hud.md)", (ROOT / "docs/on-device.md").read_text())
        helper_reference = " ".join((ROOT / "docs/reference/camera-helper-build.md").read_text().split())
        self.assertIn("a helper built before that change must be rebuilt before its next use", helper_reference)
        self.assertIn("a version 3 helper built from a checkout without this change must be rebuilt before its next use",
                      helper_reference)
        self.assertIn("since then a version 3 helper built from a checkout without the change is refused by name",
                      helper_reference)
        self.assertIn("ends the run `refused`/`contract_digest_mismatch` with nothing launched for the export",
                      helper_reference)
        from sightcircuit.camera import native
        self.assertIn(native.contract_digest(), helper_reference)  # The digest the page names is this checkout's.

    def test_each_documented_staging_command_writes_the_record_its_run_command_asks_for(self):
        # Each staging command in the guide, through the staging tool's parser and the scope's own rules, paired with
        # every run command documented for the record it writes (the one that names its file), through the command's
        # parser and the conversions ``main`` applies: the same layout and step, the view the record would state is
        # the view the run asks for (region, rotation, alignment, the watch), and the run's seconds are within the
        # step's bound. Since L12's third review the panel's camera commands take B4's view (REGION, ALIGNMENT), and
        # L-D5 on the panel has its window command. ``DocumentedPairsInTheFixtureTests`` grants each pair for real.
        from scripts import stage_scope_record
        from sightcircuit.hud.contract import fixed_layout
        staged = [stage_scope_record.build_parser().parse_args(arguments)
                  for arguments in self.commands("scripts/stage_scope_record.py")]
        runs = [args for args in (camera_hud.build_parser().parse_args(arguments)
                                  for arguments in self.commands("scripts/camera_hud.py"))
                if not (args.validate or args.solve_alignment)]
        self.assertEqual([(args.step, args.layout) for args in staged],
                         [("LIVE", "head-fixed-box-panel-v1"),
                          ("L-D3", "head-fixed-box-panel-v1"), ("L-D2", "head-fixed-box-panel-v1"),
                          ("B4", "head-fixed-box-panel-v1"), ("L-D4", "head-fixed-box-panel-v1"),
                          ("L-D5", "head-fixed-box-panel-v1"),
                          ("L-D3", "fixed-edge-hud-v1"), ("L-D4", "fixed-edge-hud-v1")])
        # The LIVE record is staged for ten minutes, below the step's 1800 s, and its run asks for no more.
        self.assertEqual([(args.step, args.max_seconds) for args in staged if args.max_seconds is not None],
                         [("LIVE", 600)])
        paired_runs = 0
        for args in staged:
            mine = [run for run in runs if run.scope_record.name == args.out.name]
            with self.subTest(step=args.step, layout=args.layout):
                self.assertTrue(mine, "a staging command with no run command for its record")
                self.assertEqual(args.valid_minutes, 60)
                source, layout = scope.STEPS[args.step][0], fixed_layout(args.layout)
                camera = source == scope.CAMERA_LEFT
                watch = stage_scope_record.PRESENCE_WATCH.get(args.presence_watch) if camera else False
                if not camera:
                    self.assertEqual((args.region, args.rotation, args.alignment, args.presence_watch), (None,) * 4)
                else:
                    self.assertEqual(args.presence_watch, "required")
                recorded, refusal = scope.view_value(source, layout, args.region, args.rotation, args.alignment, watch)
                self.assertIsNone(refusal)
                for run in mine:
                    paired_runs += 1
                    asked, refusal = documented_run_view(run, layout)
                    self.assertEqual((asked, refusal), (recorded, None))
                    synthetic = run.synthetic_rows or run.synthetic_boxes or run.synthetic_targets or run.synthetic_picture
                    allowance = camera_hud.SYNTHETIC_ALLOWANCE_SECONDS if synthetic else 0
                    self.assertLessEqual(run.seconds + allowance, scope.STEPS[args.step][1])
                    if args.max_seconds is not None:  # A record staged with its own bound: the run is within it.
                        self.assertLessEqual(run.seconds + allowance, args.max_seconds)
                    self.assertEqual(run.step, None if synthetic else args.step)
                    if args.layout != "fixed-edge-hud-v1" and camera:  # B4's solve, as the guide's worked example.
                        self.assertEqual((recorded["region"], recorded["rotation"], recorded["alignment"]),
                                         ([0.07, 0.33, 0.93, 0.97], 90,
                                          {"scale_x": 1.093121, "scale_y": 0.874402, "offset_x": 0.01231,
                                           "offset_y": -0.031077, "turn": 0}))
                    # A run that asks for another view than its record is what the scope refuses.
                    if camera and args.layout != "fixed-edge-hud-v1":
                        other, _ = scope.view_value(source, layout, [0.25, 0.25, 0.75, 0.75], 90, recorded["alignment"],
                                                    True)
                        self.assertNotEqual(other, recorded)
        # Every run command but the validation and the solves has its record, except the strip's L-D5 terminal run,
        # whose record is staged as the strip's L-D4 one with its step (the strip is not the acceptance procedure).
        self.assertEqual(paired_runs, 12)
        self.assertEqual({run.scope_record.name for run in runs} - {args.out.name for args in staged},
                         {"scope-L-D5.json"})
        # The same staging commands (L-D4's) with the watch not required are what the tool refuses, for both layouts.
        for args in (staged[7], staged[4]):
            view, refusal = scope.view_value(scope.CAMERA_LEFT, fixed_layout(args.layout), args.region, args.rotation,
                                             args.alignment, stage_scope_record.PRESENCE_WATCH["none"])
            self.assertEqual((view, refusal), (None, "scope_presence_watch_required"))

    def test_the_device_report_template_follows_the_reports_and_claims_nothing(self):
        # Since L12's third review (item 5): one block per kind of run, each holding only keys its own report has at
        # this commit, walked down to every nested block whose keys a report states; a key that exists in no report
        # fails here. The wearer's fields are the window's own questions, step by step.
        import re
        from sightcircuit.camera import guide as guidance
        from sightcircuit.commands import camera_recognize
        from sightcircuit.hud import boxes as box_selection
        from sightcircuit.hud import display_guide as flows
        template = json.loads(self.TEMPLATE.read_text())
        self.assertEqual((template["schema_version"], template["report_kind"], template["template_only"],
                          template["status"]), (2, "camera_hud_device_report_worksheet", True, "not_run"))
        self.assertEqual({name: template[name] for name in gates.claims()}, ALL_CLOSED)
        self.assertEqual(set(template["runs"]), {"camera_display_l_d4_l_d5", "synthetic_rows_or_boxes_l_d3",
                                                 "alignment_targets_b4", "canary_picture_l_d2", "paired_camera_run"})
        # Every key the bridge's own final report can carry, from its source (native and Python).
        bridge_source = " ".join((ROOT / path).read_text() for path in (
            "tools/overlay_bridge_reporting.cpp", "tools/overlay_bridge_lifecycle.cpp", "sightcircuit/overlay.py"))
        final_keys = set(re.findall(r'\["([a-z_]+)"\]', bridge_source)) | {"exit_code"}
        window_nested = {"watch": flows.WATCH_KEYS, "start_up": flows.START_UP_KEYS, "paired": flows.PAIRED_KEYS}
        paired_nested = {"camera_report": flows.CAMERA_REPORT_KEYS, "canary": flows.CANARY_KEYS,
                         "alignment": flows.ALIGNMENT_KEYS}

        def check(name, run, blocks):
            self.assertLessEqual(set(run), set(blocks) | {"window"}, name)
            for key, value in run.items():
                if isinstance(value, dict) and isinstance(blocks.get(key), tuple):
                    with self.subTest(run=name, block=key):
                        self.assertLessEqual(set(value), set(blocks[key]))
            self.assertLessEqual(set(run["command"]), set(camera_hud.COMMAND_KEYS))
            self.assertEqual(set(run["scope_record"]), set(camera_hud.SCOPE_KEYS) - {
                "requested_runner", "requested_step", "requested_source"})
            self.assertLessEqual(set(run["bridge"]["final_report"]), final_keys, name)
            window = run["window"]
            self.assertEqual(set(window), set(flows.WINDOW_KEYS), name)
            for key, keys in window_nested.items():
                if isinstance(window[key], dict):
                    self.assertLessEqual(set(window[key]), set(keys), (name, key))
            if isinstance(window["paired"], dict):
                for key, keys in paired_nested.items():
                    if isinstance(window["paired"][key], dict):
                        self.assertLessEqual(set(window["paired"][key]), set(keys), (name, key))
        runs = template["runs"]
        check("camera_display_l_d4_l_d5", runs["camera_display_l_d4_l_d5"], camera_hud.CAMERA_BLOCKS)
        check("synthetic_rows_or_boxes_l_d3", runs["synthetic_rows_or_boxes_l_d3"], camera_hud.SYNTHETIC_BLOCKS)
        check("alignment_targets_b4", runs["alignment_targets_b4"], camera_hud.TARGETS_BLOCKS)
        check("canary_picture_l_d2", runs["canary_picture_l_d2"], camera_hud.PICTURE_BLOCKS)
        # The paired camera run's report: the recognition report's keys and camera_guide's block.
        paired = runs["paired_camera_run"]
        # ``finish`` adds the timing blocks (``camera_recognize.TIMINGS``) to the keys the empty report starts with.
        recognition = (set(camera_recognize.new_report("recognize")) | {"reason", "guide", "helper_launched"}
                       | set(camera_recognize.TIMINGS))
        self.assertLessEqual(set(paired), recognition)
        # Row G8's "camera inference p95 at most 200 ms" is read from the canary's camera run (L12's fourth review).
        from sightcircuit.pipeline import TimingSample
        self.assertEqual(paired["report_kind"], "camera_recognition")
        self.assertIn("inference_ms", paired)
        self.assertLessEqual(set(paired["inference_ms"]), set(TimingSample().report()))
        self.assertLessEqual({"p95"}, set(paired["inference_ms"]))
        self.assertIn("inference_p95_within_budget", paired)
        # The paired run's block claims nothing either: every value but its kind is empty for people to fill in.
        leaves = []

        def paired_leaves(node, path):
            if isinstance(node, dict) and node:
                for key, value in node.items():
                    paired_leaves(value, f"{path}.{key}")
            else:
                leaves.append((path, node))
        paired_leaves({key: value for key, value in paired.items() if key != "report_kind"}, "paired_camera_run")
        self.assertEqual([path for path, value in leaves if value not in (None, [], {})], [])
        # The SteamVR process ids before the run and after its watch, as E110 recorded them (L12's fourth review).
        self.assertEqual({key for key in template["operator_observations"] if "pid" in key},
                         {"vrserver_pid_before_the_run", "vrcompositor_pid_before_the_run",
                          "vrserver_pid_after_the_watch", "vrcompositor_pid_after_the_watch"})
        guide = guidance.guide_block(None, script="canary", started=False, ended_by="not_started", observations={},
                                     limits_ms={}, watch="run_not_started")
        self.assertLessEqual(set(paired["guide"]), set(guide) | {"paired_with", "worker_lines_dropped"})
        self.assertLessEqual(set(paired["camera_data"]), set(camera_recognize.new_report("recognize")["camera_data"]))
        # What the review found missing is there.
        camera = runs["camera_display_l_d4_l_d5"]
        self.assertLessEqual({"remedy", "core_limit_zero", "not_dumpable"}, set(camera["command"]))
        for run in (camera, *(runs[name] for name in ("synthetic_rows_or_boxes_l_d3", "alignment_targets_b4",
                                                       "canary_picture_l_d2"))):
            self.assertIn("visibility_latency", run["bridge"])
            self.assertLessEqual({"retirement_times", "retirement_hide_confirmed", "cleanup_failure_reason"},
                                 set(run["bridge"]["final_report"]))
        for name in ("synthetic_rows_or_boxes_l_d3", "alignment_targets_b4", "canary_picture_l_d2"):
            self.assertLessEqual({"updates", "stops", "complete", "window"}, set(runs[name]))
        self.assertIn("segments", runs["alignment_targets_b4"])
        self.assertIn("picture", runs["canary_picture_l_d2"])
        self.assertEqual(set(runs["canary_picture_l_d2"]["window"]["paired"]["canary"]), set(flows.CANARY_KEYS))
        self.assertEqual(set(runs["alignment_targets_b4"]["window"]["paired"]["alignment"]), set(flows.ALIGNMENT_KEYS))
        # The camera block keeps what the worksheet pinned before (work-order items B5 and L16).
        self.assertEqual(set(camera_hud.CAMERA_BLOCKS["presence_watch"]) - set(camera["presence_watch"]),
                         {"protocol", "signal_ns", "signal_received_ns", "event_count", "heartbeats"})
        self.assertEqual((set(camera["boxes"]["dropped"]), set(camera["config"]["alignment"]),
                          set(camera["scope_record"]["alignment"])),
                         (set(box_selection.DROP_REASONS), set(box_selection.ALIGNMENT_FIELDS),
                          set(box_selection.ALIGNMENT_FIELDS)))
        self.assertEqual(set(camera["steps_ms"]) - {"unit", "clock"}, set(camera_stage.STEPS))
        self.assertEqual((template["code_properties"]), {"red_led_touched_by_software": False,
                                                         "camera_controls_written": False, "images_saved": False,
                                                         "pixels_in_report": False,
                                                         "calibration_values_recorded": False})
        # The wearer's fields: each step's own questions from the window, G9's checks for L-D3, on/touching/off at
        # L-D5's five places; no strip field and no fixed 30 s watch.
        wearer = template["wearer_observations"]
        for step, flow in (("l_d2_canary", flows.FLOW_CANARY), ("l_d3_synthetic_boxes", flows.FLOW_BOXES),
                           ("b4_alignment_targets", flows.FLOW_TARGETS), ("l_d4_first_boxes", flows.FLOW_L_D4),
                           ("l_d5_acceptance", flows.FLOW_L_D5)):
            with self.subTest(step=step):
                self.assertLessEqual({name for name, *_ in flows.FLOW_QUESTIONS[flow]}, set(wearer[step]))
        self.assertEqual(set(wearer["l_d5_acceptance"]["box_on_bottle"]), {"centre", "left", "right", "up", "down"})
        self.assertIn("watch_seconds", wearer["every_step"])
        text = self.TEMPLATE.read_text()
        for word in ("pixels\":", "intrinsic", "calibration_digest", "still", "preview", "tile_seen", "30_s",
                     "names_read"):
            self.assertNotIn(word, text)
        flat = []

        def values(node):
            if isinstance(node, dict):
                for value in node.values():
                    values(value)
            else:
                flat.append(node)
        values({**wearer, **template["operator_observations"]})
        self.assertTrue(all(value is None for value in flat))  # People fill these in.
        # The owner's answers of 2026-12-02: B4's six pass conditions and G10's input age as the maximum, each naming
        # the template field (a report's own key) that decides it, and each result left for people to fill in.
        conditions = template["pass_conditions"]
        self.assertEqual(list(conditions["b4_alignment_targets"])[1:], [
            "targets_run_complete", "camera_run_recognized_clean_and_watch_never_lost", "wearer_held_in_each_box",
            "passthrough_unchanged_through_the_watch", "solver_solved_for_scope_record", "caution_reported_to_owner",
            "repeat_under_new_approval"])
        g10 = conditions["g10_input_age"]
        self.assertEqual((g10["statistic"], g10["bound_ms"], g10["decided_by"], g10["max_ms"], g10["met"]),
                         ("maximum_over_the_60_s_window", 1000, "runs.camera_display_l_d4_l_d5.timings.input_age_ms.max",
                          None, None))
        # The owner's answer of 2026-12-03, asked again corrected: the canary's "no freeze" (the panel's own picture) is
        # at least 600 updates presented, none refused or unacknowledged, and the wearer's answer; the scheduled count and
        # the replaced updates are reported beside it. Each condition's fields are pinned, so that the template cannot
        # drift from rows L-D2 and G8 (a dropped or redirected field fails).
        canary = "runs.canary_picture_l_d2."
        no_freeze = dict(list(conditions["l_d2_canary_no_freeze"].items())[1:])
        self.assertEqual({name: condition["decided_by"] for name, condition in no_freeze.items()}, {
            "at_least_600_updates_presented": [canary + "updates.acknowledged_presented"],
            "none_refused_or_unacknowledged": [canary + "updates.acknowledged_refused", canary + "updates.unacknowledged"],
            "wearer_says_the_picture_stayed_solid": [canary + "window.final_answers",
                                                     "wearer_observations.l_d2_canary.picture_solid"]})
        presented = no_freeze["at_least_600_updates_presented"]
        self.assertEqual((presented["minimum"], presented["reported_beside"]),
                         (600, [canary + "updates.requested", canary + "updates.replaced", canary + "complete",
                                canary + "command.exit_code"]))  # Stricter than the row: reported, not deciding.
        paths = [g10["decided_by"], *presented["reported_beside"]]
        fixed = {"decided_by", "minimum", "reported_beside"}  # What the template states; the rest is left to people.
        for name, condition in [*list(conditions["b4_alignment_targets"].items())[1:], *no_freeze.items()]:
            paths += condition["decided_by"]
            self.assertTrue(all(value is None for key, value in condition.items() if key not in fixed), name)
        for path in paths:
            with self.subTest(path=path):
                node = template
                for part in path.split("."):
                    self.assertIn(part, node)
                    node = node[part]


# The validation's picture part (item L21) shows the public seed picture, which must be fetched first; CI fetches it
# before the suite run that may not skip.
SEED_IMAGES = (ROOT / ".cache/sightcircuit/evaluation/darknet-horses.jpg").is_file()


def logged_uploads(log):
    """The fake runtime's ``SetOverlayRaw`` start times, from the complete lines of its log only.

    The fake appends one line per call while a test's own thread may be reading the file: a last line still being
    written is left for the next read, never parsed half-written (``fake_vrclient.calls`` would raise on it)."""
    try:
        text = Path(log).read_text()
    except FileNotFoundError:
        return []
    complete = text[:text.rfind("\n") + 1]
    return [call["start_ns"] for call in map(json.loads, complete.splitlines()) if call["call"] == "SetOverlayRaw"]


def documented_run_view(run, layout):
    """The view a documented run command asks its scope for, as ``main`` converts it: ``scope.view_value``'s answer."""
    from sightcircuit.camera import region as regions
    source = scope.CAMERA_LEFT if run.camera else scope.SYNTHETIC
    if not run.camera:
        return scope.view_value(source, layout, None, None, None, False)
    region = regions.Region(*(regions.WHOLE if run.region is None else regions.parse_region(run.region)),
                            rotation=0 if run.rotation is None else run.rotation)
    alignment = None if run.alignment is None else camera_hud.parse_alignment(run.alignment).report()
    return scope.view_value(source, layout, list(region.fractions), region.rotation, alignment, True)


def described(report, passes=(), halves=()):
    """An assertion's message for a validation that did not give the verdict expected: its status, reason and parts
    not ok, each such part as the validation reports it, for each camera pass in ``passes`` (the stage reports, in
    run order) its frames, results and pipeline counts, its timings' count, p50 and max, its cleanup and how its
    presence watcher ended (a pass fails on a watcher that had to be killed, which the parts of the first three
    do not say), and each paired flow's camera half in ``halves`` (``kept_camera_halves``). Statuses, counts and timings only, so
    a sighting on any host describes itself."""
    if not isinstance(report, dict):
        return repr(report)[:2000]
    failed = [name for name, _ in camera_hud.VALIDATION_PARTS if (report.get(name) or {}).get("ok") is not True]
    lines = [f"status {report.get('status')}, reason {report.get('reason')}; parts not ok: " + ", ".join(failed)]
    # Which of a part's own conditions failed: the one sighting of ``window_targets`` (main, 2026-12-25) gave its
    # name and nothing else.
    lines.extend(json.dumps({"part": name, "reported": report.get(name)}, default=str)[:2000] for name in failed)
    lines.extend(json.dumps({"camera_half": half}, default=str)[:4000] for half in halves)
    for index, stage in enumerate(passes):
        pipeline, timings = stage.get("pipeline") or {}, stage.get("timings") or {}
        watch = stage.get("presence_watch") if isinstance(stage.get("presence_watch"), dict) else {}
        lines.append(json.dumps({
            "camera_pass": index, "status": stage.get("status"), "reason": stage.get("reason"),
            "cleanup": stage.get("cleanup"),
            "presence_watch": {name: watch.get(name) for name in ("armed", "exit_code", "forced_kill", "cleanup_ok")},
            "frames": stage.get("frames"), "results": stage.get("results"),
            "pipeline": {name: pipeline.get(name) for name in (
                "frames_received", "frames_processed", "frames_submitted", "stale_inputs_skipped",
                "stale_results_skipped", "stage_ms")},
            "timings": {name: {key: (timings.get(name) or {}).get(key) for key in ("count", "p50", "max")}
                        for name in ("input_age_ms", "processing_ms", "capture_to_display_age_ms")}}, default=str))
    return "\n".join(lines)


@contextlib.contextmanager
def kept_camera_passes():
    """``camera_hud.run_camera`` as it is, each report it returns also kept (a copy) in the list yielded."""
    run_camera, kept = camera_hud.run_camera, []

    def run(*arguments, **options):
        report = run_camera(*arguments, **options)
        kept.append(copy.deepcopy(report))
        return report
    with mock.patch.object(camera_hud, "run_camera", run):
        yield kept


def error_type(text):
    """What an error's text begins with ("Type: text", as ``guide_worker_failed`` writes it) when that is a builtin
    exception's name or one word ending in Error or Exception, else ``error_text_withheld``: a report's other
    errors are free text, which may hold a path or a host's name."""
    head = str(text).split(":")[0]
    builtin = getattr(builtins, head, None) if head.isidentifier() else None
    known = isinstance(builtin, type) and issubclass(builtin, BaseException)
    return head if known or re.fullmatch(r"[A-Z][A-Za-z0-9]*(Error|Exception)", head) else "error_text_withheld"


@contextlib.contextmanager
def kept_camera_halves():
    """``camera_hud.paired_part`` as it is, with what each paired flow's camera half reported also kept in the list
    yielded: the window's ``paired`` block, the camera report's status, reason and counts, and how its helper and
    its presence watcher ended (a watcher the watch had to kill reads ``forced_kill``, and the half is then not
    ``recognized``). Of the report's ``error`` only its type (``error_type``); the helper's supervision block as
    the report has it."""
    paired_part, kept = camera_hud.paired_part, []

    def part(window_part, config, camera):
        window = ((window_part.get("_report") or {}).get("window") or {})
        saved = camera_hud.guided_run.saved(camera) or {}
        capture = saved.get("capture") if isinstance(saved.get("capture"), dict) else {}
        watch = saved.get("presence_watch") if isinstance(saved.get("presence_watch"), dict) else {}
        kept.append({
            "flow": config.flow, "paired": copy.deepcopy(window.get("paired")),
            "camera": {name: saved.get(name) for name in ("status", "reason", "cleanup_ok", "phase", "exit_code",
                                                          "frames_received", "frames_processed")},
            "error_type": error_type(saved["error"]) if saved.get("error") else None,
            "capture": {name: capture.get(name) for name in ("status", "reason", "cleanup_ok", "frames_read")},
            "supervision": copy.deepcopy(capture.get("supervision")),
            "presence_watch": {name: copy.deepcopy(watch.get(name)) for name in (
                "armed", "refusal", "lost", "ended_run", "heartbeats", "lines", "lines_ignored", "end", "exit_code",
                "forced_kill", "cleanup_ok")}})
        return paired_part(window_part, config, camera)
    with mock.patch.object(camera_hud, "paired_part", part):
        yield kept


class DescribedTests(unittest.TestCase):
    """What a failed validation's message says, and what it withholds."""

    def test_of_an_error_only_a_type_is_kept(self):
        self.assertEqual([error_type(text) for text in (
            "RuntimeError: boom", "FileNotFoundError: [Errno 2] No such file: '/home/someone/model.onnx'",
            "KeyboardInterrupt", "HelperError: x")], ["RuntimeError", "FileNotFoundError", "KeyboardInterrupt", "HelperError"])
        for text in ("could not load /home/someone/.cache/models/yolox_nano.onnx", "[Errno 28] No space left on device",
                     "someones-laptop.local", "yolox_nano.onnx", "print", "type: x", "__import__", "the helper exited 3"):
            with self.subTest(text=text):
                self.assertEqual(error_type(text), "error_text_withheld")

    @unittest.skipUnless(NUMPY_CV2, "Needs NumPy and OpenCV")  # The command names the parts, and it imports both.
    def test_a_failed_part_a_pass_and_a_half_each_say_how_they_ended(self):
        # A camera pass whose watcher had to be killed fails its part on the run's cleanup, which the part does not
        # carry: the pass's own line has it, with the watcher's end. A paired part's half has its own line.
        report = dict({name: {"ok": True} for name, _ in camera_hud.VALIDATION_PARTS},
                      status="validation_failed", reason="camera_path_failed",
                      camera={"ok": False, "status": "completed", "reason": "max_frames", "presence_armed": True})
        stage = {"status": "completed", "reason": "max_frames",
                 "cleanup": {"source_ok": True, "bridge_ok": True, "sinks_ok": True, "ok": False},
                 "presence_watch": {"armed": True, "exit_code": -9, "forced_kill": True, "cleanup_ok": False,
                                    "watcher_sha256": "someone's"}}
        half = {"flow": "alignment_targets", "camera": {"status": "cleanup_failed"},
                "presence_watch": {"exit_code": -9, "forced_kill": True, "cleanup_ok": False}}
        first, part, half_line, pass_line = described(report, [stage], [half]).split("\n")
        self.assertEqual(first, "status validation_failed, reason camera_path_failed; parts not ok: camera")
        self.assertEqual(json.loads(part), {"part": "camera", "reported": report["camera"]})
        self.assertEqual(json.loads(half_line), {"camera_half": half})
        told = json.loads(pass_line)
        self.assertEqual((told["camera_pass"], told["cleanup"], told["presence_watch"]),
                         (0, stage["cleanup"], {"armed": True, "exit_code": -9, "forced_kill": True, "cleanup_ok": False}))
        self.assertNotIn("someone", pass_line)  # Of the watch only how it ended.


def window_parts(failing=()):
    """A stand-in for ``camera_hud.validate_window``: the window flows run once, in the whole-path test and in
    ``tests/test_display_window.py``; the tests that spoil parts in this process cannot reach the windows' workers,
    so they take these parts, ``ok`` unless the flow is named in ``failing``."""
    from sightcircuit.hud import display_guide

    def part(flow, *_arguments):
        keys = camera_hud.PAIRED_PART if flow in display_guide.PAIRED_FLOWS else camera_hud.WINDOW_PART
        return {**dict.fromkeys(keys), "status": "completed", "flow": flow, "ok": flow not in failing}
    return mock.patch.object(camera_hud, "validate_window", side_effect=part)


@unittest.skipUnless(RUNNABLE and shutil.which("g++") and SEED_IMAGES,
                     NEEDS + ", g++ for the helper's fake build and the seed images (scripts/evaluate_detectors.py --fetch)")
class ValidateTests(unittest.TestCase):
    """``--validate``: the helper's fake backend, a scripted detector and the validation bridge; nothing displayed."""

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        built = subprocess.run(["bash", str(ROOT / "scripts/build_camera_helper.sh"), "--fake", "--out", cls.directory.name],
                               cwd=ROOT, capture_output=True, text=True, timeout=600)
        if built.returncode:
            raise AssertionError(built.stdout + built.stderr)
        cls.helper = Path(cls.directory.name) / "sightcircuit-camera-helper-fake"

    def setUp(self):
        for number in RECORD_AND_POLL.numbers:
            self.addCleanup(signal.signal, number, signal.getsignal(number))

    def test_validate_runs_the_whole_path_with_nothing_real_in_it(self):
        before = os.environ.get("XDG_RUNTIME_DIR")
        run_export, exports = camera_helper.run_export, []

        def kept_export(binary, limits, *arguments, **options):  # What supervised each helper, by its limits.
            report = run_export(binary, limits, *arguments, **options)
            exports.append((dict(limits), copy.deepcopy(report.get("supervision") or {})))
            return report
        with kept_camera_passes() as passes, kept_camera_halves() as halves, \
                mock.patch.object(camera_helper, "run_export", kept_export):
            code, report, _ = run_main(["--validate", "--helper", self.helper])
        self.assertEqual(os.environ.get("XDG_RUNTIME_DIR"), before)
        self.assertEqual((code, report["report_kind"], report["status"], report["reason"]),
                         (0, "camera_hud_validation", "validated", None), described(report, passes, halves))
        # Both paired flows' camera halves were kept for that message, each with its watcher gone on its own.
        self.assertEqual([(half["flow"], half["camera"]["status"], half["presence_watch"]["forced_kill"],
                           half["presence_watch"]["cleanup_ok"]) for half in halves],
                         [("canary_picture", "recognized", False, True), ("alignment_targets", "recognized", False, True)],
                         described(report, passes, halves))
        # The fix, pinned on the passes themselves: the strip's and the panel's stages were built with the frame
        # limit, processed exactly that many frames and ended on the stop they asked for, well before the helper's
        # backstop; the pass the helper's bound ends had no such limit and its helper emitted exactly its six.
        strip, boxed_pass, bounded, watched = passes[:4]
        for name, stage in (("strip", strip), ("panel", boxed_pass)):
            with self.subTest(camera_pass=name):
                self.assertEqual((stage["config"]["max_frames"], stage["pipeline"]["frames_processed"]),
                                 (camera_hud.VALIDATION_FRAMES, camera_hud.VALIDATION_FRAMES))
                self.assertEqual((stage["source"]["status"], stage["source"]["end_reason"]), ("stopped", "stop_signal"))
                self.assertLess(stage["source"]["frames_emitted"], camera_hud.VALIDATION_LIMITS["max_frames"])
        self.assertEqual((bounded["config"]["max_frames"], bounded["source"]["frames_emitted"],
                          bounded["source"]["status"], bounded["source"]["end_reason"]),
                         (0, camera_hud.VALIDATION_END_LIMITS["max_frames"], "completed", "max_frames"))
        self.assertEqual(watched["status"], "presence_ended")
        # Who ended each helper, from its supervision: the end pass's helper exited by itself, 0, unasked and
        # unforced; the strip's and the panel's were asked to stop and were not forced.
        ends = [(supervision.get("worker_termination_requested"), supervision.get("worker_forced_termination"),
                 supervision.get("worker_exit_code")) for limits, supervision in exports
                if limits in (camera_hud.VALIDATION_LIMITS, camera_hud.VALIDATION_END_LIMITS)]
        self.assertEqual(ends, [(True, False, 130), (True, False, 130), (False, False, 0)])
        ended = report["camera_end"]
        self.assertEqual({name: ended[name] for name in ("status", "reason", "end_reason", "helper_exit_code",
                                                         "export_status", "export_signal", "termination_requested",
                                                         "termination_forced", "frames_exported",
                                                         "presence_armed", "source_cleanup_ok", "bridge_cleanup_ok",
                                                         "ok")},
                         {"status": "completed", "reason": "max_frames", "end_reason": "max_frames",
                          "helper_exit_code": 0, "export_status": "exported", "export_signal": None,
                          "termination_requested": False, "termination_forced": False,
                          "frames_exported": camera_hud.VALIDATION_END_LIMITS["max_frames"], "presence_armed": True,
                          "source_cleanup_ok": True, "bridge_cleanup_ok": True, "ok": True})
        # Each camera part says what its pass processed, dropped and took at most.
        for name, stage in zip(("camera", "camera_panel", "camera_end"), (strip, boxed_pass, bounded)):
            self.assertEqual({key: report[name][key] for key in camera_hud.PASS_COUNTS[:3]},
                             {key: stage["pipeline"][key] for key in camera_hud.PASS_COUNTS[:3]}, name)
            self.assertEqual(report[name]["processing_ms_max"], stage["timings"]["processing_ms"]["max"], name)
            self.assertGreater(report[name]["processing_ms_max"], 0, name)
            self.assertEqual(report[name]["prime_ms"], stage["timings"]["prime_ms"]["max"], name)  # The wait it added.
            self.assertGreater(report[name]["prime_ms"], 0, name)
        if sys.platform.startswith("linux"):  # No core file from the process that holds the frames.
            self.assertEqual((report["command"]["core_limit_zero"], report["command"]["not_dumpable"]), (True, True))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        self.assertEqual((report["validation_only"], report["camera_opened"], report["images_saved"],
                          report["pixels_in_report"]), (True, False, False, False))
        self.assertEqual(report["helper"], {"backend": "fake", "fake": True, "build_dirty": report["helper"]["build_dirty"],
                                            "sdk_release": None, "contract": "camera-helper/1"})
        camera, rows = report["camera"], report["synthetic_rows"]
        self.assertIs(camera["presence_armed"], True)  # Both camera passes hold a watch, on the watcher's stand-in.
        self.assertEqual((camera["status"], camera["bridge_mode"], camera["ok"], camera["source_cleanup_ok"],
                          camera["bridge_cleanup_ok"]), ("completed", "--validate-stdin", True, True, True))
        # The pass ends once the stage has processed six frames; the stand-in may have emitted one more by then.
        self.assertGreaterEqual(camera["frames_emitted"], camera_hud.VALIDATION_FRAMES)
        self.assertEqual(camera["acknowledged_presented"], camera["frames_sent"])
        self.assertGreater(camera["frames_sent"], 0)
        self.assertEqual(camera["labels"], [{"label": "bottle", "spells": camera["labels"][0]["spells"]}])
        self.assertEqual((rows["status"], rows["bridge_mode"], rows["requested"], rows["acknowledged_presented"],
                          rows["stops_reached"], rows["stops_expired"], rows["ok"]),
                         ("completed", "--validate-stdin", 20, 20, 1, 1, True))
        self.assertEqual((report["command"]["mode"], report["command"]["exit_code"], report["command"]["confirmation"]),
                         ("validate", 0, None))
        camera_stage.check_report(report, camera_hud.VALIDATION_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        # The same path for the box panel (work-order item B5): the fake helper's frames through a region turned
        # a quarter turn, a megabyte per update on the validation bridge, each one acknowledged.
        panel = report["camera_panel"]
        self.assertEqual((panel["status"], panel["bridge_mode"], panel["layout_id"], panel["update_bytes"],
                          panel["region_rotation"], panel["ok"], panel["source_cleanup_ok"],
                          panel["bridge_cleanup_ok"]),
                         ("completed", "--validate-stdin", "head-fixed-box-panel-v1", 1_048_576, 90, True, True, True))
        self.assertGreaterEqual(panel["frames_emitted"], camera_hud.VALIDATION_FRAMES)
        self.assertEqual(panel["acknowledged_presented"], panel["frames_sent"])
        # One box in every result the client accepted, and the few pictures between them with which it comes on. (A
        # picture accepted as the run ends can be withdrawn unwritten by the final take-down, so that count is at
        # least, not exactly, the frames written.)
        self.assertEqual(panel["boxes_sent"], panel["results_sent"])
        self.assertGreater(panel["frames_between"], 0)
        self.assertGreaterEqual(panel["results_sent"] + panel["frames_between"], panel["frames_sent"])
        self.assertGreater(panel["frames_sent"], 0)
        self.assertEqual(panel["labels"], [{"label": "bottle", "spells": panel["labels"][0]["spells"]}])
        self.assertIs(panel["presence_armed"], True)
        # A run the presence watch ends (work-order item B5): the stand-in writes SteamVR's standby signal and
        # the run ends by that name with everything cleaned up. The hide's times are reported, not judged here.
        ended = report["presence_end"]
        self.assertEqual({name: ended[name] for name in (
            "status", "reason", "bridge_mode", "watcher", "armed", "ended_run", "ending_signal", "watcher_cleanup_ok",
            "source_cleanup_ok", "bridge_cleanup_ok", "ok")},
            {"status": "presence_ended", "reason": "standby", "bridge_mode": "--validate-stdin", "watcher": "stand_in",
             "armed": True, "ended_run": True, "ending_signal": "enter_standby_event", "watcher_cleanup_ok": True,
             "source_cleanup_ok": True, "bridge_cleanup_ok": True, "ok": True})
        # The stand-in was asked for the signal by the run itself, after a frame had been answered: a tile had
        # been sent, however long this host took to start the helper.
        self.assertGreater(ended["frames_sent"], 0)
        if ended["frames_sent"] and not ended["tile_already_down"]:  # A tile was up: its hide is timed from the signal.
            self.assertGreater(ended["hide_written_after_signal_ms"], 0)
            self.assertGreaterEqual(ended["bridge_hide_after_signal_ms"], 0)
        # The panel's synthetic step through the same driver: every update acknowledged, the stop reached and expired.
        boxes = report["synthetic_boxes"]
        self.assertEqual(sorted(boxes), sorted(rows))
        self.assertEqual((boxes["status"], boxes["bridge_mode"], boxes["requested"], boxes["acknowledged_presented"],
                          boxes["stops_reached"], boxes["stops_expired"], boxes["ok"]),
                         ("completed", "--validate-stdin", 10, 10, 1, 1, True))
        # The alignment targets (item B4) through the same driver: the cycle at the least dwell, its stop, the segments.
        targets = report["synthetic_targets"]
        self.assertEqual(set(targets), set(boxes) | {"segments", "targets_shown"})
        self.assertEqual((targets["status"], targets["bridge_mode"], targets["requested"],
                          targets["acknowledged_presented"], targets["stops_reached"], targets["stops_expired"],
                          targets["segments"], targets["targets_shown"], targets["ok"]),
                         ("completed", "--validate-stdin", 90, 90, 1, 1, 6,
                          ["centre", "left", "right", "up", "down", "centre"], True))
        # The canary's picture (item L21) through the same driver: the seed picture, each update acknowledged, the
        # stop reached and expired, the first and last presented times in order.
        picture = report["synthetic_picture"]
        self.assertEqual(set(picture), set(boxes) | {"seed_id", "tile_sha256", "presented", "presented_span_ms"})
        self.assertEqual((picture["status"], picture["bridge_mode"], picture["requested"],
                          picture["acknowledged_presented"], picture["stops_reached"], picture["stops_expired"],
                          picture["seed_id"], picture["presented"], picture["ok"]),
                         ("completed", "--validate-stdin", 15, 15, 1, 1, "darknet-horses", 15, True))
        from sightcircuit.hud import still_panel
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG
        self.assertEqual(picture["tile_sha256"], still_panel.seed_tile(layout=BOX_PANEL_CONFIG)[1]["tile_sha256"])
        self.assertGreater(picture["presented_span_ms"], 2000)  # Fifteen updates and a stop of two seconds.
        # The headset window's part 1 flows (item L20), offscreen: Start, the answers, the run, the watch, Close.
        # The LIVE flow (item L32) asks nothing and shows no cue: Start, the run to its bound, the watch, Close.
        for name, answers, cues in (("window_boxes", 4, 0), ("window_l_d4", 4, 8), ("window_l_d5", 9, 8),
                                    ("window_live", 0, 0)):
            part = report[name]
            self.assertEqual((part["status"], part["ended_by"], part["confirmation"], part["answers_recorded"],
                              part["cues_shown"], part["watch_state"], part["ok"]),
                             ("completed", "run", "operator_window", answers, cues, "held", True), name)
        # Part 2 (item L20): the canary's picture and the targets, each with its camera half under one Start, which
        # started after the display's first update, ended on its own bound and left its report in a file of its own;
        # the canary's counts over the fake's frames, and the solver's named refusal (the fake's frames hold no bottle).
        for name, script in (("window_canary", "canary"), ("window_targets", "targets")):
            part = report[name]
            self.assertEqual((part["status"], part["ended_by"], part["confirmation"], part["watch_state"],
                              part["camera_status"], part["camera_script"], part["camera_report_saved"],
                              part["camera_validation_only"], part["camera_presence_armed"],
                              part["camera_started_after_display"], part["ended_pair"], part["ok"]),
                             ("completed", "run", "operator_window", "held", "recognized", script, True, True, True,
                              True, "neither", True), name)
        self.assertGreater(report["window_canary"]["canary_frames"], 0)
        self.assertEqual(report["window_targets"]["alignment_status"], "refused")
        # 2 since the panel's part, 3 since the watch and the boxes, 4 since the targets, 5 since the picture,
        # 6 since the window's flows, 7 since part 2's two, 8 since the end pass and each camera part's own counts,
        # 9 since each camera part's ``prime_ms``, 10 since the LIVE window's part (item L32), 11 since the panel's
        # ``frames_between`` (item L39).
        self.assertEqual(report["schema_version"], 11)
        self.assertEqual(set(report), set(camera_hud.VALIDATION_BLOCKS))

    def test_both_camera_passes_end_on_their_own_progress_however_slow_the_first_frame(self):
        # A cold host (2026-12-03): the first frame of a pass took about two seconds to go through the path. When
        # the helper's six frames in 3 s were the end, they had all been emitted meanwhile and were then too old to
        # show, so the strip's pass sent nothing (``camera_path_failed``). Here each pass's detector holds its first
        # frame for two seconds; the passes end once the stage has processed six frames, and each still sends and
        # has acknowledged frames with the box named. The synthetic runs and the windows are not this test's.
        class SlowFirstFrame(camera_hud.ValidationDetector):
            def __init__(self):
                self.calls = 0

            def detect(self, image, threshold):
                self.calls += 1
                if self.calls == 1:
                    time.sleep(2.0)
                return super().detect(image, threshold)
        not_run = {"status": "error", "reason": "not_run"}
        with mock.patch.object(camera_hud, "ValidationDetector", SlowFirstFrame), \
                mock.patch.object(camera_hud, "run_synthetic_rows", return_value=not_run), \
                window_parts(), kept_camera_passes() as passes:
            report = camera_hud.validate(self.helper)
        for name in ("camera", "camera_panel"):
            part = report[name]
            with self.subTest(part=name):
                self.assertEqual((part["status"], part["ok"], part["source_cleanup_ok"], part["bridge_cleanup_ok"]),
                                 ("completed", True, True, True), described(report, passes))
                self.assertGreater(part["frames_sent"], 0)
                self.assertEqual(part["acknowledged_presented"], part["frames_sent"])
                self.assertEqual([row["label"] for row in part["labels"]], ["bottle"])
                # The stand-in kept emitting while the first frame was held: the pass did not end on its bound.
                self.assertGreater(part["frames_emitted"], camera_hud.VALIDATION_FRAMES)
        # The pass the helper's bound ends is judged on that end, not on frames shown: its first frame held too, it
        # still passes.
        self.assertIs(report["camera_end"]["ok"], True, described(report, passes))
        # The synthetic runs are stubbed here, so the validation fails on them; what this checks is only that none
        # of the three camera parts is among its failures.
        self.assertEqual([reason for reason in camera_hud.failed_parts(report) if reason.startswith("camera")], [])

    def test_recognize_pays_the_conversions_first_use_before_the_watch_and_the_helper(self):
        # The validation's other pipeline: ``recognize()`` (``camera_guide --validate``, the window_canary and
        # window_targets camera halves) with a scripted detector that imports nothing. The first frame's first use
        # of NumPy holds the interpreter lock for five seconds, as a cold import does: at 357b45b on the processor's
        # thread while the helper's stream and the watch's heartbeats went unread (``presence_watch_lost``), now in
        # ``first_use.prime`` before the watcher or the helper is launched. The whole frame and a region, each with
        # the helper unpinned and pinned (the window halves' route: the payment after the pinned describe).
        from sightcircuit.camera import region as regions
        from tests.first_use import slow_first_use
        pinned_digest = camera_helper.helper_digest(self.helper)
        for view, pinned in itertools.product((None, regions.Region(0.25, 0.25, 0.75, 0.75, rotation=90)),
                                              (None, pinned_digest)):
            with self.subTest(region=view is not None, pinned=pinned is not None), \
                    tempfile.TemporaryDirectory() as runtime, \
                    tempfile.TemporaryDirectory() as watcher, mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": runtime}), \
                    slow_first_use(5, "numpy") as numpy_first_use:
                report = camera_recognize.recognize(
                    self.helper, {"fps": 5, "max_seconds": 20, "max_frames": 30}, (0,),
                    detector_factory=camera_hud.ValidationDetector, confirmed=True,
                    extra_args=camera_hud.VALIDATION_HELPER_ARGS, region=view, helper_sha256=pinned,
                    presence_watcher=camera_hud.presence_standin.install(watcher))
                self.assertTrue(numpy_first_use.held)
                self.assertEqual((report["status"], report.get("reason"), report["frames_processed"]),
                                 ("recognized", None, 30), (report.get("error"), report["presence_watch"].get("lost")))
                self.assertIs(report["presence_watch"]["armed"], True)
                self.assertGreaterEqual(report["prime_ms"], 4900)  # The hold was paid there, before the launch.
                self.assertLess(report["processing_ms"]["max"], 2000)

    def test_recognize_imports_nothing_once_the_watcher_is_running(self):
        # In a fresh process, as a worker runs it: the modules loaded once the watcher's heartbeat reader starts (the
        # first thread the run starts that a held interpreter lock would stop), with a scripted detector, with and
        # without a region. At 357b45b NumPy, OpenCV and their dependencies (146 modules) were first imported later,
        # on the processor's thread during the run; now none is.
        script = """
import json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from sightcircuit.camera import presence, presence_standin, region as regions
from sightcircuit.commands import camera_hud, camera_recognize
at_start = {}
read = presence.PresenceWatch._read
def recording(self, *arguments, **options):
    at_start.setdefault("modules", set(sys.modules))
    return read(self, *arguments, **options)
presence.PresenceWatch._read = recording
view = regions.Region(0.25, 0.25, 0.75, 0.75, rotation=90) if sys.argv[3] == "region" else None
pinned = camera_recognize.camera_helper.helper_digest(sys.argv[2]) if sys.argv[4] == "pinned" else None
with tempfile.TemporaryDirectory() as runtime, tempfile.TemporaryDirectory() as watcher:
    os.environ["XDG_RUNTIME_DIR"] = runtime
    report = camera_recognize.recognize(Path(sys.argv[2]), {"fps": 5, "max_seconds": 4, "max_frames": 5}, (0,),
                                        detector_factory=camera_hud.ValidationDetector, confirmed=True,
                                        extra_args=camera_hud.VALIDATION_HELPER_ARGS, region=view,
                                        helper_sha256=pinned, presence_watcher=presence_standin.install(watcher))
print(json.dumps({"status": report["status"], "primed": report["prime_ms"] is not None,
                  "imported": sorted(set(sys.modules) - at_start["modules"])}))
"""
        for view, pinned in itertools.product(("whole", "region"), ("unpinned", "pinned")):
            with self.subTest(view=view, helper=pinned):
                done = subprocess.run([sys.executable, "-c", script, str(ROOT), str(self.helper), view, pinned],
                                      capture_output=True, text=True, timeout=120, cwd=ROOT)
                self.assertEqual(done.returncode, 0, done.stderr[-2000:])
                self.assertEqual(json.loads(done.stdout.splitlines()[-1]),
                                 {"status": "recognized", "primed": True, "imported": []})

    def test_a_first_use_payment_that_fails_in_recognize_ends_by_name_with_nothing_launched(self):
        # With a watch the payment fails inside the arming, after the watcher's own checks and before its launch;
        # without one, right before the export. Either way: no watcher, no export.
        from sightcircuit.camera import first_use
        pinned_digest = camera_helper.helper_digest(self.helper)
        for watched, pinned in itertools.product((True, False), (None, pinned_digest)):
            with self.subTest(watch=watched, pinned=pinned is not None), tempfile.TemporaryDirectory() as watcher, \
                    mock.patch.object(first_use, "prime", side_effect=RuntimeError("conversion_broken")) as primed, \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")) as exported:
                report = camera_recognize.recognize(
                    self.helper, {"fps": 5, "max_seconds": 4, "max_frames": 5}, (0,),
                    detector_factory=camera_hud.ValidationDetector, confirmed=True,
                    extra_args=camera_hud.VALIDATION_HELPER_ARGS, helper_sha256=pinned,
                    presence_watcher=camera_hud.presence_standin.install(watcher) if watched else None)
                self.assertEqual((report["status"], report["reason"], report["exit_code"], report["prime_ms"]),
                                 ("error", "camera_path_prime_failed", 1, None))
                self.assertEqual(report["error"], "conversion_broken")
                primed.assert_called_once()
                exported.assert_not_called()
                self.assertIs(report["helper_launched"], False)
                if watched:
                    self.assertEqual((report["presence_watch"]["launched"], report["presence_watch"]["armed"]),
                                     (None, False))
                    self.assertIs(report["cleanup_ok"], True)

    def test_in_recognize_a_failing_first_use_changes_no_refusal(self):
        # Where the conversion cannot be used, a run that a check refuses before its export is still refused by that
        # check, by the same name and with the same things launched, as with a working conversion: the payment is
        # made only once every check that launches nothing (and the helper's describe) has passed.
        from sightcircuit.camera import first_use, native
        tracked = ROOT / "scripts/camera_recognize.py"
        other_contract = mock.patch.object(native, "contract_digest", return_value="0" * 64)
        cases = (("missing helper", {"binary": "/nonexistent/helper"}, None),
                 ("tracked file as the helper", {"binary": str(tracked)}, None),
                 ("helper not the pinned one", {"helper_sha256": "0" * 64}, None),
                 ("helper of another contract", {}, other_contract),
                 ("missing watcher", {"presence_watcher": "/nonexistent/watcher"}, None),
                 ("watcher not the pinned one", {"watcher_sha256": "0" * 64}, None))

        def run(options, context, broken):
            with tempfile.TemporaryDirectory() as runtime, tempfile.TemporaryDirectory() as watcher, \
                    mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": runtime}), \
                    (context if context is not None else contextlib.nullcontext()), \
                    mock.patch.object(first_use, "prime", side_effect=RuntimeError("conversion_broken")) if broken else contextlib.nullcontext() as primed:
                arguments = {"binary": self.helper, "presence_watcher": camera_hud.presence_standin.install(watcher),
                             **options}
                report = camera_recognize.recognize(
                    arguments.pop("binary"), {"fps": 5, "max_seconds": 4, "max_frames": 5}, (0,),
                    detector_factory=camera_hud.ValidationDetector, confirmed=True,
                    extra_args=camera_hud.VALIDATION_HELPER_ARGS, **arguments)
                return report, (primed.call_count if broken else None)
        for name, options, context in cases:
            for watched in (True, False):
                if not watched and "watcher" in name:
                    continue
                with self.subTest(case=name, watch=watched):
                    chosen = dict(options) if watched else {**options, "presence_watcher": None}
                    working, _ = run(chosen, context, False)
                    broken, calls = run(chosen, context, True)
                    shape = [(report["status"], report.get("reason"), report["frames_processed"],
                              (report.get("presence_watch") or {}).get("launched") is None,
                              (report.get("presence_watch") or {}).get("armed"))
                             for report in (working, broken)]
                    self.assertEqual(shape[1], shape[0])
                    self.assertNotEqual(working["status"], "recognized")  # Each case is a refusal.
                    self.assertEqual((calls, working["prime_ms"], broken["prime_ms"]), (0, None, None))

    def test_a_check_added_to_the_sources_launch_checks_refuses_before_the_payment_in_recognize(self):
        # ``run_export`` and ``recognize()`` ask one function, ``camera_helper.launch_checks``: a check added there
        # refuses the export by its name, and ``recognize()`` does not pay the first use in front of it, with a
        # watch and without, where the conversion cannot be used.
        from sightcircuit.camera import first_use
        real = camera_helper.launch_checks

        def with_an_added_check(*arguments, **options):
            checked = real(*arguments, **options)
            return camera_helper.LaunchChecks("an_added_check", "A check added later") if checked.reason is None \
                else checked
        for watched in (True, False):
            with self.subTest(watch=watched), tempfile.TemporaryDirectory() as runtime, \
                    tempfile.TemporaryDirectory() as watcher, mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": runtime}), \
                    mock.patch.object(camera_helper, "launch_checks", side_effect=with_an_added_check), \
                    mock.patch.object(first_use, "prime", side_effect=RuntimeError("conversion_broken")) as primed:
                report = camera_recognize.recognize(
                    self.helper, {"fps": 5, "max_seconds": 4, "max_frames": 5}, (0,),
                    detector_factory=camera_hud.ValidationDetector, confirmed=True,
                    extra_args=camera_hud.VALIDATION_HELPER_ARGS,
                    presence_watcher=camera_hud.presence_standin.install(watcher) if watched else None)
                self.assertEqual((report["status"], report["reason"], report["prime_ms"], primed.call_count),
                                 ("error", "an_added_check", None, 0))
                # The export's own refusal, before the helper is described.
                self.assertEqual((report["capture"]["reason"], report["capture"]["helper"]), ("an_added_check", None))

    def test_a_camera_run_survives_a_first_use_that_holds_the_interpreter_lock(self):
        # ``run_camera`` as a device run uses it: ended by the helper's own bound (no ``pipeline_frames``) and holding
        # its presence watch (on the stand-in). Its first frame's first use of OpenCV holds the interpreter lock for
        # five seconds, as on a cold host: at 357b45b nothing read the helper's stream or the watcher's heartbeats
        # meanwhile, and the run ended on the watch's three-second heartbeat (``presence_watch_lost``) with nothing
        # sent, or, without a watch, on the helper's two-second rule. Now the stage pays it in ``prime``, before the
        # helper, the bridge or the watcher is launched, and the run is clean.
        from tests.first_use import slow_first_use
        with tempfile.TemporaryDirectory() as runtime, tempfile.TemporaryDirectory() as watcher, \
                mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": runtime}), slow_first_use(5) as cv2_first_use:
            started = time.monotonic()
            report = camera_hud.run_camera({"fps": 5, "max_seconds": 20, "max_frames": 30},
                                           presence_watcher=camera_hud.presence_standin.install(watcher),
                                           helper=self.helper, detector_factory=camera_hud.ValidationDetector,
                                           confirmed=True, validation_only=True,
                                           extra_args=camera_hud.VALIDATION_HELPER_ARGS, target_label="bottle",
                                           mode="validate")
        self.assertTrue(cv2_first_use.held)
        self.assertEqual((report["status"], report["reason"], report["source"]["status"], report["source"]["end_reason"]),
                         ("completed", "max_frames", "completed", "max_frames"), described({}, [report]))
        self.assertEqual((report["frames"]["sent"], report["frames"]["acknowledged_presented"]), (30, 30))
        self.assertIs(report["presence_watch"]["armed"], True)
        self.assertLess(report["timings"]["processing_ms"]["max"], 2000)  # The first frame no longer paid it.
        self.assertGreater(time.monotonic() - started, 5)  # It was paid, before the launch.

    def test_the_first_pass_survives_a_first_use_that_holds_the_interpreter_lock(self):
        # The cold first run of 2026-12-03 at 357b45b: the strip's pass, the validation's first, met OpenCV's first use
        # in its first frame; it held the interpreter lock for seconds, the helper's stream went unread and the pass
        # ended ``consumer_stalled`` (``camera_path_failed``). Here that first use holds the lock for five seconds:
        # the stage pays it in ``prime``, before anything is launched, and every camera part passes. The synthetic
        # runs are stubbed and the windows stood in; only the camera parts are this test's.
        from tests.first_use import slow_first_use
        not_run = {"status": "error", "reason": "not_run"}
        with slow_first_use(5) as cv2_first_use, \
                mock.patch.object(camera_hud, "run_synthetic_rows", return_value=not_run), window_parts(), \
                kept_camera_passes() as passes:
            report = camera_hud.validate(self.helper)
        self.assertTrue(cv2_first_use.held)
        for name in ("camera", "camera_panel", "camera_end"):
            with self.subTest(part=name):
                self.assertIs(report[name]["ok"], True, described(report, passes))
                self.assertLess(report[name]["processing_ms_max"], 2000, described(report, passes))
        self.assertEqual([reason for reason in camera_hud.failed_parts(report) if reason.startswith("camera")], [])

    def test_only_the_validation_may_end_a_camera_run_on_the_stages_progress(self):
        # A device run ends on the helper's bound, as before: naming ``pipeline_frames`` is refused before anything.
        with mock.patch.object(camera_hud, "CameraHelperSource", side_effect=AssertionError("built")) as built:
            with self.assertRaisesRegex(ValueError, "camera_hud_pipeline_frames_validation_only"):
                camera_hud.run_camera(camera_hud.VALIDATION_LIMITS, helper=self.helper, pipeline_frames=6)
        built.assert_not_called()

    def test_validate_fails_by_its_own_name_when_the_end_pass_does_not_end_on_the_helpers_bound(self):
        # The pass the helper's bound ends (``camera_end``) fails the validation by its own name: one validation
        # with that pass's report spoiled after its run (it ended on a requested stop) is ``validation_failed``,
        # ``camera_end_failed``, exit code 1, every other part untouched. The pass's own report, kept from that run
        # before it was spoiled, then goes through ``end_part`` as it came (it passes) and with each of the part's
        # conditions broken alone (each fails), so no condition stands without a test.
        run_camera, kept, looks = camera_hud.run_camera, [], []

        def camera(limits, **options):
            report = run_camera(limits, **options)
            looks.append((report["config"]["box_look"], report["config"]["pictures_per_second"],
                          report["config"]["box_sure"]))
            if limits is camera_hud.VALIDATION_END_LIMITS:
                kept.append(copy.deepcopy(report))
                report["source"].update(status="stopped", end_reason="stop_signal")
            return report
        with mock.patch.object(camera_hud, "run_camera", camera), window_parts():
            report = camera_hud.validate(self.helper)
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"]),
                         ("validation_failed", "camera_end_failed", 1), described(report))
        self.assertEqual({name: report[name]["ok"] for name in ("camera", "camera_panel", "camera_end", "presence_end",
                                                                "synthetic_rows", "synthetic_boxes",
                                                                "synthetic_targets", "synthetic_picture")},
                         {"camera": True, "camera_panel": True, "camera_end": False, "presence_end": True,
                          "synthetic_rows": True, "synthetic_boxes": True, "synthetic_targets": True,
                          "synthetic_picture": True})
        self.assertEqual(camera_hud.failed_parts(report), ["camera_end_failed"])
        camera_stage.check_report(report, camera_hud.VALIDATION_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        # The panel's own pass draws the boxes as the app does, gliding.
        self.assertEqual(looks, [(None,) * 3, ("neon", 30, SURE), (None,) * 3, (None,) * 3])
        bounded, = kept
        self.assertIs(camera_hud.end_part(copy.deepcopy(bounded))["ok"], True)  # As it came, the pass passes.

        def source(**fields):
            return lambda report: report["source"].update(fields)

        def export(**fields):
            return lambda report: report["source"]["export"].update(fields)

        def supervision(**fields):
            return lambda report: report["source"]["export"]["supervision"].update(fields)
        for name, change in (
                ("ended on a deadline", lambda report: report.update(reason="seconds")),
                ("not completed", lambda report: report.update(status="stopped")),
                ("the source not completed", source(status="stopped")),
                ("the helper's end packet another reason", source(end_reason="stop_signal")),
                # A helper that exits non-zero after a full run (the reviewer's probe): only the exit code says so.
                ("the helper exiting 3", source(helper_exit_code=3)),
                ("a signal", export(signal="SIGTERM")),
                ("the export not exported", export(status="stopped")),
                ("five frames exported", export(frames_read=5)),
                ("the termination requested", supervision(worker_termination_requested=True)),
                ("the termination forced", supervision(worker_forced_termination=True)),
                ("the cleanup not confirmed", lambda report: report["cleanup"].update(ok=False)),
                ("not validation only", lambda report: report.update(validation_only=False)),
                ("the watch not armed", lambda report: report["presence_watch"].update(armed=False))):
            changed = copy.deepcopy(bounded)
            change(changed)
            with self.subTest(broken=name):
                self.assertIs(camera_hud.end_part(changed)["ok"], False)

    def test_validate_refuses_any_helper_that_does_not_describe_itself_as_the_fake(self):
        os.makedirs(self.directory.name + "/stand-in", exist_ok=True)
        stand_in = fake_camera_export.install(self.directory.name + "/stand-in")
        sdk_like = Path(self.directory.name) / "sdk-like"
        sdk_like.write_text("#!/bin/sh\necho '{\"event\":\"describe\",\"backend\":\"sdk\",\"sdk_release\":{\"x\":1}}'\n")
        liar = Path(self.directory.name) / "fake-with-a-release"
        liar.write_text("#!/bin/sh\necho '{\"event\":\"describe\",\"backend\":\"fake\",\"sdk_release\":{\"x\":1}}'\n")
        for path in (sdk_like, liar):
            path.chmod(0o755)
        for helper in (sdk_like, liar, stand_in, Path(sys.executable), Path(self.directory.name) / "absent"):
            with self.subTest(helper=Path(helper).name), \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")) as exported, \
                    mock.patch.object(camera_hud, "run_camera") as camera, \
                    mock.patch.object(camera_hud, "run_synthetic_rows") as rows, \
                    mock.patch.object(camera_hud.presence_standin, "install") as watcher:
                report = camera_hud.validate(helper)
                self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"],
                                  report["helper"]["fake"], report["camera"], report["camera_panel"],
                                  report["camera_end"], report["presence_end"], report["synthetic_rows"],
                                  report["synthetic_boxes"], report["synthetic_targets"], report["synthetic_picture"]),
                                 ("validation_failed", "validate_requires_fake_helper", 1, False, None, None, None,
                                  None, None, None, None, None))
                camera_stage.check_report(report, camera_hud.VALIDATION_BLOCKS, camera_hud.MAX_REPORT_BYTES)
                for called in (exported, camera, rows, watcher):
                    called.assert_not_called()

    def test_validate_reports_a_missing_bridge_and_a_failed_part(self):
        report = camera_hud.validate(self.helper, bridge=Path(self.directory.name) / "no-bridge")
        self.assertEqual((report["status"], report["reason"]), ("validation_failed", "overlay_bridge_missing"))
        camera_stage.check_report(report, camera_hud.VALIDATION_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        with mock.patch.object(camera_hud, "VALIDATION_HELPER_ARGS", ("--fake-scenario", "no_such_scenario")), \
                window_parts():
            report = camera_hud.validate(self.helper)
        self.assertEqual((report["status"], report["reason"], report["camera"]["ok"], report["command"]["exit_code"]),
                         ("validation_failed", "camera_path_failed", False, 1))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        # Seed images never fetched (item L21's review): only the picture's part fails, nothing is launched for it,
        # and the validation's reason says what to run.
        from sightcircuit.hud import synthetic_picture
        missing = FileNotFoundError("still_panel_seed_image_missing: darknet-horses.jpg (run scripts/evaluate_detectors.py --fetch)")
        with mock.patch.object(synthetic_picture, "seed_tile", side_effect=missing), window_parts():
            report = camera_hud.validate(self.helper)
        self.assertEqual((report["status"], report["reason"], report["synthetic_picture"]["reason"],
                          report["synthetic_picture"]["requested"], report["command"]["exit_code"]),
                         ("validation_failed", "seed_images_missing_run_evaluate_detectors_fetch",
                          "seed_images_missing_run_evaluate_detectors_fetch", None, 1))
        self.assertEqual([name for name, _ in camera_hud.VALIDATION_PARTS if report[name]["ok"] is not True],
                         ["synthetic_picture"])
        camera_stage.check_report(report, camera_hud.VALIDATION_BLOCKS, camera_hud.MAX_REPORT_BYTES)

    def test_validate_fails_by_name_when_the_watch_does_not_end_its_run_or_a_pass_runs_without_a_watch(self):
        # The parts added with the watch are judged on the watch's own words. One validation, each of the three
        # camera passes spoiled in its own way and the synthetic boxes cut short: every spoiled part fails, the
        # reason is the first in the report's order, and the untouched part still passes.
        run_camera, run_rows = camera_hud.run_camera, camera_hud.run_synthetic_rows

        def camera(limits, **options):
            report = run_camera(limits, **options)
            if limits is camera_hud.VALIDATION_PRESENCE_LIMITS:  # The pass the watch must end: it ended otherwise.
                report["presence_watch"].update(ended_run=False)
            elif options.get("layout") is not None:  # The panel's pass: its watch was not armed.
                report["presence_watch"].update(armed=False)
            return report

        def rows(*arguments, **options):
            report = run_rows(*arguments, **options)
            if options.get("boxes") or options.get("targets") or options.get("picture"):
                report["stops"].update(expired=0)  # The panel was still up in the stop.
            return report
        # A window flow that fails fails the validation by its own name too (here the L-D5 window).
        with mock.patch.object(camera_hud, "run_camera", camera), mock.patch.object(camera_hud, "run_synthetic_rows", rows), \
                window_parts(failing=("camera_l_d5",)):
            report = camera_hud.validate(self.helper)
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"]),
                         ("validation_failed", "camera_panel_path_failed", 1))
        self.assertEqual({name: report[name]["ok"] for name in ("camera", "camera_panel", "presence_end",
                                                                "synthetic_rows", "synthetic_boxes",
                                                                "synthetic_targets", "synthetic_picture")},
                         {"camera": True, "camera_panel": False, "presence_end": False, "synthetic_rows": True,
                          "synthetic_boxes": False, "synthetic_targets": False, "synthetic_picture": False})
        self.assertEqual((report["window_boxes"]["ok"], report["window_l_d4"]["ok"], report["window_l_d5"]["ok"],
                          report["window_live"]["ok"]), (True, True, False, True))
        self.assertEqual(camera_hud.failed_parts(report)[-1], "window_l_d5_failed")
        self.assertEqual((report["presence_end"]["status"], report["presence_end"]["ended_run"],
                          report["synthetic_boxes"]["status"], report["synthetic_boxes"]["stops_expired"]),
                         ("presence_ended", False, "completed", 0))
        camera_stage.check_report(report, camera_hud.VALIDATION_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        # Each reason is its own part's: with only that part spoiled it is the one named.
        for spoiled, reason in ((("presence_end",), "presence_path_failed"), (("synthetic_boxes",), "synthetic_boxes_failed"),
                                (("synthetic_targets",), "synthetic_targets_failed"),
                                (("synthetic_picture",), "synthetic_picture_failed"),
                                (("window_l_d4",), "window_l_d4_failed"), (("window_live",), "window_live_failed")):
            parts = {name: {"ok": name not in spoiled} for name, _ in camera_hud.VALIDATION_PARTS}
            self.assertEqual(camera_hud.failed_parts(parts)[0], reason)
        self.assertEqual(camera_hud.failed_parts({name: {"ok": True} for name in parts}), [])
        # A paired flow whose camera half ran without its presence watch armed fails by its own name (review of #142,
        # item F): its part is made by ``paired_part`` from the saved camera report, here with the watch unarmed.
        from sightcircuit.camera import guided_run
        from sightcircuit.hud import display_guide
        with tempfile.TemporaryDirectory() as directory:
            camera = guided_run.Config(script="canary", helper="h", report_path=Path(directory) / "camera.json",
                                       limits=guided_run.run_limits("canary"), validation=True)
            first = 1_000_000_000
            config = type("Config", (), {"flow": display_guide.FLOW_CANARY})()
            for armed, expected in ((True, True), (False, False)):
                camera.report_path.unlink(missing_ok=True)
                camera.report_path.write_text(json.dumps({"status": "recognized", "presence_watch": {"armed": armed},
                                                          "guide": {"script": "canary", "validation_only": True}}))
                window = {"first_presented_ns": first, "paired": {
                    "camera_started_ns": first + 1, "ended_pair": "neither", "canary": {"frames": 5},
                    "alignment": None, "camera_report": {"saved": True}}}
                part = camera_hud.paired_part({**dict.fromkeys(camera_hud.WINDOW_PART), "ok": True,
                                               "_report": {"window": window}}, config, camera)
                with self.subTest(armed=armed):
                    self.assertEqual((part["camera_presence_armed"], part["ok"]), (armed, expected))
            parts = {name: {"ok": True} for name, _ in camera_hud.VALIDATION_PARTS}
            parts["window_canary"] = part
            self.assertEqual(camera_hud.failed_parts(parts), ["window_canary_failed"])

    def test_validate_fails_its_panel_part_by_name_when_the_boxes_block_is_missing_or_says_nothing_was_sent(self):
        # The panel's pass is judged on its boxes block: without the block, or with one that counts nothing
        # sent, the validation is not ``validated``, whatever else the pass reports. One validation runs the whole
        # path with the panel's pass spoiled one way (nothing sent), keeping what each of its runs returned, unspoiled.
        # The spoiling always happens after the run returns, so the shapes' proof is in ``validate()``'s own lines
        # after the runs: each of the four shapes then goes through ``validate()`` again with the runs handing back
        # copies of the kept reports in order, the panel pass's spoiled, and nothing on the path run again.
        run_camera, run_rows = camera_hud.run_camera, camera_hud.run_synthetic_rows
        cameras, rows = [], []

        def emptied(report):
            report["boxes"].update(results_sent=0, boxes_sent=0)

        def unsent(report):
            report["boxes"].update(boxes_sent=report["boxes"]["boxes_sent"] - 1)

        def kept_camera(*arguments, **options):
            report = run_camera(*arguments, **options)
            cameras.append((copy.deepcopy(report), options.get("layout")))
            if options.get("layout") is not None:  # The panel's pass.
                emptied(report)
            return report

        def kept_rows(*arguments, **options):
            report = run_rows(*arguments, **options)
            rows.append(copy.deepcopy(report))
            return report

        def check(report):
            self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"]),
                             ("validation_failed", "camera_panel_path_failed", 1),
                             described(report, [camera for camera, _ in cameras]))
            self.assertEqual((report["camera"]["ok"], report["camera_panel"]["ok"], report["presence_end"]["ok"],
                              report["synthetic_rows"]["ok"], report["synthetic_boxes"]["ok"],
                              report["synthetic_targets"]["ok"], report["synthetic_picture"]["ok"]),
                             (True, False, True, True, True, True, True))
            self.assertEqual(report["camera_panel"]["status"], "completed")  # The pass ran; its count failed it.
            camera_stage.check_report(report, camera_hud.VALIDATION_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        with mock.patch.object(camera_hud, "run_camera", kept_camera), \
                mock.patch.object(camera_hud, "run_synthetic_rows", kept_rows), window_parts():
            check(camera_hud.validate(self.helper))
        # Four camera passes (the strip's, the panel's, the one the helper's bound ends, the one the watch ends) and
        # four synthetic runs.
        self.assertEqual((len(cameras), len(rows)), (4, 4))
        self.assertEqual([layout is not None for _, layout in cameras], [False, True, False, False])
        boxed, panel = cameras[1]

        def replay(change):
            camera_reports = [copy.deepcopy(report) for report, _ in cameras]
            change(camera_reports[1])
            row_reports = [copy.deepcopy(report) for report in rows]
            with mock.patch.object(camera_hud, "run_camera", side_effect=lambda *_a, **_o: camera_reports.pop(0)), \
                    mock.patch.object(camera_hud, "run_synthetic_rows", side_effect=lambda *_a, **_o: row_reports.pop(0)), \
                    window_parts():
                report = camera_hud.validate(self.helper)
            self.assertEqual((camera_reports, row_reports), ([], []))  # Each replayed call took its own report.
            return report
        # Replayed as they came, the kept reports validate: the replay hands back the real run, not something else.
        self.assertEqual(replay(lambda report: None)["status"], "validated")
        # Pictures drawn between two results, while a box glides, are no results: counted as what they are they fail nothing.
        glided = copy.deepcopy(boxed)
        for name in ("submitted", "sent", "acknowledged_presented"):
            glided["frames"][name] += 5
        self.assertIs(camera_hud.panel_part(glided, panel)["ok"], False)
        glided["frames"]["between"] += 5
        self.assertIs(camera_hud.panel_part(glided, panel)["ok"], True)
        for name, change in (("no block", lambda report: report.update(boxes=None)),
                             ("no block at all", lambda report: report.pop("boxes")),
                             ("nothing sent", emptied), ("a box short", unsent)):
            with self.subTest(spoiled=name):
                report = replay(change)
                check(report)
                # The command reports exactly the decision's part for the report it was given.
                changed = copy.deepcopy(boxed)
                change(changed)
                self.assertEqual(report["camera_panel"], camera_hud.panel_part(changed, panel))


@unittest.skipUnless(RUNNABLE, NEEDS)  # It parses with camera_hud's parser, as its neighbours do.
class DocumentedPairsInTheFixtureTests(scope_tests.ScopeCase):
    """Each documented staging command, written by the staging tool in a fixture checkout, grants its documented
    run commands the output (and a camera run the camera) through ``RunScope.permit``, asked as ``main`` asks;
    the same run asking for another region, rotation or alignment is refused by name and spends nothing."""

    def staged_from_the_guide(self, arguments, number):
        from scripts import stage_scope_record
        out = self.out / f"documented-{number}.json"
        arguments = list(arguments)
        arguments[arguments.index("--checkpoint-manifest") + 1] = str(self.path)
        arguments[arguments.index("--out") + 1] = str(out)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(stage_scope_record.main(arguments), 0)
        return out

    def asked(self, run, record, **view):
        """The scope a documented run command asks for, as ``main`` builds it; ``view`` replaces its camera view."""
        from sightcircuit.camera import region as regions
        from sightcircuit.hud.contract import fixed_layout
        from sightcircuit.hud import camera_stage
        if not run.camera:
            panel = run.synthetic_boxes or run.synthetic_targets or run.synthetic_picture
            step = (camera_hud.TARGETS_STEP if run.synthetic_targets else camera_hud.PICTURE_STEP
                    if run.synthetic_picture else camera_hud.SYNTHETIC_STEP)
            return scope.RunScope(record, self.path, runner=camera_hud.RUNNER, step=step, source=scope.SYNTHETIC,
                                  seconds=run.seconds + camera_hud.SYNTHETIC_ALLOWANCE_SECONDS,
                                  **({"hud_config": camera_stage.box_layout()} if panel else {}))
        region = regions.Region(*(regions.WHOLE if run.region is None else regions.parse_region(run.region)),
                                rotation=0 if run.rotation is None else run.rotation)
        alignment = None if run.alignment is None else camera_hud.parse_alignment(run.alignment).report()
        options = {"region": list(region.fractions), "rotation": region.rotation, "alignment": alignment, **view}
        return scope.RunScope(record, self.path, runner=camera_hud.RUNNER, step=run.step, source=scope.CAMERA_LEFT,
                              seconds=run.seconds, hud_config=fixed_layout(run.layout) if run.layout else scope.HUD_CONFIG,
                              presence_watch=True,
                              **options)

    def test_each_documented_record_grants_its_documented_runs_and_refuses_another_view(self):
        guide = GuideAndTemplateTests()
        staging = guide.commands("scripts/stage_scope_record.py")
        runs = [camera_hud.build_parser().parse_args(arguments)
                for arguments in guide.commands("scripts/camera_hud.py")]
        number, granted, refused = 0, 0, 0
        for arguments in staging:
            name = Path(arguments[arguments.index("--out") + 1]).name
            for run in (run for run in runs if run.scope_record is not None and run.scope_record.name == name):
                with self.subTest(record=name, seconds=run.seconds):
                    number += 1
                    record = self.staged_from_the_guide(arguments, number)
                    run_scope, holder = self.asked(run, record), object()
                    self.assertIs(run_scope.permit(scope.HUD_OUTPUT, holder), True, run_scope.report()["refusal"])
                    if run.camera:
                        self.assertIs(run_scope.permit(scope.CAMERA_INPUT, holder), True)
                    self.assertEqual(run_scope.report()["status"], "granted")
                    granted += 1
                    if not run.camera:
                        continue
                    record_again = self.staged_from_the_guide(arguments, number := number + 1)
                    spent, staged_alignment = self.ledger(), json.loads(record_again.read_text())["alignment"]
                    other_alignment = (camera_hud.parse_alignment("1.1,1,0,0,0").report() if staged_alignment is None
                                       else {**staged_alignment, "offset_x": 0.0})
                    for view, reason in (({"region": [0.25, 0.25, 0.75, 0.75]}, "scope_region_mismatch"),
                                         ({"rotation": 270}, "scope_rotation_mismatch"),
                                         # The strip takes no alignment at all, and says so by its own name.
                                         ({"alignment": other_alignment}, "scope_alignment_not_for_layout"
                                          if staged_alignment is None else "scope_alignment_mismatch")):
                        other = self.asked(run, record_again, **view)
                        self.assertIs(other.permit(scope.HUD_OUTPUT, object()), False)
                        self.assertEqual((other.report()["refusal"], other.report()["consumed"]), (reason, False))
                        refused += 1
                    self.assertEqual(self.ledger(), spent)  # A refused view spends nothing.
        self.assertEqual((granted, refused), (12, 15))  # Five camera runs on documented records, three views each.


@unittest.skipUnless(RUNNABLE, NEEDS)
class DeviceModeCase(scope_tests.ScopeCase):
    """A fixture checkout whose pinned bridge is a copy of the bridge built here and whose pinned helper is the
    camera stand-in; ``scope.ROOT`` points at it, so the command's pinned paths are the fixture's."""

    def install_binaries(self):
        shutil.copy2(DEFAULT_BRIDGE, self.bridge)
        self.helper.write_text(fake_camera_export.SHEBANG_INSTALL.format(python=sys.executable, root=str(ROOT)))
        # The pinned presence watcher is the watcher's stand-in (scripted by FAKE_PRESENCE_SCENARIO), never SteamVR.
        self.watcher.write_text(fake_presence_watcher.SHEBANG_INSTALL.format(python=sys.executable, root=str(ROOT)))
        super().install_binaries()

    def setUp(self):
        super().setUp()
        for number in (*RECORD_AND_POLL.numbers, signal.SIGINT, signal.SIGTERM):
            self.addCleanup(signal.signal, number, signal.getsignal(number))
        self.assertEqual((camera_hud.pinned(manifest.BRIDGE), camera_hud.pinned(manifest.CAMERA_HELPER),
                          camera_hud.pinned(manifest.PRESENCE_WATCHER)), (self.bridge, self.helper, self.watcher))
        os.environ.pop("FAKE_PRESENCE_SCENARIO", None)  # A plain watcher unless a test scripts one.
        # The helper's lock directory, as the helper requires it: a device run checks it before the record.
        self.runtime_directory = self.out / "xdg-runtime"
        self.runtime_directory.mkdir(mode=0o700)
        self.runtime_directory.chmod(0o700)
        environment = mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(self.runtime_directory)})
        environment.start()
        self.addCleanup(environment.stop)

    @contextlib.contextmanager
    def terminal_signal(self, after, number=signal.SIGINT, repeat=1, gap=0.06):
        """What a terminal's Ctrl-C does, ``after`` seconds from now: the signal goes to this process and to the
        bridge, which shares the foreground process group (the helper is supervised in a group of its own).
        The whole group is not signalled here, since the test runner's parents share it. ``repeat`` sends it
        again every ``gap`` seconds."""
        import threading
        real, bridges = subprocess.Popen, []

        def launch(arguments, *more, **options):
            process = real(arguments, *more, **options)
            if "--fixed-hud" in list(map(str, arguments)):
                bridges.append(process)
            return process

        def send():
            for index in range(repeat):
                for process in bridges:
                    with contextlib.suppress(ProcessLookupError):
                        process.send_signal(number)
                os.kill(os.getpid(), number)
                if index + 1 < repeat:
                    time.sleep(gap)
        timer = threading.Timer(after, send)
        with mock.patch.object(subprocess, "Popen", side_effect=launch):
            timer.start()
            try:
                yield bridges
            finally:
                timer.cancel()
                timer.join()

    def camera_scope(self, path, seconds=LIMITS["max_seconds"], step="L-D4"):
        return scope.RunScope(path, self.path, runner="camera_hud", step=step, source=scope.CAMERA_LEFT, seconds=seconds,
                              presence_watch=True)

    def rows_scope(self, path, seconds=8 + 10):  # The schedule's seconds plus the command's start-up allowance.
        return scope.RunScope(path, self.path, runner="camera_hud", step="L-D3", source=scope.SYNTHETIC, seconds=seconds)

    def camera(self, run_scope, **options):
        options.setdefault("detector_factory", camera_hud.ValidationDetector)
        options.setdefault("confirmed", True)
        return camera_hud.run_camera(dict(LIMITS), run_scope=run_scope, **options)

    def assert_refused(self, report, reason, refusal, blocks):
        self.assertEqual((report["status"], report["reason"], report["command"]["refusal"], report["command"]["exit_code"]),
                         ("refused", reason, refusal, 1))
        self.assertEqual((report["bridge"], report["validation_only"], report["bridge_mode"]), (None, False, "--fixed-hud"))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        camera_stage.check_report(report, blocks, camera_hud.MAX_REPORT_BYTES)


class RefusalTests(DeviceModeCase):
    """A device mode without a verifying record is refused before the helper or the bridge is launched."""
    CAMERA = ("--camera", "--allow-camera-input", "--allow-hud-output", "--seconds", "3", "--names-only",
              "--orientation", "identity", "--step", "L-D4")
    ROWS = ("--synthetic-rows", "--allow-hud-output", "--seconds", "8", "--stops", "1", "--stop-seconds", "2")

    def arguments(self, mode, record):
        return [*mode, "--scope-record", record, "--manifest", self.path]

    def test_the_layouts_options_are_checked_before_the_confirmation_and_before_any_record(self):
        # What the command line itself can say is wrong, it says before the operator is asked anything: an
        # option that belongs to the other layout, a missing alignment, numbers out of range, the camera's
        # options on a mode that opens no camera. Nothing is consulted, launched or spent.
        record, _ = self.staged("L-D4")
        panel = ["--camera", "--allow-camera-input", "--allow-hud-output", "--seconds", "3", "--step", "L-D4",
                 "--layout", "head-fixed-box-panel-v1"]
        strip = [*panel[:-2], "--names-only", "--orientation", "identity"]
        cases = (
            ([*panel], "needs --alignment"),
            ([*panel, "--alignment", "1,1,0,0"], "--alignment needs five numbers"),
            ([*panel, "--alignment", "1,1,0,0,45"], "--alignment: scales are 0.25 to 4"),
            ([*panel, "--alignment", "9,1,0,0,0"], "--alignment: scales are 0.25 to 4"),
            ([*panel, "--alignment", "1,1,0,0,inf"], "--alignment needs five numbers"),
            ([*panel, "--alignment", "1,1,0,0,90.5"], "--alignment needs five numbers"),
            ([*panel, "--alignment", "1,1,0,0,0", "--names-only"], "belong to the strip"),
            ([*panel, "--alignment", "1,1,0,0,0", "--orientation", "identity"], "belong to the strip"),
            ([*panel, "--alignment", "1,1,0,0,0", "--region", "0.5,0.5,0.52,0.9"], "--region"),
            ([*panel, "--alignment", "1,1,0,0,0", "--region", "0,0,1"], "--region"),
            ([*panel, "--alignment", "1,1,0,0,0", "--rotation", "45"], "--rotation"),
            ([*panel[:-1], "head-fixed-box-panel-v2", "--alignment", "1,1,0,0,0"], "--layout"),
            ([*strip, "--alignment", "1,1,0,0,0"], "--alignment belongs to the box panel"),
            ([*panel[:-2], "--region", "0.25,0.25,0.75,0.75"], "--directions or --names-only"),
            (["--synthetic-rows", "--allow-hud-output", "--seconds", "8", "--layout", "head-fixed-box-panel-v1"],
             "takes no camera arguments"),
            (["--synthetic-rows", "--allow-hud-output", "--seconds", "8", "--region", "0.25,0.25,0.75,0.75"],
             "takes no camera arguments"),
            (["--validate", "--layout", "head-fixed-box-panel-v1"], "--validate takes no run arguments"),
            (["--validate", "--alignment", "1,1,0,0,0"], "--validate takes no run arguments"),
        )
        for index, (arguments, said) in enumerate(cases):
            terminal = Terminal()
            line = arguments if arguments[0] == "--validate" else self.arguments(arguments, record)
            with self.subTest(case=index, said=said), self.launches() as seen, \
                    mock.patch.object(scope.RunScope, "permit", side_effect=AssertionError("consulted")), \
                    mock.patch.object(camera_hud, "create_detector", side_effect=AssertionError("loaded")), \
                    mock.patch.object(camera_hud, "validate", side_effect=AssertionError("validated")):
                code, report, shown = run_main(line, terminal)
                self.assertEqual((code, report, terminal.asked, seen), (2, None, 0, []))
                self.assertIn(said, shown)
        self.assertEqual(self.ledger(), [])
        # The same alignment written three ways is one alignment, and the neutral one is the default object's.
        from sightcircuit.hud.boxes import Alignment
        self.assertEqual({camera_hud.parse_alignment(text) for text in ("1,1,0,0,0", "1.0,1.0,0.0,-0.0,0", "1e0,1,0,0,0.0")},
                         {Alignment()})
        self.assertEqual(camera_hud.parse_alignment("1.25,0.8,0.1,-0.2,90"), Alignment(1.25, 0.8, 0.1, -0.2, 90))

    def test_no_terminal_and_a_declined_answer_start_nothing_and_consult_no_record(self):
        record, _ = self.staged("L-D4")
        rows_record, _ = self.staged("L-D3")
        for mode, path, kind in ((self.CAMERA, record, "camera_hud_stage"), (self.ROWS, rows_record, "camera_hud_synthetic_rows")):
            for stdin, reason in ((io.StringIO("yes\n"), "confirmation_requires_terminal"),
                                  (Terminal("no\n"), "confirmation_declined"), (Terminal(""), "confirmation_unavailable")):
                with self.subTest(mode=mode[0], reason=reason), self.launches() as seen, \
                        mock.patch.object(scope.RunScope, "permit", side_effect=AssertionError("consulted")), \
                        mock.patch.object(camera_hud, "create_detector", side_effect=AssertionError("loaded")), \
                        mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
                    code, report, _ = run_main(self.arguments(mode, path), stdin)
                    self.assertEqual((code, report["report_kind"], report["status"], report["reason"],
                                      report["command"]["refusal"], report["command"]["confirmation"]),
                                     (1, kind, "error", reason, reason, None))
                    self.assertEqual(seen, [])
                    self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        self.assertEqual(self.ledger(), [])

    def test_the_typed_yes_without_a_record_is_refused_before_any_launch_and_creates_no_record(self):
        before = sorted(path.name for path in self.out.iterdir())
        for mode, source, blocks in ((self.CAMERA, "camera", camera_hud.CAMERA_BLOCKS),
                                     (self.ROWS, "rows", camera_hud.SYNTHETIC_BLOCKS)):
            terminal = Terminal()
            with self.subTest(mode=source), self.launches() as seen, \
                    mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()), \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
                code, report, shown = run_main(self.arguments(mode, self.out / "no-record.json"), terminal)
            self.assertEqual((code, terminal.asked), (1, 1))
            self.assert_refused(report, "fixed_hud_output_not_approved", "scope_record_missing", blocks)
            self.assertEqual((seen, report["command"]["confirmation"], report["scope_record"]["status"],
                              report["scope_record"]["consumed"]), ([], "operator_terminal", "refused", False))
            self.assertIn("it is not an approval and creates no scope record", shown)
        self.assertEqual(sorted(path.name for path in self.out.iterdir()), before)  # The yes wrote nothing.
        self.assertEqual(self.ledger(), [])

    def test_a_record_for_the_wrong_source_the_mirror_and_every_other_mistake_are_refused_before_any_launch(self):
        rows_record, _ = self.staged("L-D3")
        camera_record, _ = self.staged("L-D4")
        cases = (
            ("the synthetic record for a camera run", self.camera_scope(rows_record), "scope_step_mismatch"),
            ("the acceptance step's record for the first-light run", self.camera_scope(self.staged("L-D5")[0]),
             "scope_step_mismatch"),
            ("a record staged 200 days ahead", self.camera_scope(self.forged(
                created_utc=scope._stamp(int(time.time()) + 200 * 86400),
                deadline_utc=scope._stamp(int(time.time()) + 200 * 86400 + 600))), "scope_record_from_the_future"),
            ("the mirror", self.camera_scope(self.forged(source="steamvr_mirror")), "scope_source_not_permitted"),
            ("both cameras", self.camera_scope(self.forged(source="arcturus_camera_both")), "scope_source_not_permitted"),
            ("another runner", self.camera_scope(self.forged(runner="mirror_recognize")), "scope_runner_not_permitted"),
            ("a longer run", self.camera_scope(self.staged("L-D4", max_seconds=2)[0]), "scope_duration_over_record"),
            ("an expired record", self.camera_scope(self.forged(
                created_utc=scope._stamp(1_700_000_000), deadline_utc=scope._stamp(1_700_000_600))), "scope_record_expired"),
            ("no scope at all", None, "scope_record_required"),
        )
        for name, run_scope, refusal in cases:
            with self.subTest(case=name), self.launches() as seen, \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
                report = self.camera(run_scope)
                self.assert_refused(report, "fixed_hud_output_not_approved", refusal, camera_hud.CAMERA_BLOCKS)
                self.assertEqual((seen, report["source"]["status"], report["target"]), ([], "not_started", None))
        with self.launches() as seen:
            report = camera_hud.run_synthetic_rows(8, stops=1, stop_seconds=2.0, run_scope=self.rows_scope(camera_record),
                                                   confirmed=True)
        self.assert_refused(report, "fixed_hud_output_not_approved", "scope_step_mismatch", camera_hud.SYNTHETIC_BLOCKS)
        self.assertEqual((seen, report["complete"], report["updates"]["submitted"]), ([], False, 0))
        # A record that binds another layout or another view than this command runs with (item B5): refused by
        # name before any launch, as a refusal in the report and never as an uncaught error, the record unspent.
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG, HUD_CONFIG
        neutral = {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0}
        bound = (("the panel's record", {"hud_config": BOX_PANEL_CONFIG, "alignment": neutral},
                  "fixed_hud_layout_not_approved", "scope_layout_mismatch"),
                 ("a record with a region", {"region": [0.25, 0.25, 0.75, 0.75]},
                  "fixed_hud_output_not_approved", "scope_region_mismatch"),
                 ("a record with a rotation", {"rotation": 90}, "fixed_hud_output_not_approved", "scope_rotation_mismatch"))
        for name, staged, reason, refusal in bound:
            path, record = self.staged("L-D4", **staged)
            run_scope = self.camera_scope(path)
            with self.subTest(case=name), self.launches() as seen, \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
                report = self.camera(run_scope)
                self.assert_refused(report, reason, refusal, camera_hud.CAMERA_BLOCKS)
                self.assertEqual((seen, run_scope.consumed, run_scope.status, report["scope_record"]["run_id"]),
                                 ([], False, "refused", record["run_id"]))
        # A scope asked without the presence watch, which the command never does: the stage holds the watch, so
        # the request is not what runs, and it is refused at the site with the record unread and unspent.
        path, record = self.staged("L-D4")
        run_scope = scope.RunScope(path, self.path, runner="camera_hud", step="L-D4", source=scope.CAMERA_LEFT,
                                   seconds=LIMITS["max_seconds"])
        with self.launches() as seen, mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
            report = self.camera(run_scope)
        self.assert_refused(report, "fixed_hud_output_not_approved", "site_preconditions_failed", camera_hud.CAMERA_BLOCKS)
        self.assertEqual((seen, run_scope.consumed, run_scope.record, self.ledger()), ([], False, None, []))
        path, _ = self.staged("L-D3", hud_config=BOX_PANEL_CONFIG)
        run_scope = self.rows_scope(path)
        with self.launches() as seen:
            report = camera_hud.run_synthetic_rows(8, stops=1, stop_seconds=2.0, run_scope=run_scope, confirmed=True)
        self.assert_refused(report, "fixed_hud_layout_not_approved", "scope_layout_mismatch", camera_hud.SYNTHETIC_BLOCKS)
        self.assertEqual((seen, report["complete"], run_scope.consumed, self.ledger()), ([], False, False, []))
        # And the reverse: the synthetic boxes under the strip's record are refused by the record's layout; and
        # under the panel's record asked for through a scope that names the strip they are refused sooner, at
        # the output site, because the scope's layout is not the one the client would launch (the record unread).
        for staged_layout, asked, refusal in ((HUD_CONFIG, BOX_PANEL_CONFIG, "scope_layout_mismatch"),
                                              (BOX_PANEL_CONFIG, HUD_CONFIG, "site_preconditions_failed")):
            path, _ = self.staged("L-D3", hud_config=staged_layout)
            run_scope = scope.RunScope(path, self.path, runner="camera_hud", step="L-D3", source=scope.SYNTHETIC,
                                       seconds=18, hud_config=asked)
            with self.subTest(staged=staged_layout.layout_id), self.launches() as seen:
                report = camera_hud.run_synthetic_rows(8, stops=1, stop_seconds=2.0, run_scope=run_scope, confirmed=True,
                                                       boxes=True, mode="synthetic_boxes")
                self.assert_refused(report, "fixed_hud_layout_not_approved", refusal, camera_hud.SYNTHETIC_BLOCKS)
                self.assertEqual((seen, report["report_kind"], report["command"]["mode"], run_scope.consumed, self.ledger()),
                                 ([], "camera_hud_synthetic_boxes", "synthetic_boxes", False, []))
        # Through the command line as well: a report and exit code 1, with the typed yes given.
        for mode, step, blocks in ((self.CAMERA, "L-D4", camera_hud.CAMERA_BLOCKS), (self.ROWS, "L-D3", camera_hud.SYNTHETIC_BLOCKS)):
            staged = {"hud_config": BOX_PANEL_CONFIG, **({"alignment": neutral} if step == "L-D4" else {})}
            with self.subTest(command_line=step), self.launches() as seen, \
                    mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()), \
                    mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
                code, report, _ = run_main(self.arguments(mode, self.staged(step, **staged)[0]), Terminal())
            self.assertEqual((code, seen), (1, []))
            self.assert_refused(report, "fixed_hud_layout_not_approved", "scope_layout_mismatch", blocks)
        self.assertEqual(self.ledger(), [])
        # Another helper than the one the manifest pins: refused before the record is consulted, so it is unspent.
        elsewhere = self.out / "sightcircuit-camera-helper"
        shutil.copy2(self.helper, elsewhere)
        run_scope = self.camera_scope(self.staged("L-D4")[0])
        with self.launches() as seen, mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
            report = self.camera(run_scope, helper=elsewhere)
        self.assert_refused(report, "fixed_hud_output_not_approved", "site_preconditions_failed", camera_hud.CAMERA_BLOCKS)
        self.assertEqual((seen, run_scope.consumed, run_scope.status), ([], False, "revoked"))
        # A run longer than its scope: the stage and the helper are bounded by what the scope was asked for.
        run_scope = self.camera_scope(self.staged("L-D4")[0], seconds=2)
        with self.launches() as seen:
            report = self.camera(run_scope)  # LIMITS ask the helper for three seconds.
        self.assert_refused(report, "fixed_hud_output_not_approved", "site_preconditions_failed", camera_hud.CAMERA_BLOCKS)
        self.assertEqual((seen, run_scope.consumed), ([], False))
        self.assertEqual(self.ledger(), [])  # No record in this test was spent.

    def test_cheap_preconditions_are_checked_before_the_record_is_spent(self):
        record, _ = self.staged("L-D4")
        cases = (("target_label_unknown", dict(target_label="unicorn")),
                 ("detector_unavailable", dict(detector_factory=mock.Mock(side_effect=RuntimeError("no model")))),
                 ("helper_not_found", dict(helper=self.out / "absent-helper")),
                 ("presence_watcher_not_found", dict(presence_watcher=self.out / "absent-watcher")),
                 ("overlay_bridge_missing", dict(bridge=self.out / "absent-bridge")))
        for reason, options in cases:
            with self.subTest(reason=reason), self.launches() as seen:
                report = self.camera(self.camera_scope(record), **options)
                self.assertEqual((report["status"], report["reason"], report["command"]["refusal"], seen,
                                  report["scope_record"]["status"]), ("error", reason, reason, [], "not_consulted"))
        self.assertEqual(self.ledger(), [])


@unittest.skipUnless(RUNNABLE and fake_vrclient.available(), NEEDS + ", the OpenVR SDK checkout and g++")
class FixedHudCommandTests(DeviceModeCase):
    """The device modes on the bridge's ``--fixed-hud`` against the fake runtime, under a test fixture record."""

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, cls.log = fake_vrclient.runtime(Path(cls.directory.name) / "vr")

    def setUp(self):
        super().setUp()
        self.log.unlink(missing_ok=True)
        self.env = {**os.environ, **self.runtime_env}

    def drawing(self):
        return [call for call in fake_vrclient.calls(self.log)
                if call["call"] in ("SetOverlayRaw", "ShowOverlay", "HideOverlay", "ClearOverlayTexture", "DestroyOverlay")]

    def assert_retired(self, report):
        final = report["bridge"]["final_report"]
        self.assertEqual((final["mode"], final["exit_code"], final["cleanup_ok"], final["hide_returned_ok"],
                          final["clear_texture_returned_ok"], final["destroy_returned_ok"], final["settings_received"]),
                         ("--fixed-hud", 0, True, True, True, True, 0))
        self.assertEqual([call["call"] for call in self.drawing()][-3:], ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])

    def test_synthetic_rows_under_a_fixture_record_expire_at_each_stop_and_return_after_it(self):
        path, record = self.staged("L-D3")
        report = camera_hud.run_synthetic_rows(8, stops=2, stop_seconds=2.0, run_scope=self.rows_scope(path),
                                               confirmed=True, client_env=self.env)
        camera_stage.check_report(report, camera_hud.SYNTHETIC_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual((report["report_kind"], report["status"], report["reason"], report["bridge_mode"],
                          report["validation_only"], report["camera_opened"], report["camera_derived"]),
                         ("camera_hud_synthetic_rows", "completed", "schedule", "--fixed-hud", False, False, False))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        updates, stops = report["updates"], report["stops"]
        self.assertEqual((updates["requested"], updates["submitted"], updates["acknowledged_presented"],
                          updates["acknowledged_refused"], updates["replaced"]), (20, 20, 20, 0, 0))
        self.assertEqual((stops["requested"], stops["reached"], stops["expired"], stops["basis"],
                          stops["hide_times_reported"], stops["bound_source"], stops["hide_called_within_ms"],
                          stops["hide_returned_allowance_ms"], stops["as_written_bound_ms"]),
                         (2, 2, 2, "runtime_hide_called_and_returned", True, "acceptance_row_G9", 20.0, 250.0, 1020.0))
        self.assertEqual([event["last_frame_id"] for event in stops["events"]], [7, 14])
        for event in stops["events"]:
            self.assertEqual((event["expired"], event["hide_ok"], event["api_visible_after_hide"], event["texture_cleared"],
                              event["deadline_after_observation_ms"]), (True, True, False, False, 1000.0))
            self.assertGreaterEqual(event["hide_returned_after_observation_ms"], 1000.0)
            self.assertLessEqual(event["hide_returned_after_observation_ms"], 1020.0 + HOST_MARGIN_MS)
            self.assertLessEqual(event["hide_called_after_observation_ms"], event["hide_returned_after_observation_ms"])
            # Both measured values from the deadline, and a verdict for each (the bound's two parameters).
            self.assertGreaterEqual(event["hide_called_after_deadline_ms"], 0)
            self.assertLessEqual(event["hide_called_after_deadline_ms"], event["hide_returned_after_deadline_ms"])
            self.assertLessEqual(event["hide_returned_after_deadline_ms"], 250.0)
            self.assertIs(event["hide_returned_within_allowance"], True)
            self.assertEqual(event["hide_called_within_poll"], event["hide_called_after_deadline_ms"] <= 20.0)
            self.assertEqual(event["within_bound"], event["hide_called_within_poll"])
            self.assertEqual(event["within_bound_as_written"], event["hide_returned_after_observation_ms"] <= 1020.0)
        self.assertGreaterEqual(stops["keepalives_sent"], 0)
        # From the fake runtime's own log: the overlay went down in each stop and came back after it.
        visible, changes = None, []
        for call in fake_vrclient.calls(self.log):
            if "visible" in call and call["visible"] != visible:
                visible = call["visible"]
                changes.append(visible)
        self.assertEqual(changes, [False, True, False, True, False, True, False])  # Down, then up thrice.
        self.assertEqual(len([call for call in self.drawing() if call["call"] == "SetOverlayRaw"]), 20)
        self.assert_retired(report)
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["consumed"], report["scope_record"]["step"],
                          report["scope_record"]["run_id"], report["command"]["confirmation"]),
                         ("granted", True, "L-D3", record["run_id"], "operator_terminal"))
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        self.assertEqual(report["cleanup"], {"bridge_ok": True, "ok": True})
        # The record is spent: the same step again is refused, and the bridge is not launched.
        self.log.unlink()
        with self.launches() as seen:
            again = camera_hud.run_synthetic_rows(8, stops=2, stop_seconds=2.0, run_scope=self.rows_scope(path),
                                                  confirmed=True, client_env=self.env)
        self.assert_refused(again, "fixed_hud_output_not_approved", "scope_run_id_used", camera_hud.SYNTHETIC_BLOCKS)
        self.assertEqual((seen, fake_vrclient.calls(self.log)), ([], []))

    def test_a_signal_stops_the_synthetic_rows_takes_the_tile_down_and_leaves_nothing_behind(self):
        import threading
        import time
        path, record = self.staged("L-D3")
        arguments = ["--synthetic-rows", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                     "--seconds", "20", "--stops", "1", "--stop-seconds", "2"]
        threads, handlers = threading.active_count(), {number: signal.getsignal(number)
                                                       for number in (signal.SIGINT, signal.SIGTERM)}
        timer = threading.Timer(1.5, os.kill, (os.getpid(), signal.SIGINT))  # The operator's Ctrl-C.
        started = time.monotonic()
        timer.start()
        try:
            with mock.patch.dict(os.environ, self.runtime_env):
                code, report, shown = run_main(arguments, Terminal())
        finally:
            timer.cancel()
            timer.join()
        self.assertLess(time.monotonic() - started, 10)
        self.assertEqual((code, report["status"], report["reason"], report["complete"], report["command"]["exit_code"]),
                         (128 + signal.SIGINT, "cancelled", "signal", False, 130))
        self.assertIn(confirmation.SYNTHETIC_NOTICE, shown)
        self.assertNotIn(contract.EXPORT_NOTICE, shown)
        self.assertGreater(report["updates"]["acknowledged_presented"], 2)
        self.assertLess(report["updates"]["submitted"], report["updates"]["requested"])
        self.assert_retired(report)
        self.assertEqual((report["cleanup"]["ok"], report["scope_record"]["consumed"]), (True, True))
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])  # A stopped run still spent its record.
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        # Nothing of the run outlives it: no thread, and the handlers that were there before.
        self.assertEqual(threading.active_count(), threads)
        self.assertEqual({number: signal.getsignal(number) for number in handlers}, handlers)

    def test_the_camera_mode_end_to_end_on_the_stand_in_under_a_fixture_record(self):
        path, record = self.staged("L-D4")
        terminal = io.StringIO()
        report = self.camera(self.camera_scope(path), client_env=self.env, directions=True, orientation="identity",
                             target_label="bottle", cues=((400, "out_of_view"), (800, "in_view")), terminal=terminal)
        camera_stage.check_report(report, camera_hud.CAMERA_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual(set(report), set(camera_stage.REPORT_BLOCKS) | {"command", "scope_record", "marks", "target",
                                                                         "timebase"})
        self.assertEqual((report["report_kind"], report["status"], report["bridge_mode"], report["validation_only"],
                          report["images_saved"], report["pixels_in_report"]),
                         ("camera_hud_stage", "completed", "--fixed-hud", False, False, False))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        self.assertEqual((report["source"]["source_id"], report["source"]["camera_index"],
                          report["config"]["directions"], report["config"]["orientation"]),
                         ("arcturus_camera_left", 0, True, "identity"))
        # The run's three seconds, the helper's own three-second bound and the client's own bound on real output
        # end together; any of them may come first, and each is a completed run.
        self.assertIn((report["reason"], report["source"]["status"]),
                      (("seconds", "stopped"), ("max_seconds", "completed"), ("seconds", "completed"),
                       ("output_bound", "stopped"), ("output_bound", "completed")))
        frames = report["frames"]
        self.assertGreater(frames["sent"], 5)
        self.assertEqual((frames["acknowledged_presented"], frames["acknowledged_refused"]), (frames["sent"], 0))
        self.assertEqual([row["label"] for row in report["labels"]["rows"]], ["bottle"])
        self.assertEqual(report["cleanup"], {"source_ok": True, "bridge_ok": True, "sinks_ok": True, "ok": True})
        self.assertEqual((report["command"]["mode"], report["command"]["exit_code"], report["command"]["confirmation"],
                          report["command"]["refusal"], report["command"]["camera_data"]),
                         ("camera", 0, "operator_terminal", None, "labels_and_display_intervals_are_camera_data"))
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["consumed"], report["scope_record"]["step"],
                          report["scope_record"]["source"], report["scope_record"]["approval"]),
                         ("granted", True, "L-D4", "arcturus_camera_left", "owner-2026-11-16-a1"))
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        watch = report["presence_watch"]
        self.assertEqual((watch["requested"], watch["armed"], watch["ended_run"], watch["lost_ended_run"],
                          watch["exit_code"], watch["forced_kill"], watch["cleanup_ok"], watch["watcher_sha256"],
                          report["scope_record"]["presence_watch"]),
                         (True, True, False, False, 0, False, True, scope._file_digest(self.watcher), True))
        # The G10 rule is computed for the named class; a three-second run holds no 60-second window.
        target = report["target"]
        self.assertEqual((target["label"], target["rule"], target["window_seconds"], target["fraction"],
                          target["max_gap_seconds"], target["found"], target["void"]),
                         ("bottle", "g10_named_in_window", 60.0, 0.9, 2.0, False, None))
        marks = report["marks"]
        self.assertEqual([(mark["source"], mark["label"]) for mark in marks["recorded"]],
                         [("cue", "out_of_view"), ("cue", "in_view")])
        self.assertEqual((marks["recorded_count"], marks["cues_not_reached"], marks["key_marks_enabled"]), (2, [], False))
        self.assertEqual(terminal.getvalue(), "\aCUE out_of_view\n\aCUE in_view\n")
        self.assertEqual(report["timebase"]["monotonic_clock"], "host_clock_monotonic_ns")
        self.assert_retired(report)
        self.assertGreater(len([call for call in self.drawing() if call["call"] == "SetOverlayRaw"]), 5)
        text = json.dumps(report)
        self.assertLess(len(text), camera_hud.MAX_REPORT_BYTES)
        for word in ("intrinsic", "calibration", "rgba", "pixels\":", str(self.root), str(self.out)):
            self.assertNotIn(word, text)

    def test_step_live_runs_under_its_own_record_with_no_cue_mark_or_target_and_is_bound_by_the_records_seconds(self):
        """Step LIVE (item L32) on the stand-in: the same run, record, watch and gates as L-D4, with nothing asked
        of the wearer; the record's ``max_seconds`` bounds it, and a record for another step does not run it."""
        path, record = self.staged("LIVE", max_seconds=600)  # A ten-minute record serves a three-second run.
        self.assertEqual((record["step"], record["max_seconds"], record["presence_watch"]), ("LIVE", 600, True))
        report = self.camera(self.camera_scope(path, step="LIVE"), client_env=self.env)
        camera_stage.check_report(report, camera_hud.CAMERA_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual((report["status"], report["bridge_mode"], report["command"]["exit_code"]),
                         ("completed", "--fixed-hud", 0))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["consumed"],
                          report["scope_record"]["step"], report["scope_record"]["presence_watch"]),
                         ("granted", True, "LIVE", True))
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        watch = report["presence_watch"]
        self.assertEqual((watch["requested"], watch["armed"], watch["cleanup_ok"]), (True, True, True))
        # No verdict, no cue and no mark: the report has its per-name rows and nothing judged.
        self.assertIsNone(report["target"])
        self.assertEqual((report["labels"]["target_label"], report["marks"]["cues_requested"],
                          report["marks"]["recorded_count"], report["marks"]["key_marks_enabled"]),
                         (None, [], 0, False))
        self.assertEqual([row["label"] for row in report["labels"]["rows"]], ["bottle"])
        self.assertGreater(report["frames"]["sent"], 5)
        self.assertEqual(report["cleanup"], {"source_ok": True, "bridge_ok": True, "sinks_ok": True, "ok": True})
        self.assert_retired(report)
        # A run that asks for more than its record allows is refused before anything is launched, the record unspent.
        short, _ = self.staged("LIVE", max_seconds=2)
        refused = self.camera(self.camera_scope(short, step="LIVE"), client_env=self.env)
        self.assert_refused(refused, "fixed_hud_output_not_approved", "scope_duration_over_record", camera_hud.CAMERA_BLOCKS)
        # LIVE is its own step: an L-D5 record never runs it.
        other, _ = self.staged("L-D5")
        refused = self.camera(self.camera_scope(other, step="LIVE"), client_env=self.env)
        self.assert_refused(refused, "fixed_hud_output_not_approved", "scope_step_mismatch", camera_hud.CAMERA_BLOCKS)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])  # Only the run that ran spent its record.

    def test_from_the_command_line_live_is_drawn_in_the_apps_look_and_another_step_plain(self):
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
        neutral = {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0}
        for step, look, pictures, fps, sure, glide in (("LIVE", "neon", 30, 8, SURE, 1.5), ("L-D4", "plain", 0, 5, None, None)):
            path, _ = self.staged(step, hud_config=PANEL, alignment=neutral, presence_watch=True)
            with mock.patch.dict(os.environ, self.runtime_env), \
                    mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()):
                code, report, _ = run_main(["--camera", "--allow-camera-input", "--allow-hud-output", "--manifest", self.path,
                                            "--seconds", "1", "--step", step, "--scope-record", path, "--layout",
                                            PANEL.layout_id, "--alignment", "1,1,0,0,0", "--report", self.out / f"{step}.json",
                                            *([] if glide is None else ["--glide", str(glide)])], Terminal())
            config = report["config"]
            self.assertEqual((code, report["status"], config["box_look"], config["pictures_per_second"], config["max_fps"],
                              config["box_sure"], config["glide"], config["box_strength"]),
                             (0, "completed", look, pictures, fps, sure, glide, None if glide is None else True))

    def test_a_headset_removal_ends_the_camera_run_with_the_tile_down_and_exit_zero(self):
        path, _ = self.staged("L-D4")
        report = self.camera(self.camera_scope(path), client_env=self.env, directions=False, orientation="identity",
                             extra_args=("--fake-scenario", "end:headset_removed"), mark_labels=("remove",))
        self.assertEqual((report["status"], report["reason"], report["source"]["end_reason"], report["command"]["exit_code"],
                          report["cleanup"]["ok"]), ("presence_ended", "headset_removed", "headset_removed", 0, True))
        self.assert_retired(report)
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)

    def scripted_watcher(self, scenario):
        """Script the pinned watcher's stand-in for this test (``tests/fake_presence_watcher.py``)."""
        patch = mock.patch.dict(os.environ, {"FAKE_PRESENCE_SCENARIO": scenario})
        patch.start()
        self.addCleanup(patch.stop)

    def test_the_presence_watch_ends_a_displayed_camera_run_on_both_layouts_with_the_overlay_hidden_and_retired(self):
        # The watcher's standby signal, 1.2 s after it said ready, on the bridge's real output mode against the
        # fake runtime: the run ends ``presence_ended`` by the signal's name, exit code 0, the hide is timed
        # from the signal, and the overlay is hidden, cleared and destroyed. Through the command line.
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
        # The third is the app's own step, whose boxes a second thread draws (item L36).
        self.scripted_watcher("1200:enter_standby_event")
        base = ["--camera", "--allow-camera-input", "--allow-hud-output", "--manifest", self.path, "--seconds", "20"]
        panel = {"hud_config": PANEL, "region": [0.25, 0.25, 0.75, 0.75], "rotation": 90,
                 "alignment": {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0}}
        on_panel = ["--layout", PANEL.layout_id, "--region", "0.25,0.25,0.75,0.75", "--rotation", "90", "--alignment",
                    "1,1,0,0,0"]
        for name, step, staged, view in (
                ("strip", "L-D4", {}, ["--names-only", "--orientation", "identity"]), ("panel", "L-D4", panel, on_panel),
                ("the app's boxes", "LIVE", {**panel, "max_seconds": 20}, on_panel)):
            self.log.unlink(missing_ok=True)
            path, record = self.staged(step, **staged)
            started = time.monotonic()
            with self.subTest(layout=name), mock.patch.dict(os.environ, self.runtime_env), \
                    mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()):
                code, report, _ = run_main([*base, "--step", step, "--scope-record", path, *view], Terminal())
                self.assertLess(time.monotonic() - started, 12)  # Long before the run's own twenty seconds.
                self.assertEqual((code, report["status"], report["reason"], report["command"]["exit_code"],
                                  report["cleanup"]["ok"], report["scope_record"]["run_id"]),
                                 (0, "presence_ended", "standby", 0, True, record["run_id"]))
                camera_stage.check_report(report, camera_hud.CAMERA_BLOCKS, camera_hud.MAX_REPORT_BYTES)
                watch = report["presence_watch"]
                self.assertEqual((watch["armed"], watch["ended_run"], watch["run_end_reason"], watch["ending_signal"],
                                  watch["lost"], watch["cleanup_ok"], watch["forced_kill"], watch["camera_data_read"]),
                                 (True, True, "standby", "enter_standby_event", None, True, False, False))
                self.assertGreater(report["frames"]["sent"], 0)  # A tile was up when the signal came,
                self.assertTrue(0 < watch["hide_written_after_signal_ms"] < HOST_MARGIN_MS, watch)
                # and the fake runtime's own log has the hide returning within the margin of the signal.
                hides = [call for call in self.drawing() if call["call"] == "HideOverlay"
                         and call["end_ns"] >= watch["signal_ns"]]
                self.assertLess((hides[0]["end_ns"] - watch["signal_ns"]) / 1e6, HOST_MARGIN_MS + 20)
                self.assertFalse([call for call in self.drawing() if call["call"] in ("SetOverlayRaw", "ShowOverlay")
                                  and call["start_ns"] > hides[0]["start_ns"]])  # Nothing shown after it.
                self.assertEqual(report["source"]["status"], "stopped")
                self.assert_retired(report)
                self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)

    def test_a_lost_watch_ends_the_displayed_run_by_name_and_a_watch_that_is_not_armed_launches_nothing(self):
        # Lost: the watcher dies 1.2 s in. The run ends ``presence_watch_lost``, exit code 1, overlay retired.
        self.scripted_watcher("1200:die")
        path, record = self.staged("L-D4")
        report = self.camera(self.camera_scope(path), client_env=self.env, directions=False, orientation="identity")
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"], report["cleanup"]["ok"]),
                         ("presence_watch_lost", "watcher_exited", 1, True))
        watch = report["presence_watch"]
        self.assertEqual((watch["armed"], watch["ended_run"], watch["lost_ended_run"], watch["lost"], watch["cleanup_ok"]),
                         (True, False, True, "watcher_exited", True))
        self.assert_retired(report)
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        # Not armed: the watcher reports no SteamVR. The record's check came first and spent the record; then
        # the run ended by name with no bridge and no helper launched, and the runtime saw nothing.
        self.log.unlink(missing_ok=True)
        self.scripted_watcher("error=vrserver_not_running")
        path, record = self.staged("L-D4")
        run_scope = self.camera_scope(path)
        with mock.patch.object(camera_helper, "run_export", side_effect=AssertionError("exported")):
            report = self.camera(run_scope, client_env=self.env, directions=False, orientation="identity")
        camera_stage.check_report(report, camera_hud.CAMERA_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"], report["command"]["refusal"],
                          report["cleanup"]["ok"]), ("error", "presence_watch_not_armed", 1, None, True))
        watch = report["presence_watch"]
        self.assertEqual((watch["requested"], watch["armed"], watch["refusal"], watch["cleanup_ok"]),
                         (True, False, "watcher_error:vrserver_not_running", True))
        self.assertEqual((report["bridge"]["started"], report["source"]["status"], report["frames"]["sent"]),
                         (False, "not_started", 0))
        self.assertFalse(self.log.exists() and fake_vrclient.calls(self.log))  # No bridge reached the runtime.
        self.assertEqual((run_scope.consumed, report["scope_record"]["consumed"]), (True, True))
        self.assertEqual(len(self.ledger()), 2)
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)

    def test_a_hide_that_takes_effect_later_passes_the_stop_on_the_settled_reading(self):
        # The Frame's runtime answers "visible" in the instant the hide returns (E-finding of 2026-11-28): the stop
        # is judged on the settled reading, and a panel that never goes is still fatal.
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
        for fake, status in (({"FAKE_VR_HIDE_LAG_MS": "80"}, "completed"),
                             ({"FAKE_VR_HIDE_LAG_MS": "80", "FAKE_VR_HIDE_EVENT_ONLY": "1"}, "completed"),
                             ({"FAKE_VR_STICKY_VISIBLE": "1"}, "error")):
            path, record = self.staged("L-D3", hud_config=PANEL)
            run_scope = scope.RunScope(path, self.path, runner="camera_hud", step="L-D3", source=scope.SYNTHETIC,
                                       seconds=16, hud_config=PANEL)
            with self.subTest(fake=fake):
                report = camera_hud.run_synthetic_rows(6, stops=1, stop_seconds=2.0, run_scope=run_scope,
                                                       confirmed=True, client_env={**self.env, **fake}, boxes=True,
                                                       mode="synthetic_boxes")
                camera_stage.check_report(report, camera_hud.SYNTHETIC_BLOCKS, camera_hud.MAX_REPORT_BYTES)
                stops = report["stops"]
                self.assertEqual(report["status"], status, report["reason"])
                event = stops["events"][0]
                self.assertEqual((event["hide_ok"], event["api_visible_after_hide"], event["visibility_reading"]),
                                 (True, True, "settled"))
                if status == "completed":
                    self.assertEqual((stops["within_bound"], event["within_bound"], event["withdrawal_settled"],
                                      event["settled_within_allowance"]), (True, True, True, True))
                    self.assertIn(event["settled_by"], ("api_reading", "hidden_event"))
                    self.assertLess(event["settled_after_deadline_ms"], 250)
                    self.assertGreaterEqual(event["hidden_event_after_hide_ms"], 75)
                else:
                    self.assertEqual((report["reason"], stops["within_bound"], event["withdrawal_settled"],
                                      event["settled_by"]), ("overlay_visible_after_hide", False, False, None))
                if status == "completed":
                    self.assert_retired(report)
                else:  # Fatal, and the panel is still retired: hide, clear, destroy.
                    self.assertEqual([call["call"] for call in fake_vrclient.calls(self.log)][-3:],
                                     ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
                    self.assertIs(report["bridge"]["final_report"]["destroy_returned_ok"], True)

    def test_synthetic_boxes_under_a_panel_record_show_the_scene_expire_at_each_stop_and_end_on_a_signal(self):
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL, config_digest
        path, record = self.staged("L-D3", hud_config=PANEL)
        run_scope = scope.RunScope(path, self.path, runner="camera_hud", step="L-D3", source=scope.SYNTHETIC, seconds=18,
                                   hud_config=PANEL)
        report = camera_hud.run_synthetic_rows(8, stops=2, stop_seconds=2.0, run_scope=run_scope, confirmed=True,
                                               client_env=self.env, boxes=True, mode="synthetic_boxes")
        camera_stage.check_report(report, camera_hud.SYNTHETIC_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual((report["report_kind"], report["status"], report["reason"], report["bridge_mode"],
                          report["validation_only"], report["camera_opened"], report["camera_derived"],
                          report["command"]["mode"], report["config"]["row"], report["config"]["hud_config_id"]),
                         ("camera_hud_synthetic_boxes", "completed", "schedule", "--fixed-hud", False, False, False,
                          "synthetic_boxes", "orientation_scene_then_counter", PANEL.layout_id))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        updates, stops = report["updates"], report["stops"]
        self.assertEqual((updates["requested"], updates["submitted"], updates["acknowledged_presented"],
                          updates["acknowledged_refused"], updates["replaced"]), (20, 20, 20, 0, 0))
        self.assertEqual((stops["requested"], stops["reached"], stops["expired"], stops["basis"]),
                         (2, 2, 2, "runtime_hide_called_and_returned"))
        for event in stops["events"]:  # The panel went down by its own deadline in each stop, as the rows do.
            self.assertEqual((event["expired"], event["hide_ok"], event["api_visible_after_hide"], event["texture_cleared"],
                              event["deadline_after_observation_ms"]), (True, True, False, False, 1000.0))
            self.assertLessEqual(event["hide_returned_after_observation_ms"], 1020.0 + HOST_MARGIN_MS)
        visible, changes = None, []
        for call in fake_vrclient.calls(self.log):
            if "visible" in call and call["visible"] != visible:
                visible = call["visible"]
                changes.append(visible)
        self.assertEqual(changes, [False, True, False, True, False, True, False])  # Down, then up thrice.
        self.assertEqual(len([call for call in self.drawing() if call["call"] == "SetOverlayRaw"]), 20)
        final = report["bridge"]["final_report"]
        self.assertEqual((final["fixed_hud"]["config_id"], final["fixed_hud"]["config_digest"], final["fixed_hud"]["width"],
                          final["fixed_hud"]["height"]), (PANEL.layout_id, config_digest(PANEL), 512, 512))
        self.assert_retired(report)
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["consumed"], report["scope_record"]["step"],
                          report["scope_record"]["hud_config_id"], report["scope_record"]["presence_watch"]),
                         ("granted", True, "L-D3", PANEL.layout_id, False))
        self.assertNotIn("presence_watch", report)  # No watch: nothing here came from a camera.
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])
        # Through the command line, stopped by the operator's Ctrl-C: the panel comes down and nothing is left.
        import threading
        self.log.unlink()
        path, record = self.staged("L-D3", hud_config=PANEL)
        arguments = ["--synthetic-boxes", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                     "--seconds", "20", "--stops", "1", "--stop-seconds", "2"]
        threads = threading.active_count()
        timer = threading.Timer(1.5, os.kill, (os.getpid(), signal.SIGINT))
        started = time.monotonic()
        timer.start()
        try:
            with mock.patch.dict(os.environ, self.runtime_env):
                code, report, shown = run_main(arguments, Terminal())
        finally:
            timer.cancel()
            timer.join()
        self.assertLess(time.monotonic() - started, 10)
        self.assertEqual((code, report["report_kind"], report["status"], report["reason"], report["complete"]),
                         (128 + signal.SIGINT, "camera_hud_synthetic_boxes", "cancelled", "signal", False))
        self.assertIn(confirmation.SYNTHETIC_BOXES_NOTICE, shown)
        self.assertNotIn(confirmation.SYNTHETIC_NOTICE, shown)
        self.assertNotIn(contract.EXPORT_NOTICE, shown)  # No camera notice: no camera.
        self.assertGreater(report["updates"]["acknowledged_presented"], 2)
        self.assert_retired(report)
        self.assertEqual((report["cleanup"]["ok"], report["scope_record"]["consumed"]), (True, True))
        self.assertEqual(threading.active_count(), threads)
        # A strip record never runs the boxes from the command line either: refused before any launch.
        strip, _ = self.staged("L-D3")
        with mock.patch.dict(os.environ, self.runtime_env), self.launches() as seen:
            code, report, _ = run_main([*arguments[:3], strip, *arguments[4:]], Terminal())
        self.assertEqual((code, seen), (1, []))
        self.assert_refused(report, "fixed_hud_layout_not_approved", "scope_layout_mismatch", camera_hud.SYNTHETIC_BLOCKS)

    def test_the_command_line_runs_the_camera_mode_only_after_the_typed_yes_and_saves_only_where_named(self):
        path, record = self.staged("L-D4")
        saved = self.out / "run.json"
        arguments = ["--camera", "--allow-camera-input", "--allow-hud-output", "--scope-record", path, "--manifest",
                     self.path, "--seconds", "3", "--step", "L-D4", "--directions", "--orientation", "identity",
                     "--target-label", "bottle",
                     "--cue", "0.4:out_of_view", "--report", saved]
        terminal = Terminal()
        with mock.patch.dict(os.environ, self.runtime_env), \
                mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()):
            code, report, shown = run_main(arguments, terminal)
        self.assertEqual((code, terminal.asked, report["status"], report["command"]["confirmation"],
                          report["command"]["report_saved_by_operator"], report["scope_record"]["run_id"]),
                         (0, 1, "completed", "operator_terminal", True, record["run_id"]))
        self.assertIn(contract.EXPORT_NOTICE, shown)
        self.assertIn(confirmation.DISPLAY_NOTICE, shown)
        self.assertIn("Bounds: 15 frames, 3 seconds, 5 frames a second, cameras 0.", shown)
        self.assertEqual(json.loads(saved.read_text()), report)
        self.assertEqual(report["source"]["export"]["stream"]["ready"]["cameras"], [0])
        self.assert_retired(report)
        # The second launch needs a new record: the typed yes does not stand in for one.
        with mock.patch.dict(os.environ, self.runtime_env), self.launches() as seen, \
                mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()):
            code, again, _ = run_main([*arguments[:-2], "--report", self.out / "again.json"], Terminal())
        self.assertEqual((code, again["status"], again["command"]["refusal"], seen),
                         (1, "refused", "scope_run_id_used", []))


    def test_the_command_line_runs_the_box_panel_through_a_region_under_a_record_that_names_all_of_it(self):
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL, config_digest
        neutral = {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0}
        centre = [0.25, 0.25, 0.75, 0.75]
        bound = {"hud_config": PANEL, "region": centre, "rotation": 90, "alignment": neutral, "presence_watch": True}
        base = ["--camera", "--allow-camera-input", "--allow-hud-output", "--manifest", self.path, "--seconds", "3",
                "--step", "L-D4", "--target-label", "bottle"]
        view = ["--layout", PANEL.layout_id, "--region", "0.25,0.25,0.75,0.75", "--rotation", "90",
                "--alignment", "1,1,0,0,0"]

        def run(record, options, name):
            with mock.patch.dict(os.environ, self.runtime_env), \
                    mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()):
                return run_main([*base, "--scope-record", record, *options, "--report", self.out / f"{name}.json"], Terminal())

        # Every difference between the command line and the record is refused before anything is launched, by
        # name, with the record unspent. Each case is the right command line with one thing changed.
        path, record = self.staged("L-D4", **bound)
        differing = (
            ("the strip", ["--directions", "--orientation", "identity", "--region", "0.25,0.25,0.75,0.75", "--rotation",
                           "90"], "fixed_hud_layout_not_approved", "scope_layout_mismatch"),
            ("another rotation", [*view[:5], "270", *view[6:]], "fixed_hud_output_not_approved", "scope_rotation_mismatch"),
            ("another region", [*view[:3], "0.2,0.25,0.75,0.75", *view[4:]], "fixed_hud_output_not_approved",
             "scope_region_mismatch"),
            ("no region", [*view[:2], *view[6:]], "fixed_hud_output_not_approved", "scope_region_mismatch"),
            ("another alignment", [*view[:7], "1,1,0,0,90"], "fixed_hud_output_not_approved", "scope_alignment_mismatch"),
            ("an alignment off by a little", [*view[:7], "1,1,0.01,0,0"], "fixed_hud_output_not_approved",
             "scope_alignment_mismatch"))
        for name, options, reason, refusal in differing:
            with self.subTest(differs=name), self.launches() as seen:
                code, report, _ = run(path, options, f"refused-{len(list(self.out.iterdir()))}")
                self.assertEqual((code, seen, self.ledger()), (1, [], []))
                self.assert_refused(report, reason, refusal, camera_hud.CAMERA_BLOCKS)
                self.assertEqual((report["scope_record"]["consumed"], report["scope_record"]["hud_config_id"]),
                                 (False, PANEL.layout_id))
        self.assertEqual(fake_vrclient.calls(self.log) if self.log.exists() else [], [])  # The runtime saw nothing.
        # The command line that asks for what the record binds runs, on the fake runtime.
        code, report, shown = run(path, view, "run")
        self.assertEqual((code, report["status"], report["command"]["confirmation"], report["scope_record"]["run_id"]),
                         (0, "completed", "operator_terminal", record["run_id"]))
        self.assertEqual(json.loads((self.out / "run.json").read_text()), report)
        camera_stage.check_report(report, camera_hud.CAMERA_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        # The record's bound fields are in the report, as the record states them.
        block = report["scope_record"]
        self.assertEqual((block["status"], block["consumed"], block["requested_layout"], block["hud_config_id"],
                          block["hud_config_sha256"], block["region"], block["rotation"], block["alignment"],
                          block["presence_watch"]),
                         ("granted", True, PANEL.layout_id, PANEL.layout_id, config_digest(PANEL),
                          dict(zip(("x0", "y0", "x1", "y1"), centre)), 90, neutral, True))
        # The run held the presence watch the record requires, on the checkout's pinned watcher (the stand-in here).
        watch = report["presence_watch"]
        self.assertEqual((watch["requested"], watch["armed"], watch["refusal"], watch["ended_run"], watch["lost"],
                          watch["cleanup_ok"], watch["watcher_sha256"]),
                         (True, True, None, False, None, True, scope._file_digest(self.watcher)))
        # What ran is what the record names: the layout, the megabyte, the region and turn, the alignment.
        self.assertEqual((report["config"]["hud_config_id"], report["config"]["update_bytes"], report["config"]["alignment"],
                          report["view"]["region"], report["view"]["rotation"], report["view"]["crop_native_xyxy"],
                          report["boxes"]["region_rotation"], report["boxes"]["alignment_neutral"]),
                         (PANEL.layout_id, 1_048_576, neutral, block["region"], 90, [16, 12, 48, 36], 90, True))
        # The wearer-facing notice was the panel's, not the strip's.
        self.assertIn(confirmation.BOX_DISPLAY_NOTICE, shown)
        self.assertNotIn(confirmation.DISPLAY_NOTICE, shown)
        self.assertIn(contract.EXPORT_NOTICE, shown)
        self.assertGreater(report["frames"]["sent"], 0)
        # Every frame written was answered by the bridge, and the boxes block agrees with the frames block:
        # one box in every result the client accepted. (This run may end on its own bound, where the last
        # frame's deadline is the run's end: a result accepted then can be withdrawn unwritten, and one written
        # across the bound can be refused as expired. Neither is asserted away; at most that one frame is refused.)
        frames = report["frames"]
        self.assertEqual((frames["acknowledged_presented"] + frames["acknowledged_refused"], frames["unacknowledged"]),
                         (frames["sent"], 0))
        self.assertLessEqual(frames["acknowledged_refused"], 1)
        self.assertEqual(frames["acknowledged_refused"], frames["refused_reasons"]["expired_on_arrival"]
                         + frames["refused_reasons"]["expired_before_show"])
        self.assertEqual((report["boxes"]["boxes_sent"], report["boxes"]["results_sent"]), (frames["submitted"],) * 2)
        self.assertEqual([row["label"] for row in report["labels"]["rows"]], ["bottle"])
        final = report["bridge"]["final_report"]
        self.assertEqual((final["mode"], final["fixed_hud"]["config_id"], final["fixed_hud"]["config_digest"],
                          final["fixed_hud"]["width"], final["fixed_hud"]["height"]),
                         ("--fixed-hud", PANEL.layout_id, config_digest(PANEL), 512, 512))
        uploads = [call for call in fake_vrclient.calls(self.log) if call["call"] == "SetOverlayRaw"]
        self.assertEqual(len(uploads), report["frames"]["acknowledged_presented"])
        self.assert_retired(report)
        self.assertNotIn("calibration", json.dumps(report).lower())
        # Spent: the same command line again is refused, and nothing more is launched.
        with self.launches() as seen:
            code, again, _ = run(path, view, "again")
        self.assertEqual((code, again["status"], again["command"]["refusal"], seen), (1, "refused", "scope_run_id_used", []))
        # The strip through the same region, under a strip record that names it: the region is the strip's too.
        strip_bound = {"region": centre, "rotation": 90, "presence_watch": True}
        path, _ = self.staged("L-D4", **strip_bound)
        code, report, _ = run(path, ["--names-only", "--orientation", "identity", "--region", "0.25,0.25,0.75,0.75",
                                     "--rotation", "90"], "strip")
        self.assertEqual((code, report["status"], report["config"]["hud_config_id"], report["view"]["rotation"],
                          report["view"]["prepared"], report["boxes"], report["config"]["update_bytes"]),
                         (0, "completed", "fixed-edge-hud-v1", 90, True, None, 163_840))
        self.assertEqual([row["label"] for row in report["labels"]["rows"]], ["bottle"])


@unittest.skipUnless(RUNNABLE, NEEDS)
class LedgerBudgetTests(unittest.TestCase):
    """The target label's intervals have a budget of their own: other labels cannot void its verdict."""

    def test_other_labels_flickering_never_drop_the_targets_intervals(self):
        ledger = camera_stage.DisplayLedger("bottle")
        second = 1_000_000_000
        # Ninety seconds at five results a second: the bottle up in about 92% of them (a gap every 2.4 s), and
        # three other classes flickering on and off with every result.
        at, others = 0, ("cup", "chair", "person")
        for index in range(450):
            labels = [] if index % 12 == 11 else ["bottle"]
            labels += [name for offset, name in enumerate(others) if (index + offset) % 2]
            ledger.presented(labels, at, at + second, True)
            at += second // 5
        ledger.finish(at)
        self.assertGreater(ledger.dropped, 100)  # The others overran their shared budget...
        self.assertEqual((ledger.target_dropped, ledger.target_count), (0, 38))  # ...and the target lost nothing.
        self.assertEqual(ledger.count, camera_stage.MAX_SPELLS - camera_stage.MAX_TARGET_SPELLS)
        rows = ledger.rows(0, at)
        report = {"labels": {"spells_dropped": ledger.dropped, "target_label": "bottle",
                             "target_spells_dropped": ledger.target_dropped, "run_start_ns": 0, "run_end_ns": at,
                             "rows": rows}}
        verdict = camera_stage.named_in_window(report, "bottle", **camera_hud.G10_WINDOW)
        self.assertEqual((verdict["found"], verdict["named_fraction"] >= 0.9, verdict["longest_gap_seconds"]),
                         (True, True, 0.2))
        with self.assertRaisesRegex(ValueError, "camera_hud_window_intervals_incomplete"):
            camera_stage.named_in_window(report, "cup", **camera_hud.G10_WINDOW)  # Another label's are incomplete.
        # The target's own budget is its own limit: beyond it, and only then, its verdict is void.
        ledger = camera_stage.DisplayLedger("bottle")
        for index in range(camera_stage.MAX_TARGET_SPELLS + 3):
            ledger.presented(["bottle"], index * 2 * second, index * 2 * second + second, True)
            ledger.expired(index * 2 * second + second)  # Up for a second, then down for a second.
        ledger.finish(10 ** 13)
        self.assertEqual((ledger.target_count, ledger.target_dropped, ledger.dropped),
                         (camera_stage.MAX_TARGET_SPELLS, 3, 0))
        report["labels"].update(spells_dropped=0, target_spells_dropped=3)
        with self.assertRaisesRegex(ValueError, "camera_hud_window_intervals_incomplete"):
            camera_stage.named_in_window(report, "bottle", **camera_hud.G10_WINDOW)
        # Without a target the ledger is what it was: one budget for every label.
        plain = camera_stage.DisplayLedger()
        for index in range(camera_stage.MAX_SPELLS + 5):
            plain.presented(["bottle"], index * 2 * second, index * 2 * second + second, True)
            plain.expired(index * 2 * second + second)
        plain.finish(10 ** 13)
        self.assertEqual((plain.count, plain.dropped, plain.target_dropped), (camera_stage.MAX_SPELLS, 5, 0))


@unittest.skipUnless(RUNNABLE and fake_vrclient.available(), NEEDS + ", the OpenVR SDK checkout and g++")
class OtherContractHelperTests(DeviceModeCase):
    """A pinned helper built from another camera export contract text is refused by name; no frame is shown."""
    OTHER_DIGEST = "3" * 64

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, cls.log = fake_vrclient.runtime(Path(cls.directory.name) / "vr")

    def install_binaries(self):
        super().install_binaries()
        # The manifest pins this helper (its file digest matches), so only the contract digest tells it apart.
        self.helper.write_text(fake_camera_export.SHEBANG_INSTALL_DIGEST.format(python=sys.executable, root=str(ROOT),
                                                                                digest=self.OTHER_DIGEST))

    def test_the_camera_run_is_refused_by_the_contract_digest_with_no_frame_sent(self):
        self.log.unlink(missing_ok=True)
        path, record = self.staged("L-D4")
        real, launched = subprocess.Popen, []

        def recorded(arguments, *more, **options):
            if str(arguments[0]) != "git":  # The record's verification asks git read-only questions; nothing else.
                launched.append([str(item) for item in arguments])
            return real(arguments, *more, **options)
        with mock.patch.object(subprocess, "Popen", side_effect=recorded):
            report = self.camera(self.camera_scope(path), client_env={**os.environ, **self.runtime_env},
                                 directions=False, orientation="identity")
        camera_stage.check_report(report, camera_hud.CAMERA_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        # Known before the watcher is launched: the run ends by that name, and the one process it started is the
        # pinned helper's --describe. No watcher, no bridge, no export; SteamVR's runtime saw nothing.
        self.assertEqual(launched, [[str(self.helper), "--describe"]])
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"],
                          report["command"]["remedy"], report["cleanup"]["ok"]),
                         ("error", "contract_digest_mismatch", 1, "rebuild_camera_helper", True))
        watch = report["presence_watch"]
        self.assertEqual((watch["requested"], watch["armed"], watch["refusal"]), (True, False, "contract_digest_mismatch"))
        self.assertEqual((report["bridge"]["started"], report["source"]["status"], report["source"]["export"],
                          report["frames"]["sent"]), (False, "not_started", None, 0))
        self.assertFalse(self.log.exists() and fake_vrclient.calls(self.log))
        self.assertNotIn(self.OTHER_DIGEST, json.dumps(report))  # The report keeps no free text and no digest.
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        # The record is spent: the helper's --describe can be asked only once the record has verified which helper
        # is the pinned one, as a refusal by the helper's file digest (helper_digest_mismatch) finds it spent too.
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])


class OperatorDefectTests(DeviceModeCase):
    """Mistakes that would spend a one-run record for nothing: each is refused before the record is consulted."""
    CAMERA = RefusalTests.CAMERA
    ROWS = RefusalTests.ROWS

    def arguments(self, mode, record, *more):
        return [*mode, "--scope-record", record, "--manifest", self.path, *more]

    def test_the_report_path_is_checked_before_the_confirmation_and_a_declined_run_writes_no_file(self):
        record, _ = self.staged("L-D4")
        taken = self.out / "taken.json"
        taken.write_text("{}\n")
        for path, message in ((taken, "already exists"), (self.out / "absent" / "run.json", "not an existing directory"),
                              (self.out / "run.txt", "needs a .json path")):
            terminal = Terminal()
            with self.subTest(path=path.name), self.launches() as seen:
                code, report, shown = run_main(self.arguments(self.CAMERA, record, "--report", path), terminal)
                self.assertEqual((code, report, terminal.asked, seen), (2, None, 0, []))  # Before the question.
                self.assertIn(message, shown)
        self.assertEqual((taken.read_text(), self.ledger()), ("{}\n", []))
        # The reviewer's sequence: decline with ``y``, then run the same line and type yes. The declined run
        # wrote no file, so the path is still free and the real run's report lands in it.
        saved = self.out / "run.json"
        line = self.arguments(self.ROWS, self.staged("L-D3")[0], "--report", saved)
        with self.launches() as seen:
            code, report, _ = run_main(line, Terminal("y\n"))
        self.assertEqual((code, report["reason"], report["command"]["report_saved_by_operator"], saved.exists(), seen),
                         (1, "confirmation_declined", False, False, []))
        self.assertEqual(self.ledger(), [])
        # Refused before the record was consulted (here: the lock directory): no file either, record unspent.
        with mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": "relative/path"}), self.launches() as seen:
            code, report, _ = run_main(self.arguments(self.CAMERA, record, "--report", saved), Terminal())
        self.assertEqual((code, report["status"], report["reason"], saved.exists(), seen, self.ledger()),
                         (1, "error", "helper_runtime_dir_invalid", False, [], []))
        # A refusal by the record itself is a consulted record: that report is saved where it was named.
        with self.launches() as seen:
            code, report, _ = run_main(self.arguments(self.ROWS, self.out / "no-record.json", "--report", saved),
                                       Terminal())
        self.assertEqual((code, report["command"]["refusal"], report["command"]["report_saved_by_operator"], seen),
                         (1, "scope_record_missing", True, []))
        self.assertEqual(json.loads(saved.read_text())["command"]["refusal"], "scope_record_missing")

    def test_the_helpers_lock_directory_is_a_precondition(self):
        record, _ = self.staged("L-D4")
        loose = self.out / "loose"
        loose.mkdir(mode=0o755)
        loose.chmod(0o755)
        link = self.out / "link"
        link.symlink_to(self.runtime_directory)
        cases = ((None, "helper_runtime_dir_missing"), ("", "helper_runtime_dir_missing"),
                 ("relative", "helper_runtime_dir_invalid"), (f"{self.runtime_directory}/", "helper_runtime_dir_invalid"),
                 (f"{self.runtime_directory}/.", "helper_runtime_dir_invalid"), (str(loose), "helper_runtime_dir_invalid"),
                 (str(link), "helper_runtime_dir_invalid"), (str(self.out / "absent"), "helper_runtime_dir_invalid"),
                 (str(self.path), "helper_runtime_dir_invalid"))
        for value, reason in cases:
            environment = dict(os.environ)
            environment.pop("XDG_RUNTIME_DIR", None)
            if value is not None:
                environment["XDG_RUNTIME_DIR"] = value
            run_scope = self.camera_scope(record)
            with self.subTest(value=value), mock.patch.dict(os.environ, environment, clear=True), self.launches() as seen:
                self.assertEqual(camera_hud.runtime_dir_refusal(), reason)
                report = self.camera(run_scope)
                self.assertEqual((report["status"], report["reason"], seen, run_scope.status, self.ledger()),
                                 ("error", reason, [], "not_consulted", []))
        self.assertIsNone(camera_hud.runtime_dir_refusal())

    def test_the_window_learns_of_the_first_frame_once_and_content_free_with_a_detector_that_finds_nothing(self):
        # ``display: first_frame`` (the window block's ``first_presented_ns`` in a camera flow) is the first frame
        # the stage took, whatever it held: a detector that never finds anything still starts the answers.
        class FindsNothing(camera_hud.ValidationDetector):
            def detect(self, image, threshold):
                return camera_hud.DetectionResult((), 0.0)
        calls = []
        report = camera_hud.run_camera(dict(LIMITS), helper=self.helper, bridge=DEFAULT_BRIDGE, confirmed=True,
                                       detector_factory=FindsNothing, validation_only=True,
                                       on_first_frame=lambda: calls.append(time.monotonic_ns()))
        self.assertEqual((report["status"], len(calls)), ("completed", 1))
        self.assertGreater(report["pipeline"]["frames_processed"], 1)
        self.assertEqual(report["results"]["results_with_rows"], 0)
        # The run's start-up, as a window run's block carries it: the bridge's ready and the first frame, after the
        # bridge's launch, where the output bound begins.
        from sightcircuit.hud import display_guide
        start_up = display_guide.start_up(report)
        self.assertEqual(start_up["basis"], "after_bridge_launch")
        self.assertLessEqual(0, start_up["bridge_ready_ms"])
        self.assertLessEqual(start_up["bridge_ready_ms"], start_up["first_frame_ms"])

    def test_a_report_that_does_not_fit_its_schema_is_replaced_and_keeps_the_cleanup_and_the_scope(self):
        failure = ValueError("camera_hud_report_field_invalid:report.frames.sent")
        with mock.patch.object(camera_stage.CameraHudStage, "report", side_effect=failure):
            report = camera_hud.run_camera(dict(LIMITS), helper=self.helper, bridge=DEFAULT_BRIDGE, confirmed=True,
                                           detector_factory=camera_hud.ValidationDetector, validation_only=True)
        self.assertEqual((report["status"], report["reason"], report["report_replaced"], report["command"]["refusal"],
                          report["command"]["exit_code"], report["cleanup"]),
                         ("error", "camera_hud_report_field_invalid:report.frames.sent", True, "report_invalid", 1,
                          {"source_ok": True, "bridge_ok": True, "ok": True}))
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)
        path, record = self.staged("L-D3")
        run_scope = self.rows_scope(path)
        with mock.patch.object(synthetic_rows.SyntheticRows, "report", side_effect=failure), self.launches() as seen:
            report = camera_hud.run_synthetic_rows(8, stops=1, stop_seconds=2.0, run_scope=self.rows_scope(
                self.out / "no-record.json"), confirmed=True)
        self.assertEqual((report["status"], report["report_replaced"], report["scope_record"]["refusal"], seen),
                         ("error", True, "scope_record_missing", []))
        self.assertEqual((run_scope.status, self.ledger()), ("not_consulted", []))
        oversize = {**camera_hud.refused_before_start("camera", "x", camera_hud.CAMERA_BLOCKS, "camera_hud_stage"),
                    "marks": {"recorded": [{"label": "remove", "index": index} for index in range(200)] * 40}}
        replaced = camera_hud.finish(oversize, camera_hud.CAMERA_BLOCKS, "camera", cleanup={"bridge_ok": True, "ok": True})
        self.assertEqual((replaced["status"], replaced["report_replaced"], replaced["cleanup"]),
                         ("error", True, {"bridge_ok": True, "ok": True}))


@unittest.skipUnless(RUNNABLE and fake_vrclient.available(), NEEDS + ", the OpenVR SDK checkout and g++")
class SignalTests(DeviceModeCase):
    """Signals during a device run on ``--fixed-hud`` against the fake runtime: the report is always the run's own."""
    LONG = {"fps": 5, "max_seconds": 20, "max_frames": 100}

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, cls.log = fake_vrclient.runtime(Path(cls.directory.name) / "vr")

    def setUp(self):
        super().setUp()
        self.log.unlink(missing_ok=True)
        environment = mock.patch.dict(os.environ, self.runtime_env)
        environment.start()
        self.addCleanup(environment.stop)

    def camera_line(self, record):
        return ["--camera", "--allow-camera-input", "--allow-hud-output", "--scope-record", record, "--manifest",
                self.path, "--seconds", "20", "--step", "L-D4", "--names-only", "--orientation", "identity",
                "--target-label", "bottle"]

    def assert_a_real_cancelled_run(self, code, report, record, number):
        self.assertEqual((code, report["status"], report["reason"], report["command"]["exit_code"],
                          report["command"]["refusal"]), (128 + number, "cancelled", "signal", 128 + number, None))
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["consumed"],
                          report["scope_record"]["run_id"]), ("granted", True, record["run_id"]))
        self.assertIsNotNone(report["bridge"])
        self.assertEqual((report["bridge"]["final_report"]["mode"], report["bridge"]["final_report"]["exit_code"],
                          report["cleanup"]["bridge_ok"]), ("--fixed-hud", 0, True))
        calls = [call["call"] for call in fake_vrclient.calls(self.log)]
        self.assertEqual(calls[-3:], ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
        self.assertEqual({name: report[name] for name in gates.claims()}, ALL_CLOSED)

    def run_signalled(self, line, after, number=signal.SIGINT, repeat=1, to_bridge=False):
        import threading
        threads = threading.active_count()
        # A signal the timer sends after the command has returned must not reach the test runner's own handler.
        for item in (signal.SIGINT, signal.SIGTERM, signal.SIGQUIT):
            signal.signal(item, lambda number, frame: None)
        handlers = {item: signal.getsignal(item) for item in (signal.SIGINT, signal.SIGTERM, signal.SIGQUIT)}
        with mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()):
            if to_bridge:
                with self.terminal_signal(after, number, repeat):
                    result = run_main(line, Terminal())
            else:
                def send():
                    for index in range(repeat):
                        os.kill(os.getpid(), number)
                        time.sleep(0.06)
                timer = threading.Timer(after, send)
                timer.start()
                try:
                    result = run_main(line, Terminal())
                finally:
                    timer.cancel()
                    timer.join()
        self.assertEqual(threading.active_count(), threads)  # Nothing of the run outlives it.
        self.assertEqual({item: signal.getsignal(item) for item in handlers}, handlers)
        return result

    def test_any_number_of_signals_leave_the_camera_runs_own_report(self):
        for name, number, repeat, after in (("two SIGINTs 60 ms apart", signal.SIGINT, 2, 2.0),
                                            ("two SIGTERMs", signal.SIGTERM, 2, 2.0),
                                            # Ctrl-\\ four seconds in: a SIGTERM, not a core dump without teardown.
                                            ("one SIGQUIT", signal.SIGQUIT, 1, 4.0),
                                            ("five SIGINTs", signal.SIGINT, 5, 2.0)):
            path, record = self.staged("L-D4")
            self.log.unlink(missing_ok=True)
            with self.subTest(case=name):
                code, report, _ = self.run_signalled(self.camera_line(path), after, number, repeat)
                self.assert_a_real_cancelled_run(code, report, record, number)
                self.assertGreater(report["frames"]["sent"], 0)  # Uploads were made, and the report says so.
                self.assertIsNotNone(report["source"])
                self.assertEqual(report["cleanup"]["ok"], True)

    def test_after_two_different_signals_the_exit_code_names_the_first(self):
        # The first lands while the helper's supervision holds the handlers; the run's own list still starts with it.
        import threading
        path, record = self.staged("L-D4")
        for item in (signal.SIGINT, signal.SIGTERM):
            signal.signal(item, lambda number, frame: None)

        def send():
            os.kill(os.getpid(), signal.SIGTERM)
            time.sleep(0.3)
            os.kill(os.getpid(), signal.SIGINT)
        timer = threading.Timer(2.0, send)
        with mock.patch.object(camera_hud, "create_detector", return_value=camera_hud.ValidationDetector()):
            timer.start()
            try:
                code, report, _ = run_main(self.camera_line(path), Terminal())
            finally:
                timer.cancel()
                timer.join()
        self.assertEqual((code, report["status"], report["command"]["exit_code"]),
                         (128 + signal.SIGTERM, "cancelled", 128 + signal.SIGTERM))

    def test_a_signal_during_the_bridges_start_is_a_cancelled_run_with_a_clean_bridge(self):
        # Nothing was shown and the bridge retired on the same signal: cancelled, never error (finding 3 of L23).
        # The fake runtime's CreateOverlay is slowed so that the signal lands while the bridge is still starting.
        with mock.patch.dict(os.environ, {"FAKE_VR_CreateOverlay_DELAY_MS": "2500"}):
            for number in (signal.SIGINT, signal.SIGTERM):
                path, record = self.staged("L-D4")
                self.log.unlink(missing_ok=True)
                with self.subTest(mode="camera", signal=number):
                    code, report, _ = self.run_signalled(self.camera_line(path), 1.0, number, to_bridge=True)
                    self.assertEqual((code, report["status"], report["reason"], report["frames"]["sent"]),
                                     (128 + number, "cancelled", "signal", 0))
                    self.assertEqual(report["cleanup"]["ok"], True)
                path, record = self.staged("L-D3")
                line = ["--synthetic-rows", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                        "--seconds", "20", "--stops", "1", "--stop-seconds", "2"]
                with self.subTest(mode="synthetic_rows", signal=number):
                    code, report, _ = self.run_signalled(line, 1.0, number, to_bridge=True)
                    self.assertEqual((code, report["status"], report["reason"]), (128 + number, "cancelled", "signal"))
                    self.assertEqual((report["end"]["bridge_left_on_stop"], report["cleanup"]["ok"]), (True, True))

    def test_a_signal_before_the_helper_is_driven_still_ends_with_the_runs_own_report(self):
        # During the record's verification and the bridge's start: the stage has not reached the helper yet.
        path, record = self.staged("L-D4")
        code, report, _ = self.run_signalled(self.camera_line(path), 0.05, signal.SIGINT, 2)
        self.assertEqual((code, report["status"], report["reason"], report["report_kind"]),
                         (130, "cancelled", "signal", "camera_hud_stage"))
        self.assertEqual((report["scope_record"]["run_id"], report["command"]["confirmation"]),
                         (record["run_id"], "operator_terminal"))
        self.assertIsNotNone(report["frames"])
        self.assertIsNotNone(report["scope_record"]["status"])

    def test_a_terminals_ctrl_c_is_a_cancelled_run_with_a_clean_bridge_in_both_modes(self):
        # The signal reaches the bridge as well as this process, as a terminal sends it to the foreground group:
        # the bridge retires and exits 0 by itself while this side is still writing.
        for attempt in range(3):
            path, record = self.staged("L-D4")
            self.log.unlink(missing_ok=True)
            with self.subTest(mode="camera", attempt=attempt):
                code, report, _ = self.run_signalled(self.camera_line(path), 2.0, to_bridge=True)
                self.assert_a_real_cancelled_run(code, report, record, signal.SIGINT)
                self.assertEqual(report["cleanup"]["ok"], True)
                if report["bridge"]["error"] is not None:  # The write failed because the bridge had already left.
                    self.assertIs(report["end"]["bridge_left_on_signal"], True)
        for attempt in range(3):
            path, record = self.staged("L-D3")
            self.log.unlink(missing_ok=True)
            line = ["--synthetic-rows", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                    "--seconds", "20", "--stops", "1", "--stop-seconds", "2"]
            with self.subTest(mode="synthetic_rows", attempt=attempt):
                code, report, _ = self.run_signalled(line, 1.5, to_bridge=True)
                self.assertEqual((code, report["status"], report["reason"], report["cleanup"]),
                                 (130, "cancelled", "signal", {"bridge_ok": True, "ok": True}))
                self.assertEqual(report["bridge"]["final_report"]["exit_code"], 0)
                if report["bridge"]["error"] is not None:
                    self.assertIs(report["end"]["bridge_left_on_stop"], True)

    def test_a_terminals_ctrl_backslash_is_a_cancelled_run_with_the_tile_taken_down(self):
        # SIGQUIT to this process and to the bridge, four seconds in: no core dump, no lost report, a HideOverlay.
        path, record = self.staged("L-D4")
        code, report, _ = self.run_signalled(self.camera_line(path), 4.0, signal.SIGQUIT, to_bridge=True)
        self.assert_a_real_cancelled_run(code, report, record, signal.SIGQUIT)
        self.assertEqual((code, report["cleanup"]["ok"]), (131, True))

    def run_on_a_terminal(self, line, report_path, act, window=False):
        """The command as the foreground job of an interactive shell on a pseudo-terminal, as an operator runs it.

        The command runs in its own interpreter against this fixture (``scope.ROOT``, the package versions, a
        stand-in detector). Once the fake runtime shows the tile, ``act(master, shell)`` does what the operator
        did (closes the terminal, types Ctrl-Z). Returns ``(report, calls, pid)`` once the report is written;
        ``pid`` is the command's process, which must be gone by then.

        With ``window`` the command runs ``--window`` offscreen: the real ``run_window`` with its signal handlers,
        the window's pages clicked through to Start as a wearer would (short dwell times), and its workers run
        against this fixture too (a display worker in its own session; a paired run's camera worker in the
        terminal's process group, as on the Frame).
        """
        import pty
        import select
        pid_file = self.out / f"{report_path.stem}.pid"
        driver = self.out / f"{report_path.stem}-driver.py"
        driver.write_text(
            "import os, sys\nfrom pathlib import Path\nfrom unittest import mock\n"
            f"sys.path.insert(0, {str(ROOT)!r})\nsys.path.insert(0, {str(ROOT / 'tests')!r})\n"
            f"Path({str(pid_file)!r}).write_text(str(os.getpid()))\n"
            "from sightcircuit.runtime import manifest, scope\nfrom sightcircuit.commands import camera_hud\n"
            "from test_checkpoint_manifest import fake_version\n"
            f"with mock.patch.object(scope, 'ROOT', Path({str(self.root)!r})), "
            "mock.patch.object(manifest.metadata, 'version', side_effect=fake_version), "
            f"mock.patch.object(manifest, 'pacman_local_databases', lambda config=None: (Path({str(self.pacman)!r}),)), "
            "mock.patch.object(manifest, 'pacman_query', lambda name, timeout=None: (None, 'pacman_unavailable')), "
            "mock.patch.object(camera_hud, 'create_detector', return_value=camera_hud.ValidationDetector()):\n"
            "    sys.exit(camera_hud.main(sys.argv[1:]))\n")
        if window:
            source = driver.read_text()
            if "--camera-report" in map(str, line):  # A paired run: its camera half checks the real detector's classes.
                source = source.replace(", mock.patch.object(camera_hud, 'create_detector', return_value="
                                        "camera_hud.ValidationDetector())", "")
            # The display worker: the same fixture, then the command's own worker entry.
            worker = self.out / f"{report_path.stem}-worker.py"
            worker.write_text(source.replace(f"Path({str(pid_file)!r}).write_text(str(os.getpid()))\n", ""))
            clicks = (
                "from sightcircuit.hud import display_window\n"
                "real_create = display_window.create_window\n"
                "def create(config, **options):\n"
                "    config.guard_seconds, config.start_dwell_seconds = 0.05, 0.1\n"
                f"    config.worker_command = [sys.executable, {str(worker)!r}, camera_hud.WINDOW_WORKER_FLAG]\n"
                "    window = real_create(config, **options)\n"
                "    from PySide6 import QtCore\n"
                "    steps = [display_window.TEXT_COLOUR_STABLE, *[display_window.TEXT_NEXT] * (len(config.notices) - 1),\n"
                "             display_window.TEXT_START]\n"
                "    def tick():\n"
                "        if not steps:\n"
                "            marker = os.environ.get('TEST_CLICK_STOP_AFTER')\n"
                "            stop = window.buttons[display_window.TEXT_STOP]\n"
                "            if marker and Path(marker).exists() and stop.isVisible() and stop.isEnabled():\n"
                "                stop.click()\n"
                "                os.environ.pop('TEST_CLICK_STOP_AFTER')\n"
                "            return\n"
                "        bar = window.notice_area.verticalScrollBar()\n"
                "        bar.setValue(bar.maximum())\n"
                "        button = window.buttons[steps[0]]\n"
                "        if button.isVisible() and button.isEnabled():\n"
                "            button.click()\n"
                "            steps.pop(0)\n"
                "    window.test_clicks = QtCore.QTimer(window)\n"
                "    window.test_clicks.timeout.connect(tick)\n"
                "    window.test_clicks.start(50)\n"
                "    return window\n"
                "display_window.create_window = create\n")
            driver.write_text(source.replace("from test_checkpoint_manifest import fake_version\n",
                                             "from test_checkpoint_manifest import fake_version\n" + clicks))
        environment = dict(os.environ, PS1="$ ", TERM="dumb", QT_QPA_PLATFORM="offscreen")
        shell, master = pty.fork()
        if shell == 0:  # The child: a login-free interactive shell that owns the terminal (job control on).
            os.execvpe("bash", ["bash", "--norc", "--noprofile", "-i"], environment)
        seen = b""

        def read_until(needle, seconds):
            nonlocal seen
            deadline = time.monotonic() + seconds
            while needle not in seen and time.monotonic() < deadline:
                if select.select([master], [], [], 0.1)[0]:
                    try:
                        seen += os.read(master, 65536)
                    except OSError:
                        break
            return needle in seen
        try:
            command = " ".join([sys.executable, str(driver), *map(str, line), "--report", str(report_path)])
            os.write(master, command.encode() + b"\n")
            if not window:  # The window's Start is clicked by the driver; the terminal asks nothing.
                self.assertTrue(read_until(b"Typing yes", 60), seen[-2000:])
                os.write(master, b"yes\n")
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline and not (self.log.exists() and "ShowOverlay" in self.log.read_text()):
                read_until(b"\x00", 0.1)
            self.assertTrue(self.log.exists() and "ShowOverlay" in self.log.read_text(), seen[-3000:])
            time.sleep(0.5)  # A few updates on the panel.
            act(master, shell)
            # The terminal goes on being read, as a real one is, until the command has gone: the command prints its
            # report after writing it, and a report larger than the terminal's buffer (about 19 KB unread) would
            # otherwise hold the command in that print however cleanly the run ended.
            def drain():
                try:
                    read_until(b"\x00", 0.05)
                except (OSError, ValueError):  # The terminal was closed (the hang-up): nothing is left to read.
                    time.sleep(0.05)
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline and not report_path.exists():
                drain()
            self.assertTrue(report_path.exists(), seen[-2000:])
            pid = int(pid_file.read_text())
            for _ in range(100):
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    break
                drain()
            return json.loads(report_path.read_text()), [call["call"] for call in fake_vrclient.calls(self.log)], pid
        finally:
            with contextlib.suppress(OSError):
                os.close(master)
            with contextlib.suppress(ProcessLookupError):
                os.kill(shell, signal.SIGKILL)
            with contextlib.suppress(ChildProcessError):
                os.waitpid(shell, 0)

    def assert_a_terminal_run_ended_cleanly(self, report, calls, pid, number):
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"]),
                         ("cancelled", "signal", 128 + number), report.get("command"))
        self.assertEqual(calls[-3:], ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
        self.assertEqual(report["cleanup"]["ok"], True)
        with self.assertRaises(ProcessLookupError):  # Nothing of the run is left, stopped or running.
            os.kill(pid, 0)

    def test_closing_the_terminal_of_a_displayed_run_takes_the_tile_down_and_cancels_it(self):
        # The hang-up goes to the whole foreground group: the command and the bridge. Both take it like SIGTERM.
        def close_terminal(master, shell):
            os.close(master)
        for name, step, line in (("rows", "L-D3", ["--synthetic-rows", "--allow-hud-output", "--seconds", "20",
                                                    "--stops", "1", "--stop-seconds", "2"]),
                                 ("camera", "L-D4", None)):
            path, record = self.staged(step)
            self.log.unlink(missing_ok=True)
            line = (self.camera_line(path) if line is None else
                    [*line, "--scope-record", path, "--manifest", self.path])
            with self.subTest(mode=name):
                report, calls, pid = self.run_on_a_terminal(line, self.out / f"hangup-{name}.json", close_terminal)
                self.assert_a_terminal_run_ended_cleanly(report, calls, pid, signal.SIGHUP)
                if name == "rows":
                    self.assertEqual(report["bridge"]["final_report"]["exit_code"], 0)

    def test_ctrl_z_during_a_displayed_run_ends_it_with_the_tile_down_and_nothing_stopped(self):
        # Ctrl-Z sends SIGTSTP to the foreground group. The command takes it as a stop; the bridge ignores it, so it
        # is still running to take the tile down. No process is left stopped and the report is written.
        def ctrl_z(master, shell):
            os.write(master, b"\x1a")
        path, record = self.staged("L-D4")
        self.log.unlink(missing_ok=True)
        report, calls, pid = self.run_on_a_terminal(self.camera_line(path), self.out / "suspend-camera.json", ctrl_z)
        self.assert_a_terminal_run_ended_cleanly(report, calls, pid, signal.SIGTSTP)
        self.assertEqual(report["bridge"]["final_report"]["exit_code"], 0)

    def assert_nothing_left(self, pid):
        """No process of the run is left, running or stopped (review of #150, F4): the command itself; any process in
        its process group (the job the shell made of it, which holds the camera half's worker); and any process
        whose command line names the fixture's base directory (the display worker in its own session, the bridge,
        the helper and the watcher, all run from the fixture's checkout or its out directory)."""
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)
        base = str(self.out.parent)
        # A bounded wait for the list to empty (a process that has just ended may still be listed for a moment, a
        # zombie of the job's group among them); one that stays, zombie or not, is a failure.
        deadline = time.monotonic() + 5
        while True:
            listed = subprocess.run(["ps", "-eo", "pid=,pgid=,stat=,args="], capture_output=True, text=True).stdout
            left = []
            for line in listed.splitlines():
                fields = line.split(None, 3)
                if len(fields) < 4 or int(fields[0]) == os.getpid():
                    continue
                if int(fields[1]) == pid or base in fields[3]:
                    left.append(line.strip())
            if not left or time.monotonic() > deadline:
                break
            time.sleep(0.1)
        self.assertEqual(left, [])

    def test_ctrl_z_on_the_terminal_of_a_window_ends_the_run_with_the_panel_down(self):
        # Review of L12's third review, item 1: the window takes SIGTSTP as SIGTERM. Before, Ctrl-Z suspended the
        # window process while the display worker, in a session of its own, kept the panel up to its bound.
        def ctrl_z(master, shell):
            os.write(master, b"\x1a")
        path, _ = self.staged("L-D3", hud_config=camera_stage.box_layout())
        self.log.unlink(missing_ok=True)
        line = ["--synthetic-boxes", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                "--seconds", "20", "--stops", "1", "--stop-seconds", "2", "--window"]
        report_path = self.out / "suspend-boxes-window.json"
        report, calls, pid = self.run_on_a_terminal(line, report_path, ctrl_z, window=True)
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"],
                          report["window"]["ended_by"]),
                         ("cancelled", "signal", 128 + signal.SIGTSTP, "signal"), report.get("command"))
        self.assertEqual(calls[-3:], ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])  # The paced take-down.
        self.assertEqual(report["cleanup"]["ok"], True)
        self.assertNotEqual(report["status"], "completed")
        self.assert_nothing_left(pid)

    @unittest.skipUnless(SEED_IMAGES, "Needs the seed picture (scripts/evaluate_detectors.py --fetch)")
    def test_ctrl_z_on_the_terminal_of_a_paired_window_ends_both_halves_with_both_reports(self):
        # The canary: the display worker in its own session, the camera half's worker in the terminal's group. Both
        # end: the window on its SIGTSTP, the camera worker by its own path, and both reports are saved. Ctrl-Z is
        # typed once the camera helper's export is under way (its stand-in's ready marker), so the case is the one it
        # names: a Ctrl-Z at the helper's own start, before it is armed, is ended by its supervision with a forced
        # termination, whose cleanup is truthfully unconfirmed, a phase this case does not test.
        ready = self.out / "camera-ready.marker"

        def ctrl_z(master, shell):
            deadline = time.monotonic() + 30
            while not ready.exists() and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertTrue(ready.exists(), "the camera half's export never started")
            time.sleep(0.3)  # A few frames into the export.
            os.write(master, b"\x1a")
        path, _ = self.staged("L-D2", hud_config=camera_stage.box_layout())
        self.log.unlink(missing_ok=True)
        camera_report = self.out / "suspend-canary-camera.json"
        line = ["--synthetic-picture", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                "--seconds", "130", "--window", "--allow-camera-input", "--camera-report", camera_report,
                "--camera-region", "0.19,0.33,0.83,0.97", "--camera-rotation", "90"]
        report_path = self.out / "suspend-canary-window.json"
        with mock.patch.dict(os.environ, {"FAKE_CAMERA_READY_FILE": str(ready)}):
            report, calls, pid = self.run_on_a_terminal(line, report_path, ctrl_z, window=True)
        self.assertEqual((report["status"], report["command"]["exit_code"], report["window"]["ended_by"]),
                         ("cancelled", 128 + signal.SIGTSTP, "signal"), report.get("command"))
        self.assertEqual(calls[-3:], ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
        paired = report["window"]["paired"]
        self.assertTrue(paired["camera_report"]["saved"])
        saved = json.loads(camera_report.read_text())
        self.assertEqual((saved["status"], saved["cleanup_ok"]), ("cancelled", True), json.dumps(
            {name: saved.get(name) for name in ("reason", "signal", "phase", "error", "exit_code", "capture")},
            default=str)[:4000])
        self.assert_nothing_left(pid)

    @unittest.skipUnless(SEED_IMAGES, "Needs the seed picture (scripts/evaluate_detectors.py --fetch)")
    def test_an_ending_while_the_camera_helper_is_launched_but_not_ready(self):
        # Review of #150, G7: between the camera helper's launch and its ready packet (held there by its stand-in), a
        # Ctrl-Z, a Ctrl-C or the window's Stop: the display half comes down paced and nothing is left, and the camera
        # report says truthfully that the helper's cleanup is unconfirmed (it was ended before it was ready, by its
        # supervision, and its process tree was reaped). The behaviour is main's; this pins it.
        endings = {"ctrl-z": b"\x1a", "ctrl-c": b"\x03", "stop": None}
        for name, key in endings.items():
            with self.subTest(ending=name):
                launched = self.out / f"launched-{name}.marker"
                path, _ = self.staged("L-D2", hud_config=camera_stage.box_layout())
                self.log.unlink(missing_ok=True)
                camera_report = self.out / f"launch-{name}-camera.json"
                line = ["--synthetic-picture", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                        "--seconds", "130", "--window", "--allow-camera-input", "--camera-report", camera_report,
                        "--camera-region", "0.19,0.33,0.83,0.97", "--camera-rotation", "90"]

                def act(master, shell, key=key, launched=launched):
                    deadline = time.monotonic() + 30
                    while not launched.exists() and time.monotonic() < deadline:
                        time.sleep(0.02)
                    self.assertTrue(launched.exists(), "the camera helper was never launched")
                    if key is not None:
                        time.sleep(0.2)
                        os.write(master, key)
                        return
                    # Stop (clicked by the driver at the marker): the run ends and the window moves on to the pages
                    # after it, which wait for the wearer; once the panel is down, a Ctrl-C leaves them with the report.
                    deadline = time.monotonic() + 30
                    while time.monotonic() < deadline and not (
                            self.log.exists() and "DestroyOverlay" in self.log.read_text()):
                        time.sleep(0.05)
                    time.sleep(1.0)
                    os.write(master, b"\x03")
                environment = {"FAKE_CAMERA_LAUNCH_FILE": str(launched), "FAKE_CAMERA_LAUNCH_HOLD_SECONDS": "8"}
                if key is None:
                    environment["TEST_CLICK_STOP_AFTER"] = str(launched)
                with mock.patch.dict(os.environ, environment):
                    report, calls, pid = self.run_on_a_terminal(line, self.out / f"launch-{name}-window.json", act,
                                                                window=True)
                self.assertEqual(calls[-3:], ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])  # Paced down.
                saved = json.loads(camera_report.read_text())
                supervision = saved["capture"]["supervision"]
                # (``worker_armed`` is always false for the camera helper, whose trampoline closes the arm
                # descriptor: it tells nothing here. The forced termination does.)
                self.assertEqual((saved["cleanup_ok"], supervision["worker_forced_termination"],
                                  supervision["worker_tree_reaped"], saved["capture"]["stream"]["refusal"]["reason"]),
                                 (False, True, True, "stream_ended_without_ready"), json.dumps(supervision)[:600])
                self.assertTrue(report["window"]["paired"]["camera_report"]["saved"])
                self.assert_nothing_left(pid)

    @unittest.skipUnless(SEED_IMAGES, "Needs the seed picture (scripts/evaluate_detectors.py --fetch)")
    def test_an_early_hang_up_to_a_paired_window_is_the_camera_runs_cancellation(self):
        # J2: a closed terminal sends the hang-up to the whole group, so the camera worker takes it and the window's
        # Stop follows at once. The camera worker is held while its watch arms (a watcher that never says ready; its
        # pid file the marker) when the terminal is closed: the camera report is ``cancelled``/``signal``/1 every time,
        # never ``stopped`` with the signal beside it.
        for attempt in range(3):
            with self.subTest(attempt=attempt):
                watcher_pid = self.out / f"hang-up-watcher-{attempt}.pid"
                path, _ = self.staged("L-D2", hud_config=camera_stage.box_layout())
                self.log.unlink(missing_ok=True)
                camera_report = self.out / f"hang-up-{attempt}-camera.json"
                line = ["--synthetic-picture", "--allow-hud-output", "--scope-record", path, "--manifest", self.path,
                        "--seconds", "130", "--window", "--allow-camera-input", "--camera-report", camera_report,
                        "--camera-region", "0.19,0.33,0.83,0.97", "--camera-rotation", "90"]

                def close_terminal(master, shell, watcher_pid=watcher_pid):
                    deadline = time.monotonic() + 30
                    while not watcher_pid.exists() and time.monotonic() < deadline:
                        time.sleep(0.02)
                    self.assertTrue(watcher_pid.exists(), "the camera half's watch never began to arm")
                    time.sleep(0.2)
                    os.close(master)
                with mock.patch.dict(os.environ, {"FAKE_PRESENCE_SCENARIO": "noready",
                                                  "FAKE_PRESENCE_PID_FILE": str(watcher_pid)}):
                    report, calls, pid = self.run_on_a_terminal(line, self.out / f"hang-up-{attempt}-window.json",
                                                                close_terminal, window=True)
                saved = json.loads(camera_report.read_text())
                self.assertEqual((saved["status"], saved["reason"], saved["signal"], saved["exit_code"]),
                                 ("cancelled", "signal", int(signal.SIGHUP), 128 + int(signal.SIGHUP)),
                                 json.dumps({name: saved.get(name) for name in ("reason", "signal_recorded")}))
                self.assertNotIn("signal_recorded", saved)
                self.assert_nothing_left(pid)

    def test_a_bridge_failure_without_a_signal_is_still_an_error(self):
        path, _ = self.staged("L-D4")
        report = self.bridge_killed_from_outside(lambda: self.camera(
            self.camera_scope(path, seconds=20, step="L-D4"), **{"detector_factory": camera_hud.ValidationDetector}),
            signal.SIGINT)
        # The bridge left cleanly, but nothing signalled this run: it is not excused as a cancellation.
        self.assertNotEqual(report["status"], "cancelled")
        self.assertIs(report["end"]["bridge_left_on_signal"], False)

    def test_a_bridge_ended_from_outside_that_retired_paced_is_cleaned_up_in_a_run_that_is_still_an_error(self):
        # Review of L12's third review, item 6: ``cleanup.bridge_ok`` says the bridge's teardown is confirmed, which a
        # paced retirement of its own confirms; it says nothing of why the run ended. Before, a bridge ended by SIGTERM
        # from outside gave ``cleanup.ok`` false although its own final report said cleanup_ok and exit 0.
        for number in (signal.SIGTERM, signal.SIGINT):
            path, _ = self.staged("L-D4")
            self.log.unlink(missing_ok=True)
            with self.subTest(signal=number):
                report = self.bridge_killed_from_outside(
                    lambda: self.camera(self.camera_scope(path, seconds=20, step="L-D4")), number)
                final = report["bridge"]["final_report"]
                self.assertEqual((final["exit_code"], final["cleanup_ok"]), (0, True))
                self.assertEqual([call["call"] for call in fake_vrclient.calls(self.log)][-3:],
                                 ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
                self.assertEqual((report["cleanup"]["source_ok"], report["cleanup"]["bridge_ok"],
                                  report["cleanup"]["ok"]), (True, True, True))
                self.assertEqual(report["status"], "error")  # Nothing signalled the run: the bridge's leaving fails it.
                self.assertIs(report["end"]["bridge_left_on_signal"], False)
                self.assertIs(report["end"]["bridge_ended_first"], True)

    def bridge_killed_from_outside(self, run, number=signal.SIGTERM):
        """``run()`` with every bridge it launches sent ``number`` from outside once that bridge has made its first
        upload to the fake runtime: it is then up and in its run, however soon or late this host gets it there (a
        fixed time from the start could find no bridge launched yet, and signal nothing)."""
        import threading
        real, bridges, finished, signalled = subprocess.Popen, [], threading.Event(), set()

        def launch(arguments, *more, **options):
            launched_ns = time.monotonic_ns()
            process = real(arguments, *more, **options)
            if "--fixed-hud" in list(map(str, arguments)):
                bridges.append((process, launched_ns))
            return process

        def signal_each_once_it_uploads():
            while not finished.wait(0.02):
                uploads = logged_uploads(self.log)
                for process, launched_ns in list(bridges):
                    if process.pid not in signalled and any(start_ns > launched_ns for start_ns in uploads):
                        signalled.add(process.pid)
                        process.send_signal(number)
        watcher = threading.Thread(target=signal_each_once_it_uploads, daemon=True)
        with mock.patch.object(subprocess, "Popen", side_effect=launch):
            watcher.start()
            try:
                report = run()
            finally:
                finished.set()
                watcher.join()
        self.assertTrue(signalled, "no bridge the run launched made an upload, so none was signalled")
        return report

    def test_each_cleanup_block_counts_a_bridge_ended_from_outside_that_retired_paced(self):
        # Review of #150, F6: every site that states ``cleanup.bridge_ok`` reads ``camera_stage.bridge_cleanup_ok``:
        # the synthetic driver's own report (the teardown check's path) and the command's two fallback blocks (a run
        # whose report does not fit its schema keeps the cleanup the command worked out).
        from sightcircuit.hud import synthetic_rows as rows
        path, _ = self.staged("L-D3")
        report = self.bridge_killed_from_outside(lambda: camera_hud.run_synthetic_rows(
            8, stops=1, stop_seconds=2.0, run_scope=self.rows_scope(path), confirmed=True))
        self.assertEqual((report["status"], report["bridge"]["final_report"]["exit_code"],
                          report["bridge"]["final_report"]["cleanup_ok"]), ("error", 0, True))
        self.assertEqual((report["cleanup"]["bridge_ok"], report["cleanup"]["ok"]), (True, True))  # synthetic_rows
        invalid = ValueError(f"{camera_hud.REPORT_INVALID}: stand-in")
        path, _ = self.staged("L-D3")
        with mock.patch.object(rows.SyntheticRows, "report", side_effect=invalid):
            report = self.bridge_killed_from_outside(lambda: camera_hud.run_synthetic_rows(
                8, stops=1, stop_seconds=2.0, run_scope=self.rows_scope(path), confirmed=True))
        self.assertEqual((report["reason"], report["cleanup"]), (camera_hud.REPORT_INVALID, {"bridge_ok": True, "ok": True}))
        path, _ = self.staged("L-D4")
        with mock.patch.object(camera_hud.CameraHudStage, "report", side_effect=invalid):
            report = self.bridge_killed_from_outside(lambda: self.camera(self.camera_scope(path, seconds=20,
                                                                                            step="L-D4")))
        self.assertEqual((report["reason"], report["cleanup"]["bridge_ok"], report["cleanup"]["ok"]),
                         (camera_hud.REPORT_INVALID, True, True))  # run_camera's own block


class LoggedUploadsTests(unittest.TestCase):
    """``logged_uploads``, which ``bridge_killed_from_outside`` polls while the fake runtime writes its log."""

    def test_a_last_line_still_being_written_is_read_once_it_is_complete(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "calls.jsonl"
            self.assertEqual(logged_uploads(log), [])  # No log yet: nothing uploaded.
            first = json.dumps({"call": "CreateOverlay", "start_ns": 1, "end_ns": 2})
            second = json.dumps({"call": "SetOverlayRaw", "start_ns": 3, "end_ns": 4, "ok": True})
            log.write_text(first + "\n" + second[:20])
            self.assertEqual(logged_uploads(log), [])  # The upload's line is half-written: not read yet, no error.
            log.write_text(first + "\n" + second + "\n")
            self.assertEqual(logged_uploads(log), [3])
            log.write_text(first + "\n" + second[:-1] + "\n")  # A complete line that is not JSON still fails.
            with self.assertRaises(ValueError):
                logged_uploads(log)


class BridgeCleanupTableTests(unittest.TestCase):
    """Review of #150, F7: ``bridge_cleanup_ok`` is true for a bridge's own clean retirement only when everything
    ``cleanup_confirmed`` asks holds except this side's stop; every other way a bridge can end first is false."""

    def client(self, **changes):
        import types
        fields = dict(error="[Errno 32] Broken pipe", writer_lost_bridge=True, layout_confirmed=True,
                      validation_only=False, bridge_mode=lambda: "fixed_hud")
        fields.update(changes)
        return types.SimpleNamespace(**fields)

    def report(self, native=None, **changes):
        final = {"exit_code": 0, "cleanup_ok": True, "mode": "fixed_hud", "hide_returned_ok": True,
                 "clear_texture_returned_ok": True, "destroy_returned_ok": True}
        final.update(native or {})
        report = {"cleanup_confirmed": False, "stop_requested": False, "worker_reaped": True, "worker_exit_code": 0,
                  "forced_termination": False, "transport_threads_stopped": True, "native_report": final}
        report.update(changes)
        return report

    @unittest.skipUnless(NUMPY_CV2, "Needs NumPy and OpenCV")
    def test_every_way_a_bridge_can_end_first(self):
        from sightcircuit.hud.camera_stage import bridge_cleanup_ok
        self.assertIs(bridge_cleanup_ok(self.report(), self.client()), True)  # Ended from outside, retired paced.
        self.assertIs(bridge_cleanup_ok(self.report(cleanup_confirmed=True), self.client(error=None)), True)
        cases = {
            "transport thread still running": (self.report(transport_threads_stopped=False), self.client()),
            "another layout": (self.report(), self.client(layout_confirmed=False)),
            "layout never compared": (self.report(), self.client(layout_confirmed=None)),
            "killed (SIGKILL)": (self.report(worker_exit_code=-9, native_report=None), self.client()),
            "aborted": (self.report(worker_exit_code=-6), self.client()),
            "non-zero exit": (self.report(worker_exit_code=1, native={"exit_code": 1}), self.client()),
            "exit 0 without a final report": (self.report(native_report=None), self.client()),
            "its cleanup false": (self.report(native={"cleanup_ok": False}), self.client()),
            "destroy not confirmed": (self.report(native={"destroy_returned_ok": False}), self.client()),
            "forced termination": (self.report(forced_termination=True), self.client()),
            "not reaped": (self.report(worker_reaped=False), self.client()),
            "mode mismatch": (self.report(native={"mode": "validation"}), self.client()),
            "stop requested": (self.report(stop_requested=True), self.client()),
            "a client error that is not the pipe": (self.report(), self.client(error="injected",
                                                                                writer_lost_bridge=False)),
        }
        for name, (report, client) in cases.items():
            with self.subTest(case=name):
                self.assertIs(bridge_cleanup_ok(report, client), False)


@unittest.skipUnless(RUNNABLE and fake_vrclient.available(), NEEDS + ", the OpenVR SDK checkout and g++")
class SlowBridgeTests(DeviceModeCase):
    """A bridge that takes six seconds to become ready: the helper's supervision waits for it."""
    DELAY_SECONDS = 6

    def install_binaries(self):
        real = self.bridge.with_name("real-bridge")
        shutil.copy2(DEFAULT_BRIDGE, real)
        self.bridge.write_text(f"#!/bin/sh\nsleep {self.DELAY_SECONDS}\nexec '{real}' \"$@\"\n")
        self.helper.write_text(fake_camera_export.SHEBANG_INSTALL.format(python=sys.executable, root=str(ROOT)))
        self.watcher.write_text(fake_presence_watcher.SHEBANG_INSTALL.format(python=sys.executable, root=str(ROOT)))
        scope_tests.ScopeCase.install_binaries(self)

    def test_a_slow_starting_bridge_does_not_end_the_run_after_the_record_is_spent(self):
        self.assertGreater(self.DELAY_SECONDS, camera_helper.ATTACH_SECONDS)  # Longer than the source's default.
        self.assertGreater(camera_hud.ATTACH_SECONDS, 8)  # The bridge's ready wait, with margin.
        with tempfile.TemporaryDirectory() as directory:
            env, _ = fake_vrclient.runtime(Path(directory) / "vr")
            path, record = self.staged("L-D4")
            limits = {"fps": 5, "max_seconds": 12, "max_frames": 60}
            report = camera_hud.run_camera(limits, run_scope=self.camera_scope(path, seconds=12), confirmed=True,
                                           detector_factory=camera_hud.ValidationDetector,
                                           client_env={**os.environ, **env})
        self.assertNotEqual(report["reason"], "camera_source_not_attached")
        self.assertEqual((report["status"], report["scope_record"]["consumed"], report["cleanup"]["ok"]),
                         ("completed", True, True))
        self.assertGreater(report["frames"]["acknowledged_presented"], 5)  # Frames were shown after the slow start.
        self.assertEqual(self.ledger(), [f"{record['run_id']}.json"])


if __name__ == "__main__":
    unittest.main()
