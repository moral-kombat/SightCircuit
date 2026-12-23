"""The headset window for the displayed steps, without its window: flows, timelines, answers, watch and report block.

Work-order item L20, part 1 (the owner's answer of 2026-11-28, "Build the
headset window (Recommended)"): the wearer runs a displayed step alone in the
headset, as the camera runs were run through ``camera_guide``'s window.
``camera_hud --window`` puts the window in front of the run; this module is
the part with no Qt in it: standard library only, no camera, no pixel.

The flows of part 1, each one driver under one record:

* ``synthetic_boxes``: step L-D3 on the box panel. Row G9's three checks
  (the largest box at the top left, the room visible between and inside the
  boxes, the counter going up after the first pause) and whether the panel
  went blank in each pause. The first two can be answered during the run;
  all four are asked on a page after the run (the last two only there, when
  what they describe has happened), before the watch.
* ``camera_l_d4`` and ``camera_l_d5``: steps L-D4 and L-D5 on the box panel.
  Each is a timeline (``TIMELINES``) that carries every part of its row as
  the run's cues, counted from the first camera frame, shown in the window
  as text and recorded as cue marks: for L-D4 the bottle held, three turns
  away and back, and the headset removal; for L-D5 the centre held for the
  60-second window, the four other places, out of view for 5 s and back, and
  the removal. At each place the window asks where the box is.
* ``camera_live``: step LIVE on the box panel (work-order item L32, the
  owner's answer of 2026-12-22, "Yes, up to 30 minutes"): the running
  program. No timeline, no cue and no question: the run goes on until the
  wearer presses Stop or takes the headset off, or to its own bound (the
  record's seconds, at most 1800), then the watch and the result.

Part 2 adds the two flows whose display needs a camera run without display
beside it, both under one Start (``PAIRED``): ``canary_picture``, step L-D2's
picture with the camera half's ``canary`` script (the panel alone, then the
real copy of the picture shown to the cameras), and ``alignment_targets``,
step B4's targets with its ``targets`` script. Their questions come after
the run; the ``paired`` block of the window's report says how the two halves
started and ended, with the canary's counts (``canary_counts``) or the
solver's result in numbers (``alignment_summary``) once both have ended.

Answers belong to a place. Each cue that asks starts a new place with its
own state, unanswered until the wearer presses; the buttons say which place
they are for, are dead for the guard interval after the place appears
(``ANSWER_SETTLE_MS``, longer where the box must first be steady), and a
press is filed under the place the buttons were offered for. A place
reached and not answered is recorded ``unanswered``, never inherited from
the one before. There is no free text anywhere, and nothing derived from a
camera frame reaches the window before the run has ended: it cannot tell
whether a box is up, so the wearer can answer ``no_box``.

The passthrough pages are ``camera_guide``'s: the starting state before
Start, and after the run the watch for ``watch_seconds`` (10 s, and 30 s on
the first run of each displayed step, the scope row of 2026-11-28; the Frame
manager passes 30 for a first run), answered "Passthrough unchanged" or
"Something changed". A headset removal pauses the watch: after a run that
ended on a presence end (SteamVR's standby signal, or the helper's own end
when camera frames stopped coming), or whose timeline asked for the removal,
the count waits until the wearer presses that the headset is back on.
"""
from ..camera import guide as guidance
from ..camera.marks import check_cues
from ..runtime import scope
from .contract import BRIDGE_READY_WAIT_SECONDS, HUD_CONFIG

MS = 1_000_000
FLOW_BOXES, FLOW_L_D4, FLOW_L_D5, FLOW_LIVE = PART_1_FLOWS = ("synthetic_boxes", "camera_l_d4", "camera_l_d5",
                                                              "camera_live")
# Part 2: the two displayed steps whose display needs a camera run without display beside it, both under one Start.
FLOW_CANARY, FLOW_TARGETS = PAIRED_FLOWS = ("canary_picture", "alignment_targets")
FLOWS = PART_1_FLOWS + PAIRED_FLOWS
# Each paired flow: its display mode, the camera half's script (``camera.guide``) and the class it looks for.
PAIRED = {FLOW_CANARY: ("--synthetic-picture", guidance.SCRIPT_CANARY, "horse"),
          FLOW_TARGETS: ("--synthetic-targets", guidance.SCRIPT_TARGETS, "bottle")}
WINDOW_SCHEMA_VERSION = 3
WATCH_SECONDS = (10, 30)  # The scope row of 2026-11-28: 10 s, and 30 s on the first run of each displayed step.
DEFAULT_WATCH_SECONDS = 10
YES, NO, UNANSWERED = "yes", "no", "unanswered"
ON, TOUCHING, OFF, NO_BOX = PLACEMENTS = ("on", "touching", "off", "no_box")
ANSWER_TEXT = {YES: "Yes", NO: "No", ON: "On the bottle", TOUCHING: "Touching it", OFF: "Off it", NO_BOX: "No box"}
# Each flow's questions: (id, the words shown, the answers offered, whether it can be answered during the run).
# Those that cannot are asked on a page after the run, before the watch, when what they describe has happened: for
# L-D3 the counter and the pauses; for L-D4 and L-D5 the wearer's own confirmations of the row (rows L-D4 and G10).
BOX_QUESTIONS = (("right_way_up", "Is the largest box, wider than tall, at the top left?", (YES, NO), True),
                 ("see_through", "Can you see the room between and inside the boxes?", (YES, NO), True),
                 ("counter_advances", "After the first pause, did the centre box's counter go up?", (YES, NO), False),
                 ("blank_in_each_pause", "Did the panel go blank in each pause?", (YES, NO), False))
