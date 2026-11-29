"""Work-order item L20, part 1: the headset window for the displayed steps (``camera_hud --window``).

The owner's answer of 2026-11-28 ("Build the headset window (Recommended)"):
the wearer runs each displayed step alone in the headset. Part 1 drives the
synthetic boxes (L-D3) and the camera steps L-D4 and L-D5 on the box panel.
Cloud checks only: offscreen windows, the validation bridge, the fake helper,
a fixture checkout whose launches are stopped. Nothing here reaches a device.
"""
import ast
import io
import json
import os
from pathlib import Path
import re
import tempfile
import time
import unittest

from sightcircuit import gates
from sightcircuit.camera import confirmation, contract
from sightcircuit.camera import guide as guidance
from sightcircuit.hud import display_guide as flows
from tests import test_camera_hud_command as hud_tests

ROOT = Path(__file__).resolve().parents[1]
QT = hud_tests.NUMPY_CV2 and __import__("importlib").util.find_spec("PySide6") is not None
if hud_tests.NUMPY_CV2:
    from sightcircuit.commands import camera_hud
    from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
if QT:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from sightcircuit.hud import display_window
MS = 1_000_000
T0 = 1_000_000 * MS
SIZES = ((1920, 1080), (1600, 900), (1366, 768), (1280, 800))


class NoticeVariantTests(unittest.TestCase):
    """The window variants: the terminal notices with only the keyboard wording replaced, pinned for the owner."""

    def test_the_window_variants_are_pinned_sentence_for_sentence(self):
        ledger = "The approval record is marked as used (run id, step and time; no camera data)."
        window_end = ["Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks.",
                      "Pressing Start starts this one run; it is not an approval and creates no scope record."]
        self.assertEqual(confirmation.window_notice(confirmation.SYNTHETIC_BOXES_NOTICE), " ".join([
            "camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in "
            "the headset, for the bounds shown below, with scheduled pauses in which the panel must go blank within "
            "about a second.",
            "The largest box, which is wider than tall, should appear at the top left.",
            "No camera is opened and nothing is detected.",
            "Nothing is saved but the report of counts and timings, printed on this terminal and written to a file "
            "only if you named --report.", ledger, *window_end]))
        self.assertEqual(confirmation.window_notice(confirmation.BOX_DISPLAY_NOTICE), " ".join([
            "camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle "
            "of the view in the headset, for the bounds shown below.",
            "A box sits on its object only while the head is still; it trails when the head turns.",
            "A box is taken down about one second after the camera frame it came from unless a newer frame shows it "
            "again.",
            "The panel shows no camera image.",
            "The command saves no image; its report holds counts, labels, timings and format metadata, printed on "
            "this terminal and written to a file only if you named --report.", ledger, *window_end]))
        # The helper's export notice: its closing instruction to type, and nothing else, becomes one to press.
        export = confirmation.window_notice(contract.EXPORT_NOTICE)
        self.assertEqual(export, contract.EXPORT_NOTICE.removesuffix(" Type yes to continue.") +
                         " Press Start to continue.")
        # Every display notice has its variant, and the variant differs from the terminal's in those two sentences.
        for name in ("DISPLAY_NOTICE", "BOX_DISPLAY_NOTICE", "SYNTHETIC_NOTICE", "SYNTHETIC_BOXES_NOTICE",
                     "SYNTHETIC_TARGETS_NOTICE", "SYNTHETIC_PICTURE_NOTICE"):
            terminal = getattr(confirmation, name)
            window = confirmation.window_notice(terminal)
            with self.subTest(notice=name):
                self.assertEqual(window.replace(confirmation.WINDOW_STOP, confirmation.TERMINAL_STOP)
                                 .replace(confirmation.WINDOW_START, confirmation.TERMINAL_START), terminal)
                self.assertNotIn("Ctrl-C", window)
                self.assertNotIn("Typing yes", window)
        # The terminal's notices are unchanged by the window: its variants are derived, never stored beside them.
        self.assertIn("Stop with Ctrl-C", confirmation.BOX_DISPLAY_NOTICE)
        self.assertIn("Typing yes starts this one run", confirmation.SYNTHETIC_BOXES_NOTICE)
        with self.assertRaisesRegex(ValueError, "Stop and Start sentences"):
            confirmation.window_notice("A notice without its keyboard sentences.")


