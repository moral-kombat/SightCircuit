"""The headset window for the displayed steps (work-order item L20, part 1): ``camera_hud --window``.

The wearer runs a displayed step alone in the headset, with the controller's
pointer on the Frame's desktop, as the camera runs were run through
``camera_guide``'s window. The window is a front end of ``camera_hud``, the
only command line that can reach real output: it adds no capability and
raises no bound. Its screens, one thing on each:

1. The starting state: what the wearer sees now, "Colour, stable" or
   "Something else"; the second ends there with nothing launched.
2. The notices: every notice the terminal path prints, in full, each on a
   page of its own that is read whole without scrolling, with only the
   keyboard wording replaced (``confirmation.window_notice``); then what will
   happen and the run's bounds. Start can be pressed once the last page has
   been up a few seconds (counted down) and, with ``--hold-start``, once the
   Frame manager has released it. Pressing Start replaces the typed yes and
   nothing else: the worker then verifies and consumes the record, and only
   then launches anything, exactly as the terminal path does.
3. The run: the flow's instruction, the place to hold the bottle as text when
   the run announces a cue (still recorded as a mark), the wearer's answers
   as buttons, and Stop. Stop ends the run as Ctrl-C does: the display is
   taken down by the run's own end, the report says ``cancelled`` with reason
   ``stop_button``, and the report is saved.
4. The watch after the run (``--watch-seconds``, 10 or 30), with a countdown
   that stands still while a planned headset removal is under way, answered
   "Passthrough unchanged" or "Something changed" (asked once more to confirm).
5. The result in words, and Close.

The run is in a second process of ``camera_hud`` (``--window-worker``), on
its main thread, launched with a token on an inherited descriptor
(``runtime.window_worker``). It calls ``camera_hud.prepare`` on the same
arguments and runs the same ``execute``: the same scope verification, the same
driver, the same report. During the run it tells the window one kind of
thing, a cue's label from the closed vocabulary; the report reaches the window
only after the run has ended. Nothing camera-derived is shown while the run
is active, and no image is ever shown, saved or written.

A pointer interface that cannot be worked by accident, as ``camera_guide``'s:
no key starts, answers or stops anything; every button is dead for a guard
interval after it appears; the two consequential waits (before Start, before
Close) are counted down on the screen.
"""
from dataclasses import dataclass, field
import queue
import time

from ..camera import guide as guidance
from ..runtime.window_worker import MIN_UNIT, hold_released, unit_for
from . import display_guide as flows

TICK_MS = 50
GUARD_SECONDS = guidance.GUARD_MS / 1000
START_DWELL_SECONDS = 5.0
CLOSE_DWELL_SECONDS = 3.0
MIN_SIZE = (640, 480)
PHASES = (PHASE_STATE, PHASE_NOTICE, PHASE_RUN, PHASE_WATCH, PHASE_CONFIRM, PHASE_RESULT) = (
    "state", "notice", "run", "watch", "confirm", "result")
TEXT_COLOUR_STABLE, TEXT_SOMETHING_ELSE = "Colour, stable", "Something else"
TEXT_NEXT, TEXT_START, TEXT_CANCEL, TEXT_STOP, TEXT_CLOSE = "Next", "Start", "Cancel", "Stop", "Close"
TEXT_UNCHANGED, TEXT_CHANGED = "Passthrough unchanged", "Something changed"
TEXT_CONFIRM_CHANGED, TEXT_NOT_CHANGED = "Yes, it changed", "No, it did not"
TEXT_HEADSET_OFF, TEXT_HEADSET_ON = "Taking the headset off", "Headset back on"
START_QUESTION = "What do you see in the headset right now?"
WATCH_QUESTION = "Look around. Is the view through the headset the same as before the run?"
CONFIRM_QUESTION = "You said the passthrough picture changed."
TEXT_RUNNING = "The run is on. Answer when you are sure; you can change an answer"
TEXT_STOPPING = "Stopping. Please wait"
TEXT_PAUSED = "The watch is paused while the headset is off. Press Headset back on when it is on again"


