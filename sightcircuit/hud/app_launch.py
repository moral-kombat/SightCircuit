"""The app as its icon opens it (work-order item L45): a launch screen, a run, and one page after it.

``camera_hud --app`` opens it. The owner asked on 2026-12-27 for a launch
"without any unnecessary warnings or waits", for "a launch screen which
includes any choices" and for "the 80s retro vibe", and decided that their
press on Start is the approval of the run it starts. So:

1. **The launch screen** (``LaunchPage``). How long, which colours, how the
   boxes move, what the recogniser knows, and Start. The two approved lines
   (``camera.confirmation.LAUNCH_NOTICE``) stand under Start in full.
   Nothing is launched and no record is written before that press.
2. **Get ready, and the run** (``LaunchedWindow``). While the run comes up the
   page shows what is done and what is under way, and never more than that. Stop is there from the first moment. Then the app's own run page.
3. **After a run that went as it should**: its time, what was named the
   longest, and one question, whose answer also says what comes next. Any
   other end keeps the app's earlier pages, which say what happened.

How a run is started, stopped, watched and reported is ``display_window``'s, in
its one copy; the pages of a run are ``app_window``'s; the drawing is
``app_retro``'s. ``launch`` is the command's side (``camera_hud.AppLaunch``):
what can be chosen, a reading of the headset, why Start may not go on, and the
approved run itself, made at the press.
"""
import queue
import threading
import time

from ..camera import guide as guidance
from ..camera.confirmation import LAUNCH_NOTICE
from ..runtime import headset
from . import app_look as look
from . import app_retro as retro
from . import app_window
from . import app_words as words
from . import display_guide as flows
from . import display_window as base

SMALLEST_WINDOW = (960, 600)
START_GUARD = 0.6  # Start is dead this long after its page appears: a second press on Play again is not a press on Start.
LOOK_SECONDS = 5.0
ROOM = 14  # Around a button, for its light, on the canvas.
ROWS_FROM, ROW_STEP, ROW_HIGH, ROW_LEFT, ROW_WIDE = 332, 68, 56, 360, 750
NAME_LEFT = 150
CHOOSE, KNOWS, READY = "choose", "knows", "ready"


