"""The app window's words (work-order item L33): its pages, what a run ended with, and what to do next.

The app is step LIVE, camera boxes until the wearer presses Stop or takes the
headset off (``hud/app_window.py``). This module is the part with no Qt in
it. Three rules hold for every text here:

* **Plain words.** No program, option, step or reason name is shown as a
  sentence. What the report calls the cause stands once, small, on the last
  page (``Ending.code``), for the Frame manager.
* **Nothing decided here.** The texts say what the report says. Whether the
  boxes are gone is said only from the run's confirmed cleanup, and a cause
  the report leaves open is worded as open.
* **The notices are not here.** What the wearer consents to before each Start
  is ``camera.confirmation``'s, shown in full and word for word, and changes
  only with the owner's approval.

``PROBLEMS`` maps a cause to two sentences: what happened, and what to do. A
cause is found by its name, or by the longest prefix listed for it; one that is
not listed gets ``UNKNOWN``. ``tests/test_app_window.py`` checks that every
refusal of the scope record, and every named end of a camera run, has its own.
"""
from dataclasses import dataclass
import re

from ..camera import guide as guidance
from ..labels import canonical
from . import display_guide as flows
from .contract import COPIED, COPIED_PICTURES_SECONDS

APP_NAME = "SIGHTCIRCUIT"
TAGLINE = "Neon boxes name what you see: cyan is sure, white is not"  # Their colours: ``box_neon``.
TAGLINE_ONE_COLOUR = "Neon boxes name what you see: all in cyan, sure or not"  # ``--one-colour``, or no pictures between.
HOME_QUESTION = "Does the room look normal: in colour and steady?"
# The wearer's two stops, said where there is time to read them. SteamVR says that the headset is off 5 to 8 s after it
# comes off (``display_guide.REMOVAL_SIGNAL_MS``): a short lift is no stop.
HOME_HINT = "To stop, press Stop or take the headset off for ten seconds. No pictures are saved."
# The headings are drawn from the project's own letters (``app_look``): capitals, digits, space and hyphen.
TITLE_NOTICES = ("THE CAMERA", "THE BOXES")
TITLE_PANEL, TITLE_WATCH, TITLE_BOXES_OFF, TITLE_CONFIRM = "ONE QUESTION", "LOOK AROUND", "BOXES OFF", "PLEASE CONFIRM"
TITLE_DONE, TITLE_NOT_STARTED, TITLE_PROBLEM = "DONE", "NOT STARTED", "PROBLEM"
TITLES = (APP_NAME, *TITLE_NOTICES, TITLE_PANEL, TITLE_WATCH, TITLE_BOXES_OFF, TITLE_CONFIRM, TITLE_DONE,
          TITLE_NOT_STARTED, TITLE_PROBLEM)
# While the run is on, a page has no heading and one line under the dial: the owner asked for as little as possible then.
STARTING = "Getting the camera and the display ready"
# The line on when Stop is urgent stands where it is needed. Nothing the app draws is green, and a box that comes or
# goes is drawn bluer so that it does not look green over the room either (``box_neon``).
RUNNING = "Press Stop at once if the room turns green, grey or black, or freezes."
RUNNING_LEGEND = "BOXES ON"  # In the dial, over the time: what it counts.
STOPPING = "Taking the boxes down. Please wait"
BLANK = "\u00a0"  # A line with nothing on it that keeps its room, so that what stands above it stays where it is.
PANEL = "The app could not confirm that the boxes are gone. Are they gone from your view?"
PANEL_ADVICE = "If you still see them, press No, take the headset off and tell the Frame manager."
ANSWER_IN = "You can answer in {seconds} s"
WATCH = "Does the room look the same as before you started?"
WATCH_COUNTING = "Keep looking around. You can answer when the count reaches zero."
WATCH_BOXES_STILL_THERE = "You still see the boxes. Take the headset off now and tell the Frame manager."
WATCH_COUNTING_STILL_THERE = "One last question comes when the count reaches zero."
WATCH_PAUSED = "The count waits while the headset is off. With the headset on, press Headset is back on."
# The cause of a presence end is not known to be a removal, so the words name both and ask what is true either way.
# The boxes are said to be off only when the run confirmed it.
WATCH_AFTER_PRESENCE_END = ("The headset came off or the camera stopped, so the boxes are off. With the headset on, press "
                            "Headset is back on.")
WATCH_AFTER_PRESENCE_END_UNCONFIRMED = ("The headset came off or the camera stopped. With the headset on, press Headset is "
                                        "back on.")
