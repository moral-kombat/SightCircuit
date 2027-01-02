"""Copies on two panels in turn (``SIGHTCIRCUIT_PICTURES=copies-in-turn``, work-order item L49) on a pretend runtime.

``tests/fixtures/fake_vrclient.cpp`` is told that a panel given a copy is loaded some milliseconds later, and says so by
the event that the header names. That the panel is empty until then is this file's reckoning from the calls (``seen``),
after public reports; whether it is so on the headset, and whether the wearer sees any of it, is not shown here.
"""
import importlib.util
import math
import signal
import tempfile
import time
import types
import unittest

from sightcircuit.hud.contract import HUD_CONFIG
from sightcircuit.overlay import DEFAULT_BRIDGE, visibility_packet
from tests import fake_vrclient, test_fixed_hud_runtime as strip
from tests.test_fixed_hud_runtime import MS, Run, tile

FIRST, SECOND = None, 8  # The fake's log names every panel but the first.
LIFE = 950 * MS
WITH_HEAD, IN_ROOM = PLACES = ("SetOverlayTransformTrackedDeviceRelative", "SetOverlayTransformAbsolute")
CALLS = ("CreateOverlay", "SetOverlayRaw", *PLACES, "ShowOverlay", "HideOverlay", "ClearOverlayTexture", "DestroyOverlay")
CLEAR = 2  # Copies that are clear all over, one for each panel, before anything is shown.


def in_view(call):
    """Where a call puts its panel: in the room or before the eyes, or behind the head."""
    return call["call"] == IN_ROOM or call["z"] < 0


def seen(calls, loads_ns):
    """How long, from the first moment a picture is there to the last, none was and two were, in nanoseconds. A panel's
    picture is there while it is shown, in view, and loaded: so long after the copy's call returned."""
    panels, changes = {}, []
    for call in calls:
        panels.setdefault(call.get("panel"), {"up": False, "view": False})
        if call["call"] == "SetOverlayRaw":
            changes += [(call["start_ns"], call.get("panel"), "loaded", False), (call["end_ns"] + loads_ns, call.get("panel"), "loaded", True)]
        elif call["call"] in ("ShowOverlay", "HideOverlay"):
            changes.append((call["end_ns"], call.get("panel"), "up", call["call"] == "ShowOverlay"))
        elif call["call"] in PLACES:
            changes.append((call["end_ns"], call.get("panel"), "view", in_view(call)))
    spells, state = [], {name: dict(one, loaded=False) for name, one in panels.items()}
    for at, panel, what, value in sorted(changes, key=lambda change: change[0]):
        state[panel][what] = value
        spells.append((at, sum(one["up"] and one["loaded"] and one["view"] for one in state.values())))
    there = [index for index, (_, many) in enumerate(spells) if many]
    spells = spells[there[0]:there[-1] + 2]
    return tuple(sum(after - at for (at, many), (after, _) in zip(spells, spells[1:]) if many == wanted) for wanted in (0, 2))


@unittest.skipUnless(DEFAULT_BRIDGE.is_file() and fake_vrclient.available(),
                     "Needs scripts/build_overlay_bridge.sh, its SDK checkout and g++")
class TwoPanelCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, _ = fake_vrclient.runtime(cls.directory.name)

    def run_bridge(self, loads="8", **fake):
        """``loads``: in how many milliseconds each picture is loaded, in order, and then the last. Not at all: 0."""
        before = "0" if loads == "0" else "1"  # A runtime that never says so does not say it of the clear ones either.
        return Run(self, **{"SIGHTCIRCUIT_PICTURES": "copies-in-turn", "FAKE_VR_LOADS_MS": f"{before},{before},{loads}", **fake})

    def own(self, run, *names):
        """The calls after both panels have got their clear copy: those for the pictures of the run."""
        calls = run.calls(*CALLS)
        clear = [(index, one) for index, one in enumerate(calls) if one["call"] == "SetOverlayRaw"][:CLEAR]
        self.assertEqual([(one["first"], one.get("panel"), one["visible"]) for _, one in clear], [(0, FIRST, False), (0, SECOND, False)])
        self.assertNotIn("ShowOverlay", [one["call"] for one in calls[:clear[-1][0]]])
        return [one for one in calls[clear[-1][0] + 1:] if not names or one["call"] in names]

    def send(self, run, count, first=1, life_ns=LIFE, pause=0.0):
        for number in range(first, first + count):
            run.send(tile(number, time.monotonic_ns(), life_ns, mark=number))
            run.wait("frame_presented", number)
            time.sleep(pause)

    def finished(self, run, **options):
        """A clean end: both panels hidden, and by the runtime's word, then cleared, then destroyed."""
        code, report = run.finish(**options)
        self.assertEqual((code, report["exit_code"], report["cleanup_ok"], report["hide_returned_ok"], report["retirement_hide_confirmed"],
                          report["clear_texture_returned_ok"], report["destroy_returned_ok"]), (0, 0, True, True, True, True, True), report)
        self.assert_taken_away(run)
        self.assert_one_in_view(run)
        return report

    def assert_one_in_view(self, run):
        """One panel stands in view, and two only between the two calls of a change of places. What is copied to a panel in the
        run is copied behind the head. So, but for the moment of the change, it does not matter which of two panels the runtime
        draws over the other, or whether the nearer one hides the other also where it is clear: by a public report they hide
        each other so on this headset."""
        view, copies, change = {}, 0, None
        for call in run.calls(*CALLS):
            panel = call.get("panel")
            self.assertFalse(change is not None and (call["call"] not in PLACES or in_view(call) or panel == change), call)
            if call["call"] in PLACES:
                view[panel] = in_view(call)
                change = panel if len(view) == 2 and all(view.values()) else None
                self.assertTrue(len(view) == 1 or any(view.values()), call)
            elif call["call"] == "SetOverlayRaw":
                copies += 1
                self.assertFalse(copies > CLEAR and view[panel], call)
        self.assertEqual(({one["value"] for one in run.calls("SetOverlayAlpha")}, len(run.calls("SetOverlayAlpha"))), ({HUD_CONFIG.opacity}, 2))

    def assert_taken_away(self, run):
        last = run.calls(*CALLS)[-6:]
        self.assertEqual([one["call"] for one in last], [name for name in ("HideOverlay", "ClearOverlayTexture", "DestroyOverlay") for _ in "ab"])
        for one, other in zip(last[::2], last[1::2]):
            self.assertEqual({one.get("panel"), other.get("panel")}, {FIRST, SECOND})
        self.assertIs(last[-1]["visible"], False)

    def waited_out(self, run):
        """The bridge's own end, after an error: ``(exit code, report)``."""
        code, report = run.finish(stop=False)
        self.assert_taken_away(run)
        return code, report