def parts():
    """The pages' classes for this Qt."""
    from PySide6 import QtCore, QtGui, QtWidgets
    art = retro.painters(QtCore, QtGui)
    Smooth = QtGui.QPainter.RenderHint.Antialiasing

    def canvas(painter, widget):
        """``painter`` on ``widget`` set to the canvas."""
        painter.setRenderHint(Smooth)
        scale, left, top = retro.fitted(widget.width(), widget.height())
        painter.fillRect(widget.rect(), QtGui.QColor(look.NIGHT))
        painter.translate(left, top)
        painter.scale(scale, scale)

    def strip(painter, name, items):
        """The strip along the top: the app's name on a page that has not got it large, and the readings."""
        art.words(painter, (40, 16, 500, 30), name, 18, look.SOFT, bold=True, apart=3, left=True)
        right = retro.WIDE - 40
        for text, warn in reversed(items):
            art.words(painter, (right - 320, 16, 320, 30), text, 18, look.AMBER if warn else look.SOFT, bold=True, apart=2,
                      right=True)
            right -= QtGui.QFontMetricsF(painter.font()).horizontalAdvance(text) + 30

    def ready(painter, lit, kind, line_at=536):
        """What stands behind the run as it comes up: ``lit`` of ``READY_STEPS`` have happened, the next is
        under way. The line on when to press Stop stands at ``line_at``, over Stop."""
        art.ground(painter, 520, (430, 230), 0.55)
        strip(painter, words.APP_NAME, ((kind, False),))
        art.shade(painter, 150, 230, edge=0.1, soft=60, below=True)
        art.tube(painter, words.TITLE_READY, retro.WIDE / 2, 168, 92, look.CYAN)
        wide, gap = 220, 20
        left = (retro.WIDE - 3 * wide - 2 * gap) / 2
        for index, text in enumerate(words.READY_STEPS):
            on, area = index <= lit, (left + index * (wide + gap), 340, wide, 58)
            art.glass(painter, area, look.CYAN if on else look.UNLIT, lit=110 if index < lit else 30 if on else 0,
                      strength=1 if on else 0.3)
            art.words(painter, area, text, 21, look.TEXT if on else look.SOFT, bold=True, apart=2)
        art.shade(painter, line_at - 2, 44, edge=0.12)
        art.words(painter, (0, line_at, retro.WIDE, 40), words.RUNNING, 24, look.TEXT, bold=True)

    class Button(QtWidgets.QAbstractButton):
        """A button on the canvas: ``area`` is its glass there. Only a pointer presses it."""

        def __init__(self, page, area, text, small="", *, colour=look.CYAN, size=24, tube=False, lit=45, name=None):
            super().__init__(page)
            self.area, self.small, self.colour, self.size_, self.tube = area, small, colour, size, tube
            self.lit = lit  # None: a choice, lit when it is the one chosen.
            self.setText(text)
            self.setAccessibleName(name or " ".join(filter(None, (text, small))))
            self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
            self.setAttribute(QtCore.Qt.WidgetAttribute.WA_Hover)

        def keyPressEvent(self, event):
            event.ignore()

        def keyReleaseEvent(self, event):
            event.ignore()

        def place(self, scale, left, top):
            x, y, wide, high = self.area
            self.scale = scale
            self.setGeometry(round(left + (x - ROOM) * scale), round(top + (y - ROOM) * scale),
                             round((wide + 2 * ROOM) * scale), round((high + 2 * ROOM) * scale))

        def hitButton(self, point):
            return self.rect().adjusted(*(round(side * ROOM * self.scale) for side in (1, 1, -1, -1))).contains(point)

        def paintEvent(self, _event):
            with QtGui.QPainter(self) as painter:
                painter.setRenderHint(Smooth)
                painter.scale(self.scale, self.scale)
                wide, high = self.area[2:]
                chosen = self.lit is not None or self.isChecked()
                lit = (self.lit if self.lit is not None else 95 if chosen else 0) + (45 if self.underMouse() else 0)
                art.glass(painter, (ROOM, ROOM, wide, high), self.colour if chosen else look.UNLIT, lit=lit,
                          width=3.4 if self.tube else 2.4 if chosen else 1.6, strength=1.0 if chosen else 0.35)
                if self.tube:
                    art.tube(painter, self.text(), ROOM + wide / 2, ROOM + (high - self.size_) / 2, self.size_, self.colour,
                             wide - 60)
                    return
                ink = look.TEXT if chosen else look.SOFT
                split = high * 0.6 if self.small else high
                art.words(painter, (ROOM, ROOM + (3 if self.small else 0), wide, split), self.text(), self.size_, ink, bold=True,
                          apart=1)
                if self.small:
                    art.words(painter, (ROOM, ROOM + split - 2, wide, high - split), self.small, 18, ink)

    class Page(QtWidgets.QWidget):
        """A page drawn on the canvas, with buttons on it."""

        def __init__(self):
            super().__init__()
            self.made = []

        def button(self, *arguments, press, **options):
            widget = Button(self, *arguments, **options)
            widget.clicked.connect(lambda _=False: press())
            self.made.append(widget)
            return widget

        def resizeEvent(self, event):
            super().resizeEvent(event)
            self.place()

        def place(self):
            for widget in self.made:
                widget.place(*retro.fitted(self.width(), self.height()))

        def paintEvent(self, _event):
            with QtGui.QPainter(self) as painter:
                canvas(painter, self)
                self.draw(painter)

    class LaunchPage(Page):
        """The launch screen. ``config`` is set once the approved run is made; ``leave`` when the app is to close."""

        def __init__(self, launch, chosen=None, said="", clock=time.monotonic):
            super().__init__()
            self.launch, self.clock, self.chosen = launch, clock, dict(chosen or {})
            self.final = self.config = None  # ``final`` as the frame asks a run's page: this one can always be closed.
            self.leave = self.close_requested = False
            self.signal_number, self.signal_count, self.signals_seen = None, 0, 0
            self.state, self.said, self.shown_at, self.made_by = CHOOSE, said or launch.note, clock(), None
            self.arrived = queue.Queue()
            self.reader = headset.Reader(launch.read)
            self.choices = {}
            for index, (_, key, offered, usual) in enumerate(launch.rows):
                gap, top = 14, ROWS_FROM + index * ROW_STEP
                wide = (ROW_WIDE - gap * (max(len(offered), 2) - 1)) / max(len(offered), 2)
                group = QtWidgets.QButtonGroup(self)
                values = [value for _, _, value in offered]
                on = values.index(self.chosen[key]) if self.chosen.get(key) in values else usual
                self.chosen[key] = values[on]
                for place, (large, small, value) in enumerate(offered):
                    area = (ROW_LEFT + place * (wide + gap), top, wide, ROW_HIGH)
                    widget = self.button(area, large, small, lit=None, press=lambda k=key, v=value: self.choose(k, v))
                    widget.setCheckable(True)
                    widget.setChecked(place == on)
                    group.addButton(widget)
                    self.choices[(key, value)] = widget
            self.names_top = ROWS_FROM + len(launch.rows) * ROW_STEP
            self.list_button = self.button((ROW_LEFT, self.names_top, ROW_WIDE, ROW_HIGH), f"{len(launch.knows)} THINGS",
                                           f"{launch.model}: see the list", colour=look.MAGENTA, lit=28,
                                           press=lambda: self.turn(KNOWS))
            self.start = self.button((ROW_LEFT, 612, 560, 92), words.PRESS_START, colour=look.MAGENTA, size=42, tube=True,
                                     lit=50, press=self.press_start)
            self.back = self.button((490, 706, 300, 62), words.BACK, press=lambda: self.turn(CHOOSE))
            self.look_at_headset()
            self.turn(CHOOSE)
            self.timer = QtCore.QTimer(self)
            self.timer.timeout.connect(self.tick)
            self.timer.start(base.TICK_MS)

        def turn(self, state):
            self.state, self.shown_at = state, self.clock()
            for widget in self.made:
                widget.setVisible(state != READY and (widget is self.back) == (state == KNOWS))
            self.update()

        def choose(self, key, value):
            self.chosen[key] = value

        def look_at_headset(self):
            self.reading, self.looked_at = self.reader.now(), self.clock()
            return self.reading

        def press_start(self):
            """The press that approves one run: everything of it is made now, on a thread, while the page says so."""
            if self.state != CHOOSE or self.clock() - self.shown_at < START_GUARD:
                return
            refusal = self.launch.refusal(self.look_at_headset())
            if refusal is not None:
                self.said = words.start_refused(refusal)
                self.update()
                return
            self.turn(READY)
            self.made_by = threading.Thread(target=self.make, args=(dict(self.chosen),), name="app-start", daemon=True)
            self.made_by.start()

        def make(self, choice):
            try:
                self.arrived.put(self.launch.prepare(choice))
            except Exception:  # The command names what it can; whatever else went wrong, the page comes back.
                self.arrived.put((None, "next_run_not_prepared"))

        def tick(self):
            if self.signals_seen < self.signal_count or self.close_requested:
                self.leave = True  # Nothing was launched; a record that was written stays unspent and runs out.
                return
            if self.state == READY and self.config is None:
                try:
                    config, refusal = self.arrived.get_nowait()
                except queue.Empty:
                    return
                if refusal is None:
                    self.config = config
                else:
                    self.said = words.start_refused(refusal)
                    self.turn(CHOOSE)
            elif self.state == CHOOSE and self.clock() - self.looked_at >= LOOK_SECONDS:
                before = self.reading
                if words.strip_items(self.look_at_headset()) != words.strip_items(before):
                    self.update()

        def draw(self, painter):
            if self.state == READY:
                ready(painter, 0, kind_of(self.chosen.get("seconds")))
                return
            items = words.strip_items(self.reading)[0]
            if self.state == KNOWS:
                art.ground(painter, 150)
                strip(painter, words.APP_NAME, items)
                art.tube(painter, words.TITLE_KNOWS, retro.WIDE / 2, 52, 50, look.CYAN)
                art.glass(painter, (50, 128, 1180, 562), look.CYAN, strength=0.6, cut=22)
                names = self.launch.knows
                high = -(-len(names) // 5) or 1
                step = min(36, 490 / high)
                for index, name in enumerate(names):
                    column, row = divmod(index, high)
                    art.words(painter, (86 + column * 228, 142 + row * step, 226, step), name, 20, look.TEXT, left=True)
                art.words(painter, (50, 646, 1180, 34), "Anything else gets no box, or the name of something like it.", 20,
                          look.SOFT)
                return
            art.ground(painter, 306, (228, 182))
            strip(painter, "", items)
            art.shade(painter, 160, 144, soft=48)
            art.tube(painter, words.APP_NAME, retro.WIDE / 2, 164, 76, look.CYAN, 900)
            art.words(painter, (120, 262, retro.WIDE - 240, 36), self.said or words.LAUNCH_SLOGAN, 21 if self.said else 19,
                      look.AMBER if self.said else look.TEXT, bold=True, apart=0 if self.said else 5)
            for index, name in enumerate((*(row[0] for row in self.launch.rows), "NAMES")):
                art.words(painter, (NAME_LEFT, ROWS_FROM + index * ROW_STEP, 200, ROW_HIGH), name, 22, look.MAGENTA, bold=True,
                          apart=4, left=True)
            art.shade(painter, 718, 64)
            for index, line in enumerate(LAUNCH_NOTICE):
                art.words(painter, (0, 718 + 30 * index, retro.WIDE, 32), line, 20, look.TEXT)

    class ScorePage(Page):
        """After a run that went as it should: its time, what it named, and the one question."""

        def __init__(self, parent, seconds, report, items, answered):
            super().__init__()
            self.setParent(parent)
            self.seconds, self.items = seconds, items
            self.count, self.longest = words.seen_longest(report)
            for area, text, colour, size, answer in (((200, 604, 430, 92), words.PLAY_AGAIN, look.CYAN, 28, words.PLAY_AGAIN),
                                                     ((650, 604, 200, 92), words.QUIT, look.MAGENTA, 24, words.QUIT),
                                                     ((870, 604, 210, 92), words.NOT_NORMAL, look.MAGENTA, 24, words.NOT_NORMAL)):
                self.button(area, text, colour=colour, size=size, lit=70 if colour == look.CYAN else 28,
                            press=lambda a=answer: answered(a)).setEnabled(False)

        def draw(self, painter):
            art.ground(painter, 330, (250, 168), 0.8)
            strip(painter, words.APP_NAME, self.items)
            art.shade(painter, 112, 82, soft=36, below=True)
            art.tube(painter, words.TITLE_NICE, retro.WIDE / 2, 112, 80, look.MAGENTA)
            art.glass(painter, (200, 244, 880, 320), look.CYAN, width=2.4, cut=26, strength=0.8)
            for index, (name, text) in enumerate((("TIME", words.clock_words(self.seconds or 0)),
                                                  ("THINGS NAMED", str(self.count)))):
                art.words(painter, (225 + index * 240, 264, 240, 28), name, 18, look.MAGENTA, bold=True, apart=2)
                art.tube(painter, text, 345 + index * 240, 306, 56, look.CYAN, 200)
            art.words(painter, (225, 410, 480, 130), words.END_QUESTION, 24, look.TEXT, wrap=True)
            art.words(painter, (735, 264, 320, 28), "SEEN THE LONGEST", 18, look.MAGENTA, bold=True, apart=2, left=True)
            for index, (name, seconds) in enumerate(self.longest):
                top = 302 + index * 48
                art.words(painter, (735, top, 40, 40), f"{index + 1}.", 21, look.SOFT, bold=True, left=True)
                art.words(painter, (775, top, 200, 40), name.upper(), 22, look.TEXT, bold=True, apart=1, left=True)
                art.words(painter, (955, top, 100, 40), words.clock_words(seconds), 23, look.CYAN, bold=True, right=True)
            if not self.longest:
                art.words(painter, (735, 302, 320, 40), words.NOTHING_NAMED, 20, look.TEXT, left=True)

    def kind_of(seconds):
        """The strip's word for the run's length."""
        if seconds == flows_longest():
            return f"{words.OPEN_RUN} RUN"
        return "" if seconds is None else flows.limit_words(seconds).upper()

    def view(Window, PointerButton):
        """The app's class for one launched run (``display_window.create_window``)."""
        AppWindow = app_window.view(Window, PointerButton)

        class LaunchedWindow(AppWindow):
            score = None

            def launch_now(self):
                """Start was pressed on the launch screen, under the notice: this run begins."""
                self.notices_shown.append(1)
                self.start_run(self.clock())

            # ---- get ready ---------------------------------------------------------------------------------------
            def getting_ready(self):
                return (self.phase == base.PHASE_RUN and self.first_presented_ns is None and self.stop_ns is None
                        and not self.report_seen)

            def size_page(self, unit):
                super().size_page(unit)
                if self.getting_ready():
                    self.count.setVisible(False)

            def paintEvent(self, event):
                if not self.getting_ready():
                    super().paintEvent(event)
                    return
                with QtGui.QPainter(self) as painter:
                    canvas(painter, self)
                    scale, _, top = retro.fitted(self.width(), self.height())
                    stop = self.buttons[base.TEXT_STOP]
                    line_at = (stop.mapTo(self, stop.rect().topLeft()).y() - top) / scale - 52
                    ready(painter, 1, kind_of(self.config.plan_seconds), line_at)

            def show_running(self):
                self.size_page(self.unit())
                super().show_running()
                self.update()

            def show_stopping(self):
                self.size_page(self.unit())
                super().show_stopping()
                self.update()

            # ---- after the run -------------------------------------------------------------------------------------
            def went_well(self):
                """Whether the one page can follow: boxes that came on, an end that was meant, and their going
                confirmed."""
                report = self.report if isinstance(self.report, dict) else {}
                meant = (report.get("status") in ("completed", "presence_ended")
                         or (report.get("status") == "cancelled" and self.ended_by == flows.ENDED_STOP))
                return (meant and self.first_presented_ns is not None and self.terminated_ns is None
                        and self.panel_gone is None and flows.cleanup_confirmed(report))

            def show_phase(self, phase):
                if phase == base.PHASE_WATCH and self.score is None and self.went_well():
                    self.show_score()
                    return
                if self.score is not None:
                    self.score.hide()
                super().show_phase(phase)
                if phase == base.PHASE_RUN:
                    self.say("")
                    self.fit_texts()

            def show_score(self):
                """The one page after the run. The look around is this question, answered when the wearer is ready."""
                self.phase, self.config.watch_seconds = base.PHASE_WATCH, 0
                self.watch_started_ns = self.page_ns = self.clock()
                self.offer()
                items = words.strip_items(self.note_reading(self.read_headset()))[0]
                self.score = ScorePage(self, self.boxes_on(), self.report, items, self.answered)
                self.score.setGeometry(self.rect())
                self.score.place()
                self.score.show()
                self.score.raise_()

            def boxes_on(self):
                return max(0, (self.boxes_off_ns or self.clock()) - self.first_presented_ns) / 1e9

            def resizeEvent(self, event):
                super().resizeEvent(event)
                if self.score is not None:
                    self.score.setGeometry(self.rect())

            def tick_watch(self, now, live):
                if self.score is None:
                    super().tick_watch(now, live)
                    return
                for widget in self.score.made:
                    widget.setEnabled(live)

            def answered(self, answer):
                if self.final is not None:
                    return
                self.watch_ended_ns, self.watch_state = self.clock(), guidance.WATCH_HELD
                self.watch_answer = (guidance.PASSTHROUGH_CHANGED if answer == words.NOT_NORMAL
                                     else guidance.PASSTHROUGH_UNCHANGED)
                self.finish_run()  # The report is saved now, and the last page is there if it has something to say.
                if answer == words.QUIT and self.saved:
                    self.leave = True
                elif answer == words.PLAY_AGAIN and self.again_name is None:
                    self.again = True

            def show_ending(self):
                super().show_ending()
                self.body.setText(words.own_start(self.body.text()))

        return LaunchedWindow

    return LaunchPage, view


def flows_longest():
    return words.TIMES[-1]


def run_launched(launch, *, size=None, **options):
    """Show the app until it is closed: the launch screen, a run for each press on Start, and the page after it.
    ``options`` go to ``display_window.create_window``."""
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    LaunchPage, view = parts()
    frame = app_window.new_frame(app, size, SMALLEST_WINDOW)

    def shown_until(done):
        while not done() and frame.isVisible():
            app.processEvents()
            time.sleep(base.TICK_MS / 1000 / 5)
    page = LaunchPage(launch)
    frame.hold(page)
    with base.signals_noted(lambda: frame.page):
        frame.show()
        while True:
            shown_until(lambda: page.leave or page.config is not None)
            if page.leave or page.config is None:
                break
            chosen = page.chosen
            if page.signals_seen < page.signal_count or page.close_requested:
                break
            window = base.create_window(page.config, view=view, size=(frame.width(), frame.height()), **options)
            window.launch_now()
            frame.hold(window)
            while window.final is None or (window.isVisibleTo(frame) and frame.isVisible()
                                           and not window.leave and not window.again):
                app.processEvents()
                time.sleep(base.TICK_MS / 1000 / 5)
            if window.leave or not window.again or not frame.isVisible() or window.signals_seen < window.signal_count:
                break
            page = LaunchPage(launch, chosen)
            frame.hold(page)
    frame.page.timer.stop()
    frame.hide()
    frame.deleteLater()
