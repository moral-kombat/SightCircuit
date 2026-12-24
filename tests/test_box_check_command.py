"""``box_check``, the seventeenth command (work-order item L38): the mirror read beside the app, without hardware.

The measuring itself is ``tests/test_box_check.py``'s. Here: what the command refuses, what its worker hands to
``BoxCheck`` and when, how each way a run can end is reported, and that no picture can leave it.
"""
import ast
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import unittest
from unittest.mock import Mock, patch

from sightcircuit.commands import COMMANDS
from sightcircuit.detection import DETECTORS
from sightcircuit.frame import Detection, DetectionResult
from sightcircuit.hud.boxes import Alignment, parse_alignment
from sightcircuit.runtime import coredump
from sightcircuit.sources import mirror as acquisition
from sightcircuit.sources import mirror_device as device
from scripts import box_check as command

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = {"node": "/dev/fixture", "name": "SteamVR"}
DISCOVERY = {"status": "candidates_found", "candidates": [CANDIDATE]}
AVAILABLE = all(importlib.util.find_spec(name) for name in ("cv2", "numpy"))
WIDTH, HEIGHT, PADDING = 480, 270, 12  # SteamVR's shape, small; its rows are longer than their pixels.
ALIGNMENT = "1.05,1.1,0,0.055,0"


