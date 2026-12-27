"""The informed start of the camera commands: the notices on the operator's terminal and the typed answer.

``camera_guide`` shows the same export notice in its window, without the
closing instruction to type (``export_notice_body``), above a Start button;
its click is recorded as ``operator_window``.

Shared by ``camera_recognize`` and ``camera_hud`` so that neither command
imports the other. Owner decision 2026-11-09 (and decision 8 of 2026-11-16:
one typed start per launch): the command prints the notices on its terminal,
requires an interactive stdin and the operator's exact typed ``yes``, and
only then starts the run. No flag, variable or piped text stands in for the
answer.

The typed answer starts a run and does nothing else. It is not an approval,
it creates no scope record and it opens no gate: a display run still needs a
one-run scope record that verifies (``runtime/scope.py``), and is refused
without one whatever was typed.
"""
import sys

from . import contract

CONFIRMATION_ANSWER = "yes"
OPERATOR_TERMINAL = "operator_terminal"  # A report's ``confirmation`` once the operator typed the answer here.
# A report's ``confirmation`` once the wearer clicked Start in ``camera_guide``'s window, under the same notice
# (owner decision 2026-11-19, "Yes, tap to start"). The typed answer stays for the terminal commands.
OPERATOR_WINDOW = "operator_window"
TYPED_CLOSING = f" Type {CONFIRMATION_ANSWER} to continue."  # How ``contract.EXPORT_NOTICE`` ends.
# What a display run adds to the helper's export notice (owner decision 14, 2026-11-16: camera-derived labels
# and arrows may be shown to the wearer during attended, bounded runs).
DISPLAY_NOTICE = (
    "camera_hud: shows the names of detected objects, with approximate arrows if asked, on a small tile at the "
    "edge of the view in the headset, for the bounds shown below. A name is taken down about one second after "
    "the camera frame it came from unless a newer frame shows it again. The tile shows no camera image. The command saves no image; its report holds "
    "counts, labels, timings and format metadata, printed on this terminal and written to a file only if you named "
    "--report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough change, any green input, or when the wearer "
    "asks. Typing yes starts this one run; it is not an approval and creates no scope record.")
# The same for a run on the box panel (work-order item B5): what the wearer will see is a box and a name over the
# scene, not a tile at the edge. The owner accepted this wording as it stands on 2026-11-25 (owner decision C of
# item B5, relayed by the coordinator: "Yes, accept it"); ``tests/test_camera_hud_command.py`` pins it sentence
# for sentence, so a change to it is a change the owner is asked about.
BOX_DISPLAY_NOTICE = (
    "camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle of the "
    "view in the headset, for the bounds shown below. A box sits on its object only while the head is still; it "
    "trails when the head turns. A box is taken down about one second after the camera frame it came from unless "
    "a newer frame shows it again. The panel shows no camera image. The command saves no image; its report holds "
    "counts, labels, timings and format metadata, printed on this terminal and written to a file only if you named "
    "--report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough change, any green input, or when the wearer "
    "asks. Typing yes starts this one run; it is not an approval and creates no scope record.")
# The synthetic boxes on the panel (work-order item B5): what the wearer will see is the orientation scene. The
# owner accepted this wording on 2026-11-25 with one sentence changed, relayed by the coordinator ("Yes, with the
# clearer sentence"): "The largest box, which is wider than tall, should appear at the top left." in place of
# "The largest box, wider than tall, is the picture's top left." ``tests/test_camera_hud_command.py`` pins it
# sentence for sentence, so a change to it is a change the owner is asked about.
SYNTHETIC_BOXES_NOTICE = (
    "camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in the "
    "headset, for the bounds shown below. In any scheduled pause the panel must go blank within about a second. "
    "The largest box, which is wider than tall, should appear at the top left. No camera is opened and "
    "nothing is detected. Nothing is saved but the report of counts and timings, printed on this terminal and written to a "
    "file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough change, any green input, or when the "
    "wearer asks. Typing yes starts this one run; it is not an approval and creates no scope record.")
