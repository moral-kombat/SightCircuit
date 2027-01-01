"""Copies on two panels in turn (``SIGHTCIRCUIT_PICTURES=copies-in-turn``, work-order item L49) on a pretend runtime.

``tests/fixtures/fake_vrclient.cpp`` is told that a panel given a copy is loaded some milliseconds later, and says so by
the event that the header names. That the panel is empty until then is this file's reckoning from the calls (``seen``),
after public reports; whether it is so on the headset, and whether the wearer sees any of it, is not shown here.
"""
import importlib.util
import signal
import tempfile
import time
import types
import unittest

from sightcircuit.overlay import DEFAULT_BRIDGE
from tests import fake_vrclient, test_fixed_hud_runtime as strip
from tests.test_fixed_hud_runtime import MS, Run, tile

FIRST, SECOND = None, 8  # The fake's log names every panel but the first.
LIFE = 950 * MS
CALLS = ("CreateOverlay", "SetOverlayRaw", "SetOverlayAlpha", "ShowOverlay", "HideOverlay", "ClearOverlayTexture", "DestroyOverlay")


def seen(calls, loads_ns):
    """How long, from the first moment a picture is there to the last, none was and two were, in nanoseconds. A panel's
    picture is there while it is shown, not clear, and loaded: so long after the copy's call returned."""
    panels, changes = {}, []
    for call in calls:
        panels.setdefault(call.get("panel"), {"up": False, "alpha": 1.0})
        if call["call"] == "SetOverlayRaw":
            changes += [(call["start_ns"], call.get("panel"), "loaded", False), (call["end_ns"] + loads_ns, call.get("panel"), "loaded", True)]
        elif call["call"] in ("ShowOverlay", "HideOverlay"):
            changes.append((call["end_ns"], call.get("panel"), "up", call["call"] == "ShowOverlay"))
        elif call["call"] == "SetOverlayAlpha":
            changes.append((call["end_ns"], call.get("panel"), "alpha", call["value"]))
    spells, state = [], {name: dict(one, loaded=False) for name, one in panels.items()}
    for at, panel, what, value in sorted(changes, key=lambda change: change[0]):
        state[panel][what] = value
        spells.append((at, sum(one["up"] and one["loaded"] and one["alpha"] > 0.5 for one in state.values())))
    there = [index for index, (_, many) in enumerate(spells) if many]
    spells = spells[there[0]:there[-1] + 2]
    return tuple(sum(after - at for (at, many), (after, _) in zip(spells, spells[1:]) if many == wanted) for wanted in (0, 2))


@unittest.skipUnless(DEFAULT_BRIDGE.is_file() and fake_vrclient.available(),
                     "Needs scripts/build_overlay_bridge.sh, its SDK checkout and g++")
class InTurnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, _ = fake_vrclient.runtime(cls.directory.name)

    def run_bridge(self, loads="8", **fake):
        return Run(self, **{"SIGHTCIRCUIT_PICTURES": "copies-in-turn", "FAKE_VR_LOADS_MS": loads, **fake})

    def send(self, run, count, first=1, life_ns=LIFE):
        for number in range(first, first + count):
            run.send(tile(number, time.monotonic_ns(), life_ns, mark=number))
            run.wait("frame_presented", number)

    def finished(self, run, **options):
        """A clean end: both panels hidden, and by the runtime's word, then cleared, then destroyed."""
        code, report = run.finish(**options)
        self.assertEqual((code, report["exit_code"], report["cleanup_ok"], report["hide_returned_ok"], report["retirement_hide_confirmed"],
                          report["clear_texture_returned_ok"], report["destroy_returned_ok"]), (0, 0, True, True, True, True, True), report)
        last = run.calls(*CALLS)[-6:]
        self.assertEqual([one["call"] for one in last], [name for name in ("HideOverlay", "ClearOverlayTexture", "DestroyOverlay") for _ in "ab"])
        for one, other in zip(last[::2], last[1::2]):
            self.assertEqual({one.get("panel"), other.get("panel")}, {FIRST, SECOND})
        self.assertIs(last[-1]["visible"], False)
        return report

    def test_each_picture_goes_to_the_panel_that_is_not_seen_and_then_they_change_places(self):
        run = self.run_bridge()
        ready = run.wait("ready")
        self.assertEqual((ready["pictures"], ready["pictures_in_turn"], "pictures_copied_reason" in ready), ("copied", True, False))
        self.send(run, 4)
        report = self.finished(run)
        calls = run.calls(*CALLS)
        self.assertEqual([(one["call"], one.get("panel")) for one in calls[:2]], [("CreateOverlay", FIRST), ("CreateOverlay", SECOND)])
        copies = [index for index, one in enumerate(calls) if one["call"] == "SetOverlayRaw"]
        self.assertEqual([(calls[at]["first"], calls[at].get("panel")) for at in copies],
                         [(1, SECOND), (2, FIRST), (3, SECOND), (4, FIRST)])
        for number, at in enumerate(copies):
            new, old = (SECOND, FIRST) if number % 2 == 0 else (FIRST, SECOND)
            (up, down), after = calls[at + 1:at + 3], [one["call"] for one in calls[at + 3:at + 5]]
            self.assertEqual([(one["call"], one.get("panel"), one["value"] > 0.5) for one in (up, down)],
                             [("SetOverlayAlpha", new, True), ("SetOverlayAlpha", old, False)])  # The new one first.
            self.assertLess(down["value"], 0.01)
            self.assertGreaterEqual(up["start_ns"] - calls[at]["end_ns"], 8 * MS)  # Not before it is loaded,
            self.assertLess(up["start_ns"] - calls[at]["end_ns"], 40 * MS)  # and then soon.
            # Both are shown with the first picture, and no call follows the others'.
            self.assertEqual(after, ["ShowOverlay", "ShowOverlay"] if number == 0 else
                             ["SetOverlayRaw", "SetOverlayAlpha"] if number < 3 else ["HideOverlay", "HideOverlay"])
        block = report["pictures"]
        self.assertEqual((block["asked"], block["way"], block["in_turn"], block["copied"], block["loaded"], block["not_loaded_in_time"]),
                         ("copies-in-turn", "copied", True, 4, 4, 0))
        self.assertTrue(8 <= block["load_mean_ms"] <= block["load_max_ms"] < 40, block)

    def test_both_panels_stand_in_the_same_place(self):
        run = self.run_bridge()
        self.finished(run)
        for name, keys in (("SetOverlayWidthInMeters", ("value",)), ("SetOverlayTransformTrackedDeviceRelative", ("x", "y", "z"))):
            first, second = run.calls(name)
            self.assertEqual(([first[key] for key in keys], first.get("panel"), second["panel"]), ([second[key] for key in keys], FIRST, SECOND))

    def test_there_is_always_a_picture_while_one_follows_another_and_with_one_panel_there_is_not(self):
        for asked, two in (("copies-in-turn", True), ("copies", False)):
            with self.subTest(asked):
                run = self.run_bridge(SIGHTCIRCUIT_PICTURES=asked)
                for number in range(1, 13):
                    run.send(tile(number, time.monotonic_ns(), LIFE, mark=number))
                    run.wait("frame_presented", number)
                    time.sleep(0.015)
                code, report = run.finish()
                self.assertEqual((code, report["cleanup_ok"], report["pictures"]["in_turn"]), (0, True, two))
                none, both = seen(run.calls(*CALLS), 8 * MS)
                if two:
                    self.assertEqual(none, 0)
                    self.assertLess(both, 12 * 5 * MS)  # For a moment at each change.
                else:
                    self.assertGreaterEqual(none, 11 * 8 * MS)

    def test_a_picture_that_runs_out_takes_both_panels_down_and_the_next_one_brings_both_back(self):
        run = self.run_bridge()
        run.send(tile(1, time.monotonic_ns(), 200 * MS, mark=1))
        expired = run.wait("frame_expired")
        self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"], expired["outcome"]), (True, False, "hidden"))
        self.assertIsNotNone(expired["hidden_event_ns"])
        self.send(run, 1, first=2)
        self.finished(run)
        drawing = [(one["call"], one.get("panel")) for one in run.calls("SetOverlayRaw", "ShowOverlay", "HideOverlay")[2:]]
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
        self.assertEqual((len(run.calls("SetOverlayRaw")), len(run.calls("SetOverlayAlpha"))), (1, 4))
        for number, mark in ((4, 5), (5, 6), (6, 5)):  # Taken down since, then another, then the first again: each is copied.
            run.send(tile(number, time.monotonic_ns(), LIFE, mark=mark))
            run.wait("frame_presented", number)
        block = self.finished(run)["pictures"]
        self.assertEqual(([one["first"] for one in run.calls("SetOverlayRaw")], block["copied"], block["unchanged_not_sent"]), ([5, 5, 6, 5], 4, 2))

    def test_a_runtime_that_never_says_so_is_waited_for_five_times_and_then_for_two_pictures_of_its_own(self):
        run = self.run_bridge(FAKE_VR_LOADS_MS="0")
        self.send(run, 9)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["loaded"], block["not_loaded_in_time"], block["load_mean_ms"], block["load_max_ms"]),
                         (9, 0, 9, None, None))
        calls = run.calls("SetOverlayRaw", "SetOverlayAlpha")
        waits = [(after["start_ns"] - one["end_ns"]) / MS for one, after in zip(calls, calls[1:]) if one["call"] == "SetOverlayRaw"]
        self.assertTrue(all(60 <= wait < 90 for wait in waits[:5]) and all(25 <= wait < 55 for wait in waits[5:]), waits)

    def test_a_copy_that_took_too_long_is_not_taken_for_a_later_one(self):
        run = self.run_bridge(loads="150,40")
        self.send(run, 1)  # Shown after 60 ms, loaded or not.
        time.sleep(0.15)
        self.send(run, 2, first=2)  # The third goes to the first one's panel, which has said by now that the first is loaded.
        block = self.finished(run)["pictures"]
        self.assertEqual((block["loaded"], block["not_loaded_in_time"]), (2, 1))
        self.assertGreaterEqual(block["load_mean_ms"], 39)

    def test_what_is_up_is_not_up_for_longer_while_the_next_one_loads(self):
        run = self.run_bridge(loads="8,500")
        start = time.monotonic_ns()
        run.send(tile(1, start, 300 * MS, mark=1))
        run.wait("frame_presented")
        time.sleep(max(0, (start + 280 * MS - time.monotonic_ns()) / 1e9))
        run.send(tile(2, time.monotonic_ns(), LIFE, mark=2))
        run.wait("frame_presented", 2)
        self.finished(run)
        gone = [one for one in run.calls("SetOverlayAlpha") if one["value"] < 0.01][-1]
        self.assertEqual(gone["panel"], SECOND)
        self.assertLess(gone["start_ns"], start + 300 * MS + 30 * MS)  # By its deadline, and not by the 60 ms of the wait.
        self.assertEqual([line["outcome"] for line in run.named("frame_expired")], ["replaced"])

    def test_a_signal_ends_the_wait_and_the_run(self):
        run = self.run_bridge(FAKE_VR_LOADS_MS="0")
        run.send(tile(1, time.monotonic_ns(), LIFE, mark=1))
        end = time.monotonic() + 5
        while not run.calls("SetOverlayRaw") and time.monotonic() < end:
            time.sleep(0.002)
        run.process.send_signal(signal.SIGTERM)
        report = self.finished(run, stop=False)
        self.assertEqual(report["status"], "stopped")

    def test_a_panel_that_does_not_go_ends_the_run_and_the_other_is_taken_down_all_the_same(self):
        # The first two hides are those before anything is shown; the next two the take-down's.
        for refused in ("3", "4"):
            with self.subTest(refused=refused):
                run = self.run_bridge(FAKE_VR_HideOverlay_FAIL=refused)
                run.send(tile(1, time.monotonic_ns(), 150 * MS, mark=1))
                expired = run.wait("frame_expired")
                self.assertIs(expired["hide_ok"], False)
                code, report = run.finish(stop=False)
                self.assertEqual((code, report["error"]), (1, "HideOverlay:VROverlayError_RequestFailed"))
                self.assertEqual(len(run.calls("HideOverlay")), 6)  # Both asked for, and both again at the end.
                self.assertEqual((report["cleanup_ok"], report["retirement_hide_confirmed"]), (True, True))

    def test_a_hide_that_one_panel_does_not_answer_is_not_answered(self):
        for stays in ("7", "8"):  # The one that is seen after the first picture is 8.
            with self.subTest(stays=stays):
                run = self.run_bridge(FAKE_VR_STICKY_PANEL=stays)
                run.send(tile(1, time.monotonic_ns(), 150 * MS, mark=1))
                expired = run.wait("frame_expired")
                self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"], expired["withdrawal_settled"], expired["settled_by"],
                                  expired["api_hidden_ns"], expired["hidden_event_ns"]), (True, True, False, None, None, None))
                code, report = run.finish(stop=False)
                self.assertEqual((code, report["error"], report["cleanup_ok"], report["retirement_hide_confirmed"]),
                                 (1, "overlay_visible_after_hide", False, False))
                self.assertEqual(len(run.calls("DestroyOverlay")), 2)  # Whatever they answer, both are taken away.

    def test_take_downs_and_shows_are_told_apart_however_the_runtime_answers(self):
        slow = {"FAKE_VR_HIDE_LAG_MS": "90"}
        for fake in (slow, {**slow, "FAKE_VR_EVENTS_ON_CHANGE_ONLY": "1"}, {**slow, "FAKE_VR_HIDDEN_ON_CHANGE_ONLY": "1"},
                     {**slow, "FAKE_VR_SHOW_FLUSHES_HIDES": "1"}, {"FAKE_VR_ORDERED_LAG_MS": "40"}, {"FAKE_VR_HIDE_EVENT_ONLY": "650"},
                     {"FAKE_VR_EVENT_DELAY_MS": "60"}, {"FAKE_VR_SHOW_READING_LAG_MS": "120"}):
            with self.subTest(fake=fake):
                run = self.run_bridge(**fake)
                number = 0
                for life in (130, 130, 950, 130):
                    number += 1
                    run.send(tile(number, time.monotonic_ns(), life * MS, mark=number))
                    run.wait("frame_presented", number)
                    if life == 130:
                        run.wait("frame_expired", len([line for line in run.named("frame_expired")]) + 1)
                self.send(run, 2, first=5)
                report = self.finished(run)
                self.assertEqual((report["status"], report["frames_received"]), ("closed", 6))
                self.assertTrue(all(line["hide_ok"] for line in run.named("frame_expired")))

    def test_a_copy_that_cannot_be_read_ends_the_run_as_with_one_panel(self):
        run = self.run_bridge(FAKE_VR_COPY_FAILS="2")
        self.send(run, 1)
        run.send(tile(2, time.monotonic_ns(), LIFE, mark=2))
        code, report = run.finish(stop=False)
        self.assertEqual((code, report["error"], report["cleanup_ok"]), (1, "overlay_image_failed", True))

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