def scene(number):
    """Read ``number``'s picture, in RGB: a plain room, no two channels alike, and a thin cyan frame that moves."""
    import numpy as np

    y, x = np.mgrid[0:HEIGHT, 0:WIDTH]
    picture = np.stack((60 + x // 8, 70 + y // 4, 90 + (x + y) // 10), axis=-1).astype(np.uint8)
    left, top = 170 + number % 6, 90
    inside = picture[top + 2:top + 78, left + 2:left + 98].copy()
    picture[top:top + 80, left:left + 100] = (42, 240, 255)
    picture[top + 2:top + 78, left + 2:left + 98] = inside
    return picture


class FixtureMirror:
    """A mirror without hardware: ``scene``'s pictures in the channel order that ``fourcc`` names."""
    fourcc, closed = "RGB3", None  # ``closed`` is None until the source has been opened.

    def __init__(self, candidate):
        self.capabilities, self.number = {"driver": "fixture", "card": "SteamVR"}, 0
        stride = WIDTH * 3 + PADDING
        self.format = device.validate_format(WIDTH, HEIGHT, self.fourcc, stride, stride * HEIGHT)

    def open(self):
        type(self).closed = False

    def read_frame(self, _timeout):
        import numpy as np

        self.number += 1
        picture = scene(self.number)
        rows = np.full((HEIGHT, WIDTH * 3 + PADDING), 77, np.uint8)
        rows[:, :WIDTH * 3] = (picture if self.fourcc == "RGB3" else picture[..., ::-1]).reshape(HEIGHT, -1)
        return rows.tobytes()

    def close(self):
        type(self).closed = True


class FixtureDetector:
    """A recognizer with no files that sees one chair in every picture."""
    runtime, classes = "fixture", ("chair",)

    def __init__(self, name="fixture"):
        self.name = name

    def detect(self, _image, _threshold):
        return DetectionResult((Detection("chair", 0.9, (200, 170, 420, 350)),), 0.5)


class FailingDetector(FixtureDetector):
    def detect(self, _image, _threshold):
        raise RuntimeError("controlled detector failure")


class Recorder:
    """In ``BoxCheck``'s place: keeps what it is given."""

    def __init__(self, detector):
        self.detector, self.pictures, self.times, self.alignments = detector, [], [], []
        type(self).last = self

    def look(self, picture, at_s):
        self.pictures.append(picture.copy())
        self.times.append(at_s)

    def report(self, alignment=None):
        self.alignments.append(alignment)
        return {"pictures": len(self.pictures), "summary": [f"{len(self.pictures)} pictures."]}


def fixture_worker(job, seconds, outputs, progress, stop):
    """Supervised, in its own process: the command's worker on the fixture mirror, its detector a fixture too."""
    with patch.object(command, "create_detector", FixtureDetector):
        return command._worker(job, seconds, outputs, progress, stop, backend_factory=FixtureMirror)


def run_main(arguments):
    """``main(arguments)``: the exit code, what stdout and what stderr showed."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = command.main(arguments)
        except SystemExit as error:
            code = error.code
    return code, out.getvalue(), err.getvalue()


def leaves(value, path=()):
    """Every single value of a report, with the names that lead to it."""
    if isinstance(value, (dict, list)):
        for name, part in value.items() if isinstance(value, dict) else enumerate(value):
            yield from leaves(part, (*path, name))
    else:
        yield path, value


class CommandTests(unittest.TestCase):
    """What needs no picture: the command's place, its flags, and what it launches."""

    def test_it_is_the_seventeenth_command_with_a_wrapper_and_an_entry_point(self):
        import tomllib
        self.assertEqual((len(COMMANDS), COMMANDS[-1], COMMANDS[-2]), (17, "box_check", "camera_guide"))
        entry_points = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["scripts"]
        self.assertEqual(entry_points["sightcircuit-box-check"], "sightcircuit.commands.box_check:main")
        self.assertEqual(len(entry_points), 17)
        self.assertTrue((ROOT / "scripts/box_check.py").is_file())

    def test_without_capture_it_reads_metadata_and_loads_starts_and_opens_nothing(self):
        refuse = AssertionError("discovery only")
        with patch.object(command, "discover", return_value=DISCOVERY), \
                patch.object(command, "create_detector", side_effect=refuse), \
                patch.object(command, "launch", side_effect=refuse), \
                patch.object(acquisition, "NativeMirror", side_effect=refuse):
            code, shown, said = run_main([])
        report = json.loads(shown)
        self.assertEqual((code, report["exit_code"], report["status"], said), (0, 0, "discovery_only", ""))
        self.assertEqual((report["report_kind"], report["schema_version"], report["discovery"]),
                         ("steamvr_box_check", 1, DISCOVERY))
        self.assertEqual((report["images_saved"], report["display_started"], report["overlay_requested"]),
                         (False, False, False))
        self.assertEqual({name: report[name] for name in coredump.FIELDS}, coredump.status())

    def test_the_wrapper_runs_from_the_checkout(self):
        done = subprocess.run([sys.executable, str(ROOT / "scripts/box_check.py")], capture_output=True, text=True,
                              timeout=60)
        self.assertEqual((done.returncode, json.loads(done.stdout)["status"]), (0, "discovery_only"), done.stderr)

    def test_every_other_flag_needs_capture(self):
        for arguments in (["--device", "/dev/fixture"], ["--seconds", "30"], ["--detector", "yolox-nano"],
                          ["--alignment", ALIGNMENT], ["--alignment", ""]):
            with self.subTest(arguments=arguments), \
                    patch.object(command, "discover", side_effect=AssertionError("parsed first")):
                code, shown, said = run_main(arguments)
                self.assertEqual((code, shown), (2, ""))
                self.assertIn("--device, --seconds, --detector and --alignment require --capture", said)

    def test_values_out_of_bounds_are_refused_before_anything_is_looked_for(self):
        numbers, limits = "--alignment needs five numbers", "--alignment: scales are 0.25 to 4, offsets -1 to 1"
        cases = [("--seconds", value, "--seconds") for value in ("0", "61", "-1", "2.5", "nan")]
        cases += [("--detector", "unknown", "--detector")]
        cases += [("--alignment", value, numbers) for value in
                  ("", "1,1,0,0", "1,1,0,0,0,0", "1,1,0,0,inf", "1,1,0,0,90.5", "a,b,c,d,e")]
        cases += [("--alignment", value, limits) for value in ("9,1,0,0,0", "1,0.2,0,0,0", "1,1,2,0,0", "1,1,0,0,45")]
        for flag, value, words in cases:
            with self.subTest(flag=flag, value=value), \
                    patch.object(command, "discover", side_effect=AssertionError("parsed first")):
                code, shown, said = run_main(["--capture", f"{flag}={value}"])
                self.assertEqual((code, shown), (2, ""))
                self.assertIn(words, said)

    def launched(self, *arguments):
        """How ``main`` calls the launcher: its positional and keyword arguments."""
        with patch.object(command, "discover", return_value=DISCOVERY), \
                patch.object(command, "launch", return_value={"exit_code": 0}) as launch:
            self.assertEqual(run_main(["--capture", *arguments])[0], 0)
        (call,) = launch.call_args_list
        return call.args, call.kwargs

    def test_the_run_it_launches_is_bounded_and_has_no_output(self):
        (_report, discovery, chosen, seconds), options = self.launched()
        self.assertEqual((discovery, chosen, seconds, options["timeout"]), (DISCOVERY, None, 30, 45))
        self.assertEqual((options["worker"], options["report_factory"], options["success_status"]),
                         (command._worker, command.new_report, "checked"))
        # The judge is the better recognizer unless another is named, not the app's default.
        self.assertEqual(options["job"](CANDIDATE),
                         {"candidate": CANDIDATE, "detector": "yolox-nano", "alignment": None})
        self.assertEqual(options["fields"], {"detector_requested": "yolox-nano", "alignment_given": None})
        self.assertEqual(set(options), {"worker", "report_factory", "success_status", "timeout", "job", "fields"})

        (_report, _discovery, chosen, seconds), options = self.launched(
            "--device", "/dev/fixture", "--seconds", "60", "--detector", "mobilenet-ssd", "--alignment", ALIGNMENT)
        self.assertEqual((chosen, seconds, options["timeout"]), ("/dev/fixture", 60, 75))
        job = json.loads(json.dumps(options["job"](CANDIDATE)))  # As the worker gets it.
        self.assertEqual((job["detector"], Alignment(**job["alignment"])),
                         ("mobilenet-ssd", parse_alignment(ALIGNMENT)))
        self.assertEqual(self.launched("--seconds", "1")[0][3], 1)

    def test_without_a_mirror_it_says_so_and_starts_no_worker(self):
        with patch.object(command, "discover", return_value={"status": "unavailable", "candidates": []}), \
                patch.object(acquisition, "supervise_worker", side_effect=AssertionError("no worker")):
            code, shown, said = run_main(["--capture"])
        report = json.loads(shown)
        self.assertEqual((code, report["status"], report["reason"], said), (1, "unavailable", "mirror_unavailable", ""))

    def test_there_is_no_way_to_save_a_picture(self):
        options = {name: action for action in command.build_parser()._actions for name in action.option_strings}
        self.assertEqual(set(options),
                         {"-h", "--help", "--capture", "--device", "--seconds", "--detector", "--alignment"})
        self.assertEqual(options["--detector"].choices, DETECTORS)
        for arguments in (["--preview", "x.png"], ["--still", "x.png"], ["--output", "x.png"], ["x.png"]):
            with self.subTest(arguments=arguments):
                self.assertEqual(run_main(["--capture", *arguments])[0], 2)
        tree = ast.parse(Path(command.__file__).read_text())
        names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
        self.assertEqual(names & {"open", "write", "write_bytes", "write_text", "imwrite", "imencode", "tobytes",
                                  "tofile", "save", "dump", "reserve", "publish", "publish_all", "publish_new",
                                  "socket"}, set())

    def test_it_reaches_no_gate_no_display_and_no_camera(self):
        tree = ast.parse(Path(command.__file__).read_text())
        modules = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        modules |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        for part in ("gates", "scope", "overlay", "openvr", "observed", "bridge", "camera", "live", "replay", "output",
                     "commands"):
            with self.subTest(part=part):
                self.assertFalse([name for name in modules if part in name])


@unittest.skipUnless(AVAILABLE, "Run scripts/setup_window.sh for mirror/inference checks")
class WorkerTests(unittest.TestCase):
    """The worker itself, in this process, on fixture mirrors."""

    def run_worker(self, mirror=FixtureMirror, detector=FixtureDetector, *, seconds=0.35, stop=None, alignment=None):
        """The worker's report. This process keeps its own priority: ``self.events`` gets what was asked for."""
        self.events, self.snapshots = [], []

        def nice(by):
            self.events.append(f"nice {by}")
            return by

        def load():
            self.events.append("detector")
            return detector()

        def source(candidate):
            self.events.append("source")
            return mirror(candidate)

        mirror.closed = None
        job = {"candidate": CANDIDATE, "detector": "fixture", "alignment": alignment}
        with patch.object(command.os, "nice", side_effect=nice):
            report = command._worker(job, seconds, {}, self.snapshots.append, stop or threading.Event(),
                                     backend_factory=source, detector_factory=load)
        # What the worker sends to its launcher: JSON, and no number that JSON does not know.
        return json.loads(json.dumps(report, allow_nan=False))

    def test_it_looks_at_every_picture_read_and_reports_after_the_source_has_closed(self):
        class Checked(command.BoxCheck):
            def look(check, picture, at_s):
                self.assertIs(FixtureMirror.closed, False)
                super().look(picture, at_s)

            def report(check, alignment=None):
                self.assertIs(FixtureMirror.closed, True)
                return super().report(alignment)

        with patch.object(command, "BoxCheck", Checked):
            report = self.run_worker(alignment=parse_alignment(ALIGNMENT).report())
        self.assertEqual((report["status"], report["phase"], report["cleanup_ok"]), ("checked", "closed", True), report)
        self.assertEqual((report["capture"]["status"], report["capture"]["maximum_reads_per_second"]), ("captured", 10))
        looks = report["look_ms"]
        self.assertGreater(looks["count"], 0)
        self.assertEqual(looks["count"], report["capture"]["frames_read"])
        self.assertTrue(0 < looks["p50"] <= looks["p95"] <= looks["max"], looks)
        self.assertTrue(report["boxes"]["summary"])
        self.assertTrue(all(isinstance(sentence, str) for sentence in report["boxes"]["summary"]))
        self.assertEqual((report["images_saved"], report["display_started"], report["overlay_requested"]),
                         (False, False, False))

    def test_the_priority_is_lowered_first_and_the_detector_is_loaded_before_the_source_opens(self):
        # The recognizer's own threads start with the priority the worker has while it loads.
        report = self.run_worker()
        self.assertEqual(self.events, ["nice 10", "detector", "source"])
        self.assertEqual(report["worker_nice"], 10)
        self.assertEqual([snapshot["phase"] for snapshot in self.snapshots[:3]],
                         ["loading_detector", "looking", "looking"])
        self.assertEqual([snapshot["capture"]["status"] for snapshot in self.snapshots[1:3]], ["opening", "acquiring"])

    def test_both_channel_orders_give_the_same_picture_and_the_time_is_in_seconds(self):
        import numpy as np

        class BlueFirst(FixtureMirror):
            fourcc = "BGR3"

        for mirror in (FixtureMirror, BlueFirst):
            with self.subTest(fourcc=mirror.fourcc), patch.object(command, "BoxCheck", Recorder):
                before = time.monotonic()
                report = self.run_worker(mirror)
                after, seen = time.monotonic(), Recorder.last
                self.assertEqual((report["status"], report["boxes"]["pictures"]), ("checked", len(seen.pictures)),
                                 report)
                self.assertGreater(len(seen.pictures), 0)
                for number, picture in enumerate(seen.pictures, 1):
                    self.assertTrue(np.array_equal(picture, scene(number)[..., ::-1]), number)  # Blue, green, red.
                self.assertEqual(seen.times, sorted(set(seen.times)))
                self.assertTrue(before <= seen.times[0] and seen.times[-1] <= after, (before, seen.times, after))
                self.assertIsInstance(seen.detector, FixtureDetector)

    def test_the_runs_alignment_reaches_the_numbers(self):
        with patch.object(command, "BoxCheck", Recorder):
            for given in (None, parse_alignment(ALIGNMENT)):
                with self.subTest(given=given):
                    self.run_worker(seconds=0.05, alignment=given.report() if given else None)
                    self.assertEqual(Recorder.last.alignments, [given])

    def test_how_a_run_ends_is_its_status_and_the_source_is_closed(self):
        class Empty(FixtureMirror):
            def read_frame(self, _timeout):
                return None

        class Failing(FixtureMirror):
            def read_frame(self, timeout):
                if self.number == 1:
                    raise device.MirrorError("fixture_read_error", "controlled read failure")
                return super().read_frame(timeout)

        class BadClose(FixtureMirror):
            def close(self):
                super().close()
                raise RuntimeError("controlled close failure")

        class Grey(FixtureMirror):
            def __init__(self, candidate):
                super().__init__(candidate)
                self.format = device.validate_format(WIDTH, HEIGHT, "GREY", WIDTH, WIDTH * HEIGHT)

        cases = (  # The mirror, the detector, seconds (30 where the failure ends the run): status, reason, part of the
            # error, and whether there are numbers.
            (Empty, FixtureDetector, 0.2, "no_frames", None, None, False),
            (Failing, FixtureDetector, 30, "error", "fixture_read_error", "controlled read failure", True),
            (FixtureMirror, FailingDetector, 30, "error", "look_failed", "RuntimeError: controlled detector failure",
             False),
            (BadClose, FixtureDetector, 0.2, "error", "close_failed", "controlled close failure", True),
            (Grey, FixtureDetector, 30, "error", "unsupported_recognition_format", "RGB3/BGR3 only", False),
        )
        for mirror, detector, seconds, status, reason, words, numbers in cases:
            with self.subTest(mirror=mirror.__name__, detector=detector.__name__):
                report = self.run_worker(mirror, detector, seconds=seconds)
                self.assertEqual((report["status"], report.get("reason"), "boxes" in report),
                                 (status, reason, numbers), report)
                self.assertIn(words or "", report.get("error", ""))
                self.assertIs(mirror.closed, True)
                self.assertEqual(report["cleanup_ok"], mirror is not BadClose)

    def test_a_stop_ends_it_and_keeps_what_was_seen(self):
        stop = threading.Event()

        class Stopping(FixtureMirror):
            def read_frame(self, timeout):
                if self.number == 1:
                    stop.set()
                return super().read_frame(timeout)

        with patch.object(command, "BoxCheck", Recorder):
            report = self.run_worker(Stopping, seconds=30, stop=stop)
            self.assertEqual((report["status"], report["boxes"]["pictures"], Stopping.closed), ("cancelled", 2, True),
                             report)
            report = self.run_worker(Stopping, seconds=30, stop=stop)  # Stopped before it began: nothing is opened.
        self.assertEqual((report["status"], "boxes" in report, Stopping.closed), ("cancelled", False, None), report)
        self.assertEqual(self.events, ["nice 10", "detector"])

    def test_without_its_detector_or_the_protection_nothing_is_read(self):
        report = self.run_worker(detector=Mock(side_effect=RuntimeError("controlled missing model")))
        self.assertEqual((report["status"], report["reason"], report["error"], report["phase"]),
                         ("error", "worker_failed", "controlled missing model", "loading_detector"))
        self.assertEqual((self.events, FixtureMirror.closed), (["nice 10", "detector"], None))
        with patch.object(coredump, "apply_or_refuse", return_value=coredump.REFUSAL):
            report = self.run_worker()
        self.assertEqual((report["status"], report["reason"], FixtureMirror.closed), ("error", coredump.REFUSAL, None),
                         report)

    def test_the_command_from_flags_to_sentences_with_no_picture_and_no_path_in_its_report(self):
        with patch.object(command, "discover", return_value=DISCOVERY), \
                patch.object(command, "_worker", fixture_worker):
            code, shown, said = run_main(["--capture", "--seconds", "1", "--alignment", ALIGNMENT])
        report = json.loads(shown, parse_constant=self.fail)
        self.assertEqual((code, report["exit_code"], report["worker_exit_code"]), (0, 0, 0), report)
        self.assertEqual((report["status"], report["cleanup_ok"]), ("checked", True), report)
        self.assertEqual(report["detector"], {"name": "yolox-nano", "runtime": "fixture", "classes": 1})
        self.assertEqual((report["detector_requested"], report["alignment_given"]),
                         ("yolox-nano", parse_alignment(ALIGNMENT).report()))
        self.assertEqual(report["worker_nice"], min(19, os.nice(0) + 10))
        self.assertEqual({name: report[name] for name in coredump.FIELDS}, coredump.status())
        self.assertEqual((report["images_saved"], report["display_started"], report["overlay_requested"]),
                         (False, False, False))
        self.assertTrue(report["boxes"]["summary"])
        self.assertEqual(said.splitlines(), report["boxes"]["summary"])  # On the screen when stdout goes to a file.
        # Names, numbers and sentences; the one path is the device's own.
        for path, value in leaves(report):
            with self.subTest(field=path):
                self.assertIsInstance(value, (str, int, float, type(None)))
                if isinstance(value, str) and "candidate" not in path and "candidates" not in path:
                    self.assertNotRegex(value, r"[/\\]")
                    self.assertLess(len(value), 300)
        self.assertLess(len(shown), 20_000)  # One of these pictures is 388,800 bytes.


if __name__ == "__main__":
    unittest.main()