CONFIRM = "You said the room looks different from before. Is that right?"
NOTHING_NAMED = "Nothing was named this time."
MAX_NAMES = 5  # Names listed on the last page; the rest are counted.


def clock_words(seconds):
    """Elapsed time as a clock face: ``0:07``, ``6:12``, ``30:00``."""
    minutes, rest = divmod(max(0, int(seconds)), 60)
    return f"{minutes}:{rest:02d}"


def do_first(reading, between=" "):
    """What a reading of the headset (``runtime.headset.read``) asks the wearer to do before a start, or nothing."""
    reading = reading if isinstance(reading, dict) else {}
    first = []
    if reading.get("throttled") is True:
        first.append("The headset is hot: rest it off your head first.")
    if reading.get("charger_online") is False:
        first.append("No charger: plug it in first.")
    return between.join(first)


def halves(text, before=0):
    """``text`` in two parts for two columns, cut after a sentence, as even as they come out when ``before``
    characters stand above the first. No word is lost: the two parts with the room between them are the text."""
    cuts = [match.end() for match in re.finditer(r"[.!?]\s+", text)]
    if not cuts:
        return text, ""
    cut = min(cuts, key=lambda at: abs(before + at - (before + len(text)) / 2))
    return text[:cut].rstrip(), text[cut:]


LOW_BATTERY = 20  # Percent.


def strip_items(reading, run_number=None, warnings_only=False):
    """``(items, battery)`` for the strip along the top: ``items`` are ``(words, warn)``, only what is known;
    ``battery`` is its charge from 0 to 1 for the sign beside its number, or None. ``warnings_only``, while a run is
    on: what is as it should be is left out, and there is no sign."""
    reading, items = reading if isinstance(reading, dict) else {}, []
    if run_number is not None and run_number[1] > 1:
        items.append((f"RUN {run_number[0]} OF {run_number[1]}", False))
    if reading.get("throttled") is True:
        items.append(("HEADSET HOT", True))
    if reading.get("charger_online") in (True, False):
        items.append(("CHARGER ON", False) if reading["charger_online"] else ("NO CHARGER", True))
    battery = reading.get("battery_pct")
    if type(battery) in (int, float) and 0 <= battery <= 100:  # What is no charge is not known; NaN is none.
        items.append((f"{'BATTERY ' if warnings_only else ''}{round(battery)} %", battery < LOW_BATTERY))
    else:
        battery = None
    if warnings_only:
        return tuple(item for item in items if item[1]), None
    return tuple(items), None if battery is None else round(battery / 100, 3)


def names_seen(report):
    """What the boxes named, longest on display first: ``Named: bottle, tv, chair and 2 more.``

    From the finished report's ``labels`` block only, so never during a run. The plain name is shown
    (``labels.canonical``); two of the detector's names for one thing are one name here.
    """
    labels = report.get("labels") if isinstance(report.get("labels"), dict) else {}
    seconds = {}
    for row in labels.get("rows") or ():
        shown = row.get("display_seconds") if isinstance(row, dict) else None
        if isinstance(shown, (int, float)) and type(row.get("label")) is str and shown > 0:
            name = canonical(row["label"])
            seconds[name] = seconds.get(name, 0) + shown
    names = sorted(seconds, key=lambda name: (-seconds[name], name))
    if not names:
        return NOTHING_NAMED
    more = len(names) - MAX_NAMES
    return f"Named: {', '.join(names[:MAX_NAMES])}" + (f" and {more} more." if more > 0 else ".")


