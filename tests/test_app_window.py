"""The app's own window (work-order item L33): its words, its look, its readings, its pages and Start again.

Cloud checks only: offscreen windows with a scripted worker, a made-up ``/proc``
and ``/sys``, a fixture checkout. Nothing here reaches a device. What the app
shares with the test procedures' windows (the run, Stop, the watch, the report)
``tests/test_display_window.py`` drives on the app's window too.
"""
import contextlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import threading
import time
import unittest
from unittest import mock

from sightcircuit.camera import contract
from sightcircuit.camera import guide as guidance
from sightcircuit.hud import app_look as look
from sightcircuit.hud import app_words as words
from sightcircuit.hud import display_guide as flows
from sightcircuit.runtime import headset
from tests import test_camera_hud_command as hud_tests
from tests import test_display_window as window_tests

ROOT = Path(__file__).resolve().parents[1]
QT = window_tests.QT
if hud_tests.NUMPY_CV2:
    from sightcircuit.commands import camera_hud
if QT:
    from sightcircuit.hud import app_window, display_window
MS = 1_000_000
SAME = {"processes": {"compositor": ["11-100"], "server": ["12-100"], "tracking": ["13-100"]}, "charger_online": True,
        "battery_pct": 97.0, "throttled": False, "cpu_temp_max": 81.0}


def allowed(_reading, _whole=True):
    """``Config.again`` when nothing keeps a further run from starting."""
    return None


def reading(**changes):
    """``SAME`` with changes; ``compositor``, ``server`` and ``tracking`` change a process, or name several, or none."""
    named = {name: changes.pop(name) for name in tuple(changes) if name in SAME["processes"]}
    processes = {**SAME["processes"], **{name: (value or "").split() for name, value in named.items()}}
    return {**SAME, **changes, "processes": processes}


def tap(page, spot, second=False):
    """A press at ``spot`` of ``page``, as the window system brings it: on whatever is there, live or not. ``second``:
    the later of two quick ones, which Qt delivers as a double click and never as a press."""
    from PySide6 import QtCore, QtGui, QtWidgets
    target, kinds, button = page.childAt(spot) or page, QtCore.QEvent.Type, QtCore.Qt.MouseButton
    at = QtCore.QPointF(target.mapFrom(page, spot))
    for kind, held in ((kinds.MouseButtonDblClick if second else kinds.MouseButtonPress, button.LeftButton),
                       (kinds.MouseButtonRelease, button.NoButton)):
        QtWidgets.QApplication.sendEvent(target, QtGui.QMouseEvent(
            kind, at, QtCore.QPointF(target.mapToGlobal(at.toPoint())), button.LeftButton, held,
            QtCore.Qt.KeyboardModifier.NoModifier))


def report(status, reason, *, launched=True, clean=True, refusal=None, scope=None, source=None, rows=(), window=None):
    """A finished report as the app reads it; ``window`` as the window's own block has the run's end."""
    return {"report_kind": "camera_hud_stage", "status": status, "reason": reason, "window": window,
            "command": {"exit_code": 1, "refusal": refusal}, "bridge": {"started": True} if launched else None,
            "cleanup": {"ok": clean, "bridge_ok": clean}, "scope_record": {"consumed": launched, "refusal": scope},
            "source": None if source is None else {"reason": source},
            "labels": {"rows": [{"label": label, "display_seconds": seconds} for label, seconds in rows]}}


def kept_short_report(way, given):
    """The report of a run given ``given`` seconds that ended by itself, its pictures handed over in the ``way``."""
    finished = report("completed", "output_bound")
    finished["config"], finished["bridge"]["final_report"] = {"seconds": given}, {"pictures": {"way": way}}
    return finished


