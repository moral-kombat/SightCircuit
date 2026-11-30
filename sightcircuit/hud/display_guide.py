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
"Something changed". A planned headset removal pauses the watch: after a run
that ended because the headset came off, the count waits until the wearer
presses that it is back on.
"""
from ..camera import guide as guidance
from ..camera.marks import check_cues
from ..runtime import scope
from .contract import BRIDGE_READY_WAIT_SECONDS, HUD_CONFIG

MS = 1_000_000
FLOW_BOXES, FLOW_L_D4, FLOW_L_D5 = FLOWS = ("synthetic_boxes", "camera_l_d4", "camera_l_d5")
WINDOW_SCHEMA_VERSION = 2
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
}
STEP_OF = {FLOW_BOXES: "L-D3", FLOW_L_D4: "L-D4", FLOW_L_D5: "L-D5"}
# The steps' bounds the timelines are laid for: L-D4's 40 s (scope.STEPS since 2026-11-29) and L-D5's 100 s, the
# owner's decision of the same day, which waits for the helper's export contract (its runs end at 90 s).
STEP_SECONDS = {FLOW_L_D4: 40, FLOW_L_D5: 100}
FLOW_UNSUPPORTED = "window_flow_unsupported"
WINDOW_L_D5_WAITS = "window_l_d5_waits_for_contract_100_s"  # Until item L25 (export contract version 3, 100 s).
# The window's ends, beyond the run's own.
ENDED_BY = (ENDED_RUN, ENDED_STOP, ENDED_CANCEL, ENDED_CLOSED, ENDED_SIGNAL, ENDED_NOT_STARTED, ENDED_HOLD_TIMEOUT,
            ENDED_UNRESPONSIVE) = ("run", "stop_button", "cancel_button", "window_closed", "signal", "not_started",
                                   "start_hold_timeout", "worker_unresponsive")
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
                "worker_unresponsive": "stop_button"}
MAX_ANSWERS = 64  # Answers kept in the report; the count covers them all.
WINDOW_KEYS = ("schema_version", "flow", "step", "confirmation", "starting_state", "notices_shown", "started_ns",
               "ended_by", "start_hold", "first_presented_ns", "cues_shown", "places", "answers", "answers_recorded",
               "answers_dropped", "final_answers", "panel_gone", "late_events", "start_up", "watch")
START_UP_KEYS = ("basis", "bridge_ready_ms", "first_frame_ms")
WATCH_KEYS = ("seconds", "state", "answer", "confirmed", "started_after", "paused_ms", "pauses")


def flow_for(prepared):
    """The window flow of a checked device mode (``camera_hud.Prepared``), or ``ValueError(FLOW_UNSUPPORTED)``.

    Part 1 drives the synthetic boxes, and the camera steps L-D4 and L-D5 on
    the box panel; any other mode is refused by name before the window opens.
    """
    if prepared.synthetic == "--synthetic-boxes":
        return FLOW_BOXES
    # A camera run draws on one of the contract's fixed layouts: the strip, or the box panel (never named here).
    if prepared.synthetic is None and prepared.layout_id is not None and prepared.layout_id != HUD_CONFIG.layout_id:
        if prepared.step == "L-D4":
            return FLOW_L_D4
        if prepared.step == "L-D5":
            if l_d5_waits():
                raise ValueError(WINDOW_L_D5_WAITS)
            return FLOW_L_D5
    raise ValueError(FLOW_UNSUPPORTED)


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


def planned_removal(report, answers=None):
    """Whether the headset came off as planned: the run ended on the presence stop, or the removal's cue was
    shown (the run may then have reached its bound before SteamVR's signal)."""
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


def watch_block(seconds, *, state, answer=None, confirmed=None, started_after=None, pauses=()):
    """The watch's part of the window block: its length, whether it was held, the answer, how it began, pauses."""
    pauses = [{"off_ns": off, "on_ns": on} for off, on in pauses][:8]
    paused = sum((pause["on_ns"] - pause["off_ns"]) for pause in pauses if pause["on_ns"] is not None)
    return {"seconds": seconds, "state": state, "answer": answer, "confirmed": confirmed,
            "started_after": started_after, "paused_ms": round(paused / MS, 3), "pauses": pauses}


def window_block(flow, answers, *, starting_state, notices_shown, started_ns, ended_by, start_hold, watch,
                 first_presented_ns=None, panel_gone=None, late_events=0, start_up=None,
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
            "late_events": late_events, "start_up": start_up,
            "watch": watch}
