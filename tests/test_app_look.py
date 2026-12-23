"""The app window's look (work-order items L33 and L34): its tables, and its pages as they are drawn, pixel by pixel.

What the pages say and do is ``tests/test_app_window.py``'s. Cloud checks only:
offscreen windows with a scripted worker. Nothing here reaches a device, and a
page drawn in the cloud is not the page seen in the headset.
"""
import ast
import contextlib
import io
import math
from pathlib import Path
import unittest

from sightcircuit.hud import app_look as look
from sightcircuit.hud import app_words as words
from sightcircuit.hud import display_guide as flows
from tests import test_app_window as app_tests
from tests import test_display_window as window_tests
from tests.test_app_window import reading, report

ROOT = Path(__file__).resolve().parents[1]
QT = window_tests.QT
if QT:
    import numpy
    from PySide6 import QtCore, QtGui, QtWidgets
    from sightcircuit.hud import display_window
SIZES = (*window_tests.SIZES, (640, 480))


def picture(widget):
    """``widget`` as it is drawn: rows of pixels, each red, green and blue, as whole numbers to reckon with."""
    image = widget.grab().toImage().convertToFormat(QtGui.QImage.Format.Format_RGB32)
    return numpy.array(image.constBits()).reshape(image.height(), image.width(), 4)[:, :, 2::-1].astype(int)


def rgb(colour):
    return [int(colour[at:at + 2], 16) for at in (1, 3, 5)]


def named(pixels):
    """The middle colour of some pixels, as ``#rrggbb``: the glass, not a letter's edge."""
    return "#" + "".join(f"{round(value):02x}" for value in numpy.median(pixels.reshape(-1, 3), axis=0))


def near(pixels, colour, by=40):
    """Which of the pixels have ``colour``, or nearly."""
    return abs(pixels - rgb(colour)).max(axis=2) <= by


def place(widget, window):
    return QtCore.QRect(widget.mapTo(window, QtCore.QPoint(0, 0)), widget.size())


def part(pixels, area):
    return pixels[max(0, area.top()):area.bottom() + 1, max(0, area.left()):area.right() + 1]


