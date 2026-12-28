"""The headset window for the displayed steps (work-order item L20, part 1): ``camera_hud --window``.

The wearer runs a displayed step alone in the headset, with the controller's
pointer on the Frame's desktop, as the camera runs were run through
``camera_guide``'s window. The window is a front end of ``camera_hud``, the
only command line that can reach real output: it adds no capability and
raises no bound. Its screens, one thing on each:

1. The starting state: what the wearer sees now, "Colour, stable" or
   "Something else"; the second ends there with nothing launched.
2. The notices: every notice the terminal path prints, in full, each on a
   page of its own, with only the keyboard wording replaced
   (``confirmation.window_notice``); the last page adds what will happen and
   the run's bounds, and an earlier page whose notice says the bounds are
   shown below (the helper's export notice, page 1 of a camera or paired
   flow) shows the same bounds line under it (the owner, 2026-12-03). A page
   whose text does not fit scrolls, and its Next or
   Start stays off until its end has been reached. Start can be pressed once
   the last page has been up a few seconds (counted down) and, with
   ``--hold-start``, once the Frame manager has released it. Pressing Start
   replaces the typed yes and nothing else: the worker then verifies and
   consumes the record, and only then launches anything, exactly as the
   terminal path does.
3. The run: the flow's instruction, the run's cue as text when it is
   announced (still recorded as a mark), the wearer's answers as buttons that
   name the place they are for, and Stop. Stop ends the run as Ctrl-C does:
   the display is taken down by the run's own end, the report says
   ``cancelled`` with reason ``stop_button``. A worker that does not end
   after Stop is sent SIGTERM, and one that still gives no report ends the
   window with ``window_worker_unresponsive``; a run that outlasts its bound
   and margins is stopped the same way.
   Step LIVE (work-order item L32) has only this: no cue, no place and no
   question, the run until Stop, a presence end or its bound, then the watch.
   Its window is the app's (``hud/app_window.py``): the same window and the
   same run, watch and end, with its own pages and look (``create_window``'s
   ``view``).
4. For the synthetic boxes, the four questions after the run.
5. The watch after the run (``--watch-seconds``, 10 or 30), counted down; a
   run that ended on a presence end (the headset came off, or the camera's
   frames stopped) or whose timeline asked for the removal waits for
   "Headset back on" before it counts, and "Taking the headset off" pauses it. "Something
   changed" can be pressed at any time (asked once more to confirm),
   "Passthrough unchanged" once the count is over.
6. The result in words, and Close.

Part 2 (the canary's picture, L-D2, and the alignment targets, B4) puts a
camera run without display beside the display under the same Start
(``Config.companion``, the camera half, which ``camera_hud`` makes from
``camera_guide``'s worker). Its export notice is a page of its own before the
display's, so Start comes on only once every page of both halves has been
read. Start starts the display half first, exactly as in part 1: its worker
verifies and consumes the record, and a refusal there leaves the record
unspent and the camera half unstarted. The camera half is started when the
bridge has presented the display's first update (the content-free signal),
so that no camera frame is taken before the panel first showed something
(frames in a scheduled pause or after an early display end are still taken)
and a display that never came up never opens the camera. During the run the
window shows the camera half's script as text (``camera.guide.Guide``: a
function of the script, the camera reader's ready time and the clock), and
once the camera run has ended one line saying so; nothing the camera run
detects is shown or saved before both runs have ended. Stop ends both, the display first. The
display half ending while the camera half runs ends the camera half; the
camera half failing or refusing ends the display half; the camera half
ending on its own bound leaves the display to its own. The pages after the
run wait for both reports. The camera half's report is saved to its own
file, with ``camera_guide``'s block, and the display report's window block
gains ``paired``: the camera report's digest, the start times, which half
ended both, and after the run the canary's counts or the alignment's
solution (``display_guide.paired_lines`` puts them on the result page).

Every run that got past Start ends with a report that holds the window's
block, whatever the worker did: its own report when it fits, else a named
status of the window's (``display_guide.WORKER_*``) with the worker's reason.

The run is in a second process of ``camera_hud`` (``--window-worker``), on
its main thread, launched with a token on an inherited descriptor
(``runtime.window_worker``). It calls ``camera_hud.prepare`` on the same
arguments and runs the same ``execute``. During the run it tells the window
two kinds of thing, both content-free: a cue's label from the closed
vocabulary, and once that the display has started (the synthetic boxes'
first frame the bridge presented, or a camera run's first frame the stage
took, whatever it held: never whether anything was detected). The report
reaches the window only after the run has ended. Nothing derived from what a
camera frame shows reaches the window while the run is active, and no image
is ever shown, saved or written.

A pointer interface that cannot be worked by accident, as ``camera_guide``'s:
no key starts, answers or stops anything; every button is dead for a guard
interval after it appears; the two consequential waits (before Start, before
Close) are counted down on the screen.
"""
import contextlib
from dataclasses import dataclass, field
import queue
import sys
import time

from ..camera import guide as guidance
from ..runtime.window_worker import MIN_UNIT, hold_released, unit_for
from . import display_guide as flows

TICK_MS = 50
GUARD_SECONDS = guidance.GUARD_MS / 1000
START_DWELL_SECONDS = 5.0
CLOSE_DWELL_SECONDS = 3.0
STOP_GRACE_SECONDS = 15.0  # After Stop, how long the worker has to report before SIGTERM; as long again after it.
RUN_MARGIN_SECONDS = 40.0  # Beyond the run's own seconds: the launch, the bridge's start, the helper's end, the joins.
MIN_SIZE = (640, 480)
PHASES = (PHASE_STATE, PHASE_NOTICE, PHASE_RUN, PHASE_PANEL, PHASE_QUESTIONS, PHASE_WATCH, PHASE_CONFIRM,
          PHASE_RESULT, PHASE_INTERRUPTED) = ("state", "notice", "run", "panel", "questions", "watch", "confirm",
                                              "result", "interrupted")
