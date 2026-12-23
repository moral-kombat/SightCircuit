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
ROLES = {**dict.fromkeys((base.TEXT_COLOUR_STABLE, base.TEXT_HEADSET_ON, base.TEXT_PANEL_GONE, base.TEXT_UNCHANGED,
                          TEXT_AGAIN), look.GO), base.TEXT_NEXT: look.NEXT, base.TEXT_START: look.NEXT,
         base.TEXT_STOP: look.STOP}  # Every other button is ``look.OTHER``.
AGAIN_LOOK_SECONDS = 5.0  # How often the last page looks again whether the headset has cooled or the charger is back.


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
            self.reading_before = self.read_headset()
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
            first, second = QtWidgets.QVBoxLayout(), QtWidgets.QHBoxLayout()
            self.content.addLayout(first)
            self.content.addLayout(second)
            for text, widget in self.buttons.items():
                if widget.role in (look.GO, look.STOP):
                    first.addWidget(widget)
                else:
                    second.addWidget(widget, 3 if widget.role == look.NEXT else 2)
            self.content.addWidget(self.hint)

        def style_sheet(self, unit):
            self.size_page(unit)
            return look.style_sheet(unit, MIN_UNIT)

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

        # ---- the pages -----------------------------------------------------------------------------------------------
        def show_phase(self, phase):
            for widget in (self.tagline, self.plan, self.hint):
                widget.setText("")
            super().show_phase(phase)  # What the page does; its words follow.
            self.size_page(unit_for(self.width(), self.height()))
            if phase == base.PHASE_STATE:
                self.say(words.APP_NAME, "", words.HOME_QUESTION, words.HOME_HINT)
                self.tagline.setText(words.TAGLINE)
                self.line.setText(words.headset_line(self.reading_before))
            elif phase == base.PHASE_RUN:
                self.say(words.TITLE_STARTING, words.STARTING)
            elif phase == base.PHASE_PANEL:
                self.say(words.TITLE_PANEL, "", words.PANEL)
            elif phase == base.PHASE_WATCH:
                self.say(words.TITLE_WATCH, "", words.WATCH)
                if self.watch_started_ns is None:  # After a presence end the count waits for the headset.
                    self.say(words.TITLE_BOXES_OFF, words.WATCH_AFTER_PRESENCE_END)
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

        def show_running(self):
            self.count.setText(words.clock_words(0))
            self.say(words.TITLE_RUNNING, words.RUNNING, "",
                     words.RUNNING_LIMIT.format(limit=flows.limit_words(self.config.plan_seconds)))
            self.fit_texts()

        def show_stopping(self):
            self.boxes_off_ns = self.boxes_off_ns or self.clock()
            self.say(words.TITLE_STOPPING, words.STOPPING)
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
            if self.again_name == "no_further_approval" and not ending.planned:
                again = []  # The advice already says what to do.
            code = ending.code
            if headset.same(self.reading_before, self.reading_after, "tracking") is False:
                code += ", tracking_restarted"  # Such a run is not counted; the view is the wearer's to judge.
            self.say(ending.title, "\n".join(filter(None, (*named, " ".join(filter(None, (ending.advice, *again)))))),
                     ending.happened, f"For the Frame manager: {code}")

        # ---- the clock -----------------------------------------------------------------------------------------------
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

        def tick_result(self, left):
            self.buttons[base.TEXT_CLOSE].setEnabled(left <= 0)
            now = self.clock()
            if self.again_name in words.RESTING and (now - self.again_asked_ns) / 1e9 >= AGAIN_LOOK_SECONDS:
                was = self.again_name
                self.look_again(self.read_headset())
                if self.again_name != was:
                    self.show_ending()
            self.buttons[TEXT_AGAIN].setEnabled(left <= 0 and self.again_name is None)

        def on_event(self, event):
            if event[0] == "report" and not self.report_seen:
                self.boxes_off_ns = self.boxes_off_ns or self.clock()
            super().on_event(event)

        # ---- a further start -----------------------------------------------------------------------------------------
        def look_again(self, reading):
            """Whether Start again can be offered now, with ``reading`` of the headset; ``again_name`` says why not."""
            self.again_asked_ns = self.clock()
            if not self.ending.planned:
                self.again_name = "run_not_as_planned"
            elif self.watch_answer != guidance.PASSTHROUGH_UNCHANGED:
                self.again_name = "view_not_confirmed"
            elif not self.saved:
                self.again_name = "report_not_saved"
            elif self.config.again is None:
                self.again_name = "no_further_approval"
            else:
                self.again_name = self.config.again(reading)
            self.buttons[TEXT_AGAIN].setVisible(self.again_name is None)

        def pressed(self, text):
            if text != TEXT_AGAIN:
                super().pressed(text)
            elif self.buttons[TEXT_AGAIN].isEnabled() and self.final is not None and self.again_name is None:
                self.again = True
                self.hide()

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
