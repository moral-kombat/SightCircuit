"""The app as its icon opens it (work-order item L45): the launch screen, getting ready, and the one page after a run.

Cloud checks only: offscreen pages with a made-up command side and a scripted worker. What the command side does with a
press on Start is ``tests/test_app_start.py``'s; what a launched run shares with every other window (Stop, the watch, the
report) ``tests/test_display_window.py`` and ``tests/test_app_window.py`` have.
"""
import ast
from pathlib import Path
import threading
import time
import unittest

from sightcircuit.camera import confirmation
from sightcircuit.camera import guide as guidance
from sightcircuit.hud import app_look as look
from sightcircuit.hud import app_words as words
from sightcircuit.hud import display_guide as flows
from tests import test_app_window as app_tests
from tests import test_display_window as window_tests

ROOT = Path(__file__).resolve().parents[1]
QT = window_tests.QT
if QT:
    from sightcircuit.hud import app_launch, app_retro, display_window
    from sightcircuit.detection import class_names


class Launch:
    """The command's side, made up: every press on Start is counted, and ``answer`` is what it gives."""

    def __init__(self, longest=1800, answer=None, note=""):
        times = words.time_choices(longest)
        self.rows = (("TIME", "seconds", times, len(times) - 1),
                     ("COLOURS", "one_colour", (("CYAN + WHITE", "sure and not sure", False), ("ALL CYAN", "one colour", True)), 0),
                     ("MOVES", "glide", tuple((name, "", value) for name, value in words.MOVES), 1))
        self.model, self.knows, self.note = "YOLOX-NANO", tuple(class_names("yolox-nano")), note
        self.answer, self.asked, self.refused, self.now = answer, [], None, dict(app_tests.SAME)

    def read(self):
        return dict(self.now)

    def refusal(self, _reading):
        return self.refused

    def prepare(self, choice):
        self.asked.append((choice, threading.current_thread() is threading.main_thread()))
        return self.answer(choice) if callable(self.answer) else (None, "scope_manifest_not_verified")