class InTurnTests(TwoPanelCase):
    def test_each_picture_goes_to_the_panel_behind_the_head_and_then_they_change_places(self):
        run = self.run_bridge()
        ready = run.wait("ready")
        self.assertEqual((ready["pictures"], ready["pictures_in_turn"], "pictures_copied_reason" in ready), ("copied", True, False))
        self.send(run, 4)
        report = self.finished(run)
        self.assertEqual([(one["call"], one.get("panel")) for one in run.calls(*CALLS)[:2]], [("CreateOverlay", FIRST), ("CreateOverlay", SECOND)])
        calls = self.own(run)
        copies = [index for index, one in enumerate(calls) if one["call"] == "SetOverlayRaw"]
        self.assertEqual([(calls[at]["first"], calls[at].get("panel")) for at in copies],
                         [(1, SECOND), (2, FIRST), (3, SECOND), (4, FIRST)])
        for number, at in enumerate(copies):
            new, old = (SECOND, FIRST) if number % 2 == 0 else (FIRST, SECOND)
            (up, down), after = calls[at + 1:at + 3], [one["call"] for one in calls[at + 3:at + 5]]
            self.assertEqual([(one["call"], one.get("panel"), in_view(one)) for one in (up, down)],
                             [(WITH_HEAD, new, True), (WITH_HEAD, old, False)])  # The new one first.
            self.assertGreaterEqual(up["start_ns"] - calls[at]["end_ns"], 8 * MS)  # Not before it is loaded,
            self.assertLess(up["start_ns"] - calls[at]["end_ns"], 40 * MS)  # and then soon.
            # Both are shown with the first picture, and no call follows the others'.
            self.assertEqual(after, ["ShowOverlay", "ShowOverlay"] if number == 0 else
                             ["SetOverlayRaw", WITH_HEAD] if number < 3 else ["HideOverlay", "HideOverlay"])
        block = report["pictures"]
        self.assertEqual((block["asked"], block["way"], block["in_turn"], block["copied"], block["loaded"], block["not_loaded_in_time"],
                          block["placed_in_room"], block["placed_with_head"]), ("copies-in-turn", "copied", True, 4, 4, 0, 0, 0))
        self.assertTrue(8 <= block["load_mean_ms"] <= block["load_max_ms"] < 40, block)

    def test_both_panels_are_made_alike_and_one_stands_as_far_behind_the_head_as_the_other_before_it(self):
        run = self.run_bridge(FAKE_VR_LOG_QUERIES="1")
        self.finished(run)
        for name, keys in (("SetOverlayInputMethod", ()), ("SetOverlayTextureColorSpace", ()), ("SetOverlayWidthInMeters", ("value",)),
                           ("SetOverlayAlpha", ("value",)), (WITH_HEAD, ("x", "y"))):
            first, second = run.calls(name)
            self.assertEqual(([first[key] for key in keys], first.get("panel"), second["panel"]), ([second[key] for key in keys], FIRST, SECOND))
        self.assertEqual((first["z"], second["z"]), (-HUD_CONFIG.distance_m, HUD_CONFIG.distance_m))
        # Neither shows a picture of a run before it has one: what they are given first is clear.
        self.assertEqual(self.own(run, "SetOverlayRaw", "ShowOverlay"), [])

    def test_there_is_always_a_picture_while_one_follows_another_and_with_one_panel_there_is_not(self):
        for asked, two in (("copies-in-turn", True), ("copies", False)):
            with self.subTest(asked):
                run = self.run_bridge(SIGHTCIRCUIT_PICTURES=asked, **({} if two else {"FAKE_VR_LOADS_MS": "8"}))
                self.send(run, 12, pause=0.015)
                code, report = run.finish()
                self.assertEqual((code, report["cleanup_ok"], report["pictures"]["in_turn"]), (0, True, two))
                none, both = seen(run.calls(*CALLS), 8 * MS)
                if two:
                    self.assertEqual(none, 0)
                    self.assertLess(both, 12 * 5 * MS)  # For a moment at each change.
                else:
                    self.assertGreaterEqual(none, 11 * 8 * MS)

    def test_a_runtime_that_loads_slowly_is_waited_for_and_each_picture_by_its_own_word(self):
        # At 100 and at 40 ms from one picture to the next: then a panel's next copy comes before the last one's word was read.
        for pause in (0.1, 0.04):
            with self.subTest(pause=pause):
                run = self.run_bridge(loads="70")
                for number in range(1, 11):
                    run.send(tile(number, time.monotonic_ns(), LIFE, mark=number))
                    time.sleep(pause)
                run.wait("frame_presented", 10)
                block = self.finished(run)["pictures"]
                self.assertEqual((block["copied"], block["loaded"], block["not_loaded_in_time"]), (10, 10, 0))
                self.assertGreaterEqual(block["load_mean_ms"], 69)
                self.assertEqual(seen(run.calls(*CALLS), 70 * MS)[0], 0)

    def test_the_picture_that_is_up_stays_while_a_slow_one_loads_also_after_equal_ones(self):
        run = self.run_bridge(loads="8,8,200,8")
        self.send(run, 2, pause=0.1)
        for number in range(3, 9):
            run.send(tile(number, time.monotonic_ns(), LIFE, mark=2))  # Equal to the one that is up: not copied.
            time.sleep(0.05)
        run.send(tile(9, time.monotonic_ns(), LIFE, mark=9))
        run.wait("frame_presented", 9)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["unchanged_not_sent"], block["not_loaded_in_time"]), (3, 6, 0))
        third = self.own(run, "SetOverlayRaw", WITH_HEAD)[6:8]
        self.assertEqual([one["call"] for one in third], ["SetOverlayRaw", WITH_HEAD])
        self.assertGreaterEqual(third[1]["start_ns"] - third[0]["end_ns"], 200 * MS)

    def test_a_picture_that_runs_out_takes_both_panels_down_and_the_next_one_brings_both_back(self):
        run = self.run_bridge()
        run.send(tile(1, time.monotonic_ns(), 200 * MS, mark=1))
        expired = run.wait("frame_expired")
        self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"], expired["outcome"]), (True, False, "hidden"))
        self.assertIsNotNone(expired["hidden_event_ns"])
        self.send(run, 1, first=2)
        self.finished(run)
        drawing = [(one["call"], one.get("panel")) for one in self.own(run, "SetOverlayRaw", "ShowOverlay", "HideOverlay")]
        self.assertEqual(drawing, [("SetOverlayRaw", SECOND), ("ShowOverlay", SECOND), ("ShowOverlay", FIRST),
                                   ("HideOverlay", SECOND), ("HideOverlay", FIRST),
                                   ("SetOverlayRaw", FIRST), ("ShowOverlay", FIRST), ("ShowOverlay", SECOND),
                                   ("HideOverlay", FIRST), ("HideOverlay", SECOND)])

    def test_a_picture_that_is_up_already_is_not_copied_again_and_keeps_its_new_deadline(self):
        run = self.run_bridge()
        for number, mark in enumerate((5, 5, 5), 1):
            at = time.monotonic_ns()
            run.send(tile(number, at, 300 * MS, mark=mark))
            run.wait("frame_presented", number)
            time.sleep(0.1)
        expired = run.wait("frame_expired")
        self.assertEqual((expired["frame_id"], expired["deadline_ns"]), (3, at + 300 * MS))
        self.assertEqual([len(self.own(run, name)) for name in ("SetOverlayRaw", WITH_HEAD, IN_ROOM)], [1, 2, 0])
        for number, mark in ((4, 5), (5, 6), (6, 5)):  # Taken down since, then another, then the first again: each is copied.
            run.send(tile(number, time.monotonic_ns(), LIFE, mark=mark))
            run.wait("frame_presented", number)
        block = self.finished(run)["pictures"]
        self.assertEqual(([one["first"] for one in self.own(run, "SetOverlayRaw")], block["copied"], block["unchanged_not_sent"]), ([5, 5, 6, 5], 4, 2))

    def test_a_runtime_that_never_says_so_is_waited_for_five_times_and_then_for_two_pictures_of_its_own(self):
        run = self.run_bridge(loads="0")
        for number in range(1, 10):
            run.send(tile(number, time.monotonic_ns(), LIFE, mark=5))  # Equal ones too: nobody said that the one before is there.
            run.wait("frame_presented", number)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["loaded"], block["not_loaded_in_time"], block["load_mean_ms"], block["load_max_ms"],
                          block["unchanged_not_sent"]), (9, 0, 9, None, None, 0))
        calls = self.own(run, "SetOverlayRaw", WITH_HEAD)
        waits = [(after["start_ns"] - one["end_ns"]) / MS for one, after in zip(calls, calls[1:]) if one["call"] == "SetOverlayRaw"]
        self.assertTrue(all(60 <= wait < 90 for wait in waits[:5]) and all(25 <= wait < 55 for wait in waits[5:]), waits)

    def test_one_that_takes_far_too_long_is_shown_all_the_same_and_its_word_is_not_taken_for_the_next(self):
        run = self.run_bridge(loads="400,8,40")
        self.send(run, 1)  # Shown after 250 ms, loaded or not.
        time.sleep(0.2)
        self.send(run, 2, first=2)  # The third goes to the first one's panel, which has said by now that the first is loaded.
        block = self.finished(run)["pictures"]
        self.assertEqual((block["loaded"], block["not_loaded_in_time"]), (3, 1))
        calls = self.own(run, "SetOverlayRaw", WITH_HEAD)
        waits = [(after["start_ns"] - one["end_ns"]) / MS for one, after in zip(calls, calls[1:]) if one["call"] == "SetOverlayRaw"]
        self.assertTrue(250 <= waits[0] < 290 and 8 <= waits[1] < 35 and 40 <= waits[2] < 70, waits)

    def test_a_word_that_never_comes_holds_up_its_own_picture_and_no_other(self):
        run = self.run_bridge(loads="8,8,0,8")  # Of the third nothing is ever said.
        self.send(run, 9, pause=0.03)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["loaded"], block["not_loaded_in_time"]), (9, 8, 1))
        calls = self.own(run, "SetOverlayRaw", WITH_HEAD)
        waits = [(after["start_ns"] - one["end_ns"]) / MS for one, after in zip(calls, calls[1:]) if one["call"] == "SetOverlayRaw"]
        self.assertTrue(250 <= waits[2] < 290 and all(8 <= wait < 35 for wait in waits[:2] + waits[3:]), waits)

    def test_a_runtime_that_stops_saying_so_does_not_hold_up_every_picture_and_is_heard_again(self):
        # Of the clear ones it says it, then of seven nothing, then again; and the last four take longer than the short wait.
        run = self.run_bridge(loads="0,0,0,0,0,0,0,8,8,8,8,8,40")
        self.send(run, 7)
        self.send(run, 9, first=8, pause=0.03)
        block = self.finished(run)["pictures"]
        calls = self.own(run, "SetOverlayRaw", WITH_HEAD)
        waits = [(after["start_ns"] - one["end_ns"]) / MS for one, after in zip(calls, calls[1:]) if one["call"] == "SetOverlayRaw"]
        self.assertTrue(all(250 <= wait < 290 for wait in waits[:5]) and all(25 <= wait < 55 for wait in waits[5:7]), waits)
        # The first words are taken for the copies before: a wait or two more, and then each picture has its own.
        self.assertLess(sum(waits[7:12]), 2 * 290 + 3 * 35)
        self.assertTrue(all(8 <= wait < 35 for wait in waits[10:12]) and all(40 <= wait < 70 for wait in waits[12:]), waits)
        self.assertEqual((block["copied"], block["loaded"]), (16, 9))

    def test_a_late_word_for_a_clear_picture_is_not_counted_for_the_runs_own(self):
        run = Run(self, SIGHTCIRCUIT_PICTURES="copies-in-turn", FAKE_VR_LOADS_MS="160,160,8")  # The bridge waits 100 ms for them.
        time.sleep(0.1)
        self.send(run, 4, pause=0.02)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["loaded"], block["not_loaded_in_time"]), (4, 4, 0))
        self.assertTrue(8 <= block["load_mean_ms"] <= block["load_max_ms"] < 40, block)

    def test_an_event_that_came_while_a_picture_was_waited_for_is_not_called_missing(self):
        run = self.run_bridge(loads="8,0,8", FAKE_VR_EVENT_DELAY_MS="10")
        self.send(run, 1)
        run.send(visibility_packet(1, False))
        run.send(tile(2, time.monotonic_ns(), LIFE, mark=2))  # Nothing is said of it: 250 ms in which nobody looks.
        run.wait("frame_presented", 2)
        hidden = run.wait("overlay_hidden")
        self.assertGreaterEqual(hidden["observed_ns"] - run.named("hide_requested")[0]["request_ns"], 250 * MS)
        report = self.finished(run)
        self.assertEqual((run.named("visibility_event_missing"), report["visibility_events_missing"]), ([], 0))

    def test_what_is_up_is_not_up_for_longer_while_the_next_one_loads(self):
        run = self.run_bridge(loads="8,500")
        start = time.monotonic_ns()
        run.send(tile(1, start, 300 * MS, mark=1))
        run.wait("frame_presented")
        time.sleep(max(0, (start + 280 * MS - time.monotonic_ns()) / 1e9))
        run.send(tile(2, time.monotonic_ns(), LIFE, mark=2))
        run.wait("frame_presented", 2)
        self.finished(run)
        gone = [one for one in self.own(run, WITH_HEAD) if not in_view(one)][-1]
        self.assertEqual(gone["panel"], SECOND)
        self.assertLess(gone["start_ns"], start + 300 * MS + 30 * MS)  # By its deadline, and not by the 250 ms of the wait.
        self.assertEqual([line["outcome"] for line in run.named("frame_expired")], ["replaced"])

    def test_after_a_signal_in_the_wait_nothing_is_shown(self):
        for up in (False, True):
            with self.subTest(up=up):
                run = self.run_bridge(loads="8,900" if up else "900")
                if up:
                    self.send(run, 1)
                run.send(tile(2, time.monotonic_ns(), LIFE, mark=2))
                end = time.monotonic() + 5
                while len(run.calls("SetOverlayRaw")) < CLEAR + 1 + up and time.monotonic() < end:
                    time.sleep(0.002)
                time.sleep(0.01)
                sent = time.monotonic_ns()
                run.process.send_signal(signal.SIGTERM)
                report = self.finished(run, stop=False)
                self.assertEqual((report["status"], len(run.named("frame_presented"))), ("stopped", int(up)))
                later = [one for one in run.calls(*CALLS) if one["start_ns"] > sent]
                self.assertEqual([one["call"] for one in later if one["call"] in ("ShowOverlay", *PLACES, "SetOverlayRaw")], [])
                self.assertLess(later[0]["start_ns"] - sent, 60 * MS)  # And the wait ends at once.

    def test_a_panel_that_does_not_go_ends_the_run_and_the_other_is_taken_down_all_the_same(self):
        # The first two hides are those before anything is shown; the next two the take-down's.
        for refused in ("3", "4"):
            with self.subTest(refused=refused):
                run = self.run_bridge(FAKE_VR_HideOverlay_FAIL=refused)
                run.send(tile(1, time.monotonic_ns(), 150 * MS, mark=1))
                expired = run.wait("frame_expired")
                self.assertIs(expired["hide_ok"], False)
                code, report = self.waited_out(run)
                self.assertEqual((code, report["error"]), (1, "HideOverlay:VROverlayError_RequestFailed"))
                self.assertEqual(len(run.calls("HideOverlay")), 6)  # Both asked for, and both again at the end.
                self.assertEqual((report["cleanup_ok"], report["retirement_hide_confirmed"]), (True, True))

    def test_a_take_down_that_is_asked_for_is_asked_of_both_whatever_the_first_one_says(self):
        for refused in ("3", "4"):  # The first two hides are those before anything is shown.
            with self.subTest(refused=refused):
                run = self.run_bridge(FAKE_VR_HideOverlay_FAIL=refused)
                self.send(run, 1)
                run.send(visibility_packet(1, False))
                code, report = self.waited_out(run)
                self.assertEqual((code, report["error"], report["cleanup_ok"]), (1, "HideOverlay:VROverlayError_RequestFailed", True))
                self.assertEqual([one.get("panel") for one in run.calls("HideOverlay")[2:]], [SECOND, FIRST] * 2)

    def test_a_hide_that_one_panel_does_not_answer_is_not_answered(self):
        for stays in ("7", "8"):  # The one that is seen after the first picture is 8.
            with self.subTest(stays=stays):
                run = self.run_bridge(**{f"FAKE_VR_STICKY_VISIBLE_P{stays}": "1"})
                run.send(tile(1, time.monotonic_ns(), 150 * MS, mark=1))
                expired = run.wait("frame_expired")
                self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"], expired["withdrawal_settled"], expired["settled_by"],
                                  expired["api_hidden_ns"], expired["hidden_event_ns"]), (True, True, False, None, None, None))
                code, report = run.finish(stop=False)
                self.assertEqual((code, report["error"], report["cleanup_ok"], report["retirement_hide_confirmed"]),
                                 (1, "overlay_visible_after_hide", False, False))
                self.assertEqual(len(run.calls("DestroyOverlay")), 2)  # Whatever they answer, both are taken away.

    def test_a_refused_call_on_either_panel_ends_the_run_with_both_taken_down(self):
        cases = (("FAKE_VR_ShowOverlay_FAIL", "1", "ShowOverlay"), ("FAKE_VR_ShowOverlay_FAIL", "2", "ShowOverlay"),
                 (f"FAKE_VR_{WITH_HEAD}_FAIL", "3", WITH_HEAD), (f"FAKE_VR_{WITH_HEAD}_FAIL", "4", WITH_HEAD),
                 ("FAKE_VR_SetOverlayRaw_FAIL", "3", "SetOverlayRaw"))
        for name, number, call in cases:
            with self.subTest(name=name, number=number):
                run = self.run_bridge(**{name: number})
                run.send(tile(1, time.monotonic_ns(), LIFE, mark=1))
                code, report = self.waited_out(run)
                self.assertEqual((code, report["error"], report["cleanup_ok"], report["retirement_hide_confirmed"]),
                                 (1, f"{call}:VROverlayError_RequestFailed", True, True))
        # The first panel's show went through and the second's did not: that the first is up is known, and that it stays so.
        run = self.run_bridge(FAKE_VR_ShowOverlay_FAIL="2", FAKE_VR_STICKY_VISIBLE_P8="1")
        run.send(tile(1, time.monotonic_ns(), LIFE, mark=1))
        code, report = run.finish(stop=False)
        self.assertEqual((code, report["cleanup_ok"], report["retirement_hide_confirmed"]), (1, False, False))

    def test_take_downs_and_shows_are_told_apart_however_the_runtime_answers(self):
        slow = {"FAKE_VR_HIDE_LAG_MS": "90"}
        for fake in (slow, {**slow, "FAKE_VR_EVENTS_ON_CHANGE_ONLY": "1"}, {**slow, "FAKE_VR_HIDDEN_ON_CHANGE_ONLY": "1"},
                     {**slow, "FAKE_VR_SHOW_FLUSHES_HIDES": "1"}, {"FAKE_VR_ORDERED_LAG_MS": "40"}, {"FAKE_VR_HIDE_EVENT_ONLY": "650"},
                     {"FAKE_VR_EVENT_DELAY_MS": "60"}, {"FAKE_VR_SHOW_READING_LAG_MS": "120"}, {"FAKE_VR_NEEDS_PICTURE": "1"},
                     {"FAKE_VR_HIDE_LAG_MS_P7": "40", "FAKE_VR_HIDE_LAG_MS_P8": "180"}, {"FAKE_VR_HIDE_LAG_MS_P7": "180"},
                     {"FAKE_VR_EVENT_DELAY_MS_P8": "90", "FAKE_VR_HIDE_EVENT_ONLY_P7": "650"}):
            with self.subTest(fake=fake):
                run = self.run_bridge(**fake)
                for number, life in enumerate((130, 130, 950, 130), 1):
                    run.send(tile(number, time.monotonic_ns(), life * MS, mark=number))
                    run.wait("frame_presented", number)
                    if life == 130:
                        run.wait("frame_expired", len(run.named("frame_expired")) + 1)
                self.send(run, 2, first=5)
                report = self.finished(run)
                self.assertEqual((report["status"], report["frames_received"]), ("closed", 6))
                self.assertTrue(all(line["hide_ok"] for line in run.named("frame_expired")))

    def test_a_runtime_that_calls_a_panel_out_of_the_view_not_visible_ends_the_run_by_name_with_nothing_up(self):
        """It never answers the show of the panel behind the head, nor the hide after it. Whether SteamVR is such a one is not
        known ("visible to someone", ``openvr.h``). This is how it would look; with copies to one panel nothing is amiss."""
        for way in ("copies-in-turn", "copies-in-room", "copies"):
            with self.subTest(way):
                run = self.run_bridge(SIGHTCIRCUIT_PICTURES=way, FAKE_VR_VISIBLE_IN_VIEW="1")
                run.send(tile(1, time.monotonic_ns(), 200 * MS, mark=1))
                line = run.wait("frame_expired")
                self.assertEqual((line["hide_ok"], line["api_visible_after_hide"], line["withdrawal_settled"]), (True, False, way == "copies"), line)
                code, report = run.finish(stop=way == "copies")
                self.assertEqual((code, report.get("error"), report["hide_returned_ok"], report["destroy_returned_ok"]),
                                 (0, None, True, True) if way == "copies" else (1, "overlay_visible_after_hide", True, True))

    def test_no_show_is_called_over_either_panels_unanswered_hide(self):
        for slow in ("7", "8"):
            with self.subTest(slow=slow):
                run = self.run_bridge(**{f"FAKE_VR_HIDE_LAG_MS_P{slow}": "180"})
                self.send(run, 1)
                # The request's own line comes when both panels have said so, not with the first.
                run.send(visibility_packet(1, False))
                self.assertGreaterEqual(run.wait("overlay_hidden")["observed_ns"] - run.named("hide_requested")[0]["request_ns"], 180 * MS)
                run.send(visibility_packet(2, True))
                run.wait("overlay_shown")
                run.send(visibility_packet(3, False))  # And a show right after a hide.
                run.send(visibility_packet(4, True))
                run.wait("show_returned", 2)
                self.finished(run)
                again = self.own(run, "ShowOverlay")[4]
                self.assertGreaterEqual(again["start_ns"] - run.named("hide_requested")[1]["request_ns"], 180 * MS)

    def test_a_show_has_turned_when_both_panels_are_up(self):
        for slow in ("7", "8"):
            with self.subTest(slow=slow):
                run = self.run_bridge(**{f"FAKE_VR_SHOW_READING_LAG_MS_P{slow}": "150"})
                self.send(run, 1)
                time.sleep(0.25)
                run.send(visibility_packet(1, False))
                run.wait("visibility_api_reading")
                run.send(visibility_packet(2, True))
                turned = run.wait("visibility_api_reading", 2)
                self.assertEqual((turned["hide"], turned["outcome"]), (False, "turned"))
                self.assertGreaterEqual(turned["api_turned_after_request_ms"], 150)
                self.finished(run)

    def test_a_panel_the_runtime_took_down_by_itself_is_shown_again_with_the_next_picture(self):
        for gone in ("7", "8"):
            with self.subTest(gone=gone):
                run = self.run_bridge(**{f"FAKE_VR_HIDES_ITSELF_MS_P{gone}": "100"})
                self.send(run, 1)
                time.sleep(0.2)
                self.send(run, 1, first=2)
                shows = self.own(run, "ShowOverlay")
                self.assertEqual((len(shows), {one["visible"] for one in shows}), (4, {True}))
                self.finished(run)

    def test_a_copy_that_cannot_be_read_ends_the_run_and_is_never_seen(self):
        run = self.run_bridge(FAKE_VR_COPY_FAILS=str(CLEAR + 2))
        self.send(run, 1)
        run.send(tile(2, time.monotonic_ns(), LIFE, mark=2))
        code, report = self.waited_out(run)
        self.assertEqual((code, report["error"], report["cleanup_ok"]), (1, "overlay_image_failed", True))
        self.assertEqual([one["call"] for one in self.own(run, "SetOverlayRaw", WITH_HEAD)], ["SetOverlayRaw", WITH_HEAD, WITH_HEAD, "SetOverlayRaw"])

    def test_a_runtime_that_makes_no_second_panel_ends_the_run_before_it_is_ready(self):
        run = object.__new__(Run)
        with self.assertRaises(AssertionError):
            run.__init__(self, SIGHTCIRCUIT_PICTURES="copies-in-turn", FAKE_VR_CreateOverlay_FAIL="2")
        code, report = run.finish(stop=False)
        self.assertEqual((code, report["error"], report["pictures"]["asked"], report["pictures"]["in_turn"]),
                         (1, "CreateOverlay:VROverlayError_RequestFailed", "copies-in-turn", False))
        self.assertEqual(run.calls("ShowOverlay"), [])

    def test_only_this_way_has_two_panels(self):
        for asked in (None, "", "copies", "shared", "copies-in-turns", "Copies-in-turn"):
            with self.subTest(asked=asked):
                run = self.run_bridge(**({} if asked is None else {"SIGHTCIRCUIT_PICTURES": asked}))
                if asked is None:
                    self.assertEqual(len(run.calls("CreateOverlay")), 2)
                    self.finished(run)
                    continue
                self.assertNotIn("pictures_in_turn", run.wait("ready"))
                self.send(run, 2)
                code, report = run.finish()
                self.assertEqual((code, len(run.calls("CreateOverlay")), report["pictures"]["in_turn"], report["pictures"]["loaded"]), (0, 1, False, 0))
                self.assertEqual([one["call"] for one in run.calls()][1:5], ["SetOverlayRaw", "ShowOverlay"] * 2)


