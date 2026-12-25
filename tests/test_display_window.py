"""Work-order item L20, part 1: the headset window for the displayed steps (``camera_hud --window``).

The owner's answer of 2026-11-28 ("Build the headset window (Recommended)"):
the wearer runs each displayed step alone in the headset. Part 1 drives the
synthetic boxes (L-D3) and the camera steps L-D4 and L-D5 on the box panel.
Cloud checks only: offscreen windows, the validation bridge, the fake helper,
a fixture checkout whose launches are stopped. Nothing here reaches a device.
"""
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import textwrap
import time
import unittest

from sightcircuit import gates
from sightcircuit.camera import confirmation, contract
from sightcircuit.camera import guide as guidance
from sightcircuit.hud import display_guide as flows
from tests import test_camera_hud_command as hud_tests

ROOT = Path(__file__).resolve().parents[1]
QT = hud_tests.NUMPY_CV2 and __import__("importlib").util.find_spec("PySide6") is not None
if hud_tests.NUMPY_CV2:
    from sightcircuit.commands import camera_hud
    from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
if QT:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from sightcircuit.hud import app_window, app_words, display_window
MS = 1_000_000
T0 = 1_000_000 * MS
SIZES = ((1920, 1080), (1600, 900), (1366, 768), (1280, 800))


class NoticeVariantTests(unittest.TestCase):
    """The window variants: the terminal notices with only the keyboard wording replaced, pinned for the owner."""

    def test_the_window_variants_are_pinned_sentence_for_sentence(self):
        ledger = "The approval record is marked as used (run id, step, time and process id; no camera data)."
        window_end = ["Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks.",
                      "Pressing Start starts this one run; it is not an approval and creates no scope record."]
        self.assertEqual(confirmation.window_notice(confirmation.SYNTHETIC_BOXES_NOTICE), " ".join([
            "camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in "
            "the headset, for the bounds shown below.",
            "In any scheduled pause the panel must go blank within about a second.",  # The owner, 2026-12-01.
            "The largest box, which is wider than tall, should appear at the top left.",
            "No camera is opened and nothing is detected.",
            "Nothing is saved but the report of counts and timings, printed on this terminal and written to a file "
            "only if you named --report.", ledger, *window_end]))
        self.assertEqual(confirmation.window_notice(confirmation.BOX_DISPLAY_NOTICE), " ".join([
            "camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle "
            "of the view in the headset, for the bounds shown below.",
            "A box sits on its object only while the head is still; it trails when the head turns.",
            "A box is taken down about one second after the camera frame it came from unless a newer frame shows it "
            "again.",
            "The panel shows no camera image.",
            "The command saves no image; its report holds counts, labels, timings and format metadata, printed on "
            "this terminal and written to a file only if you named --report.", ledger, *window_end]))
        # The helper's export notice: its closing instruction to type, and nothing else, becomes one to press.
        export = confirmation.window_notice(contract.EXPORT_NOTICE)
        self.assertEqual(export, contract.EXPORT_NOTICE.removesuffix(" Type yes to continue.") +
                         " Press Start to continue.")
        # On a page that Next follows (the camera flows' first page), it says Next.
        self.assertEqual(confirmation.window_notice(contract.EXPORT_NOTICE, last=False),
                         contract.EXPORT_NOTICE.removesuffix(" Type yes to continue.") +
                         " Press Next to read the next page.")
        # Every display notice has its variant, and the variant differs from the terminal's in those two sentences.
        for name in ("DISPLAY_NOTICE", "BOX_DISPLAY_NOTICE", "SYNTHETIC_NOTICE", "SYNTHETIC_BOXES_NOTICE",
                     "SYNTHETIC_TARGETS_NOTICE", "SYNTHETIC_PICTURE_NOTICE"):
            terminal = getattr(confirmation, name)
            window = confirmation.window_notice(terminal)
            with self.subTest(notice=name):
                self.assertEqual(window.replace(confirmation.WINDOW_STOP, confirmation.TERMINAL_STOP)
                                 .replace(confirmation.WINDOW_START, confirmation.TERMINAL_START), terminal)
                self.assertNotIn("Ctrl-C", window)
                self.assertNotIn("Typing yes", window)
        # The terminal's notices are unchanged by the window: its variants are derived, never stored beside them.
        self.assertIn("Stop with Ctrl-C", confirmation.BOX_DISPLAY_NOTICE)
        self.assertIn("Typing yes starts this one run", confirmation.SYNTHETIC_BOXES_NOTICE)
        with self.assertRaisesRegex(ValueError, "Stop and Start sentences"):
            confirmation.window_notice("A notice without its keyboard sentences.")


class LongRunBoundsLineTests(unittest.TestCase):
    """The bounds line under the notices is made from the run's own numbers; it reads correctly for step LIVE's."""

    def test_the_bounds_line_for_ten_and_thirty_minutes(self):
        for seconds, fps, line in ((600, 5, "3000 frames, 600 seconds, 5 frames a second, cameras 0."),
                                   (1800, 5, "9000 frames, 1800 seconds, 5 frames a second, cameras 0."),
                                   (1800, 10, "18000 frames, 1800 seconds, 10 frames a second, cameras 0."),
                                   (100, 5, "500 frames, 100 seconds, 5 frames a second, cameras 0.")):
            limits = {"fps": fps, "max_seconds": seconds, "max_frames": seconds * fps}
            with self.subTest(seconds=seconds, fps=fps):
                self.assertEqual(confirmation.camera_bounds(limits, (0,)), line)
                for name, (low, high) in contract.LIMITS.items():  # What the helper is asked for is within its contract.
                    self.assertTrue(low <= limits[name] <= high)
        # The notices themselves are unchanged by item L32 and name no figure of their own for the run's length:
        # both say "bounds shown below", which is the line above.
        for notice in (contract.EXPORT_NOTICE, confirmation.BOX_DISPLAY_NOTICE, confirmation.DISPLAY_NOTICE):
            self.assertIn("bounds shown below", notice)
            self.assertNotRegex(notice, r"\b(100|90|40|1800) (s|seconds)\b")