SEEN, NOT_SEEN = "seen", "not_seen"
FLOW_QUESTIONS = {
    FLOW_BOXES: BOX_QUESTIONS,
    FLOW_L_D4: (("boxed_and_named", "Was the bottle boxed and named while you held it?", (YES, NO), False),
                ("gone_on_turn_away", "Each time you turned away, was the box gone within about 2 seconds?",
                 (YES, NO), False),
                ("panel_gone_after_removal", "When you put the headset back on, was the panel blank?", (YES, NO),
                 False)),
    FLOW_L_D5: (("boxed_through_the_minute", "During the minute at the centre, was the bottle boxed and named "
                                             "nearly all the time?", (YES, NO), False),
                ("gone_out_of_view", "When the bottle left view, was the box gone within about a second?", (YES, NO),
                 False),
                ("back_in_view", "When you brought the bottle back, did the box come back?", (YES, NO), False),
                ("panel_gone_after_removal", "When you put the headset back on, was the panel blank?", (YES, NO),
                 False)),
    FLOW_LIVE: (),  # The running program asks nothing: no question, and no place (it has no timeline).
    FLOW_CANARY: (("picture_solid", "Was the picture of horses solid, hiding the room behind it?", (YES, NO), False),
                  ("print_held", "Did you show the real copy when the screen asked?", (YES, NO), False)),
    FLOW_TARGETS: (("held_in_each_box", "Did you hold the bottle inside each box, filling it from top to bottom?",
                    (YES, NO), False),),
}
PLACE_QUESTION = "box_on_bottle"
# The questions after the run that ask about a part of the timeline: asked only if that part's cue was shown, and
# otherwise recorded ``not_asked`` (a run stopped or ended before the removal is never asked about the removal).
QUESTION_CUES = {"boxed_and_named": "centre", "gone_on_turn_away": "out_of_view", "boxed_through_the_minute": "centre",
                 "gone_out_of_view": "out_of_view", "back_in_view": "in_view", "panel_gone_after_removal": "remove"}
NOT_ASKED = "not_asked"
# A camera flow's timeline: (offset from the first frame in ms, the cue's label, what the window says, whether the
# wearer is asked where the box is). Every offset is a cue of the run and a recorded mark. Laid out (2026-11-29) so
# that every place that asks stays live at least ``MIN_LIVE_MS`` after its guard, and so that the removal, SteamVR's
# signal and the wearer's reaction fit the step's bound in the worst case where the row's parts allow it
# (``margin_ms``; ``tests/test_display_window.py`` checks both).
TIMELINES = {
    FLOW_L_D4: ((0, "centre", "Hold the bottle in front of you, about half a metre away", True),
                (5_000, "out_of_view", "Turn your head away from the bottle", False),
                (8_000, "in_view", "Turn back to the bottle", False),
                (10_000, "out_of_view", "Turn your head away again", False),
                (13_000, "in_view", "Turn back to the bottle", False),
                (15_000, "out_of_view", "Turn your head away a third time", False),
                (18_000, "in_view", "Turn back to the bottle", False),
                (20_000, "remove", "Take the headset off now, and put it back on when you are ready", False)),
    FLOW_L_D5: ((0, "centre", "Keep your head still. Hold the bottle straight ahead and keep it there for a minute",
                 True),
                (61_000, "left", "Hold the bottle to your left", True),
                (65_200, "right", "Hold the bottle to your right", True),
                (69_400, "up", "Hold the bottle up high", True),
                (73_600, "down", "Hold the bottle down low", True),
                (77_800, "out_of_view", "Take the bottle out of view", False),
                (82_800, "in_view", "Bring the bottle back in front of you", False),
                (84_000, "remove", "Take the headset off now, and put it back on when you are ready", False)),
}
MIN_LIVE_MS = 3_000  # Each place that asks stays answerable at least this long after its guard.
REMOVAL_SIGNAL_MS = 8_000  # SteamVR's standby signal comes 5 to 8 s after the headset comes off.
# The run's bound counts from the bridge's launch (the client sets its output deadline before it starts the bridge
# and waits for its ready), and the pipeline's clock and the helper's launch come only after the bridge is ready. So
# the first frame can come as late as the bridge's whole ready wait plus the helper's own start-up, which is not
# measured: it is left out of ``margin_ms``, and each second of it comes off the margin.
BRIDGE_READY_MS = round(BRIDGE_READY_WAIT_SECONDS * 1000)  # The worst case: the bridge's whole ready wait.
TYPICAL_BRIDGE_MS = 50  # Typical: on the Frame in evidence E109 the bridge connected about 50 ms after its start.
REACTION_MS = 2_000  # The wearer's reaction to the removal's cue, a named allowance the worst-case margin must hold.