DELAY = 30 * MS  # ``kCameraDelayMs``: the camera frame was taken so long before it was observed.
TURNS, TILTS = 100.0, (-15.0, 8.0)  # Degrees a second to the left; and the head looks down and hangs to the left.
STANDS = 2.0  # ``kRoomDistanceM``: how far away the panel stands, and it is larger by as much.


def times(a, b):
    """Two 3 x 4 matrices, each a turn and a place, one after the other."""
    return [[sum(a[row][at] * b[at][column] for at in range(3)) + (a[row][3] if column == 3 else 0) for column in range(4)] for row in range(3)]


@unittest.skipUnless(DEFAULT_BRIDGE.is_file() and fake_vrclient.available(),
                     "Needs scripts/build_overlay_bridge.sh, its SDK checkout and g++")
class InRoomTests(TwoPanelCase):
    """``copies-in-room`` (item L50): the same two panels, each where the headset was when its camera frame was taken."""

    def run_bridge(self, loads="8", turns=TURNS, **fake):
        self.start, self.turns = time.monotonic_ns(), turns
        head = {} if turns is None else {"FAKE_VR_HEAD": ",".join(map(str, (self.start, *(round(1000 * one) for one in (turns, *TILTS)))))}
        return super().run_bridge(loads, **{"SIGHTCIRCUIT_PICTURES": "copies-in-room", **head, **fake})

    def head(self, at_ns):
        """The headset's place at ``at_ns``: turned to the left, then tilted up, then to the left."""
        since = (at_ns - self.start) / 1e9
        a, b, c = (math.radians(one) for one in (self.turns * since, *TILTS))
        yaw = [[math.cos(a), 0, math.sin(a), 0.1 * since], [0, 1, 0, 1.6], [-math.sin(a), 0, math.cos(a), 0]]
        pitch = [[1, 0, 0, 0], [0, math.cos(b), -math.sin(b), 0], [0, math.sin(b), math.cos(b), 0]]
        roll = [[math.cos(c), -math.sin(c), 0, 0], [math.sin(c), math.cos(c), 0, 0], [0, 0, 1, 0]]
        return times(times(yaw, pitch), roll)

    def assert_stands(self, one, taken_ns, delta=0.004):
        """That the panel was put before that place of the headset: within a quarter of a degree, or four millimetres."""
        farther = STANDS / HUD_CONFIG.distance_m
        before = [[1, 0, 0, farther * HUD_CONFIG.x_m], [0, 1, 0, farther * HUD_CONFIG.y_m], [0, 0, 1, -STANDS]]
        for value, wanted in zip(one["matrix"], sum(times(self.head(taken_ns), before), [])):
            self.assertAlmostEqual(value, wanted, delta=delta)
        sides = [[one["matrix"][4 * row + column] for row in range(3)] for column in range(3)]
        for index, side in enumerate(sides):  # Three sides of length 1, square to each other.
            for other, more in enumerate(sides):
                self.assertAlmostEqual(sum(a * b for a, b in zip(side, more)), float(index == other), delta=1e-5)

    def placed(self, run):
        return run.calls("SetOverlayTransformAbsolute")

    def at(self, ms):
        """Sleep until so many milliseconds after the start."""
        time.sleep(max(0, (self.start + ms * MS - time.monotonic_ns()) / 1e9))

    def show(self, run, number, taken_ms, mark=None):
        """Hand over a picture whose camera frame was taken so many milliseconds after the start; how many were placed so far."""
        run.send(tile(number, self.start + taken_ms * MS + DELAY, LIFE, mark=number if mark is None else mark))
        run.wait("frame_presented", number)
        return len(self.placed(run))

    def test_each_picture_stands_where_the_headset_was_when_its_camera_frame_was_taken(self):
        run = self.run_bridge()
        ready = run.wait("ready")
        self.assertEqual((ready["pictures"], ready["pictures_in_turn"], ready["pictures_in_room"]), ("copied", True, True))
        time.sleep(0.15)
        observed = []
        for number, age in ((1, 20), (2, 60), (3, 5), (4, 90)):  # So many milliseconds old when it is handed over.
            observed.append(time.monotonic_ns() - age * MS)
            run.send(tile(number, observed[-1], LIFE, mark=number))
            run.wait("frame_presented", number)
            time.sleep(0.1)
        block = self.finished(run)["pictures"]
        placed = self.placed(run)
        self.assertEqual([(one.get("panel"), one["origin"]) for one in placed], [(SECOND, 1), (FIRST, 1), (SECOND, 1), (FIRST, 1)])
        for one, at in zip(placed, observed):
            self.assert_stands(one, at - DELAY)
        # A panel gets its picture behind the head. Then it is put in its place in the room, and the other one goes behind the head.
        calls = [(one["call"], one.get("panel")) for one in self.own(run, *PLACES, "SetOverlayRaw")]
        self.assertEqual(calls, [("SetOverlayRaw", SECOND), (IN_ROOM, SECOND), (WITH_HEAD, FIRST),
                                 ("SetOverlayRaw", FIRST), (IN_ROOM, FIRST), (WITH_HEAD, SECOND)] * 2)
        for one in run.calls(WITH_HEAD):
            self.assertAlmostEqual(abs(one["z"]), STANDS, places=5)
        self.assertEqual(seen(run.calls(*CALLS), 8 * MS)[0], 0)  # And there is always one to be seen.
        self.assertEqual((block["asked"], block["way"], block["in_turn"], block["in_room"], block["in_room_distance_m"],
                          block["placed_in_room"], block["placed_with_head"]), ("copies-in-room", "copied", True, True, STANDS, 4, 0))
        widths = run.calls("SetOverlayWidthInMeters")
        self.assertEqual([one.get("panel") for one in widths], [FIRST, SECOND])
        for one in widths:  # As far away as it stands, it looks as large as it would with the head.
            self.assertAlmostEqual(one["value"], STANDS / HUD_CONFIG.distance_m * HUD_CONFIG.panel_width_m, places=5)

    def test_without_a_place_of_the_headset_a_picture_goes_with_the_head(self):
        run = self.run_bridge(turns=None)
        self.send(run, 2)
        block = self.finished(run)["pictures"]
        self.assertEqual((self.placed(run), block["placed_in_room"], block["placed_with_head"]), ([], 0, 2))
        with_head = run.calls(WITH_HEAD)
        self.assertEqual([in_view(one) for one in with_head], [True, False] * 3)  # At the start, and for each picture.
        for one in with_head:  # As far away too: it is as large. And the one that waits is as far behind.
            for axis, value in (("x", HUD_CONFIG.x_m), ("y", HUD_CONFIG.y_m), ("z", (1, -1)[in_view(one)] * HUD_CONFIG.distance_m)):
                self.assertAlmostEqual(one[axis], STANDS / HUD_CONFIG.distance_m * value, places=5)

    def test_a_place_that_was_not_known_for_long_is_not_made_up(self):
        run = self.run_bridge(FAKE_VR_HEAD_LOST_MS="300,500")
        for number, taken, placed in ((1, 220, 1), (2, 370, 1), (3, 480, 1), (4, 670, 2)):
            self.at(taken + 70)
            self.assertEqual(self.show(run, number, taken), placed, number)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["placed_in_room"], block["placed_with_head"]), (2, 2))

    def test_a_moment_without_an_answer_takes_nothing_away_of_what_was_known(self):
        run = self.run_bridge(FAKE_VR_HEAD_LOST_MS="300,360", turns=400.0)
        self.at(390)
        for number, taken in ((1, 280), (2, 330)):  # Before that moment, and in its middle: between the looks around it.
            self.assertEqual(self.show(run, number, taken), number)
            self.assert_stands(self.placed(run)[-1], self.start + taken * MS, delta=0.03)  # Half a turn a second and more.
        self.finished(run)

    def test_the_headset_is_looked_at_also_while_a_picture_is_waited_for(self):
        run = self.run_bridge(loads="8,200,8")
        self.at(150)
        self.show(run, 1, 100)
        taken = (time.monotonic_ns() - self.start) // MS + 100
        self.show(run, 2, taken - 130)  # It is waited for until after the next camera frame was taken.
        self.assertEqual(self.show(run, 3, taken), 3)
        self.assert_stands(self.placed(run)[-1], self.start + taken * MS)
        self.finished(run)

    def test_an_equal_picture_of_a_newer_camera_frame_goes_to_its_place_without_a_copy(self):
        """Its things have gone along with the head, or nothing has moved: either way that is where it belongs."""
        run = self.run_bridge()
        for number, taken in ((1, 120), (2, 220), (3, 320)):
            self.at(taken + 50)
            self.assertEqual(self.show(run, number, taken, mark=5), number)
            self.assert_stands(self.placed(run)[-1], self.start + taken * MS)
        self.assertEqual([one.get("panel") for one in self.placed(run)], [SECOND] * 3)  # The one that shows it.
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["unchanged_not_sent"], block["placed_in_room"]), (1, 2, 3))

    def test_an_equal_picture_is_placed_also_while_it_is_hidden_and_goes_with_the_head_when_the_place_is_not_known(self):
        run = self.run_bridge(FAKE_VR_HEAD_LOST_MS="500,800")
        self.at(150)
        self.show(run, 1, 100, mark=5)
        run.send(visibility_packet(1, False))
        run.wait("overlay_hidden")
        self.at(300)
        self.assertEqual(self.show(run, 2, 250, mark=5), 2)
        run.send(visibility_packet(2, True))
        run.wait("overlay_shown")
        self.assert_stands(self.placed(run)[-1], self.start + 250 * MS)  # And so it stands right when it is shown again.
        self.at(680)
        with_head = len(run.calls("SetOverlayTransformTrackedDeviceRelative"))
        self.assertEqual(self.show(run, 3, 640, mark=5), 2)
        self.assertEqual([one.get("panel") for one in run.calls("SetOverlayTransformTrackedDeviceRelative")[with_head:]], [SECOND])
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["unchanged_not_sent"], block["placed_in_room"], block["placed_with_head"]), (1, 2, 2, 1))

    def test_a_picture_that_is_almost_too_old_to_be_shown_is_placed_all_the_same(self):
        run = self.run_bridge()
        self.at(1100)
        self.assertEqual(self.show(run, 1, 170), 1)  # Observed 900 ms ago.
        self.assert_stands(self.placed(run)[0], self.start + 170 * MS)
        self.finished(run)

    def test_the_headset_is_looked_at_also_while_a_show_waits_for_a_hide(self):
        run = self.run_bridge(FAKE_VR_HIDE_LAG_MS="180")
        self.at(150)
        self.show(run, 1, 100)
        asked = (time.monotonic_ns() - self.start) // MS
        run.send(visibility_packet(1, False))
        run.send(visibility_packet(2, True))  # It waits until the hide is answered.
        run.wait("show_returned")
        self.assertEqual(self.show(run, 2, asked + 90), 2)
        self.assert_stands(self.placed(run)[-1], self.start + (asked + 90) * MS)
        self.finished(run)

    def test_a_signal_ends_the_run_in_order_whatever_a_call_leaves_behind(self):
        runs = [self.run_bridge() for _ in range(5)]
        time.sleep(0.15)
        for number, run in enumerate(runs):  # Most of the time a bridge waits for input: there the signal finds it.
            time.sleep(0.003 * number)
            run.process.send_signal(signal.SIGTERM)
        for run in runs:
            self.assertEqual(self.finished(run, stop=False)["status"], "stopped")

    def test_when_the_runtime_measures_from_another_origin_what_was_known_is_forgotten(self):
        for event in (801, 808, 103):  # The place was set up anew; the standing origin was set anew; and one of another kind.
            with self.subTest(event=event):
                run = self.run_bridge(FAKE_VR_EVENTS=f"500:{event}")
                time.sleep(0.15)
                end = time.monotonic() + 0.9
                number = 0
                while time.monotonic() < end:
                    number += 1
                    run.send(tile(number, time.monotonic_ns() - 30 * MS, LIFE, mark=number))  # Taken 60 ms ago.
                    run.wait("frame_presented", number)
                    time.sleep(0.02)
                block = self.finished(run)["pictures"]
                self.assertEqual(block["placed_in_room"] + block["placed_with_head"], number)
                self.assertTrue(1 <= block["placed_with_head"] <= 4 if event > 800 else block["placed_with_head"] == 0, block)

    def test_a_refused_place_ends_the_run_with_both_taken_down(self):
        run = self.run_bridge(FAKE_VR_SetOverlayTransformAbsolute_FAIL="2")
        time.sleep(0.1)
        self.send(run, 1)
        run.send(tile(2, time.monotonic_ns(), LIFE, mark=2))
        code, report = self.waited_out(run)
        self.assertEqual((code, report["error"], report["cleanup_ok"]), (1, "SetOverlayTransformAbsolute:VROverlayError_RequestFailed", True))

    def test_no_line_and_no_report_says_where_the_headset_was(self):
        def flat(value, name=""):
            if isinstance(value, dict):
                return [one for key, inner in value.items() for one in flat(inner, f"{name}.{key}")]
            if isinstance(value, list):
                return [one for index, inner in enumerate(value) for one in flat(inner, f"{name}[{index}]")]
            return [(name, value)]
        said = []
        for turns in (TURNS, -37.0):  # Two heads that are never at one place.
            run = self.run_bridge(turns=turns)
            time.sleep(0.1)
            for number in range(1, 4):
                sent = time.monotonic_ns()
                run.send(tile(number, sent, LIFE, mark=number))
                line = run.wait("frame_presented", number)
                for name, value in line.items():  # A time is a time, and not something else under its name.
                    if name.endswith("_ns"):
                        self.assertTrue(sent <= value <= sent + LIFE, (name, value - sent))
            self.finished(run)
            said.append([flat(line) for line in run.lines])
        self.assertEqual([[name for name, _ in line] for line in said[0]], [[name for name, _ in line] for line in said[1]])
        differ = {name for one, other in zip(*said) for (name, a), (_, b) in zip(one, other) if a != b}
        self.assertEqual({name for name in differ if not name.endswith(("_ns", "_ms"))}, set())
        self.assertLess({name for name in differ if name.startswith(".pictures")},
                        {f".pictures.{name}_ms" for name in ("call_mean", "call_max", "load_mean", "load_max", "making", "another")})

    def test_it_asks_often_enough_and_only_this_way_asks_and_the_events_are_read_no_oftener_than_in_turn(self):
        polls = {}
        for asked in ("copies-in-room", "copies-in-turn", "copies", "shared"):
            with self.subTest(asked):
                run = self.run_bridge(SIGHTCIRCUIT_PICTURES=asked, FAKE_VR_LOG_QUERIES="1", FAKE_VR_LOG_SYSTEM="1")
                time.sleep(0.1)
                self.send(run, 2)
                before = len(run.calls("GetPoses")), len(run.calls("PollNextOverlayEvent"))
                time.sleep(0.5)
                looks, polls[asked] = len(run.calls("GetPoses")) - before[0], len(run.calls("PollNextOverlayEvent")) - before[1]
                self.assertTrue(40 <= looks <= 110 if asked == "copies-in-room" else looks == 0, looks)  # Every 5 ms: 100.
                code, _report = run.finish()
                self.assertEqual((code, bool(self.placed(run))), (0, asked == "copies-in-room"))
        self.assertLess(polls["copies-in-room"], 1.3 * polls["copies-in-turn"])