@dataclass
class Config:
    """One window run. ``spec`` goes to the worker as its first line; ``unstarted`` and ``finish`` are the
    command's: the report of a run that never started, and the check of the report with the window block."""
    flow: str
    notices: tuple
    bounds: str
    spec: dict
    worker_command: list
    unstarted: object
    finish: object
    hold_start: object = None
    watch_seconds: int = flows.DEFAULT_WATCH_SECONDS
    guard_seconds: float = GUARD_SECONDS
    start_dwell_seconds: float = START_DWELL_SECONDS
    close_dwell_seconds: float = CLOSE_DWELL_SECONDS
    hold_timeout_seconds: float = guidance.HOLD_TIMEOUT_SECONDS
    worker_env: dict = field(default_factory=dict)


def result_text(report):
    """The run's end in plain words, from the finished report only; it judges nothing."""
    status, reason = report.get("status"), report.get("reason")
    if status == "completed":
        return "The run ended on its bound."
    if status == "cancelled" and reason == "stop_button":
        return "The run was stopped with Stop. The display was taken down."
    if status == "cancelled":
        return "The run was interrupted. The display was taken down."
    if status == "refused":
        return f"The run was refused before anything was launched ({reason}). Tell the Frame manager."
    if reason in (guidance.DECLINED, guidance.STARTING_STATE_NOT_STABLE, guidance.HOLD_NOT_RELEASED):
        return f"Not started ({reason}). Nothing was launched. Tell the Frame manager."
    return f"The run ended: {status}, {reason}. Tell the Frame manager."