ASK_AGAIN = "Ask the Frame manager for a new approval."
CHECK_AGAIN = "Ask the Frame manager to check the app."
# An approval serves one start, so another try is the Frame manager's to prepare.
TRY_AGAIN = "Press Close and tell the Frame manager, who can open the app for another try."
OPEN_AGAIN = "To start, ask the Frame manager to open the app again."
_SETTINGS = ("The approval is for other settings than this start uses.", ASK_AGAIN)
_UNREADABLE = ("The approval for this start could not be read.", ASK_AGAIN)
_FILES = ("The app's files are not the ones that were checked.", CHECK_AGAIN)
_CAMERA = ("The camera could not be used, or it stopped.", TRY_AGAIN)
_DISPLAY = ("The part of the app that draws in the headset stopped.", TRY_AGAIN)
_WATCHER = ("The app could not tell whether the headset is on your head, so it did not go on.", CHECK_AGAIN)
_LOST = ("The app lost contact with the part that runs the boxes.", TRY_AGAIN)
UNKNOWN = ("Something went wrong, and the app stopped.", TRY_AGAIN)
APPROVAL = ("There is no valid approval for this start.", ASK_AGAIN)
# Cause -> (what happened, what to do). A key that ends in ``*`` is a prefix.
PROBLEMS = {
    "scope_*": APPROVAL,
    "scope_record_missing": ("There is no approval for this start.", ASK_AGAIN),
    "scope_record_*": _UNREADABLE,
    "scope_record_expired": ("The approval for this session has run out.", ASK_AGAIN),
    "scope_run_would_pass_deadline": ("The approval for this session is about to run out.", ASK_AGAIN),
    "scope_run_id_used": ("This approval was already used for an earlier start.", ASK_AGAIN),
    "scope_step_mismatch": _SETTINGS, "scope_source_mismatch": _SETTINGS, "scope_layout_mismatch": _SETTINGS,
    "scope_region_mismatch": _SETTINGS, "scope_rotation_mismatch": _SETTINGS, "scope_alignment_mismatch": _SETTINGS,
    "scope_presence_watch_mismatch": _SETTINGS, "scope_duration_over_record": _SETTINGS,
    "scope_geometry_mismatch": _SETTINGS,
    "scope_revision_mismatch": _FILES, "scope_manifest_*": _FILES,
    "scope_ledger_unavailable": ("The app could not write down that the approval was used.", CHECK_AGAIN),
    "scope_verification_failed": ("The approval for this start could not be checked.", CHECK_AGAIN),
    "fixed_hud_*": APPROVAL, "camera_display_input_*": APPROVAL,
    "contract_digest_mismatch": _FILES, "unsupported_version": _FILES, "helper_digest_mismatch": _FILES,
    "helper_not_*": _FILES, "helper_inside_work_tree": _FILES, "helper_path_missing": _FILES,
    "helper_*": _CAMERA, "camera_*": _CAMERA, "sdk_error": _CAMERA, "pixel_path_error": _CAMERA, "watchdog": _CAMERA,
    "consumer_stalled": _CAMERA, "camera_busy": ("Something else is using the camera.", TRY_AGAIN),
    "presence_*": _WATCHER,
    "overlay_bridge_*": _DISPLAY, "observed_frame_*": _DISPLAY, "bridge_*": _DISPLAY,
    "overlay_bridge_missing": _FILES,
    "detector_unavailable": ("The part of the app that recognises things could not start.", CHECK_AGAIN),
    "window_worker_*": _LOST,
    guidance.DECLINED: ("You cancelled, so nothing was started.", OPEN_AGAIN),
    guidance.STARTING_STATE_NOT_STABLE: (
        "You said the room does not look normal, so nothing was started.",
        "If it does not come back by itself within a minute, tell the Frame manager. To start later, ask the Frame "
        "manager to open the app again."),
    guidance.HOLD_NOT_RELEASED: ("The Frame manager did not give the go in time, so nothing was started.",
                                 "Ask the Frame manager to open the app again."),
}


def problem(cause):
    """``(what happened, what to do)`` for a cause's name: its own entry, else the longest listed prefix's."""
    if type(cause) is not str:
        return UNKNOWN
    if cause in PROBLEMS:
        return PROBLEMS[cause]
    prefixes = [key[:-1] for key in PROBLEMS if key.endswith("*") and cause.startswith(key[:-1])]
    return PROBLEMS[max(prefixes, key=len) + "*"] if prefixes else UNKNOWN


def cause_of(report):
    """The name closest to the cause in a finished report: the refusal's own, the camera source's, else the reason."""
    def text(block, name):
        value = report.get(block) if block else report
        value = value.get(name) if isinstance(value, dict) else None
        return value if type(value) is str and value else None
    general = ("fixed_hud_", "camera_display_input_", "camera_source_failed", "camera_path_failed")
    reason = text(None, "reason")
    named = [text("command", "refusal"), text("scope_record", "refusal")]
    if reason is None or reason.startswith(general):  # The general reason: what is behind it says more.
        named.append(text("source", "reason"))
    named = [name for name in named if name is not None and name != "scope_revoked"]
    return next((name for name in named if not name.startswith(general)), None) or reason


@dataclass(frozen=True)
class Ending:
    """The last page's words. ``happened`` has a line for each thing there is to say. ``planned``: the run did what it
    was started for, its boxes are confirmed gone and the wearer reported no change, so another start makes sense."""
    title: str
    happened: str
    advice: str
    code: str
    planned: bool


