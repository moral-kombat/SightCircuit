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
from unittest import mock

from sightcircuit.camera import confirmation
from sightcircuit.camera import guide as guidance
from sightcircuit.hud import app_look as look
from sightcircuit.hud import app_words as words
from sightcircuit.hud import display_guide as flows
from sightcircuit.runtime import run_guard
from tests import test_app_window as app_tests
from tests import test_display_window as window_tests
from tests import test_run_guard as guard_tests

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
                     ("MOVES", "glide", words.MOVES, 0),
                     ("NAMES", "no_strength", (("CAT 87%", "how strong a match", False), ("CAT", "the name alone", True)), 0))
        self.model, self.knows, self.note = "YOLOX-NANO", tuple(class_names("yolox-nano")), note
        self.answer, self.asked, self.refused, self.now = answer, [], None, dict(app_tests.SAME)
        self.rest = 0

    def read(self):
        return dict(self.now)

    def refusal(self, _reading):
        return self.refused

    def rests(self):
        return self.rest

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
        for name in (*words.PROBLEMS, *words.START_REFUSED, "scope_record_expired", "made_up"):
            said = words.start_refused(name)
            self.assertTrue(said.endswith("."), name)
            self.assertNotIn("Press Close", said)  # The launch screen has no Close: its button is Quit.
        self.assertEqual({words.start_refused(name) for name in ("scope_record_expired", "scope_run_id_used", "made_up")},
                         {words.NOT_READY})  # The next press makes a new approval.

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

    def later(self, page, seconds=1.0):
        """``seconds`` on, with what the page does by its clock."""
        self.now += seconds
        page.tick()

    def picture(self, page):
        """The page as it is drawn, as rows of ``(red, green, blue)`` by its own pixels."""
        self.app.processEvents()
        return page.grab().toImage()

    def inked(self, picture, area, colour, near=40):
        """How many pixels of ``area`` (on the canvas) are all but ``colour``."""
        scale, left, top = app_retro.fitted(picture.width(), picture.height())
        x, y, wide, high = area
        wanted = [int(colour[at:at + 2], 16) for at in (1, 3, 5)]
        found = 0
        for column in range(int(left + x * scale), int(left + (x + wide) * scale)):
            for row in range(int(top + y * scale), int(top + (y + high) * scale)):
                seen = picture.pixelColor(column, row)
                found += max(abs(one - other) for one, other in zip((seen.red(), seen.green(), seen.blue()), wanted)) < near
        return found

    def made(self, page):
        page.made_by.join(5)
        page.tick()

    def test_everything_that_can_be_chosen_is_on_the_page_and_nothing_is_made_before_start(self):
        page = self.page()
        self.assertEqual(sorted(key for key in page.choices), sorted(
            [("seconds", seconds) for seconds in (100, 300, 600, 1800)] + [("one_colour", False), ("one_colour", True)]
            + [("glide", glide) for glide in (0.5, 1.0, 2.0)] + [("no_strength", False), ("no_strength", True)]))
        self.assertEqual(page.chosen, {"seconds": 1800, "one_colour": False, "glide": 0.5, "no_strength": False})
        self.now += 60
        page.tick()
        self.assertEqual((page.launch.asked, page.config, page.leave), ([], None, False))

    def test_a_press_on_start_asks_once_with_what_is_chosen_and_not_on_the_pages_own_thread(self):
        config = object()
        page = self.page(Launch(answer=lambda choice: (config, None)))
        for key, value in (("seconds", 300), ("one_colour", True), ("glide", 2.0), ("no_strength", True)):
            self.click(page.choices[(key, value)])
            self.assertEqual([one.isChecked() for (name, _), one in page.choices.items() if name == key].count(True), 1)
        self.later(page)
        self.click(page.start)
        self.assertEqual((page.state, page.start.isVisible()), (app_launch.READY, False))
        page.press_start()  # A second press that was on its way.
        self.made(page)
        self.assertEqual(page.launch.asked, [({"seconds": 300, "one_colour": True, "glide": 2.0, "no_strength": True}, False)])
        self.assertIs(page.config, config)

    def test_a_press_that_was_meant_for_the_page_before_does_not_start(self):
        page = self.page()
        for _ in range(8):  # Presses that keep coming, each before the wait is over: it begins anew every time.
            self.later(page, app_launch.START_GUARD * 0.8)
            self.assertFalse(page.start.isEnabled())
            self.click(page.start)
        self.later(page, app_launch.START_GUARD * 0.8)
        self.click(page)  # Beside it too.
        self.later(page, app_launch.START_GUARD * 0.8)
        self.assertEqual((page.state, page.launch.asked, page.start.isEnabled()), (app_launch.CHOOSE, [], False))
        self.later(page, app_launch.START_GUARD * 0.3)
        self.assertTrue(page.start.isEnabled())

    def test_a_refused_start_comes_back_to_the_choices_and_says_why(self):
        launch = Launch()
        page = self.page(launch)
        self.click(page.choices[("seconds", 600)])
        self.later(page)
        self.click(page.start)
        self.made(page)
        self.assertEqual((page.state, page.config, page.chosen["seconds"]), (app_launch.CHOOSE, None, 600))
        self.assertEqual(page.said, "The app's files are not the ones that were checked. Ask the Frame manager to check the app.")
        launch.refused = "headset_throttled"
        self.later(page)
        self.click(page.start)
        self.assertEqual((page.state, page.said, len(launch.asked)),
                         (app_launch.CHOOSE, words.START_REFUSED["headset_throttled"], 1))

        def breaks(_choice):
            raise RuntimeError("anything")
        launch.refused, launch.answer = None, breaks
        self.later(page)
        self.click(page.start)
        self.made(page)
        self.assertEqual((page.state, page.config), (app_launch.CHOOSE, None))
        self.assertTrue(page.said)

    def test_why_start_did_nothing_makes_way_for_what_the_last_run_left_once_it_no_longer_holds(self):
        launch = Launch(note=words.AFTER_CRASH)
        page = self.page(launch)
        launch.refused = "headset_throttled"
        self.later(page)
        self.click(page.start)
        self.later(page, 30)
        self.assertEqual(page.said, words.START_REFUSED["headset_throttled"])  # It is hot still.
        launch.refused = None
        self.later(page, 6)
        self.assertEqual(page.said, words.AFTER_CRASH)

    def test_cancel_goes_back_and_what_was_made_meanwhile_starts_nothing(self):
        held, configs = threading.Event(), []

        def slow(choice):
            held.wait(5)
            configs.append(object())
            return configs[-1], None
        page = self.page(Launch(answer=slow))
        self.later(page)
        self.click(page.start)
        self.assertEqual([one.text() for one in page.made if one.isVisible()], ["CANCEL"])
        self.click(page.cancel)
        self.assertEqual(page.state, app_launch.CHOOSE)
        first = page.made_by
        self.later(page)
        self.click(page.start)  # Another press, while the first one's run is still being made.
        held.set()
        first.join(5)
        self.made(page)
        self.assertEqual((page.leave, page.config is configs[-1] or page.config in configs, len(page.launch.asked)), (False, True, 2))
        page = self.page(Launch(answer=lambda choice: (object(), None)))
        self.later(page)
        self.click(page.start)
        self.click(page.cancel)
        page.made_by.join(5)
        self.later(page)
        self.assertEqual((page.state, page.config), (app_launch.CHOOSE, None))

    def test_quick_presses_on_cancel_start_nothing_and_cancel_lies_on_no_other_button(self):
        from PySide6 import QtCore
        page = self.page(Launch(answer=lambda choice: (object(), None)))
        self.later(page)
        self.click(page.start)
        spot = page.cancel.geometry().center()
        glass = page.cancel.geometry().adjusted(*(round(side * page.cancel.room * page.cancel.scale) for side in (1, 1, -1, -1)))
        app_tests.tap(page, spot)
        self.assertEqual(page.state, app_launch.CHOOSE)
        for widget in page.made:
            if widget.isVisible():
                self.assertFalse(widget.geometry().intersects(glass), widget.text())
        for place in (spot, page.start.geometry().center()):  # On Start too the wait begins anew with each of them.
            for at in range(12):
                self.now += 0.35
                page.tick()
                app_tests.tap(page, QtCore.QPoint(place), second=at % 2 == 0)
            self.assertEqual((page.state, len(page.launch.asked), page.config), (app_launch.CHOOSE, 1, None))
        self.later(page)
        app_tests.tap(page, page.start.geometry().center())
        self.made(page)
        self.assertEqual(len(page.launch.asked), 2)

    def test_the_second_of_two_quick_presses_on_start_is_not_a_cancel(self):
        page = self.page(Launch(answer=lambda choice: (object(), None)))
        self.later(page)
        spot = page.start.geometry().center()
        app_tests.tap(page, spot)
        app_tests.tap(page, spot, second=True)
        self.assertEqual((page.state, len(page.launch.asked)), (app_launch.READY, 1))

    def test_cancel_holds_when_the_run_was_ready_to_begin(self):
        page = self.page(Launch(answer=lambda choice: (object(), None)))
        self.later(page)
        self.click(page.start)
        self.made(page)
        self.assertIsNotNone(page.config)
        self.click(page.cancel)
        self.assertEqual((page.state, page.config), (app_launch.CHOOSE, None))

    def test_quit_leaves(self):
        page = self.page()
        self.click(page.quit)
        self.assertTrue(page.leave)

    def test_after_a_display_error_start_rests_says_so_and_comes_back_by_itself(self):
        launch = Launch(answer=lambda choice: (object(), None), note=words.AFTER_CRASH)
        launch.rest = 120
        page = self.page(launch)
        self.assertEqual(self.picture(page), self.picture(page))
        resting = self.picture(page)
        for _ in range(3):
            self.later(page, 30)
            self.assertFalse(page.start.isEnabled())
            self.click(page.start)
        self.assertEqual((page.state, launch.asked, page.chosen["glide"]), (app_launch.CHOOSE, [], 0.5))
        self.click(page.choices[("glide", 2.0)])  # What can be chosen can be chosen meanwhile.
        self.assertEqual(page.chosen["glide"], 2.0)
        launch.rest = 0
        self.later(page)
        self.assertTrue(page.start.isEnabled())
        rested = self.picture(page)
        # Two lines of amber while it rests, the rest's own first; one, what the last run left, afterwards.
        self.assertGreater(self.inked(resting, (200, 252, 880, 25), look.AMBER), 300)
        self.assertGreater(self.inked(resting, (200, 278, 880, 25), look.AMBER), 300)
        self.assertEqual(self.inked(rested, (200, 250, 880, 12), look.AMBER), 0)
        self.assertGreater(self.inked(rested, (200, 262, 880, 30), look.AMBER), 300)
        self.click(page.start)
        self.made(page)
        self.assertEqual(len(launch.asked), 1)
        launch.rest = 1  # A rest that begins while the page is open holds Start too.
        page.turn(app_launch.CHOOSE)
        self.later(page)
        self.assertFalse(page.start.isEnabled())

    def test_the_rest_alone_is_said_too_and_the_page_is_drawn_anew_when_it_begins_and_ends_and_not_between(self):
        launch = Launch()
        launch.rest = 120
        page, place = self.page(launch), (120, 250, 1040, 54)
        self.assertEqual(page.said, "")
        self.assertGreater(self.inked(self.picture(page), place, look.AMBER), 300)
        with mock.patch.object(page, "update") as update:
            for rest, drawn in ((119, 0), (60, 0), (0, 1), (0, 0), (5, 1), (4, 0), (0, 1)):
                launch.rest = rest
                update.reset_mock()
                self.later(page, 0.1)
                self.assertEqual(update.call_count, drawn, rest)
        self.assertEqual(self.inked(self.picture(page), place, look.AMBER), 0)

    def test_a_crash_in_the_last_run_is_said_before_the_next_start(self):
        self.assertEqual(self.page(Launch(note=words.AFTER_CRASH)).said, words.AFTER_CRASH)
        self.assertEqual(self.page().said, "")

    def test_the_list_names_all_the_model_knows_and_goes_back(self):
        page = self.page()
        self.assertEqual((page.list_button.text(), page.list_button.small), ("80 THINGS", "see the list"))
        self.click(page.list_button)
        self.assertEqual((page.state, page.back.isVisible(), page.start.isVisible()), (app_launch.KNOWS, True, False))
        self.click(page.back)
        self.assertEqual((page.state, page.back.isVisible(), page.start.isVisible()), (app_launch.CHOOSE, False, True))

    def test_closing_or_a_signal_leaves_at_any_time_and_nothing_starts(self):
        for how in ("close", "signal"):
            page = self.page(Launch(answer=lambda choice: (object(), None)))
            self.later(page)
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
                        side = round(widget.room * widget.scale)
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
            for text, size, bold, apart in ((widget.text(), widget.size_, True, 1), (widget.small, 20, False, 0)):
                font.setPixelSize(size)
                font.setBold(bold)
                wide = QtGui.QFontMetricsF(font).horizontalAdvance(text) + apart * len(text)
                self.assertLess(wide, widget.area[2] - 12, text)
        for ink, ground in ((look.TEXT, look.over(app_retro.HALO, look.GLASS, 95 + 40)), (look.SOFT, look.GLASS),
                            (look.MAGENTA, look.NIGHT), (look.AMBER, look.NIGHT), (look.CYAN, look.GLASS),
                            (look.TEXT, look.over(look.MAGENTA, look.GLASS, 28 + 40))):
            self.assertGreaterEqual(look.contrast(ink, ground), 7, (ink, ground))
        self.assertGreaterEqual(look.contrast(look.UNLIT, look.GLASS), 4.5)  # A button that cannot be pressed yet.

    def test_every_reason_for_no_start_fits_the_page(self):
        from PySide6 import QtCore, QtGui
        font = QtGui.QFont(self.page().font())
        font.setPixelSize(21)
        font.setBold(True)
        for name in (*words.PROBLEMS, *words.START_REFUSED, "made_up"):
            for text in (words.start_refused(name), words.AFTER_CRASH, f"{words.DISPLAY_RESTS}\n{words.AFTER_CRASH}",
                         f"{words.DISPLAY_RESTS}\n{words.AFTER_LOST}"):
                area = QtGui.QFontMetricsF(font).boundingRect(QtCore.QRectF(0, 0, 1040, 1000),
                                                              int(QtCore.Qt.TextFlag.TextWordWrap.value), text)
                self.assertLessEqual((area.width() <= 1040, area.height() <= 54), (True, True), (name, text))
                self.assertGreater(54, area.height() - 1, text)

    def test_what_has_to_be_read_is_drawn(self):
        page = self.page(Launch(note=words.AFTER_CRASH))
        picture = self.picture(page)
        for line in range(2):  # The two approved lines, whole: their first and their last words too.
            for left in (290, 640, 880):
                self.assertGreater(self.inked(picture, (left, 718 + 34 * line, 100, 34), look.TEXT), 60, (line, left))
        self.assertGreater(self.inked(picture, (240, 250, 800, 54), look.AMBER), 500)
        self.assertEqual(self.inked(self.picture(self.page()), (240, 250, 800, 54), look.AMBER), 0)
        for row in range(4):
            self.assertGreater(self.inked(picture, (150, 332 + 68 * row, 160, 56), look.MAGENTA, 60), 60, row)
        launch = Launch()
        launch.now["charger_online"] = False
        self.assertGreater(self.inked(self.picture(self.page(launch)), (900, 10, 340, 44), look.AMBER), 60)
        self.assertEqual(self.inked(picture, (900, 10, 340, 44), look.AMBER), 0)
        page.turn(app_launch.KNOWS)
        picture = self.picture(page)
        for index, name in enumerate(page.launch.knows):
            column, row = divmod(index, 16)
            self.assertGreater(self.inked(picture, (86 + column * 228, 142 + row * 30.6, 226, 30), look.TEXT, 90), 8, name)

    def test_the_choice_made_is_the_lit_one_and_start_is_not_lit_while_it_is_dead(self):
        page = self.page()

        def lit(widget):
            x, y, wide, _ = widget.area
            return self.inked(self.picture(page), (x + 8, y + 8, wide / 6, 8), look.over(app_retro.HALO, look.GLASS, 95), 60)
        cyan, white = page.choices[("one_colour", True)], page.choices[("one_colour", False)]
        self.assertGreater(lit(white), 200)
        self.assertEqual(lit(cyan), 0)
        self.click(cyan)
        page.setFocus()
        self.assertGreater(lit(cyan) + self.inked(self.picture(page), (750, 408, 60, 8), look.over(app_retro.HALO, look.GLASS, 135),
                                                  60), 100)
        self.assertEqual(lit(white), 0)
        area = (400, 634, 480, 48)
        dead = self.inked(self.picture(page), area, look.MAGENTA, 60)
        self.later(page)
        self.assertGreater(self.inked(self.picture(page), area, look.MAGENTA, 60), dead + 300)

    def test_the_page_that_gets_ready_names_no_stop_and_says_that_it_checks(self):
        page = self.page(Launch(answer=lambda choice: (object(), None)))
        self.later(page)
        self.click(page.start)
        picture = self.picture(page)
        self.assertEqual(self.inked(picture, (200, 536, 880, 60), look.TEXT), 0)  # There is no Stop on it to press.
        self.assertGreater(self.inked(picture, (330, 350, 140, 40), look.TEXT), 100)
        self.assertEqual(self.inked(picture, (560, 350, 160, 40), look.TEXT), 0)  # The camera is not yet under way.
        with mock.patch.object(words, "CHECKING", words.READY_STEPS[0]):
            self.assertNotEqual(self.picture(page), picture)  # It does not say that anything was checked yet.

    def test_nothing_on_the_pages_is_green_and_nothing_red(self):
        page = self.page(Launch(note=words.AFTER_CRASH))
        for state in (app_launch.CHOOSE, app_launch.KNOWS, app_launch.READY):
            page.turn(state)
            for live in (False, True):
                if live:
                    self.later(page)
                self.no_green_and_no_red(self.picture(page), state)

    def no_green_and_no_red(self, picture, page):
        for x in range(0, picture.width(), 5):
            for y in range(0, picture.height(), 5):
                colour = picture.pixelColor(x, y)
                red, green, blue = colour.red(), colour.green(), colour.blue()
                self.assertFalse(green > 60 and green > 1.15 * max(red, blue), (page, x, y, (red, green, blue)))
                self.assertFalse(red > 110 and red > 2 * max(green, blue), (page, x, y, (red, green, blue)))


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
        self.advance(window.guard_seconds() * 1000 + 100)
        widget = next(one for one in window.score.made if one.text() == text)
        self.assertTrue(widget.isEnabled())
        widget.click()
        self.app.processEvents()

    ROWS = (("tvmonitor", 9.0), ("cat", 21.0))
    picture, inked, no_green_and_no_red = (LaunchPageTests.picture, LaunchPageTests.inked, LaunchPageTests.no_green_and_no_red)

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

    def test_no_answer_lies_where_stop_was_at_any_size_and_the_page_follows_the_windows(self):
        for size in ((1280, 800), (960, 600), (1920, 1080), (900, 1200), (1600, 900)):
            with self.subTest(size=size):
                window, worker = self.launched()
                window.resize(*size)
                worker.on_event(("display", "first_frame", self.now))
                self.advance(3_000)
                self.app.processEvents()
                stop = window.buttons[display_window.TEXT_STOP]
                was = stop.rect().translated(stop.mapTo(window, stop.rect().topLeft()))
                worker.on_event(("report", self.good("output_bound")))
                self.advance(50)
                self.app.processEvents()
                for widget in window.score.made:
                    side = round(widget.room * widget.scale)
                    self.assertFalse(widget.geometry().adjusted(side, side, -side, -side).intersects(was), widget.text())
                window.resize(1000, 700)
                self.app.processEvents()
                self.assertEqual(window.score.size(), window.size())
                window.hide()

    def test_where_cancel_was_the_run_has_its_stop(self):
        """Cancel came just too late, and is pressed again."""
        launch_page, _ = app_launch.parts()
        for size in ((1280, 800), (960, 600), (1920, 1080), (1600, 900)):
            with self.subTest(size=size):
                page = launch_page(Launch(), clock=lambda: 0.0)
                page.timer.stop()
                page.resize(*size)
                page.place()
                spot = page.cancel.geometry().center()
                page.deleteLater()
                window, worker = self.launched()
                window.resize(*size)
                self.advance(window.guard_seconds() * 1000 + 50)
                self.app.processEvents()
                app_tests.tap(window, spot)
                self.assertEqual(worker.stopped, 1)
                window.hide()

    def test_presses_that_keep_coming_after_stop_answer_nothing(self):
        window, worker = self.shown()
        self.press(display_window.TEXT_STOP)
        worker.on_event(("report", self.good()))
        self.advance(50)
        for at in range(20):  # On an answer, and beside it; each within the wait.
            self.advance(2_000)
            self.assertFalse(any(one.isEnabled() for one in window.score.made))
            app_tests.tap(window.score, window.score.made[0].geometry().center() if at % 2 else window.score.rect().center(),
                          second=at % 4 > 1)
        self.assertEqual((window.final, window.phase), (None, "watch"))
        self.advance(2_500)
        self.assertTrue(all(one.isEnabled() for one in window.score.made))

    def test_what_the_page_after_a_run_says_is_drawn(self):
        window = self.finished_by(self.good())
        self.advance(3_000)
        picture = self.picture(window)
        self.assertGreater(self.inked(picture, (225, 340, 480, 70), look.TEXT), 800)  # The question.
        self.assertGreater(self.inked(picture, (775, 216, 180, 90), look.TEXT), 200)  # What was named,
        self.assertGreater(self.inked(picture, (965, 216, 95, 90), look.CYAN), 100)  # and how long.
        self.no_green_and_no_red(picture, "score")

    def test_the_time_is_the_runs_own(self):
        ended = {**self.good("output_bound"), "config": {"seconds": 100}}
        window, worker = self.shown(seconds=99, plan_seconds=100)
        self.advance(5_000)  # The boxes went at its limit; its report took four seconds more.
        worker.on_event(("report", ended))
        self.advance(50)
        self.assertEqual((window.score.seconds, window.score.short), (100, ""))
        window.hide()
        window, worker = self.shown(seconds=100, plan_seconds=1800)
        worker.on_event(("report", app_tests.kept_short_report("copied", 1800)))
        self.advance(50)
        self.assertEqual((round(window.score.seconds), window.score.short), (100, "For now a run is kept this short."))

    def test_every_name_the_model_knows_fits_its_place(self):
        from PySide6 import QtGui
        window = self.finished_by(app_tests.report("completed", "output_bound", rows=(("baseball glove", 4.0),)))
        picture = self.picture(window)
        self.assertGreater(self.inked(picture, (775, 216, 185, 40), look.TEXT), 150)
        self.assertEqual(self.inked(picture, (974, 216, 14, 40), look.TEXT), 0)  # Not cut: it ends before its place does.
        font = QtGui.QFont(window.font())
        font.setPixelSize(16)
        font.setBold(True)
        for name in class_names("yolox-nano"):
            self.assertLess(QtGui.QFontMetricsF(font).horizontalAdvance(name.upper()) + len(name), 198, name)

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

    # ---- what the app watches itself (item L47) ----------------------------------------------------------------------
    def guarded(self, script=guard_tests.SAID, seconds=30, **options):
        """A run with its watches on, under a pretend journal; ``seconds`` None: no picture has come yet."""
        self.journal = guard_tests.Journal(self, script)
        self.guard = run_guard.RunGuard(self.journal.root)
        self.addCleanup(self.guard.stop)
        window, worker = (self.launched(run_guard=self.guard, **options) if seconds is None
                          else self.shown(seconds=seconds, run_guard=self.guard, **options))
        if script is not None:
            self.assertTrue(guard_tests.until(self.journal.children))
        return window, worker

    def goes_wrong(self, name):
        if name == "memory":
            self.journal.memory(5 * 10 ** 9 - 1_100_000_000)
            self.advance(6_000, step=500)
        else:
            self.journal.say(guard_tests.DRIVER * 2)
            self.assertTrue(guard_tests.until(lambda: self.guard.journal.error))
            self.advance(50)

    def child_gone(self):
        self.assertTrue(guard_tests.until(lambda: not self.journal.running() and not guard_tests.threads()))

    def test_a_display_error_and_a_fall_of_the_memory_end_the_run_as_stop_does_and_say_so(self):
        for name in flows.ENDED_GUARD:
            with self.subTest(name=name):
                window, worker = self.guarded()
                self.assertEqual((worker.stopped, window.stop_ns), (0, None))
                self.goes_wrong(name)
                self.assertEqual((worker.stopped, window.ended_by, window.body.text(), window.phase),
                                 (1, name, words.STOPPING, "run"))
                self.goes_wrong("memory")
                self.assertEqual(worker.stopped, 1)  # Once.
                worker.on_event(("report", self.good()))
                self.advance(50)
                self.child_gone()
                self.assertEqual(window.score.stopped, words.STOPPED_EARLY[name])
                self.assertGreater(window.guard_seconds(), window.config.guard_seconds)  # As after the wearer's Stop.
                self.answer(window, words.PLAY_AGAIN)
                self.assertEqual((window.again, len(self.saved)), (True, 1))
                final, block = self.saved[0], self.saved[0]["window"]
                self.assertEqual((final["status"], final["reason"], block["ended_by"], block["watch"]["answer"]),
                                 ("cancelled", name, name, "unchanged"))
                said = block[flows.RUN_GUARD]
                self.assertEqual((set(block) - set(flows.WINDOW_KEYS), said["ended_run"], said["display_watched"],
                                  said["memory_watched"]), ({"run_guard"}, name, True, True))
                self.assertAlmostEqual(said["after_seconds"], 34.5 if name == "display_error" else 37, delta=3)
                window.hide()

    def test_what_is_noticed_when_the_run_has_ended_by_itself_did_not_end_it(self):
        """The run's limit, or the headset off, came first: the worker's report says so, and the page and the report too."""
        for name in flows.ENDED_GUARD:
            for final in (self.good("output_bound"), app_tests.report("presence_ended", "standby", rows=self.ROWS)):
                with self.subTest(name=name, status=final["status"]):
                    window, worker = self.guarded()
                    self.goes_wrong(name)
                    worker.on_event(("report", final))
                    self.advance(50)
                    self.assertEqual((window.score.stopped, window.score.short), (None, words.NOTICED_LATE[name]))
                    self.answer(window, words.QUIT)
                    block = self.saved[-1]["window"]
                    said = block[flows.RUN_GUARD]
                    self.assertEqual((self.saved[-1]["status"], self.saved[-1]["reason"], block["ended_by"], said["noticed"],
                                      said["ended_run"]), (final["status"], final["reason"], "run", name, None))
                    self.assertGreater(said["after_seconds"], 20)
                    window.hide()

    def test_without_cause_the_run_goes_on_and_ends_as_ever(self):
        window, worker = self.guarded()
        self.journal.say("i915 0000:00:02.0: vblank timeout\n")
        for available in (4_100_000_000, 5_000_000_000):
            self.journal.memory(available)
            self.advance(6_000, step=500)
        self.assertEqual((worker.stopped, window.stop_ns), (0, None))
        worker.on_event(("report", self.good("output_bound")))
        self.advance(50)
        self.child_gone()
        self.assertIsNone(window.score.stopped)
        self.answer(window, words.QUIT)
        self.assertEqual(self.saved[0]["window"][flows.RUN_GUARD],
                         {"display_watched": True, "memory_watched": True, "noticed": None, "after_seconds": None,
                          "ended_run": None})

    def test_a_journal_that_nobody_can_follow_costs_the_run_nothing_and_the_report_says_so(self):
        for script in (None, guard_tests.ENDS):
            with self.subTest(script=script):
                window, worker = self.guarded(script)
                self.assertTrue(guard_tests.until(lambda: not self.guard.journal.followed))
                self.advance(1_000)
                self.assertEqual((worker.stopped, window.phase), (0, "run"))
                self.press(display_window.TEXT_STOP)
                worker.on_event(("report", self.good()))
                self.advance(50)
                self.assertIsNone(window.score.stopped)
                self.answer(window, words.QUIT)
                self.assertIs(self.saved[0]["window"][flows.RUN_GUARD]["display_watched"], False)
                window.hide()

    def test_the_watch_ends_with_every_end_of_the_run(self):
        def signalled(window, worker):
            window.signal_number, window.signal_count = 15, 1
            self.advance(50)
            worker.on_event(("report", self.good()))

        def closed(window, worker):
            window.close_requested = True
            self.advance(50)
            worker.on_event(("report", self.good()))

        def unresponsive(window, _worker):
            self.press(display_window.TEXT_STOP)
            self.advance(2 * window.config.stop_grace_seconds * 1000 + 1_000, step=500)
        ends = {"signal": signalled, "closed": closed, "unresponsive": unresponsive,
                "its own": lambda _, worker: worker.on_event(("report", self.good("output_bound"))),
                "a fault": lambda _, worker: worker.on_event(("report", app_tests.report("error", "camera_source_failed"))),
                "no report": lambda _, worker: worker.on_event(("report", None)),
                "headset off": lambda _, worker: worker.on_event(("report", app_tests.report("presence_ended", "standby")))}
        for name, end in ends.items():
            for script in (guard_tests.SILENT, guard_tests.FLOODS):
                with self.subTest(end=name, script=script):
                    window, worker = self.guarded(script, seconds=1)
                    self.assertTrue(self.journal.running())
                    end(window, worker)
                    self.advance(50)
                    self.assertNotEqual(window.phase, "run")
                    self.child_gone()
                    window.hide()
        with mock.patch.object(window_tests.FakeWorker, "fail_start", True):
            window, _ = self.guarded(None, seconds=None)
        self.assertEqual(window.phase, "result")
        self.child_gone()

    def test_a_signal_after_the_apps_own_stop_is_the_reports_reason_and_nothing_is_asked(self):
        window, worker = self.guarded()
        self.goes_wrong("display_error")
        window.signal_number, window.signal_count = 15, 1
        self.advance(50)
        worker.on_event(("report", self.good()))
        self.advance(50)
        self.assertEqual((window.leave, window.final["reason"], window.final["window"][flows.RUN_GUARD]["ended_run"]),
                         (True, "signal", "display_error"))

    def test_the_apps_own_stop_with_an_end_that_is_not_confirmed_or_before_the_boxes_keeps_the_earlier_pages(self):
        window, worker = self.guarded()
        self.goes_wrong("memory")
        worker.on_event(("report", app_tests.report("cancelled", "stop_button", clean=False)))
        self.advance(50)
        self.assertEqual((window.phase, window.score), ("panel", None))
        window.hide()
        window, worker = self.guarded(seconds=None, watch_seconds=5)
        self.goes_wrong("display_error")
        self.assertEqual((worker.stopped, window.getting_ready()), (1, False))
        worker.on_event(("report", self.good()))
        self.advance(50)
        self.assertEqual((window.phase, window.score), ("watch", None))
        self.advance(6_000)
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual(window.big.text(), f"{words.STOPPED_EARLY['display_error']} No boxes were shown.")
        self.assertIn(words.REST, window.body.text())

    def test_presses_meant_for_stop_answer_nothing_after_the_apps_own_stop(self):
        window, worker = self.guarded()
        self.goes_wrong("display_error")
        worker.on_event(("report", self.good()))
        self.advance(50)
        for at in range(12):
            self.advance(2_000)
            app_tests.tap(window.score, window.score.made[0].geometry().center() if at % 2 else window.score.rect().center(),
                          second=at % 4 > 1)
        self.assertEqual((window.final, any(one.isEnabled() for one in window.score.made)), (None, False))

    def test_the_page_after_the_apps_own_stop_says_it_whole_at_every_size(self):
        from PySide6 import QtCore, QtGui
        self.assertEqual(words.STOPPED_QUESTION, "The camera and the boxes are off.\nIf you like, rest the headset for a few "
                                                 "minutes.\nDoes the room look normal?")
        left, top, wide, high = app_launch.STOPPED_AREA
        for name, why in words.STOPPED_EARLY.items():
            window, worker = self.guarded()
            self.goes_wrong(name)
            worker.on_event(("report", self.good()))
            self.advance(3_000)
            font = QtGui.QFont(window.font())
            font.setPixelSize(app_launch.STOPPED_SIZE)
            needed = QtGui.QFontMetricsF(font).boundingRect(QtCore.QRectF(0, 0, wide, 1000), int(QtCore.Qt.TextFlag.TextWordWrap.value),
                                                            f"{why}\n{words.STOPPED_QUESTION}")
            self.assertEqual((needed.width() <= wide, needed.height() <= high), (True, True), needed)
            for size in ((1280, 800), (960, 600), (1920, 1080), (900, 1200), (1600, 900)):
                with self.subTest(name=name, size=size):
                    window.resize(*size)
                    picture = self.picture(window)
                    scale = app_retro.fitted(*size)[0]
                    middle = top + high / 2
                    for line in (middle - needed.height() / 2, middle + needed.height() / 2 - 34):  # The first and the last.
                        self.assertGreater(self.inked(picture, (left, line, wide, 34), look.TEXT, 90), 250 * scale ** 2)
                    for beside in ((205, 200, 16, 220), (1059, 200, 16, 220), (225, 172, 830, 8), (225, 444, 830, 8)):
                        self.assertEqual(self.inked(picture, beside, look.TEXT, 90), 0, beside)
                    if size == (960, 600):
                        self.no_green_and_no_red(picture, name)
                        self.assertEqual(self.inked(picture, (0, 60, 1280, 700), look.AMBER, 40), 0)
            window.hide()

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


    def app_run(self, launch, drive):
        """``run_launched`` with ``drive(page)`` called every 20 ms for the page that is up."""
        from PySide6 import QtCore, QtWidgets

        def step():
            page = next((one.page for one in QtWidgets.QApplication.topLevelWidgets()
                         if one.isVisible() and getattr(one, "page", None)), None)
            if page is not None:
                drive(page)
        timer = QtCore.QTimer()
        timer.timeout.connect(step)
        timer.start(20)
        self.addCleanup(timer.stop)
        app_launch.run_launched(launch, worker_factory=window_tests.FakeWorker)

    def test_presses_on_one_spot_from_stop_on_never_start_a_second_run(self):
        from PySide6 import QtCore
        for spot in ((500, 660), (800, 600)):
            for every in (0.35, 0.8):
                with self.subTest(spot=spot, every=every):
                    window_tests.FakeWorker.made, saved, told = [], [], {}
                    launch = Launch(answer=lambda choice: (self.config(
                        flows.FLOW_LIVE, plan_seconds=choice["seconds"], notices=("one page",), guard_seconds=0.2,
                        read_headset=lambda: dict(app_tests.SAME), again=app_tests.allowed,
                        after=lambda report: saved.append(report) or True), None))

                    def drive(page):
                        now = time.monotonic()
                        began = told.setdefault("began", now)
                        if now - began > 4:
                            page.close_requested = True
                        elif hasattr(page, "press_start") and not launch.asked:
                            page.start.click()
                        elif getattr(page, "worker", None) is not None and page.first_presented_ns is None:
                            page.worker.on_event(("display", "first_frame", time.monotonic_ns()))
                        elif launch.asked and now - told.get("pressed", now - 1) >= every and not hasattr(page, "press_start"):
                            told["pressed"] = now
                            told["second"] = every < 0.4 and not told.get("second")
                            app_tests.tap(page, QtCore.QPoint(*spot), second=told["second"])
                            if page.stop_ns is not None and not page.report_seen:
                                page.worker.on_event(("report", app_tests.report("cancelled", "stop_button")))
                    self.app_run(launch, drive)
                    self.assertEqual((len(launch.asked), len(window_tests.FakeWorker.made)), (1, 1))
                    self.assertEqual([one["window"]["watch"]["answer"] for one in saved], [None])

    def test_the_window_closed_just_as_the_run_was_ready_starts_nothing(self):
        launch = Launch(answer=lambda choice: (self.config(flows.FLOW_LIVE, plan_seconds=100, notices=("one page",)), None))
        page_class, view = app_launch.parts()

        class Late(page_class):
            def tick(self):
                super().tick()
                if self.config is not None:
                    self.close_requested = True  # Handled after this tick, before the app looks.
        window_tests.FakeWorker.made = []

        def drive(page):
            if hasattr(page, "press_start"):
                page.start.click()
            elif page.worker is not None and not page.report_seen:  # It must not come to this; then it ends at once.
                page.worker.on_event(("report", app_tests.report("completed", "output_bound", clean=False)))
            else:
                page.leave = True
        with mock.patch.object(app_launch, "parts", lambda: (Late, view)):
            self.app_run(launch, drive)
        self.assertEqual((len(launch.asked), window_tests.FakeWorker.made), (1, []))

    def test_a_signal_between_two_pages_ends_the_page_that_comes(self):
        for where in ("run", "launch screen"):
            with self.subTest(where=where):
                window_tests.FakeWorker.made, saved, told = [], [], {"n": 0}
                launch = Launch(answer=lambda choice: (self.config(
                    flows.FLOW_LIVE, plan_seconds=100, notices=("one page",), guard_seconds=0.05,
                    read_headset=lambda: dict(app_tests.SAME), again=app_tests.allowed,
                    after=lambda report: saved.append(report) or True), None))
                hold = []

                def drive(page):
                    if hasattr(page, "press_start"):
                        page.start.click()
                    elif page.score is not None and page.final is None:
                        page.score.made[0].click()
                    elif page.worker is not None and page.first_presented_ns is None:
                        page.worker.on_event(("display", "first_frame", time.monotonic_ns()))
                        page.worker.on_event(("report", app_tests.report("completed", "output_bound")))
                real = app_launch.app_window.new_frame

                def new_frame(*arguments):
                    frame = real(*arguments)
                    held = frame.hold

                    def holding(page):
                        told["n"] += 1
                        if told["n"] == (2 if where == "run" else 3):  # On the page that is just being replaced.
                            frame.page.signal_number, frame.page.signal_count = 15, frame.page.signal_count + 1
                        held(page)
                    frame.hold = holding
                    hold.append(frame)
                    return frame
                with mock.patch.object(app_launch.app_window, "new_frame", new_frame):
                    began = time.monotonic()
                    self.app_run(launch, drive)
                self.assertLess(time.monotonic() - began, 10)
                self.assertEqual((len(launch.asked), len(window_tests.FakeWorker.made)), (1, 0 if where == "run" else 1))


# The borrowed helpers' own tests run in their own modules.
for _case in (LaunchedRunTests, WholeAppTests):
    for _name in dir(_case):
        if _name.startswith("test_") and _name not in vars(_case):
            setattr(_case, _name, None)
del _case  # Or the loader would find its tests a second time.


if __name__ == "__main__":
    unittest.main()