# The alignment targets on the panel (work-order item B4, owner decision of 2026-11-28, "Yes go with B"): what
# the wearer will see is one plain target box at a time. Approved by the owner as written on 2026-11-30;
# ``tests/test_synthetic_targets.py`` pins it sentence for sentence, so a change to it is a change the owner is
# asked about.
SYNTHETIC_TARGETS_NOTICE = (
    "camera_hud --synthetic-targets: shows one target box at a time on a transparent panel in the middle of the "
    "view in the headset, for the bounds shown below: centre, left, right, up, down, a few seconds each, then "
    "again after a pause in which the panel must go blank within about a second. The wearer holds the bottle in "
    "the box, nearer or farther until it just fills the box from top to bottom, and moves it when the box moves. "
    "The boxes are drawn here and come from no camera: no camera is opened by this command and nothing is detected. Nothing is saved but the "
    "report of counts and timings, printed on this terminal and written to a file only if you named --report. "
    "The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks. Typing yes starts this "
    "one run; it is not an approval and creates no scope record.")
# The canary's public picture on the panel (work-order item L21, owner decision of 2026-11-28, "Yes, record and
# notice (Recommended)"): what the wearer will see is an opaque picture over the middle of the view. Approved by
# the owner as written on 2026-11-30; ``tests/test_synthetic_picture.py`` pins it sentence for sentence, so a
# change to it is a change the owner is asked about.
SYNTHETIC_PICTURE_NOTICE = (
    "camera_hud --synthetic-picture: shows a public test picture on a panel in the middle of the view in the "
    "headset, for the bounds shown below, and the picture is gone about a second after its updates stop, at the "
    "end or in any scheduled pause. The picture is opaque and covers the middle of the view, about 62 degrees "
    "wide, so the wearer sits for this run. It is a public test picture from the project's evaluation set and "
    "comes from no camera: no camera is opened by this command and nothing is detected. Nothing is saved but the "
    "report of counts, timings and which picture was shown, printed on this terminal and written to a file only "
    "if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough change, any green "
    "input, or when the wearer asks. Typing yes starts this one run; it is not an approval and creates no scope "
    "record.")
# The app's launch screen (work-order item L45): these two lines, on the page with Start, in place of the export notice's
# and the box notice's pages. The owner read both on a drawing of the page and approved them with it on 2026-12-27
# ("Yes"); ``tests/test_app_launch.py`` pins them, so a change is a change the owner is asked about.
LAUNCH_NOTICE = ("To stop: press Stop, or take the headset off for ten seconds.",
                 "The camera is on while boxes are on. No pictures are saved.")
SYNTHETIC_NOTICE = (
    "camera_hud --synthetic-rows: shows a counter row on a small tile at the edge of the view in the headset, "
    "for the bounds shown below. In any scheduled pause the tile must go blank within about a second. "
    "No camera is opened and nothing is detected. Nothing is saved but the report of counts and timings, printed "
    "on this terminal and written to a file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough "
    "change, any green input, or when the wearer asks. Typing yes starts this one run; it is not an approval "
    "and creates no scope record.")


def export_notice_body():
    """``contract.EXPORT_NOTICE`` without its closing instruction to type the answer, for a window with a Start button.

    Derived from the constant, never a second copy: a notice that no longer
    ends with ``TYPED_CLOSING`` is a ``ValueError``, so the window cannot show
    a text that has drifted from the contract's.
    """
    if not contract.EXPORT_NOTICE.endswith(TYPED_CLOSING):
        raise ValueError("the export notice no longer ends with its typed-answer instruction")
    return contract.EXPORT_NOTICE[:-len(TYPED_CLOSING)]


def confirm(notices, bounds, *, stdin=None, output=None):
    """Print ``notices`` and the ``bounds`` line, then read the typed answer; ``None`` when confirmed.

    Everything goes to ``output`` (stderr, never the report stream); the
    answer is read from ``stdin``, which must be an interactive terminal,
    and must be exactly ``yes``. Otherwise the named refusal:
    ``confirmation_requires_terminal`` (nothing is printed),
    ``confirmation_unavailable`` (end of input) or ``confirmation_declined``.
    """
    stdin = sys.stdin if stdin is None else stdin
    output = sys.stderr if output is None else output
    try:
        interactive = stdin.isatty()
    except (AttributeError, ValueError):
        interactive = False
    if not interactive:
        return "confirmation_requires_terminal"
    for notice in notices:
        output.write(notice + "\n")
    output.write(f"Bounds: {bounds}\nType {CONFIRMATION_ANSWER} to continue: ")
    output.flush()
    answer = stdin.readline()
    if not answer:
        return "confirmation_unavailable"
    return None if answer.rstrip("\r\n \t") == CONFIRMATION_ANSWER else "confirmation_declined"


def camera_bounds(limits, cameras):
    """A camera run's bounds line, as the terminal and the headset window show it."""
    return (f"{limits['max_frames']} frames, {limits['max_seconds']} seconds, {limits['fps']} frames a "
            f"second, cameras {','.join(str(index) for index in cameras)}.")