GONE = "The boxes are gone from your view."
NOT_GONE = ("The app could not confirm that the boxes are gone. If you still see them, take the headset off and tell the "
            "Frame manager.")
STILL_THERE = "You said the boxes are still in your view: take the headset off and tell the Frame manager."
OVERRAN = ("The boxes went on past their limit, so the app stopped them.", TRY_AGAIN)
NO_FRAME = ("The time was over before the boxes came on.", TRY_AGAIN)
COMING_ON_SECONDS = 20
KEPT_SHORT = ("for now a run is kept this short.", "")
CHANGED = "You said the room looks different."
CHANGED_ADVICE = "Tell the Frame manager now what changed."


# What the app watches by itself during a run from its icon, and ends the run for (``runtime.run_guard``).
STOPPED_EARLY = {"display_error": "The headset reported a display problem, so the app stopped the run.",
                 "memory": "The headset's free memory fell too far, so the app stopped the run."}
# The same two, when the run was already at its own end.
NOTICED_LATE = {"display_error": "At the very end the headset reported a display problem.",
                "memory": "At the very end the headset's free memory had fallen far."}
REST = "If you like, rest the headset for a few minutes."


def boxes_possible(report):
    """Whether boxes may have been on. The window's own block says it where there is one: a report made in the place of
    a lost or broken one knows of no launch, but the watch was held (``watch.state``)."""
    window = report.get("window") if isinstance(report.get("window"), dict) else {}
    watch = window.get("watch") if isinstance(window.get("watch"), dict) else {}
    state = watch.get("state")
    return flows.display_possible(report) if state is None else state != guidance.WATCH_NOT_STARTED


def kept_short(report, seconds):
    """Whether the run ended before the time it was given because its pictures went as copies (item L42). ``seconds`` is
    how long the boxes were on; they come on some seconds after the run's time has begun (``COMING_ON_SECONDS``)."""
    def block(within, name):
        return within.get(name) if isinstance(within.get(name), dict) else {}
    given = block(report, "config").get("seconds")
    way = block(block(block(report, "bridge"), "final_report"), "pictures").get("way")
    return (report.get("reason") == "output_bound" and way == COPIED and type(given) in (int, float)
            and given > COPIED_PICTURES_SECONDS and seconds is not None and seconds < given - COMING_ON_SECONDS)


def ending(report, seconds=None):
    """The ``Ending`` for a finished report. ``seconds`` is how long the boxes were on, by the window's clock.

    "The boxes are gone" is said of boxes that came on (``first_presented_ns``: the camera's first frame was taken)
    and that the run's cleanup confirms are down.
    """
    status, reason = report.get("status"), report.get("reason")
    code = ", ".join(dict.fromkeys(str(name) for name in (status, reason, cause_of(report)) if name))
    if not boxes_possible(report):
        if status == "cancelled":
            return Ending(TITLE_NOT_STARTED, "The app was told to close, so nothing was started.", OPEN_AGAIN, code, False)
        happened, advice = problem(cause_of(report))
        said = "nothing was started" in happened
        return Ending(TITLE_NOT_STARTED, happened if said else f"{happened}\nNothing was started.", advice, code, False)
    window = report.get("window") if isinstance(report.get("window"), dict) else {}
    watch = window.get("watch") if isinstance(window.get("watch"), dict) else {}
    shown = window.get("first_presented_ns", True) is not None
    after = "" if not seconds or seconds < 1 else f" after {flows.limit_words(int(seconds))}"
    planned = clean = flows.cleanup_confirmed(report)
    advice, title = "", TITLE_DONE if clean else TITLE_PROBLEM
    overran = status == "cancelled" and window.get("ended_by") == flows.ENDED_UNRESPONSIVE
    ended_by = window.get("ended_by")
    ended_by = ended_by if ended_by in ("stop_button", "window_closed", *STOPPED_EARLY) else reason
    # Stop had to be said twice (SIGTERM).
    slow = status == "cancelled" and ended_by in ("stop_button", *STOPPED_EARLY) and ended_by != reason
    if ended_by in STOPPED_EARLY and status == "cancelled":
        happened, advice = STOPPED_EARLY[ended_by], REST
        if not shown and clean:
            happened += " No boxes were shown."
        if slow:
            happened, advice, planned = f"{happened} It took longer than it should.", TRY_AGAIN, False
    elif status == "completed" and shown and kept_short(report, seconds):
        happened, advice = f"The boxes stopped by themselves{after}: {KEPT_SHORT[0]}", KEPT_SHORT[1]
    elif status == "completed" and shown:
        happened = f"The boxes stopped by themselves{after}, as set."
    elif status == "presence_ended":
        happened = (f"The boxes stopped{after}: the headset came off or the camera stopped." if shown else
                    "The headset came off or the camera stopped before the boxes came on.")
    elif status == "cancelled" and not overran:
        happened = {("stop_button", True): f"You stopped the boxes{after}.",
                    ("stop_button", False): "You pressed Stop before the boxes came on.",
                    ("window_closed", True): f"You closed the app{after}, so the boxes stopped.",
                    ("window_closed", False): "You closed the app before the boxes came on."}.get(
                        (ended_by, shown), f"The app was told to close{after}, so the boxes stopped." if shown else
                        "The app was told to close before the boxes came on.")
        if slow:
            happened, advice = f"{happened} It took longer than it should.", TRY_AGAIN
        planned = clean and ended_by == "stop_button" and not slow
    else:  # A fault; a run that the window had to stop past its limit; a run whose time was over with no frame.
        happened, advice = (OVERRAN if overran else NO_FRAME if status == "completed" else problem(cause_of(report)))
        title, planned = TITLE_PROBLEM, False
        if not shown and clean and status != "completed":
            happened += " No boxes were shown."
    parts = [happened]
    if not clean:
        parts.append(STILL_THERE if window.get("panel_gone") == flows.NO else NOT_GONE)
    elif shown:
        parts.append(GONE)
    if watch.get("answer") == guidance.PASSTHROUGH_CHANGED:
        parts.append(CHANGED)
        title, advice, planned = TITLE_PROBLEM, CHANGED_ADVICE, False
    return Ending(title, "\n".join(parts), advice, code, planned)