def create_window(config, *, worker_factory=None, clock=time.monotonic_ns, size=None):
    """The window for ``config``. ``worker_factory(spec, on_event)`` makes the run's process handle."""
    from PySide6 import QtCore, QtWidgets
    from ..runtime.window_worker import RunWorker
    from ..camera.marks import VOCABULARY
    Qt = QtCore.Qt
    if worker_factory is None:
        def worker_factory(spec, on_event):
            return RunWorker(spec, on_event, command=config.worker_command, env=config.worker_env,
                             name="camera-hud-window-worker", fd_flag="--window-worker-fd",
                             labelled_events={"cue": VOCABULARY})

    class Label(QtWidgets.QLabel):
        """A label that asks for a new layout when its font changes (a style sheet, a larger text setting)."""

        def changeEvent(self, event):
            super().changeEvent(event)
            if event.type() == QtCore.QEvent.Type.FontChange and self.window() is not None:
                parent = self.parentWidget()
                while parent is not None and not isinstance(parent, QtWidgets.QScrollArea):
                    parent = parent.parentWidget()
                if parent is not None:
                    parent.updateGeometry()
                if self.window().layout() is not None:
                    self.window().layout().invalidate()

    def label(text="", name="body", align=Qt.AlignmentFlag.AlignCenter):
        widget = Label(text)
        widget.setObjectName(name)
        widget.setWordWrap(True)
        widget.setAlignment(align)
        widget.setTextFormat(Qt.TextFormat.PlainText)
        return widget

    class PointerButton(QtWidgets.QPushButton):
        """A button only a pointer clicks: no key starts, answers or stops anything."""

        def keyPressEvent(self, event):
            event.ignore()

        def keyReleaseEvent(self, event):
            event.ignore()

    def button(text):
        widget = PointerButton(text)
        widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        widget.setAutoDefault(False)
        widget.setEnabled(False)  # Until its screen has been up for the guard interval.
        return widget

    class WholeArea(QtWidgets.QScrollArea):
        """A scroll area whose layout gives it its text's whole height at its width (``camera_guide``'s)."""

        def hasHeightForWidth(self):
            return True

        def heightForWidth(self, width):
            margins = self.contentsMargins()
            return self.widget().heightForWidth(max(1, width - margins.left() - margins.right())) + margins.top() + \
                margins.bottom()

        def minimumSizeHint(self):
            hint = super().minimumSizeHint()
            return QtCore.QSize(hint.width(), self.heightForWidth(max(self.width(), hint.width())))

        def sizeHint(self):
            hint = super().sizeHint()
            return QtCore.QSize(hint.width(), self.heightForWidth(max(self.width(), hint.width())))

    def whole(widget):
        area = WholeArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        policy = QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Policy.Preferred, QtWidgets.QSizePolicy.Policy.Minimum)
        policy.setHeightForWidth(True)
        area.setSizePolicy(policy)
        area.setWidget(widget)
        return area

    class Window(QtWidgets.QWidget):
        def __init__(self):
            super().__init__()
            self.setWindowTitle(f"SightCircuit display step {flows.STEP_OF[config.flow]}")
            self.setMinimumSize(*MIN_SIZE)
            self.phase, self.final, self.worker, self.report = PHASE_STATE, None, None, None
            self.events = queue.Queue()
            self.answers = flows.Answers(config.flow)
            self.starting_state = self.started_ns = self.stop_ns = self.ended_by = None
            self.notice_index, self.notices_shown = 0, []
            self.opened_ns = self.page_ns = clock()
            self.hold_released_ns, self.hold_timed_out = None, False
            self.watch_started_ns, self.watch_state, self.watch_answer, self.watch_confirmed = None, None, None, None
            self.pauses = []
            self.close_requested = self.signal_number = None
            self.answer_buttons = {}
            left_top = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
            self.title = label("", "title")
            self.notice_label = label("", "small", align=left_top)
            self.notice_area = whole(self.notice_label)
            self.body = label("", "body")
            self.big = label("", "big")
            self.count = label("", "count")
            self.line = label("", "body")
            content = QtWidgets.QVBoxLayout(self)
            for widget in (self.title, self.notice_area, self.body, self.big, self.count):
                content.addWidget(widget)
            self.questions = QtWidgets.QWidget()
            grid = QtWidgets.QGridLayout(self.questions)
            for row, (question, words, offered) in enumerate(flows.QUESTIONS[config.flow]):
                grid.addWidget(label(words, "body", align=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                               row, 0)
                for column, answer in enumerate(offered, 1):
                    widget = button(flows.ANSWER_TEXT[answer])
                    widget.setCheckable(True)
                    widget.clicked.connect(lambda _=False, q=question, a=answer: self.press_answer(q, a))
                    grid.addWidget(widget, row, column)
                    self.answer_buttons[(question, answer)] = widget
            content.addWidget(self.questions)
            content.addStretch(1)
            content.addWidget(self.line)
            row = QtWidgets.QHBoxLayout()
            self.buttons = {}
            for text in (TEXT_COLOUR_STABLE, TEXT_SOMETHING_ELSE, TEXT_CANCEL, TEXT_NEXT, TEXT_START, TEXT_STOP,
                         TEXT_HEADSET_OFF, TEXT_HEADSET_ON, TEXT_UNCHANGED, TEXT_CHANGED, TEXT_CONFIRM_CHANGED,
                         TEXT_NOT_CHANGED, TEXT_CLOSE):
                widget = button(text)
                widget.clicked.connect(lambda _=False, t=text: self.pressed(t))
                row.addWidget(widget)
                self.buttons[text] = widget
            content.addLayout(row)
            self.resize(*(size or (1280, 800)))
            self.timer = QtCore.QTimer(self)
            self.timer.timeout.connect(self.tick)
            self.timer.start(TICK_MS)
            self.show_phase(PHASE_STATE)

        # ---- layout and the type's size --------------------------------------------------------------------------
        def resizeEvent(self, event):
            unit = unit_for(self.width(), self.height())
            self.setStyleSheet(
                f"QWidget {{ background: #10151b; color: #f4f6f8; font-size: {unit}px; }}"
                f"QLabel#title {{ font-size: {int(unit * 1.4)}px; font-weight: bold; }}"
                f"QLabel#big {{ font-size: {int(unit * 1.4)}px; font-weight: bold; color: #ffd23f; }}"
                f"QLabel#count {{ font-size: {unit * 3}px; font-weight: bold; color: #ffd23f; }}"
                f"QLabel#small {{ font-size: {max(MIN_UNIT, int(unit * 0.8))}px; }}"
                f"QPushButton {{ font-size: {int(unit * 1.1)}px; font-weight: bold; border-radius: {unit // 2}px; "
                f"padding: {unit // 3}px {unit // 2}px; background: #2c3e50; }}"
                f"QPushButton:checked {{ background: #ffd23f; color: #10151b; }}"
                f"QPushButton:disabled {{ color: #5b6b7c; }}")
            super().resizeEvent(event)

        def offer(self, *texts):
            """Show exactly these buttons, dead for the guard interval from now."""
            for text, widget in self.buttons.items():
                widget.setVisible(text in texts)
                widget.setEnabled(False)
            self.page_ns = clock()

        def show_phase(self, phase):
            self.phase = phase
            self.notice_area.setVisible(phase == PHASE_NOTICE)
            self.questions.setVisible(phase == PHASE_RUN)
            for text in (self.body, self.big, self.count, self.line):
                text.setText("")
            if phase == PHASE_STATE:
                self.title.setText(START_QUESTION)
                self.body.setText("Colour, stable: the room in colour and steady. Something else: anything else.")
                self.offer(TEXT_SOMETHING_ELSE, TEXT_COLOUR_STABLE)
            elif phase == PHASE_NOTICE:
                self.show_notice()
            elif phase == PHASE_RUN:
                self.title.setText(f"Step {flows.STEP_OF[config.flow]}")
                self.body.setText(TEXT_RUNNING)
                self.offer(TEXT_STOP)
            elif phase == PHASE_WATCH:
                self.title.setText(WATCH_QUESTION)
                self.watch_started_ns = clock()
                self.offer(TEXT_HEADSET_OFF)
            elif phase == PHASE_CONFIRM:
                self.title.setText(CONFIRM_QUESTION)
                self.body.setText("Is that right?")
                self.offer(TEXT_NOT_CHANGED, TEXT_CONFIRM_CHANGED)
            elif phase == PHASE_RESULT:
                self.title.setText("Result")
                self.body.setText(result_text(self.final))
                self.offer(TEXT_CLOSE)
            self.fit_texts()

        def fit_texts(self):
            """A status text takes room only while it says something: the notice pages keep the height they need."""
            for widget in (self.body, self.big, self.count, self.line):
                shown = bool(widget.text())
                if widget.isVisibleTo(self) != shown:
                    widget.setVisible(shown)

        def show_notice(self):
            last = self.notice_index == len(config.notices) - 1
            self.title.setText(f"Notice {self.notice_index + 1} of {len(config.notices)}")
            text = config.notices[self.notice_index]
            if last:
                text += "\n\n" + " ".join(flows.PLANS[config.flow]) + "\n\nBounds: " + config.bounds
            self.notice_label.setText(text)
            self.notice_area.updateGeometry()  # The area takes its text's whole height at once, for each page.
            self.layout().invalidate()
            self.notices_shown.append(self.notice_index + 1)
            self.offer(TEXT_CANCEL, TEXT_START if last else TEXT_NEXT)

        # ---- the clock ----------------------------------------------------------------------------------------------
        def tick(self):
            try:
                self.tick_once()
            finally:
                self.fit_texts()

        def tick_once(self):
            now = clock()
            while True:
                try:
                    event = self.events.get_nowait()
                except queue.Empty:
                    break
                self.on_event(event)
            if self.signal_number is not None and self.final is None:
                self.end_early(flows.ENDED_SIGNAL)
            if self.close_requested and self.final is None:
                self.end_early(flows.ENDED_CLOSED)
            live = (now - self.page_ns) / 1e9 >= config.guard_seconds
            if self.phase == PHASE_NOTICE and self.notice_index == len(config.notices) - 1:
                self.tick_start(now)
                return
            if self.phase == PHASE_WATCH:
                self.tick_watch(now, live)
                return
            if self.phase == PHASE_RESULT:
                left = config.close_dwell_seconds - (now - self.page_ns) / 1e9
                self.line.setText(f"Close in {max(0, left):.0f} s" if left > 0 else "")
                self.buttons[TEXT_CLOSE].setEnabled(left <= 0)
                return
            for text, widget in self.buttons.items():
                if widget.isVisible() and not (self.phase == PHASE_RUN and self.stop_ns is not None):
                    widget.setEnabled(live)
            if self.phase == PHASE_RUN:
                for widget in self.answer_buttons.values():
                    widget.setEnabled(live and self.stop_ns is None)

        def tick_start(self, now):
            held = config.hold_start is not None
            if held and self.hold_released_ns is None:
                if hold_released(config.hold_start):
                    self.hold_released_ns = now
                elif (now - self.opened_ns) / 1e9 >= config.hold_timeout_seconds:
                    self.hold_timed_out = True
                    self.finish_unstarted(guidance.HOLD_NOT_RELEASED, flows.ENDED_HOLD_TIMEOUT)
                    return
            shown = (now - self.page_ns) / 1e9
            left = config.start_dwell_seconds - shown
            if held and self.hold_released_ns is not None:
                left = max(left, config.guard_seconds - (now - self.hold_released_ns) / 1e9)
            ready = left <= 0 and (not held or self.hold_released_ns is not None)
            self.line.setText(guidance.start_line(max(0, left), held=held, released=self.hold_released_ns is not None))
            self.buttons[TEXT_START].setEnabled(ready)
            self.buttons[TEXT_CANCEL].setEnabled(shown >= config.guard_seconds)

        def watch_left(self, now):
            paused = sum(((on or now) - off) for off, on in self.pauses)
            return config.watch_seconds - (now - self.watch_started_ns - paused) / 1e9

        def tick_watch(self, now, live):
            off = bool(self.pauses) and self.pauses[-1][1] is None
            left = self.watch_left(now)
            if off:
                self.body.setText(TEXT_PAUSED)
                self.count.setText(f"{max(0, left):.0f}")
                self.buttons[TEXT_HEADSET_ON].setEnabled(live)
                return
            if left > 0:
                self.body.setText("Keep looking around until the count reaches zero.")
                self.count.setText(f"{left:.0f}")
                self.buttons[TEXT_HEADSET_OFF].setEnabled(live)
                return
            if not self.buttons[TEXT_UNCHANGED].isVisible():
                self.count.setText("")
                self.body.setText("")
                self.offer(TEXT_CHANGED, TEXT_UNCHANGED)
                return
            for text in (TEXT_CHANGED, TEXT_UNCHANGED):
                self.buttons[text].setEnabled(live)

        # ---- presses -----------------------------------------------------------------------------------------------
        def pressed(self, text):
            now = clock()
            if not self.buttons[text].isEnabled() or self.final is not None and text != TEXT_CLOSE:
                return
            if text == TEXT_COLOUR_STABLE:
                self.starting_state = guidance.START_COLOUR_STABLE
                self.show_phase(PHASE_NOTICE)
            elif text == TEXT_SOMETHING_ELSE:
                self.starting_state = guidance.START_SOMETHING_ELSE
                self.finish_unstarted(guidance.STARTING_STATE_NOT_STABLE, flows.ENDED_NOT_STARTED)
            elif text == TEXT_NEXT:
                self.notice_index += 1
                self.show_notice()
            elif text == TEXT_CANCEL:
                self.finish_unstarted(guidance.DECLINED, flows.ENDED_CANCEL)
            elif text == TEXT_START:
                self.started_ns = now
                self.show_phase(PHASE_RUN)
                self.worker = worker_factory(config.spec, self.events.put)
                self.worker.start()
            elif text == TEXT_STOP:
                self.request_stop(now)
            elif text == TEXT_HEADSET_OFF:
                self.pauses.append([now, None])
                self.offer(TEXT_HEADSET_ON)
            elif text == TEXT_HEADSET_ON:
                self.pauses[-1][1] = now
                self.offer(TEXT_HEADSET_OFF)
            elif text == TEXT_UNCHANGED:
                self.watch_state, self.watch_answer = guidance.WATCH_HELD, guidance.PASSTHROUGH_UNCHANGED
                self.finish_run()
            elif text == TEXT_CHANGED:
                self.show_phase(PHASE_CONFIRM)
            elif text in (TEXT_CONFIRM_CHANGED, TEXT_NOT_CHANGED):
                self.watch_state = guidance.WATCH_HELD
                self.watch_answer = (guidance.PASSTHROUGH_CHANGED if text == TEXT_CONFIRM_CHANGED
                                     else guidance.PASSTHROUGH_UNCHANGED)
                self.watch_confirmed = text == TEXT_CONFIRM_CHANGED
                self.finish_run()
            elif text == TEXT_CLOSE:
                self.hide()

        def press_answer(self, question, answer):
            widget = self.answer_buttons[(question, answer)]
            if self.phase != PHASE_RUN or self.stop_ns is not None or not widget.isEnabled():
                widget.setChecked(False)
                return
            self.answers.press(question, answer, clock())
            for (other_question, other), other_widget in self.answer_buttons.items():
                if other_question == question:
                    other_widget.setChecked(other == answer)

        def request_stop(self, now):
            if self.stop_ns is None and self.worker is not None:
                self.stop_ns = now
                self.ended_by = self.ended_by or flows.ENDED_STOP
                self.body.setText(TEXT_STOPPING)
                for widget in (*self.answer_buttons.values(), self.buttons[TEXT_STOP]):
                    widget.setEnabled(False)
                self.worker.stop()

        def end_early(self, ended_by):
            if self.phase == PHASE_RUN and self.worker is not None:
                self.ended_by = ended_by
                self.request_stop(clock())
            elif self.started_ns is None:
                self.finish_unstarted(guidance.DECLINED if ended_by != flows.ENDED_SIGNAL else "signal", ended_by)
            elif self.report is not None:  # After the run: the watch is left unanswered, the report is saved.
                self.watch_state = self.watch_state or guidance.WATCH_NOT_STARTED
                self.finish_run(ended_by)

        # ---- the worker ----------------------------------------------------------------------------------------------
        def on_event(self, event):
            if event[0] == "cue":
                _, place, at = event
                self.answers.cue(place, at)
                self.big.setText(flows.PLACE_TEXT.get(place, place))
                return
            if event[0] == "report":
                self.report = event[1] if isinstance(event[1], dict) else config.unstarted("window_worker_ended")
                if self.worker is not None:
                    self.worker.close()
                self.ended_by = self.ended_by or flows.ENDED_RUN
                for widget in (*self.answer_buttons.values(), self.buttons[TEXT_STOP]):
                    widget.setEnabled(False)
                if self.report.get("status") == "refused" or self.ended_by in (flows.ENDED_SIGNAL, flows.ENDED_CLOSED):
                    self.watch_state = guidance.WATCH_NOT_STARTED
                    self.finish_run()
                else:
                    self.show_phase(PHASE_WATCH)

        # ---- the end -------------------------------------------------------------------------------------------------
        def hold_block(self):
            if config.hold_start is None:
                return None
            return guidance.hold_block(released_ns=self.hold_released_ns, started_ns=self.started_ns,
                                       timed_out=self.hold_timed_out, timeout_seconds=config.hold_timeout_seconds)

        def block(self, ended_by):
            watch = flows.watch_block(config.watch_seconds, state=self.watch_state or guidance.WATCH_NOT_STARTED,
                                      answer=self.watch_answer, confirmed=self.watch_confirmed,
                                      pauses=[tuple(pause) for pause in self.pauses])
            return flows.window_block(config.flow, self.answers, starting_state=self.starting_state,
                                      notices_shown=self.notices_shown, started_ns=self.started_ns,
                                      ended_by=ended_by, start_hold=self.hold_block(), watch=watch)

        def finish_unstarted(self, reason, ended_by):
            report = config.unstarted(reason)
            report["window"] = self.block(ended_by)
            self.final = config.finish(report)
            self.show_phase(PHASE_RESULT)

        def finish_run(self, ended_by=None):
            report = dict(self.report)
            report["window"] = self.block(ended_by or self.ended_by)
            self.final = config.finish(report)
            self.show_phase(PHASE_RESULT)

        def closeEvent(self, event):
            if self.final is None:
                self.close_requested = True
                event.ignore()  # The run's end comes first; the window closes after its report.
                return
            super().closeEvent(event)

    return Window()


def run_window(config, *, size=None):
    """Show the window until it is closed; the final report (the run's, or an unstarted run's, with its block)."""
    import signal
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = create_window(config, size=size)
    previous = {}

    def note(number, _frame):  # Taken up on the window's next tick: the run is stopped, the report kept.
        window.signal_number = number
    for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        previous[number] = signal.signal(number, note)
    try:
        window.show()
        while window.isVisible() or window.final is None:
            app.processEvents()
            time.sleep(TICK_MS / 1000 / 5)
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)
    return window.final


