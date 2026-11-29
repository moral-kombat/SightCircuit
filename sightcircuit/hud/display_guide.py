"""The headset window for the displayed steps, without its window: flows, questions, cues, watch and report block.

Work-order item L20, part 1 (the owner's answer of 2026-11-28, "Build the
headset window (Recommended)"): the wearer runs a displayed step alone in the
headset, as the camera runs were run through ``camera_guide``'s window.
``camera_hud --window`` puts the window in front of the run; this module is
the part with no Qt in it: standard library only, no camera, no pixel.

The flows of part 1, each one driver under one record:

* ``synthetic_boxes``: step L-D3 on the box panel. The wearer answers row
  G9's three checks (the largest box at the top left, the room visible
  between and inside the boxes, the counter advancing) and whether the
  panel went blank in each pause.
* ``camera_l_d4``: step L-D4 on the box panel. The wearer answers where the
  box is: on the bottle, touching it, or off it.
* ``camera_l_d5``: step L-D5 on the box panel. The window shows five
  places in turn as text (the run's cues, still recorded as marks), and at
  each the wearer answers on, touching or off.

Part 2 (the canary and the alignment targets, each with its camera run under
one Start) adds flows here; nothing in part 1 depends on their absence.

Every answer is a button from a closed choice, recorded with the host
monotonic time it was pressed and, for L-D5, the place shown at that moment;
there is no free text anywhere. What the window shows during the run is a
function of the flow, the Start press, the cues the run announced and the
clock: no detection, label, count or other value derived from a camera
frame reaches the window before the run has ended.

The passthrough pages are ``camera_guide``'s: the starting state before
Start ("Colour, stable" or "Something else", the second ending with nothing
launched) and, after the run, the watch for ``watch_seconds`` (10 by
default since the owner's answer of 2026-11-28, 30 for each first displayed
run of a kind, nothing else), answered "Passthrough unchanged" or
"Something changed". A planned headset removal pauses the watch: the
wearer presses that the headset is coming off and that it is back on, and
the countdown stands still in between.
"""
from ..camera import guide as guidance
from ..camera.marks import check_cues
from .contract import HUD_CONFIG

MS = 1_000_000
FLOW_BOXES, FLOW_L_D4, FLOW_L_D5 = FLOWS = ("synthetic_boxes", "camera_l_d4", "camera_l_d5")
WINDOW_SCHEMA_VERSION = 1
WATCH_SECONDS = (10, 30)  # The owner's answer of 2026-11-28: 10 s, and 30 s once for each first run of a kind.
DEFAULT_WATCH_SECONDS = 10
YES, NO = "yes", "no"
ON, TOUCHING, OFF = PLACEMENTS = ("on", "touching", "off")
ANSWER_TEXT = {YES: "Yes", NO: "No", ON: "On the bottle", TOUCHING: "Touching it", OFF: "Off it"}
# Each flow's questions: (id, the words shown, the answers offered).
QUESTIONS = {
    FLOW_BOXES: (("right_way_up", "Is the largest box, wider than tall, at the top left?", (YES, NO)),
                 ("see_through", "Can you see the room between and inside the boxes?", (YES, NO)),
                 ("counter_advances", "After the first pause, does the centre box's counter go up?", (YES, NO)),
                 ("blank_in_each_pause", "Did the panel go blank in each pause?", (YES, NO))),
    FLOW_L_D4: (("box_on_bottle", "Where is the box?", PLACEMENTS),),
    FLOW_L_D5: (("box_on_bottle", "Where is the box?", PLACEMENTS),),
}
# The places of L-D5, as the run's cues: (offset from the first frame in ms, the place). Each place is held about
# fifteen seconds, all five inside the first 80 s of the 90-second run.
L_D5_CUES = ((5_000, "centre"), (20_000, "left"), (35_000, "right"), (50_000, "up"), (65_000, "down"))
PLACE_TEXT = {"centre": "Hold the bottle straight ahead", "left": "Hold the bottle to your left",
              "right": "Hold the bottle to your right", "up": "Hold the bottle up high",
              "down": "Hold the bottle down low"}