# Why the last page offers no further start, by name (``runtime.headset.again_refusal`` and the command's runs), as the
# line under the result. ``RESTING`` ones can clear by themselves: the page keeps looking, and offers it then.
AGAIN_REFUSED = {
    "no_further_approval": "To start again, ask the Frame manager.",
    "run_not_as_planned": "",
    "view_not_confirmed": "To start again, ask the Frame manager.",
    "report_not_saved": "The record of this run could not be saved. Tell the Frame manager.",
    "report_place_taken": "The app has nowhere to save another run. To start again, ask the Frame manager.",
    "next_run_not_prepared": "The app could not prepare another run. To start again, ask the Frame manager.",
    "steamvr_restarted": "SteamVR has restarted since the app opened. Tell the Frame manager.",
    "steamvr_not_read": "The app could not check SteamVR. To start again, ask the Frame manager.",
    "headset_throttled": "The headset is hot and has slowed down. Let it rest off your head; Start again comes back "
                         "when it has cooled.",
    "charger_off": "The charger is not connected. Start again comes back when it is.",
}
RESTING = ("headset_throttled", "charger_off")


def start_words(refusal, reading):
    """Why Start is held on the last page before it (``Config.ready``), for its line."""
    if refusal in RESTING:
        return do_first(reading)  # As Home says it.
    return {"steamvr_restarted": AGAIN_REFUSED["steamvr_restarted"],
            "steamvr_not_read": "The app could not check SteamVR. Tell the Frame manager."}.get(refusal, " ".join(UNKNOWN))


def again_words(refusal):
    """The line for a refused further start: its own sentence, or the approval's (``PROBLEMS``)."""
    if refusal in AGAIN_REFUSED:
        return AGAIN_REFUSED[refusal]
    return " ".join(problem(refusal))