class FlowModelTests(unittest.TestCase):
    def test_flows_questions_timelines_and_the_watch(self):
        self.assertEqual(flows.PART_1_FLOWS, ("synthetic_boxes", "camera_l_d4", "camera_l_d5", "camera_live"))
        self.assertEqual(flows.FLOWS, (*flows.PART_1_FLOWS, "canary_picture", "alignment_targets"))  # Part 2.
        self.assertEqual([(name, during) for name, _, _, during in flows.BOX_QUESTIONS],
                         [("right_way_up", True), ("see_through", True), ("counter_advances", False),
                          ("blank_in_each_pause", False)])
        self.assertEqual(flows.PLACEMENTS, ("on", "touching", "off", "no_box"))
        from sightcircuit.camera import marks
        for flow in (flows.FLOW_L_D4, flows.FLOW_L_D5):
            cues = [marks.parse_cue(text, flows.STEP_SECONDS[flow]) for text in flows.cue_arguments(flow)]
            self.assertEqual(cues, list(flows.cues(flow)))
        self.assertEqual([label for _, label in flows.cues(flows.FLOW_L_D4)],
                         ["centre", "out_of_view", "in_view", "out_of_view", "in_view", "out_of_view", "in_view",
                          "remove"])
        self.assertEqual([label for _, label in flows.cues(flows.FLOW_L_D5)],
                         ["centre", "left", "right", "up", "down", "out_of_view", "in_view", "remove"])
        self.assertEqual(flows.cue_arguments(flows.FLOW_BOXES), [])
        # Step LIVE (item L32): the running program has no timeline, no cue and no question.
        self.assertEqual((flows.FLOW_LIVE, flows.STEP_OF[flows.FLOW_LIVE]), ("camera_live", "LIVE"))
        self.assertNotIn(flows.FLOW_LIVE, flows.TIMELINES)
        self.assertNotIn(flows.FLOW_LIVE, flows.STEP_SECONDS)
        self.assertEqual((flows.FLOW_QUESTIONS[flows.FLOW_LIVE], flows.cue_arguments(flows.FLOW_LIVE)), ((), []))
        self.assertEqual(flows.PLACE_FLOWS, (flows.FLOW_L_D4, flows.FLOW_L_D5))
        live = flows.Answers(flows.FLOW_LIVE)
        self.assertEqual((live.questions(), live.final(), flows.removal_cued(live)), ((), {}, False))
        for arguments in (("box_on_bottle", "on", 1, 1), ("boxed_and_named", "yes", 1)):
            with self.assertRaisesRegex(ValueError, "window_answer_invalid"):
                live.press(*arguments)  # Nothing can be answered: there is nothing to ask.
        self.assertEqual((flows.WATCH_SECONDS, flows.DEFAULT_WATCH_SECONDS), ((10, 30), 10))
        for value in (10, 30):
            self.assertEqual(flows.check_watch_seconds(value), value)
        for value in (0, 5, 20, 31, 10.0, True, "10", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                flows.check_watch_seconds(value)

    def test_the_timelines_carry_their_rows_inside_the_steps_bounds_with_three_live_seconds_per_place(self):
        # The arithmetic of the pull request body, on the unshrunk timelines. Offsets count from the first frame. The
        # bound counts from the bridge's launch (``observed_frames`` sets its output deadline before the bridge and
        # its ready wait; the helper starts after that), so the first frame can come as late as the bridge's whole
        # ready wait plus the helper's own start-up, which is not measured and comes off every margin below.
        from sightcircuit.hud.contract import BRIDGE_READY_WAIT_SECONDS
        from sightcircuit.runtime import scope
        self.assertEqual(flows.BRIDGE_READY_MS, BRIDGE_READY_WAIT_SECONDS * 1000)
        self.assertEqual((scope.STEPS["L-D4"][1], flows.STEP_SECONDS[flows.FLOW_L_D4]), (40, 40))
        self.assertEqual(flows.STEP_SECONDS[flows.FLOW_L_D5], 100)  # The owner's 100 s, allowed since item L25.
        boxes = flows.Answers(flows.FLOW_BOXES)
        boxes.press("right_way_up", "yes", 1)
        self.assertEqual(boxes.final(), {"right_way_up": "yes", "see_through": "unanswered",
                                         "counter_advances": "unanswered", "blank_in_each_pause": "unanswered"})
        self.assertEqual((flows.Answers(flows.FLOW_L_D5).settle_ms({"index": 1}),
                          flows.Answers(flows.FLOW_L_D5).settle_ms({"index": 2})), (10_000, flows.GUARD_MS))
        for flow in (flows.FLOW_L_D4, flows.FLOW_L_D5):
            timeline = flows.TIMELINES[flow]
            ends = [entry[0] for entry in timeline[1:]] + [flows.STEP_SECONDS[flow] * 1000 - flows.BRIDGE_READY_MS]
            with self.subTest(flow=flow):
                for index, ((offset, label, _, asks), end) in enumerate(zip(timeline, ends)):
                    if asks:  # Live from its guard (or settle) to the next cue: at least three seconds.
                        settle = flows.ANSWER_SETTLE_MS.get((flow, index), flows.GUARD_MS)
                        self.assertGreaterEqual(end - offset - settle, flows.MIN_LIVE_MS, (label, offset))
        # L-D4: three turns away of 3 s each (the box must go within about 2 s), 2 s back between them, the removal
        # at 20 s. Worst case 40 - 8 - 20 - 8 = 4 s, which holds the wearer's 2 s and leaves 2 s of the helper's
        # start-up; typical (the bridge in about 50 ms, E109) 11.95 s.
        l_d4 = flows.TIMELINES[flows.FLOW_L_D4]
        aways = [later[0] - earlier[0] for earlier, later in zip(l_d4, l_d4[1:]) if earlier[1] == "out_of_view"]
        backs = [later[0] - earlier[0] for earlier, later in zip(l_d4, l_d4[1:]) if earlier[1] == "in_view"]
        self.assertEqual((aways, backs, l_d4[-1][:2]), ([3_000] * 3, [2_000] * 3, (20_000, "remove")))
        self.assertEqual(flows.margin_ms(flows.FLOW_L_D4, 40), 4_000)
        self.assertGreaterEqual(flows.margin_ms(flows.FLOW_L_D4, 40), flows.REACTION_MS)
        self.assertEqual(flows.margin_ms(flows.FLOW_L_D4, 40, bridge_ms=flows.TYPICAL_BRIDGE_MS), 11_950)
        # L-D5: the centre held 61 s, four places of 4.2 s, out of view 5 s, back 1.2 s, the removal at 84 s: none
        # of it can be shortened without cutting a part of the row. Worst case at 100 s: 100 - 8 - 84 - 8 = 0 s,
        # short of the wearer's 2 s (a question for the owner: a larger bound or a shorter part); typical 7.95 s.
        l_d5 = flows.TIMELINES[flows.FLOW_L_D5]
        self.assertEqual(l_d5[1][0] - l_d5[0][0], 61_000)
        self.assertEqual(l_d5[6][0] - l_d5[5][0], 5_000)
        self.assertEqual(l_d5[-1][:2], (84_000, "remove"))
        self.assertEqual(flows.margin_ms(flows.FLOW_L_D5, 100), 0)
        self.assertLess(flows.margin_ms(flows.FLOW_L_D5, 100), flows.REACTION_MS)
        self.assertEqual(flows.margin_ms(flows.FLOW_L_D5, 100, bridge_ms=flows.TYPICAL_BRIDGE_MS), 7_950)
        # Since item L25 (camera export v3) the step's record allows the 100 s the timeline is laid for, so L-D5 by
        # window runs; below that bound it would be refused by name (the coordinator kept 100 s on 2026-11-29: the
        # worst case assumes the bridge's whole 8 s ready wait; on the Frame it took about 50 ms).
        self.assertEqual((scope.STEPS["L-D5"][1], flows.l_d5_waits()), (100, False))
        self.assertEqual(flows.margin_ms(flows.FLOW_L_D5, scope.STEPS["L-D5"][1]), 0)
        self.assertLess(flows.margin_ms(flows.FLOW_L_D5, 90), 0)
        from unittest import mock
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG
        prepared = type("Prepared", (), {"synthetic": None, "layout_id": BOX_PANEL_CONFIG.layout_id, "step": "L-D5"})()
        self.assertEqual(flows.flow_for(prepared), flows.FLOW_L_D5)
        with mock.patch.dict(scope.STEPS, {"L-D5": (scope.CAMERA_LEFT, 90)}):
            with self.assertRaisesRegex(ValueError, "^window_l_d5_waits_for_contract_100_s$"):
                flows.flow_for(prepared)
        prepared.step = "L-D4"
        self.assertEqual(flows.flow_for(prepared), flows.FLOW_L_D4)
        # Step LIVE on the box panel is the window's LIVE flow, whatever the other steps' bounds are; on the strip the
        # window drives no camera step.
        prepared.step = "LIVE"
        self.assertEqual(flows.flow_for(prepared), flows.FLOW_LIVE)
        with mock.patch.dict(scope.STEPS, {"L-D5": (scope.CAMERA_LEFT, 90)}):
            self.assertEqual(flows.flow_for(prepared), flows.FLOW_LIVE)
        from sightcircuit.hud.contract import HUD_CONFIG
        prepared.layout_id = HUD_CONFIG.layout_id
        with self.assertRaisesRegex(ValueError, "^window_flow_unsupported$"):
            flows.flow_for(prepared)

    def test_the_start_up_is_counted_from_the_bridges_launch_out_of_the_runs_own_report(self):
        report = {"bridge": {"launched_ns": 10 * MS, "ready_ns": 60 * MS},
                  "marks": {"first_frame": {"monotonic_ns": 488 * MS, "utc_ns": 1}}}
        self.assertEqual(flows.start_up(report),
                         {"basis": "after_bridge_launch", "bridge_ready_ms": 50.0, "first_frame_ms": 478.0})
        self.assertEqual(flows.start_up({"bridge": {"launched_ns": 10 * MS, "ready_ns": None}, "marks": None}),
                         {"basis": "after_bridge_launch", "bridge_ready_ms": None, "first_frame_ms": None})
        for nothing in (None, {}, {"bridge": None}, {"bridge": {"launched_ns": None}}):  # The boxes; no launch.
            self.assertIsNone(flows.start_up(nothing))

    def test_a_question_about_a_part_of_the_timeline_is_asked_only_once_its_cue_was_shown(self):
        answers = flows.Answers(flows.FLOW_L_D4)
        answers.cue("centre", 10)
        answers.cue("out_of_view", 20)  # Stopped here: never back in view, never told to take the headset off.
        self.assertEqual([name for name, _, _, _ in answers.questions()], ["boxed_and_named", "gone_on_turn_away"])
        with self.assertRaisesRegex(ValueError, "window_answer_invalid"):
            answers.press("panel_gone_after_removal", "yes", 30)
        self.assertEqual(answers.final()["panel_gone_after_removal"], flows.NOT_ASKED)
        answers.cue("remove", 40)
        self.assertEqual(len(answers.questions()), 3)
        self.assertEqual(answers.final()["panel_gone_after_removal"], flows.UNANSWERED)
        boxes = flows.Answers(flows.FLOW_BOXES)  # The boxes have no timeline: all four are always asked.
        self.assertEqual(boxes.questions(), flows.BOX_QUESTIONS)

    def test_answers_belong_to_their_place_and_an_unanswered_place_is_recorded_so(self):
        answers = flows.Answers(flows.FLOW_L_D5)
        centre = answers.cue("centre", 10)
        answers.press("box_on_bottle", "on", 20, centre["index"])
        left = answers.cue("left", 30)  # Nothing pressed here.
        right = answers.cue("right", 40)
        answers.press("box_on_bottle", "touching", 50, right["index"])
        answers.press("box_on_bottle", "off", 55, left["index"])  # Late, but filed under the place it was for.
        out = answers.cue("out_of_view", 60)
        self.assertEqual({key: value for key, value in answers.final().items() if key.startswith("box_on_bottle")},
                         {"box_on_bottle_1_centre": "on", "box_on_bottle_2_left": "off",
                          "box_on_bottle_3_right": "touching"})
        self.assertEqual(answers.final()["boxed_through_the_minute"], "unanswered")  # Asked after the run.
        self.assertFalse(out["asks"])
        fresh = flows.Answers(flows.FLOW_L_D5)
        fresh.cue("centre", 1)
        fresh.cue("left", 2)
        self.assertEqual({key: value for key, value in fresh.final().items() if key.startswith("box_on_bottle")},
                         {"box_on_bottle_1_centre": "unanswered", "box_on_bottle_2_left": "unanswered"})
        for question, answer, place in (("box_on_bottle", "maybe", 1), ("free_text", "on", 1),
                                        ("box_on_bottle", "on", 4), ("box_on_bottle", "on", None),
                                        ("box_on_bottle", "on", 99)):
            with self.subTest(answer=answer, place=place), self.assertRaisesRegex(ValueError, "window_answer_invalid"):
                answers.press(question, answer, 70, place)
        # A lost cue does not shift the later places: "right" arrives without "left" and still asks.
        lossy = flows.Answers(flows.FLOW_L_D5)
        lossy.cue("centre", 1)
        lossy.cue("right", 2)
        lossy.cue("up", 3)
        self.assertEqual([place["asks"] for place in lossy.places], [True, True, True])
        self.assertEqual(lossy.words(lossy.places[1]), flows.TIMELINES[flows.FLOW_L_D5][2][2])
        l_d4 = flows.Answers(flows.FLOW_L_D4)
        for label in ("centre", "out_of_view", "in_view"):
            l_d4.cue(label, 1)
        self.assertEqual([place["asks"] for place in l_d4.places], [True, False, False])
        self.assertEqual(set(l_d4.final()), {"boxed_and_named", "gone_on_turn_away", "panel_gone_after_removal",
                                             "box_on_bottle_1_centre"})
        boxes = flows.Answers(flows.FLOW_BOXES)
        boxes.press("right_way_up", "yes", 1)
        self.assertEqual(boxes.final(), {"right_way_up": "yes", "see_through": "unanswered",
                                         "counter_advances": "unanswered", "blank_in_each_pause": "unanswered"})
        self.assertEqual((flows.Answers(flows.FLOW_L_D5).settle_ms({"index": 1}),
                          flows.Answers(flows.FLOW_L_D5).settle_ms({"index": 2})), (10_000, flows.GUARD_MS))


class RunWorkerKillTests(unittest.TestCase):
    """An unresponsive worker is killed alone: the bridge in its group retires on its own death signal."""

    def test_a_killed_worker_leaves_its_bridge_to_run_its_sigterm_retirement(self):
        from sightcircuit.runtime.window_worker import RunWorker
        with tempfile.TemporaryDirectory() as directory:
            up, retired = Path(directory) / "up", Path(directory) / "retired"
            # A stand-in for the overlay bridge: launched by the worker without a session of its own, so in the
            # worker's group, with the bridge's ``PR_SET_PDEATHSIG, SIGTERM`` and a paced SIGTERM retirement.
            bridge = textwrap.dedent(f"""
                import ctypes, signal, sys, time
                from pathlib import Path
                def retire(number, frame):
                    time.sleep(0.3)
                    Path({str(retired)!r}).write_text("retired on SIGTERM")
                    sys.exit(0)
                signal.signal(signal.SIGTERM, retire)
                ctypes.CDLL(None).prctl(1, signal.SIGTERM)
                Path({str(up)!r}).write_text("up")
                while True:
                    time.sleep(0.05)
            """)
            worker = textwrap.dedent(f"""
                import signal, subprocess, sys, time
                signal.signal(signal.SIGTERM, signal.SIG_IGN)  # Unresponsive, as the window's last resort finds it.
                subprocess.Popen([sys.executable, "-c", {bridge!r}])
                while True:
                    time.sleep(1)
            """)
            run = RunWorker({}, lambda event: None, command=[sys.executable, "-c", worker], new_session=True)
            run.start()
            deadline = time.monotonic() + 20
            while not up.exists():
                self.assertLess(time.monotonic(), deadline, "the stand-in bridge did not start")
                time.sleep(0.05)
            from sightcircuit.overlay import BRIDGE_EXIT_SECONDS
            from sightcircuit.runtime import window_worker
            # The window waits for the group as long as the client waits for the bridge's paced retirement (#137).
            self.assertEqual(window_worker.RETIRE_SECONDS, BRIDGE_EXIT_SECONDS)
            run.terminate()  # Ignored, as by a hung worker.
            run.kill(retire_seconds=10)
            self.assertEqual((run.process.returncode, run.retired), (-9, True))
            self.assertEqual(retired.read_text(), "retired on SIGTERM")


class FakeWorker:
    """A worker that launches nothing: the test hands the window its events."""
    made = []
    fail_start = False

    def __init__(self, spec, on_event):
        self.spec, self.on_event, self.started, self.stopped, self.closed, self.terminated = (
            spec, on_event, False, 0, False, 0)
        FakeWorker.made.append(self)

    def start(self):
        if FakeWorker.fail_start:
            raise OSError("cannot launch")
        self.started = True

    def stop(self):
        self.stopped += 1

    def terminate(self):
        self.terminated += 1

    def kill(self):
        self.killed = getattr(self, "killed", 0) + 1

    def close(self):
        self.closed = True


def run_report(status="completed", reason="schedule", cleanup_ok=True, launched=True):
    """A worker's report as the window reads it: a status, a reason, a bridge that ran and its cleanup."""
    return {"report_kind": "camera_hud_synthetic_boxes", "status": status, "reason": reason,
            "command": {"confirmation": confirmation.OPERATOR_WINDOW, "exit_code": 0},
            "bridge": {"started": True} if launched else None,
            "cleanup": {"bridge_ok": cleanup_ok, "ok": cleanup_ok}, "scope_record": {"consumed": launched}}


@unittest.skipUnless(QT, "Needs PySide6, NumPy and OpenCV")
class WindowTests(unittest.TestCase):
    """The window with a scripted worker and its own clock: every press, every page, what is reported."""

    @classmethod
    def setUpClass(cls):
        from PySide6 import QtWidgets
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self):
        FakeWorker.made, FakeWorker.fail_start = [], False
        self.now = T0
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.finished = []

    def config(self, flow=flows.FLOW_BOXES, real_finish=False, **options):
        notices = ((confirmation.SYNTHETIC_BOXES_NOTICE,) if flow == flows.FLOW_BOXES
                   else (contract.EXPORT_NOTICE, confirmation.BOX_DISPLAY_NOTICE))
        if real_finish:  # The command's own unstarted report and finish, with their schema and fallbacks.
            config = camera_hud.window_config(camera_hud.validation_prepared(flow), flow, [], **options)
            config.worker_command = ["/nonexistent"]
            return config

        def unstarted(reason):
            return {"report_kind": "camera_hud_synthetic_boxes", "status": "error", "reason": reason,
                    "command": {"confirmation": None, "exit_code": 1, "refusal": reason}, "bridge": None}

        def finish(report, block, reason):
            final = dict(report or {}, window=block)
            if reason is not None:
                final.update(status="error", reason=reason)
            self.finished.append(final)
            return final
        values = dict(flow=flow, notices=camera_hud.window_notices(notices),
                      bounds="20 seconds, 5 updates a second, no camera.", spec={"argv": ["--synthetic-boxes"]},
                      worker_command=["/nonexistent"], unstarted=unstarted, finish=finish)
        if flow == flows.FLOW_LIVE:  # The run's own bound, which LIVE's plan sentences name; the command always sets it.
            values["plan_seconds"] = 600
        values.update(options)
        return display_window.Config(**values)

    def window(self, flow=flows.FLOW_BOXES, size=(1280, 800), **options):
        # Step LIVE's window is the app's (item L33), a view of the same window: these tests drive it as such, and
        # ``tests/test_app_window.py`` what is the app's own.
        window = display_window.create_window(self.config(flow, **options), worker_factory=FakeWorker,
                                              clock=lambda: self.now, size=size,
                                              view=app_window.view if flow == flows.FLOW_LIVE else None)
        window.timer.stop()  # The test drives the clock.
        window.show()
        self.addCleanup(window.hide)
        self.app.processEvents()
        self.current = window
        return window

    def advance(self, ms, step=50):
        for _ in range(max(1, int(ms // step))):
            self.now += step * MS
            self.current.tick()
        self.app.processEvents()

    def offered(self):
        return sorted(text for text, widget in self.current.buttons.items() if widget.isVisible())

    def press(self, text, wait=True):
        if wait:  # The guard of the page shown (the app's is longer on one page).
            self.advance(self.current.guard_seconds() * 1000 + 50)
        widget = self.current.buttons[text]
        self.assertTrue(widget.isVisible() and widget.isEnabled(), (text, self.offered(), self.current.phase))
        widget.click()
        self.app.processEvents()

    def to_start(self, flow=flows.FLOW_BOXES, **options):
        window = self.window(flow, **options)
        self.press(display_window.TEXT_COLOUR_STABLE)
        for _ in range(len(window_notices(flow)) - 1):
            self.press(display_window.TEXT_NEXT)
        if options.get("hold_start") is None:
            self.advance(int(display_window.START_DWELL_SECONDS * 1000))  # Start's dwell, counted down.
        return window

    def started(self, flow=flows.FLOW_BOXES, **options):
        window = self.to_start(flow, **options)
        self.press(display_window.TEXT_START)
        return window, FakeWorker.made[-1]

    def test_nothing_is_launched_before_start_and_every_notice_is_shown_in_full_first(self):
        window = self.window(flows.FLOW_L_D4)
        self.assertEqual((window.phase, self.offered()), ("state", ["Colour, stable", "Something else"]))
        self.press(display_window.TEXT_COLOUR_STABLE)
        # The export notice says its bounds are shown below: they are, under it (the owner, 2026-12-03).
        self.assertEqual((window.title.text(), window.notice_label.text(), self.offered()),
                         ("Notice 1 of 2", confirmation.window_notice(contract.EXPORT_NOTICE, last=False) +
                          "\n\nBounds: 20 seconds, 5 updates a second, no camera.", ["Cancel", "Next"]))
        self.press(display_window.TEXT_NEXT)
        text = window.notice_label.text()
        self.assertTrue(text.startswith(confirmation.window_notice(confirmation.BOX_DISPLAY_NOTICE)))
        self.assertIn("Bounds: 20 seconds", text)
        self.assertEqual(self.offered(), ["Cancel", "Start"])
        self.advance(1000)
        self.assertFalse(window.buttons["Start"].isEnabled())
        self.assertRegex(window.line.text(), r"start in \d+ s")
        self.advance(5000)
        self.assertTrue(window.buttons["Start"].isEnabled())
        self.assertEqual(FakeWorker.made, [])
        window.buttons["Start"].click()
        (worker,) = FakeWorker.made
        self.assertEqual((worker.started, window.phase, window.started_ns), (True, "run", self.now))
        self.assertEqual(window.notices_shown, [1, 2])

    def test_a_notice_that_says_its_bounds_are_shown_below_has_the_runs_bounds_under_it_on_its_own_page(self):
        # The owner's answer of 2026-12-03 ("Yes, show them (Recommended)"): the camera flows' first page, the helper's
        # export notice, says "within the frame and time bounds shown below"; the run's bounds line is now under it,
        # the same line the last page shows and the terminal prints before the typed yes. The notices are unchanged.
        prepared = camera_hud.validation_prepared(flows.FLOW_L_D4)
        config = self.config(flows.FLOW_L_D4, real_finish=True)
        self.assertEqual(config.bounds, prepared.bounds)
        self.assertEqual(prepared.bounds, confirmation.camera_bounds(camera_hud.VALIDATION_WINDOW_LIMITS,
                                                                      (camera_hud.camera_helper.LEFT_CAMERA,)))
        self.assertEqual(config.notices, camera_hud.window_notices(prepared.notices))
        first, last = notice_pages(config)
        self.assertIn(display_window.SHOWN_BELOW, config.notices[0])
        self.assertEqual(first, config.notices[0] + "\n\n" + config.bounds_prefix + config.bounds)
        self.assertEqual(last, config.notices[1] + "\n\n" + " ".join(flows.PLANS[flows.FLOW_L_D4]) + "\n\n" +
                         config.bounds_prefix + config.bounds)
        # A flow with one notice already had its bounds under it, on the page with Start; nothing is added twice.
        boxes = self.config(flows.FLOW_BOXES, real_finish=True)
        (page,) = notice_pages(boxes)
        self.assertEqual(page.count(boxes.bounds), 1)

    def test_something_else_and_cancel_end_with_nothing_launched(self):
        window = self.window()
        self.press(display_window.TEXT_SOMETHING_ELSE)
        report = window.final
        self.assertEqual((report["reason"], report["window"]["starting_state"], report["window"]["ended_by"],
                          report["window"]["started_ns"], report["window"]["confirmation"], FakeWorker.made),
                         ("starting_state_not_stable", "something_else", "not_started", None, None, []))
        window = self.window()
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_CANCEL)
        self.assertEqual((window.final["reason"], window.final["window"]["ended_by"], FakeWorker.made),
                         ("confirmation_declined", "cancel_button", []))

    def test_a_signal_before_start_is_cancelled_with_128_plus_the_signal_and_nothing_launched(self):
        # Review of L12's third review, item 4: as the terminal path reports a signal at its question. Before, the
        # window said status error, reason signal, exit 1.
        for number, real in ((15, False), (2, True), (20, True)):
            with self.subTest(signal=number, real_finish=real):
                window = self.window(real_finish=real)
                self.press(display_window.TEXT_COLOUR_STABLE)
                window.signal_number, window.signal_count = number, window.signal_count + 1
                self.advance(50)
                final = window.final
                self.assertEqual((final["status"], final["reason"], final["command"]["exit_code"],
                                  final["window"]["ended_by"], final["window"]["started_ns"], FakeWorker.made),
                                 ("cancelled", "signal", 128 + number, "signal", None, []))
                self.assertTrue(window.leave)

    def test_a_desktop_that_goes_away_ends_the_window_with_a_report_like_a_closed_terminal(self):
        # Session 4, 2026-12-25: SteamVR's compositor crashed and took the desktop with it. The run ended, and the window,
        # which nobody could see or press any more, waited for its Close until Ctrl-C four minutes later: no report till then.
        from PySide6 import QtCore
        class Gone(io.StringIO):
            """A terminal that went with the desktop."""
            def write(self, text):
                raise BrokenPipeError
        def before(*_said):
            """The handler that was there before the window."""
        self.addCleanup(QtCore.qInstallMessageHandler, QtCore.qInstallMessageHandler(before))
        for terminal in (io.StringIO(), Gone(), None):
            with self.subTest(terminal=type(terminal).__name__), contextlib.redirect_stderr(terminal) as said:
                window = self.window()
                with display_window.signals_noted(lambda window=window: window):
                    QtCore.qWarning("Something else that Qt says")
                    self.assertIsNone(window.signal_number)
                    for _ in range(2):  # Qt can say it more than once: one end, not a second signal.
                        QtCore.qWarning("The X11 connection broke (error 1). Did the X11 server die?")
                self.assertIs(QtCore.qInstallMessageHandler(before), before)  # Given back with the window.
                self.assertEqual((window.signal_number, window.signal_count), (1, 1))
                self.advance(50)
                self.assertEqual((window.final["reason"], window.final["command"]["exit_code"], window.leave), ("signal", 129, True))
                if type(terminal) is io.StringIO:
                    self.assertIn("Something else that Qt says\nThe ", said.getvalue())

    def test_the_boxes_questions_wait_for_the_display_and_are_all_asked_after_the_run(self):
        window, worker = self.started()
        self.advance(3000)
        self.assertFalse(window.questions.isVisible())  # Nothing shown yet: nothing asked yet.
        worker.on_event(("display", "first_presented", self.now))
        self.advance(50)
        self.assertEqual(window.first_presented_ns, self.now - 50 * MS)
        self.assertTrue(window.rows["right_way_up"][0].isVisible() and window.rows["see_through"][0].isVisible())
        self.assertFalse(window.rows["counter_advances"][0].isVisible())  # Not yet: no pause has happened.
        self.assertFalse(window.answer_buttons[("right_way_up", "yes")].isEnabled())
        window.answer_buttons[("right_way_up", "yes")].click()  # Inside the guard interval: not recorded.
        self.assertEqual(window.answers.recorded, [])
        self.advance(1300)
        window.answer_buttons[("right_way_up", "yes")].click()
        worker.on_event(("report", run_report()))  # The run reaches its bound before the other answer.
        self.advance(50)
        self.assertEqual(window.phase, "questions")
        self.assertTrue(all(window.rows[name][0].isVisible() for name, _, _, _ in flows.BOX_QUESTIONS))
        self.assertTrue(window.answer_buttons[("right_way_up", "yes")].isChecked())  # Kept from the run.
        self.advance(1300)
        window.answer_buttons[("see_through", "no")].click()
        window.answer_buttons[("counter_advances", "yes")].click()
        self.press(display_window.TEXT_NEXT, wait=False)
        self.assertEqual(window.phase, "watch")
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        block = window.final["window"]
        self.assertEqual(block["final_answers"], {"right_way_up": "yes", "see_through": "no",
                                                  "counter_advances": "yes", "blank_in_each_pause": "unanswered"})
        self.assertEqual(set(block), set(flows.WINDOW_KEYS))

    def test_stop_the_watch_with_a_removal_and_something_changed_at_once(self):
        window, worker = self.started()
        worker.on_event(("display", "first_presented", self.now))
        self.press(display_window.TEXT_STOP)
        self.assertEqual((worker.stopped, window.body.text()), (1, display_window.TEXT_STOPPING))
        worker.on_event(("report", run_report("cancelled", "stop_button")))
        self.advance(50)
        self.press(display_window.TEXT_NEXT)  # The boxes' questions, left unanswered.
        self.assertEqual(window.phase, "watch")
        self.press(display_window.TEXT_HEADSET_OFF)
        before = window.watch_left(self.now)
        self.advance(20_000)
        self.assertAlmostEqual(window.watch_left(self.now), before, places=6)
        self.assertIn("paused", window.body.text())
        self.press(display_window.TEXT_HEADSET_ON)
        self.press(display_window.TEXT_CHANGED)  # Available during the count, not only after it.
        self.press(display_window.TEXT_CONFIRM_CHANGED)
        report = window.final
        block = report["window"]
        self.assertEqual((report["status"], report["reason"], block["ended_by"], block["confirmation"]),
                         ("cancelled", "stop_button", "stop_button", "operator_window"))
        self.assertEqual((block["watch"]["state"], block["watch"]["answer"], block["watch"]["confirmed"],
                          block["watch"]["started_after"], len(block["watch"]["pauses"])),
                         ("held", "changed", True, "run_end", 1))
        self.assertGreaterEqual(block["watch"]["paused_ms"], 20_000)
        self.assertIn("stopped with Stop. The display was taken down.", window.body.text())

    def test_after_a_planned_removal_the_watch_waits_for_the_headset_and_the_end_reads_as_planned(self):
        window, worker = self.started(flows.FLOW_L_D4)
        worker.on_event(("display", "first_presented", self.now))
        for label in ("centre", "out_of_view", "in_view", "remove"):  # The parts its questions ask about.
            worker.on_event(("cue", label, self.now))
        worker.on_event(("report", run_report("presence_ended", "standby")))
        self.advance(50)
        self.assertEqual(window.phase, "questions")  # L-D4's own checks come first, then the watch.
        self.assertTrue(window.rows["gone_on_turn_away"][0].isVisible())
        self.press(display_window.TEXT_NEXT)
        self.assertEqual((window.phase, window.body.text(), self.offered()),
                         ("watch", display_window.TEXT_AFTER_REMOVAL, ["Headset back on", "Something changed"]))
        self.advance(60_000)  # The headset is off: the count does not run.
        self.assertEqual(window.watch_left(self.now), 10)
        self.press(display_window.TEXT_HEADSET_ON)
        self.advance(9_000)
        self.assertNotIn(display_window.TEXT_UNCHANGED, self.offered())
        self.advance(1_500)
        self.press(display_window.TEXT_UNCHANGED)
        report = window.final
        self.assertEqual(report["window"]["watch"]["started_after"], "headset_back_on")
        # The end is said as what is known: a presence end, by SteamVR's signal or by the camera's frames stopping.
        self.assertEqual(window.body.text(), "The run ended: the camera stopped or the headset came off. The display "
                                             "was taken down.")
        self.assertNotIn("as planned", window.body.text())

    def test_a_cued_removal_makes_the_watch_wait_even_when_the_run_ends_on_its_bound(self):
        window, worker = self.started(flows.FLOW_L_D4)
        worker.on_event(("display", "first_frame", self.now))  # A camera run's content-free start: no detection.
        worker.on_event(("cue", "centre", self.now))
        self.advance(2_100)
        self.assertTrue(window.answer_buttons[("box_on_bottle", "no_box")].isEnabled())  # "No box" can be given.
        window.answer_buttons[("box_on_bottle", "no_box")].click()
        worker.on_event(("cue", "remove", self.now))
        worker.on_event(("report", run_report("completed", "seconds")))  # The bound came before SteamVR's signal.
        self.advance(50)
        self.press(display_window.TEXT_NEXT)
        self.assertEqual((window.phase, window.watch_started_ns, self.offered()),
                         ("watch", None, ["Headset back on", "Something changed"]))
        self.advance(30_000)
        self.assertEqual(window.watch_left(self.now), 10)
        self.assertEqual(window.final_answers() if hasattr(window, "final_answers") else
                         window.answers.final()["box_on_bottle_1_centre"], "no_box")

    def test_a_run_stopped_before_the_removal_is_not_asked_about_the_removal_and_the_watch_does_not_wait(self):
        window, worker = self.started(flows.FLOW_L_D4)
        worker.on_event(("display", "first_frame", self.now))
        worker.on_event(("cue", "centre", self.now))
        self.press(display_window.TEXT_STOP)
        worker.on_event(("report", run_report("cancelled", "stop_button")))
        self.advance(50)
        shown = sorted(name for name, (prompt, _) in window.rows.items() if prompt.isVisibleTo(window))
        self.assertEqual((window.phase, shown), ("questions", ["boxed_and_named"]))
        self.press(display_window.TEXT_NEXT)
        self.assertEqual((window.phase, window.watch_started_after), ("watch", "run_end"))
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        final = window.final["window"]["final_answers"]
        self.assertEqual((final["boxed_and_named"], final["gone_on_turn_away"], final["panel_gone_after_removal"]),
                         ("unanswered", "not_asked", "not_asked"))

    def test_after_a_cued_removal_the_watch_and_the_result_say_the_same_however_the_run_ended(self):
        for status, reason, result in (("completed", "seconds", "The run ended on its bound."),
                                       ("cancelled", "stop_button", "The run was stopped with Stop."),
                                       ("presence_ended", "presence_ended",
                                        "The run ended: the camera stopped or the headset came off.")):
            with self.subTest(status=status):
                window, worker = self.started(flows.FLOW_L_D4)
                worker.on_event(("cue", "remove", self.now))
                worker.on_event(("report", run_report(status, reason)))
                self.advance(50)
                self.press(display_window.TEXT_NEXT)
                self.assertEqual(window.body.text(), display_window.TEXT_AFTER_REMOVAL)
                self.assertNotIn("ended", window.body.text())  # The watch does not say how the run ended.
                self.press(display_window.TEXT_HEADSET_ON)
                self.advance(11_000)
                self.press(display_window.TEXT_UNCHANGED)
                self.assertIn(result, window.body.text())

    def test_a_presence_end_no_cue_asked_for_is_not_called_a_planned_removal(self):
        """L-D4 ended by a presence end before its removal's cue: the watch waits for the headset, in words true of
        both causes (SteamVR's standby signal, the camera's frames stopping), and so is the result."""
        for reason in ("headset_removed", "standby"):
            with self.subTest(reason=reason):
                window, worker = self.started(flows.FLOW_L_D4)
                worker.on_event(("display", "first_frame", self.now))
                worker.on_event(("cue", "centre", self.now))
                worker.on_event(("report", run_report("presence_ended", reason)))
                self.advance(50)
                self.press(display_window.TEXT_NEXT)
                self.assertEqual((window.phase, window.body.text(), self.offered()),
                                 ("watch", display_window.TEXT_AFTER_PRESENCE_END,
                                  ["Headset back on", "Something changed"]))
                self.press(display_window.TEXT_HEADSET_ON)
                self.advance(11_000)
                self.press(display_window.TEXT_UNCHANGED)
                self.assertIn(display_window.TEXT_PRESENCE_END, window.body.text())
                self.assertNotIn("planned", window.body.text() + display_window.TEXT_AFTER_PRESENCE_END)

    # ---- step LIVE (item L32): the running program ------------------------------------------------------------------

    def live(self, seconds=600):
        """A LIVE window past Start, with every phase it shows recorded: ``(window, worker, phases)``."""
        window = self.to_start(flows.FLOW_LIVE, plan_seconds=seconds, run_seconds=seconds + 13.0)
        phases, show = [window.phase], window.show_phase

        def record(phase):
            phases.append(phase)
            show(phase)
        window.show_phase = record
        # Taken off again after the test: the window must not keep a reference to itself past its own end.
        self.addCleanup(lambda: vars(window).pop("show_phase", None))
        self.press(display_window.TEXT_START)
        return window, FakeWorker.made[-1], phases

    def shown_rows(self, window):
        return sorted(name for name, (prompt, _) in window.rows.items() if prompt.isVisibleTo(window))

    def test_the_live_flow_shows_its_plan_with_the_runs_bound_and_asks_nothing(self):
        window = self.to_start(flows.FLOW_LIVE, plan_seconds=600)
        config = self.config(flows.FLOW_LIVE, plan_seconds=600)  # The same values, to read the page's parts from.
        # The app shows what will happen first, and brighter, then the notice word for word and the bounds: the
        # same three texts on the same page, both in the area that is read to its end before Start.
        # The notice stands in two columns, read one after the other: every word of it, in its order.
        self.assertEqual((window.plan.text(), f"{window.notice_label.text()} {window.notice_more.text()}".split()),
                         (" ".join(flows.plan(flows.FLOW_LIVE, 600)),
                          f"{config.notices[1]}\n\nBounds: {config.bounds}".split()))
        self.assertTrue(window.plan.isVisible() and window.notice_area.isAncestorOf(window.plan)
                        and window.notice_area.isAncestorOf(window.notice_label))
        self.assertIn("it ends by itself after 10 minutes.", window.plan.text())
        self.assertEqual((window.rows, window.answer_buttons), ({}, {}))  # No question row and no answer button exists.
        self.assertEqual(self.offered(), ["Cancel", "Start"])
        self.assertEqual(FakeWorker.made, [])  # Nothing is launched before Start.

    def test_a_live_run_that_ends_at_its_limit_goes_to_the_watch_with_no_cue_and_no_question_page(self):
        window, worker, phases = self.live()
        texts = []  # Every text a LIVE screen shows, from Start to the result: none may speak of a question.

        def seen():
            texts.extend(widget.text() for widget in (window.title, window.body, window.big, window.line, window.hint,
                                                      window.count, window.tagline))
        # Right after Start, until the first camera frame: the display is starting, and nothing is promised.
        self.assertEqual((window.phase, window.title.text(), window.body.text(), window.hint.text(), self.offered()),
                         ("run", "", "Getting the camera and the display ready", app_words.BLANK, ["Stop"]))
        seen()
        self.advance(3_500)  # No frame yet: the same words, still.
        self.assertEqual((window.title.text(), window.body.text(), window.count.text()),
                         ("", app_words.STARTING, ""))
        worker.on_event(("display", "first_frame", self.now))  # Content-free: the camera is running.
        self.advance(50)
        seen()
        self.assertEqual((window.title.text(), window.count.text(), window.body.text(), window.hint.text()),
                         ("", "0:00", app_words.RUNNING, app_words.BLANK))
        self.assertEqual(self.shown_rows(window), [])
        for _ in range(6):  # Ten minutes pass: Stop stays, and nothing else is ever offered or asked.
            self.advance(100_000, step=1_000)
            self.assertEqual((window.phase, self.offered(), self.shown_rows(window), window.place),
                             ("run", ["Stop"], [], None))
            self.assertTrue(window.buttons[display_window.TEXT_STOP].isEnabled())
            seen()
        self.assertEqual(worker.stopped, 0)  # Inside the run's own bound and margin the window stops nothing.
        worker.on_event(("report", run_report("completed", "max_seconds")))
        self.advance(50)
        self.assertEqual((window.phase, window.watch_started_after, window.title.text(), window.big.text()),
                         ("watch", "run_end", "LOOK AROUND", app_words.WATCH))
        self.assertEqual(self.offered(), ["Something changed", "Taking the headset off"])
        seen()
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        # The app's own words for its bound; the other flows keep "on its bound".
        self.assertEqual((window.phase, window.title.text(), window.big.text(), self.offered()),
                         ("result", "DONE", "The boxes stopped by themselves after 10 minutes, as set.\nThe boxes are gone "
                                            "from your view.", ["Close"]))
        seen()
        self.assertEqual([text for text in texts if "question" in text.lower()], [])
        self.assertEqual(display_window.result_text(run_report("completed", "max_seconds")),
                         "The run ended on its bound. The display was taken down.")
        self.assertEqual(phases, ["notice", "run", "watch", "result"])  # Never a question page, never a panel page.
        block = window.final["window"]
        self.assertEqual((block["flow"], block["step"], block["ended_by"], block["confirmation"]),
                         ("camera_live", "LIVE", "run", confirmation.OPERATOR_WINDOW))
        self.assertEqual((block["cues_shown"], block["places"], block["answers"], block["answers_recorded"],
                          block["final_answers"]), ([], [], [], 0, {}))
        self.assertEqual((block["watch"]["state"], block["watch"]["answer"], block["watch"]["started_after"]),
                         ("held", "unchanged", "run_end"))

    def test_stop_ends_a_live_run_at_any_time(self):
        window, worker, phases = self.live(seconds=1800)
        worker.on_event(("display", "first_frame", self.now))
        self.advance(900_000, step=1_000)  # Fifteen minutes in.
        self.assertEqual((window.body.text(), window.count.text()), (app_words.RUNNING, "15:00"))
        self.press(display_window.TEXT_STOP)
        # "Press Stop ..." goes when it has been pressed: the screen says only that it is stopping, and the clock stands.
        stopping = ("", app_words.STOPPING, "", app_words.BLANK, "15:01")
        self.assertEqual((worker.stopped, window.title.text(), window.body.text(), window.big.text(), window.hint.text(),
                          window.count.text(), window.big.isVisible()), (1, *stopping, False))
        self.advance(5_000)
        self.assertEqual((window.title.text(), window.body.text(), window.big.text(), window.hint.text(),
                          window.count.text()), stopping)
        worker.on_event(("report", run_report("cancelled", "stop_button")))
        self.advance(50)
        self.assertEqual((window.phase, window.watch_started_after), ("watch", "run_end"))
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual(window.big.text(), "You stopped the boxes after 15 minutes and 1 second.\nThe boxes are gone from "
                                            "your view.")
        self.assertEqual(phases, ["notice", "run", "watch", "result"])
        self.assertEqual(window.final["window"]["ended_by"], "stop_button")
        # Stop is there before the first frame too: a run that never showed anything is stopped the same way.
        window, worker, _ = self.live()
        self.assertEqual(self.offered(), ["Stop"])
        self.press(display_window.TEXT_STOP)
        self.assertEqual(worker.stopped, 1)
        # A first frame announced after Stop does not turn "Stopping" back into a running page, in any flow.
        worker.on_event(("display", "first_frame", self.now))
        self.advance(50)
        self.assertEqual((window.title.text(), window.body.text(), window.big.text(), window.count.text()),
                         ("", app_words.STOPPING, "", ""))
        window, worker = self.started(flows.FLOW_L_D4)
        self.press(display_window.TEXT_STOP)
        worker.on_event(("display", "first_frame", self.now))
        self.advance(50)
        self.assertEqual(window.body.text(), display_window.TEXT_STOPPING)

    def test_a_live_run_ended_by_a_camera_gap_or_by_the_headset_coming_off_says_what_is_true_of_both(self):
        for reason in ("headset_removed", "standby"):  # The helper's end when frames stopped; SteamVR's signal.
            with self.subTest(reason=reason):
                window, worker, phases = self.live()
                worker.on_event(("display", "first_frame", self.now))
                self.advance(30_000, step=1_000)
                worker.on_event(("report", run_report("presence_ended", reason)))
                self.advance(50)
                # The watch waits for the headset; the run asked for no removal, and the words do not say it did.
                self.assertEqual((window.phase, window.watch_started_after, window.title.text(), window.body.text(),
                                  self.offered()),
                                 ("watch", "headset_back_on", "BOXES OFF", app_words.WATCH_AFTER_PRESENCE_END,
                                  ["Headset back on", "Something changed"]))
                self.advance(60_000, step=1_000)
                self.assertEqual(window.watch_left(self.now), 10)  # The count has not begun.
                self.press(display_window.TEXT_HEADSET_ON)
                self.advance(11_000)
                self.press(display_window.TEXT_UNCHANGED)
                self.assertEqual(window.big.text(), "The boxes stopped after 30 seconds: the headset came off or the "
                                                    "camera stopped.\nThe boxes are gone from your view.")
                self.assertEqual(phases, ["notice", "run", "watch", "result"])
        self.assertEqual(display_window.TEXT_AFTER_PRESENCE_END,
                         "The camera stopped or the headset came off. If the headset is off, put it back on. Then "
                         "press Headset back on")
        for text in (display_window.TEXT_PRESENCE_END, display_window.TEXT_AFTER_PRESENCE_END,
                     app_words.WATCH_AFTER_PRESENCE_END):
            self.assertNotIn("planned", text)
            self.assertNotIn("asked you", text)

    def test_a_cue_that_reaches_a_live_window_asks_nothing(self):
        # The LIVE run is given no cue (the command refuses one); should a worker announce one all the same, the
        # window ignores it: it is not shown, not recorded, and a "remove" among them does not make the watch wait.
        window, worker, phases = self.live()
        worker.on_event(("display", "first_frame", self.now))
        worker.on_event(("cue", "centre", self.now))
        worker.on_event(("cue", "remove", self.now))
        self.advance(3_000)
        self.assertEqual((window.phase, self.offered(), self.shown_rows(window), window.place),
                         ("run", ["Stop"], [], None))
        self.assertEqual((window.title.text(), window.body.text(), window.big.text(), window.answers.places),
                         ("", app_words.RUNNING, "", []))
        worker.on_event(("report", run_report("completed", "max_seconds")))
        self.advance(50)
        self.assertEqual((window.phase, window.watch_started_after), ("watch", "run_end"))
        self.assertNotIn("questions", phases)
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual(window.final["window"]["cues_shown"], [])

    def test_the_windows_of_the_other_flows_keep_their_own_plain_look(self):
        for flow in flows.FLOWS:
            if flow == flows.FLOW_LIVE:  # The app's own (``tests/test_app_look.py``).
                continue
            with self.subTest(flow=flow):
                window = self.window(flow, size=(1280, 800))
                self.assertEqual(window.styleSheet(), (
                    "QWidget { background: #10151b; color: #f4f6f8; font-size: 26px; }"
                    "QLabel#title { font-size: 36px; font-weight: bold; }"
                    "QLabel#big { font-size: 36px; font-weight: bold; color: #ffd23f; }"
                    "QLabel#count { font-size: 78px; font-weight: bold; color: #ffd23f; }"
                    "QLabel#small { font-size: 20px; }"
                    "QPushButton { font-size: 28px; font-weight: bold; border-radius: 13px; padding: 8px 13px; "
                    "background: #2c3e50; }"
                    "QPushButton:checked { background: #ffd23f; color: #10151b; }"
                    "QPushButton:disabled { color: #5b6b7c; }"))
                parts = [window.layout().itemAt(index).widget() for index in range(window.layout().count())]
                self.assertEqual([part for part in parts if part is not None],
                                 [window.title, window.notice_area, window.body, window.big, window.count, window.questions,
                                  window.line])
                self.assertEqual({type(button).__name__ for button in window.buttons.values()}, {"PointerButton"})
                window.hide()

    def test_every_widget_of_the_window_is_owned_by_its_parent_and_not_by_python_as_well(self):
        """A widget with a Qt parent that Python also owns can be destroyed twice at the interpreter's exit. The
        bottom buttons were such widgets (added to their row before the row had a window); with the LIVE flow, the
        first without an answer row, that ended the process with a segmentation fault after its tests had passed.

        Shiboken is asked before anything else is asked of the widgets: ``findChildren()`` and ``parent()`` hand the
        widgets they return to their Qt parent themselves (PySide6 6.12), and a check made after either always
        passes. As written here it fails for every flow with the row added to the window's layout last."""
        import shiboken6
        from PySide6 import QtCore
        for flow in flows.FLOWS:
            window = self.window(flow)
            with self.subTest(flow=flow):
                # Before findChildren() or parent(): both hand the widgets they return to their Qt parent.
                owned = [text for text, widget in window.buttons.items() if shiboken6.ownedByPython(widget)]
                owned += [f"{question}:{answer}" for (question, answer), widget in window.answer_buttons.items()
                          if shiboken6.ownedByPython(widget)]
                self.assertEqual(owned, [])
                self.assertEqual(len(window.buttons), 16 if flow == flows.FLOW_LIVE else 15)  # The app's Start again.
                # And every other widget the window names: its texts, the notice area, the answer area and its
                # prompts, the timer. Asked the same way, before anything else is asked of them.
                named = {name: value for name, value in vars(window).items() if isinstance(value, QtCore.QObject)}
                named.update({f"prompt:{question}": prompt for question, (prompt, _) in window.rows.items()})
                self.assertLessEqual({"title", "notice_area", "notice_label", "body", "big", "count", "line",
                                      "questions", "timer"}, set(named))
                self.assertEqual([name for name, widget in named.items() if shiboken6.ownedByPython(widget)], [])
            window.hide()
        with self.assertRaisesRegex(ValueError, "window_run_seconds_invalid"):  # Refused before any page exists.
            display_window.create_window(self.config(flows.FLOW_LIVE, plan_seconds=None), worker_factory=FakeWorker)

    def test_closing_during_the_run_writes_the_report_without_a_second_close(self):
        window, worker = self.started()
        window.close()
        self.advance(50)
        worker.on_event(("report", run_report("cancelled", "stop_button")))
        self.advance(50)
        self.assertEqual((window.phase, window.leave, window.final["reason"]), ("result", True, "window_closed"))
        # Closed on a page after the run (the questions, the watch, the confirmation, the panel question): the
        # report is written at once, with the watch recorded as it stood, and no second Close is waited for.
        for page in ("questions", "watch", "confirm", "panel"):
            with self.subTest(page=page):
                window, worker = self.started(flows.FLOW_L_D4)
                worker.on_event(("cue", "centre", self.now))
                worker.on_event(("report", run_report("cancelled", "stop_button", cleanup_ok=page != "panel")))
                self.advance(50)
                if page in ("watch", "confirm"):
                    self.press(display_window.TEXT_NEXT)
                if page == "confirm":
                    self.press(display_window.TEXT_CHANGED)
                self.assertEqual(window.phase, page)
                window.close()
                self.advance(50)
                self.assertEqual((window.phase, window.leave, window.final["window"]["ended_by"],
                                  window.final["window"]["watch"]["state"]),
                                 ("result", True, "window_closed",
                                  "watch_not_finished" if page in ("watch", "confirm") else "watch_skipped"))

    def test_the_places_answers_follow_the_runs_cues_and_wait_for_the_display(self):
        window, worker = self.started(flows.FLOW_L_D5)
        worker.on_event(("cue", "centre", self.now))
        self.advance(50)
        self.assertEqual(window.big.text(), flows.TIMELINES[flows.FLOW_L_D5][0][2])
        self.assertIn("Place 1, with the bottle in front of you", window.rows["box_on_bottle"][0].text())
        self.advance(12_000)
        self.assertFalse(window.answer_buttons[("box_on_bottle", "on")].isEnabled())  # Nothing presented yet.
        worker.on_event(("display", "first_presented", self.now))
        self.advance(5_000)
        self.assertFalse(window.answer_buttons[("box_on_bottle", "on")].isEnabled())  # The centre settles 10 s.
        self.advance(5_100)
        window.answer_buttons[("box_on_bottle", "on")].click()
        worker.on_event(("cue", "left", self.now))
        self.advance(100)
        self.assertFalse(window.answer_buttons[("box_on_bottle", "on")].isChecked())  # A new place: nothing lit.
        window.answer_buttons[("box_on_bottle", "touching")].click()  # Inside the place's guard: not recorded.
        worker.on_event(("cue", "right", self.now))
        self.advance(1_300)
        window.answer_buttons[("box_on_bottle", "off")].click()
        worker.on_event(("cue", "out_of_view", self.now))
        self.advance(50)
        self.assertFalse(window.questions.isVisible())
        worker.on_event(("report", run_report("refused", "scope_step_mismatch", launched=False)))
        self.advance(50)
        block = window.final["window"]
        self.assertEqual({key: value for key, value in block["final_answers"].items() if key.startswith("box_on")},
                         {"box_on_bottle_1_centre": "on", "box_on_bottle_2_left": "unanswered",
                          "box_on_bottle_3_right": "off"})
        self.assertEqual([(entry["place"], entry["place_label"]) for entry in block["answers"]],
                         [(1, "centre"), (3, "right")])

    def test_the_start_hold_keeps_start_off_until_the_release_and_times_out_with_nothing_launched(self):
        release = Path(self.directory.name) / "go"
        window = self.to_start(hold_start=release)
        self.advance(10_000)
        self.assertEqual((window.line.text(), window.buttons["Start"].isEnabled()), (guidance.TEXT_HOLD_WAITING, False))
        release.touch()
        self.advance(300)
        self.assertTrue(window.line.text().startswith(guidance.TEXT_HOLD_RELEASED))
        self.assertFalse(window.buttons["Start"].isEnabled())
        self.advance(2000)
        window.buttons["Start"].click()
        self.assertEqual(len(FakeWorker.made), 1)
        hold = window.hold_block()
        self.assertEqual((hold["requested"], hold["released"], hold["timed_out"], hold["poll_interval_ms"]),
                         (True, True, False, display_window.HOLD_POLL_MS))
        window = self.to_start(hold_start=Path(self.directory.name) / "never", hold_timeout_seconds=30.0)
        self.advance(31_000)
        self.assertEqual((window.final["reason"], window.final["window"]["ended_by"], len(FakeWorker.made)),
                         ("start_hold_not_released", "start_hold_timeout", 1))

    def test_signals_and_closing_end_the_run_by_their_own_names_and_a_signal_leaves_without_close(self):
        for cause in ("signal", "close"):
            FakeWorker.made = []
            window, worker = self.started()
            if cause == "signal":
                window.signal_number, window.signal_count = 15, 1
            else:
                window.close()
            self.advance(50)
            self.assertEqual(worker.stopped, 1)
            worker.on_event(("report", run_report("cancelled", "stop_button")))
            self.advance(50)
            with self.subTest(cause=cause):
                if cause == "signal":
                    self.assertEqual((window.phase, window.leave, window.final["reason"],
                                      window.final["command"]["exit_code"], window.final["window"]["ended_by"],
                                      window.final["window"]["watch"]["state"]),
                                     ("result", True, "signal", 143, "signal", "watch_skipped"))
                else:  # The run confirms the panel was taken down: the report at once, by its own name.
                    self.assertEqual((window.phase, window.final["reason"], window.final["window"]["ended_by"],
                                      window.final["window"]["watch"]["state"]),
                                     ("result", "window_closed", "window_closed", "watch_skipped"))
        # Closed with a cleanup the run could not confirm: the wearer is asked, and the watch is kept.
        window, worker = self.started()
        window.close()
        self.advance(50)
        worker.on_event(("report", run_report("cancelled", "stop_button", cleanup_ok=False)))
        self.advance(50)
        self.assertEqual(window.phase, "panel")
        self.press(display_window.TEXT_PANEL_GONE)
        self.press(display_window.TEXT_NEXT)
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual((window.final["reason"], window.final["window"]["watch"]["state"],
                          window.final["window"]["panel_gone"]), ("window_closed", "held", "yes"))
        # A second signal while the worker has not answered ends the worker at once.
        window, worker = self.started()
        window.signal_number, window.signal_count = 15, 1
        self.advance(50)
        window.signal_count = 2
        self.advance(50)
        self.assertEqual((worker.stopped, worker.terminated), (1, 1))

    def test_a_signal_after_stop_outranks_the_stop_and_leaves_with_the_report(self):
        # On main since #133 a signal between Stop and the worker's report did not leave (the review of #142): a signal
        # outranks any stop in progress, the reason is the signal's and the exit code 128 + n.
        window, worker = self.started()
        worker.on_event(("display", "first_presented", self.now))
        self.press(display_window.TEXT_STOP)
        window.signal_number, window.signal_count = 2, 1
        self.advance(50)
        self.assertEqual((worker.stopped, window.ended_by), (1, flows.ENDED_SIGNAL))
        worker.on_event(("report", run_report("cancelled", "stop_button")))
        self.advance(50)
        self.assertEqual((window.phase, window.leave, window.final["reason"], window.final["command"]["exit_code"],
                          window.final["window"]["ended_by"]), ("result", True, "signal", 130, "signal"))
        self.assertEqual(len(self.finished), 1)  # The report, saved once.

    def test_not_changed_after_all_returns_to_the_running_count_and_unchanged_waits_for_its_end(self):
        # On main since #133 "Something changed" then "No, it did not" ended the watch as held with seconds left.
        window, worker = self.started()
        worker.on_event(("display", "first_presented", self.now))
        worker.on_event(("report", run_report()))
        self.advance(50)
        self.press(display_window.TEXT_NEXT)
        self.assertEqual(window.phase, "watch")
        self.press(display_window.TEXT_CHANGED)
        self.press(display_window.TEXT_NOT_CHANGED)
        self.assertEqual((window.phase, window.final), ("watch", None))  # Back to the count, which ran on.
        self.assertGreater(window.watch_left(self.now), 0)
        self.assertFalse(window.buttons[display_window.TEXT_UNCHANGED].isVisible())
        window.pressed(display_window.TEXT_UNCHANGED)  # Refused before the count's end, whatever calls it.
        self.assertIsNone(window.final)
        self.advance(10_000)
        self.press(display_window.TEXT_UNCHANGED)
        watch = window.final["window"]["watch"]
        self.assertEqual((watch["state"], watch["answer"]), ("held", "unchanged"))
        self.assertGreaterEqual(watch["seconds_counted"], 10.0)
        # Changed, confirmed during the count: held as changed, with the seconds it had counted.
        window, worker = self.started()
        worker.on_event(("display", "first_presented", self.now))
        worker.on_event(("report", run_report()))
        self.advance(50)
        self.press(display_window.TEXT_NEXT)
        self.advance(3_000)
        self.press(display_window.TEXT_CHANGED)
        self.press(display_window.TEXT_CONFIRM_CHANGED)
        watch = window.final["window"]["watch"]
        self.assertEqual((watch["state"], watch["answer"]), ("held", "changed"))
        self.assertLess(watch["seconds_counted"], 10.0)

    def test_a_worker_that_does_not_answer_stop_is_ended_and_the_window_says_so(self):
        window, worker = self.started(stop_grace_seconds=15.0)
        self.press(display_window.TEXT_STOP)
        self.advance(15_100)
        self.assertEqual(worker.terminated, 1)
        self.assertIsNone(window.final)
        self.advance(15_100)
        # SIGTERM was not enough: the worker alone is killed and reaped (its bridge retires on its own death
        # signal, ``RunWorkerKillTests``), and the panel may still be up, so the wearer is asked about it and
        # watches.
        self.assertEqual((getattr(worker, "killed", 0), window.phase), (1, "panel"))
        worker.on_event(("report", run_report()))  # Too late: recorded, and no page changes.
        worker.on_event(("cue", "centre", self.now))
        worker.on_event(("report", None))  # The reader's own end of stream: not counted as a late event.
        self.advance(50)
        self.assertEqual(window.phase, "panel")
        self.press(display_window.TEXT_PANEL_SHOWN)
        self.press(display_window.TEXT_NEXT)
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        report = window.final
        self.assertEqual((report["status"], report["reason"], report["window"]["ended_by"], window.phase,
                          report["window"]["panel_gone"], report["window"]["watch"]["state"],
                          report["window"]["late_events"]),
                         ("error", "window_worker_unresponsive", "worker_unresponsive", "result", "no", "held", 2))
        # A signal on the Result page: the report is final, so the window leaves without waiting for Close.
        self.assertFalse(window.leave)
        window.signal_number, window.signal_count = 15, 1
        self.advance(50)
        self.assertTrue(window.leave)
        # The run's own deadline: a worker silent past the run and its margins is stopped the same way.
        window, worker = self.started(run_seconds=20.0, run_margin_seconds=10.0)
        self.advance(30_100)
        self.assertEqual((worker.stopped, window.ended_by), (1, "worker_unresponsive"))
        # A worker that cannot be launched is a named end with its report.
        FakeWorker.fail_start = True
        window = self.to_start()
        self.press(display_window.TEXT_START)
        self.assertEqual((window.phase, window.final["reason"]), ("result", "window_worker_not_launched"))

    def test_a_run_whose_cleanup_is_not_confirmed_asks_whether_the_panel_is_gone(self):
        window, worker = self.started()
        worker.on_event(("report", run_report("cancelled", "stop_button", cleanup_ok=False)))
        self.advance(50)
        self.assertEqual((window.phase, self.offered()), ("panel", ["It is gone", "It is still there"]))
        self.press(display_window.TEXT_PANEL_SHOWN)
        self.assertEqual(window.phase, "questions")
        self.press(display_window.TEXT_NEXT)
        self.advance(11_000)
        self.press(display_window.TEXT_UNCHANGED)
        self.assertEqual(window.final["window"]["panel_gone"], "no")
        self.assertIn("could not confirm that the display was taken down", window.body.text())

    def test_every_run_past_start_ends_with_the_windows_block_in_a_report_of_the_modes_schema(self):
        # The command's own finish: a worker's report on another schema, no report at all, and a worker failure.
        for case, event in (("another schema", camera_hud.refused_before_start(
                "window", "window_worker_not_launched_by_window", camera_hud.ERROR_BLOCKS, "camera_hud_window_worker")),
                ("no report", None),
                ("worker failure", dict(camera_hud.refused_before_start(
                    "validate", flows.WORKER_FAILED, camera_hud.SYNTHETIC_BLOCKS,
                    "camera_hud_synthetic_boxes"), error_type="KeyError"))):
            FakeWorker.made = []
            window, worker = self.started(real_finish=True)
            worker.on_event(("display", "first_presented", self.now))
            self.advance(1300)
            window.answer_buttons[("right_way_up", "yes")].click()
            worker.on_event(("report", event))
            self.advance(50)
            with self.subTest(case=case):
                if window.phase == "panel":
                    self.press(display_window.TEXT_PANEL_GONE)
                if window.phase == "questions":
                    self.press(display_window.TEXT_NEXT)
                if window.phase == "watch":
                    self.advance(11_000)
                    self.press(display_window.TEXT_UNCHANGED)
                report = window.final
                camera_hud.camera_stage.check_report(report, camera_hud.window_blocks(camera_hud.SYNTHETIC_BLOCKS),
                                                     camera_hud.MAX_REPORT_BYTES)
                self.assertEqual(report["window"]["final_answers"]["right_way_up"], "yes")
                # A worker refused before anything launched skips the watch; one that vanished or failed keeps it.
                self.assertEqual(report["window"]["watch"]["state"],
                                 "run_not_started" if case == "another schema" else "held")
                self.assertEqual(report["command"]["confirmation"], "operator_window")
                expected = {"another schema": "window_worker_report_invalid", "no report": "window_worker_ended_without_report",
                            "worker failure": flows.WORKER_FAILED}[case]
                self.assertEqual(report["reason"], expected)

    def test_a_notice_too_long_for_its_page_scrolls_and_its_button_waits_for_the_end(self):
        window = self.window(flows.FLOW_L_D4, size=(1280, 800))
        window.setStyleSheet(re.sub(r"font-size: (\d+)px", lambda m: f"font-size: {round(int(m.group(1)) * 1.6)}px",
                                    window.styleSheet()))
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT) if window.notice_area.verticalScrollBar().maximum() == 0 else None
        bar = window.notice_area.verticalScrollBar()
        self.advance(6_000)
        if bar.maximum() > 0:
            go = window.buttons["Start" if window.notice_index == 1 else "Next"]
            self.assertFalse(go.isEnabled())
            self.assertIn(display_window.TEXT_SCROLL, window.line.text())
            bar.setValue(bar.maximum())
            self.advance(100)
            self.assertTrue(go.isEnabled())

    def test_every_page_fits_at_every_size_and_with_the_text_enlarged(self):
        # Notice pages are read whole or scroll with their button off until the end; every other page keeps its
        # texts whole and its buttons inside the window.
        enlarged = (("as set", lambda px, dpi: px), ("+2pt", lambda px, dpi: px + round(2 * dpi / 72)),
                    ("x1.25", lambda px, dpi: round(px * 1.25)), ("x1.5", lambda px, dpi: round(px * 1.5)))

        def check_page(window, size, name):
            self.app.processEvents()
            for widget in window.findChildren(display_window_label_type()):
                if widget.isVisible() and not window.notice_area.isAncestorOf(widget):  # What scrolls is read whole.
                    self.assertGreaterEqual(widget.height() + 1, widget.heightForWidth(widget.width()), (name, widget.text()[:40]))
                    self.assertLessEqual(widget.mapTo(window, widget.rect().bottomLeft()).y(), size[1], name)
            for widget in list(window.buttons.values()) + list(window.answer_buttons.values()):
                if widget.isVisible():
                    self.assertLessEqual(widget.mapTo(window, widget.rect().bottomRight()).y(), size[1], name)
                    self.assertLessEqual(widget.mapTo(window, widget.rect().bottomRight()).x(), size[0], name)
        for flow in flows.FLOWS:
            for size in SIZES:
                for font, grow in enlarged:
                    FakeWorker.made = []
                    window = self.window(flow, size=size)
                    dpi = window.logicalDpiY()
                    window.setStyleSheet(re.sub(r"font-size: (\d+)px",
                                                lambda m: f"font-size: {grow(int(m.group(1)), dpi)}px",
                                                window.styleSheet()))
                    with self.subTest(flow=flow, size=size, font=font):
                        check_page(window, size, "state")
                        self.press(display_window.TEXT_COLOUR_STABLE)
                        for page in range(len(window_notices(flow))):
                            self.advance(50)
                            bar = window.notice_area.verticalScrollBar()
                            last = page == len(window_notices(flow)) - 1
                            go = window.buttons["Start" if last else "Next"]
                            if font in ("as set", "+2pt", "x1.25"):
                                self.assertEqual(bar.maximum(), 0, (page, font))  # Read whole.
                            if bar.maximum() > 0:
                                self.advance(6_000)
                                self.assertFalse(go.isEnabled())  # Not before the end has been reached.
                                bar.setValue(bar.maximum())
                            self.advance(6_000 if last else 1_300)
                            check_page(window, size, f"notice {page + 1}")
                            go.click()
                            self.app.processEvents()
                        worker = FakeWorker.made[-1]
                        check_page(window, size, "starting")
                        worker.on_event(("display", "first_presented", self.now))
                        if flow in flows.TIMELINES:  # Only a flow with a timeline is given cues.
                            worker.on_event(("cue", "centre", self.now))
                        self.advance(11_000)
                        check_page(window, size, "run")
                        # LIVE's pass ends as its runs often will, on a presence end: the longer watch text is shown.
                        ended = ("presence_ended", "standby") if flow == flows.FLOW_LIVE else ("completed", "schedule")
                        worker.on_event(("report", run_report(*ended, cleanup_ok=False)))
                        self.advance(50)
                        check_page(window, size, "panel")
                        self.press(display_window.TEXT_PANEL_GONE)
                        if window.phase == "questions":
                            check_page(window, size, "questions")
                            self.press(display_window.TEXT_NEXT)
                        check_page(window, size, "watch")
                        if window.watch_started_ns is None:  # After a presence end the count waits for the headset.
                            self.assertEqual(window.body.text(), app_words.WATCH_AFTER_PRESENCE_END_UNCONFIRMED)
                            self.press(display_window.TEXT_HEADSET_ON)
                            check_page(window, size, "watch counting")
                        self.advance(11_000)
                        self.press(display_window.TEXT_CHANGED)
                        check_page(window, size, "confirm")
                        self.press(display_window.TEXT_NOT_CHANGED)
                        check_page(window, size, "result")
                    window.hide()

    def test_the_window_shows_and_keeps_nothing_camera_derived_and_no_image(self):
        # Consent: no image class, no pixel buffer, no camera module and no detector in the window's code; what the
        # run screen shows comes from the flow, the cue labels, the first-presented line and the clock.
        for path in ("sightcircuit/hud/display_window.py", "sightcircuit/hud/display_guide.py",
                     "sightcircuit/runtime/window_worker.py"):
            tree = ast.parse((ROOT / path).read_text())
            names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
            names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            imported = {alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
                        for alias in node.names}
            imported |= {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
            with self.subTest(path=path):
                self.assertFalse(names & {"QImage", "QPixmap", "QIcon", "QMovie", "imread", "imwrite", "VideoCapture",
                                          "frombuffer", "QCamera"})
                self.assertFalse({name for name in imported if any(part in name for part in (
                    "detection", "sources", "camera_helper", "export_reader", "cv2", "numpy", "commands",
                    "observed_frames", "overlay"))})
                self.assertFalse({name for name in imported if name in ("gates", "sightcircuit.gates")})


def display_window_label_type():
    from PySide6 import QtWidgets
    return QtWidgets.QLabel


@unittest.skipUnless(QT and hud_tests.NUMPY_CV2, "Needs PySide6, NumPy and OpenCV")
class MainWindowTests(unittest.TestCase):
    """``main --window`` end to end with a scripted worker: the report file is written with the window's block."""

    def test_main_writes_the_windows_report_after_a_run_and_after_an_unstarted_end(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as directory:
            for case in ("run", "something_else"):
                report_path = Path(directory) / f"{case}.json"
                captured = {}

                def run_window(config, size=None, case=case):
                    from PySide6 import QtWidgets
                    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
                    config.guard_seconds, config.start_dwell_seconds, config.close_dwell_seconds = 0.05, 0.1, 0.05
                    config.watch_seconds = 0.2
                    captured["spec"] = config.spec
                    window = display_window.create_window(config, worker_factory=FakeWorker, size=(1280, 800))
                    driver = display_window.Driver(window, 20)
                    window.show()
                    if case == "something_else":
                        driver.press(display_window.TEXT_SOMETHING_ELSE)
                    else:
                        driver.press(display_window.TEXT_COLOUR_STABLE)
                        driver.press(display_window.TEXT_START)
                        report = camera_hud.refused_before_start("synthetic_boxes", "schedule",
                                                                 camera_hud.SYNTHETIC_BLOCKS,
                                                                 "camera_hud_synthetic_boxes")
                        report.update(status="completed", bridge=None)
                        FakeWorker.made[-1].on_event(("report", report))
                        driver.wait(lambda: window.final is not None)
                    driver.press(display_window.TEXT_CLOSE)
                    window.timer.stop()
                    return window.final
                arguments = ["--synthetic-boxes", "--allow-hud-output", "--scope-record", "record.json", "--manifest",
                             "manifest.json", "--seconds", "20", "--stops", "1", "--stop-seconds", "2", "--window",
                             "--report", str(report_path)]
                with mock.patch.object(display_window, "run_window", run_window):
                    code, printed, _ = hud_tests.run_main(arguments)
                written = json.loads(report_path.read_text())
                with self.subTest(case=case):
                    self.assertEqual(written["window"]["flow"], "synthetic_boxes")
                    self.assertEqual(printed["window"], written["window"])
                    self.assertTrue(written["command"]["report_saved_by_operator"])
                    if case == "run":
                        self.assertEqual(captured["spec"]["argv"][:1], ["--synthetic-boxes"])
                        self.assertNotIn("--window", captured["spec"]["argv"])
                        self.assertEqual(written["command"]["confirmation"], "operator_window")
                    else:
                        self.assertEqual(written["reason"], "starting_state_not_stable")


class PlanSentenceTests(unittest.TestCase):
    """The plan sentences (``display_guide.PLANS``) are instructions, not notices (the owner's answer of 2026-12-03,
    "Reviewed only (Recommended)"): a change to one is reviewed for not contradicting the mode's approved notice and
    does not go to the owner. These tests are not that review. They check three things a reader could get wrong
    without judging meaning, and nothing else:

    * every flow has its three plan sentences;
    * every count or duration they name is the flow's own. A count is a number word (one to twenty, the tens, a
      hundred, a dozen), a multiplicative word (once, twice, thrice) or figures, keyed with the word after it; a
      duration is "a", "an" or "half" (also "half a", "half an") before a unit of time (second, minute, hour,
      moment). Each key must be listed below with the data it counts. The key is the number and the word after it,
      so even a harmless rewording ("five boxes with names" for "five named boxes") fails until someone ties the new
      phrase to its data: that is intended, it sends the changed sentence to review. Not caught: a count spelt out
      another way ("a pair", "several", "a few") or a duration without a number or an article ("briefly");
    * none names something saved or stored: the words save, store, record, report, file, image, photo, capture, log,
      written, kept (in any of the forms listed below) and a picture, photo or image "taken". "keep" itself is not
      checked: the sentences use it as an instruction ("Keep your head still").

    Whether a sentence contradicts its notice, or says something else that is wrong, stays a reviewer's reading."""

    NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
                    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
                    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
                    "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100,
                    "dozen": 12, "once": 1, "twice": 2, "thrice": 3}
    COUNT = re.compile(r"\b(" + "|".join(NUMBER_WORDS) + r"|\d+)\b(?:\W+(\w+))?", re.IGNORECASE)
    DURATION = re.compile(r"\b(half an?|half|an?)\s+(seconds?|minutes?|hours?|moments?)\b", re.IGNORECASE)
    SAVED_WORDS = {"save", "saves", "saved", "saving", "store", "stores", "stored", "storing", "storage", "record",
                   "records", "recorded", "recording", "report", "reports", "file", "files", "image", "images",
                   "photo", "photos", "photograph", "photographs", "capture", "captures", "captured", "capturing",
                   "log", "logs", "logged", "logging", "written", "kept"}
    TAKEN = re.compile(r"\b(picture|photo|image|snapshot)s?\b[^.]*\btaken\b|\btak(e|es|en|ing)\b[^.]*\b"
                       r"(picture|photo|image|snapshot)s?\b", re.IGNORECASE)
    NOT_A_COUNT = None  # A number word used otherwise (the conjunction "once the ..."), listed so a reader sees it.

    def counts(self, text):
        """``{"<number> <next word>": value}`` and ``{"<article or half> <unit>": None}`` for one flow's sentences."""
        found = {}
        for number, word in self.COUNT.findall(text):
            key = f"{number.lower()} {word.lower()}".strip()
            found[key] = int(self.NUMBER_WORDS.get(number.lower(), number) if not number.isdigit() else number)
        for article, unit in self.DURATION.findall(text):
            found[f"{article.lower()} {unit.lower()}"] = None
        return found

    def test_every_flow_has_its_plan_sentences(self):
        self.assertEqual(set(flows.PLANS), set(flows.FLOWS))
        for flow, sentences in flows.PLANS.items():
            with self.subTest(flow=flow):
                self.assertEqual(len(sentences), 3)
                self.assertTrue(all(isinstance(text, str) and text.endswith(".") for text in sentences))

    def test_every_count_and_duration_they_name_is_the_flows_own(self):
        from sightcircuit.camera import guided_run
        from sightcircuit.hud import box_scenes, synthetic_targets

        def questions(flow, during):
            return sum(1 for _, _, _, answerable_during in flows.FLOW_QUESTIONS[flow] if answerable_during is during)

        def cues(flow, label):
            return sum(1 for _, cue, _, _ in flows.TIMELINES[flow] if cue == label)

        def camera_seconds(flow):
            return guided_run.run_limits(flows.PAIRED[flow][1])["max_seconds"]
        once = {"once the": 1}  # "... starts once the picture (the first box) is up": a conjunction, not a count.
        hold = flows.TIMELINES[flows.FLOW_L_D5][1][0] - flows.TIMELINES[flows.FLOW_L_D5][0][0]
        expected = {
            flows.FLOW_BOXES: {"five named": len(box_scenes.ORIENTATION_CORNERS) + 1,
                               "two questions": questions(flows.FLOW_BOXES, True),
                               "four are": len(flows.FLOW_QUESTIONS[flows.FLOW_BOXES])},
            flows.FLOW_L_D4: {"three times": cues(flows.FLOW_L_D4, "out_of_view"),
                              "three questions": questions(flows.FLOW_L_D4, False)},
            # "for a minute": the hold at the centre lasts until the next place, at least 60 s (checked below).
            flows.FLOW_L_D5: {"four more": sum(1 for _, _, _, asks in flows.TIMELINES[flows.FLOW_L_D5][1:] if asks),
                              "four questions": questions(flows.FLOW_L_D5, False), "a minute": self.NOT_A_COUNT},
            # Step LIVE names one figure, the run's own bound, put in by ``plan`` (checked below); the text has none.
            flows.FLOW_LIVE: {},
            flows.FLOW_CANARY: {**once, "30 seconds": camera_seconds(flows.FLOW_CANARY),
                                "two questions": questions(flows.FLOW_CANARY, False)},
            flows.FLOW_TARGETS: {**once, "five places": len(synthetic_targets.TARGETS),
                                 "30 seconds": camera_seconds(flows.FLOW_TARGETS),
                                 "one question": questions(flows.FLOW_TARGETS, False)},
        }
        for flow, sentences in flows.PLANS.items():
            with self.subTest(flow=flow):
                self.assertEqual(self.counts(" ".join(sentences)), expected[flow])
        self.assertGreaterEqual(hold, 60_000)

    def test_the_live_plan_names_the_runs_own_bound_and_what_ends_the_run(self):
        """Step LIVE's sentences (item L32) as the window shows them: the bound is the run's seconds, in minutes where
        that reads better, and the only figure; they say what is drawn, what ends the run and what follows it."""
        for seconds, words, count in ((100, "100 seconds", {"100 seconds": 100}), (600, "10 minutes", {"10 minutes": 10}),
                                      (1800, "30 minutes", {"30 minutes": 30}), (90, "90 seconds", {"90 seconds": 90}),
                                      (60, "1 minute", {"1 minute": 1}), (1, "1 second", {"1 second": 1}),
                                      (120, "2 minutes", {"2 minutes": 2}),
                                      (150, "2 minutes and 30 seconds", {"2 minutes": 2, "30 seconds": 30}),
                                      (61, "61 seconds", {"61 seconds": 61}),
                                      (1799, "29 minutes and 59 seconds", {"29 minutes": 29, "59 seconds": 59})):
            with self.subTest(seconds=seconds):
                self.assertEqual(flows.limit_words(seconds), words)
                sentences = flows.plan(flows.FLOW_LIVE, seconds)
                text = " ".join(sentences)
                self.assertEqual(len(sentences), 3)
                self.assertIn(f"it ends by itself after {words}.", sentences[1])
                self.assertEqual(self.counts(text), count)  # No other count or duration is named.
                self.assertEqual(set(re.findall(r"[a-z]+", text.lower())) & self.SAVED_WORDS, set())
                self.assertIsNone(self.TAKEN.search(text))
                self.assertNotIn("{", text)
        first, second, third = flows.plan(flows.FLOW_LIVE, 600)
        # No more than the approved display notice says ("a box with a name around each detected object").
        self.assertEqual(first, "Look around. The headset draws a box with a name around each object it detects.")
        self.assertIn("until you press Stop or take the headset off", second)
        self.assertIn("look around", third)
        self.assertIn("whether the view through the headset stayed the same", third)
        for value in (0, -5, 600.0, True, None, "600"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "window_run_seconds_invalid"):
                flows.plan(flows.FLOW_LIVE, value)
        # Every other flow's sentences are fixed texts, whatever the run's seconds.
        for flow in flows.FLOWS:
            if flow != flows.FLOW_LIVE:
                self.assertEqual((flows.plan(flow), flows.plan(flow, 20)), (flows.PLANS[flow],) * 2)

    def test_none_names_something_saved(self):
        for flow, sentences in flows.PLANS.items():
            text = " ".join(sentences)
            with self.subTest(flow=flow):
                self.assertEqual(set(re.findall(r"[a-z]+", text.lower())) & self.SAVED_WORDS, set())
                self.assertIsNone(self.TAKEN.search(text))

    def test_what_the_checks_catch_and_what_they_leave_to_review(self):
        # Each of these, added to a plan sentence, is caught; the last ones are not, by design (see the docstring).
        base = " ".join(flows.PLANS[flows.FLOW_L_D4])
        for addition in ("Do it twice.", "Hold it twelve inches away.", "Wait for half a minute.",
                         "Wait for a second.", "Wait an hour.", "Hold it for 5 seconds.", "Take two breaths.",
                         "Turn four times."):
            with self.subTest(addition=addition):
                self.assertNotEqual(self.counts(base + " " + addition), self.counts(base))
        for addition in ("The picture is stored.", "Nothing is kept.", "A photo is taken.", "The run is saved.",
                         "It is written to a file.", "The camera captures the room.", "We log each frame.",
                         "The pictures are taken."):
            with self.subTest(addition=addition):
                text = base + " " + addition
                self.assertTrue(set(re.findall(r"[a-z]+", text.lower())) & self.SAVED_WORDS
                                or self.TAKEN.search(text))
        for addition in ("Wait briefly.", "Take a few steps.", "Keep your head still."):
            with self.subTest(left_to_review=addition):
                text = base + " " + addition
                self.assertEqual(self.counts(text), self.counts(base))
                self.assertFalse(set(re.findall(r"[a-z]+", text.lower())) & self.SAVED_WORDS or self.TAKEN.search(text))


def notice_pages(config):
    """Every notice page's text as the window shows it for ``config``: offscreen, with a scripted worker and its own
    clock, nothing started. Each page but the last is scrolled to its end and left with Next once the guard has
    passed, as the wearer would."""
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    now = [T0]
    window = display_window.create_window(config, worker_factory=FakeWorker, clock=lambda: now[0], size=(1280, 800))
    window.timer.stop()
    window.show()

    def press(text):
        for _ in range(int(display_window.GUARD_SECONDS * 1000 // 50) + 1):
            now[0] += 50 * MS
            window.tick()
        app.processEvents()
        window.buttons[text].click()
        app.processEvents()
    try:
        press(display_window.TEXT_COLOUR_STABLE)
        pages = []
        for index in range(len(config.notices)):
            pages.append(window.notice_label.text())
            if index < len(config.notices) - 1:
                bar = window.notice_area.verticalScrollBar()
                bar.setValue(bar.maximum())
                press(display_window.TEXT_NEXT)
        return pages
    finally:
        window.hide()


def window_notices(flow):
    return (1,) if flow == flows.FLOW_BOXES else (1, 2)


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class CommandLineTests(unittest.TestCase):
    """``--window`` and its options through ``main``'s parser: what is refused before anything is asked."""

    DEVICE = ["--allow-hud-output", "--scope-record", "record.json", "--manifest", "manifest.json"]

    def test_window_refusals_and_the_workers_command_line(self):
        with tempfile.TemporaryDirectory() as directory:
            report = str(Path(directory) / "run.json")
            boxes = ["--synthetic-boxes", *self.DEVICE, "--seconds", "20", "--stops", "1", "--stop-seconds", "2"]
            panel = ["--camera", "--allow-camera-input", *self.DEVICE, "--seconds", "90", "--step", "L-D5",
                     "--layout", PANEL.layout_id, "--alignment", "1,1,0,0,0"]
            for arguments, said in (
                    ([*boxes, "--window"], "--window needs --report"),
                    ([*boxes, "--hold-start", str(Path(directory) / "go")], "belong to --window"),
                    ([*boxes, "--watch-seconds", "10"], "belong to --window"),
                    ([*boxes, "--window", "--report", report, "--watch-seconds", "20"], "--watch-seconds is 10 or 30"),
                    (["--synthetic-rows", *self.DEVICE, "--seconds", "20", "--window", "--report", report],
                     "window_flow_unsupported"),
                    # Part 2 drives the targets with their camera run beside them (tests/test_paired_window.py).
                    (["--synthetic-targets", *self.DEVICE, "--seconds", "30", "--window", "--report", report],
                     "it needs --camera-report and --allow-camera-input"),
                    ([*panel[:-4], "--names-only", "--orientation", "identity", "--window", "--report", report],
                     "window_flow_unsupported"),  # The strip: part 1 drives the box panel only.
                    ([*panel, "--window", "--report", report, "--cue", "5:left"], "no --cue"),
                    ([*panel, "--window", "--report", report, "--key-marks"], "no --cue, --key-marks"),
                    ([*panel[:-6], "--seconds", "15", "--step", "L-D4", "--layout", PANEL.layout_id, "--alignment",
                      "1,1,0,0,0", "--window", "--report", report], "within the run's 15 seconds"),
                    (["--validate", "--window"], "--window belongs to a device mode"),
                    (["--solve-alignment", "a.json", "b.json", "--window"], "--window belongs to a device mode"),
                    ([*boxes, "--win", "--report", report], "unrecognized arguments: --win"),  # No abbreviations.
                    ([*boxes, "--window", "--report", report, "--hold-start", "/tmp/held-by-anyone.go"],
                     "others cannot write to"),
                    ([*boxes, "--window", "--report", report, "--hold-start", str(ROOT / "go-in-the-tree.go")],
                     "outside the checkout"),
                    ([*boxes, "--window", "--report", report, "--hold-start", report], "not the report's")):
                with self.subTest(said=said):
                    code, printed, shown = hud_tests.run_main(arguments)
                    self.assertEqual((code, printed), (2, None))
                    self.assertIn(said, shown)
            # L-D5's timeline is laid for its 100 s (camera export v3, item L25); a shorter L-D5 bound refuses it.
            from unittest import mock
            from sightcircuit.runtime import scope
            with mock.patch.dict(scope.STEPS, {"L-D5": (scope.CAMERA_LEFT, 90)}):
                code, printed, shown = hud_tests.run_main([*panel, "--window", "--report", report])
            self.assertEqual((code, printed), (2, None))
            self.assertIn("window_l_d5_waits_for_contract_100_s", shown)
        # The worker prepares from the same command line less the window's own options, plus L-D5's places.
        raw = ["--camera", "--window", "--report", "r.json", "--hold-start=go", "--watch-seconds", "30", "--step",
               "L-D5", "--seconds", "90"]
        argv = camera_hud.worker_arguments(raw, flows.FLOW_L_D5)
        self.assertEqual(argv, ["--camera", "--step", "L-D5", "--seconds", "90",
                                *[part for cue in flows.cue_arguments(flows.FLOW_L_D5) for part in ("--cue", cue)]])
        self.assertEqual(flows.cue_arguments(flows.FLOW_L_D5)[:2], ["0:centre", "61:left"])
        self.assertEqual(camera_hud.worker_arguments(["--synthetic-boxes", "--window", "--report", "r.json"],
                                                     flows.FLOW_BOXES), ["--synthetic-boxes"])
        # Step LIVE by window (item L32): the worker's command line carries no cue, and the command takes none.
        self.assertEqual(camera_hud.worker_arguments(["--camera", "--window", "--report", "r.json", "--step", "LIVE",
                                                      "--seconds", "600"], flows.FLOW_LIVE),
                         ["--camera", "--step", "LIVE", "--seconds", "600"])
        with tempfile.TemporaryDirectory() as directory:
            report = str(Path(directory) / "run.json")
            live = ["--camera", "--allow-camera-input", *self.DEVICE, "--seconds", "600", "--step", "LIVE",
                    "--layout", PANEL.layout_id, "--alignment", "1,1,0,0,0"]
            for arguments, said in (
                    ([*live, "--window", "--report", report, "--cue", "5:left"], "no --cue"),
                    ([*live, "--window", "--report", report, "--mark-labels", "near"], "no --cue, --key-marks"),
                    ([*live, "--window", "--report", report, "--target-label", "bottle"],
                     "--step LIVE runs until Stop, removal or its bound"),
                    ([*live, "--cue", "5:left"], "--step LIVE runs until Stop, removal or its bound"),
                    ([*live[:live.index("600")], "1801", *live[live.index("600") + 1:], "--window", "--report", report],
                     "--seconds must be 1..1800 for --camera --step LIVE"),
                    ([*live[:-4], "--names-only", "--orientation", "identity", "--window", "--report", report],
                     "window_flow_unsupported")):  # On the strip the window drives no camera step.
                with self.subTest(said=said):
                    code, printed, shown = hud_tests.run_main(arguments)
                    self.assertEqual((code, printed), (2, None))
                    self.assertIn(said, shown)

    def test_the_documented_window_commands_parse_and_their_workers_prepare_the_terminals_run(self):
        commands = hud_tests.GuideAndTemplateTests.commands
        reader = type("Reader", (), {"GUIDE": hud_tests.GuideAndTemplateTests.GUIDE})()
        windows = [arguments for arguments in commands(reader, "scripts/camera_hud.py") if "--window" in arguments]
        parsed = [camera_hud.build_parser().parse_args(arguments) for arguments in windows]
        windows = [arguments for arguments in windows if "--camera-report" not in arguments]  # Part 2's are its own.
        parsed = [camera_hud.build_parser().parse_args(arguments) for arguments in windows]
        # Since L12's third review L-D5 on the panel has its own window command: the L-D4 one with its step, its
        # record and its 100 s, the same view.
        self.assertEqual([("boxes" if args.synthetic_boxes else args.step) for args in parsed],
                         ["boxes", "L-D4", "L-D5", "LIVE"])  # LIVE since item L32: no cue, no target label.
        live = parsed[3]
        self.assertEqual((live.seconds, live.scope_record.name, live.target_label, live.layout, live.region,
                          live.rotation, live.alignment),
                         (600, "scope-LIVE-panel.json", None, PANEL.layout_id, parsed[1].region, parsed[1].rotation,
                          parsed[1].alignment))
        l_d4, l_d5 = parsed[1], parsed[2]
        self.assertEqual((l_d4.seconds, l_d5.seconds, l_d4.scope_record.name, l_d5.scope_record.name),
                         (40, 100, "scope-L-D4-panel.json", "scope-L-D5-panel.json"))
        self.assertEqual([(args.camera, args.layout, args.region, args.rotation, args.alignment, args.fps,
                           args.target_label) for args in (l_d4, l_d5)],
                         [(True, PANEL.layout_id, "0.07,0.33,0.93,0.97", 90,
                           "1.093121,0.874402,0.012310,-0.031077,0", l_d4.fps, l_d4.target_label)] * 2)
        for arguments, args in zip(windows, parsed):
            with self.subTest(step=args.step or "boxes"):
                self.assertTrue(args.window and args.report and args.hold_start and args.allow_hud_output)
                self.assertIn(args.watch_seconds, (None, 10, 30))
                self.assertEqual(args.hold_start.name, args.report.with_suffix(".go").name)
                self.assertEqual((args.cue, args.key_marks, args.mark_labels), ([], False, ""))
                if not args.synthetic_boxes:
                    self.assertEqual((args.layout, args.alignment is not None), (PANEL.layout_id, True))
                    flow = {"L-D4": flows.FLOW_L_D4, "L-D5": flows.FLOW_L_D5, "LIVE": flows.FLOW_LIVE}[args.step]
                    worker = camera_hud.build_parser().parse_args(camera_hud.worker_arguments(arguments, flow))
                    self.assertEqual(bool(worker.cue), args.step != "LIVE")  # The LIVE worker is given no cue.
                    self.assertFalse(worker.window or worker.report or worker.hold_start)
        released = re.findall(r"^\s*touch (\S+)$", hud_tests.GuideAndTemplateTests.GUIDE.read_text(), re.M)
        for args in parsed:
            self.assertIn(str(args.hold_start), released)


@unittest.skipUnless(hud_tests.RUNNABLE, hud_tests.NEEDS)
class WorkerTests(hud_tests.DeviceModeCase):
    """The window's worker, in this process: the token, then ``prepare`` and the same scope as the terminal path."""

    def handover(self, token="a" * 32, parent=None):
        read, write = os.pipe()
        os.write(write, json.dumps({"token": token, "window_pid": os.getppid() if parent is None else parent}).encode())
        os.close(write)
        return read

    def run_worker(self, spec, descriptor, stop_after=None):
        stdin, stdout = io.StringIO(json.dumps(spec) + "\n"), io.StringIO()
        if stop_after == "now":
            stdin = io.StringIO(json.dumps(spec) + "\n" + json.dumps({"stop": True}) + "\n")
        code = camera_hud.window_worker_main(descriptor, stdin=stdin, stdout=stdout)
        lines = [json.loads(line) for line in stdout.getvalue().splitlines()]
        return code, lines

    def test_without_the_windows_token_nothing_is_read_or_launched(self):
        for name, descriptor in (("no descriptor", None), ("not a pipe", 0),
                                 ("another parent", self.handover(parent=1))):
            with self.subTest(case=name), self.launches() as seen:
                code, lines = self.run_worker({"argv": ["--synthetic-boxes"]}, descriptor)
                (line,) = lines
                self.assertEqual((code, line["event"], line["report"]["reason"], seen),
                                 (1, "report", "window_worker_not_launched_by_window", []))
        self.assertEqual(self.ledger(), [])

    def test_the_worker_verifies_and_spends_the_record_as_the_terminal_does_and_reports_a_refusal_unspent(self):
        l_d3, _ = self.staged("L-D3", hud_config=PANEL)
        b4, _ = self.staged("B4", hud_config=PANEL)
        argv = ["--synthetic-boxes", "--allow-hud-output", "--manifest", str(self.path), "--seconds", "20",
                "--stops", "1", "--stop-seconds", "2", "--scope-record"]
        with self.launches() as seen:
            code, lines = self.run_worker({"argv": [*argv, str(b4)]}, self.handover())
        report = lines[-1]["report"]
        self.assertEqual((code, report["status"], report["command"]["refusal"], report["scope_record"]["consumed"],
                          report["command"]["confirmation"], seen),
                         (0, "refused", "scope_step_mismatch", False, "operator_window", []))
        self.assertEqual(self.ledger(), [])
        with self.launches(stop="launch_stopped_by_test") as seen:
            code, lines = self.run_worker({"argv": [*argv, str(l_d3)]}, self.handover())
        report = lines[-1]["report"]
        self.assertEqual((report["scope_record"]["step"], report["scope_record"]["consumed"],
                          report["command"]["confirmation"], len(self.ledger())), ("L-D3", True, "operator_window", 1))
        (launched, ledger_then), = seen
        self.assertIn("--fixed-hud", launched)
        self.assertEqual(len(ledger_then), 1)  # The record was spent before the bridge was launched.
        # A spec the worker does not take: nothing is prepared, read or launched.
        for spec in ({"argv": ["--validate"]}, {"argv": ["--synthetic-rows", *argv[1:], str(l_d3)]},
                     {"argv": ["--synthetic-boxes", "--window"]}, {"nothing": True}, ["not", "a", "dict"]):
            with self.subTest(spec=spec), self.launches() as seen:
                code, lines = self.run_worker(spec, self.handover())
                self.assertEqual((code, lines[-1]["report"]["reason"], seen), (1, "window_worker_arguments_invalid", []))


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS + " and PySide6")
class ValidationBridgeTests(unittest.TestCase):
    """The window and its real worker process, on the validation bridge: the boxes' flow end to end, and Stop."""

    def test_the_boxes_flow_end_to_end_and_stop_ends_it_as_ctrl_c_with_its_own_reason(self):
        from sightcircuit.overlay import DEFAULT_BRIDGE
        part = camera_hud.validate_window(flows.FLOW_BOXES, "/nonexistent", DEFAULT_BRIDGE, "/nonexistent")
        self.assertEqual((part["status"], part["ended_by"], part["confirmation"], part["answers_recorded"],
                          part["watch_state"], part["complete"], part["ok"]),
                         ("completed", "run", "operator_window", 4, "held", True, True))
        # Stop during the run: the worker ends the driver, the bridge takes the panel down, the report says so.
        prepared = camera_hud.validation_prepared(flows.FLOW_BOXES)
        config = camera_hud.window_config(prepared, flows.FLOW_BOXES, [], watch_seconds=0.5,
                                          spec={"validation": flows.FLOW_BOXES, "helper": "/x",
                                                "bridge": str(DEFAULT_BRIDGE), "standin": "/x"},
                                          **camera_hud.VALIDATION_WINDOW_TIMING)
        from PySide6 import QtWidgets
        QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        window = display_window.create_window(config)
        driver = display_window.Driver(window, 60)
        window.show()
        try:
            driver.press(display_window.TEXT_COLOUR_STABLE)
            driver.press(display_window.TEXT_START)
            started = time.monotonic()
            driver.wait(lambda: time.monotonic() - started > 1.5)
            driver.press(display_window.TEXT_STOP)
            driver.wait(lambda: window.phase in ("questions", "watch", "result"))
            if window.phase == "questions":
                driver.press(display_window.TEXT_NEXT)
            driver.press(display_window.TEXT_UNCHANGED)
            report = window.final
        finally:
            window.timer.stop()
            window.hide()
        self.assertEqual((report["status"], report["reason"], report["command"]["exit_code"],
                          report["window"]["ended_by"], report["cleanup"]["ok"]),
                         ("cancelled", "stop_button", 1, "stop_button", True))
        self.assertLess(report["updates"]["submitted"], report["updates"]["requested"])
        self.assertEqual({name: report[name] for name in gates.claims()}, hud_tests.ALL_CLOSED)


if __name__ == "__main__":
    unittest.main()
