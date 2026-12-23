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

from ..camera import guide as guidance
from ..labels import canonical
from . import display_guide as flows

APP_NAME = "SIGHTCIRCUIT"
TAGLINE = "Boxes and names around the things you look at"
HOME_QUESTION = "Does the room look normal: in colour and steady?"
HOME_HINT = "Stop, or take the headset off, whenever you like. No pictures are saved."
# The headings are drawn from the project's own letters (``app_look``): capitals, digits, space and hyphen.
TITLE_NOTICES = ("THE CAMERA", "THE BOXES")
TITLE_STARTING, TITLE_RUNNING, TITLE_STOPPING = "STARTING", "BOXES ON", "STOPPING"
TITLE_PANEL, TITLE_WATCH, TITLE_BOXES_OFF, TITLE_CONFIRM = "ONE QUESTION", "LOOK AROUND", "BOXES OFF", "PLEASE CONFIRM"
TITLE_DONE, TITLE_NOT_STARTED, TITLE_PROBLEM = "DONE", "NOT STARTED", "PROBLEM"
TITLES = (APP_NAME, *TITLE_NOTICES, TITLE_STARTING, TITLE_RUNNING, TITLE_STOPPING, TITLE_PANEL, TITLE_WATCH,
          TITLE_BOXES_OFF, TITLE_CONFIRM, TITLE_DONE, TITLE_NOT_STARTED, TITLE_PROBLEM)
STARTING = "Getting the camera and the display ready"
RUNNING = "Look around. Press Stop, or take the headset off, when you have had enough."
RUNNING_LIMIT = "It stops by itself after {limit}."
STOPPING = "Taking the boxes down. Please wait"
PANEL = "The app could not confirm that the boxes are gone. Are they gone from your view?"
WATCH = "Does the room look the same as before you started?"
WATCH_COUNTING = "Keep looking around until the count reaches zero."
WATCH_PAUSED = "The count waits while the headset is off. Put it back on, then press the button."
# The cause of a presence end is not known to be a removal, so the words name both and ask what is true either way.
WATCH_AFTER_PRESENCE_END = ("The headset came off or the camera stopped, so the boxes are off. If the headset is off, "
                            "put it back on, then press the button.")
CONFIRM = "You said the room looks different from before. Is that right?"
NOTHING_NAMED = "Nothing was named this time."
MAX_NAMES = 5  # Names listed on the last page; the rest are counted.


def clock_words(seconds):
    """Elapsed time as a clock face: ``0:07``, ``6:12``, ``30:00``."""
    minutes, rest = divmod(max(0, int(seconds)), 60)
    return f"{minutes}:{rest:02d}"


def headset_line(reading):
    """Home's line on the headset, from ``runtime.headset.read``: only what could be read, and what to do about it."""
    if not isinstance(reading, dict):
        return ""
    parts = []
    if reading.get("charger_online") is False:
        parts.append("The charger is not connected: plug it in first.")
    elif reading.get("charger_online") is True:
        parts.append("Charger connected.")
    battery = reading.get("battery_pct")
    if type(battery) in (int, float):
        parts.append(f"Battery {round(battery)} %.")
    if reading.get("throttled") is True:
        parts.append("The headset is hot and has slowed down: let it rest first.")
    return " ".join(parts)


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
TRY_AGAIN = "You can try once more. If it happens again, tell the Frame manager."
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
    guidance.DECLINED: ("You pressed Cancel, so nothing was started.", ""),
    guidance.STARTING_STATE_NOT_STABLE: (
        "You said the room does not look normal, so nothing was started.",
        "If it does not come back by itself within a minute, tell the Frame manager."),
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
    """The last page's words. ``planned``: the run did what it was started for and its boxes are confirmed gone, so
    another start makes sense."""
    title: str
    happened: str
    advice: str
    code: str
    planned: bool


GONE = "The boxes are gone from your view."
NOT_GONE = ("The app could not confirm that the boxes are gone. If you still see them, take the headset off and tell the "
            "Frame manager.")


def ending(report, seconds=None):
    """The ``Ending`` for a finished report. ``seconds`` is how long the boxes were on, by the window's clock."""
    status, reason = report.get("status"), report.get("reason")
    after = "" if not seconds or seconds < 1 else f" after {flows.limit_words(int(seconds))}"
    clean = flows.cleanup_confirmed(report)
    title, gone = (TITLE_DONE, GONE) if clean else (TITLE_PROBLEM, NOT_GONE)
    code = ", ".join(dict.fromkeys(str(name) for name in (status, reason, cause_of(report)) if name))
    if status == "completed":
        return Ending(title, f"The boxes stopped by themselves{after}, as set. {gone}", "", code, clean)
    if status == "presence_ended":
        return Ending(title, f"The boxes stopped{after}: the headset came off or the camera stopped. {gone}", "",
                      code, clean)
    if status == "cancelled" and flows.display_possible(report):
        happened = {"stop_button": f"You stopped the boxes{after}.",
                    "window_closed": f"You closed the app{after}, so the boxes stopped."}.get(
                        reason, f"The app was told to close{after}, so the boxes stopped.")
        return Ending(title, f"{happened} {gone}", "", code, clean and reason == "stop_button")
    if status == "cancelled":
        return Ending(TITLE_NOT_STARTED, "The app was told to close, so nothing was started.", "", code, False)
    happened, advice = problem(cause_of(report))
    if flows.display_possible(report):
        return Ending(TITLE_PROBLEM, f"{happened} {gone}", advice, code, False)
    said = "nothing was started" in happened
    return Ending(TITLE_NOT_STARTED, happened if said else f"{happened} Nothing was started.", advice, code, False)


# Why the last page offers no further start, by name (``runtime.headset.again_refusal`` and the command's runs), as the
# line under the result. ``RESTING`` ones can clear by themselves: the page keeps looking, and offers it then.
AGAIN_REFUSED = {
    "no_further_approval": "To start again, ask the Frame manager.",
    "run_not_as_planned": "",
    "view_not_confirmed": "Tell the Frame manager what changed.",
    "report_not_saved": "The record of this run could not be saved. Tell the Frame manager.",
    "steamvr_restarted": "SteamVR restarted during this run. Tell the Frame manager before you start again.",
    "steamvr_not_read": "The app could not check SteamVR. To start again, ask the Frame manager.",
    "headset_throttled": "The headset is hot and has slowed down. Let it rest off your head; Start again comes back "
                         "when it has cooled.",
    "charger_off": "The charger is not connected. Start again comes back when it is.",
}
RESTING = ("headset_throttled", "charger_off")


def again_words(refusal):
    """The line for a refused further start: its own sentence, or the approval's (``PROBLEMS``)."""
    if refusal in AGAIN_REFUSED:
        return AGAIN_REFUSED[refusal]
    return " ".join(problem(refusal))