def margin_ms(flow, bound_seconds, *, bridge_ms=BRIDGE_READY_MS):
    """What is left of the bound after the bridge's start (``bridge_ms``), the timeline up to the removal's cue and
    SteamVR's signal, before the wearer's reaction and the helper's unmeasured start-up."""
    removal = next(offset for offset, label, _, _ in TIMELINES[flow] if label == "remove")
    return bound_seconds * 1000 - bridge_ms - removal - REMOVAL_SIGNAL_MS
GUARD_MS = guidance.GUARD_MS
# How long after a place appears its buttons stay dead: the guard interval, and at the start of a camera run long
# enough for the box to be up and steady after the first frame.
ANSWER_SETTLE_MS = {(FLOW_L_D4, 0): 2_000, (FLOW_L_D5, 0): 10_000}
PLACE_WORDS = {"centre": "with the bottle in front of you", "in_view": "with the bottle back in view",
               "left": "with the bottle to your left", "right": "with the bottle to your right",
               "up": "with the bottle up high", "down": "with the bottle down low"}
# What will happen, shown above the bounds on the last notice page. These sentences are instructions, not notices: the
# owner's answer of 2026-12-03 ("Reviewed only (Recommended)": "They stay instructions. Reviewers check that they never
# contradict the approved notice; changes to them do not come to you."). A change to one needs an independent review
# that it does not contradict the mode's approved notice; it does not go to the owner. The notices themselves
# (``camera.confirmation``, ``camera.contract.EXPORT_NOTICE``) change only with the owner's approval, as before.
# ``tests/test_display_window.py`` (``PlanSentenceTests``) is not that review. It checks only that every flow has its
# three sentences, that every count (a number word, once/twice/thrice, figures) and every "a", "an" or "half" before a
# unit of time is tied to the flow's own data (any new or reworded one fails until it is, which sends it to review),
# and that none uses a listed word for saving or storing; its docstring lists what it does not catch.
PLANS = {
    FLOW_BOXES: ("The headset shows five named boxes on a see-through panel, with pauses in which it goes blank.",
                 "Two questions can be answered during the run, and all four are asked after it.",
                 "Press Stop at any passthrough change, any green input, or if you want to stop."),
    FLOW_L_D4: ("Hold the bottle in front of you. The headset draws a box with a name around it; say where it is "
                "with the buttons.",
                "The screen says when to turn your head away and back, three times, and when to take the headset "
                "off at the end. Three questions follow the run.",
                "Press Stop at any passthrough change, any green input, or if you want to stop."),
    FLOW_L_D5: ("Keep your head still. Hold the bottle straight ahead for a minute, then at four more places the "
                "screen names, then out of view and back, then take the headset off.",
                "At each place, say where the box is with the buttons. Four questions follow the run.",
                "Press Stop at any passthrough change, any green input, or if you want to stop."),
    # Step LIVE (item L32). ``{limit}`` is the run's own bound in words (``plan``, ``limit_words``): the record's
    # seconds, never a fixed figure, so one text serves a run of 100 seconds, 10 minutes and 30 minutes.
    FLOW_LIVE: ("Look around. The headset draws a box with a name around each object it detects.",
                "The run goes on until you press Stop or take the headset off, and it ends by itself after {limit}. "
                "Press Stop straight away at any passthrough change or any green input.",
                "After the run, look around for a short time, counted down on the screen, and say whether the view "
                "through the headset stayed the same."),
    FLOW_CANARY: ("Stay seated. The headset shows a picture of horses over the middle of your view; a camera run "
                  "without display starts once the picture is up.",
                  "The screen says what to do: first hands down, looking at the picture; then show the cameras the "
                  "real copy of the picture. The camera run ends after about 30 seconds and the picture stays until "
                  "the run ends. Two questions follow the run.",
                  "Press Stop at any passthrough change, any green input, or if you want to stop. Stop ends both "
                  "runs."),
    FLOW_TARGETS: ("The headset shows a box at five places in turn; a camera run without display starts once the "
                   "first box is up.",
                   "Hold the bottle inside each box, nearer or farther until it just fills it from top to bottom, "
                   "and move it when the box moves. The camera run ends after about 30 seconds; keep holding until "
                   "the boxes stop. One question follows the run, then the alignment's numbers.",
                   "Press Stop at any passthrough change, any green input, or if you want to stop. Stop ends both "
                   "runs."),
}
STEP_OF = {FLOW_BOXES: "L-D3", FLOW_L_D4: "L-D4", FLOW_L_D5: "L-D5", FLOW_LIVE: "LIVE", FLOW_CANARY: "L-D2",
           FLOW_TARGETS: "B4"}
