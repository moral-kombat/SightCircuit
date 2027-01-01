"""The app as its icon opens it (work-order item L45): a launch screen, a run, and one page after it.

``camera_hud --app`` opens it. The owner asked on 2026-12-27 for a launch
"without any unnecessary warnings or waits", for "a launch screen which
includes any choices" and for "the 80s retro vibe", and decided that their
press on Start is the approval of the run it starts. So:

1. **The launch screen** (``LaunchPage``). How long, which colours, how the
   boxes move, whether a name says how strong its match is, what the
   recogniser knows, and Start. The two approved lines
   (``camera.confirmation.LAUNCH_NOTICE``) stand under Start in full.
   Nothing is launched and no record is written before that press. After a
   run with a display error Start rests for a while, and the page says so
   (``launch.rests``, item L48).
2. **Get ready, and the run** (``LaunchedWindow``). While the run comes up the
   page shows what is done and what is under way, and never more than that. Stop is there as
   soon as anything has been launched; before that, Cancel. Then the app's own run page.
3. **After a run that went as it should**: its time, what was named the
   longest, and one question, whose answer also says what comes next. After a
   run that the app ended itself (``runtime.run_guard``, item L47) the same
   page says why in place of the time and the names. Any other end keeps the
   app's earlier pages, which say what happened.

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
# A press that was meant for the page before must never answer or start anything. So nothing that can be pressed on the
# page after a run lies where Stop was; and there, as with Start, every press that comes while the buttons are still dead
# makes their wait begin anew.
START_GUARD = 0.6  # Start is dead this long after its page appears.
AFTER_STOP = 2.0  # After the wearer's Stop the answers' wait is this many times the usual one.
LOOK_SECONDS = 5.0
ROOM, TUBE_ROOM = 14, 20  # Around a button, for its light, on the canvas.
SAID_SECONDS = 10.0  # How long the page says why Start did nothing.
ROWS_FROM, ROW_STEP, ROW_HIGH, ROW_LEFT, ROW_WIDE = 332, 68, 56, 360, 750
NAME_LEFT = 150
STOPPED_AREA, STOPPED_SIZE = (225, 184, 830, 256), 24  # The words of the page after a run that the app ended itself.
CHOOSE, KNOWS, READY = "choose", "knows", "ready"


def parts():
    """The pages' classes for this Qt."""
    from PySide6 import QtCore, QtGui, QtWidgets
    art = retro.painters(QtCore, QtGui)
    Smooth = QtGui.QPainter.RenderHint.Antialiasing

    def canvas(painter, widget):
        """``painter`` on ``widget`` set to the canvas; the whole widget there (``app_retro.whole``)."""
        painter.setRenderHint(Smooth)
        scale, left, top = retro.fitted(widget.width(), widget.height())
        painter.fillRect(widget.rect(), QtGui.QColor(look.NIGHT))
        painter.translate(left, top)
        painter.scale(scale, scale)
        return retro.whole(widget.width(), widget.height())

    def strip(painter, name, items):
        """The strip along the top: the app's name on a page that has not got it large, and the readings."""
        art.words(painter, (40, 16, 500, 30), name, 20, look.SOFT, bold=True, apart=3, left=True)
        right = retro.WIDE - 40
        for text, warn in reversed(items):
            art.words(painter, (right - 320, 16, 320, 30), text, 20, look.AMBER if warn else look.SOFT, bold=True, apart=2,
                      right=True)
            right -= QtGui.QFontMetricsF(painter.font()).horizontalAdvance(text) + 30

    def ready(painter, page, lit, kind, line_at=None):
        """What stands behind the run as it comes up: ``lit`` of ``READY_STEPS`` have happened, the next is
        under way. Where there is a Stop, the line on when to press it stands over it, at ``line_at``."""
        art.ground(painter, 520, (430, 230), 0.55, page)
        strip(painter, words.APP_NAME, ((kind, False),))
        art.shade(painter, 150, 230, edge=0.1, soft=60, below=True)
        art.tube(painter, words.TITLE_READY, retro.WIDE / 2, 168, 92, look.CYAN)
        wide, gap = 220, 20
        left = (retro.WIDE - 3 * wide - 2 * gap) / 2
        for index, text in enumerate(words.READY_STEPS):
            on, area = index <= lit, (left + index * (wide + gap), 340, wide, 58)
            art.glass(painter, area, look.CYAN if on else look.UNLIT, lit=110 if index < lit else 30 if on else 0,
                      strength=1 if on else 0.3)
            art.words(painter, area, words.CHECKING if index == lit == 0 else text, 21, look.TEXT if on else look.SOFT,
                      bold=True, apart=2)
        if line_at is None:
            return
        art.shade(painter, line_at + 4, 32, edge=0.12, soft=10, below=True)
        art.words(painter, (0, line_at, retro.WIDE, 40), words.RUNNING, 24, look.TEXT, bold=True)

    class Button(QtWidgets.QAbstractButton):
        """A button on the canvas: ``area`` is its glass there. Only a pointer presses it."""

        def __init__(self, page, area, text, small="", *, colour=look.CYAN, size=24, tube=False, lit=45, name=None):
            super().__init__(page)
            self.area, self.small, self.colour, self.size_, self.tube = area, small, colour, size, tube
            self.lit, self.room = lit, TUBE_ROOM if tube else ROOM  # ``lit`` None: a choice, lit when it is the one chosen.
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
            self.setGeometry(round(left + (x - self.room) * scale), round(top + (y - self.room) * scale),
                             round((wide + 2 * self.room) * scale), round((high + 2 * self.room) * scale))

        def hitButton(self, point):
            return self.rect().adjusted(*(round(side * self.room * self.scale) for side in (1, 1, -1, -1))).contains(point)

        def paintEvent(self, _event):
            with QtGui.QPainter(self) as painter:
                painter.setRenderHint(Smooth)
                painter.scale(self.scale, self.scale)
                room, (wide, high) = self.room, self.area[2:]
                live = self.isEnabled()  # A button that cannot be pressed yet is not lit, as everywhere in the app.
                chosen = live and (self.lit is not None or self.isChecked())
                lit = 0 if not chosen else 95 if self.lit is None else self.lit
                if live and self.isDown():
                    lit += 80
                elif live and self.underMouse():
                    lit += 40
                art.glass(painter, (room, room, wide, high), self.colour if chosen else look.UNLIT, lit=lit,
                          width=3.4 if self.tube else 2.4 if chosen else 1.6, strength=1.0 if chosen else 0.35)
                if self.tube:
                    art.tube(painter, self.text(), room + wide / 2, room + (high - self.size_) / 2, self.size_,
                             self.colour if live else look.UNLIT, wide - 60, 0.45)
                    return
                ink = look.TEXT if chosen else look.SOFT if live else look.UNLIT
                split = high * 0.58 if self.small else high
                art.words(painter, (room, room + (2 if self.small else 0), wide, split), self.text(), self.size_, ink,
                          bold=True, apart=1)
                if self.small:
                    art.words(painter, (room, room + split - 3, wide, high - split), self.small, 20, ink)

    class Page(QtWidgets.QWidget):
        """A page drawn on the canvas, with buttons on it."""

        def __init__(self):
            super().__init__()
            self.made = []

        def button(self, *arguments, press, **options):
            widget = Button(self, *arguments, **options)
            widget.clicked.connect(lambda _=False: press())
            widget.installEventFilter(self)
            self.made.append(widget)
            return widget

        def resizeEvent(self, event):
            super().resizeEvent(event)
            self.place()

        def pressed_early(self):
            """A press while the page's buttons are still dead, wherever it was."""

        def mousePressEvent(self, event):
            self.pressed_early()
            super().mousePressEvent(event)

        def eventFilter(self, watched, event):
            """The dead buttons' own presses, which they keep from the page. The second of two quick ones is a double
            click to Qt."""
            if (event.type() in (QtCore.QEvent.Type.MouseButtonPress, QtCore.QEvent.Type.MouseButtonDblClick)
                    and not watched.isEnabled()):
                self.pressed_early()
            return False

        def place(self):
            for widget in self.made:
                widget.place(*retro.fitted(self.width(), self.height()))

        def paintEvent(self, _event):
            with QtGui.QPainter(self) as painter:
                self.draw(painter, canvas(painter, self))

    class LaunchPage(Page):
        """The launch screen. ``config`` is set once the approved run is made; ``leave`` when the app is to close."""

        def __init__(self, launch, chosen=None, clock=time.monotonic):
            super().__init__()
            self.launch, self.clock, self.chosen = launch, clock, dict(chosen or {})
            self.final = self.config = None  # ``final`` as the frame asks a run's page: this one can always be closed.
            self.leave = self.close_requested = False
            self.signal_number, self.signal_count, self.signals_seen = None, 0, 0
            self.state, self.said, self.shown_at, self.made_by = CHOOSE, launch.note, clock(), None
            self.refused, self.refused_at, self.attempt = None, 0.0, 0
            self.arrived = queue.Queue()
            self.reader = headset.Reader(launch.read)
            self.rests, self.choices = launch.rests() > 0, {}
            for index, (_, key, offered, usual) in enumerate(launch.rows):
                gap, top, last = 14, ROWS_FROM + index * ROW_STEP, index == len(launch.rows) - 1
                places = max(len(offered) + last, 2)  # The last place of the last row, the names', is the list's.
                wide = (ROW_WIDE - gap * (places - 1)) / places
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
            self.list_button = self.button((ROW_LEFT + ROW_WIDE - wide, top, wide, ROW_HIGH), f"{len(launch.knows)} THINGS",
                                           "see the list", colour=look.MAGENTA, lit=28, press=lambda: self.turn(KNOWS))
            self.start = self.button((ROW_LEFT, 612, 560, 92), words.PRESS_START, colour=look.MAGENTA, size=42, tube=True,
                                     lit=50, press=self.press_start)
            self.quit = self.button((948, 624, 162, 68), words.LEAVE, colour=look.MAGENTA, size=22, lit=20,
                                    press=self.press_quit)
            self.back = self.button((490, 706, 300, 62), words.BACK, press=lambda: self.turn(CHOOSE))
            # Beside Start, not on it, so that no press on the one is a press on the other; and where the run's Stop is.
            self.cancel = self.button((60, 624, 270, 68), words.CANCEL, colour=look.MAGENTA, lit=28, press=self.press_cancel)
            self.look_at_headset()
            self.turn(CHOOSE)
            self.timer = QtCore.QTimer(self)
            self.timer.timeout.connect(self.tick)
            self.timer.start(base.TICK_MS)

        def turn(self, state):
            self.state, self.shown_at = state, self.clock()
            for widget in self.made:
                widget.setVisible(state == {self.back: KNOWS, self.cancel: READY}.get(widget, CHOOSE))
            self.start.setEnabled(False)  # Until ``START_GUARD`` is over (``tick``).
            self.update()

        def pressed_early(self):
            if self.state == CHOOSE and not self.start.isEnabled():
                self.shown_at = self.clock()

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
                self.say_refused(refusal)
                return
            self.refused, self.said = None, self.launch.note
            self.turn(READY)
            self.attempt += 1
            self.made_by = threading.Thread(target=self.make, args=(self.attempt, dict(self.chosen)), name="app-start",
                                            daemon=True)
            self.made_by.start()

        def press_cancel(self):
            """Back to the choices. What this press on Start was making is not used: its record runs out unspent."""
            self.attempt += 1
            self.config = None  # Also when it was ready, and the run about to begin.
            self.turn(CHOOSE)

        def press_quit(self):
            self.leave = True

        def say_refused(self, name):
            self.refused, self.refused_at, self.said = name, self.clock(), words.start_refused(name)
            self.update()

        def make(self, attempt, choice):
            try:
                made = self.launch.prepare(choice)
            except Exception:  # The command names what it can; whatever else went wrong, the page comes back.
                made = None, "next_run_not_prepared"
            self.arrived.put((attempt, *made))

        def tick(self):
            if self.signals_seen < self.signal_count or self.close_requested:
                self.leave = True  # Nothing was launched; a record that was written stays unspent and runs out.
            if self.leave:
                return
            now, rested = self.clock(), self.rests
            self.rests = self.launch.rests() > 0
            if self.rests != rested:
                self.update()
            self.start.setEnabled(now - self.shown_at >= START_GUARD and not self.rests)
            while self.config is None:
                try:
                    attempt, config, refusal = self.arrived.get_nowait()
                except queue.Empty:
                    break
                if attempt != self.attempt or self.state != READY:
                    continue  # Cancelled.
                if refusal is None:
                    self.config = config
                else:
                    self.turn(CHOOSE)
                    self.say_refused(refusal)
            if self.state == CHOOSE and now - self.looked_at >= LOOK_SECONDS:
                before = self.reading
                if words.strip_items(self.look_at_headset()) != words.strip_items(before):
                    self.update()
                if (self.refused is not None and now - self.refused_at >= SAID_SECONDS
                        and self.launch.refusal(self.reading) != self.refused):
                    self.refused, self.said = None, self.launch.note  # It no longer holds; what the last run left does.
                    self.update()

        def draw(self, painter, page):
            if self.state == READY:
                ready(painter, page, 0, kind_of(self.chosen.get("seconds")))
                return
            items = words.strip_items(self.reading)[0]
            if self.state == KNOWS:
                art.ground(painter, 150, page=page)
                strip(painter, words.APP_NAME, items)
                art.tube(painter, words.TITLE_KNOWS, retro.WIDE / 2, 52, 50, look.CYAN)
                art.glass(painter, (50, 128, 1180, 562), look.CYAN, strength=0.6, cut=22)
                names = self.launch.knows
                high = -(-len(names) // 5) or 1
                step = min(36, 490 / high)
                for index, name in enumerate(names):
                    column, row = divmod(index, high)
                    art.words(painter, (86 + column * 228, 142 + row * step, 226, step), name, 20, look.TEXT, left=True)
                art.words(painter, (50, 646, 1180, 34), f"{self.launch.model} knows these. Anything else gets no box, or "
                          "the name of something like it.", 20, look.SOFT)
                return
            art.ground(painter, 306, (228, 182), page=page)
            strip(painter, "", items)
            art.shade(painter, 160, 145, soft=48)
            art.shade(painter, 326, 268, edge=0.09, soft=12, below=True)
            art.tube(painter, words.APP_NAME, retro.WIDE / 2, 164, 76, look.CYAN, 900)
            said = "\n".join(filter(None, (words.DISPLAY_RESTS if self.rests else "", self.said)))
            if said:
                art.words(painter, (120, 250, retro.WIDE - 240, 54), said, 21, look.AMBER, bold=True, wrap=True)
            else:
                art.words(painter, (120, 262, retro.WIDE - 240, 36), words.LAUNCH_SLOGAN, 20, look.TEXT, bold=True, apart=5)
            for index, (name, *_) in enumerate(self.launch.rows):
                art.words(painter, (NAME_LEFT, ROWS_FROM + index * ROW_STEP, 200, ROW_HIGH), name, 22, look.MAGENTA, bold=True,
                          apart=4, left=True)
            art.shade(painter, 720, 66, soft=8)
            for index, line in enumerate(LAUNCH_NOTICE):
                art.words(painter, (0, 718 + 34 * index, retro.WIDE, 34), line, 24, look.TEXT)

    class ScorePage(Page):
        """After a run that went as it should: its time, what it named, and the one question. After one that the app
        ended itself: why (``stopped``), and the same question."""

        def __init__(self, parent, seconds, report, items, answered, early, short="", stopped=None):
            super().__init__()
            self.setParent(parent)
            self.seconds, self.items = seconds, items
            self.count, self.longest = words.seen_longest(report)
            self.early = early  # Called for a press while the answers are still dead.
            self.short = short  # Why the run was no longer than it was, or nothing.
            self.stopped = stopped
            for area, text, colour, size in (((200, 474, 430, 84), words.PLAY_AGAIN, look.CYAN, 28),
                                             ((650, 474, 200, 84), words.QUIT, look.MAGENTA, 24),
                                             ((870, 474, 210, 84), words.NOT_NORMAL, look.MAGENTA, 24)):
                self.button(area, text, colour=colour, size=size, lit=70 if colour == look.CYAN else 28,
                            press=lambda a=text: answered(a)).setEnabled(False)

        def pressed_early(self):
            if not self.made[0].isEnabled():
                self.early()

        def draw(self, painter, page):
            art.ground(painter, 300, (196, 150), 0.8, page)
            strip(painter, words.APP_NAME, self.items)
            art.shade(painter, 72, 70, soft=30, below=True)
            art.tube(painter, words.TITLE_STOPPED if self.stopped else words.TITLE_NICE, retro.WIDE / 2, 70, 70, look.MAGENTA)
            art.glass(painter, (200, 170, 880, 284), look.CYAN, width=2.4, cut=26, strength=0.8)
            if self.stopped:
                art.words(painter, STOPPED_AREA, f"{self.stopped}\n{words.STOPPED_QUESTION}", STOPPED_SIZE, look.TEXT,
                          wrap=True)
                return
            for index, (name, text) in enumerate((("TIME", words.clock_words(self.seconds or 0)),
                                                  (words.KINDS, str(self.count)))):
                art.words(painter, (215 + index * 250, 184, 250, 28), name, 20, look.MAGENTA, bold=True, apart=1)
                art.tube(painter, text, 340 + index * 250, 224, 50, look.CYAN, 200)
            art.words(painter, (225, 300, 480, 146), "\n".join(filter(None, (self.short, words.END_QUESTION))),
                      24, look.TEXT, wrap=True)
            art.words(painter, (735, 184, 330, 28), "SEEN THE LONGEST", 20, look.MAGENTA, bold=True, apart=1, left=True)
            for index, (name, seconds) in enumerate(self.longest):
                top = 216 + index * 45
                art.words(painter, (735, top, 40, 40), f"{index + 1}.", 21, look.SOFT, bold=True, left=True)
                art.words(painter, (775, top, 200, 40), name.upper(), 22, look.TEXT, bold=True, apart=1, left=True, fit=True)
                art.words(painter, (965, top, 95, 40), words.clock_words(seconds), 23, look.CYAN, bold=True, right=True)
            if not self.longest:
                art.words(painter, (735, 216, 330, 40), words.NOTHING_NAMED, 20, look.TEXT, left=True)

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

            # ---- what the app watches itself -----------------------------------------------------------------------
            def start_run(self, now):
                if self.config.run_guard is not None:
                    self.config.run_guard.start(now)
                super().start_run(now)

            def tick_run(self, now):
                super().tick_run(now)
                watched = self.config.run_guard
                if watched is not None and self.stop_ns is None and not self.report_seen and watched.look(now):
                    self.ended_by = watched.noticed
                    self.request_stop(now)

            def after_reports(self):
                if self.ended_by in flows.ENDED_GUARD and (self.report or {}).get("status") in ("completed", "presence_ended"):
                    self.ended_by = flows.ENDED_RUN  # It had come to its own end while something was noticed.
                    self.config.run_guard.too_late()
                super().after_reports()

            def block(self, ended_by):
                made = super().block(ended_by)
                watched = self.config.run_guard
                return made if watched is None else {**made, flows.RUN_GUARD: watched.report()}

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
                    page = canvas(painter, self)
                    scale, _, top = retro.fitted(self.width(), self.height())
                    stop = self.buttons[base.TEXT_STOP]
                    line_at = (stop.mapTo(self, stop.rect().topLeft()).y() - top) / scale - 52
                    ready(painter, page, 1, kind_of(self.config.plan_seconds), line_at)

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
                         or (report.get("status") == "cancelled"
                             and self.ended_by in (flows.ENDED_STOP, *flows.ENDED_GUARD)))
                return (meant and self.first_presented_ns is not None and self.terminated_ns is None
                        and self.panel_gone is None and flows.cleanup_confirmed(report))

            def show_phase(self, phase):
                if phase != base.PHASE_RUN and self.config.run_guard is not None:
                    self.config.run_guard.stop()  # The run is over, whatever ended it.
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
                short = (f"{words.KEPT_SHORT[0][0].upper()}{words.KEPT_SHORT[0][1:]}"
                         if words.kept_short(self.report, self.since_first()) else "")
                if self.config.run_guard is not None and self.config.run_guard.noticed:  # Said only where it did not end the run.
                    short = words.NOTICED_LATE[self.config.run_guard.noticed]
                self.score = ScorePage(self, self.boxes_on(), self.report, items, self.answered, self.pressed_early, short,
                                       words.STOPPED_EARLY.get(self.ended_by))
                self.score.setGeometry(self.rect())
                self.score.place()
                self.score.show()
                self.score.raise_()

            def guard_seconds(self):
                """The answers' wait: longer after Stop, whose presses may still be coming."""
                return super().guard_seconds() * (AFTER_STOP if self.score is not None and self.stop_ns is not None else 1)

            def pressed_early(self):
                super().pressed_early()
                if self.score is not None and self.final is None:
                    self.page_ns = self.clock()

            def boxes_on(self):
                """How long the boxes were on; for a run that ended at its own limit that limit, as the last page says."""
                if self.report.get("status") == "completed" and not words.kept_short(self.report, self.since_first()):
                    return self.config.plan_seconds
                return self.since_first()

            def since_first(self):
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
            if page.leave or page.close_requested or page.config is None:
                break
            chosen = page.chosen
            window = base.create_window(page.config, view=view, size=(frame.width(), frame.height()), **options)
            frame.hold(window)
            app_window.carry_signal(page, window)
            if window.signals_seen == window.signal_count:  # Else its next tick ends it, with nothing launched.
                window.launch_now()
            while window.final is None or (window.isVisibleTo(frame) and frame.isVisible()
                                           and not window.leave and not window.again):
                app.processEvents()
                time.sleep(base.TICK_MS / 1000 / 5)
            if window.leave or not window.again or not frame.isVisible():
                break
            page = LaunchPage(launch, chosen)
            frame.hold(page)
            app_window.carry_signal(window, page)
    frame.page.timer.stop()
    frame.hide()
    frame.deleteLater()