class Driver:
    """Presses a window's buttons as a wearer would, offscreen, for ``--validate`` and the tests."""

    def __init__(self, window, timeout_seconds=60.0):
        from PySide6 import QtWidgets
        self.window, self.app, self.timeout = window, QtWidgets.QApplication.instance(), timeout_seconds

    def pump(self):
        self.app.processEvents()
        time.sleep(0.01)

    def wait(self, condition, seconds=None):
        deadline = time.monotonic() + (self.timeout if seconds is None else seconds)
        while not condition():
            if time.monotonic() > deadline:
                raise TimeoutError(f"window_driver_timeout_in_{self.window.phase}")
            self.pump()

    def press(self, text):
        widget = self.window.buttons[text]
        self.wait(lambda: widget.isVisible() and widget.isEnabled())
        widget.click()
        self.pump()

    def answer(self, question, answer):
        widget = self.window.answer_buttons[(question, answer)]
        self.wait(lambda: widget.isVisible() and widget.isEnabled())
        widget.click()
        self.pump()


def drive_validation(config, *, size=(1280, 800), timeout_seconds=90.0, pause_watch=False):
    """One window flow from the starting state to Close, offscreen, answering the first choice of every question
    (for L-D5 once at each place shown); the final report."""
    from PySide6 import QtWidgets
    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = create_window(config, size=size)
    driver = Driver(window, timeout_seconds)
    try:
        window.show()
        driver.press(TEXT_COLOUR_STABLE)
        for _ in range(len(config.notices) - 1):
            driver.press(TEXT_NEXT)
        driver.press(TEXT_START)
        questions = flows.QUESTIONS[config.flow]
        if config.flow == flows.FLOW_L_D5:
            for count in range(1, len(flows.L_D5_CUES) + 1):
                driver.wait(lambda count=count: len(window.answers.cues) >= count or window.phase != PHASE_RUN)
                if window.phase != PHASE_RUN:
                    break
                driver.answer(questions[0][0], questions[0][2][0])
        else:
            for question, _, offered in questions:
                if window.phase != PHASE_RUN:
                    break
                driver.answer(question, offered[0])
        driver.wait(lambda: window.phase in (PHASE_WATCH, PHASE_RESULT))
        if window.phase == PHASE_WATCH:
            if pause_watch:
                driver.press(TEXT_HEADSET_OFF)
                driver.press(TEXT_HEADSET_ON)
            driver.press(TEXT_UNCHANGED)
        driver.press(TEXT_CLOSE)
        return window.final
    finally:
        window.timer.stop()
        window.hide()
        window.deleteLater()