# The flows whose run screen asks where the box is, place by place: those with a timeline.
PLACE_FLOWS = tuple(TIMELINES)
# What the run screen says, once the display is up, for a flow that has no cue to show.
RUN_TEXT = {FLOW_LIVE: "Look around. Press Stop or take the headset off when you want to end the run."}
# Step LIVE's own words where the other flows' would be wrong or a developer's (review of item L32). It asks nothing,
# so its run screen does not promise questions while the display starts; its heading is what the wearer sees, not
# the step's name; and its bound is "its limit", as its plan sentence calls it. Every other flow keeps its texts.
RUN_HEADING = {FLOW_LIVE: "Live boxes"}
WAITING_TEXT = {FLOW_LIVE: "Starting the display. Please wait"}
BOUND_END_TEXT = {FLOW_LIVE: "The run ended by itself at its limit."}
# The steps' bounds the timelines are laid for: L-D4's 40 s (scope.STEPS since 2026-11-29) and L-D5's 100 s, the
# owner's decision of the same day, which waits for the helper's export contract (its runs end at 90 s).
STEP_SECONDS = {FLOW_L_D4: 40, FLOW_L_D5: 100}
FLOW_UNSUPPORTED = "window_flow_unsupported"
WINDOW_L_D5_WAITS = "window_l_d5_waits_for_contract_100_s"  # Until item L25 (export contract version 3, 100 s).
# The window's ends, beyond the run's own.
ENDED_BY = (ENDED_RUN, ENDED_STOP, ENDED_CANCEL, ENDED_CLOSED, ENDED_SIGNAL, ENDED_NOT_STARTED, ENDED_HOLD_TIMEOUT,
            ENDED_UNRESPONSIVE, ENDED_CAMERA) = ("run", "stop_button", "cancel_button", "window_closed", "signal",
                                                "not_started", "start_hold_timeout", "worker_unresponsive",
                                                "camera_half_ended")
# The window's own statuses when the worker gave no usable report.
WORKER_UNRESPONSIVE = "window_worker_unresponsive"
WORKER_NOT_LAUNCHED = "window_worker_not_launched"
WORKER_NO_REPORT = "window_worker_ended_without_report"
WORKER_REPORT_INVALID = "window_worker_report_invalid"
# The watch's states beyond ``camera_guide``'s: the window was closed or signalled during the watch, or before it
# for a run that did start.
WATCH_NOT_FINISHED, WATCH_SKIPPED = "watch_not_finished", "watch_skipped"
# Why a run the window stopped was stopped, as the report's reason: Stop, a signal to the window, the window closed.
STOP_REASONS = {"stop_button": "stop_button", "signal": "signal", "window_closed": "window_closed",
                "worker_unresponsive": "stop_button", "camera_half_ended": "camera_half_ended"}
MAX_ANSWERS = 64  # Answers kept in the report; the count covers them all.
WINDOW_KEYS = ("schema_version", "flow", "step", "confirmation", "starting_state", "notices_shown", "started_ns",
               "ended_by", "start_hold", "first_presented_ns", "cues_shown", "places", "answers", "answers_recorded",
               "answers_dropped", "final_answers", "panel_gone", "late_events", "start_up", "paired", "watch")
START_UP_KEYS = ("basis", "bridge_ready_ms", "first_frame_ms")
WATCH_KEYS = ("seconds", "state", "answer", "confirmed", "started_after", "paused_ms", "pauses", "seconds_counted")


def flow_for(prepared):
    """The window flow of a checked device mode (``camera_hud.Prepared``), or ``ValueError(FLOW_UNSUPPORTED)``.

    Part 1 drives the synthetic boxes, and the camera steps L-D4, L-D5 and
    LIVE on the box panel; part 2 the canary's picture (L-D2) and the alignment
    targets (B4), each with its camera run beside it. Any other mode is
    refused by name before the window opens.
    """
    if prepared.synthetic == "--synthetic-boxes":
        return FLOW_BOXES
    for flow, (mode, _, _) in PAIRED.items():
        if prepared.synthetic == mode:
            return flow
    # A camera run draws on one of the contract's fixed layouts: the strip, or the box panel (never named here).
    if prepared.synthetic is None and prepared.layout_id is not None and prepared.layout_id != HUD_CONFIG.layout_id:
        if prepared.step == "L-D4":
            return FLOW_L_D4
        if prepared.step == "L-D5":
            if l_d5_waits():
                raise ValueError(WINDOW_L_D5_WAITS)
            return FLOW_L_D5
        if prepared.step == "LIVE":
            return FLOW_LIVE
    raise ValueError(FLOW_UNSUPPORTED)


def limit_words(seconds):
    """A run's bound in words, in minutes where that reads better: "100 seconds", "10 minutes", "30 minutes",
    "2 minutes and 30 seconds". Whole seconds; anything else is refused (``ValueError``)."""
    if type(seconds) is not int or seconds < 1:
        raise ValueError("window_run_seconds_invalid")
    minutes, rest = divmod(seconds, 60)

    def count(value, unit):
        return f"{value} {unit}" + ("" if value == 1 else "s")
    if seconds < 120 and rest:
        return count(seconds, "second")
    return count(minutes, "minute") + (f" and {count(rest, 'second')}" if rest else "")