def suite_on_two_panels():
    """The strip's whole fake-runtime suite, its source unchanged, with copies in turn under it.

    What the suite says of the n-th hide, clearing or destruction is said of both panels' n-th, and where the bridge calls
    for the one and then the other, the suite reads one call, from the first's start to the second's end. The copies that
    are clear all over are left out, and the changes of place, which are ``InTurnTests``'. A copy is loaded a millisecond
    after it was handed over.
    """
    spec = importlib.util.spec_from_file_location("tests._fixed_hud_runtime_in_turn", strip.__file__)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    plain_run, plain_tile = module.Run, module.tile
    pairs = ("ShowOverlay", "HideOverlay", "ClearOverlayTexture", "DestroyOverlay", "CreateOverlay", "SetOverlayWidthInMeters",
             "SetOverlayAlpha", WITH_HEAD, "IsOverlayVisible")

    class PairRun(plain_run):
        def __init__(self, case, **fake):
            told = {"SIGHTCIRCUIT_PICTURES": "copies-in-turn", "FAKE_VR_LOADS_MS": "1"}
            for name, value in fake.items():
                numbers = value.split(",")
                if any(f"_{pair}_" in name for pair in pairs):
                    value = ",".join(f"{number},0" for number in numbers) if name.endswith("_DELAY_MS") else ",".join(
                        f"{2 * int(number) - 1},{2 * int(number)}" for number in numbers)
                elif "_SetOverlayRaw_" in name or name == "FAKE_VR_COPY_FAILS":
                    value = "0," * CLEAR + value if name.endswith("_DELAY_MS") else ",".join(str(int(number) + CLEAR) for number in numbers)
                told[name] = value
            super().__init__(case, **told)

    def calls(log):
        merged, waiting, clear, placed = [], {}, CLEAR, 0
        for call in fake_vrclient.calls(log):
            name = call["call"]
            if name == "SetOverlayRaw" and clear:
                clear -= 1
            elif name == WITH_HEAD and placed == 2:
                continue  # Each was given its place at connect.
            elif name not in pairs:
                merged.append(call)
            elif name in waiting:
                first = waiting.pop(name)
                if first.get("panel") == call.get("panel"):
                    raise AssertionError(f"{name} twice for one panel, and not for the other: {first}, {call}")
                first.update(end_ns=call["end_ns"], ok=first["ok"] and call["ok"], visible=first["visible"] or call["visible"])
            else:
                waiting[name] = call
                merged.append(call)
            placed += name == WITH_HEAD
        return merged

    def own_tile(frame_id, *arguments, **options):
        """One that is equal to the tile that is up would not be copied again."""
        return plain_tile(frame_id, *arguments, **options)[:-1] + bytes([frame_id % 251 + 1])

    module.Run, module.tile = PairRun, own_tile
    module.fake_vrclient = types.SimpleNamespace(**{**vars(fake_vrclient), "calls": calls})
    return module


two_panels = suite_on_two_panels()


class TwoPanelRuntimeTests(two_panels.FixedHudRuntimeTests):
    """Every test of that suite: the deadlines, the hides, the refusals and the retirement hold with two panels."""


if __name__ == "__main__":
    unittest.main()
