"""The app's own window (work-order item L33): camera boxes until Stop, with a face made for the wearer.

``camera_hud --window --step LIVE`` opens it. It is a view of
``display_window``'s window (``create_window``'s ``view``), not a second one:
how a run is started, stopped, watched and reported is that window's, in one
copy with the test procedures' windows. What is the app's own is its pages:

1. **Home.** The app's name, and one question: does the room look normal? Yes
   goes on, No ends with nothing launched (the starting state, as in every
   window). Below it, what to do first when the headset is hot or its charger
   is off; what else could be read of them stands in the strip at the top.
2. **The two pages before Start.** The approved notices in full and word for
   word, each on its page, read to its end before the page can be left; the
   last with what will happen and the run's bounds. Start starts this one run.
3. **Running.** As little as possible: how long the boxes have been on, when
   to press Stop at once, and Stop, the largest button. No frame, no heading,
   and a reading of the headset only while it is a warning. Nothing derived
   from a camera frame reaches the window during a run.
4. **After.** The look around (``--watch-seconds``), then what happened in
   plain words, the names the boxes showed, and Close; and **Start again** when
   the Frame manager staged a further approval.

Start again (``run_app``) opens nothing by itself. Every run has its own
one-run scope record, staged by the Frame manager beforehand and spent at its
own Start, after Home's question and both notices once more. It is offered
only after a run that did what it was started for, whose boxes are confirmed
gone, whose report was saved and whose look around was answered "the same",
and only while the headset's own readings allow it (``runtime.headset``).

The words are ``app_words``', the look is ``app_look``'s.
"""
import math
import time

from ..camera import guide as guidance
from ..runtime import headset
from ..runtime.window_worker import MIN_UNIT, unit_for
from . import app_look as look
from . import app_words as words
from . import display_guide as flows
from . import display_window as base

TEXT_AGAIN = "Start again"
# The buttons' words here, by the shared window's own names for them.
BUTTON_WORDS = {
    base.TEXT_COLOUR_STABLE: "Yes, it looks normal", base.TEXT_SOMETHING_ELSE: "No",
    base.TEXT_HEADSET_OFF: "I am taking the headset off", base.TEXT_HEADSET_ON: "Headset is back on",
    base.TEXT_PANEL_GONE: "Yes, they are gone", base.TEXT_PANEL_SHOWN: "No, I still see them",
    base.TEXT_UNCHANGED: "It looks the same", base.TEXT_NOT_CHANGED: "No, it is the same"}
ROLES = {**dict.fromkeys((base.TEXT_COLOUR_STABLE, base.TEXT_HEADSET_ON, base.TEXT_UNCHANGED, TEXT_AGAIN), look.GO),
         base.TEXT_NEXT: look.NEXT, base.TEXT_START: look.NEXT,
         base.TEXT_STOP: look.STOP}  # Every other button is ``look.OTHER``.
# Where each button stands: one above the other in the upper place, side by side in the lower. A second press on the
# same spot must never undo the first, so what a press leads to is chosen with its place: "Something changed" and
# "Yes, it changed" share the lower one, with "No, it is the same" above; the question whether the boxes are gone
# keeps its two answers out of the middle of Stop's place, "No, I still see them" over "Something changed"; and Start
# stands so low on its page (``size_page``) that its middle is below Stop.
UPPER = (base.TEXT_COLOUR_STABLE, base.TEXT_STOP, base.TEXT_HEADSET_ON, base.TEXT_UNCHANGED, base.TEXT_NOT_CHANGED,
         TEXT_AGAIN)
LOWER = (base.TEXT_SOMETHING_ELSE, base.TEXT_CANCEL, base.TEXT_NEXT, base.TEXT_START, base.TEXT_HEADSET_OFF,
         base.TEXT_PANEL_GONE, base.TEXT_PANEL_SHOWN, base.TEXT_CHANGED, base.TEXT_CONFIRM_CHANGED, base.TEXT_CLOSE)
PANEL_GUARD = 2.5  # That question comes up where Stop was just pressed: its answers stay dead this much longer, and
                   # until no press has come for as long.
LOOK_SECONDS = 5.0  # How often Home, and the last page while it waits for it, look at the charger and the heat again.
RUN_LOOK_SECONDS = 15.0  # The same during a run, for the strip alone, and never waited for.
MOTION_MS = 16  # From one step of a movement to the next.
FULL = 0.99  # As full as a button gets before it can be pressed.
COLUMNS_FROM = 0.86  # A notice stands in two columns where their type is at least this much of one column's.