# ---- the launch screen (work-order item L45) ------------------------------------------------------------------------
# The owner's decision of 2026-12-27: their press on Start approves the run, and these two lines, in full on the page
# with Start, stand in place of the notices' pages. They are ``camera.confirmation.LAUNCH_NOTICE`` and change only with
# the owner's approval.
LAUNCH_SLOGAN = "SEE IT.  NAME IT."
TITLE_READY, TITLE_NICE, TITLE_KNOWS, TITLE_STOPPED = "GET READY", "NICE RUN", "IT KNOWS", "STOPPED EARLY"
PRESS_START, PLAY_AGAIN, QUIT, NOT_NORMAL, BACK = "PRESS START", "YES, PLAY AGAIN", "YES, QUIT", "NO", "BACK"
CHECKING = "CHECKING"  # The first of the steps while it is under way.
READY_STEPS = ("CHECKED", "CAMERA", "BOXES")  # As the run comes up: lit what is done, half lit what is under way.
CANCEL, LEAVE, KINDS = "CANCEL", "QUIT", "KINDS OF THINGS"
ROOM_QUESTION = "Does the room look normal?"
END_QUESTION = f"{GONE}\n{ROOM_QUESTION}"
STOPPED_QUESTION = f"The camera and the boxes are off.\n{REST}\n{ROOM_QUESTION}"  # After a line of ``STOPPED_EARLY``.
AFTER_CRASH = "SteamVR stopped during the last run. Press Stop at once if the view changes."
AFTER_LOST = "The last run ended without a report. Press Stop at once if the view changes."
OPEN_RUN = "OPEN"
# How the boxes glide, as ``(large, small, value)``: ``--glide``, how many times the usual softness. The first is the one
# the app starts with (the owner after session 7, 2027-01-01, E124: "Snappy was the best").
MOVES = (("SNAPPY", "quick", 0.5), ("SMOOTH", "softer", 1.0), ("DREAMY", "soft, trails behind", 2.0))
TIMES = (100, 300, 600, 1800)  # Seconds; the last is the open run, the longest that step LIVE allows.
# In the app that the wearer opens and starts themselves nobody else has to: what the pages say to do, in its own words.
_OPEN_IT_AGAIN = "Press Close, then open the app again."
OWN_START = {AGAIN_REFUSED["steamvr_restarted"]: "SteamVR has restarted since the app opened. " + _OPEN_IT_AGAIN,
             "Ask the Frame manager to open the app again.": _OPEN_IT_AGAIN, TRY_AGAIN: "Press Close, then open the app again for another try.", OPEN_AGAIN: _OPEN_IT_AGAIN,
             ASK_AGAIN: _OPEN_IT_AGAIN, "To start again, ask the Frame manager.": _OPEN_IT_AGAIN,
             "If it does not come back by itself within a minute, tell the Frame manager. To start later, ask the Frame "
             "manager to open the app again.": "If it does not come back by itself within a minute, tell the Frame manager."}
# Why a press on Start did nothing, on the launch screen, which has its own Quit and whose next press makes a new approval.
_ONCE_MORE = "Press Start once more; if it stays so, tell the Frame manager."
_TOO_QUICK = "That was too quick for the app. Press Start once more."
DISPLAY_RESTS = "The display had a problem and rests now. Start lights up again within two minutes."
START_REFUSED = {"display_rests": DISPLAY_RESTS,
                 "steamvr_restarted": "SteamVR has restarted since the app opened. Press Quit and open the app again.",
                 "steamvr_not_read": "The app could not check SteamVR. Press Quit and open the app again.",
                 "headset_throttled": "The headset is hot. Rest it off your head until it has cooled.",
                 "report_place_taken": _TOO_QUICK, "scope_record_path_invalid": _TOO_QUICK}
NOT_READY = f"The app could not get the run ready. {_ONCE_MORE}"


def time_choices(longest):
    """The launch screen's times up to ``longest`` seconds, as ``(large, small, seconds)``."""
    named = {100: ("100 SEC", "quick look"), 300: ("5 MIN", ""), 600: ("10 MIN", ""),
             1800: (OPEN_RUN, "30 min at most")}
    return tuple((*named[seconds], seconds) for seconds in TIMES if seconds <= longest)


def start_refused(name):
    """Why Start did nothing, in a sentence or two: what is wrong with the app's files or its watcher by its own name;
    anything else as what it is to the wearer, a run that could not be made ready."""
    if name in START_REFUSED:
        return START_REFUSED[name]
    happened, advice = problem(name)
    return f"{happened} {advice}" if advice == CHECK_AGAIN else NOT_READY


def own_start(text):
    """``text`` with what it asks of the Frame manager put as what the wearer can do."""
    for asked, own in OWN_START.items():
        text = text.replace(asked, own)
    return text


def seen_longest(report, most=5):
    """``(how many different things were named, [(name, seconds), ...])``, the longest shown first."""
    labels = report.get("labels") if isinstance(report, dict) and isinstance(report.get("labels"), dict) else {}
    seconds = {}
    for row in labels.get("rows") or ():
        shown = row.get("display_seconds") if isinstance(row, dict) else None
        if isinstance(shown, (int, float)) and type(row.get("label")) is str and shown > 0:
            seconds[canonical(row["label"])] = seconds.get(canonical(row["label"]), 0) + shown
    ranked = sorted(seconds.items(), key=lambda item: (-item[1], item[0]))
    return len(ranked), ranked[:most]