TEXT_COLOUR_STABLE, TEXT_SOMETHING_ELSE = "Colour, stable", "Something else"
TEXT_NEXT, TEXT_START, TEXT_CANCEL, TEXT_STOP, TEXT_CLOSE = "Next", "Start", "Cancel", "Stop", "Close"
TEXT_UNCHANGED, TEXT_CHANGED = "Passthrough unchanged", "Something changed"
TEXT_CONFIRM_CHANGED, TEXT_NOT_CHANGED = "Yes, it changed", "No, it did not"
TEXT_HEADSET_OFF, TEXT_HEADSET_ON = "Taking the headset off", "Headset back on"
TEXT_PANEL_GONE, TEXT_PANEL_SHOWN = "It is gone", "It is still there"
PANEL_QUESTION = "The run could not confirm that the panel was taken down. Is it gone from the headset?"
START_QUESTION = "What do you see in the headset right now?"
WATCH_QUESTION = "Look around. Is the view through the headset the same as before the run?"
CONFIRM_QUESTION = "You said the passthrough picture changed."
QUESTIONS_TITLE = "Before the watch: what did you see?"
TEXT_RUNNING = "The run is on."
TEXT_WAITING_FOR_DISPLAY = "Starting the display. The questions appear when the headset shows something"
TEXT_STOPPING = "Stopping. Please wait"
TEXT_PAUSED = "The watch is paused while the headset is off. Press Headset back on when it is on again"
# Said after a cued removal however the run then ended (the presence stop, Stop, its bound), so it agrees with the
# result page's words for each.
TEXT_AFTER_REMOVAL = "The run asked you to take the headset off. Put it back on, then press Headset back on"
# Said after a presence end no cue asked for (step LIVE has no cue; a timeline's run can end so before its removal):
# the cause is not known to be a removal, so the words name both and ask only for what is true either way.
TEXT_AFTER_PRESENCE_END = ("The camera stopped or the headset came off. If the headset is off, put it back on. Then "
                           "press Headset back on")
# The result page's words for a presence end (status ``presence_ended``): SteamVR's standby signal, or the helper's
# own end when camera frames stopped coming. True for both causes; it does not say the end was planned.
TEXT_PRESENCE_END = "The run ended: the camera stopped or the headset came off."
TEXT_SCROLL = "Scroll to the end of the notice to go on"
# A notice that says this of the run's bounds has them under it on its own page, not only on the last one (the owner's
# answer of 2026-12-03: "Yes, show them (Recommended)"). The line is the one the last page and the terminal show.
SHOWN_BELOW = "shown below"
HOLD_POLL_MS = guidance.HOLD_POLL_MS


@dataclass
class Config:
    """One window run. ``spec`` goes to the worker as its first line; ``unstarted`` and ``finish`` are the
    command's: the report of a run that never started, and ``finish(report, block, reason)``, which returns the
    final report with the window's block (the worker's report when it fits, else one with ``reason``)."""
    flow: str
    notices: tuple
    bounds: str
    spec: dict
    worker_command: list
    unstarted: object
    finish: object
    hold_start: object = None
    watch_seconds: float = flows.DEFAULT_WATCH_SECONDS
    run_seconds: float = 90.0
    plan_seconds: object = None  # The run's own bound in whole seconds, for a plan sentence that names it (LIVE).
    settle_scale: float = 1.0  # The answers' settle times are multiplied by this (the validation's shrunk timelines).
    guard_seconds: float = GUARD_SECONDS
    start_dwell_seconds: float = START_DWELL_SECONDS
    close_dwell_seconds: float = CLOSE_DWELL_SECONDS
    stop_grace_seconds: float = STOP_GRACE_SECONDS
    run_margin_seconds: float = RUN_MARGIN_SECONDS
    hold_timeout_seconds: float = guidance.HOLD_TIMEOUT_SECONDS
    worker_env: dict = field(default_factory=dict)
    # Part 2: the camera half run beside the display under the same Start (``camera_hud.CameraHalf``), or None.
    companion: object = None
    bounds_prefix: str = "Bounds: "  # The paired page's bounds line names its two runs itself ("Bounds of this run").
    # The app's window only (step LIVE, ``hud/app_window.py``); each may be None.
    read_headset: object = None  # One reading of the headset (``runtime.headset.read``).
    after: object = None  # Takes the final report as soon as it is made; False when it could not be saved.
    again: object = None  # ``again(reading, whole)``: why no further start can follow, by name; None when one can.
    ready: object = None  # ``ready(reading)``: why this run may not start now, by name; None when it may.
    run_number: object = None  # ``(this run, all runs)`` that the app window may make.
    run_guard: object = None  # What the app from its icon watches itself (``runtime.run_guard.RunGuard``).
    one_colour: bool = False  # Every box is cyan, sure of its name or not: ``--one-colour``, or each result drawn once.


def result_text(report):
    """The run's end in plain words, from the finished report only; it judges nothing. "The display was taken
    down" is said only when the report's cleanup confirms it."""
    status, reason = report.get("status"), report.get("reason")
    down = (" The display was taken down." if flows.cleanup_confirmed(report)
            else " The run could not confirm that the display was taken down. Tell the Frame manager.")
    if status == "completed":
        return "The run ended on its bound." + down
    if flows.planned_removal(report):
        return TEXT_PRESENCE_END + down
    if status == "cancelled" and reason == "stop_button":
        return "The run was stopped with Stop." + down
    if status == "cancelled":
        return "The run was interrupted." + down
    if status == "refused":
        return f"The run was refused before anything was launched ({reason}). Tell the Frame manager."
    if reason in (guidance.DECLINED, guidance.STARTING_STATE_NOT_STABLE, guidance.HOLD_NOT_RELEASED):
        return f"Not started ({reason}). Nothing was launched. Tell the Frame manager."
    return f"The run ended: {status}, {reason}. Tell the Frame manager."


