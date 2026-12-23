"""The app's own window (work-order item L33): camera boxes until Stop, with a face made for the wearer.

``camera_hud --window --step LIVE`` opens it. It is a view of
``display_window``'s window (``create_window``'s ``view``), not a second one:
how a run is started, stopped, watched and reported is that window's, in one
copy with the test procedures' windows. What is the app's own is its pages:

1. **Home.** The app's name, and one question: does the room look normal? Yes
   goes on, No ends with nothing launched (the starting state, as in every
   window). Below it, what could be read of the charger and the battery.
2. **The two pages before Start.** The approved notices in full and word for
   word, each on its page, read to its end before the page can be left; the
   last with what will happen and the run's bounds. Start starts this one run.
3. **Running.** How long the boxes have been on, and Stop, the largest button.
   Nothing derived from a camera frame reaches the window during a run.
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
# "Yes, it changed" share the lower one, with "No, it is the same" above; and the question whether the boxes are gone
# keeps its two answers out of the middle of Stop's place, "No, I still see them" over "Something changed".
UPPER = (base.TEXT_COLOUR_STABLE, base.TEXT_STOP, base.TEXT_HEADSET_ON, base.TEXT_UNCHANGED, base.TEXT_NOT_CHANGED,
         TEXT_AGAIN)
LOWER = (base.TEXT_SOMETHING_ELSE, base.TEXT_CANCEL, base.TEXT_NEXT, base.TEXT_START, base.TEXT_HEADSET_OFF,
         base.TEXT_PANEL_GONE, base.TEXT_PANEL_SHOWN, base.TEXT_CHANGED, base.TEXT_CONFIRM_CHANGED, base.TEXT_CLOSE)
PANEL_GUARD = 2.5  # That question comes up where Stop was just pressed: its answers stay dead this much longer, and
                   # until no press has come for as long.
LOOK_SECONDS = 5.0  # How often Home, and the last page while it waits for it, look at the charger and the heat again.


def view(Window, PointerButton, label):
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
            self.setWindowTitle("SightCircuit")
            # Called while the window is being made, before its first page: the app's own state starts here.
            self.again = False  # Start again was pressed: the caller opens the next run.
            self.ending = self.saved = self.again_asked_ns = None
            self.again_name = "no_further_approval"  # Why Start again is not offered; None when it is.
            self.boxes_off_ns = None
            self.reading_after = None
            self.title = shapes.Heading(look.HEADING)
            self.count = shapes.Heading(look.CLOCK)
            self.line.setObjectName("line")
            self.tagline = label("", "tagline")
            self.plan = label("", "plan", align=QtCore.Qt.AlignmentFlag.AlignLeft)
            self.hint = label("", "hint")
            self.buttons[TEXT_AGAIN] = self.new_button(TEXT_AGAIN)
            page = QtWidgets.QWidget()  # What scrolls before Start: what will happen, then the notice.
            self.notice_page = column = QtWidgets.QVBoxLayout(page)
            self.notice_area.takeWidget()
            for widget in (self.plan, self.notice_label):
                column.addWidget(widget)
            column.addStretch(1)
            self.notice_area.setWidget(page)
            self.content = QtWidgets.QVBoxLayout(self)
            self.content.addWidget(self.title)
            self.content.addWidget(self.tagline)
            self.content.addWidget(self.notice_area)
            self.content.addStretch(2)
            for widget in (self.count, self.big, self.body, self.questions):
                self.content.addWidget(widget)
            self.content.addStretch(3)
            self.content.addWidget(self.line)
            self.content.setStretchFactor(self.notice_area, 100)
            # As in the shared window: a row joins the page before its buttons join the row, so that each button is
            # given its parent, and with it its owner, as it is added.
            upper, lower = QtWidgets.QVBoxLayout(), QtWidgets.QHBoxLayout()
            self.content.addLayout(upper)
            self.content.addLayout(lower)
            for text in UPPER:
                upper.addWidget(self.buttons[text])
            for text in LOWER:
                lower.addWidget(self.buttons[text], 3 if self.buttons[text].role == look.NEXT else 2)
            self.content.addWidget(self.hint)
            for text in (base.TEXT_PANEL_GONE, base.TEXT_PANEL_SHOWN):
                self.buttons[text].installEventFilter(self)
            self.look_at_headset()

        def style_sheet(self, unit):
            self.size_page(unit)
            return look.style_sheet(unit, MIN_UNIT)

        def resizeEvent(self, event):
            super().resizeEvent(event)
            self.fit_notice()

        def fit_notice(self):
            """Give a notice page the largest type, from the body text's down to the smallest, at which nothing of it
            has to be scrolled for. A page that is too long at the smallest scrolls, as in every window."""
            if self.phase != base.PHASE_NOTICE:
                return
            unit = unit_for(self.width(), self.height())
            self.layout().activate()
            view = self.notice_area.viewport()
            room = view.height()
            if not self.line.isVisibleTo(self):  # The line about Start, or about scrolling, may still join the page.
                room -= QtGui.QFontMetrics(self.line.font()).height() + self.content.spacing()
            edges = self.notice_page.contentsMargins()
            width = view.width() - edges.left() - edges.right()
            wrap = int(QtCore.Qt.TextFlag.TextWordWrap) | int(QtCore.Qt.AlignmentFlag.AlignLeft)
            shown = [widget for widget in (self.plan, self.notice_label) if widget.text()]
            font = QtGui.QFont(self.notice_label.font())
            for size in range(unit, look.small(unit, MIN_UNIT) - 1, -1):
                font.setPixelSize(size)
                metrics = QtGui.QFontMetrics(font)
                high = sum(metrics.boundingRect(QtCore.QRect(0, 0, width, 1 << 20), wrap, widget.text()).height()
                           for widget in shown)
                if high + self.notice_page.spacing() * len(shown) <= room:
                    break
            for widget in shown:
                widget.setStyleSheet(f"font-size: {size}px;")

        def size_page(self, unit):
            """The headings and the room around the page's parts; a notice page gives the most room to its notice."""
            notice = self.phase == base.PHASE_NOTICE
            self.title.set_unit(unit, look.HEADING_NOTICE if notice else look.HEADING)
            self.count.set_unit(unit)
            edge = round(unit * (0.8 if notice else 1.1))
            self.content.setContentsMargins(edge, edge, edge, edge)
            self.content.setSpacing(max(2, unit // 3))
            self.notice_page.setContentsMargins(0, 0, edge // 2, 0)
            self.notice_page.setSpacing(max(2, unit // 3))

        def paintEvent(self, _event):
            unit = unit_for(self.width(), self.height())
            shapes.paint_ground(self, unit, self.title.geometry().bottom() + unit * 0.1)

        def fit_texts(self):
            super().fit_texts()
            for widget in (self.tagline, self.plan, self.hint):
                shown = bool(widget.text())
                if widget.isVisibleTo(self) != shown:
                    widget.setVisible(shown)

        def read_headset(self):
            try:
                return None if self.config.read_headset is None else self.config.read_headset()
            except Exception:  # A reading is never worth a window.
                return None

        def look_at_headset(self):
            """The reading before the run, and whether the run may start by it: taken as Home opens, again while Home
            or the page with Start is up, and once more as Start is pressed."""
            self.looked_ns, self.reading_before = self.clock(), self.read_headset()
            ready = self.config.ready
            self.start_refusal = None if ready is None else ready(self.reading_before)

        def say_headset(self):
            """Home's line: the charger and the battery, or what keeps the run from starting."""
            if self.start_refusal is None or self.start_refusal in words.RESTING:
                self.say_line(*words.headset_line(self.reading_before))
            else:
                self.say_line(words.start_words(self.start_refusal, self.reading_before), True)

        def say_line(self, text, warning=False):
            """The line above the buttons; a ``warning`` is lit and bold."""
            self.line.setText(text)
            if bool(self.line.property("warning")) != warning:
                self.line.setProperty("warning", warning)
                self.line.style().unpolish(self.line)
                self.line.style().polish(self.line)

        # ---- the pages -----------------------------------------------------------------------------------------------
        def show_phase(self, phase):
            for widget in (self.tagline, self.plan, self.hint):
                widget.setText("")
            self.say_line("")
            super().show_phase(phase)  # What the page does; its words follow.
            self.size_page(unit_for(self.width(), self.height()))
            if phase == base.PHASE_STATE:
                self.say(words.APP_NAME, "", words.HOME_QUESTION, words.HOME_HINT)
                self.tagline.setText(words.TAGLINE)
                self.say_headset()
            elif phase == base.PHASE_RUN:
                self.say(words.TITLE_STARTING, words.STARTING, "", self.limit())
            elif phase == base.PHASE_PANEL:
                self.say(words.TITLE_PANEL, words.PANEL_ADVICE, words.PANEL)
            elif phase == base.PHASE_WATCH:
                self.say(words.TITLE_WATCH, "", words.WATCH)
                if self.watch_started_ns is None:  # After a presence end the count waits for the headset.
                    if self.panel_gone is None:  # The panel question was not asked: the boxes are confirmed gone.
                        self.say(words.TITLE_BOXES_OFF, words.WATCH_AFTER_PRESENCE_END)
                    else:
                        self.say(words.TITLE_WATCH, words.WATCH_AFTER_PRESENCE_END_UNCONFIRMED)
            elif phase == base.PHASE_CONFIRM:
                self.say(words.TITLE_CONFIRM, "", words.CONFIRM)
            elif phase == base.PHASE_RESULT:
                self.show_ending()
            self.fit_texts()
            self.layout().invalidate()

        def say(self, title, body="", big="", hint=""):
            self.title.setText(title)
            for widget, text in ((self.body, body), (self.big, big), (self.hint, hint)):
                widget.setText(text)

        def show_notice(self):
            super().show_notice()  # The notice, whole, its bounds, and which button goes on.
            index, count = self.notice_index, len(self.config.notices)
            self.title.setText(words.TITLE_NOTICES[index] if count == len(words.TITLE_NOTICES) else words.APP_NAME)
            plan = " ".join(flows.plan(self.config.flow, self.config.plan_seconds))
            text = self.notice_label.text()
            self.plan.setText("")
            if f"\n\n{plan}\n\n" in text:  # What will happen comes first, in the larger type; every word stays.
                self.plan.setText(plan)
                self.notice_label.setText(text.replace(f"\n\n{plan}\n\n", "\n\n"))
            self.fit_texts()
            self.size_page(unit_for(self.width(), self.height()))
            self.fit_notice()

        def limit(self):
            """The line under Stop. It is there from the run's first page on, and its room to the last: were it to come
            or go, Stop would move, and a press that began just before would be lost."""
            return words.RUNNING_LIMIT.format(limit=flows.limit_words(self.config.plan_seconds))

        def show_running(self):
            self.count.setText(words.clock_words(0))
            self.say(words.TITLE_RUNNING, words.RUNNING, "", self.limit())
            self.fit_texts()

        def show_stopping(self):
            self.boxes_off_ns = self.boxes_off_ns or self.clock()
            self.say(words.TITLE_STOPPING, words.STOPPING, "", words.BLANK)
            self.fit_texts()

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

        # ---- the clock -----------------------------------------------------------------------------------------------
        def guard_seconds(self):
            return super().guard_seconds() * (PANEL_GUARD if self.phase == base.PHASE_PANEL else 1)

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
            if event.type() == QtCore.QEvent.Type.MouseButtonPress:
                self.pressed_early()
            return False

        def show_start(self, line, ready):
            if (self.clock() - self.looked_ns) / 1e9 >= LOOK_SECONDS:
                self.look_at_headset()
            held = self.start_refusal is not None  # Then Start is dead, and the line says why.
            self.say_line(words.start_words(self.start_refusal, self.reading_before) if held else line, held)
            self.buttons[base.TEXT_START].setEnabled(ready and not held)

        def boxes_on_seconds(self):
            """How long the boxes were on: from the run's first frame to its Stop or its end; a run that ended on its
            own limit was on for that limit."""
            if self.first_presented_ns is None:
                return None
            if self.final is not None and self.final.get("status") == "completed":
                return self.config.plan_seconds
            return max(0, (self.boxes_off_ns or self.clock()) - self.first_presented_ns) / 1e9

        def tick_run(self, now):
            super().tick_run(now)
            if self.first_presented_ns is not None and self.stop_ns is None and not self.report_seen:
                self.count.setText(words.clock_words((now - self.first_presented_ns) / 1e9))

        def tick_watch(self, now, live):
            super().tick_watch(now, live)
            if self.panel_gone == flows.NO:  # What to do comes first; the question once it can be answered.
                self.text_counting = words.WATCH_COUNTING_STILL_THERE
                self.big.setText(words.WATCH if self.buttons[base.TEXT_UNCHANGED].isVisible()
                                 else words.WATCH_BOXES_STILL_THERE)

        def tick_result(self, left):
            self.buttons[base.TEXT_CLOSE].setEnabled(left <= 0)
            if ((self.again_name is None or self.again_name in words.RESTING)
                    and (self.clock() - self.again_asked_ns) / 1e9 >= LOOK_SECONDS):
                was = self.again_name  # What is offered is looked at by the readings alone; its record, at the press.
                self.look_again(self.read_headset(), whole=was is not None)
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
                    self.say(words.TITLE_WATCH, "", words.WATCH)
                    self.fit_texts()
            elif self.buttons[TEXT_AGAIN].isEnabled() and self.final is not None and self.again_name is None:
                self.look_again(self.read_headset())  # Now, and the next record with it.
                if self.again_name is None:
                    self.again = True
                    self.hide()
                else:
                    self.show_ending()

        # ---- the report ----------------------------------------------------------------------------------------------
        def block(self, ended_by):
            self.reading_after = self.read_headset() if self.started_ns is not None else None
            return dict(super().block(ended_by), headset=headset.report_block(self.reading_before, self.reading_after))

    return AppWindow


def create_window(config, **options):
    """The app's window for ``config``, with ``display_window.create_window``'s options."""
    return base.create_window(config, view=view, **options)


def run_app(first, following=None, *, size=None, **options):
    """Show the app until it is closed. ``first`` is the first run's ``Config``; ``following()`` gives the next one's
    once Start again was pressed. Each run's report goes to its own ``Config.after``; the last one's is returned.
    ``options`` go to ``create_window``.

    One frame holds the pages of every run, so the window stays where the wearer put it.
    """
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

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
                old.deleteLater()
            page.show()
            self.setUpdatesEnabled(True)

    frame = Frame()
    frame.setWindowTitle("SightCircuit")
    frame.setMinimumSize(*base.MIN_SIZE)
    frame.resize(*(size or (1280, 800)))
    QtWidgets.QVBoxLayout(frame).setContentsMargins(0, 0, 0, 0)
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
            if page.signals_seen < page.signal_count:  # A signal that came between the two pages ends the new one.
                frame.page.signal_number, frame.page.signal_count = page.signal_number, frame.page.signal_count + 1
    report = frame.page.final
    frame.page.timer.stop()
    frame.hide()
    frame.deleteLater()
    return report