class WordTests(unittest.TestCase):
    """Plain words for every end: what happened, what to do, and the report's own name for it once, small."""

    def sentences(self):
        for happened, advice in words.PROBLEMS.values():
            yield from (happened, advice)
        yield from words.AGAIN_REFUSED.values()
        yield from (words.TAGLINE, words.TAGLINE_ONE_COLOUR, words.HOME_QUESTION, words.HOME_HINT, words.STARTING, words.RUNNING,
                    words.STOPPING, words.PANEL, words.PANEL_ADVICE, words.WATCH, words.WATCH_COUNTING,
                    words.WATCH_BOXES_STILL_THERE, words.WATCH_COUNTING_STILL_THERE, words.WATCH_PAUSED,
                    words.WATCH_AFTER_PRESENCE_END,
                    words.WATCH_AFTER_PRESENCE_END_UNCONFIRMED, words.CONFIRM, words.NOTHING_NAMED, words.GONE,
                    words.NOT_GONE, words.STILL_THERE, *words.KEPT_SHORT, words.CHANGED, words.CHANGED_ADVICE,
                    *words.STOPPED_EARLY.values(), words.STOPPED_QUESTION, *words.UNKNOWN)

    def test_no_sentence_holds_a_program_an_option_a_reason_or_a_step(self):
        for sentence in self.sentences():
            with self.subTest(sentence=sentence):
                self.assertNotRegex(sentence, r"[a-z0-9]_[a-z0-9]|--|\bL-D\d|\bLIVE\b|\.py\b|\bscope\b|\bbridge\b|\bhelper\b"
                                              r"|\bmanifest\b|\bpassthrough\b|\brecord\b(?! of this run)|\bHUD\b")

    def test_every_refusal_of_the_approval_record_has_words_of_its_own_kind(self):
        source = (ROOT / "sightcircuit/runtime/scope.py").read_text()
        refusals = set(re.findall(r'"(scope_[a-z_]+)"', source)) | {
            f"scope_{name}_mismatch" for name in ("region", "rotation", "alignment", "presence_watch")}
        self.assertGreater(len(refusals), 35)
        for refusal in refusals:
            with self.subTest(refusal=refusal):
                happened, advice = words.problem(refusal)
                self.assertNotEqual((happened, advice), words.UNKNOWN)
                self.assertIn(advice, (words.ASK_AGAIN, words.CHECK_AGAIN))  # An approval is never the wearer's to try.
        # The ones a wearer will meet say which it is.
        self.assertEqual([words.problem(name)[0] for name in (
            "scope_record_expired", "scope_run_id_used", "scope_alignment_mismatch", "scope_manifest_not_verified",
            "scope_record_missing", "scope_revision_mismatch")],
            ["The approval for this session has run out.", "This approval was already used for an earlier start.",
             "The approval is for other settings than this start uses.", "The app's files are not the ones that were checked.",
             "There is no approval for this start.", "The app's files are not the ones that were checked."])

    def test_every_named_end_of_a_run_has_words(self):
        ends = [name for name in contract.END_REASONS if name not in contract.BOUNDED_END_REASONS
                and name not in ("headset_removed", "standby")]
        workers = [getattr(flows, name) for name in dir(flows) if name.startswith("WORKER_")]
        others = ["presence_watch_not_armed", "presence_watch_lost", "overlay_bridge_missing", "overlay_bridge_failed",
                  "observed_frame_client_not_running", "bridge_ended_first", "detector_unavailable", "helper_not_found",
                  "helper_digest_mismatch", "helper_exited", "contract_digest_mismatch", "unsupported_version",
                  "camera_source_failed", "camera_path_failed", "camera_not_selected", guidance.DECLINED,
                  guidance.STARTING_STATE_NOT_STABLE, guidance.HOLD_NOT_RELEASED]
        self.assertGreater(len(workers), 4)
        for name in [*ends, *workers, *others]:
            with self.subTest(name=name):
                self.assertNotEqual(words.problem(name), words.UNKNOWN)
        self.assertEqual((words.problem("something_new"), words.problem(None)), (words.UNKNOWN, words.UNKNOWN))
        # The longest listed prefix counts, and an exact name before any prefix.
        self.assertNotEqual(words.problem("helper_not_found"), words.problem("helper_exited"))
        self.assertEqual(words.problem("scope_manifest_new_reason"), words.problem("scope_manifest_not_verified"))

    def test_the_cause_is_what_stands_behind_a_general_reason(self):
        for expected, arguments, options in (
                ("scope_record_expired", ("refused", "fixed_hud_output_not_approved"), {"refusal": "scope_record_expired"}),
                ("scope_run_id_used", ("refused", "fixed_hud_output_not_approved"),
                 {"refusal": "fixed_hud_output_not_approved", "scope": "scope_run_id_used"}),
                ("sdk_error", ("error", "camera_source_failed"), {"source": "sdk_error"}),
                ("presence_watch_not_armed", ("error", "presence_watch_not_armed"), {"source": "never_started"}),
                ("fixed_hud_output_not_approved", ("refused", "fixed_hud_output_not_approved"), {}),
                ("fixed_hud_output_not_approved", ("refused", "fixed_hud_output_not_approved"), {"scope": "scope_revoked"})):
            with self.subTest(expected=expected, options=options):
                self.assertEqual(words.cause_of(report(*arguments, **options)), expected)

    def test_a_run_kept_short_because_its_pictures_were_copied_does_not_say_as_set(self):
        for way, given, on, early in (("copied", 1800, 100, True), ("copied", 100, 97, False), ("shared", 1800, 100, False),
                                      (None, 1800, 100, False), ("copied", 600, 595, False)):  # Copies near its end only.
            with self.subTest(way=way, given=given):
                finished = kept_short_report(way, given)
                said = words.ending(finished, on)
                self.assertEqual((said.title, said.planned), ("DONE", True))
                self.assertIs(said.happened.startswith("The boxes stopped by themselves after 100 seconds: "
                                                       "for now a run is kept this short.\n"), early)
                self.assertIs("as set." in said.happened, not early)
                self.assertEqual(said.advice, "")
        finished["bridge"] = {"final_report": None}  # Nothing there says how: the plain words.
        self.assertIn("as set.", words.ending(finished, 100).happened)

    def test_each_end_says_what_happened_and_claims_the_boxes_gone_only_when_confirmed(self):
        for arguments, options, title, begins, planned in (
                (("completed", "output_bound"), {}, "DONE", "The boxes stopped by themselves after 10 minutes, as set.", True),
                (("cancelled", "stop_button"), {}, "DONE", "You stopped the boxes after 10 minutes.", True),
                (("presence_ended", "standby"), {}, "DONE", "The boxes stopped after 10 minutes: the headset came off or the "
                                                            "camera stopped.", True),
                (("cancelled", "window_closed"), {}, "DONE", "You closed the app after 10 minutes, so the boxes stopped.",
                 False),
                (("cancelled", "signal"), {}, "DONE", "The app was told to close after 10 minutes, so the boxes stopped.",
                 False),
                (("error", "camera_source_failed"), {"source": "sdk_error"}, "PROBLEM",
                 "The camera could not be used, or it stopped.", False)):
            for clean in (True, False):
                with self.subTest(end=arguments, clean=clean):
                    ending = words.ending(report(*arguments, clean=clean, **options), 600)
                    self.assertEqual((ending.title, ending.planned), (title if clean else "PROBLEM", planned and clean))
                    self.assertTrue(ending.happened.startswith(begins), ending.happened)
                    self.assertEqual((words.GONE in ending.happened, words.NOT_GONE in ending.happened), (clean, not clean))
        # Nothing was launched: said so, once, and never that boxes are gone that were never there.
        for arguments, options in ((("refused", "fixed_hud_output_not_approved"), {"refusal": "scope_record_expired"}),
                                   (("error", guidance.DECLINED), {}), (("error", guidance.STARTING_STATE_NOT_STABLE), {}),
                                   (("error", guidance.HOLD_NOT_RELEASED), {}), (("cancelled", "signal"), {}),
                                   (("error", "detector_unavailable"), {})):
            with self.subTest(unstarted=arguments):
                ending = words.ending(report(*arguments, launched=False, **options))
                self.assertEqual((ending.title, ending.planned), ("NOT STARTED", False))
                self.assertEqual(ending.happened.lower().count("nothing was started"), 1, ending.happened)
                self.assertNotIn("boxes are gone", ending.happened)
        self.assertEqual(words.ending(report("refused", "fixed_hud_output_not_approved", launched=False,
                                             refusal="scope_record_expired")).code,
                         "refused, fixed_hud_output_not_approved, scope_record_expired")

    def test_a_run_whose_report_was_lost_is_never_called_not_started(self):
        # The report made in the place of a lost or broken one knows of no launch; the window's block knows better.
        held = {"watch": {"state": "held", "answer": "unchanged"}, "panel_gone": "yes"}
        for reason in (flows.WORKER_NO_REPORT, flows.WORKER_UNRESPONSIVE, flows.WORKER_REPORT_INVALID, flows.WORKER_FAILED):
            for window, said in ((held, words.NOT_GONE), ({**held, "panel_gone": "no"}, words.STILL_THERE),
                                 ({"watch": {"state": flows.WATCH_SKIPPED}}, words.NOT_GONE)):
                with self.subTest(reason=reason, window=window):
                    ending = words.ending(report("error", reason, launched=False, clean=False, window=window), 372)
                    self.assertEqual((ending.title, ending.planned), ("PROBLEM", False))
                    self.assertIn(said, ending.happened)
                    self.assertIn("take the headset off", ending.happened)
                    self.assertNotIn("othing was started", ending.happened)
        unlaunched = report("error", flows.WORKER_NOT_LAUNCHED, launched=False, clean=False,
                            window={"watch": {"state": "run_not_started"}})
        self.assertEqual(words.ending(unlaunched).title, "NOT STARTED")

    def test_a_room_that_looks_different_is_a_problem_however_the_run_ended(self):
        for arguments in (("completed", "output_bound"), ("cancelled", "stop_button"), ("presence_ended", "standby"),
                          ("error", "camera_source_failed")):
            with self.subTest(end=arguments):
                ending = words.ending(report(*arguments, window={"watch": {"state": "held", "answer": "changed"}}), 30)
                self.assertEqual((ending.title, ending.advice, ending.planned),
                                 ("PROBLEM", "Tell the Frame manager now what changed.", False))
                self.assertTrue(ending.happened.endswith("The boxes are gone from your view.\nYou said the room looks "
                                                         "different."), ending.happened)

    def test_boxes_that_never_came_on_are_not_said_to_be_gone(self):
        window = {"watch": {"state": "held", "answer": "unchanged"}, "first_presented_ns": None}
        for arguments, begins, title, planned in (
                (("cancelled", "stop_button"), "You pressed Stop before the boxes came on.", "DONE", True),
                (("cancelled", "window_closed"), "You closed the app before the boxes came on.", "DONE", False),
                (("cancelled", "signal"), "The app was told to close before the boxes came on.", "DONE", False),
                (("presence_ended", "standby"), "The headset came off or the camera stopped before the boxes came on.",
                 "DONE", True),
                (("completed", "output_bound"), "The time was over before the boxes came on.", "PROBLEM", False),
                (("error", "overlay_bridge_failed"),
                 "The part of the app that draws in the headset stopped. No boxes were shown.", "PROBLEM", False)):
            with self.subTest(end=arguments):
                ending = words.ending(report(*arguments, window=window))
                self.assertEqual((ending.happened, ending.title, ending.planned), (begins, title, planned))
                unconfirmed = words.ending(report(*arguments, clean=False, window=window))
                self.assertEqual((unconfirmed.title, unconfirmed.planned), ("PROBLEM", False))
                self.assertIn(words.NOT_GONE, unconfirmed.happened)

    def test_a_run_the_window_had_to_stop_past_its_limit_is_not_the_wearers_stop(self):
        overran = report("cancelled", "stop_button", window={"ended_by": flows.ENDED_UNRESPONSIVE, "first_presented_ns": 5,
                                                             "watch": {"state": "held", "answer": "unchanged"}})
        ending = words.ending(overran, 660)
        self.assertEqual((ending.title, ending.planned, ending.happened), (
            "PROBLEM", False, "The boxes went on past their limit, so the app stopped them.\nThe boxes are gone from your view."))

    def test_a_run_that_the_app_ended_itself_says_why_and_is_not_the_wearers_stop(self):
        def said(name, reason=None, status="cancelled", clean=True, shown=5):
            return words.ending(report(status, reason or name, clean=clean, window={
                "ended_by": name, "first_presented_ns": shown, "watch": {"state": "held", "answer": "unchanged"}}), 99)
        self.assertEqual(tuple(words.STOPPED_EARLY), flows.ENDED_GUARD)
        for name, why in words.STOPPED_EARLY.items():
            for status, reason in (("cancelled", name), ("completed", "output_bound"), ("presence_ended", "standby")):
                with self.subTest(name=name, status=status):
                    ending = said(name, reason, status)
                    self.assertEqual((ending.title, ending.happened, ending.advice, ending.planned),
                                     ("DONE", f"{why}\n{words.GONE}", words.REST, True))
            self.assertEqual(said(name, shown=None).happened, f"{why} No boxes were shown.")
            unconfirmed, slow = said(name, clean=False), said(name, "signal")
            self.assertEqual((unconfirmed.title, unconfirmed.happened, unconfirmed.planned),
                             ("PROBLEM", f"{why}\n{words.NOT_GONE}", False))
            self.assertEqual((slow.happened, slow.advice, slow.planned),
                             (f"{why} It took longer than it should.\n{words.GONE}", words.TRY_AGAIN, False))
            self.assertEqual(said(name, "camera_source_failed", "error").happened.split("\n")[0],
                             words.problem("camera_source_failed")[0])  # A fault on the way down is said as that.

    def test_a_stop_that_had_to_be_said_twice_is_still_the_wearers(self):
        # The window ends a worker that is slow to stop with SIGTERM, and its report then says "signal".
        def slow(ended_by):
            return words.ending(report("cancelled", "signal", window={
                "ended_by": ended_by, "first_presented_ns": 5, "watch": {"state": "held", "answer": "unchanged"}}), 60)
        self.assertEqual((slow("stop_button").happened, slow("stop_button").planned, slow("stop_button").advice), (
            "You stopped the boxes after 1 minute. It took longer than it should.\nThe boxes are gone from your view.", False,
            words.TRY_AGAIN))
        self.assertTrue(slow("window_closed").happened.startswith("You closed the app after 1 minute"))
        self.assertTrue(slow("signal").happened.startswith("The app was told to close after 1 minute"))

    def test_no_advice_asks_for_a_press_that_is_not_there(self):
        # After a fault the last page has Close and nothing else, and an approval serves one start.
        self.assertNotRegex(words.TRY_AGAIN, r"(?i)\btry (once|it|again)\b")
        for happened, advice in (words.problem(guidance.DECLINED), words.problem(guidance.STARTING_STATE_NOT_STABLE)):
            self.assertIn("nothing was started", happened)
            self.assertIn("ask the Frame manager to open the app again", advice)

    def test_the_lines_that_say_when_to_act_say_all_of_it(self):
        self.assertEqual((words.RUNNING, words.PANEL, words.PANEL_ADVICE, words.WATCH_BOXES_STILL_THERE, words.HOME_HINT), (
            "Press Stop at once if the room turns green, grey or black, or freezes.",
            "The app could not confirm that the boxes are gone. Are they gone from your view?",
            "If you still see them, press No, take the headset off and tell the Frame manager.",
            "You still see the boxes. Take the headset off now and tell the Frame manager.",
            "To stop, press Stop or take the headset off for ten seconds. No pictures are saved."))

    def test_the_names_seen_are_plain_and_longest_first(self):
        seen = report("completed", "output_bound", rows=(
            ("bottle", 58.3), ("tvmonitor", 44.4), ("cat", 20.2), ("diningtable", 3.6), ("motorbike", 2.2), ("chair", 1.6),
            ("bird", 1.3), ("person", 0.0)))
        self.assertEqual(words.names_seen(seen), "Named: bottle, tv, cat, dining table, motorcycle and 2 more.")
        self.assertEqual(words.names_seen(report("completed", "x", rows=(("chair", 2.0),))), "Named: chair.")
        self.assertEqual(words.names_seen(report("completed", "x", rows=(("tvmonitor", 1.0), ("bottle", 1.5), ("tv", 1.0)))),
                         "Named: tv, bottle.")  # One thing under two of the detectors' names is one name.
        for nothing in ({"labels": None}, {}, {"labels": {"rows": [{"label": "cat", "display_seconds": None}, None]}}):
            self.assertEqual(words.names_seen(nothing), words.NOTHING_NAMED)

    def test_a_notice_is_cut_in_two_after_a_sentence_and_loses_no_word(self):
        for notice in (contract.EXPORT_NOTICE, *(f"{contract.EXPORT_NOTICE}\n\nBounds: {n} s." for n in (1, 600))):
            for before in (0, 400):
                first, second = words.halves(notice, before)
                with self.subTest(before=before, length=len(notice)):
                    self.assertEqual(f"{first} {second}".split(), notice.split())
                    self.assertTrue(first.endswith((".", "!", "?")) and second[0].isupper() or second[0] == "-", second[:20])
                    self.assertLess(abs(before + len(first) - len(second)), 260)
        self.assertEqual(words.halves("One sentence only"), ("One sentence only", ""))

    def test_the_clock_and_what_the_headset_says(self):
        self.assertEqual([words.clock_words(value) for value in (0, 7.9, 372, 1800, -1)],
                         ["0:00", "0:07", "6:12", "30:00", "0:00"])
        self.assertEqual([words.do_first(value) for value in (SAME, None, dict.fromkeys(SAME))], [""] * 3)
        self.assertEqual(words.do_first(reading(charger_online=False, throttled=True)),
                         "The headset is hot: rest it off your head first. No charger: plug it in first.")
        self.assertEqual(words.do_first(reading(charger_online=False, throttled=True), between="\n").count("\n"), 1)
        self.assertEqual(words.strip_items(SAME, (2, 3)), (
            (("RUN 2 OF 3", False), ("CHARGER ON", False), ("97 %", False)), 0.97))
        self.assertEqual(words.strip_items(reading(charger_online=False, throttled=True, battery_pct=19.4), (1, 1)), (
            (("HEADSET HOT", True), ("NO CHARGER", True), ("19 %", True)), 0.194))
        for nothing in (None, dict.fromkeys(SAME)):  # What is not known is not said.
            self.assertEqual(words.strip_items(nothing), ((), None))
            self.assertEqual(words.strip_items(nothing, (2, 3), warnings_only=True), ((), None))
        for odd in (float("nan"), float("inf"), -1, 101, True, "97"):
            self.assertEqual(words.strip_items(reading(battery_pct=odd)), ((("CHARGER ON", False),), None), odd)
        # While a run is on, only what needs the wearer.
        self.assertEqual(words.strip_items(SAME, (2, 3), warnings_only=True), ((), None))
        self.assertEqual(words.strip_items(reading(charger_online=False), (2, 3), warnings_only=True),
                         ((("NO CHARGER", True),), None))
        self.assertEqual(words.strip_items(reading(throttled=True, battery_pct=19.4), (2, 3), warnings_only=True),
                         ((("HEADSET HOT", True), ("BATTERY 19 %", True)), None))