class FlowModelTests(unittest.TestCase):
    def test_flows_questions_cues_and_the_watch(self):
        self.assertEqual(flows.FLOWS, ("synthetic_boxes", "camera_l_d4", "camera_l_d5"))
        self.assertEqual([question for question, _, _ in flows.QUESTIONS[flows.FLOW_BOXES]],
                         ["right_way_up", "see_through", "counter_advances", "blank_in_each_pause"])
        self.assertEqual(flows.QUESTIONS[flows.FLOW_L_D4][0][2], ("on", "touching", "off"))
        from sightcircuit.camera import marks
        cues = [marks.parse_cue(text, 90) for text in flows.cue_arguments(flows.FLOW_L_D5)]
        self.assertEqual(cues, list(flows.L_D5_CUES))
        self.assertEqual([label for _, label in cues], ["centre", "left", "right", "up", "down"])
        self.assertEqual((flows.cue_arguments(flows.FLOW_BOXES), flows.cue_arguments(flows.FLOW_L_D4)), ([], []))
        self.assertEqual((flows.WATCH_SECONDS, flows.DEFAULT_WATCH_SECONDS), ((10, 30), 10))
        for value in (10, 30):
            self.assertEqual(flows.check_watch_seconds(value), value)
        for value in (0, 5, 20, 31, 10.0, True, "10", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                flows.check_watch_seconds(value)
        answers = flows.Answers(flows.FLOW_L_D5)
        answers.press("box_on_bottle", "on", 10)
        answers.cue("centre", 20)
        answers.press("box_on_bottle", "touching", 30)
        answers.cue("left", 40)
        answers.press("box_on_bottle", "off", 50)
        self.assertEqual(answers.final, {"box_on_bottle_before_first_place": "on", "box_on_bottle_centre": "touching",
                                         "box_on_bottle_left": "off"})
        self.assertEqual([entry["place"] for entry in answers.recorded], [None, "centre", "left"])
        for question, answer in (("box_on_bottle", "maybe"), ("free_text", "on"), ("box_on_bottle", "On the bottle")):
            with self.subTest(answer=answer), self.assertRaisesRegex(ValueError, "window_answer_invalid"):
                answers.press(question, answer, 60)


class FakeWorker:
    """A worker that launches nothing: the test hands the window its events."""
    made = []

    def __init__(self, spec, on_event):
        self.spec, self.on_event, self.started, self.stopped, self.closed = spec, on_event, False, 0, False
        FakeWorker.made.append(self)

    def start(self):
        self.started = True

    def stop(self):
        self.stopped += 1

    def close(self):
        self.closed = True


def run_report(status="completed", reason="schedule"):
    report = {"report_kind": "camera_hud_synthetic_boxes", "status": status, "reason": reason,
              "command": {"confirmation": confirmation.OPERATOR_WINDOW, "exit_code": 0}, "window": None}
    return report


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class WindowTests(unittest.TestCase):
    """The window with a scripted worker and its own clock: every press, every page, what is reported."""

    @classmethod
    def setUpClass(cls):
        from PySide6 import QtWidgets
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self):
        FakeWorker.made = []
        self.now = T0
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.finished = []

    def config(self, flow=flows.FLOW_BOXES, **options):
        notices = ((confirmation.SYNTHETIC_BOXES_NOTICE,) if flow == flows.FLOW_BOXES
                   else (contract.EXPORT_NOTICE, confirmation.BOX_DISPLAY_NOTICE))

        def unstarted(reason):
            return {"report_kind": "camera_hud_synthetic_boxes", "status": "error", "reason": reason,
                    "command": {"confirmation": None, "exit_code": 1, "refusal": reason}, "window": None}

        def finish(report):
            self.finished.append(report)
            return report
        values = dict(flow=flow, notices=tuple(confirmation.window_notice(notice) for notice in notices),
                      bounds="20 seconds, 5 updates a second, no camera.", spec={"argv": ["--synthetic-boxes"]},
                      worker_command=["/nonexistent"], unstarted=unstarted, finish=finish)
        values.update(options)
        return display_window.Config(**values)

    def window(self, flow=flows.FLOW_BOXES, size=(1280, 800), **options):
        window = display_window.create_window(self.config(flow, **options), worker_factory=FakeWorker,
                                              clock=lambda: self.now, size=size)
        window.timer.stop()  # The test drives the clock.
        window.show()
        self.addCleanup(window.hide)
        self.app.processEvents()
        self.current = window
        return window

    def advance(self, ms, step=50):
        for _ in range(max(1, int(ms // step))):
            self.now += step * MS
            self.current.tick()
        self.app.processEvents()

    def offered(self):
        return sorted(text for text, widget in self.current.buttons.items() if widget.isVisible())

    def press(self, text):
        self.advance(display_window.GUARD_SECONDS * 1000 + 50)
        widget = self.current.buttons[text]
        self.assertTrue(widget.isVisible() and widget.isEnabled(), (text, self.offered(), self.current.phase))
        widget.click()
        self.app.processEvents()

    def to_start(self, flow=flows.FLOW_BOXES, **options):
        window = self.window(flow, **options)
        self.press(display_window.TEXT_COLOUR_STABLE)
        for _ in range(len(window_notices(flow)) - 1):
            self.press(display_window.TEXT_NEXT)
        if options.get("hold_start") is None:
            self.advance(int(display_window.START_DWELL_SECONDS * 1000))  # Start's dwell, counted down.
        return window

    def test_nothing_is_launched_before_start_and_every_notice_is_shown_in_full_first(self):
        window = self.window(flows.FLOW_L_D4)
        self.assertEqual((window.phase, self.offered()), ("state", ["Colour, stable", "Something else"]))
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.assertEqual((window.title.text(), window.notice_label.text(), self.offered()),
                         ("Notice 1 of 2", confirmation.window_notice(contract.EXPORT_NOTICE), ["Cancel", "Next"]))
        self.press(display_window.TEXT_NEXT)
        text = window.notice_label.text()
        self.assertTrue(text.startswith(confirmation.window_notice(confirmation.BOX_DISPLAY_NOTICE)))
        self.assertIn("Bounds: 20 seconds", text)
        self.assertEqual(self.offered(), ["Cancel", "Start"])
        # Start is dead until the last notice has been up its dwell, counted down on the screen.
        self.advance(1000)
        self.assertFalse(window.buttons["Start"].isEnabled())
        self.assertRegex(window.line.text(), r"start in \d+ s")
        self.assertEqual(FakeWorker.made, [])
        self.advance(5000)
        self.assertTrue(window.buttons["Start"].isEnabled())
        self.assertEqual(FakeWorker.made, [])
        window.buttons["Start"].click()
        (worker,) = FakeWorker.made
        self.assertEqual((worker.started, worker.spec, window.phase, window.started_ns),
                         (True, {"argv": ["--synthetic-boxes"]}, "run", self.now))
        self.assertEqual(window.notices_shown, [1, 2])

    def test_something_else_and_cancel_end_with_nothing_launched(self):
        window = self.window()
        self.press(display_window.TEXT_SOMETHING_ELSE)
        report = window.final
        self.assertEqual((report["reason"], report["window"]["starting_state"], report["window"]["ended_by"],
                          report["window"]["started_ns"], report["window"]["confirmation"], FakeWorker.made),
                         ("starting_state_not_stable", "something_else", "not_started", None, None, []))
        self.assertEqual(window.phase, "result")
        window = self.window()
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_CANCEL)
        self.assertEqual((window.final["reason"], window.final["window"]["ended_by"], FakeWorker.made),
                         ("confirmation_declined", "cancel_button", []))

    def test_the_answers_stop_the_watch_with_a_removal_and_the_report(self):
        window = self.to_start()
        self.press(display_window.TEXT_START)
        (worker,) = FakeWorker.made
        # Answer buttons are dead for the guard interval, then record each press with its time.
        window.answer_buttons[("right_way_up", "yes")].click()  # Inside the guard interval: not recorded.
        self.assertEqual((window.answers.recorded, window.answer_buttons[("right_way_up", "yes")].isChecked()),
                         ([], False))
        self.advance(1300)
        for question, _, offered in flows.QUESTIONS[flows.FLOW_BOXES]:
            self.advance(400)
            window.answer_buttons[(question, offered[0])].click()
        window.answer_buttons[("see_through", "no")].click()  # A changed answer: both kept, the last is final.
        recorded = window.answers.recorded
        self.assertEqual([(entry["question"], entry["answer"]) for entry in recorded],
                         [("right_way_up", "yes"), ("see_through", "yes"), ("counter_advances", "yes"),
                          ("blank_in_each_pause", "yes"), ("see_through", "no")])
        self.assertEqual(sorted(entry["monotonic_ns"] for entry in recorded), [entry["monotonic_ns"] for entry in recorded])
        self.assertTrue(window.answer_buttons[("see_through", "no")].isChecked())
        self.assertFalse(window.answer_buttons[("see_through", "yes")].isChecked())
        # Stop: the worker is told once, the answers close, and the run's own end takes the display down.
        self.press(display_window.TEXT_STOP)
        self.assertEqual((worker.stopped, window.body.text()), (1, display_window.TEXT_STOPPING))
        self.assertFalse(any(widget.isEnabled() for widget in window.answer_buttons.values()))
        worker.on_event(("report", run_report("cancelled", "stop_button")))
        self.advance(50)
        self.assertEqual((window.phase, worker.closed), ("watch", True))
        # The watch: a planned removal stands the countdown still.
        self.advance(2000)
        self.press(display_window.TEXT_HEADSET_OFF)
        before = window.watch_left(self.now)
        self.advance(20_000)
        self.assertAlmostEqual(window.watch_left(self.now), before, places=6)
        self.assertIn("paused", window.body.text())
        self.press(display_window.TEXT_HEADSET_ON)
        self.advance(10_000)
        self.assertEqual(self.offered(), ["Passthrough unchanged", "Something changed"])
        self.press(display_window.TEXT_CHANGED)
        self.press(display_window.TEXT_CONFIRM_CHANGED)
        report = window.final
        block = report["window"]
        self.assertEqual((report["status"], report["reason"], block["ended_by"], block["confirmation"], block["flow"],
                          block["step"]), ("cancelled", "stop_button", "stop_button", "operator_window",
                                           "synthetic_boxes", "L-D3"))
        self.assertEqual((block["watch"]["seconds"], block["watch"]["state"], block["watch"]["answer"],
                          block["watch"]["confirmed"], len(block["watch"]["pauses"])), (10, "held", "changed", True, 1))
        self.assertGreaterEqual(block["watch"]["paused_ms"], 20_000)
        self.assertEqual(block["final_answers"], {"right_way_up": "yes", "see_through": "no", "counter_advances": "yes",
                                                  "blank_in_each_pause": "yes"})
        self.assertEqual(set(block), set(flows.WINDOW_KEYS))
        self.assertIn("stopped with Stop", window.body.text())
        self.assertEqual(self.finished, [report])

    def test_a_refused_run_is_shown_with_no_watch_and_the_l_d5_places_come_from_the_runs_cues(self):
        window = self.to_start(flows.FLOW_L_D5)
        self.press(display_window.TEXT_START)
        (worker,) = FakeWorker.made
        worker.on_event(("cue", "centre", self.now))
        self.advance(50)
        self.assertEqual(window.big.text(), flows.PLACE_TEXT["centre"])
        self.advance(1300)  # The answers are dead for the guard interval after the run screen appears.
        window.answer_buttons[("box_on_bottle", "touching")].click()
        worker.on_event(("cue", "left", self.now))
        self.advance(450)
        window.answer_buttons[("box_on_bottle", "on")].click()
        worker.on_event(("report", run_report("refused", "scope_step_mismatch")))
        self.advance(50)
        block = window.final["window"]
        self.assertEqual((window.phase, block["watch"]["state"], [cue["label"] for cue in block["cues_shown"]],
                          block["final_answers"]),
                         ("result", "run_not_started", ["centre", "left"],
                          {"box_on_bottle_centre": "touching", "box_on_bottle_left": "on"}))
        self.assertIn("refused before anything was launched (scope_step_mismatch)", window.body.text())

    def test_the_start_hold_keeps_start_off_until_the_release_and_times_out_with_nothing_launched(self):
        release = Path(self.directory.name) / "go"
        window = self.to_start(hold_start=release)
        self.advance(10_000)
        self.assertEqual((window.line.text(), window.buttons["Start"].isEnabled()), (guidance.TEXT_HOLD_WAITING, False))
        release.touch()
        self.advance(100)
        self.assertTrue(window.line.text().startswith(guidance.TEXT_HOLD_RELEASED))
        self.assertFalse(window.buttons["Start"].isEnabled())  # Dead for the guard interval after the release.
        self.advance(2000)
        window.buttons["Start"].click()
        self.assertEqual(len(FakeWorker.made), 1)
        FakeWorker.made[0].on_event(("report", run_report()))
        self.advance(50)
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        hold = window.final["window"]["start_hold"]
        self.assertEqual((hold["requested"], hold["released"], hold["timed_out"], hold["release_file_read"]),
                         (True, True, False, False))
        timeout = Path(self.directory.name) / "never"
        window = self.to_start(hold_start=timeout, hold_timeout_seconds=30.0)
        self.advance(31_000)
        self.assertEqual((window.final["reason"], window.final["window"]["ended_by"], len(FakeWorker.made)),
                         ("start_hold_not_released", "start_hold_timeout", 1))

    def test_a_signal_or_the_window_closing_during_the_run_stops_it_and_keeps_the_report(self):
        for cause in ("signal", "close"):
            FakeWorker.made = []
            window = self.to_start()
            self.press(display_window.TEXT_START)
            if cause == "signal":
                window.signal_number = 15
            else:
                window.close()
            self.advance(50)
            (worker,) = FakeWorker.made
            self.assertEqual((worker.stopped, window.isVisible() or cause == "close"), (1, True))
            worker.on_event(("report", run_report("cancelled", "signal" if cause == "signal" else "stop_button")))
            self.advance(50)
            with self.subTest(cause=cause):
                self.assertEqual((window.phase, window.final["window"]["ended_by"],
                                  window.final["window"]["watch"]["state"]),
                                 ("result", "signal" if cause == "signal" else "window_closed", "run_not_started"))

    def test_every_notice_page_is_read_whole_without_scrolling_at_every_size_and_with_the_text_enlarged(self):
        enlarged = (("as set", lambda px, dpi: px), ("+2pt", lambda px, dpi: px + round(2 * dpi / 72)),
                    ("x1.25", lambda px, dpi: round(px * 1.25)))
        for flow in flows.FLOWS:
            for size in SIZES:
                for name, grow in enlarged:
                    for held in (False, True):
                        options = {"hold_start": Path(self.directory.name) / f"go-{flow}-{size[0]}"} if held else {}
                        window = self.window(flow, size=size, **options)
                        dpi = window.logicalDpiY()
                        window.setStyleSheet(re.sub(r"font-size: (\d+)px",
                                                    lambda m: f"font-size: {grow(int(m.group(1)), dpi)}px",
                                                    window.styleSheet()))
                        self.press(display_window.TEXT_COLOUR_STABLE)
                        for page in range(len(window_notices(flow))):
                            self.advance(50)  # One tick: the last page's line about Start is written on the clock.
                            area, notice = window.notice_area, window.notice_label
                            last = page == len(window_notices(flow)) - 1
                            with self.subTest(flow=flow, size=size, font=name, held=held, page=page + 1):
                                self.assertEqual((window.width(), window.height()), size)
                                self.assertEqual(area.verticalScrollBar().maximum(), 0)
                                self.assertLessEqual(notice.heightForWidth(area.viewport().width()),
                                                     area.viewport().height())
                                go = window.buttons["Start" if last else "Next"]
                                self.assertTrue(go.isVisible())
                                notice_bottom = area.mapTo(window, area.rect().bottomLeft()).y()
                                go_top = go.mapTo(window, go.rect().topLeft()).y()
                                go_bottom = go.mapTo(window, go.rect().bottomLeft()).y()
                                self.assertLess(notice_bottom, go_top)
                                self.assertLess(go_bottom, size[1])
                                if last:
                                    line = window.line
                                    self.assertTrue(line.isVisible())
                                    self.assertLess(notice_bottom, line.mapTo(window, line.rect().topLeft()).y())
                            if not last:
                                self.press(display_window.TEXT_NEXT)
                        window.hide()

    def test_the_window_shows_and_keeps_nothing_camera_derived_and_no_image(self):
        # Consent: no image class, no pixel buffer, no camera module and no detector in the window's code; what the
        # run screen shows comes from the flow, the cue labels and the clock.
        for path in ("sightcircuit/hud/display_window.py", "sightcircuit/hud/display_guide.py",
                     "sightcircuit/runtime/window_worker.py"):
            tree = ast.parse((ROOT / path).read_text())
            names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
            names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            imported = {alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
                        for alias in node.names}
            imported |= {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
            with self.subTest(path=path):
                self.assertFalse(names & {"QImage", "QPixmap", "QIcon", "QMovie", "imread", "imwrite", "VideoCapture",
                                          "frombuffer", "QCamera"})
                self.assertFalse({name for name in imported if any(part in name for part in (
                    "detection", "sources", "camera_helper", "export_reader", "cv2", "numpy", "commands",
                    "observed_frames", "overlay"))})
                self.assertFalse({name for name in imported if name in ("gates", "sightcircuit.gates")})


def window_notices(flow):
    return (1,) if flow == flows.FLOW_BOXES else (1, 2)


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class CommandLineTests(unittest.TestCase):
    """``--window`` and its options through ``main``'s parser: what is refused before anything is asked."""

    DEVICE = ["--allow-hud-output", "--scope-record", "record.json", "--manifest", "manifest.json"]

    def test_window_refusals_and_the_workers_command_line(self):
        with tempfile.TemporaryDirectory() as directory:
            report = str(Path(directory) / "run.json")
            boxes = ["--synthetic-boxes", *self.DEVICE, "--seconds", "20", "--stops", "1", "--stop-seconds", "2"]
            panel = ["--camera", "--allow-camera-input", *self.DEVICE, "--seconds", "90", "--step", "L-D5",
                     "--layout", PANEL.layout_id, "--alignment", "1,1,0,0,0"]
            for arguments, said in (
                    ([*boxes, "--window"], "--window needs --report"),
                    ([*boxes, "--hold-start", str(Path(directory) / "go")], "belong to --window"),
                    ([*boxes, "--watch-seconds", "10"], "belong to --window"),
                    ([*boxes, "--window", "--report", report, "--watch-seconds", "20"], "--watch-seconds is 10 or 30"),
                    (["--synthetic-rows", *self.DEVICE, "--seconds", "20", "--window", "--report", report],
                     "window_flow_unsupported"),
                    (["--synthetic-targets", *self.DEVICE, "--seconds", "30", "--window", "--report", report],
                     "window_flow_unsupported"),
                    ([*panel[:-4], "--names-only", "--orientation", "identity", "--window", "--report", report],
                     "window_flow_unsupported"),  # The strip: part 1 drives the box panel only.
                    ([*panel, "--window", "--report", report, "--cue", "5:left"], "no --cue"),
                    ([*panel, "--window", "--report", report, "--key-marks"], "no --cue, --key-marks"),
                    ([*panel[:-6], "--seconds", "30", "--step", "L-D5", "--layout", PANEL.layout_id, "--alignment",
                      "1,1,0,0,0", "--window", "--report", report], "within the run's 30 seconds"),
                    (["--validate", "--window"], "--window belongs to a device mode"),
                    ([*boxes, "--window", "--report", report, "--hold-start", report], "not the report's")):
                with self.subTest(said=said):
                    code, printed, shown = hud_tests.run_main(arguments)
                    self.assertEqual((code, printed), (2, None))
                    self.assertIn(said, shown)
        # The worker prepares from the same command line less the window's own options, plus L-D5's places.
        raw = ["--camera", "--window", "--report", "r.json", "--hold-start=go", "--watch-seconds", "30", "--step",
               "L-D5", "--seconds", "90"]
        argv = camera_hud.worker_arguments(raw, flows.FLOW_L_D5)
        self.assertEqual(argv, ["--camera", "--step", "L-D5", "--seconds", "90",
                                "--cue", "5:centre", "--cue", "20:left", "--cue", "35:right", "--cue", "50:up",
                                "--cue", "65:down"])
        self.assertEqual(camera_hud.worker_arguments(["--synthetic-boxes", "--window", "--report", "r.json"],
                                                     flows.FLOW_BOXES), ["--synthetic-boxes"])

    def test_the_documented_window_commands_parse_and_their_workers_prepare_the_terminals_run(self):
        commands = hud_tests.GuideAndTemplateTests.commands
        reader = type("Reader", (), {"GUIDE": hud_tests.GuideAndTemplateTests.GUIDE})()
        windows = [arguments for arguments in commands(reader, "scripts/camera_hud.py") if "--window" in arguments]
        parsed = [camera_hud.build_parser().parse_args(arguments) for arguments in windows]
        self.assertEqual([("boxes" if args.synthetic_boxes else args.step) for args in parsed],
                         ["boxes", "L-D4", "L-D5"])
        for arguments, args in zip(windows, parsed):
            with self.subTest(step=args.step or "boxes"):
                self.assertTrue(args.window and args.report and args.hold_start and args.allow_hud_output)
                self.assertIn(args.watch_seconds, (None, 10, 30))
                self.assertEqual(args.hold_start.name, args.report.with_suffix(".go").name)
                self.assertEqual((args.cue, args.key_marks, args.mark_labels), ([], False, ""))
                if not args.synthetic_boxes:
                    self.assertEqual((args.layout, args.alignment is not None), (PANEL.layout_id, True))
                    worker = camera_hud.build_parser().parse_args(camera_hud.worker_arguments(
                        arguments, flows.FLOW_L_D5 if args.step == "L-D5" else flows.FLOW_L_D4))
                    self.assertFalse(worker.window or worker.report or worker.hold_start)
        released = re.findall(r"^\s*touch (\S+)$", hud_tests.GuideAndTemplateTests.GUIDE.read_text(), re.M)
        for args in parsed:
            self.assertIn(str(args.hold_start), released)


@unittest.skipUnless(hud_tests.RUNNABLE, hud_tests.NEEDS)
class WorkerTests(hud_tests.DeviceModeCase):
    """The window's worker, in this process: the token, then ``prepare`` and the same scope as the terminal path."""

    def handover(self, token="a" * 32, parent=None):
        read, write = os.pipe()
        os.write(write, json.dumps({"token": token, "window_pid": os.getppid() if parent is None else parent}).encode())
        os.close(write)
        return read

    def run_worker(self, spec, descriptor, stop_after=None):
        stdin, stdout = io.StringIO(json.dumps(spec) + "\n"), io.StringIO()
        if stop_after == "now":
            stdin = io.StringIO(json.dumps(spec) + "\n" + json.dumps({"stop": True}) + "\n")
        code = camera_hud.window_worker_main(descriptor, stdin=stdin, stdout=stdout)
        lines = [json.loads(line) for line in stdout.getvalue().splitlines()]
        return code, lines

    def test_without_the_windows_token_nothing_is_read_or_launched(self):
        for name, descriptor in (("no descriptor", None), ("not a pipe", 0),
                                 ("another parent", self.handover(parent=1))):
            with self.subTest(case=name), self.launches() as seen:
                code, lines = self.run_worker({"argv": ["--synthetic-boxes"]}, descriptor)
                (line,) = lines
                self.assertEqual((code, line["event"], line["report"]["reason"], seen),
                                 (1, "report", "window_worker_not_launched_by_window", []))
        self.assertEqual(self.ledger(), [])

    def test_the_worker_verifies_and_spends_the_record_as_the_terminal_does_and_reports_a_refusal_unspent(self):
        l_d3, _ = self.staged("L-D3", hud_config=PANEL)
        b4, _ = self.staged("B4", hud_config=PANEL)
        argv = ["--synthetic-boxes", "--allow-hud-output", "--manifest", str(self.path), "--seconds", "20",
                "--stops", "1", "--stop-seconds", "2", "--scope-record"]
        with self.launches() as seen:
            code, lines = self.run_worker({"argv": [*argv, str(b4)]}, self.handover())
        report = lines[-1]["report"]
        self.assertEqual((code, report["status"], report["command"]["refusal"], report["scope_record"]["consumed"],
                          report["command"]["confirmation"], seen),
                         (0, "refused", "scope_step_mismatch", False, "operator_window", []))
        self.assertEqual(self.ledger(), [])
        with self.launches(stop="launch_stopped_by_test") as seen:
            code, lines = self.run_worker({"argv": [*argv, str(l_d3)]}, self.handover())
        report = lines[-1]["report"]
        self.assertEqual((report["scope_record"]["step"], report["scope_record"]["consumed"],
                          report["command"]["confirmation"], len(self.ledger())), ("L-D3", True, "operator_window", 1))
        (launched, ledger_then), = seen
        self.assertIn("--fixed-hud", launched)
        self.assertEqual(len(ledger_then), 1)  # The record was spent before the bridge was launched.
        # A spec the worker does not take: nothing is prepared, read or launched.
        for spec in ({"argv": ["--validate"]}, {"argv": ["--synthetic-rows", *argv[1:], str(l_d3)]},
                     {"argv": ["--synthetic-boxes", "--window"]}, {"nothing": True}, ["not", "a", "dict"]):
            with self.subTest(spec=spec), self.launches() as seen:
                code, lines = self.run_worker(spec, self.handover())
                self.assertEqual((code, lines[-1]["report"]["reason"], seen), (1, "window_worker_arguments_invalid", []))


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS + " and PySide6")
class ValidationBridgeTests(unittest.TestCase):
    """The window and its real worker process, on the validation bridge: the boxes' flow end to end, and Stop."""

    def test_the_boxes_flow_end_to_end_and_stop_ends_it_as_ctrl_c_with_its_own_reason(self):
        from sightcircuit.overlay import DEFAULT_BRIDGE
        part = camera_hud.validate_window(flows.FLOW_BOXES, "/nonexistent", DEFAULT_BRIDGE, "/nonexistent")
        self.assertEqual((part["status"], part["ended_by"], part["confirmation"], part["answers_recorded"],
                          part["watch_state"], part["complete"], part["ok"]),
                         ("completed", "run", "operator_window", 4, "held", True, True))
        # Stop during the run: the worker ends the driver, the bridge takes the panel down, the report says so.
        prepared = camera_hud.validation_prepared(flows.FLOW_BOXES)
        config = camera_hud.window_config(prepared, flows.FLOW_BOXES, [], watch_seconds=0.5,
                                          spec={"validation": flows.FLOW_BOXES, "helper": "/x",
                                                "bridge": str(DEFAULT_BRIDGE), "standin": "/x"},
                                          **camera_hud.VALIDATION_WINDOW_TIMING)
        from PySide6 import QtWidgets
        QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        window = display_window.create_window(config)
        driver = display_window.Driver(window, 60)
        window.show()
        try:
            driver.press(display_window.TEXT_COLOUR_STABLE)
            driver.press(display_window.TEXT_START)
            started = time.monotonic()
            driver.wait(lambda: time.monotonic() - started > 1.5)
            driver.press(display_window.TEXT_STOP)
            driver.wait(lambda: window.phase in ("watch", "result"))
            driver.press(display_window.TEXT_UNCHANGED)
            report = window.final
        finally:
            window.timer.stop()
            window.hide()
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"],
                          report["window"]["ended_by"], report["cleanup"]["ok"]),
                         ("cancelled", "stop_button", 1, "stop_button", True))
        self.assertLess(report["updates"]["submitted"], report["updates"]["requested"])
        self.assertEqual({name: report[name] for name in gates.claims()}, hud_tests.ALL_CLOSED)


if __name__ == "__main__":
    unittest.main()