def synthetic_bounds(seconds, hz, *, picture=None, stops=None):
    """A synthetic run's bounds line; ``picture`` (a seed image id) and ``stops`` named when given."""
    shown = "" if picture is None else f", picture {picture}"
    paused = "" if stops is None else f", {stops} scheduled pause{'' if stops == 1 else 's'}"
    return f"{seconds} seconds, {hz} updates a second{shown}{paused}, no camera."


def confirm_on_terminal(limits, cameras, *, stdin=None, output=None, notices=()):
    """The informed start of a camera run: the helper's export notice (``contract.EXPORT_NOTICE``, verbatim),
    then ``notices`` (a display run's), the run's bounds and the typed answer, as ``confirm``."""
    return confirm((contract.EXPORT_NOTICE, *notices), camera_bounds(limits, cameras), stdin=stdin, output=output)


def confirm_synthetic_rows(seconds, hz, *, stdin=None, output=None, notice=SYNTHETIC_NOTICE, picture=None,
                           stops=None):
    """The informed start of a synthetic run (rows, or boxes with ``notice``): its notice, its bounds and the
    typed answer; no camera. ``picture`` (a seed image id) and ``stops`` (the scheduled pauses), when given,
    are named in the bounds line: the canary's run says which picture it shows and how often it pauses."""
    return confirm((notice,), synthetic_bounds(seconds, hz, picture=picture, stops=stops), stdin=stdin,
                   output=output)


# ---- the headset window's variants (work-order item L20) --------------------------------------------------------------
# The window shows every notice the terminal prints, in full, with only the keyboard wording replaced: pressing Stop
# for Ctrl-C, pressing Start for typing yes. The terminal's notices stay exactly as they are; these are derived from
# them sentence by sentence (``window_notice``), so the two cannot drift apart in anything else. Approved by the owner
# on 2026-11-30 (``docs/poc-scope.md``, "Notice wordings approved"); ``tests/test_display_window.py`` pins every variant sentence for sentence.
TERMINAL_STOP = "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks."
WINDOW_STOP = "Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks."
TERMINAL_START = "Typing yes starts this one run; it is not an approval and creates no scope record."
WINDOW_START = "Pressing Start starts this one run; it is not an approval and creates no scope record."
TERMINAL_EXPORT_CLOSING = TYPED_CLOSING.strip()  # The export notice's last sentence: "Type yes to continue."
WINDOW_EXPORT_CLOSING = "Press Start to continue."
WINDOW_EXPORT_CLOSING_NEXT = "Press Next to read the next page."  # When the export notice is not the last page.


def window_notice(notice, *, last=True):
    """``notice`` as the headset window shows it: the keyboard sentences replaced, nothing else changed.

    A display notice must hold the terminal's Stop and Start sentences exactly
    once each, and the helper's export notice its typed closing, else
    ``ValueError``: a notice whose keyboard wording moved is not shown in a
    window with words that no longer say what the window does. ``last`` says
    whether the notice is on the page with Start; the export notice, shown
    first, ends with Next when another page follows it.
    """
    if notice == contract.EXPORT_NOTICE:
        if not notice.endswith(TYPED_CLOSING):
            raise ValueError("the export notice no longer ends with its typed-answer instruction")
        return notice[:-len(TYPED_CLOSING)] + " " + (WINDOW_EXPORT_CLOSING if last else WINDOW_EXPORT_CLOSING_NEXT)
    if notice.count(TERMINAL_STOP) != 1 or notice.count(TERMINAL_START) != 1:
        raise ValueError("the notice no longer holds the terminal's Stop and Start sentences once each")
    return notice.replace(TERMINAL_STOP, WINDOW_STOP).replace(TERMINAL_START, WINDOW_START)