def plan(flow, seconds=None):
    """The flow's three plan sentences as the window shows them. Step LIVE's name the run's own bound
    (``seconds``, the seconds the run was prepared with and its record allows); the others are fixed texts."""
    if flow != FLOW_LIVE:
        return PLANS[flow]
    return tuple(sentence.format(limit=limit_words(seconds)) for sentence in PLANS[flow])


def l_d5_waits():
    """Whether L-D5 by window still waits for its 100 s: its timeline is laid for that bound, and while the step's
    record allows less (the helper's export contract ends runs at 90 s until item L25) the removal's cue and
    signal can fall past the run's end, so the window refuses the step by name."""
    return scope.STEPS["L-D5"][1] < STEP_SECONDS[FLOW_L_D5]


def cues(flow):
    """``(offset_ms, label)`` of the flow's timeline, as ``marks.check_cues`` takes them; none for the boxes."""
    return check_cues((offset, label) for offset, label, _, _ in TIMELINES.get(flow, ()))


def cue_arguments(flow):
    """The ``--cue`` arguments the window's flow runs with."""
    return [f"{offset / 1000:g}:{label}" for offset, label in cues(flow)]


def check_watch_seconds(value):
    """``value`` if it is one of ``WATCH_SECONDS``, else ``ValueError``."""
    if type(value) is not int or value not in WATCH_SECONDS:
        raise ValueError(f"--watch-seconds is {' or '.join(str(seconds) for seconds in WATCH_SECONDS)}")
    return value


def removal_cued(answers):
    """Whether the run's timeline asked the wearer to take the headset off (its ``remove`` cue was shown)."""
    return answers is not None and any(place["label"] == "remove" for place in answers.places)


def planned_removal(report, answers=None):
    """Whether the watch waits for the headset: the run ended on a presence end (SteamVR's standby signal, or the
    helper's own end when camera frames stopped coming, which a headset taken off also causes), or the removal's
    cue was shown (the run may then have reached its bound before SteamVR's signal)."""
    return ((report or {}).get("status") == "presence_ended"
            or (answers is not None and any(place["label"] == "remove" for place in answers.places)))


# The worker's one message besides the cues, content-free: the synthetic boxes' first frame the bridge presented,
# or a camera run's first frame processed, whatever it held (the window learns nothing of any detection).
DISPLAY_LABELS = ("first_presented", "first_frame")
WORKER_FAILED = "window_worker_failed"  # The worker's run raised: something may have been shown.


def display_possible(report):
    """Whether anything may have been shown, so that the watch applies: no report at all (the worker vanished
    after Start), a bridge that was launched, a record that was spent (a launch may have followed), or a run that
    failed in the worker. Only a run refused or failed before any of these skips the watch."""
    if report is None:
        return True
    scope = report.get("scope_record") if isinstance(report.get("scope_record"), dict) else {}
    return (report.get("bridge") is not None or scope.get("consumed") is True
            or report.get("reason") == WORKER_FAILED)


def cleanup_confirmed(report):
    """Whether the run's report confirms that the display was taken down (``cleanup.bridge_ok`` and ``ok``)."""
    cleanup = (report or {}).get("cleanup") if isinstance((report or {}).get("cleanup"), dict) else {}
    return cleanup.get("ok") is True and cleanup.get("bridge_ok", True) is True