def create_window(config, *, worker_factory=None, clock=time.monotonic_ns, size=None, view=None):
    """The window for ``config``. ``worker_factory(spec, on_event)`` makes the run's process handle.

    ``view(Window, PointerButton)``, when given, returns the class to build in place of ``Window``: a
    subclass with its own pages (``arrange``, ``style_sheet``, ``show_phase``, ``show_running``,
    ``show_stopping``, ``new_button``, the ``text_`` words). What a run is, how it is stopped, watched and reported
    stays here, in one copy, whatever the window looks like.
    """
    from PySide6 import QtCore, QtWidgets
    flows.plan(config.flow, config.plan_seconds)  # A plan that cannot be worded is refused here, not on a page.
    from ..runtime.window_worker import RunWorker
    from ..camera.marks import VOCABULARY
    Qt = QtCore.Qt
    if worker_factory is None:
        def worker_factory(spec, on_event):
            return RunWorker(spec, on_event, command=config.worker_command, env=config.worker_env,
                             name="camera-hud-window-worker", fd_flag="--window-worker-fd",
                             labelled_events={"cue": VOCABULARY, "display": flows.DISPLAY_LABELS},
                             new_session=True)

    class Label(QtWidgets.QLabel):
        """A label that asks for a new layout when its font changes (a style sheet, a larger text setting)."""

        def changeEvent(self, event):
            super().changeEvent(event)
            if event.type() == QtCore.QEvent.Type.FontChange and self.window() is not None:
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

    class Window(QtWidgets.QWidget):
        text_counting, text_paused = "Keep looking around until the count reaches zero.", TEXT_PAUSED
        waiting_count = True  # The watch's seconds are shown while it waits for the headset.

        def __init__(self):
            super().__init__()
            self.config, self.clock = config, clock  # For a view, which is defined elsewhere.
            self.setWindowTitle(f"SightCircuit display step {flows.STEP_OF[config.flow]}")
            self.setMinimumSize(*MIN_SIZE)
            self.phase, self.final, self.worker, self.report, self.report_seen = PHASE_STATE, None, None, None, False
            self.events = queue.Queue()
            self.answers = flows.Answers(config.flow)
            self.starting_state = self.started_ns = self.stop_ns = self.ended_by = self.terminated_ns = None
            self.notice_index, self.notices_shown, self.notice_read, self.notice_scrolled = 0, [], False, False
            self.opened_ns = self.page_ns = clock()
            self.hold_released_ns, self.hold_timed_out, self.hold_checked_ns = None, False, None
            self.watch_started_ns = self.watch_state = self.watch_answer = self.watch_confirmed = None
            self.watch_started_after, self.pauses = None, []
            self.watch_ended_ns = None  # When the watch's count stopped (its answer, or the window's end).
            self.close_requested = self.signal_number = None
            self.signal_count = 0
            self.place, self.place_ns = None, None  # The camera flows' place the buttons are offered for.
            self.first_presented_ns = self.panel_gone = self.end_reason = None
            self.late_events, self.place_prompt = 0, ""
            self.leave = False  # After a signal: leave as soon as the report is final, without waiting for Close.
            self.signals_seen = 0
            self.camera = config.companion  # The camera half (part 2), or None.
            self.ended_pair = None  # Which half ended both (``display_guide.ENDED_PAIR``).
            self.paired = None  # The paired block, made once at the end.
            left_top = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
            self.title = label("", "title")
            self.notice_label = label("", "small", align=left_top)
            self.notice_area = QtWidgets.QScrollArea()
            self.notice_area.setWidgetResizable(True)
            self.notice_area.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
            self.notice_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.notice_area.setWidget(self.notice_label)
            self.notice_area.setSizePolicy(QtWidgets.QSizePolicy.Policy.Preferred,
                                           QtWidgets.QSizePolicy.Policy.Expanding)
            self.body = label("", "body")
            self.big = label("", "big")
            self.count = label("", "count")
            self.line = label("", "body")
            # The answers: one row per question of the flow, and for a camera flow one row for the place shown.
            self.questions = QtWidgets.QWidget()
            grid = QtWidgets.QGridLayout(self.questions)
            self.rows, self.answer_buttons = {}, {}
            rows = tuple((name, words, offered) for name, words, offered, _ in flows.FLOW_QUESTIONS[config.flow])
            if config.flow not in (flows.FLOW_BOXES, flows.FLOW_LIVE):
                rows += ((flows.PLACE_QUESTION, "", flows.PLACEMENTS),)
            for row, (question, words, offered) in enumerate(rows):
                prompt = label(words, "body", align=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                grid.addWidget(prompt, row, 0)
                widgets = []
                for column, answer in enumerate(offered, 1):
                    widget = button(flows.ANSWER_TEXT[answer])
                    widget.setCheckable(True)
                    widget.clicked.connect(lambda _=False, q=question, a=answer: self.press_answer(q, a))
                    grid.addWidget(widget, row, column)
                    self.answer_buttons[(question, answer)] = widget
                    widgets.append(widget)
                self.rows[question] = (prompt, widgets)
            self.buttons = {text: self.new_button(text) for text in (
                TEXT_COLOUR_STABLE, TEXT_SOMETHING_ELSE, TEXT_CANCEL, TEXT_NEXT, TEXT_START, TEXT_STOP,
                TEXT_HEADSET_OFF, TEXT_HEADSET_ON, TEXT_PANEL_SHOWN, TEXT_PANEL_GONE, TEXT_CHANGED,
                TEXT_UNCHANGED, TEXT_CONFIRM_CHANGED, TEXT_NOT_CHANGED, TEXT_CLOSE)}
            self.arrange()
            self.resize(*(size or (1280, 800)))
            self.timer = QtCore.QTimer(self)
            self.timer.timeout.connect(self.tick)
            self.timer.start(TICK_MS)
            self.show_phase(PHASE_STATE)

        # ---- layout and the type's size --------------------------------------------------------------------------
        def new_button(self, text):
            """One of the window's bottom buttons, dead until its page offers it."""
            widget = button(text)
            widget.clicked.connect(lambda _=False, t=text: self.pressed(t))
            return widget

        def arrange(self):
            """Put the window's widgets in their places: the page above, the buttons in one row at the bottom."""
            content = QtWidgets.QVBoxLayout(self)
            for widget in (self.title, self.notice_area, self.body, self.big, self.count):
                content.addWidget(widget)
            content.setStretchFactor(self.notice_area, 100)  # The notice takes the page's room before the stretch.
            content.addWidget(self.questions)
            content.addStretch(1)
            content.addWidget(self.line)
            row = QtWidgets.QHBoxLayout()
            # The row joins the window's layout before its buttons join the row, so that each button is given its
            # parent, and with it its owner, as it is added. Added to a row that had no window yet, the buttons
            # stayed owned by Python while Qt owned them too, and at the interpreter's exit one could be destroyed
            # twice: a segmentation fault after the run, seen with the LIVE flow (item L32), the first with no
            # answer row. ``tests/test_display_window.py`` checks the ownership for every flow.
            content.addLayout(row)
            for widget in self.buttons.values():
                row.addWidget(widget)

        def resizeEvent(self, event):
            self.setStyleSheet(self.style_sheet(unit_for(self.width(), self.height())))
            super().resizeEvent(event)

        def style_sheet(self, unit):
            """The window's style for a body text of ``unit`` pixels."""
            return (
                f"QWidget {{ background: #10151b; color: #f4f6f8; font-size: {unit}px; }}"
                f"QLabel#title {{ font-size: {int(unit * 1.4)}px; font-weight: bold; }}"
                f"QLabel#big {{ font-size: {int(unit * 1.4)}px; font-weight: bold; color: #ffd23f; }}"
                f"QLabel#count {{ font-size: {unit * 3}px; font-weight: bold; color: #ffd23f; }}"
                f"QLabel#small {{ font-size: {max(MIN_UNIT, int(unit * 0.8))}px; }}"
                f"QPushButton {{ font-size: {int(unit * 1.1)}px; font-weight: bold; border-radius: {unit // 2}px; "
                f"padding: {unit // 3}px {unit // 2}px; background: #2c3e50; }}"
                f"QPushButton:checked {{ background: #ffd23f; color: #10151b; }}"
                f"QPushButton:disabled {{ color: #5b6b7c; }}")

        def fit_texts(self):
            """A status text takes room only while it says something."""
            for widget in (self.body, self.big, self.count, self.line):
                shown = bool(widget.text())
                if widget.isVisibleTo(self) != shown:
                    widget.setVisible(shown)

        def offer(self, *texts):
            """Show exactly these buttons, dead for the guard interval from now."""
            for text, widget in self.buttons.items():
                widget.setVisible(text in texts)
                widget.setEnabled(False)
            self.page_ns = clock()

        def show_rows(self, names):
            """Show the answer rows named, and only those."""
            self.questions.setVisible(bool(names))
            for question, (prompt, widgets) in self.rows.items():
                for widget in (prompt, *widgets):
                    widget.setVisible(question in names)
                    if isinstance(widget, QtWidgets.QPushButton):
                        widget.setEnabled(False)

        def show_phase(self, phase):
            self.phase = phase
            self.notice_area.setVisible(phase == PHASE_NOTICE)
            self.show_rows(())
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
                self.body.setText(TEXT_WAITING_FOR_DISPLAY)
                self.offer(TEXT_STOP)
            elif phase == PHASE_PANEL:
                self.title.setText(PANEL_QUESTION)
                self.offer(TEXT_PANEL_SHOWN, TEXT_PANEL_GONE)
            elif phase == PHASE_QUESTIONS:
                self.title.setText(QUESTIONS_TITLE)
                self.show_rows(tuple(name for name, _, _, _ in self.answers.questions()))
                self.offer(TEXT_NEXT)
            elif phase == PHASE_WATCH:
                self.title.setText(WATCH_QUESTION)
                if self.watch_started_ns is None and self.watch_started_after == "headset_back_on":
                    self.body.setText(TEXT_AFTER_REMOVAL if flows.removal_cued(self.answers)
                                      else TEXT_AFTER_PRESENCE_END)
                    self.offer(TEXT_HEADSET_ON, TEXT_CHANGED)
                elif self.pauses and self.pauses[-1][1] is None:  # Back from the question with the headset off.
                    self.offer(TEXT_HEADSET_ON, TEXT_CHANGED)
                else:
                    if self.watch_started_ns is None:  # A count once begun runs on; coming back does not restart it.
                        self.watch_started_ns = clock()
                    self.offer(TEXT_HEADSET_OFF, TEXT_CHANGED)
            elif phase == PHASE_INTERRUPTED:
                self.title.setText(self.camera.WAIT_TEXT)  # camera_guide's own words.
                self.offer()
            elif phase == PHASE_CONFIRM:
                self.title.setText(CONFIRM_QUESTION)
                self.body.setText("Is that right?")
                self.offer(TEXT_NOT_CHANGED, TEXT_CONFIRM_CHANGED)
            elif phase == PHASE_RESULT:
                self.title.setText("Result")
                paired = (self.final.get("window") or {}).get("paired") if isinstance(self.final, dict) else None
                self.body.setText("\n".join([result_text(self.final), *flows.paired_lines(
                    paired, None if self.camera is None else self.camera.solution)]))
                self.offer(TEXT_CLOSE)
            self.fit_texts()
            self.layout().invalidate()

        def show_notice(self):
            last = self.notice_index == len(config.notices) - 1
            self.title.setText(f"Notice {self.notice_index + 1} of {len(config.notices)}")
            text = config.notices[self.notice_index]
            if last:
                text += "\n\n" + " ".join(flows.plan(config.flow, config.plan_seconds)) + "\n\n" + config.bounds_prefix + config.bounds
            elif SHOWN_BELOW in text:
                text += "\n\n" + config.bounds_prefix + config.bounds
            self.notice_label.setText(text)
            self.notice_area.verticalScrollBar().setValue(0)
            self.notice_read = self.notice_scrolled = False
            self.notices_shown.append(self.notice_index + 1)
            self.offer(TEXT_CANCEL, TEXT_START if last else TEXT_NEXT)
            self.layout().invalidate()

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
            if self.signal_number is not None and self.signals_seen < self.signal_count:
                self.signals_seen = self.signal_count
                if self.final is not None:  # On the Result page: the report is final; leave without Close.
                    self.leave = True
                else:
                    self.end_early(flows.ENDED_SIGNAL)
            if self.close_requested and self.final is None:
                self.close_requested = False  # Taken up once; the pages after a run may still ask the wearer.
                self.end_early(flows.ENDED_CLOSED)
            if self.phase == PHASE_RUN and self.final is None:
                self.tick_run(now)
            if self.phase == PHASE_INTERRUPTED and self.final is None and not self.camera.waiting_for_helper(now):
                self.pages_after_run()
            live = (now - self.page_ns) / 1e9 >= self.guard_seconds()
            if self.phase == PHASE_NOTICE:
                self.tick_notice(now, live)
            elif self.phase == PHASE_WATCH:
                self.tick_watch(now, live)
            elif self.phase == PHASE_RESULT:
                self.tick_result(config.close_dwell_seconds - (now - self.page_ns) / 1e9)
            else:
                for widget in self.buttons.values():
                    if widget.isVisible() and not (self.phase == PHASE_RUN and self.stop_ns is not None):
                        widget.setEnabled(live)
                if self.phase == PHASE_QUESTIONS:
                    for (question, _), widget in self.answer_buttons.items():
                        widget.setEnabled(live and widget.isVisible())

        def guard_seconds(self):
            """How long the buttons of the page shown stay dead after they appeared."""
            return config.guard_seconds

        def tick_result(self, left):
            """The last page: ``left`` seconds until it can be left."""
            self.line.setText(f"Close in {max(0, left):.0f} s" if left > 0 else "")
            self.buttons[TEXT_CLOSE].setEnabled(left <= 0)

        def tick_notice(self, now, live):
            bar = self.notice_area.verticalScrollBar()
            # Read: its whole text is on the page now, or it was scrolled to its end once (kept, so that a layout
            # change cannot take a reached end back; a page that only seemed whole before its layout is not kept).
            self.notice_scrolled = self.notice_scrolled or (bar.maximum() > 0 and bar.value() >= bar.maximum())
            self.notice_read = self.notice_scrolled or bar.maximum() == 0
            last = self.notice_index == len(config.notices) - 1
            self.buttons[TEXT_CANCEL].setEnabled(live)
            if not last:
                self.buttons[TEXT_NEXT].setEnabled(live and self.notice_read)
                self.line.setText("" if self.notice_read else TEXT_SCROLL)
                return
            held = config.hold_start is not None
            if held and self.hold_released_ns is None:
                if self.hold_checked_ns is None or (now - self.hold_checked_ns) / 1e6 >= HOLD_POLL_MS:
                    self.hold_checked_ns = now
                    if hold_released(config.hold_start):
                        self.hold_released_ns = now
                if self.hold_released_ns is None and (now - self.opened_ns) / 1e9 >= config.hold_timeout_seconds:
                    self.hold_timed_out = True
                    self.finish_unstarted(guidance.HOLD_NOT_RELEASED, flows.ENDED_HOLD_TIMEOUT)
                    return
            left = config.start_dwell_seconds - (now - self.page_ns) / 1e9
            if held and self.hold_released_ns is not None:
                left = max(left, config.guard_seconds - (now - self.hold_released_ns) / 1e9)
            ready = left <= 0 and (not held or self.hold_released_ns is not None) and self.notice_read
            line = guidance.start_line(max(0, left), held=held, released=self.hold_released_ns is not None)
            waits = not self.notice_read or (held and self.hold_released_ns is None)
            self.show_start(line if self.notice_read else f"{TEXT_SCROLL}. {line}", ready, None if waits else left)

        def show_start(self, line, ready, left):
            """The last notice page's line about Start, whether Start can be pressed, and the seconds until then, or
            None while it waits for something else than time."""
            self.line.setText(line)
            self.buttons[TEXT_START].setEnabled(ready)

        def tick_run(self, now):
            """The run's deadlines, and the answers' buttons for the place shown."""
            if self.camera is not None:
                if self.camera.tick(now):  # Its worker gave no report after its stop and SIGTERM: given up on.
                    self.camera_ended()
                    return
                if self.camera.done and self.camera.started:
                    text = flows.CAMERA_DONE_TEXT[config.flow]  # The camera run has ended; the display runs on.
                else:
                    text = self.camera.instruction(now) if self.camera.started else ""
                if text and self.big.text() != text:
                    self.big.setText(text)
                if self.report_seen:  # The display has ended; the camera half's end is waited for.
                    return
            if self.stop_ns is None and (now - self.started_ns) / 1e9 > config.run_seconds + config.run_margin_seconds:
                self.ended_by = flows.ENDED_UNRESPONSIVE
                self.request_stop(now)
            if self.stop_ns is not None and not self.report_seen:
                waited = (now - self.stop_ns) / 1e9
                if waited > config.stop_grace_seconds and self.terminated_ns is None:
                    self.terminated_ns = now
                    self.worker.terminate()
                elif self.terminated_ns is not None and (now - self.terminated_ns) / 1e9 > config.stop_grace_seconds:
                    # SIGTERM was not enough: the worker alone is killed and reaped, its bridge given time to
                    # retire on its own death signal (``RunWorker.kill``), and the wearer is asked about the panel
                    # and watches, as after any run that may have shown something.
                    self.ended_by, self.end_reason = flows.ENDED_UNRESPONSIVE, flows.WORKER_UNRESPONSIVE
                    self.worker.kill()
                    if self.camera is not None:
                        self.camera.give_up()
                    self.report_seen, self.report = True, None
                    self.place = None
                    self.watch_started_after = ("headset_back_on" if flows.planned_removal(None, self.answers)
                                                else "run_end")
                    self.show_phase(PHASE_PANEL)
                    return
            if self.first_presented_ns is None:  # Nothing shown yet: nothing is asked yet.
                return
            if self.place is not None and self.place_ns is not None:  # The buttons say whether they are live yet.
                since = max(self.place_ns, self.first_presented_ns)
                live = (now - since) / 1e6 >= self.answers.settle_ms(self.place) * config.settle_scale
                prompt = self.rows[flows.PLACE_QUESTION][0]
                text = self.place_prompt + ("" if live else " (the buttons come on in a moment)")
                if prompt.text() != text:
                    prompt.setText(text)
            if config.flow == flows.FLOW_BOXES:
                live = (now - self.first_presented_ns) / 1e9 >= config.guard_seconds and self.stop_ns is None
                for (question, _), widget in self.answer_buttons.items():
                    widget.setEnabled(live and widget.isVisible())
                return
            if flows.PLACE_QUESTION not in self.rows:  # Step LIVE: nothing is asked during the run.
                return
            place = self.place
            since = None if place is None else max(self.place_ns, self.first_presented_ns)
            settled = place is not None and (now - since) / 1e6 >= self.answers.settle_ms(place) * config.settle_scale
            for widget in self.rows[flows.PLACE_QUESTION][1]:
                widget.setEnabled(settled and self.stop_ns is None)

        def watch_left(self, now):
            return config.watch_seconds - self.watch_counted(now)

        def watch_counted(self, now):
            """The seconds the watch has counted: from its start, less its pauses, to its end or ``now``."""
            if self.watch_started_ns is None:
                return 0.0
            end = self.watch_ended_ns or now
            paused = sum(((on or end) - off) for off, on in self.pauses)
            return max(0.0, (end - self.watch_started_ns - paused) / 1e9)

        def tick_watch(self, now, live):
            self.buttons[TEXT_CHANGED].setEnabled(live)
            if self.watch_started_ns is None:  # After a planned removal: the count waits for the headset.
                self.count.setText(f"{config.watch_seconds:.0f}" if self.waiting_count else "")
                self.buttons[TEXT_HEADSET_ON].setEnabled(live)
                return
            off = bool(self.pauses) and self.pauses[-1][1] is None
            left = self.watch_left(now)
            if off:
                self.body.setText(self.text_paused)
                self.count.setText(f"{max(0, left):.0f}")
                self.buttons[TEXT_HEADSET_ON].setEnabled(live)
                return
            if left > 0:
                self.body.setText(self.text_counting)
                self.count.setText(f"{left:.0f}")
                self.buttons[TEXT_HEADSET_OFF].setEnabled(live)
                return
            if not self.buttons[TEXT_UNCHANGED].isVisible():
                self.count.setText("")
                self.body.setText("")
                self.offer(TEXT_CHANGED, TEXT_UNCHANGED)
                return
            self.buttons[TEXT_UNCHANGED].setEnabled(live)

        # ---- presses -----------------------------------------------------------------------------------------------
        def pressed(self, text):
            now = clock()
            if not self.buttons[text].isEnabled() or (self.final is not None and text != TEXT_CLOSE):
                return
            if text == TEXT_COLOUR_STABLE:
                self.starting_state = guidance.START_COLOUR_STABLE
                self.show_phase(PHASE_NOTICE)
            elif text == TEXT_SOMETHING_ELSE:
                self.starting_state = guidance.START_SOMETHING_ELSE
                self.finish_unstarted(guidance.STARTING_STATE_NOT_STABLE, flows.ENDED_NOT_STARTED)
            elif text == TEXT_NEXT and self.phase == PHASE_NOTICE:
                self.notice_index += 1
                self.show_notice()
            elif text == TEXT_NEXT and self.phase == PHASE_QUESTIONS:
                self.show_phase(PHASE_WATCH)
            elif text == TEXT_CANCEL:
                self.finish_unstarted(guidance.DECLINED, flows.ENDED_CANCEL)
            elif text == TEXT_START:
                self.start_run(now)
            elif text in (TEXT_PANEL_GONE, TEXT_PANEL_SHOWN):
                self.panel_gone = flows.YES if text == TEXT_PANEL_GONE else flows.NO
                self.after_run()
            elif text == TEXT_STOP:
                self.request_stop(now)
            elif text == TEXT_HEADSET_OFF:
                self.pauses.append([now, None])
                self.offer(TEXT_HEADSET_ON, TEXT_CHANGED)
            elif text == TEXT_HEADSET_ON:
                if self.watch_started_ns is None:
                    self.watch_started_ns = now
                    self.body.setText("")
                else:
                    self.pauses[-1][1] = now
                self.offer(TEXT_HEADSET_OFF, TEXT_CHANGED)
            elif text == TEXT_UNCHANGED:
                if self.watch_left(now) > 0:  # Only once the count is over (the button is not offered before).
                    return
                self.watch_ended_ns = now
                self.watch_state, self.watch_answer = guidance.WATCH_HELD, guidance.PASSTHROUGH_UNCHANGED
                self.finish_run()
            elif text == TEXT_CHANGED:
                self.show_phase(PHASE_CONFIRM)
            elif text == TEXT_NOT_CHANGED and (self.watch_started_ns is None or self.watch_left(now) > 0):
                self.show_phase(PHASE_WATCH)  # Not changed after all: back to the count, which ran on meanwhile.
            elif text in (TEXT_CONFIRM_CHANGED, TEXT_NOT_CHANGED):
                self.watch_ended_ns = now
                self.watch_state = guidance.WATCH_HELD
                self.watch_answer = (guidance.PASSTHROUGH_CHANGED if text == TEXT_CONFIRM_CHANGED
                                     else guidance.PASSTHROUGH_UNCHANGED)
                self.watch_confirmed = text == TEXT_CONFIRM_CHANGED
                self.finish_run()
            elif text == TEXT_CLOSE:
                self.hide()

        def start_run(self, now):
            """Launch the run: what Start does, here or on the app's launch screen."""
            self.started_ns = now
            self.show_phase(PHASE_RUN)
            try:
                self.worker = worker_factory(config.spec, self.events.put)
                self.worker.start()
            except (OSError, ValueError, RuntimeError):  # Nothing was launched: a named end, the report kept.
                self.worker, self.ended_by = None, flows.ENDED_RUN
                self.report_seen, self.watch_state = True, guidance.WATCH_NOT_STARTED
                self.finish_run(reason=flows.WORKER_NOT_LAUNCHED)

        def press_answer(self, question, answer):
            widget = self.answer_buttons[(question, answer)]
            allowed = widget.isEnabled() and (
                (self.phase == PHASE_RUN and self.stop_ns is None and self.final is None)
                or self.phase == PHASE_QUESTIONS)
            if not allowed:
                widget.setChecked(False)
                return
            place = None if question != flows.PLACE_QUESTION else self.place["index"]
            self.answers.press(question, answer, clock(), place)
            for (other_question, other), other_widget in self.answer_buttons.items():
                if other_question == question:
                    other_widget.setChecked(other == answer)

        def request_stop(self, now):
            if self.stop_ns is None and self.worker is not None and not self.report_seen:
                self.stop_ns = now
                self.ended_by = self.ended_by or flows.ENDED_STOP
                self.show_stopping()
                for widget in (*self.answer_buttons.values(), self.buttons[TEXT_STOP]):
                    widget.setEnabled(False)
                self.worker.stop()  # The display first: its panel comes down without waiting for the camera.
                if self.camera is not None:
                    self.ended_pair = self.ended_pair or flows.PAIR_ENDED_BY_WINDOW
                    self.camera.stop(now)

        def show_running(self):
            """The display is up (the run's first frame), and the run is not stopping."""
            self.body.setText(TEXT_RUNNING)

        def show_stopping(self):
            """The run is being stopped, by whatever stops it; the page keeps saying so until the run has ended."""
            self.body.setText(TEXT_STOPPING)

        def end_early(self, ended_by):
            if ended_by == flows.ENDED_SIGNAL:
                self.leave = True  # The report is written as soon as it is final; Close is not waited for.
            if self.phase in (PHASE_RUN, PHASE_INTERRUPTED) and self.camera is not None and self.report_seen \
                    and not self.camera.done:
                # The display has ended and the camera half's end is awaited: it is stopped, then the report.
                self.ended_by = ended_by
                self.camera.stop(clock())
                return
            if self.phase == PHASE_RUN and self.worker is not None and not self.report_seen:
                if self.stop_ns is None:
                    self.ended_by = ended_by
                    self.request_stop(clock())
                elif ended_by == flows.ENDED_SIGNAL:
                    # A signal outranks any stop in progress (Stop, the camera half's end, a closed window): the
                    # report is written as soon as the run's report is in, and its reason is the signal's.
                    self.ended_by = ended_by
                    if self.signals_seen > 1 and self.terminated_ns is None:
                        self.terminated_ns = clock()  # A second signal: the worker is ended now.
                        self.worker.terminate()
            elif self.started_ns is None:
                self.finish_unstarted(guidance.DECLINED if ended_by != flows.ENDED_SIGNAL else "signal", ended_by)
            elif self.report_seen:  # After the run: the watch is left unanswered, the report is saved.
                if self.phase == PHASE_INTERRUPTED:
                    self.leave = True  # Waiting out the helper's bound: the report is written now.
                if ended_by == flows.ENDED_CLOSED:
                    self.leave = True  # Closed on a page after the run: the report is written now, no second Close.
                if self.watch_state is None:
                    self.watch_state = (flows.WATCH_NOT_FINISHED if self.phase in (PHASE_WATCH, PHASE_CONFIRM)
                                        else flows.WATCH_SKIPPED)
                self.finish_run(ended_by)

        # ---- the worker ----------------------------------------------------------------------------------------------
        def on_event(self, event):
            if event[0] == "camera":
                self.on_camera_event(event[1])
                return
            if self.report_seen and event == ("report", None):
                return  # The reader's own end of stream after the run's end: not an event of the worker's.
            if self.report_seen and event[0] in ("display", "cue", "report"):
                self.late_events += 1  # After the run's end (an unresponsive worker's): recorded, no page changes.
                return
            if event[0] == "display":
                if self.first_presented_ns is None and self.phase == PHASE_RUN:
                    self.first_presented_ns = event[2]
                    if self.stop_ns is None:  # After Stop the screen keeps saying that it is stopping.
                        self.show_running()
                    if self.camera is not None and self.stop_ns is None and not self.camera.started:
                        # The display is up: the camera half starts now, its events tagged for this queue.
                        self.camera.start(lambda inner: self.events.put(("camera", inner)), clock())
                    if self.stop_ns is None:
                        during = tuple(name for name, _, _, asked in flows.FLOW_QUESTIONS[config.flow] if asked)
                        self.show_rows(during + ((flows.PLACE_QUESTION,) if self.place is not None else ()))
                return
            if event[0] == "cue":
                if config.flow not in flows.TIMELINES:  # Only a flow with a timeline has cues (the command gives
                    return  # the others none): one that arrives all the same is not shown and not recorded.
                _, label_, at = event
                place = self.answers.cue(label_, at)
                self.big.setText(self.answers.words(place))
                prompt, widgets = self.rows.get(flows.PLACE_QUESTION, (None, ()))
                for widget in widgets:
                    widget.setChecked(False)  # A new place: its own answer, nothing carried over.
                    widget.setEnabled(False)
                if place["asks"] and prompt is not None and self.phase == PHASE_RUN and self.stop_ns is None:
                    self.place, self.place_ns = place, clock()
                    self.place_prompt = (f"Place {place['index']}, {flows.PLACE_WORDS.get(label_, label_)}: "
                                         "where is the box?")
                    prompt.setText(self.place_prompt)
                    # Before the first frame the place's question waits, and the run screen says so.
                    self.show_rows((flows.PLACE_QUESTION,) if self.first_presented_ns is not None else ())
                else:
                    self.place = None
                    self.show_rows(())
                return
            if event[0] == "report":
                self.report_seen = True
                self.report = event[1] if isinstance(event[1], dict) else None
                if self.worker is not None:
                    self.worker.close()
                self.ended_by = self.ended_by or flows.ENDED_RUN
                self.place = None
                for widget in (*self.answer_buttons.values(), self.buttons[TEXT_STOP]):
                    widget.setEnabled(False)
                if self.camera is not None:
                    if not self.camera.started:  # The display ended before it came up: no camera was started.
                        self.ended_pair = self.ended_pair or flows.PAIR_CAMERA_NOT_STARTED
                        self.camera.not_started()
                    elif not self.camera.done:  # The display ended first: the camera half is ended too.
                        self.ended_pair = self.ended_pair or flows.PAIR_ENDED_BY_DISPLAY
                        self.camera.stop(clock())
                        self.show_stopping()
                        return  # The pages after the run wait for the camera half's report.
                self.after_reports()

        def on_camera_event(self, inner):
            """The camera half's events: its reader is ready, or its report (or its end without one)."""
            if self.camera is None or self.camera.done:
                return
            if self.camera.on_event(inner, clock()):
                self.camera_ended()

        def camera_ended(self):
            """The camera half has ended: a failure or refusal ends the display too; both in, the pages after."""
            if not self.report_seen:
                if not self.camera.ended_well() and self.stop_ns is None:
                    # The camera half failed or refused: the display half is ended too.
                    self.ended_pair = self.ended_pair or flows.PAIR_ENDED_BY_CAMERA
                    self.ended_by = flows.ENDED_CAMERA
                    self.request_stop(clock())
                return  # The display runs on (to its own end) or is stopping; its report comes next.
            self.after_reports()

        def after_reports(self):
            """Both halves have reported (or the only half): the pages after the run, or the report at once. A camera
            half whose helper is not proven ended holds the pages and the watch until its own bound has certainly
            passed, as ``camera_guide``'s window does. Only an end that writes the report now is exempt: a signal, or
            a closed window whose display cleanup is confirmed (a close with an unconfirmed cleanup still asks about
            the panel and watches, so it waits too)."""
            closing_now = (self.ended_by == flows.ENDED_CLOSED and self.report is not None
                           and flows.cleanup_confirmed(self.report))
            if (self.camera is not None and self.camera.waiting_for_helper(clock())
                    and self.ended_by != flows.ENDED_SIGNAL and not closing_now):
                self.show_phase(PHASE_INTERRUPTED)
                return
            self.pages_after_run()

        def pages_after_run(self):
            closed_clean = (self.ended_by == flows.ENDED_CLOSED and self.report is not None
                            and flows.cleanup_confirmed(self.report))
            if closed_clean:
                self.leave = True  # Closed: the report is written now, without a second Close.
            if self.ended_by == flows.ENDED_SIGNAL or closed_clean:
                # A signal: the report now, no watch, no Close. A closed window whose run confirms the panel
                # was taken down: the report now. (An unconfirmed cleanup still asks and watches, below.)
                self.watch_state = (flows.WATCH_SKIPPED if flows.display_possible(self.report)
                                    else guidance.WATCH_NOT_STARTED)
                self.finish_run(reason=None if self.report is not None else flows.WORKER_NO_REPORT)
            elif not flows.display_possible(self.report):
                self.watch_state = guidance.WATCH_NOT_STARTED
                self.finish_run()
            else:
                self.watch_started_after = ("headset_back_on" if flows.planned_removal(self.report, self.answers)
                                            else "run_end")
                if self.report is None or not flows.cleanup_confirmed(self.report):
                    self.show_phase(PHASE_PANEL)  # The panel may still be showing: ask, then the watch.
                else:
                    self.after_run()

        def after_run(self):
            """The pages after a run that may have shown something: the flow's questions, then the watch."""
            asked_after = any(not asked for _, _, _, asked in self.answers.questions())
            self.show_phase(PHASE_QUESTIONS if asked_after or config.flow == flows.FLOW_BOXES else PHASE_WATCH)

        # ---- the end -------------------------------------------------------------------------------------------------
        def hold_block(self):
            if config.hold_start is None:
                return None
            return guidance.hold_block(released_ns=self.hold_released_ns, started_ns=self.started_ns,
                                       timed_out=self.hold_timed_out, timeout_seconds=config.hold_timeout_seconds)

        def block(self, ended_by):
            if self.watch_started_ns is not None and self.watch_ended_ns is None:
                self.watch_ended_ns = clock()  # The window ends during the watch: the count stops here.
            watch = flows.watch_block(config.watch_seconds, state=self.watch_state or guidance.WATCH_NOT_STARTED,
                                      answer=self.watch_answer, confirmed=self.watch_confirmed,
                                      started_after=self.watch_started_after,
                                      pauses=[tuple(pause) for pause in self.pauses],
                                      counted=None if self.watch_started_ns is None
                                      else round(self.watch_counted(clock()), 3))
            if self.camera is not None and self.paired is None:
                self.paired = self.camera.finish(self.report, watch=watch, starting_state=self.starting_state,
                                                 ended_by=ended_by, ended_pair=self.ended_pair or (
                                                     flows.PAIR_ENDED_TOGETHER if self.camera.started
                                                     else flows.PAIR_CAMERA_NOT_STARTED),
                                                 started_ns=self.started_ns)
            return flows.window_block(config.flow, self.answers, starting_state=self.starting_state,
                                      notices_shown=self.notices_shown, started_ns=self.started_ns,
                                      ended_by=ended_by, start_hold=self.hold_block(), watch=watch,
                                      first_presented_ns=self.first_presented_ns, panel_gone=self.panel_gone,
                                      late_events=self.late_events, paired=self.paired)

        def finish_unstarted(self, reason, ended_by):
            report = config.unstarted(reason)
            if ended_by == flows.ENDED_SIGNAL and self.signal_number is not None and isinstance(report, dict):
                # As the terminal path reports a signal at its confirmation: cancelled, 128 + the signal, the record
                # not spent. Nothing was launched from the window; before it opened, a camera window whose record would
                # be granted had the pinned helper's --describe run once, offline (and for a camera run's window the
                # pinned presence watcher's too), and its record read and checked.
                report = dict(report, status="cancelled")
                if isinstance(report.get("command"), dict):
                    report["command"] = dict(report["command"], exit_code=128 + int(self.signal_number))
            self.final = config.finish(report, self.block(ended_by), None)
            self.show_phase(PHASE_RESULT)

        def finish_run(self, ended_by=None, reason=None):
            ended_by = ended_by or self.ended_by
            report = self.report
            if reason is None and report is None:
                reason = self.end_reason or flows.WORKER_NO_REPORT
            if (report is not None and report.get("status") == "cancelled" and report.get("reason") == "stop_button"
                    and ended_by in flows.STOP_REASONS):  # Each way the window stopped the run, by its own name.
                report = dict(report, reason=flows.STOP_REASONS[ended_by])
                if ended_by == flows.ENDED_SIGNAL and self.signal_number is not None:
                    report["command"] = dict(report.get("command") or {}, exit_code=128 + int(self.signal_number))
            self.final = config.finish(report, self.block(ended_by), reason)
            self.show_phase(PHASE_RESULT)

        def closeEvent(self, event):
            if self.final is None:
                self.close_requested = True
                event.ignore()  # The run's end comes first; the window closes after its report.
                return
            super().closeEvent(event)

    return (Window if view is None else view(Window, PointerButton))()


# How Qt says that the X11 server its windows are on has gone, as the Frame's desktop is. It says no more than this, and
# then nothing in the window can be pressed or closed: without an end of its own the run's report would wait for a Close
# for ever. (When a Wayland server goes, Qt ends the whole process itself, and nothing here can follow.)
DESKTOP_GONE = "The X11 connection broke"


@contextlib.contextmanager
def desktop_watched(gone):
    """While a window is up, ``gone()`` is called once when Qt says that its display server has gone."""
    from PySide6 import QtCore
    said = []

    def message(_kind, _context, text):
        if text.startswith(DESKTOP_GONE) and not said:
            said.append(text)
            gone()
        try:
            print(text, file=sys.stderr, flush=True)  # As Qt itself would have written it.
        except (OSError, ValueError, AttributeError):
            pass  # The terminal may have gone with the desktop.
    before = QtCore.qInstallMessageHandler(message)
    try:
        yield
    finally:
        QtCore.qInstallMessageHandler(before)


@contextlib.contextmanager
def signals_noted(current):
    """While a window is up, a signal is noted on the window ``current()`` names, never raised.

    The end of the desktop the window is on is noted as SIGHUP, which is what a closed terminal sends: the run is
    stopped if it still goes on, and the report is written.
    """
    import signal
    previous = {}

    def note(number, _frame):  # Taken up on the window's next tick: the run is stopped, the report kept.
        window = current()
        window.signal_number = number
        window.signal_count += 1
    # SIGQUIT as the terminal path takes it since #128, and SIGTSTP (Ctrl-Z) as it does since #137: suspended, the
    # window could not be stopped while the display worker, in a session of its own, kept the panel up. A Ctrl-Z
    # ends the run as SIGTERM does (the panel comes down, the report is written, exit 148).
    for name in ("SIGINT", "SIGTERM", "SIGHUP", "SIGQUIT", "SIGTSTP"):
        if hasattr(signal, name):
            previous[getattr(signal, name)] = signal.signal(getattr(signal, name), note)
    try:
        with desktop_watched(lambda: note(int(signal.SIGHUP), None)):
            yield
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)