class WordTests(unittest.TestCase):
    def test_the_two_lines_the_owner_approved_are_these(self):
        self.assertEqual(confirmation.LAUNCH_NOTICE, (
            "To stop: press Stop, or take the headset off for ten seconds.",
            "The camera is on while boxes are on. No pictures are saved."))

    def test_the_times_end_at_the_longest_that_may_be_offered(self):
        self.assertEqual([seconds for _, _, seconds in words.time_choices(100)], [100])
        self.assertEqual([seconds for _, _, seconds in words.time_choices(600)], [100, 300, 600])
        self.assertEqual(words.time_choices(1800)[-1], ("OPEN", "30 min at most", 1800))

    def test_what_was_named_is_ranked_by_how_long_it_was_shown_under_its_plain_name(self):
        report = app_tests.report("completed", "output_bound", rows=(("tvmonitor", 9.0), ("cat", 20.0), ("tv", 12.5), ("cup", 0)))
        self.assertEqual(words.seen_longest(report), (2, [("tv", 21.5), ("cat", 20.0)]))
        self.assertEqual(words.seen_longest({}), (0, []))
        self.assertEqual(words.seen_longest(None), (0, []))

    def test_no_sentence_sends_the_wearer_to_the_frame_manager_for_another_start(self):
        for text in {advice for _, advice in words.PROBLEMS.values()} | set(words.AGAIN_REFUSED.values()):
            own = words.own_start(text)
            with self.subTest(text=text):
                for asked in ("for a new approval", "who can open the app", "to open the app again", "To start again, ask"):
                    self.assertNotIn(asked, own)
        for name in (*words.PROBLEMS, *words.START_REFUSED, "made_up"):
            self.assertTrue(words.start_refused(name).endswith("."), name)

    def test_the_pages_hold_no_image_no_camera_no_detector_no_gate_and_write_no_record(self):
        for path in ("sightcircuit/hud/app_launch.py", "sightcircuit/hud/app_retro.py"):
            tree = ast.parse((ROOT / path).read_text())
            names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
            names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            imported = {alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
                        for alias in node.names} | {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
            with self.subTest(path=path):
                self.assertFalse(names & {"QImage", "QPixmap", "QIcon", "QMovie", "QFontDatabase", "write_record", "Popen",
                                          "system", "environ", "getenv"})
                self.assertFalse({name for name in imported if any(part in name for part in (
                    "detection", "sources", "cv2", "numpy", "commands", "observed_frames", "overlay", "scope", "gates",
                    "subprocess", "app_start"))})


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class LaunchPageTests(unittest.TestCase):
    """The launch screen."""

    @classmethod
    def setUpClass(cls):
        from PySide6 import QtWidgets
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        cls.Page, _ = app_launch.parts()

    def page(self, launch=None, size=(1280, 800), **options):
        self.now = 100.0
        page = self.Page(launch or Launch(), clock=lambda: self.now, **options)
        page.timer.stop()
        page.resize(*size)
        page.show()
        self.addCleanup(page.hide)
        self.app.processEvents()
        return page

    def click(self, widget):
        from PySide6 import QtCore, QtTest
        QtTest.QTest.mouseClick(widget, QtCore.Qt.MouseButton.LeftButton)
        self.app.processEvents()

    def made(self, page):
        page.made_by.join(5)
        page.tick()

    def test_everything_that_can_be_chosen_is_on_the_page_and_nothing_is_made_before_start(self):
        page = self.page()
        self.assertEqual(sorted(key for key in page.choices), sorted(
            [("seconds", seconds) for seconds in (100, 300, 600, 1800)] + [("one_colour", False), ("one_colour", True)]
            + [("glide", glide) for glide in (0.5, 1.0, 2.0)]))
        self.assertEqual(page.chosen, {"seconds": 1800, "one_colour": False, "glide": 1.0})
        self.now += 60
        page.tick()
        self.assertEqual((page.launch.asked, page.config, page.leave), ([], None, False))

    def test_a_press_on_start_asks_once_with_what_is_chosen_and_not_on_the_pages_own_thread(self):
        config = object()
        page = self.page(Launch(answer=lambda choice: (config, None)))
        for key, value in (("seconds", 300), ("one_colour", True), ("glide", 2.0)):
            self.click(page.choices[(key, value)])
            self.assertEqual([one.isChecked() for (name, _), one in page.choices.items() if name == key].count(True), 1)
        self.now += 1
        self.click(page.start)
        self.assertEqual((page.state, page.start.isVisible()), (app_launch.READY, False))
        page.press_start()  # A second press that was on its way.
        self.made(page)
        self.assertEqual(page.launch.asked, [({"seconds": 300, "one_colour": True, "glide": 2.0}, False)])
        self.assertIs(page.config, config)

    def test_a_press_that_was_meant_for_the_page_before_does_not_start(self):
        page = self.page()
        self.now += app_launch.START_GUARD / 2
        self.click(page.start)
        self.assertEqual((page.state, page.launch.asked), (app_launch.CHOOSE, []))

    def test_a_refused_start_comes_back_to_the_choices_and_says_why(self):
        launch = Launch()
        page = self.page(launch)
        self.click(page.choices[("seconds", 600)])
        self.now += 1
        self.click(page.start)
        self.made(page)
        self.assertEqual((page.state, page.config, page.chosen["seconds"]), (app_launch.CHOOSE, None, 600))
        self.assertEqual(page.said, "The app's files are not the ones that were checked. Ask the Frame manager to check the app.")
        launch.refused = "headset_throttled"
        self.now += 1
        self.click(page.start)
        self.assertEqual((page.state, page.said, len(launch.asked)),
                         (app_launch.CHOOSE, words.START_REFUSED["headset_throttled"], 1))

        def breaks(_choice):
            raise RuntimeError("anything")
        launch.refused, launch.answer = None, breaks
        self.now += 1
        self.click(page.start)
        self.made(page)
        self.assertEqual((page.state, page.config), (app_launch.CHOOSE, None))
        self.assertTrue(page.said)

    def test_a_crash_in_the_last_run_is_said_before_the_next_start(self):
        self.assertEqual(self.page(Launch(note=words.AFTER_CRASH)).said, words.AFTER_CRASH)
        self.assertEqual(self.page().said, "")

    def test_the_list_names_all_the_model_knows_and_goes_back(self):
        page = self.page()
        self.assertEqual((page.list_button.text(), page.list_button.small), ("80 THINGS", "YOLOX-NANO: see the list"))
        self.click(page.list_button)
        self.assertEqual((page.state, page.back.isVisible(), page.start.isVisible()), (app_launch.KNOWS, True, False))
        self.click(page.back)
        self.assertEqual((page.state, page.back.isVisible(), page.start.isVisible()), (app_launch.CHOOSE, False, True))

    def test_closing_or_a_signal_leaves_at_any_time_and_nothing_starts(self):
        for how in ("close", "signal"):
            page = self.page(Launch(answer=lambda choice: (object(), None)))
            self.now += 1
            self.click(page.start)
            page.made_by.join(5)
            if how == "close":
                page.close_requested = True
            else:
                page.signal_number, page.signal_count = 15, 1
            page.tick()
            with self.subTest(how=how):
                self.assertEqual((page.leave, page.config), (True, None))

    def test_the_buttons_stand_apart_inside_the_page_at_every_size_and_no_key_presses_one(self):
        from PySide6 import QtCore, QtTest
        for size in ((1280, 800), (960, 600), (1920, 1080), (900, 1200)):
            page = self.page(size=size)
            with self.subTest(size=size):
                for state in (app_launch.CHOOSE, app_launch.KNOWS):
                    page.turn(state)
                    shown = [widget for widget in page.made if widget.isVisible()]
                    glass = []
                    for widget in shown:
                        side = round(app_launch.ROOM * widget.scale)
                        area = widget.geometry().adjusted(side, side, -side, -side)
                        self.assertTrue(page.rect().contains(area), widget.text())
                        self.assertGreaterEqual(area.height(), 40 * widget.scale)
                        self.assertFalse([one for one in glass if one.intersects(area)], widget.text())
                        glass.append(area)
        page.turn(app_launch.CHOOSE)
        self.now += 1
        for key in (QtCore.Qt.Key.Key_Return, QtCore.Qt.Key.Key_Space):
            QtTest.QTest.keyClick(page.start, key)
            QtTest.QTest.keyClick(page, key)
        self.assertEqual(page.launch.asked, [])

    def test_every_text_fits_its_button_and_stands_on_dark(self):
        from PySide6 import QtGui
        page = self.page()
        for widget in page.made:
            if widget.tube:
                continue
            font = QtGui.QFont(widget.font())
            for text, size, bold, apart in ((widget.text(), widget.size_, True, 1), (widget.small, 18, False, 0)):
                font.setPixelSize(size)
                font.setBold(bold)
                wide = QtGui.QFontMetricsF(font).horizontalAdvance(text) + apart * len(text)
                self.assertLess(wide, widget.area[2] - 12, text)
        for ink, ground in ((look.TEXT, look.over(app_retro.HALO, look.GLASS, 140)), (look.SOFT, look.GLASS),
                            (look.MAGENTA, "#1c0a35"), (look.AMBER, look.NIGHT), (look.TEXT, look.over(look.MAGENTA, look.GLASS, 73))):
            self.assertGreaterEqual(look.contrast(ink, ground), 4.5, (ink, ground))

    def test_nothing_on_the_pages_is_green(self):
        page = self.page(Launch(note=words.AFTER_CRASH))
        for state in (app_launch.CHOOSE, app_launch.KNOWS, app_launch.READY):
            page.turn(state)
            self.app.processEvents()
            picture = page.grab().toImage()
            for x in range(0, picture.width(), 7):
                for y in range(0, picture.height(), 7):
                    colour = picture.pixelColor(x, y)
                    red, green, blue = colour.red(), colour.green(), colour.blue()
                    self.assertFalse(green > 60 and green > 1.15 * max(red, blue), (state, x, y, (red, green, blue)))


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class LaunchedRunTests(app_tests.Pages):
    """A run that was started on the launch screen, with a scripted worker and the test's own clock."""

    def launched(self, **options):
        options.setdefault("read_headset", lambda: dict(app_tests.SAME))
        options.setdefault("again", app_tests.allowed)
        self.saved = []
        options.setdefault("after", lambda report: self.saved.append(report) or True)
        config = self.config(flows.FLOW_LIVE, run_seconds=613.0, **{"notices": ("\n".join(confirmation.LAUNCH_NOTICE),), **options})
        window = display_window.create_window(config, worker_factory=window_tests.FakeWorker, clock=lambda: self.now,
                                              view=app_launch.parts()[1])
        window.timer.stop()
        window.launch_now()
        window.show()
        self.addCleanup(window.hide)
        self.app.processEvents()
        self.current = window
        return window, window_tests.FakeWorker.made[-1]

    def shown(self, seconds=30, **options):
        window, worker = self.launched(**options)
        self.advance(2_000)
        worker.on_event(("display", "first_frame", self.now))
        self.advance(seconds * 1000, step=500)
        return window, worker

    def finished_by(self, final, **options):
        window, worker = self.shown(**options)
        if final["reason"] == "stop_button":
            self.press(display_window.TEXT_STOP)
        worker.on_event(("report", final))
        self.advance(50)
        return window

    def answer(self, window, text):
        self.advance(1_300)
        widget = next(one for one in window.score.made if one.text() == text)
        self.assertTrue(widget.isEnabled())
        widget.click()
        self.app.processEvents()

    ROWS = (("tvmonitor", 9.0), ("cat", 21.0))

    def good(self, reason="stop_button"):
        return app_tests.report("cancelled" if reason == "stop_button" else "completed", reason, rows=self.ROWS)

    def test_the_run_begins_at_once_and_stop_works_from_the_first_moment(self):
        window, worker = self.launched()
        self.assertEqual((window.phase, worker.started, self.offered()), ("run", True, ["Stop"]))
        self.assertTrue(window.getting_ready())
        self.assertFalse(window.count.isVisible())
        window.grab()  # Drawn, whatever its size.
        window.resize(960, 600)
        window.grab()
        self.press(display_window.TEXT_STOP)
        self.assertEqual((worker.stopped, window.getting_ready()), (1, False))

    def test_the_running_page_is_the_apps_own(self):
        window, _ = self.shown(seconds=7)
        self.assertEqual((window.getting_ready(), window.count.isVisible(), window.count.text(), window.body.text()),
                         (False, True, "0:07", words.RUNNING))

    def test_after_a_good_run_one_page_asks_one_question(self):
        for reason in ("stop_button", "output_bound"):
            with self.subTest(reason=reason):
                window = self.finished_by(self.good(reason))
                self.assertEqual((window.phase, self.offered(), window.final), ("watch", [], None))
                self.assertTrue(window.score.isVisible())
                self.assertEqual((window.score.count, window.score.longest), (2, [("cat", 21.0), ("tv", 9.0)]))
                self.assertFalse(any(widget.isEnabled() for widget in window.score.made))  # Stop was just there.
                window.hide()

    def test_yes_and_again_saves_the_report_and_asks_for_the_launch_screen(self):
        window = self.finished_by(self.good())
        self.answer(window, words.PLAY_AGAIN)
        self.assertEqual((window.again, window.leave, len(self.saved)), (True, False, 1))
        block = self.saved[0]["window"]
        self.assertEqual((block["watch"]["state"], block["watch"]["answer"], block["watch"]["seconds"], block["notices_shown"],
                          block["starting_state"], block["confirmation"]),
                         ("held", "unchanged", 0, [1], None, guidance.OPERATOR_WINDOW))
        self.assertEqual(set(block), set(flows.WINDOW_KEYS))

    def test_yes_and_quit_saves_the_report_and_leaves(self):
        window = self.finished_by(self.good("output_bound"))
        self.answer(window, words.QUIT)
        self.assertEqual((window.again, window.leave, len(self.saved)), (False, True, 1))

    def test_no_says_what_to_do_and_offers_no_other_start(self):
        window = self.finished_by(self.good())
        self.answer(window, words.NOT_NORMAL)
        self.assertEqual((window.again, window.leave, window.phase, window.title.text(), self.offered()),
                         (False, False, "result", "PROBLEM", ["Close"]))
        self.assertEqual(self.saved[0]["window"]["watch"]["answer"], "changed")
        self.assertFalse(window.score.isVisible())

    def test_no_second_run_is_offered_where_the_headset_forbids_it_and_the_page_says_so(self):
        window = self.finished_by(self.good(), again=lambda _reading, _whole=True: "steamvr_restarted")
        self.answer(window, words.PLAY_AGAIN)
        self.assertEqual((window.again, window.phase, self.offered()), (False, "result", ["Close"]))
        self.assertIn("SteamVR has restarted", window.body.text())

    def test_a_report_that_could_not_be_saved_is_said_before_the_app_closes(self):
        window = self.finished_by(self.good(), after=lambda _report: False)
        self.answer(window, words.QUIT)
        self.assertEqual((window.leave, window.phase), (False, "result"))
        self.assertIn("could not be saved", window.body.text())

    def test_the_headset_taken_off_ends_on_the_same_page(self):
        window = self.finished_by(app_tests.report("presence_ended", "standby", rows=self.ROWS))
        self.assertTrue(window.score.isVisible())

    def test_any_other_end_keeps_the_pages_that_say_what_happened(self):
        window = self.finished_by(app_tests.report("cancelled", "stop_button", clean=False))
        self.assertEqual((window.phase, window.score), ("panel", None))
        self.press(display_window.TEXT_PANEL_GONE)
        self.assertEqual((window.phase, window.score), ("watch", None))
        window.hide()
        window = self.finished_by(app_tests.report("error", "camera_source_failed"))
        self.assertEqual((window.phase, window.score, window.config.watch_seconds > 0), ("watch", None, True))
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual((window.phase, self.offered()), ("result", ["Close"]))
        self.assertIn("open the app again", window.body.text())
        window.hide()
        window, worker = self.launched()
        worker.on_event(("report", app_tests.report("refused", "fixed_hud_output_not_approved", launched=False,
                                                    refusal="scope_record_expired")))
        self.advance(50)
        self.assertEqual((window.phase, window.score, window.title.text()), ("result", None, "NOT STARTED"))
        self.assertEqual(window.body.text(), "Press Close, then open the app again.")


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class WholeAppTests(window_tests.WindowTests):
    """``run_launched`` with real time: the launch screen, two runs, and the end."""

    def test_two_runs_each_after_its_own_press_on_start_with_the_choices_kept(self):
        from PySide6 import QtCore, QtWidgets
        saved, pages = [], []

        def answer(choice):
            return self.config(flows.FLOW_LIVE, plan_seconds=choice["seconds"], notices=("one page",), guard_seconds=0.05,
                               read_headset=lambda: dict(app_tests.SAME), again=app_tests.allowed,
                               after=lambda report: saved.append(report) or True), None
        launch = Launch(answer=answer)

        def drive():
            page = next((one.page for one in QtWidgets.QApplication.topLevelWidgets()
                         if one.isVisible() and getattr(one, "page", None)), None)
            if page is None:
                return
            if hasattr(page, "press_start"):
                if page not in pages:
                    pages.append(page)
                    if len(pages) == 1:
                        page.choices[("seconds", 600)].click()
                if len(pages) == 3:
                    page.close_requested = True
                elif page.state == app_launch.CHOOSE and page.clock() - page.shown_at > app_launch.START_GUARD:
                    page.start.click()
            elif page.score is not None and page.score.made[0].isEnabled() and page.final is None:
                page.score.made[0].click()
            elif page.worker is not None and page.first_presented_ns is None:
                page.worker.on_event(("display", "first_frame", time.monotonic_ns()))
                page.worker.on_event(("report", app_tests.report("completed", "output_bound", rows=(("cat", 3.0),))))
        timer = QtCore.QTimer()
        timer.timeout.connect(drive)
        timer.start(20)
        self.addCleanup(timer.stop)
        app_launch.run_launched(launch, worker_factory=window_tests.FakeWorker)
        self.assertEqual([choice["seconds"] for choice, _ in launch.asked], [600, 600])
        self.assertEqual((len(saved), len(pages), len(window_tests.FakeWorker.made)), (2, 3, 2))


# The borrowed helpers' own tests run in their own modules.
for _case in (LaunchedRunTests, WholeAppTests):
    for _name in dir(_case):
        if _name.startswith("test_") and _name not in vars(_case):
            setattr(_case, _name, None)
del _case  # Or the loader would find its tests a second time.


if __name__ == "__main__":
    unittest.main()