class HeadsetReadingTests(unittest.TestCase):
    """``runtime.headset``: SteamVR's processes, heat and charger from a made-up ``/proc`` and ``/sys``."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def process(self, pid, name, start, state="S"):
        folder = self.root / "proc" / str(pid)
        folder.mkdir(parents=True)
        (folder / "comm").write_text(name + "\n")
        fields = [state, *["0"] * 18, str(start), *["0"] * 10]  # The state is field 3; the start is field 22.
        (folder / "stat").write_text(f"{pid} (odd ) name) {' '.join(fields)}\n")

    def supply(self, name, **files):
        folder = self.root / "sys/class/power_supply" / name
        folder.mkdir(parents=True)
        for file, value in files.items():
            (folder / file).write_text(f"{value}\n")

    def cooling(self, index, kind, state):
        folder = self.root / f"sys/class/thermal/cooling_device{index}"
        folder.mkdir(parents=True)
        (folder / "type").write_text(kind + "\n")
        (folder / "cur_state").write_text(f"{state}\n")

    def test_it_reads_the_three_processes_with_their_start_and_the_supplies(self):
        for pid, name, start in ((8254, "vrcompositor", 700), (8138, "vrserver", 650), (88753, "XRService", 9001),
                                 (5, "vrmonitor", 1)):
            self.process(pid, name, start)
        self.supply("battery", type="Battery", capacity=97)
        self.supply("charger", type="Mains", online=1)
        self.cooling(0, "cpufreq-cpu0", 0)
        self.assertEqual(headset.read(self.root), {
            "processes": {"compositor": ["8254-700"], "server": ["8138-650"], "tracking": ["88753-9001"]},
            "charger_online": True, "battery_pct": 97.0, "throttled": False, "cpu_temp_max": None})

    def test_the_tracking_service_is_found_by_the_name_its_main_thread_has_on_the_frame(self):
        self.process(88753, "XRServiceLoopTh", 9001)
        before = headset.read(self.root)
        self.assertEqual(before["processes"]["tracking"], ["88753-9001"])
        self.assertTrue(headset.same(before, headset.read(self.root), "tracking"))
        shutil.rmtree(self.root / "proc/88753")  # Killed, and back as another process.
        self.process(99120, "XRServiceLoopTh", 12000)
        self.assertIs(headset.same(before, headset.read(self.root), "tracking"), False)

    def test_what_cannot_be_read_is_none_and_every_process_of_a_name_is_listed(self):
        self.assertEqual(headset.read(self.root), {
            "processes": {"compositor": [], "server": [], "tracking": []}, "charger_online": None, "battery_pct": None,
            "throttled": None, "cpu_temp_max": None})
        self.process(1, "vrserver", 5)
        self.process(2, "vrserver", 6)
        self.assertEqual(headset.processes(self.root)["server"], ["1-5", "2-6"])
        self.supply("charger", type="Mains", online=0)
        self.cooling(0, "cpufreq-cpu0", 2)
        self.assertEqual([headset.read(self.root)[name] for name in ("charger_online", "throttled")], [False, True])

    def test_a_process_that_has_ended_and_was_not_collected_is_gone(self):
        self.process(1, "vrcompositor", 5, state="Z")
        self.process(2, "vrserver", 6, state="D")
        self.assertEqual([headset.processes(self.root)[name] for name in ("compositor", "server")], [[], ["2-6"]])

    def test_a_reading_that_hangs_is_given_up_and_never_taken_for_a_later_one(self):
        gate, begun = threading.Event(), []
        self.addCleanup(gate.set)

        def read():
            begun.append(threading.current_thread())
            number = len(begun)
            if number == 1:
                gate.wait(20)
            if number == 4:
                raise OSError("no such sensor")
            return number
        reader = headset.Reader(read)
        self.assertEqual((reader.arrived(), reader.now(0.02), reader.now(0.02), reader.arrived()),
                         ((False, None), None, None, (False, None)))
        self.assertEqual(len(begun), 1)  # No second one is begun while the first hangs.
        gate.set()
        self.assertEqual(reader.now(20), 2)  # The first came late: it is not a reading of now.
        reader.begin()
        reader.begin()
        self.assertEqual((reader.arrived(20), reader.arrived(20), len(begun)), ((True, 3), (False, None), 3))
        self.assertIsNone(reader.now(20))  # The one that failed.
        self.assertNotIn(threading.current_thread(), begun)

    def test_a_further_start_needs_the_same_compositor_and_server_and_a_headset_that_keeps_up(self):
        for refusal, first, now in (
                (None, SAME, SAME),
                (None, SAME, reading(tracking="99-5")),  # A tracking restart is the wearer's look to judge.
                (None, SAME, reading(charger_online=None, throttled=None)),
                (None, SAME, reading(compositor="11-100 40-900", server="12-100 41-901")),  # A second one: no restart.
                ("steamvr_restarted", SAME, reading(compositor="40-900 41-901")),
                ("steamvr_restarted", SAME, reading(compositor="11-101")), ("steamvr_restarted", SAME, reading(server=None)),
                ("steamvr_not_read", reading(compositor=None), SAME), ("steamvr_not_read", None, SAME),
                ("steamvr_not_read", reading(server="12-100 41-901"), SAME),  # Which of the two is meant is not known.
                ("steamvr_not_read", SAME, None),
                ("headset_throttled", SAME, reading(throttled=True)), ("charger_off", SAME, reading(charger_online=False)),
                ("steamvr_restarted", SAME, reading(compositor="1-1", throttled=True, charger_online=False))):
            with self.subTest(refusal=refusal, now=now):
                self.assertEqual(headset.again_refusal(first, now), refusal)
                self.assertTrue(refusal is None or words.again_words(refusal))

    def test_what_runs_are_judged_against_is_the_first_clear_reading_of_each_process(self):
        first = reading(compositor="11-100 40-900", server=None)
        kept = headset.baseline(first, SAME)
        self.assertEqual([headset.same(kept, SAME, name) for name in headset.PROCESSES], [True, True, True])
        later = headset.baseline(kept, reading(compositor="7-7", server="8-8"))
        self.assertEqual(headset.again_refusal(later, reading(compositor="7-7", server="8-8")), "steamvr_restarted")
        self.assertEqual((headset.baseline(None, SAME), headset.baseline(SAME, None)), (SAME, SAME))

    def test_the_reports_block_holds_values_and_no_process_numbers(self):
        block = headset.report_block(SAME, reading(tracking="99-5", cpu_temp_max=95.0))
        self.assertEqual((block["compositor_same"], block["server_same"], block["tracking_same"]), (True, True, False))
        self.assertEqual((block["before"]["cpu_temp_max"], block["after"]["cpu_temp_max"]), (81.0, 95.0))
        self.assertNotIn("99-5", json.dumps(block))
        self.assertIsNone(headset.report_block(None, SAME))
        self.assertIsNone(headset.report_block(SAME, None)["after"])


class Pages(window_tests.WindowTests):
    """The app's pages with a scripted worker and the test's own clock: what the tests of them share."""

    def app_window(self, **options):
        options.setdefault("read_headset", lambda: dict(SAME))
        return self.window(flows.FLOW_LIVE, run_seconds=613.0, **options)

    def running(self, **options):
        options.setdefault("read_headset", lambda: dict(SAME))
        window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0, **options)
        worker.on_event(("display", "first_frame", self.now))
        self.advance(50)
        return window, worker

    def ended(self, final=None, seconds=30, answer="unchanged", **options):
        """An app window on its last page."""
        window, worker = self.running(**options)
        self.advance(seconds * 1000, step=500)
        worker.on_event(("report", final or report("cancelled", "stop_button", rows=(("tvmonitor", 9.0),))))
        self.advance(50)
        if window.phase == "panel":
            self.press(display_window.TEXT_PANEL_GONE)
        if window.phase == "watch":
            if window.watch_started_ns is None:
                self.press(display_window.TEXT_HEADSET_ON)
            self.advance(11_000)
            if answer == "unchanged":
                self.press(display_window.TEXT_UNCHANGED)
            else:
                self.press(display_window.TEXT_CHANGED)
                self.press(display_window.TEXT_CONFIRM_CHANGED)
        self.assertEqual(window.phase, "result")
        return window

    def test_the_last_page_names_the_time_a_run_kept_short_really_took(self):
        for way, words_of_it in (("copied", "The boxes stopped by themselves after 100 seconds: for now a run is kept this short."),
                                 ("shared", "The boxes stopped by themselves after 10 minutes, as set.")):
            with self.subTest(way=way):
                window = self.ended(kept_short_report(way, 600), seconds=100)
                self.assertTrue(window.ending.happened.startswith(words_of_it), window.ending.happened)

    def let_the_reading_arrive(self, window):
        """A run's reading is taken on a thread of its own: go on until the one under way is there."""
        until = time.monotonic() + 20
        while window.reader.under_way and time.monotonic() < until:
            time.sleep(0.001)
            self.advance(50)
        self.assertFalse(window.reader.under_way)

    def reading_during_the_run(self, window):
        """Go on until the run's next reading has been taken and is there."""
        self.advance(16_000, step=500)
        self.let_the_reading_arrive(window)

    def texts(self, window):
        return [widget.text() for widget in (window.title, window.tagline, window.big, window.body, window.line, window.hint)]