PLANS = {
    FLOW_BOXES: ("The headset shows five named boxes on a see-through panel, with pauses in which it goes blank.",
                 "Answer the four questions on the run screen whenever you are sure; you can change an answer.",
                 "Press Stop at any passthrough change, any green input, or if you want to stop."),
    FLOW_L_D4: ("Hold the bottle in front of you. The headset draws a box with a name around it.",
                "Say where the box is with the three buttons, as often as it changes.",
                "Press Stop at any passthrough change, any green input, or if you want to stop."),
    FLOW_L_D5: ("Hold the bottle where the screen says, five places in turn, about fifteen seconds each.",
                "At each place, say where the box is with the three buttons.",
                "Press Stop at any passthrough change, any green input, or if you want to stop."),
}
STEP_OF = {FLOW_BOXES: "L-D3", FLOW_L_D4: "L-D4", FLOW_L_D5: "L-D5"}
FLOW_UNSUPPORTED = "window_flow_unsupported"
# The window's ends, beyond the run's own.
ENDED_BY = (ENDED_RUN, ENDED_STOP, ENDED_CANCEL, ENDED_CLOSED, ENDED_SIGNAL, ENDED_NOT_STARTED, ENDED_HOLD_TIMEOUT) = (
    "run", "stop_button", "cancel_button", "window_closed", "signal", "not_started", "start_hold_timeout")
MAX_ANSWERS = 64  # Answers kept in the report; the count covers them all.
WINDOW_KEYS = ("schema_version", "flow", "step", "confirmation", "starting_state", "notices_shown", "started_ns",
               "ended_by", "start_hold", "cues_shown", "answers", "answers_recorded", "answers_dropped", "final_answers",
               "watch")
WATCH_KEYS = ("seconds", "state", "answer", "confirmed", "paused_ms", "pauses")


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
            return FLOW_L_D5
    raise ValueError(FLOW_UNSUPPORTED)


def cue_arguments(flow):
    """The ``--cue`` arguments the window's flow runs with: L-D5's five places, none for the others."""
    cues = check_cues(L_D5_CUES) if flow == FLOW_L_D5 else ()
    return [f"{offset / 1000:g}:{label}" for offset, label in cues]


def check_watch_seconds(value):
    """``value`` if it is one of ``WATCH_SECONDS``, else ``ValueError``."""
    if type(value) is not int or value not in WATCH_SECONDS:
        raise ValueError(f"--watch-seconds is {' or '.join(str(seconds) for seconds in WATCH_SECONDS)}")
    return value


class Answers:
    """The wearer's answers: every press with its time and, where cues run, the place shown when it was pressed."""

    def __init__(self, flow):
        self.flow = flow
        self.questions = {question: offered for question, _, offered in QUESTIONS[flow]}
        self.recorded, self.dropped, self.final = [], 0, {}
        self.cues = []  # (label, monotonic_ns) as the run announced them.

    def cue(self, label, monotonic_ns):
        self.cues.append((label, monotonic_ns))

    def place(self):
        return self.cues[-1][0] if self.cues else None

    def press(self, question, answer, monotonic_ns):
        """Record one press; ``ValueError`` for a question or an answer outside the flow's closed choices."""
        if question not in self.questions or answer not in self.questions[question] or type(monotonic_ns) is not int:
            raise ValueError("window_answer_invalid")
        place = self.place()
        key = question if self.flow != FLOW_L_D5 else f"{question}_{place or 'before_first_place'}"
        self.final[key] = answer
        if len(self.recorded) >= MAX_ANSWERS:
            self.dropped += 1
            return
        self.recorded.append({"index": len(self.recorded) + 1, "question": question, "answer": answer,
                              "place": place, "monotonic_ns": monotonic_ns})


def watch_block(seconds, *, state, answer=None, confirmed=None, pauses=()):
    """The watch's part of the window block: its length, whether it was held, the answer and the pauses."""
    pauses = [{"off_ns": off, "on_ns": on} for off, on in pauses][:8]
    paused = sum((on - off) for off, on in ((p["off_ns"], p["on_ns"]) for p in pauses) if on is not None)
    return {"seconds": seconds, "state": state, "answer": answer, "confirmed": confirmed,
            "paused_ms": round(paused / MS, 3), "pauses": pauses}


def window_block(flow, answers, *, starting_state, notices_shown, started_ns, ended_by, start_hold, watch,
                 confirmation=guidance.OPERATOR_WINDOW):
    """The report's ``window`` block (``WINDOW_KEYS``): what the window showed, when Start was pressed, the wearer's
    answers with their times, the cues it showed, the start hold and the watch. Closed values and times only."""
    return {"schema_version": WINDOW_SCHEMA_VERSION, "flow": flow, "step": STEP_OF[flow],
            "confirmation": confirmation if started_ns is not None else None, "starting_state": starting_state,
            "notices_shown": list(notices_shown), "started_ns": started_ns, "ended_by": ended_by,
            "start_hold": start_hold,
            "cues_shown": [{"label": label, "monotonic_ns": at} for label, at in answers.cues][:16],
            "answers": list(answers.recorded), "answers_recorded": len(answers.recorded),
            "answers_dropped": answers.dropped, "final_answers": dict(answers.final), "watch": watch}