class Answers:
    """The wearer's answers: per place (camera flows) or per question (the boxes), every press with its time."""

    def __init__(self, flow):
        self.flow = flow
        self.places = []  # Camera flows: one entry per cue shown, in order.
        self.recorded, self.dropped = [], 0
        self.box_answers = {}  # The boxes: question -> answer.

    def cue(self, label, monotonic_ns):
        """A cue the run announced: a new place, answerable or not, with its own answer state. It is matched to
        the first entry of the timeline with its label after the last one matched, so a cue that never arrived
        does not shift every later place."""
        timeline = TIMELINES.get(self.flow, ())
        start = self.places[-1]["entry"] + 1 if self.places and self.places[-1]["entry"] is not None else 0
        entry = next((index for index in range(start, len(timeline)) if timeline[index][1] == label), None)
        self.places.append({"index": len(self.places) + 1, "label": label, "shown_ns": monotonic_ns,
                            "entry": entry, "asks": entry is not None and timeline[entry][3], "answer": None})
        return self.places[-1]

    def words(self, place):
        timeline = TIMELINES.get(self.flow, ())
        return timeline[place["entry"]][2] if place["entry"] is not None else place["label"]

    def settle_ms(self, place):
        return ANSWER_SETTLE_MS.get((self.flow, place.get("entry", place["index"] - 1)), GUARD_MS)

    def press(self, question, answer, monotonic_ns, place_index=None):
        """Record one press; ``ValueError`` for a question, answer or place outside the flow's closed choices."""
        if type(monotonic_ns) is not int:
            raise ValueError("window_answer_invalid")
        offered = {name: choices for name, _, choices, _ in FLOW_QUESTIONS[self.flow]}
        if question in offered:
            if answer not in offered[question] or place_index is not None or not self.asked(question):
                raise ValueError("window_answer_invalid")
            self.box_answers[question] = answer
            place = None
        else:
            if (question != PLACE_QUESTION or answer not in PLACEMENTS or type(place_index) is not int
                    or not 1 <= place_index <= len(self.places) or not self.places[place_index - 1]["asks"]):
                raise ValueError("window_answer_invalid")
            place = self.places[place_index - 1]
            place["answer"] = answer
        if len(self.recorded) >= MAX_ANSWERS:
            self.dropped += 1
            return
        self.recorded.append({"index": len(self.recorded) + 1, "question": question, "answer": answer,
                              "place": None if place is None else place["index"],
                              "place_label": None if place is None else place["label"], "monotonic_ns": monotonic_ns})

    def asked(self, question):
        """Whether a question is put to the wearer: always for the boxes, and for a camera flow's question about a
        part of the timeline only once that part's cue was shown (``QUESTION_CUES``)."""
        cue = QUESTION_CUES.get(question) if self.flow != FLOW_BOXES else None
        return cue is None or any(place["label"] == cue for place in self.places)

    def questions(self):
        """The flow's questions that are put to the wearer, as ``FLOW_QUESTIONS`` gives them."""
        return tuple(entry for entry in FLOW_QUESTIONS[self.flow] if self.asked(entry[0]))

    def final(self):
        """Every question or place reached, with its last answer, ``unanswered``, or ``not_asked`` for a question
        whose part of the timeline was never reached."""
        final = {name: self.box_answers.get(name, UNANSWERED) if self.asked(name) else NOT_ASKED
                 for name, _, _, _ in FLOW_QUESTIONS[self.flow]}
        final.update({f"{PLACE_QUESTION}_{place['index']}_{place['label']}": place["answer"] or UNANSWERED
                      for place in self.places if place["asks"]})
        return final


def start_up(report):
    """How long a camera run took to start, from its own report, counted from the run's start (the bridge's launch,
    where the output bound begins): when the bridge was ready, and when the first camera frame was acquired. The
    margins of the timelines assume the bridge's whole 8 s and leave the helper's start-up out; the first device
    runs measure both here. ``None`` for a run without those times (the boxes, a run that launched nothing)."""
    bridge = (report or {}).get("bridge") if isinstance((report or {}).get("bridge"), dict) else {}
    marks = (report or {}).get("marks") if isinstance((report or {}).get("marks"), dict) else {}
    launched, ready = bridge.get("launched_ns"), bridge.get("ready_ns")
    first = marks.get("first_frame") if isinstance(marks.get("first_frame"), dict) else {}
    first = first.get("monotonic_ns")
    if type(launched) is not int:
        return None

    def after(value):
        return round((value - launched) / MS, 3) if type(value) is int else None
    return {"basis": "after_bridge_launch", "bridge_ready_ms": after(ready), "first_frame_ms": after(first)}


def watch_block(seconds, *, state, answer=None, confirmed=None, started_after=None, pauses=(), counted=None):
    """The watch's part of the window block: its length, whether it was held, the answer, how it began, pauses, and
    the seconds it counted (from its start to its answer or the window's end, less the pauses; ``None`` if its count
    never began)."""
    pauses = [{"off_ns": off, "on_ns": on} for off, on in pauses][:8]
    paused = sum((pause["on_ns"] - pause["off_ns"]) for pause in pauses if pause["on_ns"] is not None)
    return {"seconds": seconds, "state": state, "answer": answer, "confirmed": confirmed,
            "started_after": started_after, "paused_ms": round(paused / MS, 3), "pauses": pauses,
            "seconds_counted": counted}


def window_block(flow, answers, *, starting_state, notices_shown, started_ns, ended_by, start_hold, watch,
                 first_presented_ns=None, panel_gone=None, late_events=0, start_up=None, paired=None,
                 confirmation=guidance.OPERATOR_WINDOW):
    """The report's ``window`` block (``WINDOW_KEYS``): what the window showed, when Start was pressed, the places
    and the wearer's answers with their times, the start hold and the watch. Closed values and times only.

    ``first_presented_ns`` is when the display started, on which the answers come on: for the synthetic boxes the
    first frame the bridge presented, and for a camera flow the first frame the stage took, whatever it held (the
    key keeps its first meaning's name; nothing in it says whether anything was detected)."""
    return {"schema_version": WINDOW_SCHEMA_VERSION, "flow": flow, "step": STEP_OF[flow],
            "confirmation": confirmation if started_ns is not None else None, "starting_state": starting_state,
            "notices_shown": list(notices_shown), "started_ns": started_ns, "ended_by": ended_by,
            "start_hold": start_hold, "first_presented_ns": first_presented_ns,
            "cues_shown": [{"label": place["label"], "monotonic_ns": place["shown_ns"]} for place in answers.places][:16],
            "places": [{key: value for key, value in place.items() if key != "entry"} for place in answers.places][:16],
            "answers": list(answers.recorded), "answers_recorded": len(answers.recorded),
            "answers_dropped": answers.dropped, "final_answers": answers.final(), "panel_gone": panel_gone,
            "late_events": late_events, "start_up": start_up, "paired": paired,
            "watch": watch}