# ``Pages`` borrows the shared window tests' helpers, not their tests: those run in their own module.
for _name in dir(window_tests.WindowTests):
    if _name.startswith("test_"):
        setattr(Pages, _name, None)


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class PageTests(Pages):
    """What the pages say and do."""

    def test_home_asks_one_question_and_names_nothing_a_wearer_does_not_know(self):
        window = self.app_window()
        self.assertEqual(self.texts(window), ["SIGHTCIRCUIT", "Neon boxes name what you see: cyan is sure, white is not",
                                              words.HOME_QUESTION, "", "", words.HOME_HINT])
        self.assertEqual((window.strip.name, window.strip.words()), ("", ("CHARGER ON", "97 %")))
        self.assertEqual({key: window.buttons[key].text() for key in self.offered()},
                         {"Colour, stable": "Yes, it looks normal", "Something else": "No"})
        self.assertEqual((window.windowTitle(), window.reading_before), ("SightCircuit", SAME))

    def test_home_does_not_say_what_the_colours_mean_in_a_run_that_has_one(self):
        window = self.app_window(one_colour=True)
        self.assertEqual(self.texts(window)[1], "Neon boxes name what you see: all in cyan, sure or not")

    def test_home_looks_at_the_charger_again_while_it_is_up_and_a_warning_stands_out(self):
        now, taken = {"charger_online": False}, []

        def read():
            taken.append(1)
            return reading(**now)
        window = self.app_window(read_headset=read)
        self.advance(100)
        self.assertEqual((window.line.text(), window.line.property("warning"), len(taken)),
                         ("No charger: plug it in first.", True, 1))
        self.assertEqual(window.strip.items, (("NO CHARGER", True), ("97 %", False)))
        now["charger_online"] = True
        self.advance(6_000)
        self.assertEqual((window.line.text(), window.strip.items, len(taken)),
                         ("", (("CHARGER ON", False), ("97 %", False)), 2))
        self.assertIs(window.reading_before["charger_online"], True)  # The reading the report will have as ``before``.
        now["throttled"] = True
        self.advance(6_000)
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.assertNotIn("hot", window.line.text())
        self.assertFalse(window.line.property("warning"))
        self.advance(20_000)
        self.assertEqual(len(taken), 3)  # The first notice's page reads nothing.

    def test_nothing_from_the_camera_shows_before_the_run_has_ended_and_plain_names_after(self):
        window, worker = self.running()
        self.advance(5_000)
        self.assertNotIn("named", " ".join(self.texts(window)).lower())
        window = self.ended()
        self.assertEqual(window.big.text(), "You stopped the boxes after 30 seconds.\nThe boxes are gone from your view.")
        self.assertEqual(window.body.text(), "Named: tv.\nTo start again, ask the Frame manager.")
        self.assertEqual(window.hint.text(), "For the Frame manager: cancelled, stop_button")
        block = window.final["window"]
        self.assertEqual((block["schema_version"], block["headset"]["compositor_same"], block["headset"]["after"]["battery_pct"]),
                         (4, True, 97.0))
        self.assertEqual(set(block), set(flows.WINDOW_KEYS))

    def test_a_tracking_restart_is_named_in_the_small_print_and_the_wearer_judges_the_view(self):
        window = self.ended(read_headset=lambda: reading(tracking="99-5") if window_tests.FakeWorker.made else dict(SAME),
                            again=allowed)
        self.assertEqual(window.hint.text(), "For the Frame manager: cancelled, stop_button, tracking_restarted")
        self.assertIs(window.final["window"]["headset"]["tracking_same"], False)
        self.advance(4_000)
        self.assertEqual(self.offered(), ["Close", "Start again"])

    def test_a_refusal_says_the_cause_and_what_to_do_with_its_name_in_small_print(self):
        window, worker = self.started(flows.FLOW_LIVE)
        worker.on_event(("report", report("refused", "fixed_hud_output_not_approved", launched=False,
                                          refusal="scope_record_expired")))
        self.advance(50)
        self.assertEqual((window.phase, *self.texts(window)), (
            "result", "NOT STARTED", "", "The approval for this session has run out.\nNothing was started.",
            "Ask the Frame manager for a new approval.", "",
            "For the Frame manager: refused, fixed_hud_output_not_approved, scope_record_expired"))
        self.assertEqual(self.offered(), ["Close"])

    def test_an_unconfirmed_end_asks_about_the_boxes_and_never_says_they_are_gone(self):
        window, worker = self.running()
        worker.on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
        self.advance(50)
        self.assertEqual((window.phase, window.title.text(), window.big.text(), window.body.text()),
                         ("panel", "ONE QUESTION", words.PANEL, words.PANEL_ADVICE))
        self.assertEqual({key: window.buttons[key].text() for key in self.offered()},
                         {display_window.TEXT_PANEL_GONE: "Yes, they are gone",
                          display_window.TEXT_PANEL_SHOWN: "No, I still see them"})
        self.advance(2_000)  # The other pages' guard is over; this one comes up where Stop was pressed.
        self.assertFalse(window.buttons[display_window.TEXT_PANEL_GONE].isEnabled())
        self.advance(1_100)
        self.assertTrue(window.buttons[display_window.TEXT_PANEL_GONE].isEnabled())
        self.press(display_window.TEXT_PANEL_SHOWN)
        self.advance(100)
        self.assertEqual((window.phase, window.big.text(), window.body.text()),
                         ("watch", words.WATCH_BOXES_STILL_THERE, words.WATCH_COUNTING_STILL_THERE))
        self.advance(11_000)
        self.assertEqual(window.big.text(), words.WATCH)  # The question, now that it can be answered.
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual((window.title.text(), window.big.text()), (
            "PROBLEM", "The part of the app that draws in the headset stopped.\nYou said the boxes are still in your view: "
                       "take the headset off and tell the Frame manager."))
        window = self.ended(report("cancelled", "stop_button", clean=False), again=allowed)
        self.assertIn(words.NOT_GONE, window.big.text())
        self.assertNotIn(words.GONE, window.big.text())
        self.assertEqual(self.offered(), ["Close"])  # No further start on an end like that.

    def test_a_run_whose_program_died_is_never_called_not_started(self):
        for case in ("no report", "silent after Stop"):
            with self.subTest(case=case):
                window, worker = self.running(again=allowed)
                self.advance(60_000, step=500)
                if case == "no report":
                    worker.on_event(("report", None))
                    self.advance(50)
                else:
                    self.press(display_window.TEXT_STOP)
                    self.advance(40_000, step=500)
                    self.assertEqual((worker.terminated, worker.killed), (1, 1))
                self.assertEqual(window.phase, "panel")
                self.press(display_window.TEXT_PANEL_GONE)
                self.advance(11_000)
                self.press(display_window.TEXT_UNCHANGED)
                self.assertEqual((window.title.text(), self.offered()), ("PROBLEM", ["Close"]))
                self.assertIn("take the headset off", window.big.text())
                self.assertNotIn("othing was started", window.big.text())

    def test_the_question_comes_back_once_the_headset_is_on_again(self):
        window, worker = self.running()
        worker.on_event(("report", report("presence_ended", "standby")))
        self.advance(50)
        self.assertEqual((window.title.text(), window.big.text(), window.body.text()),
                         ("BOXES OFF", "", words.WATCH_AFTER_PRESENCE_END))
        self.press(display_window.TEXT_HEADSET_ON)
        self.advance(50)
        self.assertEqual((window.title.text(), window.big.text(), window.body.text()),
                         ("LOOK AROUND", words.WATCH, words.WATCH_COUNTING))
        self.advance(11_000)
        self.assertEqual((window.title.text(), window.big.text(), window.body.text(), self.offered()),
                         ("LOOK AROUND", words.WATCH, "", ["Passthrough unchanged", "Something changed"]))
        # Not confirmed gone: the page does not say that the boxes are off.
        window, worker = self.running()
        worker.on_event(("report", report("presence_ended", "standby", clean=False)))
        self.advance(50)
        self.press(display_window.TEXT_PANEL_GONE)
        self.assertEqual((window.title.text(), window.body.text()),
                         ("LOOK AROUND", words.WATCH_AFTER_PRESENCE_END_UNCONFIRMED))

    def test_a_second_press_on_the_same_spot_never_undoes_the_first(self):
        def spot(window, text):
            widget = window.buttons[text]
            return widget.mapTo(window, widget.rect().center())

        def under(window, point):
            """The button that a press at ``point`` would reach on the page shown, once its buttons are live."""
            return [text for text, widget in window.buttons.items() if widget.isVisible()
                    and widget.rect().contains(widget.mapFrom(window, point))]
        for size in (*window_tests.SIZES, (640, 480)):
            with self.subTest(size=size):
                window, worker = self.running(size=size)
                stop = spot(window, display_window.TEXT_STOP)
                worker.on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
                self.advance(50)
                self.app.processEvents()
                self.assertEqual(under(window, stop), [])  # Neither answer about the boxes stands where Stop was,
                self.assertEqual({window.buttons[text].role for text in (  # and neither is put forward.
                    display_window.TEXT_PANEL_GONE, display_window.TEXT_PANEL_SHOWN)}, {look.OTHER})
                still = spot(window, display_window.TEXT_PANEL_SHOWN)
                self.press(display_window.TEXT_PANEL_SHOWN)
                self.app.processEvents()
                self.assertIn(under(window, still), ([], [display_window.TEXT_CHANGED]))
                for counted in (False, True):  # During the count and after it.
                    self.advance(11_000 if counted else 1_500)
                    self.app.processEvents()
                    changed = spot(window, display_window.TEXT_CHANGED)
                    self.press(display_window.TEXT_CHANGED)
                    self.app.processEvents()
                    self.assertEqual(window.phase, "confirm")  # The same answer stands there again, or none.
                    self.assertIn(under(window, changed), ([], [display_window.TEXT_CONFIRM_CHANGED]))
                    if not counted:
                        self.press(display_window.TEXT_NOT_CHANGED)
                self.press(display_window.TEXT_CONFIRM_CHANGED)
                self.assertEqual((window.title.text(), window.body.text(), window.final["window"]["watch"]["answer"]),
                                 ("PROBLEM", "Tell the Frame manager now what changed.", "changed"))
                window.hide()

    def test_presses_that_keep_coming_where_stop_was_never_answer_whether_the_boxes_are_gone(self):
        from PySide6 import QtCore
        for size in (*window_tests.SIZES, (640, 480)):
            with self.subTest(size=size):
                window, worker = self.running(size=size)
                stop = window.buttons[display_window.TEXT_STOP]
                corner = stop.mapTo(window, QtCore.QPoint(stop.width() // 5, stop.height() - 8))  # Its lower left.
                worker.on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
                self.advance(50)
                self.app.processEvents()
                answer = window.buttons[display_window.TEXT_PANEL_GONE]
                middle = answer.mapTo(window, answer.rect().center())
                for spot in (corner, middle):  # Beside the answers, and on one of them.
                    for at in range(20):  # Twice a second, for ten seconds: meant for Stop.
                        tap(window, spot, second=at > 0)
                        self.advance(500)
                self.assertEqual((window.phase, window.panel_gone), ("panel", None))
                self.assertEqual(window.line.text(), "You can answer in 3 s")
                self.advance(3_000)
                self.assertEqual((window.line.text(), window.buttons[display_window.TEXT_PANEL_GONE].isEnabled()), ("", True))
                self.press(display_window.TEXT_PANEL_SHOWN)
                self.assertEqual(window.panel_gone, "no")
                window.hide()

    def test_a_second_press_where_start_was_meets_nothing(self):
        from PySide6 import QtCore, QtTest
        for size in (*window_tests.SIZES, (640, 480)):
            with self.subTest(size=size):
                window = self.to_start(flows.FLOW_LIVE, run_seconds=613.0, size=size)
                start, stop = (window.buttons[text] for text in (display_window.TEXT_START, display_window.TEXT_STOP))
                spots = [start.mapTo(window, QtCore.QPoint(x, y)) for x in (4, start.width() // 2, start.width() - 5)
                         for y in (start.height() // 2, start.height() * 3 // 4, start.height() - 1)]
                self.press(display_window.TEXT_START)
                self.advance(1_500)
                self.assertTrue(stop.isEnabled())
                for spot in spots:
                    self.assertFalse(stop.geometry().contains(stop.parentWidget().mapFrom(window, spot)), (spot, stop.geometry()))
                    QtTest.QTest.mouseClick(window.childAt(spot) or window, QtCore.Qt.MouseButton.LeftButton)
                self.assertEqual((window_tests.FakeWorker.made[-1].stopped, window.body.text()), (0, words.STARTING))
                window.hide()

    def test_a_held_start_costs_no_more_than_a_page_that_waits(self):
        from PySide6 import QtCore

        class Count(QtCore.QObject):
            drawn = 0

            def eventFilter(self, _watched, event):
                Count.drawn += event.type() in (QtCore.QEvent.Type.UpdateRequest, QtCore.QEvent.Type.LayoutRequest)
                return False
        for refusal in (None, "headset_throttled"):
            window = self.app_window(ready=lambda _reading, refusal=refusal: refusal,
                                     read_headset=lambda: reading(throttled=True))
            self.press(display_window.TEXT_COLOUR_STABLE)
            self.press(display_window.TEXT_NEXT)
            self.advance(6_000)
            count = Count()
            window.installEventFilter(count)
            Count.drawn = 0
            for _ in range(100):  # Five seconds, each tick with its events.
                self.advance(50)
            window.removeEventFilter(count)
            with self.subTest(refusal=refusal):
                self.assertLessEqual(Count.drawn, 4)

    def test_every_button_has_a_place(self):
        window = self.app_window()
        self.assertEqual(sorted((*app_window.UPPER, *app_window.LOWER)), sorted(window.buttons))
        self.assertEqual(len(window.buttons), 16)

    def test_the_notices_stand_whole_in_two_columns_in_the_largest_type_that_needs_no_scrolling(self):
        def size_of(widget):
            return widget.fontInfo().pixelSize()
        for size in (*window_tests.SIZES, (640, 480)):
            window = self.app_window(size=size)
            self.press(display_window.TEXT_COLOUR_STABLE)
            for page in (1, 2):
                self.advance(100)
                self.app.processEvents()
                with self.subTest(size=size, page=page):
                    self.assertEqual(window.notice_area.verticalScrollBar().maximum(), 0)
                    self.assertGreaterEqual(size_of(window.notice_label), 0.8 * window.fontInfo().pixelSize())
                    self.assertEqual(len({size_of(text) for text in (window.notice_label, window.notice_more)}), 1)
                    shown = [text for text in (window.plan, window.notice_label, window.notice_more) if text.text()]
                    for text in shown:  # Every line of it stands in the page.
                        self.assertTrue(text.isVisible() and text.height() >= text.heightForWidth(text.width()) - 1)
                    # Every word, in its order: the notice with its bounds, and on the last page what will happen.
                    notice = window.config.notices[page - 1]
                    said = f"{window.notice_label.text()} {window.notice_more.text()}".split()
                    self.assertEqual(said[:len(notice.split())], notice.split())
                    self.assertEqual(" ".join(said[len(notice.split()):]), f"Bounds: {window.config.bounds}")
                    self.assertEqual(window.plan.text(), " ".join(flows.plan(flows.FLOW_LIVE, 600)) if page == 2 else "")
                if page == 1:
                    self.press(display_window.TEXT_NEXT)
            window.hide()
        # A notice that is longer gets smaller type; one that is too long for the smallest is scrolled for, as ever.
        sizes = []
        for times in (1, 2, 8):
            window = self.app_window(size=(1280, 800))
            window.config.notices = tuple(notice * times for notice in window.config.notices)
            self.press(display_window.TEXT_COLOUR_STABLE)
            self.advance(100)
            self.app.processEvents()
            sizes.append(size_of(window.notice_label))
        self.assertTrue(sizes[0] > sizes[1] >= sizes[2] == 20, sizes)
        # The longest, in one column: it has the whole width, not a half beside an empty one.
        self.assertGreater(window.notice_area.verticalScrollBar().maximum(), 0)
        self.assertFalse(window.notice_more.isVisible())
        self.assertGreater(window.notice_label.width(), 0.97 * window.notice_area.viewport().width())

    def test_a_notice_is_read_from_the_left_column_to_the_right_under_its_own_heading(self):
        for size in (*window_tests.SIZES, (640, 480)):
            window = self.app_window(size=size)
            self.press(display_window.TEXT_COLOUR_STABLE)
            for heading in ("THE CAMERA", "THE BOXES"):
                self.advance(100)
                self.app.processEvents()
                with self.subTest(size=size, heading=heading):
                    self.assertEqual(window.title.text(), heading)
                    left, right = (widget.geometry() for widget in (window.notice_label, window.notice_more))
                    self.assertLess(left.right(), right.left())
                    if window.plan.text():
                        self.assertLess(window.plan.geometry().bottom(), left.top())
                if heading == "THE CAMERA":
                    self.press(display_window.TEXT_NEXT)
            window.hide()

    def test_a_notice_that_stands_whole_never_asks_for_scrolling_not_even_at_first(self):
        for size in (*window_tests.SIZES, (640, 480)):
            for times in (1, 8):  # The second is too long for any type, and asks at once.
                window = self.app_window(size=size)
                window.config.notices = tuple(notice * times for notice in window.config.notices)
                self.advance(1_300)
                window.buttons[display_window.TEXT_COLOUR_STABLE].click()
                for _ in range(2):  # Two ticks before anything else is handled.
                    self.now += 50 * MS
                    window.tick()
                    with self.subTest(size=size, times=times):
                        self.assertEqual((window.line.text(), window.notice_read),
                                         ("", True) if times == 1 else (display_window.TEXT_SCROLL, False))
                window.hide()

    def test_a_notice_pages_line_is_as_large_as_the_window_it_is_shown_in(self):
        window = self.app_window(size=(640, 480), read_headset=lambda: reading(charger_online=False))
        small = window.line.fontInfo().pixelSize()  # Home's warning, set small so that it fits.
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT)
        self.advance(6_000)
        window.resize(1920, 1080)
        self.app.processEvents()
        self.advance(100)
        self.assertEqual((window.line.text(), window.line.fontInfo().pixelSize()),
                         ("You can start now", window.fontInfo().pixelSize()))
        self.assertGreater(window.fontInfo().pixelSize(), 2 * small)

    def test_the_report_is_handed_on_once_as_soon_as_it_is_final(self):
        kept = []
        window = self.ended(after=kept.append)  # ``append`` answers None: not False, so it counts as saved.
        self.assertEqual((len(kept), kept[0] is window.final, window.saved), (1, True, True))
        self.advance(20_000)
        self.press(display_window.TEXT_CLOSE)
        self.assertEqual((len(kept), window.isVisible()), (1, False))

    def test_start_again_is_offered_only_after_a_clean_run_the_wearer_found_unchanged_and_that_was_saved(self):
        for case, options, name in (
                ("clean", {"again": allowed}, None),
                ("limit", {"again": allowed, "final": report("completed", "output_bound")}, None),
                ("headset off", {"again": allowed, "final": report("presence_ended", "standby")}, None),
                ("no further approval", {}, "no_further_approval"),
                ("something changed", {"again": allowed, "answer": "changed"}, "run_not_as_planned"),
                ("not saved", {"again": allowed, "after": lambda _final: False}, "report_not_saved"),
                ("a problem", {"again": allowed, "final": report("error", "camera_source_failed")}, "run_not_as_planned"),
                ("the approval ran out", {"again": lambda *_: "scope_record_expired"}, "scope_record_expired"),
                ("restarted", {"again": lambda *_: "steamvr_restarted"}, "steamvr_restarted")):
            with self.subTest(case=case):
                window = self.ended(**options)
                self.assertEqual(window.again_name, name)
                self.advance(4_000)
                self.assertEqual(self.offered(), ["Close", "Start again"] if name is None else ["Close"])
                if name is not None and words.again_words(name):
                    self.assertIn(words.again_words(name), window.body.text())
                window.pressed(app_window.TEXT_AGAIN)  # Pressed all the same, it does only what it was offered for.
                self.assertEqual((window.again, window.isVisible()), (name is None, name is not None))

    def test_start_is_held_while_the_run_may_not_start_and_comes_back_by_itself(self):
        now = {"refusal": None}
        window = self.app_window(read_headset=lambda: reading(charger_online=now["refusal"] != "charger_off"),
                                 ready=lambda _reading: now["refusal"])
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT)
        self.advance(6_000)
        self.assertEqual((window.line.text(), window.buttons[display_window.TEXT_START].isEnabled()),
                         ("You can start now", True))
        # Between two looks: the press itself looks, starts nothing, and the page says why.
        now["refusal"] = "steamvr_restarted"
        window.buttons[display_window.TEXT_START].click()
        self.advance(50)
        self.assertEqual((window.phase, window_tests.FakeWorker.made, window.line.text(), window.line.property("warning"),
                          window.buttons[display_window.TEXT_START].isEnabled()),
                         ("notice", [], "SteamVR has restarted since the app opened. Tell the Frame manager.", True, False))
        now["refusal"] = "charger_off"
        self.advance(6_000)
        self.assertEqual((window.line.text(), window.buttons[display_window.TEXT_START].isEnabled()),
                         ("No charger: plug it in first.", False))
        now["refusal"] = None
        self.advance(6_000)
        self.assertEqual((window.line.text(), window.line.property("warning")), ("You can start now", False))
        self.press(display_window.TEXT_START)
        self.assertEqual((window.phase, len(window_tests.FakeWorker.made)), ("run", 1))
        # Home says it too.
        window = self.app_window(ready=lambda _reading: "steamvr_restarted")
        self.assertEqual((window.line.text(), window.line.property("warning")),
                         ("SteamVR has restarted since the app opened. Tell the Frame manager.", True))

    def test_start_again_is_taken_back_when_it_no_longer_holds(self):
        # It was offered; then SteamVR restarts, the headset turns hot, the charger goes. Seen by itself.
        for name in ("steamvr_restarted", "headset_throttled", "charger_off"):
            with self.subTest(name=name):
                now, asked = {"name": None}, []

                def again(_reading, whole, now=now, asked=asked):
                    asked.append(whole)
                    return now["name"]
                window = self.ended(again=again)
                self.advance(4_000)
                self.assertEqual(self.offered(), ["Close", "Start again"])
                now["name"] = name
                self.advance(6_000)
                self.assertEqual((self.offered(), window.again_name), (["Close"], name))
                self.assertIn(words.again_words(name), window.body.text())
                self.assertEqual(asked[0:2], [True, False])  # While it is offered, the readings alone are looked at.
        # Between two looks, or for the record itself: the press looks at everything, and starts nothing.
        for name in ("steamvr_restarted", "scope_record_expired", "scope_run_id_used", "report_place_taken"):
            with self.subTest(press=name):
                now = {"name": None}
                window = self.ended(again=lambda _reading, _whole, now=now: now["name"])
                self.advance(4_000)
                now["name"] = name
                window.buttons[app_window.TEXT_AGAIN].click()
                self.assertEqual((window.again, window.isVisible(), self.offered()), (False, True, ["Close"]))
                self.assertIn(words.again_words(name), window.body.text())

    def test_a_record_that_was_not_saved_is_said_however_the_run_ended(self):
        for final in (None, report("error", "camera_source_failed"), report("cancelled", "stop_button", clean=False)):
            window = self.ended(final, again=allowed, after=lambda _final: False)
            with self.subTest(title=window.title.text()):
                self.assertIn("The record of this run could not be saved. Tell the Frame manager.", window.body.text())
                self.assertEqual(self.offered(), ["Close"])

    def test_stop_never_moves_and_a_press_that_straddles_the_first_frame_counts(self):
        from PySide6 import QtCore, QtTest
        left = QtCore.Qt.MouseButton.LeftButton
        for size in (*window_tests.SIZES, (640, 480)):
            with self.subTest(size=size):
                window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0, size=size)
                self.advance(1_500)
                stop, places = window.buttons[display_window.TEXT_STOP], set()

                def place(stop=stop, places=places, window=window):
                    self.app.processEvents()
                    corner = stop.mapTo(window, QtCore.QPoint(0, 0))
                    places.add((corner.x(), corner.y(), stop.width(), stop.height()))
                place()
                spot = QtCore.QPoint(stop.width() // 2, stop.height() - 8)  # Near its lower edge.
                QtTest.QTest.mousePress(stop, left, pos=spot)
                worker.on_event(("display", "first_frame", self.now))
                self.advance(50)
                place()
                QtTest.QTest.mouseRelease(stop, left, pos=stop.mapFrom(window, QtCore.QPoint(*list(places)[0][:2]) + spot))
                self.assertEqual((worker.stopped, window.body.text()), (1, words.STOPPING))
                place()
                self.assertEqual(len(places), 1, places)
                (x, y, wide, high), = places  # As wide as the page, a sixth of its height, near its lower edge.
                self.assertTrue(wide > 0.94 * size[0] and high > 0.155 * size[1] and y + high > 0.9 * size[1], places)
                window.hide()

    def test_stop_stands_still_and_stays_live_through_a_whole_run_with_warnings_that_come_and_go(self):
        from PySide6 import QtCore
        for size in (*window_tests.SIZES, (640, 480)):
            now, places, strips = [reading()], set(), set()
            window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0, size=size, read_headset=lambda now=now: now[0])
            stop = window.buttons[display_window.TEXT_STOP]
            for tens in range(59):  # From before the boxes come on to their last seconds.
                now[0] = reading(charger_online=False, throttled=True, battery_pct=9.0) if tens // 5 % 2 else reading()
                self.advance(10_000, step=2_500)
                if window.reader.under_way:
                    time.sleep(0.002)  # A moment for the reading's own thread; what it brings is noted next time.
                strips.add(window.strip.words())
                corner = stop.mapTo(window, QtCore.QPoint(0, 0))
                places.add((corner.x(), corner.y(), stop.width(), stop.height(), stop.isEnabled()))
                if tens == 0:
                    worker.on_event(("display", "first_frame", self.now))
            with self.subTest(size=size):
                self.assertEqual((window.phase, window.count.text(), len(places)), ("run", "9:40", 1), places)
                self.assertEqual(strips, {(), ("HEADSET HOT", "NO CHARGER", "BATTERY 9 %")})
                self.press(display_window.TEXT_STOP, wait=False)
                self.assertEqual(worker.stopped, 1)
            window.hide()

    def test_a_hot_headset_gives_start_again_back_by_itself_once_it_has_cooled(self):
        now, asked = {"name": "headset_throttled"}, []

        def again(value, _whole):
            asked.append(value)
            return now["name"]
        window = self.ended(again=again)
        self.assertEqual((self.offered(), len(asked)), (["Close"], 1))
        self.assertIn("Let it rest off your head", window.body.text())
        self.advance(20_000)
        self.assertEqual((self.offered(), 4 <= len(asked) <= 6), (["Close"], True))  # Looked at every five seconds.
        now["name"] = None
        self.advance(6_000)
        self.assertEqual(self.offered(), ["Close", "Start again"])
        self.assertNotIn("rest", window.body.text())

    def test_a_check_for_a_further_run_that_fails_costs_only_the_further_run(self):
        def broken(_reading, _whole):
            raise ValueError("not a refusal")
        window = self.ended(again=broken)
        self.assertEqual((window.title.text(), window.again_name, window.saved), ("DONE", "next_run_not_prepared", True))
        self.assertIn("The app could not prepare another run.", window.body.text())
        self.assertEqual(self.offered(), ["Close"])

    def test_a_reading_that_fails_costs_nothing_but_the_reading(self):
        def broken():
            raise OSError("no such sensor")
        window = self.ended(read_headset=broken, again=lambda value, _whole: "steamvr_not_read" if value is None else None)
        self.assertEqual((window.final["window"]["headset"], window.again_name), (None, "steamvr_not_read"))

    def test_the_longest_words_fit_too(self):
        # In every font of these that is installed: the headset's own is not known here, and one is wider than another.
        from PySide6 import QtGui
        usual, installed = self.app.font(), QtGui.QFontDatabase.families()
        self.addCleanup(self.app.setFont, usual)
        label = window_tests.display_window_label_type()
        final = report("error", "camera_source_failed", clean=False, source="sdk_error",
                       window={"watch": {"state": "held", "answer": "changed"}, "panel_gone": "no"})

        def panel(window):
            window.show_phase("panel")
            window.say_line(words.ANSWER_IN.format(seconds=3))

        def boxes_off(window):
            window.watch_started_after = "headset_back_on"
            window.show_phase("watch")
        pages = (("home", lambda window: None), ("running", lambda window: window.show_phase("run") or window.show_running()),
                 ("are they gone", panel), ("boxes off", boxes_off), ("confirm", lambda window: window.show_phase("confirm")),
                 ("last", lambda window: window.show_phase("result")))
        for family in (None, *(name for name in ("Inter", "DejaVu Sans", "Liberation Sans", "Noto Sans") if name in installed)):
            self.app.setFont(usual if family is None else QtGui.QFont(family))
            for size in (*window_tests.SIZES, (640, 480)):
                # The first page once more with its other line, of a run whose boxes are all cyan.
                for grow, one_colour in ((1.0, False), (1.5, False), (1.0, True), (1.5, True)):
                    window = self.app_window(size=size, one_colour=one_colour,
                                             read_headset=lambda: reading(charger_online=False, throttled=True))
                    window.setStyleSheet(re.sub(r"font-size: (\d+)px",
                                                lambda m: f"font-size: {round(int(m.group(1)) * grow)}px", window.styleSheet()))
                    window.final = final
                    for page, prepare in pages[:1] if one_colour else pages:
                        prepare(window)
                        window.fit_texts()
                        self.app.processEvents()
                        with self.subTest(font=family, size=size, grow=grow, page=page, one_colour=one_colour):
                            for widget in window.findChildren(label):
                                if widget.isVisible() and not window.notice_area.isAncestorOf(widget):
                                    self.assertGreaterEqual(widget.height() + 1, widget.heightForWidth(widget.width()),
                                                            widget.text()[:40])
                                    self.assertLessEqual(widget.mapTo(window, widget.rect().bottomLeft()).y(), size[1])
                            for text, widget in window.buttons.items():
                                corner = widget.mapTo(window, widget.rect().bottomRight())
                                self.assertFalse(widget.isVisible() and (corner.x() > size[0] or corner.y() > size[1]), text)
                    window.hide()

    def test_while_the_boxes_are_on_the_page_is_drawn_once_a_second_and_nothing_else_moves(self):
        window, _worker = self.running()
        self.advance(3_000)
        from PySide6 import QtCore

        class Paints(QtCore.QObject):
            seen = 0

            def eventFilter(self, _watched, event):
                Paints.seen += event.type() == QtCore.QEvent.Type.Paint
                return False
        paints = Paints()
        window.count.installEventFilter(paints)
        window.big.installEventFilter(paints)
        window.installEventFilter(paints)
        for _ in range(200):  # Ten seconds, each tick with its events.
            self.advance(50)
        window.removeEventFilter(paints)
        self.assertTrue(18 <= Paints.seen <= 22, Paints.seen)  # The dial, and the page under it, once a second.
        self.assertFalse(window.motion.isActive())

    def test_a_running_page_shows_a_reading_only_when_it_needs_the_wearer(self):
        now = [reading()]
        window, _worker = self.running(read_headset=lambda: now[0], run_number=(2, 3))
        self.reading_during_the_run(window)
        self.assertEqual((window.strip.name, window.strip.items, window.strip.battery), ("", (), None))
        now[0] = reading(charger_online=False, throttled=True, battery_pct=14.0)
        self.reading_during_the_run(window)  # Large, in the middle, and the ring takes the warning's colour.
        self.assertEqual((window.strip.name, window.strip.words(), window.strip.battery, window.strip.large),
                         ("", ("HEADSET HOT", "NO CHARGER", "BATTERY 14 %"), None, True))
        self.assertEqual((window.count.colour, window.count.legend), (look.AMBER, "BOXES ON"))
        turn, time_shown = window.count.turn, window.count.text()
        now[0] = reading()
        self.reading_during_the_run(window)
        self.assertEqual((window.strip.words(), window.count.colour), ((), look.SOFT))
        self.assertTrue(window.count.turn > turn > 0 and window.count.text() != time_shown)
        now[0] = reading(throttled=True)
        self.reading_during_the_run(window)
        self.press(display_window.TEXT_STOP)
        self.assertEqual((window.strip.words(), window.count.colour), (("HEADSET HOT",), look.SOFT))
        # A warning that stood before the start is there from the first frame on.
        window, _worker = self.running(read_headset=lambda: reading(throttled=True))
        self.assertEqual((window.strip.words(), window.count.colour), (("HEADSET HOT",), look.AMBER))

    def test_a_reading_that_hangs_during_a_run_never_keeps_stop_waiting(self):
        gate, hangs, readers = threading.Event(), [], []
        self.addCleanup(gate.set)

        def read():
            if hangs:
                readers.append(threading.current_thread())
                gate.wait(20)
            return reading()
        window, worker = self.running(read_headset=read)
        hangs.append(True)
        began = time.monotonic()
        self.advance(60_000, step=500)  # Four would be due by now; the first one hangs, and no second is begun.
        self.press(display_window.TEXT_STOP)
        self.assertEqual((worker.stopped, len(readers)), (1, 1))
        self.assertLess(time.monotonic() - began, 10)
        self.assertNotIn(threading.current_thread(), readers)
        worker.on_event(("report", report("cancelled", "stop_button")))  # The end waits for a reading, but not for ever.
        self.advance(50)
        self.assertLess(time.monotonic() - began, 10)
        self.assertEqual((window.phase, window.reading_after), ("watch", None))

    def test_the_ring_tells_the_time_that_is_over_and_the_count_that_is_left(self):
        window, worker = self.running()
        self.advance(150_000, step=1_000)
        self.assertEqual((window.count.text(), window.count.turn, window.count.symbol), ("2:30", 0.25, None))
        worker.on_event(("report", report("cancelled", "stop_button")))
        self.advance(50)
        self.advance(4_000)
        self.assertEqual((window.count.text(), round(window.count.turn, 1)), ("6", 0.6))
        self.advance(7_000)
        self.assertEqual((window.count.text(), window.count.turn, window.count.symbol), ("", None, "look"))
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual((window.count.text(), window.count.turn, window.count.symbol), ("", 1.0, "done"))

    def test_the_light_says_what_goes_on_and_the_page_says_it_too(self):
        def light(window):
            colours = {widget.colour for widget in (window.panel, window.title, window.count)}
            self.assertEqual(len(colours), 1)
            said = window.title.text() or window.body.text()  # While the run is on, there is no heading.
            return next(mood for mood in look.MOODS if look.MOOD_COLOUR[mood] in colours), said
        window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0)
        self.assertEqual(light(window), ("calm", words.STARTING))
        worker.on_event(("display", "first_frame", self.now))
        self.advance(50)
        self.assertEqual(light(window), ("quiet", words.RUNNING))
        self.press(display_window.TEXT_STOP)
        self.assertEqual(light(window), ("quiet", words.STOPPING))
        worker.on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
        self.advance(50)
        self.assertEqual(light(window), ("heed", "ONE QUESTION"))
        self.press(display_window.TEXT_PANEL_GONE)
        self.assertEqual(light(window), ("calm", "LOOK AROUND"))
        off, worker = self.running()
        worker.on_event(("report", report("presence_ended", "standby")))
        self.advance(50)
        self.assertEqual(light(off), ("quiet", "BOXES OFF"))
        self.press(display_window.TEXT_HEADSET_ON)
        self.assertEqual((light(off), off.count.symbol), (("calm", "LOOK AROUND"), "look"))
        for final in (report("error", "overlay_bridge_failed", clean=False), report("presence_ended", "standby", clean=False)):
            still, worker = self.running()  # Boxes that the wearer still sees come before everything else.
            worker.on_event(("report", final))
            self.advance(50)
            self.press(display_window.TEXT_PANEL_SHOWN)
            self.advance(50)
            self.assertEqual((light(still), still.big.text()), (("heed", "PROBLEM"), words.WATCH_BOXES_STILL_THERE))
            if still.watch_started_ns is None:
                self.press(display_window.TEXT_HEADSET_ON)
            self.advance(11_000)
            self.assertEqual((light(still), still.big.text()), (("heed", "PROBLEM"), words.WATCH))
        self.current = window
        self.press(display_window.TEXT_CHANGED)
        self.assertEqual(light(window), ("heed", "PLEASE CONFIRM"))
        self.press(display_window.TEXT_CONFIRM_CHANGED)
        self.assertEqual(light(window), ("heed", "PROBLEM"))
        self.assertEqual(light(self.ended()), ("calm", "DONE"))
        now = [reading(charger_online=False)]
        window = self.app_window(read_headset=lambda: now[0], ready=lambda value: (
            "charger_off" if value["charger_online"] is False else None))
        self.assertEqual(light(window), ("heed", words.APP_NAME))  # What to do first, lit as such, on Home ...
        now[0] = reading()
        self.advance(6_000)
        self.assertEqual(light(window), ("calm", words.APP_NAME))
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT)
        now[0] = reading(charger_online=False)
        self.advance(6_000)
        self.assertEqual(light(window), ("heed", "THE BOXES"))  # ... and where Start is held for it.
        now[0] = reading()
        self.advance(6_000)
        self.assertEqual(light(window), ("calm", "THE BOXES"))
        window = self.app_window()
        self.press(display_window.TEXT_SOMETHING_ELSE)
        self.assertEqual(light(window), ("quiet", "NOT STARTED"))

    def test_the_dial_says_what_the_page_is_about(self):
        window = self.app_window()
        shown = {"home": window.count.symbol}
        self.press(display_window.TEXT_SOMETHING_ELSE)
        shown["not started"] = window.count.symbol
        window, worker = self.running()
        worker.on_event(("report", report("error", "overlay_bridge_failed", clean=False)))
        self.advance(50)
        shown["are they gone"] = window.count.symbol
        self.press(display_window.TEXT_PANEL_GONE)
        self.press(display_window.TEXT_CHANGED)
        shown["confirm"] = window.count.symbol
        self.press(display_window.TEXT_CONFIRM_CHANGED)
        shown["problem"] = window.count.symbol
        shown["done"] = self.ended().count.symbol
        self.assertEqual(shown, {"home": "look", "not started": "idle", "are they gone": "ask", "confirm": "ask",
                                 "problem": "heed", "done": "done"})

    def test_the_strip_says_which_run_it_is_before_and_after_it(self):
        window = self.app_window(run_number=(2, 3))
        self.assertEqual(window.strip.words(), ("RUN 2 OF 3", "CHARGER ON", "97 %"))
        window, worker = self.running(run_number=(2, 3))
        worker.on_event(("report", report("cancelled", "stop_button")))
        self.advance(50)
        self.assertEqual(window.strip.words(), ("RUN 2 OF 3", "CHARGER ON", "97 %"))

    def test_the_movement_has_its_own_timer_while_a_page_arrives_or_a_button_fills(self):
        window = self.app_window()
        self.assertEqual((window.motion.isActive(), window.motion.interval()), (True, app_window.MOTION_MS))
        self.advance(600)
        self.assertEqual((window.panel.there, window.motion.isActive()), (1, True))  # Its buttons still fill.
        self.advance(1_000)
        self.assertFalse(window.motion.isActive())
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.assertTrue(window.motion.isActive())

    def test_nothing_goes_dark_when_the_boxes_come_on_or_go(self):
        window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0)
        self.advance(1_500)
        for change in (lambda: worker.on_event(("display", "first_frame", self.now)),
                       lambda: window.buttons[display_window.TEXT_STOP].click()):
            change()
            self.advance(50)
            self.assertEqual({widget.there for widget in window.arriving()}, {1.0})
        self.assertEqual(window.body.text(), words.STOPPING)

    def test_a_pages_parts_arrive_at_once_and_then_rest(self):
        window = self.app_window()
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.assertLess(window.panel.there, 1)
        there = []
        for _ in range(4):
            self.advance(50)
            there.append(window.panel.there)
        self.assertEqual((there, there[-1], {widget.there for widget in window.arriving()}), (sorted(there), 1, {1}))
        self.advance(3_000)  # Its buttons are live by now.
        self.assertFalse(window.motion.isActive())

    def test_a_button_fills_while_it_cannot_be_pressed_and_is_full_only_when_it_can(self):
        window = self.app_window(hold_start=Path("/nonexistent/release"))
        yes, seen = window.buttons[display_window.TEXT_COLOUR_STABLE], []
        while not yes.isEnabled():
            self.advance(50)
            seen.append(yes.charge)
        self.assertEqual((seen, seen[-1], max(seen[:-1]) < 1, len(seen) > 20), (sorted(seen), 1.0, True, True))
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT)
        self.advance(20_000)  # Start waits for the Frame manager, not for time: it does not fill.
        self.assertEqual((window.buttons[display_window.TEXT_START].charge, window.motion.isActive()), (0.0, False))
        window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0)
        self.advance(5_000)
        self.press(display_window.TEXT_STOP)
        self.advance(3_000)  # Stop was pressed: it does not fill again either.
        self.assertEqual((window.buttons[display_window.TEXT_STOP].charge, worker.stopped), (0.0, 1))
        window = self.app_window(notices=tuple(f"{letter} notice. " * 600 for letter in "AB"))
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.advance(5_000)  # Next waits for the page to be read to its end, not for time.
        self.assertEqual((window.line.text(), window.buttons[display_window.TEXT_NEXT].charge, window.motion.isActive()),
                         (display_window.TEXT_SCROLL, 0.0, False))
        bar = window.notice_area.verticalScrollBar()
        bar.setValue(bar.maximum())
        self.press(display_window.TEXT_NEXT)
        self.advance(5_500)  # And so does Start.
        start = window.buttons[display_window.TEXT_START]
        self.assertEqual((window.line.text()[:6], start.isEnabled(), start.charge), ("Scroll", False, 0.0))
        window = self.app_window()  # A notice that stands whole: Start fills with the seconds that are left.
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT)
        self.advance(2_500)
        self.assertEqual((window.buttons[display_window.TEXT_START].charge, window.line.text()), (0.5, "You can start in 3 s"))

    def test_the_strip_and_the_panel_stand_still_from_page_to_page(self):
        for size in (*window_tests.SIZES, (640, 480)):
            places = set()
            window, worker = self.started(flows.FLOW_LIVE, run_seconds=613.0, size=size)

            def note(window=window, places=places):
                self.app.processEvents()
                places.add((window.strip.geometry().getRect(), window.panel.geometry().getRect()))
            note()
            worker.on_event(("display", "first_frame", self.now))
            self.advance(2_000)
            note()
            self.press(display_window.TEXT_STOP)
            note()
            worker.on_event(("report", report("cancelled", "stop_button", clean=False)))
            self.advance(50)
            note()
            for text in (display_window.TEXT_PANEL_GONE, display_window.TEXT_CHANGED, display_window.TEXT_CONFIRM_CHANGED):
                self.press(text)
                note()
            home = self.app_window(size=size)
            self.app.processEvents()
            places.add((home.strip.geometry().getRect(), home.panel.geometry().getRect()))
            with self.subTest(size=size):
                self.assertEqual((window.phase, len(places)), ("result", 1), places)
            window.hide()
            home.hide()


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class RunAppTests(unittest.TestCase):
    """``run_app``: one frame, one run after the other, each with its own configuration and report."""

    def config(self, number, kept, again=None):
        config = PageTests.config(self, flows.FLOW_LIVE, spec={"run": number}, after=lambda final: kept.append((number, final)),
                                  again=again, read_headset=lambda: dict(SAME))
        config.guard_seconds, config.start_dwell_seconds, config.close_dwell_seconds = 0.03, 0.05, 0.03
        config.watch_seconds = 0.1
        return config

    def setUp(self):
        self.finished = []

    def drive(self, steps, first, following=None):
        """``run_app`` with a hand that presses ``steps`` in order, each once its button is live. A step may be a
        report the worker gives, or a function, which is asked again until it answers something else than False."""
        from PySide6 import QtCore, QtWidgets
        QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        window_tests.FakeWorker.made, steps, seen = [], list(steps), []
        timer = QtCore.QTimer()

        def hand():
            frame = next((widget for widget in QtWidgets.QApplication.topLevelWidgets()
                          if type(widget).__name__ == "Frame" and widget.isVisible()), None)
            if frame is None or not steps:
                return
            page, step = frame.page, steps[0]
            if callable(step):
                if step(frame) is not False:
                    steps.pop(0)
            elif isinstance(step, dict):
                if page.phase == "run" and window_tests.FakeWorker.made:
                    steps.pop(0)
                    worker = window_tests.FakeWorker.made[-1]
                    worker.on_event(("display", "first_frame", page.clock()))
                    worker.on_event(("report", step))
            elif page.buttons[step].isVisible() and page.buttons[step].isEnabled():
                bar = page.notice_area.verticalScrollBar()
                bar.setValue(bar.maximum())
                steps.pop(0)
                seen.append((id(frame), step))
                page.buttons[step].click()
        timer.timeout.connect(hand)
        timer.start(5)
        guard, stuck = QtCore.QTimer(), []  # Never a hang: an app that is stuck is told to close, and the test fails.
        guard.setSingleShot(True)
        guard.timeout.connect(lambda: stuck.append(1) or os.kill(os.getpid(), 15))
        guard.start(10_000)
        try:
            final = app_window.run_app(first, following, worker_factory=window_tests.FakeWorker)
        finally:
            timer.stop()
            guard.stop()
        self.assertEqual((steps, stuck), ([], []))
        return final, seen

    START = (display_window.TEXT_COLOUR_STABLE, display_window.TEXT_NEXT, display_window.TEXT_START) if QT else ()

    @staticmethod
    def told_to_stop(_frame):
        """The window has passed the stop on to its worker."""
        return window_tests.FakeWorker.made[-1].stopped > 0

    def test_start_again_runs_the_next_approval_from_the_first_question_in_the_same_frame(self):
        import shiboken6
        kept, pages = [], []

        def first_page_is_gone(frame):
            self.assertEqual([shiboken6.isValid(page) for page in (pages[0], frame.page)], [False, True])
        one = (*self.START, report("cancelled", "stop_button"), display_window.TEXT_UNCHANGED)
        final, seen = self.drive((lambda frame: pages.append(frame.page), *one, app_window.TEXT_AGAIN, first_page_is_gone,
                                  *one, display_window.TEXT_CLOSE),
                                 self.config(1, kept, again=allowed), lambda: self.config(2, kept))
        self.assertEqual([number for number, _ in kept], [1, 2])
        self.assertIs(final, kept[-1][1])
        self.assertEqual([worker.spec for worker in window_tests.FakeWorker.made], [{"run": 1}, {"run": 2}])
        self.assertEqual(len({frame for frame, _ in seen}), 1)
        for _, kept_report in kept:  # Each run asked and showed everything of its own.
            self.assertEqual((kept_report["window"]["starting_state"], kept_report["window"]["notices_shown"]),
                             ("colour_stable", [1, 2]))

    def test_closing_the_frame_ends_a_run_first_and_its_report_is_kept(self):
        kept = []

        def close(frame):
            self.assertFalse(frame.close())  # Not yet: the run's end comes first.
            self.assertTrue(frame.isVisible())
        final, _ = self.drive((*self.START, close, self.told_to_stop, report("cancelled", "stop_button")),
                              self.config(1, kept), lambda: self.fail("no further run"))
        self.assertEqual((window_tests.FakeWorker.made[0].stopped, len(kept)), (1, 1))
        self.assertEqual((final["reason"], final["window"]["ended_by"]), ("window_closed", "window_closed"))

    def test_a_signal_between_two_runs_ends_the_app_before_the_second_starts(self):
        kept = []

        def following():
            os.kill(os.getpid(), 15)  # Start again was pressed; the next page is not there yet.
            return self.config(2, kept)
        self.drive((*self.START, report("cancelled", "stop_button"), display_window.TEXT_UNCHANGED, app_window.TEXT_AGAIN),
                   self.config(1, kept, again=allowed), following)
        self.assertEqual([(number, final["reason"]) for number, final in kept], [(1, "stop_button"), (2, "signal")])
        self.assertEqual((kept[1][1]["command"]["exit_code"], kept[1][1]["window"]["started_ns"]), (143, None))
        self.assertEqual(len(window_tests.FakeWorker.made), 1)  # Nothing was launched for the second.

    def test_start_again_with_a_close_or_a_signal_in_the_same_moment_closes_the_app(self):
        def closed(frame):
            frame.page.buttons[app_window.TEXT_AGAIN].click()
            frame.close()

        def told(frame):
            os.kill(os.getpid(), 15)
            frame.page.tick()  # The signal is taken up, and then the button is pressed.
            frame.page.buttons[app_window.TEXT_AGAIN].click()

        def live(frame):
            return frame.page.phase == "result" and frame.page.buttons[app_window.TEXT_AGAIN].isEnabled()
        for case, press in (("closed", closed), ("told to close", told)):
            with self.subTest(case=case):
                kept = []
                self.drive((*self.START, report("cancelled", "stop_button"), display_window.TEXT_UNCHANGED, live, press),
                           self.config(1, kept, again=allowed), lambda: self.fail("a further run"))
                self.assertEqual([(number, final["reason"]) for number, final in kept], [(1, "stop_button")])

    def test_a_signal_ends_the_run_and_the_app_with_the_report_kept(self):
        kept = []
        final, _ = self.drive(
            (*self.START, lambda _frame: os.kill(os.getpid(), 15), self.told_to_stop, report("cancelled", "stop_button")),
            self.config(1, kept, again=allowed), lambda: self.fail("no further run"))
        self.assertEqual((final["reason"], final["command"]["exit_code"], len(kept)), ("signal", 143, 1))


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS)
class AppCommandTests(hud_tests.DeviceModeCase):
    """``camera_hud --window --step LIVE`` with further approvals: one record, one run, one report each."""

    def arguments(self, *records, seconds=600, extra=()):
        from tests.test_paired_window import L_D_ALIGNMENT, L_D_REGION, PANEL
        first, *more = records
        return ["--camera", "--allow-camera-input", "--allow-hud-output", "--scope-record", str(first), "--manifest",
                str(self.path), "--step", "LIVE", "--seconds", str(seconds), "--fps", "5", "--layout", PANEL.layout_id,
                "--region", L_D_REGION, "--rotation", "90", "--alignment", L_D_ALIGNMENT, "--window",
                *(item for record in more for item in ("--next-record", str(record))),
                "--report", str(self.out / "app.json"), *extra]

    def live_record(self, **options):
        from tests.test_paired_window import L_D_VIEW, PANEL
        return self.staged("LIVE", **{"hud_config": PANEL, "max_seconds": 600, **L_D_VIEW, **options})[0]

    def main(self, arguments, app):
        """``main`` with the app replaced by ``app(first, following)`` and the headset's readings by ``SAME``."""
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(app_window, "run_app", side_effect=app), \
                mock.patch.object(headset, "read", side_effect=lambda **_: dict(self.reading)), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = camera_hud.main(arguments)
            except SystemExit as error:
                code = error.code
        return code, out.getvalue(), err.getvalue()

    def setUp(self):
        super().setUp()
        self.reading = SAME

    def test_each_run_is_prepared_with_its_own_record_and_saves_its_own_report(self):
        records = [self.live_record() for _ in range(3)]
        hold = self.out / "go"
        specs, answers = [], []

        def app(config, following):
            for number in range(3):
                specs.append((config.spec["argv"], config.watch_seconds, config.hold_start))
                config.read_headset()
                self.assertTrue(config.after({"command": {"exit_code": number}, "run": number}))
                answers.append(config.again(dict(self.reading)))
                if answers[-1] is None:
                    config = following()
        code, printed, shown = self.main(self.arguments(*records, extra=("--watch-seconds", "30", "--hold-start", str(hold))),
                                         app)
        self.assertEqual((code, answers), (2, [None, None, "no_further_approval"]), shown)  # The highest of the runs'.
        for (argv, _, _), record in zip(specs, records):
            self.assertEqual(argv[argv.index("--scope-record") + 1], str(record))
            self.assertFalse({"--next-record", "--window", "--report", "--hold-start"} & set(argv))
        self.assertEqual([(watch, hold_start) for _, watch, hold_start in specs], [(30, hold), (10, None), (10, None)])
        self.assertEqual([json.loads((self.out / name).read_text())["run"] for name in ("app.json", "app-2.json", "app-3.json")],
                         [0, 1, 2])
        self.assertEqual(self.ledger(), [])  # The window spends nothing: each run's own worker does, at its Start.
        self.assertEqual(printed.count('"run":'), 3)

    def test_the_first_page_is_told_whether_the_boxes_tell_sure_from_unsure(self):
        told = []
        for extra in ((), ("--glide", "1.5"), ("--one-colour",), ("--pictures-per-second", "0")):
            code, _, shown = self.main(self.arguments(self.live_record(), self.live_record(), extra=extra),
                                       lambda config, following: told.append((config.one_colour, following().one_colour)))
            self.assertEqual(code, 0, shown)
        self.assertEqual(told, [(False, False), (False, False), (True, True), (True, True)])

    def test_a_report_that_cannot_be_printed_is_still_saved_and_the_exit_code_says_so(self):
        saved = []

        def app(config, _following):
            with mock.patch("builtins.print", side_effect=BrokenPipeError):
                saved.append(config.after({"command": {"exit_code": 0}, "run": 0}))
        code, _, _ = self.main(self.arguments(self.live_record()), app)
        self.assertEqual((code, saved, json.loads((self.out / "app.json").read_text())["run"]), (1, [True], 0))

    def test_a_report_with_the_headsets_readings_passes_the_reports_own_check(self):
        finals = []

        def app(config, _following):  # The command's own ``finish``, which checks the report it returns.
            for after in (config.read_headset(), None):
                block = {**dict.fromkeys(flows.WINDOW_KEYS), "started_ns": 1, "headset": headset.report_block(SAME, after)}
                ended = dict(config.unstarted("sdk_error"), status="cancelled", reason="stop_button")
                finals.append((config.finish(ended, block, None), block["headset"]))
        code, _, shown = self.main(self.arguments(self.live_record()), app)
        self.assertEqual((code, len(finals)), (0, 2), shown)
        for final, block in finals:
            self.assertEqual((final["status"], final["reason"], final["window"]["headset"]),
                             ("cancelled", "stop_button", block))

    def test_start_again_is_refused_by_name_when_the_next_approval_or_the_headset_is_not_good(self):
        cases = (("scope_run_id_used", None, SAME), ("scope_alignment_mismatch", {"alignment": {
            "scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0}}, SAME),
            ("scope_duration_over_record", {"max_seconds": 100}, SAME), ("steamvr_restarted", {}, reading(compositor="5-5")),
            ("headset_throttled", {}, reading(throttled=True)), (None, {}, SAME))
        for index, (expected, options, now) in enumerate(cases):
            with self.subTest(expected=expected):
                record = self.live_record(**(options or {}))
                if options is None:  # Spent already.
                    ledger = self.root / "artifacts/scope-ledger"
                    ledger.mkdir(parents=True, exist_ok=True)
                    (ledger / f"{json.loads(record.read_text())['run_id']}.json").write_text("{}\n")
                answers = []

                def app(config, _following, now=now):
                    config.read_headset()
                    answers.append(config.again(now))
                arguments = self.arguments(self.live_record(), record)
                arguments[arguments.index("--report") + 1] = str(self.out / f"case-{index}.json")
                self.main(arguments, app)
                self.assertEqual(answers, [expected])

    def test_the_guide_quotes_the_apps_words_and_its_further_records_fit_its_live_command(self):
        guide = hud_tests.GuideAndTemplateTests.GUIDE.read_text()
        text = " ".join(guide.split())
        for shown in (words.HOME_QUESTION, app_window.TEXT_AGAIN, display_window.TEXT_CHANGED, words.GONE,
                      words.ASK_AGAIN, *(app_window.BUTTON_WORDS[key] for key in (
                          display_window.TEXT_COLOUR_STABLE, display_window.TEXT_HEADSET_ON, display_window.TEXT_UNCHANGED))):
            self.assertIn(shown, text)
        reader = type("Reader", (), {"GUIDE": hud_tests.GuideAndTemplateTests.GUIDE})()
        (live,) = [arguments for arguments in hud_tests.GuideAndTemplateTests.commands(reader, "scripts/camera_hud.py")
                   if "LIVE" in arguments]
        further = re.findall(r"^  --next-record (\S+) \\$", guide, re.M)
        args = camera_hud.build_parser().parse_args([*live, *(item for path in further for item in ("--next-record", path))])
        records = [args.scope_record, *args.next_record]
        self.assertEqual((len(records), len(set(records)), {path.parent for path in records}),
                         (3, 3, {args.scope_record.parent}))
        self.assertIn(f"`{camera_hud.run_report_path(args.report, 1).name}`", guide)
        args.report = None  # Its directory is the Frame's; the rest of the options' own rules hold.
        camera_hud.check_next_records(camera_hud.build_parser(), args)

    def test_a_further_run_whose_report_would_have_no_place_is_not_offered(self):
        def app(config, _following):
            config.read_headset()
            self.assertIsNone(config.again(dict(SAME)))
            (self.out / "app-2.json").write_text("{}")  # Taken since the window opened.
            self.assertEqual(config.again(dict(SAME)), "report_place_taken")
            self.assertIsNone(config.again(dict(SAME), False))  # The readings alone.
            self.assertEqual(config.again(reading(server="9-9"), False), "steamvr_restarted")
        code, _, shown = self.main(self.arguments(self.live_record(), self.live_record()), app)
        self.assertEqual(code, 0, shown)

    def test_a_further_run_that_cannot_be_prepared_is_not_offered_and_the_app_stays(self):
        def app(config, _following):
            config.read_headset()
            with mock.patch.object(camera_hud, "prepare", side_effect=SystemExit(2)):
                self.assertEqual(config.again(dict(SAME)), "next_run_not_prepared")
        code, _, shown = self.main(self.arguments(self.live_record(), self.live_record()), app)
        self.assertEqual(code, 0, shown)

    def test_no_run_starts_once_steamvr_has_restarted_and_a_further_one_only_on_good_readings(self):
        asked = {"steamvr_restarted": reading(compositor="7-7"), "headset_throttled": reading(throttled=True),
                 "charger_off": reading(charger_online=False), "steamvr_not_read": None, None: SAME}
        answers = []

        def app(config, following):
            config.read_headset()
            answers.append({name: config.ready(now) for name, now in asked.items()})
            answers.append({name: following().ready(now) for name, now in list(asked.items())[:1]})
            answers.append({name: runs[-1].ready(now) for name, now in asked.items()})
        runs, made = [], camera_hud.AppRuns
        with mock.patch.object(camera_hud, "AppRuns", side_effect=lambda *args: runs.append(made(*args)) or runs[-1]):
            code, _, shown = self.main(self.arguments(self.live_record(), self.live_record()), app)
        self.assertEqual(code, 0, shown)
        # The first run: only SteamVR's restart holds it (the Frame manager reads the rest before it).
        self.assertNotIn("steamvr_restarted", [answer for name, answer in answers[0].items() if name != "steamvr_restarted"])
        self.assertEqual(answers[0], {**dict.fromkeys(asked), "steamvr_restarted": "steamvr_restarted"})
        self.assertEqual(answers[2], {name: name for name in asked})

    def test_the_options_own_rules_come_before_anything_is_asked(self):
        record, other = self.live_record(), self.live_record()
        (self.out / "app-2.json").write_text("{}")
        for arguments, said in (
                (self.arguments(record, record), "one record serves one run"),
                (self.arguments(record, other), "app-2.json already exists"),
                (self.arguments(record, *[self.out / f"r{n}.json" for n in range(10)]), "at most 9 further records"),
                ([item for item in self.arguments(record, other) if item != "--window"], "--next-record belongs to --window"),
                ([{"LIVE": "L-D5", "600": "100"}.get(item, item) for item in self.arguments(record, other)],
                 "--next-record belongs to --window")):
            with self.subTest(said=said):
                code, printed, shown = self.main(arguments, lambda *_: self.fail("the app opened"))
                self.assertEqual((code, printed), (2, ""))
                self.assertIn(said, shown)
        self.assertEqual(self.ledger(), [])


if __name__ == "__main__":
    unittest.main()