def view(Window, PointerButton):
    """The app's class for ``display_window.create_window``."""
    from PySide6 import QtCore, QtGui, QtWidgets
    shapes = look.shapes(QtCore, QtGui, QtWidgets, PointerButton)

    class AppWindow(Window):
        text_counting, text_paused, waiting_count = words.WATCH_COUNTING, words.WATCH_PAUSED, False

        # ---- the widgets and their places ------------------------------------------------------------------------
        def new_button(self, text):
            widget = shapes.NeonButton(BUTTON_WORDS.get(text, text), ROLES.get(text, look.OTHER))
            widget.clicked.connect(lambda _=False, t=text: self.pressed(t))
            return widget

        def arrange(self):
            """A strip of readings; the panel with its dial and texts; the buttons; one small line. Each keeps its
            place from page to page: a notice page alone gives the panel more room, and while the run is on, the dial
            stands in the middle over the page's one line."""
            self.setWindowTitle("SightCircuit")
            # Called while the window is being made, before its first page: the app's own state starts here.
            self.again = False  # Start again was pressed: the caller opens the next run.
            self.ending = self.saved = self.again_asked_ns = None
            self.again_name = "no_further_approval"  # Why Start again is not offered; None when it is.
            self.boxes_off_ns = self.reading_after = self.reading_now = self.fitted = None
            self.turned_ns, self.waits_left = self.clock(), None
            self.reader = None if self.config.read_headset is None else headset.Reader(self.config.read_headset)
            self.motion = QtCore.QTimer(self)  # Runs only while a page's parts arrive or a button fills.
            self.motion.setInterval(MOTION_MS)
            self.motion.timeout.connect(self.animate)
            self.strip, self.panel, self.count = shapes.Strip(), shapes.Panel(), shapes.Dial()
            self.title = shapes.Heading()
            # The texts are the look's own, in place of the shared window's labels, under the same names.
            self.big = shapes.Prose("big", pitch=look.PITCH_QUESTION)
            self.body, self.line, self.tagline = shapes.Prose("body"), shapes.Prose("line"), shapes.Prose("tagline")
            self.plan, self.notice_label, self.notice_more = (shapes.Prose(name) for name in ("plan", "small", "small"))
            self.hint = shapes.Prose("hint", align=QtCore.Qt.AlignmentFlag.AlignHCenter, pitch=1.19)
            self.buttons[TEXT_AGAIN] = self.new_button(TEXT_AGAIN)
            page = QtWidgets.QWidget()  # A notice's two columns: what will happen and the notice, and its second half.
            self.notice_page = columns = QtWidgets.QHBoxLayout(page)
            self.notice_columns = []
            for texts in ((self.plan, self.notice_label), (self.notice_more,)):
                column = QtWidgets.QVBoxLayout()
                columns.addLayout(column, 1)
                self.notice_columns.append(column)
                for widget in texts:
                    column.addWidget(widget)
                column.addStretch(1)
            self.notice_area.setWidget(page)  # The shared window's own label goes with it.
            self.content = QtWidgets.QVBoxLayout(self)
            self.content.addWidget(self.strip)
            self.content.addWidget(self.panel, 1)
            self.inside = QtWidgets.QHBoxLayout(self.panel)
            self.inside.addStretch(0)
            self.inside.addWidget(self.count)
            self.texts = QtWidgets.QVBoxLayout()
            self.inside.addLayout(self.texts, 1)
            self.inside.addStretch(0)
            self.texts.addStretch(1)
            for widget in (self.title, self.tagline, self.notice_area, self.big, self.body, self.questions, self.line):
                self.texts.addWidget(widget)
            self.texts.addStretch(1)
            self.texts.setStretchFactor(self.notice_area, 100)
            # As in the shared window: a row joins the page before its buttons join the row, so that each button is
            # given its parent, and with it its owner, as it is added.
            self.deck = QtWidgets.QWidget()
            self.content.addWidget(self.deck)
            rows, upper, lower = QtWidgets.QVBoxLayout(self.deck), QtWidgets.QVBoxLayout(), QtWidgets.QHBoxLayout()
            rows.setContentsMargins(0, 0, 0, 0)
            rows.addStretch(1)
            rows.addLayout(upper)
            rows.addLayout(lower)
            for text in UPPER:
                if text == base.TEXT_STOP:  # As wide as the page.
                    upper.addWidget(self.buttons[text])
                else:
                    upper.addWidget(self.buttons[text], 0, QtCore.Qt.AlignmentFlag.AlignHCenter)
            lower.addStretch(1)
            for text in LOWER:
                lower.addWidget(self.buttons[text])
            lower.addStretch(1)
            self.rows_of_buttons = (rows, upper, lower)
            self.content.addWidget(self.hint)
            for text in (base.TEXT_PANEL_GONE, base.TEXT_PANEL_SHOWN):
                self.buttons[text].installEventFilter(self)
            self.look_at_headset()

        def arriving(self):
            return (self.panel, self.count, self.title, self.tagline, self.big, self.body, self.plan, self.notice_label,
                    self.notice_more)

        def style_sheet(self, unit):
            self.size_page(unit)
            return look.style_sheet(unit, MIN_UNIT)

        def resizeEvent(self, event):
            super().resizeEvent(event)
            self.fit_page()

        def unit(self):
            return unit_for(self.width(), self.height())

        def size_page(self, unit):
            """The shapes' sizes and the room around the page's parts. A notice page has no dial, no small line, a
            smaller heading and a taller panel: its notice gets the room. While the run is on, the panel is bare."""
            notice, bare = self.phase == base.PHASE_NOTICE, self.phase == base.PHASE_RUN
            gap, edge = max(2, unit // 3), round(unit * 1.1)
            for widget in (self.strip, self.panel, *self.buttons.values()):
                widget.set_unit(unit)
            self.count.set_unit(unit, look.DIAL_ALONE if bare else look.DIAL)
            self.title.set_unit(unit, look.QUESTION if notice else look.HEADING)
            for widget in (self.big, self.body, self.line, self.tagline, self.plan, self.notice_label, self.notice_more,
                           self.hint):
                widget.set_unit(unit)
            self.count.setVisible(not notice)
            self.hint.setVisible(not notice)
            narrow = round(unit * 0.55)
            self.content.setContentsMargins(edge, narrow, edge, narrow if notice else edge)
            self.content.setSpacing(gap)
            side, top = round(unit * (1.2 if notice else 1.7)), round(unit * (0.75 if notice else 1.1))
            self.inside.setContentsMargins(side, top, side, top)
            self.inside.setSpacing(round(unit * 1.6))
            Align, Way = QtCore.Qt.AlignmentFlag, QtWidgets.QBoxLayout.Direction
            self.panel.set_bare(bare)
            self.inside.setDirection(Way.TopToBottom if bare else Way.LeftToRight)
            for index, stretch in enumerate((1, 0, 0, 1) if bare else (0, 0, 1, 0)):
                self.inside.setStretch(index, stretch)
            self.inside.setAlignment(self.count, Align.AlignHCenter if bare else Align(0))
            self.body.set_align(Align.AlignHCenter if bare else Align.AlignLeft)
            self.texts.setSpacing(max(2, round(unit * (0.2 if notice else 0.45))))
            self.notice_page.setContentsMargins(0, 0, 0, 0)
            self.notice_page.setSpacing(round(unit * 1.5))
            for column in self.notice_columns:  # Named, or they take the room between the columns for their own.
                column.setSpacing(round(unit * 0.5))
            for row in self.rows_of_buttons:
                row.setSpacing(gap if row is not self.rows_of_buttons[2] else round(unit * 0.7))
            # The buttons' room is the same on every page but a notice's, so that the panel stands still.
            high = [round(unit * look.ROLE_HEIGHT[role]) for role in (look.GO, look.OTHER)]
            self.deck.setMinimumHeight(0 if notice else sum(high) + gap)

        @shapes.painted
        def paintEvent(self, painter, _event):
            shapes.paint_ground(painter, self.width(), self.height(), bare=self.phase == base.PHASE_RUN)

        def fit_texts(self):
            """A text takes room only while it says something; every text is as large as its page has room for."""
            for widget in (self.title, self.tagline, self.plan, self.notice_more, self.big, self.body, self.line):
                shown = bool(widget.text())
                if widget.isVisibleTo(self) != shown:
                    widget.setVisible(shown)
            self.fit_page()

        def fit_page(self):
            """Set the page's texts in the largest type at which all of them stand in the panel, and no larger than the
            look's own sizes. What is too long at the smallest is scrolled for on a notice page, as in every window."""
            notice = self.phase == base.PHASE_NOTICE
            shown = ((self.plan, self.notice_label, self.notice_more) if notice else
                     (self.tagline, self.big, self.body, self.line))
            now = (self.width(), self.height(), self.panel.height(), self.fontInfo().pixelSize(), self.phase, self.title.text(),
                   *(widget.text() for widget in (*shown, self.line)))
            if now == self.fitted:
                return
            self.layout().activate()
            self.inside.activate()
            unit, usual = self.unit(), self.fontInfo().pixelSize()
            smallest = min(usual, look.small(unit, MIN_UNIT))
            if notice:
                self.line.set_size(usual)
                self.fit_notice(usual, smallest)
            else:
                edges, dial, gap = self.inside.contentsMargins(), self.count.sizeHint(), self.inside.spacing()
                width = self.panel.width() - edges.left() - edges.right()
                room = self.panel.height() - edges.top() - edges.bottom()
                if self.phase == base.PHASE_RUN:
                    room -= dial.height() + gap
                else:
                    width, room = width - dial.width() - gap, room - self.title.sizeHint().height()
                texts = [(widget, look.QUESTION if widget is self.big else look.BODY) for widget in shown if widget.text()]
                for size in range(usual, smallest - 1, -1):
                    high = sum(math.ceil(widget.height_at(width, round(size * part))) for widget, part in texts)
                    if high + self.texts.spacing() * len(texts) <= room:
                        break
                for widget, part in texts:
                    widget.set_size(round(size * part))
            self.layout().activate()
            if notice:  # The area learns the new height at once, or the next tick would still ask for scrolling.
                self.notice_page.activate()
                QtCore.QCoreApplication.sendEvent(self.notice_area, QtCore.QEvent(QtCore.QEvent.Type.LayoutRequest))
            self.fitted = (now[0], now[1], self.panel.height(), *now[3:])

        def fit_notice(self, usual, smallest):
            """The notice in two columns, or in one where that allows clearly larger type."""
            plan, whole = self.plan.text(), self.notice_whole
            view = self.notice_area.viewport()
            room = view.height()
            if not self.line.isVisibleTo(self):  # The line about Start, or about scrolling, may still join the page.
                room -= math.ceil(self.line.height_at(view.width(), usual, base.TEXT_SCROLL)) + self.texts.spacing()
            gap, below = self.notice_page.spacing(), self.notice_columns[0].spacing()

            def high(column, width, size):
                texts = [(widget, text) for widget, text in column if text]
                return sum(math.ceil(widget.height_at(width, size, text)) for widget, text in texts) + below * (len(texts) - 1)

            def largest(width, *columns):
                return next((size for size in range(usual, smallest - 1, -1)
                             if all(high(column, width, size) <= room for column in columns)), 0)
            first, second = words.halves(whole, len(plan))
            two = largest((view.width() - gap) / 2, ((self.plan, plan), (self.notice_label, first)),
                          ((self.notice_more, second),))
            one = largest(view.width(), ((self.plan, plan), (self.notice_label, whole)))
            columns = bool(two) and two >= COLUMNS_FROM * one
            self.notice_label.setText(first if columns else whole)
            self.notice_more.setText(second if columns else "")
            self.notice_more.setVisible(columns)
            self.notice_page.setStretch(1, 1 if columns else 0)  # Or the empty column keeps half the page.
            for widget in (self.plan, self.notice_label, self.notice_more):
                widget.set_size((two if columns else one) or smallest)

        def read_headset(self):
            """A reading of now. The page waits for it a moment, so never while a run is on (``tick_run``)."""
            return None if self.reader is None else self.reader.now()

        def note_reading(self, reading):
            """The newest reading, for the strip; a reading changes nothing else here. While the run is on, the strip
            is empty but for warnings, and the dial has their light."""
            self.reading_now, self.noted_ns = reading, self.clock()
            running = self.phase == base.PHASE_RUN
            name = "" if running or self.phase == base.PHASE_STATE else words.APP_NAME  # Home has it large.
            self.strip.set_items(name, *words.strip_items(reading, self.config.run_number, warnings_only=running),
                                 large=running)
            if running and self.first_presented_ns is not None and self.stop_ns is None:
                self.light(self.run_mood(), turn=self.count.turn)
            return reading

        def run_mood(self):
            return look.HEED if self.strip.items else look.QUIET

        def look_at_headset(self):
            """The reading before the run, and whether the run may start by it: taken as Home opens, again while Home
            or the page with Start is up, and once more as Start is pressed."""
            self.looked_ns, self.reading_before = self.clock(), self.note_reading(self.read_headset())
            ready = self.config.ready
            self.start_refusal = None if ready is None else ready(self.reading_before)

        def say_headset(self):
            """Home's line, and the light that goes with it: what to do before a start, or what keeps the run from
            starting."""
            if self.start_refusal is None or self.start_refusal in words.RESTING:
                self.say_line(words.do_first(self.reading_before, between="\n"), True)
            else:
                self.say_line(words.start_words(self.start_refusal, self.reading_before), True)
            self.light(look.HEED if self.line.text() else look.CALM, "look")

        def say_line(self, text, warning=False):
            """The panel's last line; a ``warning`` is lit and bold."""
            self.line.setText(text)
            if bool(self.line.property("warning")) != warning:
                self.line.setProperty("warning", warning)
                self.line.style().unpolish(self.line)
                self.line.style().polish(self.line)

        # ---- light and movement ------------------------------------------------------------------------------------
        def light(self, mood, symbol=None, turn=None):
            """The panel's light, and what its dial shows while it shows no time."""
            colour = look.MOOD_COLOUR[mood]
            for widget in (self.panel, self.title, self.count):
                widget.set_colour(colour)
            self.count.show_symbol(symbol)
            self.count.set_turn(turn)

        def turn_page(self):
            """The page's parts arrive, from now on."""
            self.turned_ns = self.clock()
            self.animate()

        def animate(self):
            """What moves by the clock: a page's parts as they arrive, and the buttons that cannot be pressed yet, as
            they fill. With nothing left to move the timer rests."""
            part = (self.clock() - self.turned_ns) / 1e6 / look.ARRIVE_MS
            for widget in self.arriving():
                widget.arrive(look.eased(part))
            filling = False
            for text, widget in self.buttons.items():
                if widget.isVisible():
                    charge = 1.0 if widget.isEnabled() else min(FULL, self.charge(text))
                    widget.set_charge(charge)
                    filling = filling or 0 < charge < FULL
            if part >= 1 and not filling:
                self.motion.stop()
            elif not self.motion.isActive():
                self.motion.start()

        def charge(self, text):
            """How much of its wait a button that cannot be pressed yet has behind it, from 0: nothing while it waits for
            the wearer or the Frame manager and not for time."""
            if self.phase == base.PHASE_RUN and (self.stop_ns is not None or self.report_seen):
                return 0.0  # Stop was pressed, or the run has ended: it does not come back.
            if text == base.TEXT_START:
                if self.waits_left is None or self.start_refusal is not None:
                    return 0.0
                return 1 - self.waits_left / max(0.001, self.config.start_dwell_seconds)
            if text == base.TEXT_NEXT and not self.notice_read:  # The page is still to be scrolled to its end.
                return 0.0
            wait = self.config.close_dwell_seconds if self.phase == base.PHASE_RESULT else self.guard_seconds()
            return (self.clock() - self.page_ns) / 1e9 / max(0.001, wait)

        # ---- the pages -----------------------------------------------------------------------------------------------
        def show_phase(self, phase):
            for widget in (self.tagline, self.plan, self.notice_more):
                widget.setText("")
            self.say_line("")
            self.count.set_legend("")
            self.count.set_length(0)
            super().show_phase(phase)  # What the page does; its words follow.
            self.size_page(self.unit())
            if phase == base.PHASE_STATE:
                self.say(words.APP_NAME, "", words.HOME_QUESTION, words.HOME_HINT)
                self.tagline.setText(words.TAGLINE_ONE_COLOUR if self.config.one_colour else words.TAGLINE)
                self.say_headset()
            elif phase == base.PHASE_RUN:
                self.say("", words.STARTING)
                self.light(look.CALM, "look")
            elif phase == base.PHASE_PANEL:
                self.say(words.TITLE_PANEL, words.PANEL_ADVICE, words.PANEL)
                self.light(look.HEED, "ask")
            elif phase == base.PHASE_WATCH:
                self.count.set_length(self.config.watch_seconds)
                self.show_watch()
            elif phase == base.PHASE_CONFIRM:
                self.say(words.TITLE_CONFIRM, "", words.CONFIRM)
                self.light(look.HEED, "ask")
            elif phase == base.PHASE_RESULT:
                self.show_ending()
            self.note_reading(self.reading_now)  # What the strip shows goes by the page.
            self.fit_texts()
            self.layout().invalidate()
            self.turn_page()

        def say(self, title, body="", big="", hint=""):
            """The page's words. The small line below keeps its room when it is empty, so that nothing moves: were it
            to come or go, Stop would move, and a press that began just before would be lost."""
            self.title.setText(title)
            for widget, text in ((self.body, body), (self.big, big), (self.hint, hint or words.BLANK)):
                widget.setText(text)

        def show_notice(self):
            super().show_notice()  # The notice, whole, its bounds, and which button goes on.
            index, count = self.notice_index, len(self.config.notices)
            self.title.setText(words.TITLE_NOTICES[index] if count == len(words.TITLE_NOTICES) else words.APP_NAME)
            plan = " ".join(flows.plan(self.config.flow, self.config.plan_seconds))
            self.notice_whole, self.waits_left = self.notice_label.text(), None
            self.plan.setText("")
            if f"\n\n{plan}\n\n" in self.notice_whole:  # What will happen comes first, brighter; every word stays.
                self.plan.setText(plan)
                self.notice_whole = self.notice_whole.replace(f"\n\n{plan}\n\n", "\n\n")
            self.hint.setText(words.BLANK)
            self.light(look.CALM)
            self.size_page(self.unit())
            self.fit_texts()
            self.turn_page()

        def show_running(self):
            self.count.setText(words.clock_words(0))
            self.count.set_legend(words.RUNNING_LEGEND)
            self.count.set_length(self.config.plan_seconds or 0)
            self.say("", words.RUNNING)
            self.light(self.run_mood(), turn=0.0)
            self.fit_texts()
            self.animate()  # No turn of the page: what is on it changes, and nothing goes dark first.

        def show_stopping(self):
            self.boxes_off_ns = self.boxes_off_ns or self.clock()
            self.count.set_legend("")
            self.say("", words.STOPPING)
            self.light(look.QUIET, None if self.count.text() else "look", self.count.turn)
            self.fit_texts()
            self.animate()

        def show_watch(self):
            """The look around. After a presence end its count waits for the headset. Where the wearer still sees the
            boxes it is a page that needs them first, whatever else it asks."""
            waits = self.watch_started_ns is None
            if not waits:
                self.say(words.TITLE_WATCH, "", words.WATCH)
            elif self.panel_gone is None:  # The panel question was not asked: the boxes are confirmed gone.
                self.say(words.TITLE_BOXES_OFF, words.WATCH_AFTER_PRESENCE_END)
            else:
                self.say(words.TITLE_WATCH, words.WATCH_AFTER_PRESENCE_END_UNCONFIRMED)
            self.light(*((look.QUIET, "idle") if waits else (look.CALM, "look")))
            if self.panel_gone == flows.NO:
                self.title.setText(words.TITLE_PROBLEM)
                self.light(look.HEED, "heed")

        def show_ending(self):
            """The last page. The report is handed on at once (it is saved now, not when the window is closed)."""
            if self.ending is None:
                self.ending = words.ending(self.final, self.boxes_on_seconds())
                self.saved = self.config.after is None or self.config.after(self.final) is not False
                self.look_again(self.reading_after)
            ending = self.ending
            named = [words.names_seen(self.final)] if ending.planned else []
            again = [] if self.again_name is None else [words.again_words(self.again_name)]
            code = ending.code
            if headset.same(self.reading_before, self.reading_after, "tracking") is False:
                code += ", tracking_restarted"  # Such a run is not counted; the view is the wearer's to judge.
            self.say(ending.title, "\n".join(filter(None, (*named, " ".join(filter(None, (ending.advice, *again)))))),
                     ending.happened, f"For the Frame manager: {code}" if code else "")
            self.light(*{words.TITLE_DONE: (look.CALM, "done", 1.0),
                         words.TITLE_NOT_STARTED: (look.QUIET, "idle")}.get(ending.title, (look.HEED, "heed")))

        # ---- the clock -----------------------------------------------------------------------------------------------
        def guard_seconds(self):
            return super().guard_seconds() * (PANEL_GUARD if self.phase == base.PHASE_PANEL else 1)

        def tick(self):
            super().tick()
            self.animate()

        def tick_once(self):
            super().tick_once()
            if self.phase == base.PHASE_STATE and (self.clock() - self.looked_ns) / 1e9 >= LOOK_SECONDS:
                self.look_at_headset()  # The charger may have been plugged in, or taken off, since.
                self.say_headset()
            elif self.phase == base.PHASE_PANEL:
                left = self.guard_seconds() - (self.clock() - self.page_ns) / 1e9
                self.say_line(words.ANSWER_IN.format(seconds=math.ceil(left)) if left > 0 else "")

        def pressed_early(self):
            """A press while no button is live. The answers about the boxes stand where Stop was: as long as presses
            keep coming there, meant for Stop, their wait begins anew."""
            if self.phase == base.PHASE_PANEL and not self.buttons[base.TEXT_PANEL_GONE].isEnabled():
                self.page_ns = self.clock()

        def mousePressEvent(self, event):
            self.pressed_early()
            super().mousePressEvent(event)

        def eventFilter(self, _watched, event):
            """The two answers' own presses: a button that is not live yet keeps them from the window."""
            if event.type() in (QtCore.QEvent.Type.MouseButtonPress, QtCore.QEvent.Type.MouseButtonDblClick):
                self.pressed_early()
            return False

        def show_start(self, line, ready, left):
            self.waits_left = left
            if (self.clock() - self.looked_ns) / 1e9 >= LOOK_SECONDS:
                self.look_at_headset()
            held = self.start_refusal is not None  # Then Start is dead, and the line says why.
            self.say_line(words.start_words(self.start_refusal, self.reading_before) if held else line, held)
            self.light(look.HEED if held else look.CALM)
            self.buttons[base.TEXT_START].setEnabled(ready and not held)

        def boxes_on_seconds(self):
            """How long the boxes were on: from the run's first frame to its Stop or its end; a run that ended on its
            own limit was on for that limit, unless it was kept short (``words.kept_short``)."""
            if self.first_presented_ns is None:
                return None
            on = max(0, (self.boxes_off_ns or self.clock()) - self.first_presented_ns) / 1e9
            if self.final is not None and self.final.get("status") == "completed" and not words.kept_short(self.final, on):
                return self.config.plan_seconds
            return on

        def tick_run(self, now):
            super().tick_run(now)
            if self.first_presented_ns is not None and self.stop_ns is None and not self.report_seen:
                on = int((now - self.first_presented_ns) / 1e9)  # The clock and its ring move together, once a second.
                self.count.setText(words.clock_words(on))
                self.count.set_turn(on / self.config.plan_seconds if self.config.plan_seconds else None)
            if self.reader is not None:
                if (now - self.noted_ns) / 1e9 >= RUN_LOOK_SECONDS:
                    self.noted_ns = now
                    self.reader.begin()
                came, reading = self.reader.arrived()  # Not waited for: Stop would wait with it.
                if came:
                    self.note_reading(reading)

        def tick_watch(self, now, live):
            super().tick_watch(now, live)
            counting = self.watch_started_ns is not None and bool(self.count.text())
            self.count.set_turn(self.watch_left(now) / self.config.watch_seconds if counting else None)
            if self.panel_gone == flows.NO:  # What to do comes first; the question once it can be answered.
                self.text_counting = words.WATCH_COUNTING_STILL_THERE
                self.big.setText(words.WATCH if self.buttons[base.TEXT_UNCHANGED].isVisible()
                                 else words.WATCH_BOXES_STILL_THERE)

        def tick_result(self, left):
            self.buttons[base.TEXT_CLOSE].setEnabled(left <= 0)
            if ((self.again_name is None or self.again_name in words.RESTING)
                    and (self.clock() - self.again_asked_ns) / 1e9 >= LOOK_SECONDS):
                was = self.again_name  # What is offered is looked at by the readings alone; its record, at the press.
                self.look_again(self.note_reading(self.read_headset()), whole=was is not None)
                if self.again_name != was:
                    self.show_ending()
            self.buttons[TEXT_AGAIN].setEnabled(left <= 0 and self.again_name is None)

        def on_event(self, event):
            if event[0] == "report" and not self.report_seen:
                self.boxes_off_ns = self.boxes_off_ns or self.clock()
            super().on_event(event)

        # ---- a further start -----------------------------------------------------------------------------------------
        def look_again(self, reading, whole=True):
            """Whether Start again can be offered now, with ``reading`` of the headset; ``again_name`` says why not."""
            self.again_asked_ns = self.clock()
            if not self.saved:  # First: it is said however the run ended.
                self.again_name = "report_not_saved"
            elif not self.ending.planned:
                self.again_name = "run_not_as_planned"
            elif self.watch_answer != guidance.PASSTHROUGH_UNCHANGED:
                self.again_name = "view_not_confirmed"
            elif self.config.again is None:
                self.again_name = "no_further_approval"
            else:
                try:
                    self.again_name = self.config.again(reading, whole)
                except Exception:  # A further run is never worth the page that says how this one ended.
                    self.again_name = "next_run_not_prepared"
            self.buttons[TEXT_AGAIN].setVisible(self.again_name is None)

        def pressed(self, text):
            if text == base.TEXT_START and self.buttons[text].isEnabled():
                self.look_at_headset()
                if self.start_refusal is not None:
                    return  # Nothing is started; the page's next tick says why.
            if text != TEXT_AGAIN:
                waiting = self.phase == base.PHASE_WATCH and self.watch_started_ns is None
                super().pressed(text)
                if waiting and self.phase == base.PHASE_WATCH:  # The headset is back on: the look around, as ever.
                    self.show_watch()
                    self.fit_texts()
            elif self.buttons[TEXT_AGAIN].isEnabled() and self.final is not None and self.again_name is None:
                self.look_again(self.note_reading(self.read_headset()))  # Now, and the next record with it.
                if self.again_name is None:
                    self.again = True
                    self.hide()
                else:
                    self.show_ending()

        # ---- the report ----------------------------------------------------------------------------------------------
        def block(self, ended_by):
            self.reading_after = self.note_reading(self.read_headset()) if self.started_ns is not None else None
            return dict(super().block(ended_by), headset=headset.report_block(self.reading_before, self.reading_after))

    return AppWindow


def create_window(config, **options):
    """The app's window for ``config``, with ``display_window.create_window``'s options."""
    return base.create_window(config, view=view, **options)


def new_frame(app, size=None, smallest=base.MIN_SIZE):
    """The app's one window, which holds its pages in turn, so that it stays where the wearer put it."""
    from PySide6 import QtCore, QtWidgets

    class Frame(QtWidgets.QWidget):
        page = None

        def closeEvent(self, event):
            if self.page is not None and self.page.final is None:
                self.page.close_requested = True
                event.ignore()  # The run's end comes first; the window closes after its report.
                return
            super().closeEvent(event)

        def hold(self, page):
            """Put ``page`` in the frame in place of the one before."""
            self.setUpdatesEnabled(False)
            old, self.page = self.page, page
            self.layout().addWidget(page)
            if old is not None:
                old.timer.stop()
                self.layout().removeWidget(old)
                old.deleteLater()  # And now: without ``exec`` Qt would leave it to the application's end.
                app.sendPostedEvents(old, QtCore.QEvent.Type.DeferredDelete)
            page.show()
            self.setUpdatesEnabled(True)

    frame = Frame()
    frame.setWindowTitle("SightCircuit")
    frame.setMinimumSize(*smallest)
    frame.resize(*(size or (1280, 800)))
    QtWidgets.QVBoxLayout(frame).setContentsMargins(0, 0, 0, 0)
    return frame


def carry_signal(old, new):
    """A signal that came while ``new`` took ``old``'s place in the frame, and that ``old`` never took up, ends ``new``.
    So does the end of the desktop, which is told once."""
    if old.signals_seen < old.signal_count:
        new.signal_number, new.signal_count = old.signal_number, new.signal_count + 1


def run_app(first, following=None, *, size=None, **options):
    """Show the app until it is closed. ``first`` is the first run's ``Config``; ``following()`` gives the next one's
    once Start again was pressed. Each run's report goes to its own ``Config.after``; the last one's is returned.
    ``options`` go to ``create_window``.

    One frame holds the pages of every run, so the window stays where the wearer put it.
    """
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    frame = new_frame(app, size)
    frame.hold(create_window(first, size=size, **options))
    with base.signals_noted(lambda: frame.page):
        frame.show()
        while True:
            page = frame.page
            while page.final is None or (page.isVisibleTo(frame) and frame.isVisible() and not page.leave):
                app.processEvents()
                time.sleep(base.TICK_MS / 1000 / 5)
            if page.leave or not frame.isVisible():  # Closed, or told to close, as Start again was pressed: closed.
                break
            following_config = following() if page.again and following is not None else None
            if following_config is None:
                break
            frame.hold(create_window(following_config, size=(frame.width(), frame.height()), **options))
            carry_signal(page, frame.page)
    report = frame.page.final
    frame.page.timer.stop()
    frame.hide()
    frame.deleteLater()
    return report