# ---- part 2: the two runs under one Start ---------------------------------------------------------------------------
# The window's ``paired`` block for the canary and the targets (``None`` for part 1's flows): the camera half's script,
# its report bound by SHA-256 and size (the file itself is the camera half's, saved apart), when the camera half was
# started and when its reader was ready, which half ended the pair, and after the run the canary's counts or the
# alignment's solution in numbers. Closed values, counts and times only.
PAIRED_KEYS = ("camera_script", "camera_target", "camera_report", "camera_started_ns", "camera_ready_ns", "ended_pair",
               "canary", "alignment", "camera_derived", "camera_data")
# What ``paired`` holds that came from camera frames, when it holds any: counts of the camera report's frames (the
# canary) or the alignment's numbers worked out from them (the targets); never a frame, a box or a label list.
PAIRED_CAMERA_DATA = {FLOW_CANARY: "label_counts_from_the_camera_reports_frames",
                      FLOW_TARGETS: "alignment_numbers_from_the_camera_reports_frames"}
# The run screen once the camera half has ended while the display runs on (it keeps no stale instruction).
CAMERA_DONE_TEXT = {FLOW_CANARY: "The camera run has ended. The picture stays up until the run ends: keep your hands "
                                 "down and wait",
                    FLOW_TARGETS: "The camera run has ended. The boxes go on until the run ends"}
CAMERA_REPORT_KEYS = ("saved", "sha256", "bytes", "status", "reason", "cleanup_ok", "helper_launched")


def helper_launched(camera_report):
    """Whether the camera report shows the helper launched for the export: its source report's supervision block
    names the helper's process (``capture.supervision.worker_pid``). A run refused or failed before the launch (a
    changed helper or watcher, a watch not armed, a stop before it) has none."""
    capture = (camera_report or {}).get("capture") if isinstance((camera_report or {}).get("capture"), dict) else {}
    supervision = capture.get("supervision") if isinstance(capture.get("supervision"), dict) else {}
    return type(supervision.get("worker_pid")) is int
# Which half ended both: neither (the display reached its end, the camera half had ended on its own bound), the
# window's Stop or a signal, the display half (it ended while the camera half ran), the camera half (it failed or
# refused), or the display half before the camera half was started (then the camera half launched nothing).
ENDED_PAIR = (PAIR_ENDED_TOGETHER, PAIR_ENDED_BY_WINDOW, PAIR_ENDED_BY_DISPLAY, PAIR_ENDED_BY_CAMERA,
              PAIR_CAMERA_NOT_STARTED) = ("neither", "window", "display_half", "camera_half", "camera_not_started")
CAMERA_NOT_STARTED = "camera_half_not_started"  # The camera half's report when the display half ended first.
CANARY_KEYS = ("label", "basis", "frames", "frames_panel_only", "label_frames_panel_only", "frames_print",
               "label_frames_print", "frames_outside_picture", "no_label_while_panel_only", "print_detected")
ALIGNMENT_KEYS = ("status", "for_scope_record", "refusals", "staging", "caution", "given_alignment", "region",
                  "rotation")


def canary_counts(display, camera, label="horse"):
    """Row G8's reading as counts, from the two finished reports: the camera frames acquired while the panel showed
    the picture (between the bridge's first and last presented update, ``picture``), split at the camera half's
    ``in_view`` mark (the real copy shown); in each part how many frames had ``label`` among the frame's ``labels``
    (the detector's whole answer; the listed ``detections`` are cut at 20). ``None`` when either report lacks what the
    join needs, a frame without its ``labels`` list, with labels that are not all names, or whose detector failed
    (``run_detector_failed``) included: such a frame is not a frame without the label. It decides nothing about the row: ``no_label_while_panel_only`` and
    ``print_detected`` say only what the counts say."""
    picture = (display or {}).get("picture") if isinstance((display or {}).get("picture"), dict) else {}
    first, last = picture.get("first_presented_ns"), picture.get("last_presented_ns")
    records = (camera or {}).get("detections")
    if type(first) is not int or type(last) is not int or type(records) is not list:
        return None
    recorded = ((camera or {}).get("marks") or {}).get("recorded") if isinstance((camera or {}).get("marks"), dict) else None
    print_ns = next((mark.get("monotonic_ns") for mark in recorded or () if isinstance(mark, dict)
                     and mark.get("label") == "in_view" and type(mark.get("monotonic_ns")) is int), None)
    counts = dict.fromkeys(("frames", "frames_panel_only", "label_frames_panel_only", "frames_print",
                            "label_frames_print", "frames_outside_picture"), 0)
    for record in records:
        observed = record.get("observed_ns") if isinstance(record, dict) else None
        labels = record.get("labels") if isinstance(record, dict) else None
        # A frame whose detector failed, or whose labels are not all names, says nothing about the label either way.
        if (type(observed) is not int or type(labels) is not list or record.get("run_detector_failed")
                or not all(type(item) is str for item in labels)):
            return None
        found = label in labels
        counts["frames"] += 1
        if not first <= observed <= last:
            counts["frames_outside_picture"] += 1
        elif print_ns is not None and observed >= print_ns:
            counts["frames_print"] += 1
            counts["label_frames_print"] += found
        else:
            counts["frames_panel_only"] += 1
            counts["label_frames_panel_only"] += found
    return {"label": label, "basis": "host_monotonic_ns", **counts,
            "no_label_while_panel_only": counts["frames_panel_only"] > 0 and counts["label_frames_panel_only"] == 0,
            "print_detected": counts["label_frames_print"] > 0}