class LookTests(unittest.TestCase):
    """The look's promises: legible in every light, Stop the one red button and the largest, letters of its own."""

    def grounds(self):
        """What a text can stand on: the page, and the panel's glass in each of its lights."""
        yield from (look.NIGHT, look.DUSK)
        for mood in look.MOODS:
            yield look.over(look.MOOD_COLOUR[mood], look.GLASS, look.GLASS_PANEL)  # The panel's glass at its brightest.

    def test_every_text_is_legible_on_its_ground(self):
        for ground in self.grounds():
            for text in (look.TEXT, look.SOFT, look.CYAN, look.MAGENTA, look.AMBER):
                with self.subTest(ground=ground, text=text):
                    self.assertGreaterEqual(look.contrast(text, ground), 7)
            for mood in look.MOODS:  # The headings' coloured glass; the light inside it is ``TEXT``'s.
                self.assertGreaterEqual(look.contrast(look.MOOD_COLOUR[mood], ground), 4.5)
        self.assertAlmostEqual(look.contrast("#ffffff", "#000000"), 21.0, places=3)

    def test_a_buttons_words_and_edge_are_legible_in_every_state(self):
        for role in look.ROLES:
            colour = look.ROLE_COLOUR[role]
            with self.subTest(role=role):
                live = look.STOP_GLASS if role == look.STOP else (look.over(colour, look.GLASS, look.GLASS_LIT),)
                for glass in live:
                    self.assertGreaterEqual(look.contrast(look.TEXT, glass), 7)
                self.assertGreaterEqual(look.contrast(look.NIGHT, colour), 6 if role == look.STOP else 7)  # Lit through.
                dark = look.over(colour, look.GLASS, look.GLASS_UNLIT)  # Not live yet, and where its light has come to.
                for glass in (dark, look.over(colour, dark, look.FILL[role])):
                    self.assertGreaterEqual(look.contrast(look.UNLIT, glass), 4.5)
                for ground in (look.NIGHT, look.DUSK):
                    self.assertGreaterEqual(look.contrast(look.over(colour, ground, look.EDGE_UNLIT), ground), 3)

    def test_nothing_that_is_painted_behind_a_buttons_words_hides_them(self):
        """The same promise, read from the pixels: what is under the words, in every state and as the button fills."""
        import numpy
        from PySide6 import QtCore, QtGui, QtWidgets
        app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        self.assertIsNotNone(app)
        Button = look.shapes(QtCore, QtGui, QtWidgets, QtWidgets.QPushButton).NeonButton

        def light(rgb):
            part = rgb / 255
            part = numpy.where(part <= 0.04045, part / 12.92, ((part + 0.055) / 1.055) ** 2.4)
            return part @ (0.2126, 0.7152, 0.0722)
        for role in look.ROLES:
            button = Button("Start", role)
            button.set_unit(26)
            button.resize(button.sizeHint().width() if role != look.STOP else 1222, button.sizeHint().height())
            metrics = QtGui.QFontMetrics(button.shown_font())
            wide, high = metrics.horizontalAdvance(button.shown_text()) // 2, metrics.capHeight() // 2
            button.setText("")
            fills = [(part / 100, False, False, look.UNLIT, 4.5) for part in range(0, 100, 3)]
            for charge, live, held, words_colour, least in (*fills, (1.0, True, False, look.TEXT, 7),
                                                            (1.0, True, True, look.NIGHT, 7)):
                button.setEnabled(live)
                button.setDown(held)
                button.set_charge(charge)
                image = button.grab().toImage().convertToFormat(QtGui.QImage.Format.Format_RGB888)
                rows = numpy.array(image.constBits()).reshape(image.height(), image.bytesPerLine())[:, :image.width() * 3]
                middle, centre = image.height() // 2, image.width() // 2
                under = light(rows.reshape(image.height(), image.width(), 3)[middle - high:middle + high,
                                                                            centre - wide:centre + wide].astype(float))
                own = light(numpy.array([int(words_colour[at:at + 2], 16) for at in (1, 3, 5)], float))
                lowest = ((numpy.maximum(under, own) + 0.05) / (numpy.minimum(under, own) + 0.05)).min()
                with self.subTest(role=role, charge=charge, live=live, held=held):
                    self.assertGreaterEqual(lowest, least)

    def test_stop_is_the_only_red_button_and_the_largest(self):
        self.assertEqual([role for role in look.ROLES if look.ROLE_COLOUR[role] == look.RED], [look.STOP])
        for table in (look.ROLE_HEIGHT, look.ROLE_TEXT):
            self.assertEqual(max(table, key=table.get), look.STOP)
            self.assertGreater(table[look.STOP], 1.5 * max(size for role, size in table.items() if role != look.STOP))
        self.assertEqual([role for role, width in look.ROLE_WIDTH.items() if width is None], [look.STOP])  # Page-wide.
        self.assertNotIn(look.RED, look.MOOD_COLOUR.values())  # Red is Stop's alone.
        self.assertEqual(len(set(look.MOOD_COLOUR.values())), len(look.MOODS))

    def test_every_heading_can_be_drawn_in_letters_that_differ(self):
        for title in (*words.TITLES, words.RUNNING_LEGEND, *map(words.clock_words, range(0, 1801, 59)), "30", "9"):
            with self.subTest(title=title):
                wide, letters = look.placed(title)
                self.assertEqual([character for character, _ in letters], list(title.replace(" ", "")))  # None left out.
                points = [(at + x, y) for character, at in letters for line in look.TUBES[character] for x, y in line]
                self.assertTrue(all(-0.01 <= x <= wide + 0.01 and 0 <= y <= look.GRID_HIGH for x, y in points), title)
        self.assertEqual((look.placed(""), look.placed("?")), ((0.0, []), (0.0, [])))
        self.assertEqual(len(set(look.TUBES.values())), len(look.TUBES))  # No two letters are drawn alike.
        for square, rounded in ("DO", "D0", "B8"):  # What is easily taken for another differs in its left corners.
            self.assertTrue({(0, 0), (0, 6)} <= {point for line in look.TUBES[square] for point in line}, square)
            self.assertFalse({(0, 0), (0, 6)} & {point for line in look.TUBES[rounded] for point in line}, rounded)
        self.assertEqual({look.placed(digit)[0] for digit in "0123456789"}, {4.0})  # So that a clock stands still.

    def test_the_rings_marks_can_be_counted(self):
        for seconds, step, count in ((10, 1, 10), (30, 5, 6), (84, 10, 9), (100, 10, 10), (600, 60, 10), (1800, 300, 6)):
            with self.subTest(seconds=seconds):
                self.assertEqual([round(mark * seconds, 6) for mark in look.marks(seconds)],
                                 [step * index for index in range(count)])
        self.assertEqual(look.marks(0), ())
        self.assertTrue(all(len(look.marks(seconds)) <= 12 for seconds in range(1, 1801)))

    def test_a_movement_begins_at_once_and_settles(self):
        way = [look.eased(part / 10) for part in range(11)]
        self.assertEqual((way[0], way[-1], look.eased(-1), look.eased(9)), (0, 1, 0, 1))
        self.assertEqual(way, sorted(way))
        self.assertGreater(way[5], 0.8)
        self.assertLessEqual(look.ARRIVE_MS, 200)

    def test_the_apps_code_holds_no_image_no_camera_and_no_detector_and_no_gate(self):
        for path in ("sightcircuit/hud/app_window.py", "sightcircuit/hud/app_words.py", "sightcircuit/hud/app_look.py",
                     "sightcircuit/runtime/headset.py"):
            tree = ast.parse((ROOT / path).read_text())
            names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
            names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            imported = {alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
                        for alias in node.names}
            imported |= {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
            with self.subTest(path=path):
                self.assertFalse(names & {"QImage", "QPixmap", "QIcon", "QMovie", "QFontDatabase", "imread", "imwrite",
                                          "VideoCapture", "frombuffer", "QCamera", "write_record", "Popen", "system"})
                self.assertFalse({name for name in imported if any(part in name for part in (
                    "detection", "sources", "camera_helper", "export_reader", "cv2", "numpy", "commands",
                    "observed_frames", "overlay", "scope", "subprocess"))})
                self.assertFalse({name for name in imported if name in ("gates", "sightcircuit.gates")})


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class DrawnTests(app_tests.Pages):
    """The pages as the wearer sees them: a widget that holds a text does not yet show it."""

    def prose(self, window):
        return (window.tagline, window.big, window.body, window.line, window.plan, window.notice_label,
                window.notice_more, window.hint)

    def test_every_part_of_a_page_is_drawn_and_no_line_of_a_text_is_left_out(self):
        now = [reading()]
        window = self.app_window(read_headset=lambda: now[0], run_number=(2, 3))

        def check(page):
            self.advance(300)  # Its parts have arrived.
            self.app.processEvents()
            pixels = picture(window)

            def ink(widget, colour, area=None):
                """How many of ``widget``'s pixels on the page have ``colour``."""
                area = widget.rect() if area is None else area
                return int(near(part(pixels, QtCore.QRect(widget.mapTo(window, area.topLeft()), area.size())), colour).sum())
            with self.subTest(page=page):
                for widget in self.prose(window):
                    if widget.isVisible() and widget.text().strip():
                        colour = widget.palette().color(widget.foregroundRole()).name()
                        for _, line in widget.laid(widget.width())[1]:  # Every line of it, in its own place.
                            band = QtCore.QRect(0, round(line.position().y()), widget.width(), round(line.height()))
                            self.assertGreater(ink(widget, colour, band), 5, widget.text()[:40])
                for name in window.title.text().split():
                    self.assertGreater(ink(window.title, look.TEXT), 25 * len(name), name)
                if window.count.isVisible():
                    self.assertTrue(window.count.text() or window.count.symbol)
                    room = QtCore.QRect(0, 0, window.count.width() // 2, window.count.height() // 2)
                    room.moveCenter(window.count.rect().center())
                    self.assertGreater(ink(window.count, look.TEXT, room), 25, window.count.text() or window.count.symbol)
                    if window.count.legend:  # Over the time.
                        room = QtCore.QRect(0, round(window.count.height() * 0.2), window.count.width(),
                                            round(window.count.height() * 0.1))
                        self.assertGreater(ink(window.count, look.TEXT, room), 25, window.count.legend)
                for text, widget in window.buttons.items():
                    if widget.isVisible():
                        self.assertGreater(ink(widget, look.TEXT if widget.isEnabled() else look.UNLIT), 25, text)
                for said, warn in window.strip.items:
                    self.assertGreater(ink(window.strip, look.AMBER if warn else look.SOFT), 10, said)
        check("home")
        now[0] = reading(charger_online=False, throttled=True, battery_pct=14.0)
        self.advance(6_000)
        check("home with warnings")
        self.press(display_window.TEXT_COLOUR_STABLE)
        check("first notice")
        self.press(display_window.TEXT_NEXT)
        check("second notice")
        now[0] = reading()
        self.advance(6_000)
        self.press(display_window.TEXT_START)
        check("starting")
        worker = window_tests.FakeWorker.made[-1]
        worker.on_event(("display", "first_frame", self.now))
        now[0] = reading(charger_online=False)
        self.reading_during_the_run(window)
        self.assertEqual((window.strip.words(), window.count.legend), (("NO CHARGER",), "BOXES ON"))
        check("running")
        self.press(display_window.TEXT_STOP)
        check("stopping")
        worker.on_event(("report", report("cancelled", "stop_button")))
        self.advance(50)
        check("look around")
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        check("last")

    def test_while_the_boxes_are_on_the_page_is_the_time_one_line_and_stop_and_nothing_else(self):
        for size in SIZES:
            with self.subTest(size=size):
                window, worker = self.running(size=size)
                self.advance(70_000, step=500)
                stop = window.buttons[display_window.TEXT_STOP]
                self.assertEqual((window.count.text(), window.count.legend, self.offered(),
                                  [text for text in self.texts(window) if text.strip()]),
                                 ("1:10", "BOXES ON", ["Stop"], [words.RUNNING]))
                places = [place(widget, window) for widget in (window.count, window.body, stop)]
                for above, below in zip(places, places[1:]):  # One under the other, all in the middle.
                    self.assertLessEqual(above.bottom(), below.top())
                self.assertTrue(all(abs(area.center().x() - size[0] / 2) <= 2 for area in places), places)
                pixels = picture(window)
                for area in places:
                    part(pixels, area)[:] = rgb(look.NIGHT)
                self.assertTrue((pixels == rgb(look.NIGHT)).all())  # No frame, no lines, no strip: the ground alone.
                self.press(display_window.TEXT_STOP)
                self.assertEqual(([text for text in self.texts(window) if text.strip()], window.count.legend),
                                 ([words.STOPPING], ""))
                worker.on_event(("report", report("cancelled", "stop_button")))
                self.advance(50)  # The run is over: the page is a page again.
                self.assertEqual((window.panel.bare, window.title.isVisible(), window.strip.name),
                                 (False, True, words.APP_NAME))
                window.hide()

    def test_a_page_after_the_run_is_laid_out_as_one_that_had_no_run(self):
        for size in SIZES:
            with self.subTest(size=size):
                home = self.app_window(size=size)
                self.advance(100)
                self.app.processEvents()
                window, worker = self.running(size=size)
                self.assertEqual(window.body.align, QtCore.Qt.AlignmentFlag.AlignHCenter)
                worker.on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
                self.advance(500)
                self.app.processEvents()
                self.assertEqual((window.phase, window.body.align), ("panel", QtCore.Qt.AlignmentFlag.AlignLeft))
                self.assertEqual(window.count.geometry(), home.count.geometry())
                self.assertEqual((window.title.x(), window.title.width()), (home.title.x(), home.title.width()))
                self.assertEqual((window.big.x(), window.body.x()), (home.big.x(), home.big.x()))
                floor = [picture(page)[-12:-2] for page in (home, window)]  # Its lines are back at the page's sides.
                self.assertTrue((floor[0] == floor[1]).all())
                self.assertGreater(len({tuple(pixel) for pixel in floor[0].reshape(-1, 3)}), 20)
                window.hide()
                home.hide()

    def test_the_strip_is_cleared_as_the_run_begins_and_a_warning_is_drawn_at_once(self):
        now = [reading()]
        window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0, read_headset=lambda: now[0], run_number=(2, 3))
        self.assertEqual((window.strip.name, window.strip.items, window.strip.battery), ("", (), None))
        worker.on_event(("display", "first_frame", self.now))
        self.advance(3_000)

        class Paints(QtCore.QObject):
            seen = 0

            def eventFilter(self, _watched, event):
                Paints.seen += event.type() == QtCore.QEvent.Type.Paint
                return False
        paints = Paints()
        window.strip.installEventFilter(paints)
        now[0] = reading(charger_online=False)
        self.reading_during_the_run(window)
        window.strip.removeEventFilter(paints)
        self.assertEqual((window.strip.words(), Paints.seen), (("NO CHARGER",), 1))
        pixels = picture(window)
        lit = near(part(pixels, place(window.strip, window)), look.AMBER)
        self.assertGreater(int(lit.sum()), 100)  # And the wearer sees it: in the middle, and nothing beside it.
        columns = lit.any(axis=0).nonzero()[0]
        self.assertTrue(abs((columns[0] + columns[-1]) / 2 - window.strip.width() / 2) < window.unit(), columns)
        self.assertGreater(columns[-1] - columns[0], 6 * window.unit())  # "NO CHARGER" in the body's size, or larger.

    def test_a_button_is_drawn_dark_until_it_can_be_pressed_and_fills_from_the_left(self):
        def drawn(window, button):
            """The button's pixels, without the light around it."""
            self.app.processEvents()
            reach = max(3, round(button.unit * look.REACH))
            return part(picture(window), place(button, window).adjusted(reach, reach, -reach, -reach))

        def words_and_glass(pixels):
            """The brightest colour in the middle, where the words are, and the glass just above them."""
            high, wide = pixels.shape[:2]
            middle = pixels[high // 4:-high // 4, wide // 3:-wide // 3].reshape(-1, 3)
            order = middle.sum(axis=1).argsort()
            return named(middle[order[-12:]]), named(pixels[round(high * 0.13):round(high * 0.18), wide // 3:-wide // 3])

        def run():
            return self.started(flows.FLOW_LIVE, run_seconds=613.0)[0]
        for page, text in ((self.app_window, display_window.TEXT_COLOUR_STABLE),
                           (self.app_window, display_window.TEXT_SOMETHING_ELSE), (run, display_window.TEXT_STOP)):
            page = page()
            button = page.buttons[text]
            with self.subTest(button=button.shown_text()):
                self.advance(600)  # About half of its wait.
                self.assertTrue(not button.isEnabled() and 0.4 < button.charge < 0.75, button.charge)
                pixels = drawn(page, button)
                said, glass = words_and_glass(pixels)
                self.assertLess(look.contrast(said, look.UNLIT), 1.2, said)  # Its words are the quiet ones,
                self.assertGreaterEqual(look.contrast(said, glass), 4.2)  # legible,
                self.assertLess(look.contrast(glass, look.GLASS), 1.5, glass)  # on dark glass: Stop's is not red yet.
                high, wide = pixels.shape[:2]
                rows, front = slice(round(high * 0.84), round(high * 0.9)), round(wide * button.charge)
                filled, empty = (named(pixels[rows, at - 8:at]) for at in (front - 4, front + 40))
                self.assertGreater(look.contrast(filled, look.GLASS), look.contrast(empty, look.GLASS) + 0.02)
                edge = named(pixels[high // 3:high // 2, :1])
                self.assertGreaterEqual(look.contrast(edge, look.DUSK), 2.8, edge)
                self.advance(1_000)
                self.assertTrue(button.isEnabled())
                said, glass = words_and_glass(drawn(page, button))
                self.assertLess(look.contrast(said, look.TEXT), 1.1, said)  # Now they are bright, on lit glass.
                self.assertGreaterEqual(look.contrast(said, glass), 7)
                if button.role == look.STOP:
                    red, green, blue = rgb(glass)
                    self.assertTrue(red > 120 and green < 40 and blue < 60, glass)

    def test_nothing_that_is_painted_behind_a_buttons_words_hides_them(self):
        """What is under the words, in every state and as the button fills."""
        def light(pixels):
            shares = pixels / 255
            shares = numpy.where(shares <= 0.04045, shares / 12.92, ((shares + 0.055) / 1.055) ** 2.4)
            return shares @ (0.2126, 0.7152, 0.0722)
        Button = look.shapes(QtCore, QtGui, QtWidgets, QtWidgets.QPushButton).NeonButton
        for role in look.ROLES:
            button = Button("Start", role)
            button.set_unit(26)
            button.resize(button.sizeHint().width() if role != look.STOP else 1222, button.sizeHint().height())
            metrics = QtGui.QFontMetrics(button.shown_font())
            wide, high = metrics.horizontalAdvance(button.shown_text()), metrics.capHeight()
            behind = QtCore.QRect(0, 0, wide, high)
            behind.moveCenter(button.rect().center())
            button.setText("")
            fills = [(share / 100, False, False, look.UNLIT, 4.5) for share in range(0, 100, 3)]
            for charge, live, held, colour, least in (*fills, (1.0, True, False, look.TEXT, 7),
                                                      (1.0, True, True, look.NIGHT, 7)):
                button.setEnabled(live)
                button.setDown(held)
                button.set_charge(charge)
                under, own = light(part(picture(button), behind)), light(numpy.array(rgb(colour)))
                lowest = ((numpy.maximum(under, own) + 0.05) / (numpy.minimum(under, own) + 0.05)).min()
                with self.subTest(role=role, charge=charge, live=live, held=held):
                    self.assertGreaterEqual(lowest, least)

    def test_pointing_at_a_live_button_lights_it(self):
        window = self.app_window()
        yes = window.buttons[display_window.TEXT_COLOUR_STABLE]
        for live in (False, True):
            self.advance(1_500 if live else 300)
            self.app.processEvents()
            pictures = []
            for under in (False, True):
                yes.setAttribute(QtCore.Qt.WidgetAttribute.WA_UnderMouse, under)
                pictures.append(picture(yes))
            with self.subTest(live=live):
                self.assertEqual(yes.isEnabled(), live)
                self.assertEqual(bool((pictures[0] == pictures[1]).all()), not live)

    def test_red_is_stops_alone_on_every_page_as_it_is_drawn(self):
        bad = reading(charger_online=False, throttled=True, battery_pct=14.0)

        def check(page, window):
            self.advance(1_500)
            self.app.processEvents()
            pixels = picture(window)
            red, green, blue = (pixels[:, :, index] for index in range(3))
            found = (red > 110) & (green < 0.55 * red) & (blue < 0.7 * red)
            stop = window.buttons[display_window.TEXT_STOP]
            if stop.isVisible():
                self.assertGreater(part(found, place(stop, window)).mean(), 0.5, page)
                part(found, place(stop, window))[:] = False
            self.assertEqual(int(found.sum()), 0, page)
        window = self.app_window(read_headset=lambda: bad)
        check("home", window)
        self.press(display_window.TEXT_COLOUR_STABLE)
        check("notice", window)
        window, worker = self.running(read_headset=lambda: bad)
        self.reading_during_the_run(window)
        self.assertEqual(len(window.strip.items), 3)
        check("running", window)
        worker.on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
        self.advance(50)
        check("are they gone", window)
        self.press(display_window.TEXT_PANEL_SHOWN)
        check("look around", window)
        self.press(display_window.TEXT_CHANGED)
        check("confirm", window)
        self.press(display_window.TEXT_CONFIRM_CHANGED)
        check("last", window)

    def test_every_text_has_a_legible_colour_on_the_page_and_a_warning_is_lit(self):
        def colour(widget):
            return widget.palette().color(widget.foregroundRole()).name()

        def glass(window):
            """The panel's glass as it is drawn, at its brightest, beside its texts."""
            area, unit = place(window.panel, window), window.unit()
            beside = QtCore.QRect(area.left() + round(0.7 * unit), area.top() + unit // 2, round(0.4 * unit),
                                  area.height() - 4 * unit)
            rows = numpy.median(part(picture(window), beside), axis=1)
            return "#" + "".join(f"{round(value):02x}" for value in rows[rows.sum(axis=1).argmax()])

        def check(page):
            self.advance(300)  # Its parts have arrived.
            self.app.processEvents()
            for ground in {look.NIGHT, look.DUSK, glass(window)}:
                for widget in self.prose(window):
                    with self.subTest(page=page, widget=widget.objectName(), ground=ground):
                        self.assertGreaterEqual(look.contrast(colour(widget), ground), 7)
        now = [reading(charger_online=False)]
        window = self.app_window(read_headset=lambda: now[0])
        check("home")
        self.assertEqual(colour(window.line), look.AMBER)
        now[0] = reading()
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT)
        self.advance(6_000)
        check("notice")
        self.assertEqual((window.line.text(), colour(window.line)), ("You can start now", look.CYAN))
        self.press(display_window.TEXT_START)
        check("starting")
        window_tests.FakeWorker.made[-1].on_event(("display", "first_frame", self.now))
        check("running")
        window_tests.FakeWorker.made[-1].on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
        self.advance(50)
        check("are they gone")
        self.press(display_window.TEXT_PANEL_GONE)
        check("look around")

    def test_the_ring_is_drawn_from_the_top_clockwise_and_the_time_stands_clear_of_it(self):
        window, _worker = self.running()
        self.advance(150_000, step=1_000)  # A quarter of ten minutes.
        self.app.processEvents()
        pixels, dial = picture(window).sum(axis=2), window.count
        middle, unit = place(dial, window).center(), dial.unit
        radius = (min(dial.width(), dial.height()) - 2 * unit * look.REACH - max(2.0, unit * look.ACCENT * 1.35)) / 2

        def light(hour):
            """How bright the ring is where a clock has ``hour``."""
            turn = math.radians(hour * 30)
            x, y = middle.x() + radius * math.sin(turn), middle.y() - radius * math.cos(turn)
            return pixels[round(y) - 2:round(y) + 4, round(x) - 2:round(x) + 4].max()
        lit = [light(hour) > 500 for hour in (0.5, 1.5, 2.5, 3.5, 4.5, 6, 7.5, 9, 10.5, 11.5)]
        self.assertEqual(lit, [True] * 3 + [False] * 7)
        self.assertGreater(light(3), 700)  # The hand, where the time stands now.
        for side in (-1, 1):  # Between the time and the ring's marks, which begin at 0.86 of its radius.
            column = middle.x() + round(side * 0.79 * radius)
            clear = pixels[middle.y() - round(radius * 0.22):middle.y() + round(radius * 0.22),
                           column - round(radius * 0.03):column + round(radius * 0.03)]
            self.assertLess(clear.max(), 200)

    def test_no_heading_is_wider_than_its_place(self):
        for size in SIZES:
            window = self.app_window(size=size)
            for title in words.TITLES:
                window.title.setText(title)
                self.app.processEvents()
                with self.subTest(size=size, title=title):
                    self.assertLessEqual(window.title.cell(window.title.width()) * (look.placed(title)[0] + look.TUBE),
                                         window.title.width())
            window.hide()

    def test_a_text_that_has_room_stands_in_the_looks_own_size(self):
        window = self.app_window(size=(1920, 1080))
        self.advance(100)
        unit = window.fontInfo().pixelSize()
        self.assertEqual((window.big.fontInfo().pixelSize(), window.tagline.fontInfo().pixelSize()),
                         (round(unit * look.QUESTION), unit))

    def test_an_error_while_painting_costs_that_painting_alone(self):
        window, _worker = self.running()
        self.app.processEvents()
        said, before = [], QtCore.qInstallMessageHandler(lambda _kind, _where, text: said.append(text))
        self.addCleanup(QtCore.qInstallMessageHandler, before)
        errors, marks = io.StringIO(), window.count.marks
        with contextlib.redirect_stderr(errors):
            window.count.marks = None  # The dial cannot be painted now.
            window.count.update()
            self.app.processEvents()
        self.assertIn("TypeError", errors.getvalue())
        window.count.marks = marks
        self.advance(3_000)
        self.assertEqual([text for text in said if "paint" in text.lower()], [])  # No painter was left open.
        self.press(display_window.TEXT_STOP)


if __name__ == "__main__":
    unittest.main()