def run_window(config, *, size=None):
    """Show the window until it is closed; the final report (the run's, or an unstarted run's, with its block)."""
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = create_window(config, size=size)
    with signals_noted(lambda: window):
        window.show()
        # Until Close, or at once once the report is final after a signal: the caller writes it without delay.
        while window.final is None or (window.isVisible() and not window.leave):
            app.processEvents()
            time.sleep(TICK_MS / 1000 / 5)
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
        if self.window.phase == PHASE_NOTICE and text in (TEXT_NEXT, TEXT_START):  # Read to the end first.
            bar = self.window.notice_area.verticalScrollBar()
            self.wait(lambda: bar.setValue(bar.maximum()) or bar.value() == bar.maximum())
        widget = self.window.buttons[text]
        self.wait(lambda: widget.isVisible() and widget.isEnabled())
        widget.click()
        self.pump()

    def answer(self, question, answer, seconds=None):
        widget = self.window.answer_buttons[(question, answer)]
        self.wait(lambda: widget.isVisible() and widget.isEnabled(), seconds)
        widget.click()
        self.pump()


def drive_validation(config, *, size=(1280, 800), timeout_seconds=90.0, pause_watch=False, view=None):
    """One window flow from the starting state to Close, offscreen, answering the first choice of every question
    and at every place that asks; the final report. ``view`` as for ``create_window``."""
    from PySide6 import QtWidgets
    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    window = create_window(config, size=size, view=view)
    driver = Driver(window, timeout_seconds)
    try:
        window.show()
        driver.press(TEXT_COLOUR_STABLE)
        for _ in range(len(config.notices) - 1):
            driver.press(TEXT_NEXT)
        driver.press(TEXT_START)
        if config.flow == flows.FLOW_BOXES:
            for question, _, offered, during in flows.BOX_QUESTIONS:
                if during and window.phase == PHASE_RUN:
                    driver.answer(question, offered[0])
        elif config.flow == flows.FLOW_LIVE:  # Nothing to answer: the run is left to its own end.
            while window.phase == PHASE_RUN:
                driver.pump()
        else:
            answered = set()
            while window.phase == PHASE_RUN:
                place = window.place
                if place is not None and place["index"] not in answered:
                    widget = window.answer_buttons[(flows.PLACE_QUESTION, flows.PLACEMENTS[0])]
                    if widget.isEnabled():
                        widget.click()
                        answered.add(place["index"])
                driver.pump()
        driver.wait(lambda: window.phase in (PHASE_PANEL, PHASE_QUESTIONS, PHASE_WATCH, PHASE_RESULT))
        if window.phase == PHASE_PANEL:
            driver.press(TEXT_PANEL_GONE)
        if window.phase == PHASE_QUESTIONS:
            for question, _, offered, during in window.answers.questions():
                if not during:
                    driver.answer(question, offered[0])
            driver.press(TEXT_NEXT)
        if window.phase == PHASE_WATCH:
            if window.watch_started_ns is None:
                driver.press(TEXT_HEADSET_ON)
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