def alignment_summary(solution, region, rotation):
    """The solver's result as the display report keeps it, in numbers and identifiers only (the report's rule):
    its status, whether it is for a scope record, the refusals and cautions by name, the ``given`` alignment's five
    numbers (the turn is 0) and the region they are for. The staging line itself is prose and is shown in the window
    (``alignment_lines``), not kept here; ``--solve-alignment`` on the two saved files prints it again."""
    solution = solution if isinstance(solution, dict) else {}
    given = solution.get("given") if isinstance(solution.get("given"), dict) else {}
    numbers = given.get("numbers") if isinstance(given.get("numbers"), dict) else None
    refusals = solution.get("refusals") if isinstance(solution.get("refusals"), list) else []
    caution = solution.get("caution") if isinstance(solution.get("caution"), list) else []
    return {"status": solution.get("status") if type(solution.get("status")) is str else None,
            "for_scope_record": solution.get("for_scope_record") is True,
            "refusals": [str(item) for item in refusals][:8], "staging": solution.get("staging") is not None,
            "caution": [str(item) for item in caution][:4],
            "given_alignment": None if numbers is None else {**{key: numbers.get(key) for key in (
                "scale_x", "scale_y", "offset_x", "offset_y")}, "turn": 0},
            "region": None if region is None else dict(zip(("x0", "y0", "x1", "y1"), (float(v) for v in region))),
            "rotation": rotation}


def alignment_lines(solution):
    """The result page's lines for the solver's result: its staging line and caution as it prints them, and the
    ``--alignment`` value for a solve that is for a scope record; or its refusals by name."""
    solution = solution if isinstance(solution, dict) else {}
    given = solution.get("given") if isinstance(solution.get("given"), dict) else {}
    if type(solution.get("staging")) is str:
        lines = [f"Alignment: {solution['staging']}"]
    else:
        refusals = [str(item) for item in solution.get("refusals") or []][:8]
        lines = [f"Alignment: {solution.get('status')} ({', '.join(refusals) or 'no reason given'})"]
    if solution.get("caution"):
        lines.append("Caution: " + ", ".join(str(item) for item in solution["caution"]))
    if solution.get("for_scope_record") is True and type(given.get("alignment")) is str:
        lines.append(f"For the L-D4 record: --region {given.get('region')} --rotation {given.get('rotation')} "
                     f"--alignment {given['alignment']}")
    return lines


def paired_lines(paired, solution=None):
    """The result page's lines for a paired flow: the camera half's end and the canary's counts from its block, and
    for the targets the solver's own lines (``alignment_lines``)."""
    if not isinstance(paired, dict):
        return []
    camera = paired.get("camera_report") or {}
    if camera.get("cleanup_ok") is False:  # The helper's end is not confirmed: camera_guide's own words, no counts.
        reason = camera.get("reason") or ""
        unsaved = [] if camera.get("saved") is not False else ["The camera run's report was NOT saved."]
        return [guidance.LINE_INTERRUPTED if reason.startswith("guide_worker") else guidance.LINE_UNCLEAN, *unsaved,
                guidance.TELL_THE_MANAGER]
    lines = [f"Camera run: {camera.get('status')}" + (f", {camera.get('reason')}" if camera.get("reason") else "")
             + ("; its report was saved." if camera.get("saved") else "; its report was NOT saved. Tell the Frame "
                                                                      "manager.")]
    canary = paired.get("canary")
    if isinstance(canary, dict):
        lines.append(f"Picture only: {canary['label_frames_panel_only']} of {canary['frames_panel_only']} camera "
                     f"frames had a {canary['label']}. Real copy shown: {canary['label_frames_print']} of "
                     f"{canary['frames_print']}. Outside the picture's time: {canary['frames_outside_picture']}.")
    if isinstance(paired.get("alignment"), dict):
        lines += alignment_lines(solution)
    return lines