def suite_on_two_panels():
    """The strip's whole fake-runtime suite, its source unchanged, with copies in turn under it.

    What the suite says of the n-th hide, clearing or destruction is said of both panels' n-th, and where the bridge calls
    for the one and then the other, the suite reads one call, from the first's start to the second's end. A copy is loaded
    a millisecond after it was handed over.
    """
    spec = importlib.util.spec_from_file_location("tests._fixed_hud_runtime_in_turn", strip.__file__)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    plain_run, plain_tile = module.Run, module.tile
    pairs = ("ShowOverlay", "HideOverlay", "ClearOverlayTexture", "DestroyOverlay", "CreateOverlay", "SetOverlayWidthInMeters",
             "SetOverlayTransformTrackedDeviceRelative", "IsOverlayVisible")

    class PairRun(plain_run):
        def __init__(self, case, **fake):
            told = {"SIGHTCIRCUIT_PICTURES": "copies-in-turn", "FAKE_VR_LOADS_MS": "1"}
            for name, value in fake.items():
                if any(f"_{pair}_" in name for pair in pairs):
                    numbers = value.split(",")
                    value = ",".join(f"{number},0" for number in numbers) if name.endswith("_DELAY_MS") else ",".join(
                        f"{2 * int(number) - 1},{2 * int(number)}" for number in numbers)
                told[name] = value
            super().__init__(case, **told)

    def calls(log):
        merged, waiting = [], {}
        for call in fake_vrclient.calls(log):
            name = call["call"]
            if name == "SetOverlayAlpha":
                if call["value"] > 0.5 and not any(one["call"] == name for one in merged):
                    merged.append(call)  # The one that is set at connect; the changes of place are ``InTurnTests``'.
            elif name not in pairs:
                merged.append(call)
            elif name in waiting:
                first = waiting.pop(name)
                first.update(end_ns=call["end_ns"], ok=first["ok"] and call["ok"], visible=first["visible"] or call["visible"])
            else:
                waiting[name] = call
                merged.append(call)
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