# ---- the paired window's last page (work-order item L20, part 2) ----------------------------------------------------
# Approved by the owner on 2026-12-01 ("Yes, approve them (Recommended)"; the scope row "The paired page of the
# canary and the alignment targets by window (2026-12-01)"), as the coordinator put it with PR #142's pages. The
# canary and the targets by window
# put a camera run without display beside the display under one Start, so three sentences of the display's approved
# notice, shown on the page in front of that Start, would be false of what Start does: that no camera is opened, that
# nothing but this run's report is saved, and that Start starts this one run. ``paired_window_notice`` derives the
# page from the approved notice's window variant by replacing exactly those three sentences, found by how they begin,
# never from a second copy of the notice; every other sentence stays word for word. ``paired_bounds`` is the page's
# bounds line. ``tests/test_paired_window.py`` pins both pages sentence for sentence.
PAIRED_START = {
    "picture": ("Pressing Start starts this run and, once the picture is up, the camera run; it is not an approval "
                "and creates no scope record."),
    "targets": ("Pressing Start starts this run and, once the first box is up, the camera run; it is not an approval "
                "and creates no scope record."),
}
PAIRED_CAMERA = {
    "picture": ("It is a public test picture from the project's evaluation set and comes from no camera. A camera run "
                "of the kind the previous page calls a recognition command runs beside it: it starts once the picture "
                "is up, shows nothing in the headset, and nothing it detects is shown in this window until both runs "
                "have ended."),
    "targets": ("The boxes are drawn here and come from no camera. A camera run of the kind the previous page calls a "
                "recognition command runs beside it: it starts once the first box is up, shows nothing in the "
                "headset, and nothing it detects is shown in this window until both runs have ended."),
}
PAIRED_SAVED = {
    "picture": ("Nothing is saved but two reports: this run's report of counts, timings and which picture was shown, "
                "together with any counts worked out from the camera run, printed on this terminal and written to "
                "the file you named with --report; and the camera run's report, as the previous page describes it "
                "for a recognition command, written to the file you named with --camera-report."),
    "targets": ("Nothing is saved but two reports: this run's report of counts and timings, together with any "
                "alignment result worked out from the two runs, printed on this terminal and written to the file you "
                "named with --report; and the camera run's report, as the previous page describes it for a "
                "recognition command, written to the file you named with --camera-report."),
}
# What none of the page may still say once the three sentences are replaced: a notice punctuated otherwise (say
# "... no camera. No camera is opened ...") would leave part of a replaced sentence behind, so it is refused.
PAIRED_LEFT_OVER = ("no camera is opened", "opens no camera", "nothing is detected", "nothing is saved but the report",
                    "only if you named", "this one run")
# The sentence each replacement takes the place of, by how it begins in the approved notice.
PAIRED_REPLACED = {"picture": ("It is a public test picture", "Nothing is saved but"),
                   "targets": ("The boxes are drawn here", "Nothing is saved but")}


def paired_window_notice(notice):
    """The paired window's last page for ``notice`` (``SYNTHETIC_PICTURE_NOTICE`` or ``SYNTHETIC_TARGETS_NOTICE``):
    its window variant with the camera sentence, the saving sentence and the Start sentence replaced, each found
    exactly once, else ``ValueError``. Approved by the owner on 2026-12-01 (see above)."""
    kind = {SYNTHETIC_PICTURE_NOTICE: "picture", SYNTHETIC_TARGETS_NOTICE: "targets"}.get(notice)
    if kind is None:
        raise ValueError("only the canary's and the targets' notices have a paired page")
    return paired_page(notice, kind)


def paired_page(notice, kind):
    """The derivation itself, for ``kind`` ``picture`` or ``targets`` (``paired_window_notice`` passes only the two
    approved notices; the checks take any text, so that a notice worded otherwise is refused, not half replaced)."""
    text = window_notice(notice)
    sentences = text.split(". ")
    for start, new in zip(PAIRED_REPLACED[kind], (PAIRED_CAMERA[kind], PAIRED_SAVED[kind])):
        found = [index for index, sentence in enumerate(sentences) if sentence.startswith(start)]
        if len(found) != 1:
            raise ValueError(f"the notice no longer holds one sentence beginning {start!r}")
        sentences[found[0]] = new.removesuffix(".")
    text = ". ".join(sentences)
    if text.count(WINDOW_START) != 1:
        raise ValueError("the notice no longer holds the window's Start sentence once")
    text = text.replace(WINDOW_START, PAIRED_START[kind])
    left = [phrase for phrase in PAIRED_LEFT_OVER if phrase in text.lower()]
    if left:
        raise ValueError(f"part of a replaced sentence is left on the page: {left[0]!r}")
    return text


def paired_bounds(display_bounds, camera_bounds_line):
    """The paired page's bounds line: the display's (``synthetic_bounds``, without its ", no camera") and the camera
    run's (``camera_bounds``). Approved by the owner with the page (2026-12-01)."""
    if not display_bounds.endswith(", no camera."):
        raise ValueError("the display's bounds line no longer ends with its camera clause")
    return (f"Bounds of this run: {display_bounds.removesuffix(', no camera.')}. Bounds of the camera run beside it, "
            f"without display: {camera_bounds_line}")
