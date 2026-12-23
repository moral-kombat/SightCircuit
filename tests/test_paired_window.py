"""Work-order item L20, part 2: the canary (L-D2) and the alignment targets (B4) by window, two runs under one Start.

The display half is part 1's worker under its own record; the camera half is ``camera_guide``'s worker, the camera
run without display, started once the display's first update was presented. Cloud checks only: offscreen windows,
scripted workers, parsers. Nothing here reaches a device. The whole path on the validation bridge and the fake
helper is ``camera_hud --validate``'s ``window_canary`` and ``window_targets`` (``tests/test_camera_hud_command.py``).
"""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest

from sightcircuit.camera import confirmation, contract, guided_run, marks
from sightcircuit.camera import guide as guidance
from sightcircuit.camera import region as regions
from sightcircuit.hud import display_guide as flows
from tests import test_camera_hud_command as hud_tests
from tests import test_display_window as part1

QT = part1.QT
if hud_tests.NUMPY_CV2:
    from sightcircuit.commands import camera_hud
    from sightcircuit.hud import camera_stage
if QT:
    from sightcircuit.hud import app_window, display_window
if hud_tests.NUMPY_CV2:
    from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
MS, T0 = part1.MS, part1.T0
LEDGER = "The approval record is marked as used (run id, step, time and process id; no camera data)."
WINDOW_END = ["Stop by pressing Stop at any passthrough change, any green input, or when the wearer asks.",
              "Pressing Start starts this one run; it is not an approval and creates no scope record."]


class NoticeAndModelTests(unittest.TestCase):
    def test_the_two_notices_window_variants_are_pinned_sentence_for_sentence(self):
        self.assertEqual(confirmation.window_notice(confirmation.SYNTHETIC_PICTURE_NOTICE), " ".join([
            "camera_hud --synthetic-picture: shows a public test picture on a panel in the middle of the view in the "
            "headset, for the bounds shown below, and the picture is gone about a second after its updates stop, at "
            "the end or in any scheduled pause.",
            "The picture is opaque and covers the middle of the view, about 62 degrees wide, so the wearer sits for "
            "this run.",
            "It is a public test picture from the project's evaluation set and comes from no camera: no camera is "
            "opened by this command and nothing is detected.",
            "Nothing is saved but the report of counts, timings and which picture was shown, printed on this "
            "terminal and written to a file only if you named --report.", LEDGER, *WINDOW_END]))
        self.assertEqual(confirmation.window_notice(confirmation.SYNTHETIC_TARGETS_NOTICE), " ".join([
            "camera_hud --synthetic-targets: shows one target box at a time on a transparent panel in the middle of "
            "the view in the headset, for the bounds shown below: centre, left, right, up, down, a few seconds each, "
            "then again after a pause in which the panel must go blank within about a second.",
            "The wearer holds the bottle in the box, nearer or farther until it just fills the box from top to "
            "bottom, and moves it when the box moves.",
            "The boxes are drawn here and come from no camera: no camera is opened by this command and nothing is "
            "detected.",
            "Nothing is saved but the report of counts and timings, printed on this terminal and written to a file "
            "only if you named --report.", LEDGER, *WINDOW_END]))

    def test_the_paired_page_refuses_a_notice_that_would_keep_part_of_a_replaced_sentence(self):
        # Review of #142, item C: a notice punctuated otherwise would leave the second half of a replaced sentence.
        for kind, notice, old, new in (
                ("picture", confirmation.SYNTHETIC_PICTURE_NOTICE, "comes from no camera: no camera is opened",
                 "comes from no camera. No camera is opened"),
                ("targets", confirmation.SYNTHETIC_TARGETS_NOTICE, "come from no camera: no camera is opened",
                 "come from no camera. No camera is opened"),
                ("picture", confirmation.SYNTHETIC_PICTURE_NOTICE, "and written to a file only if you named --report.",
                 "and written to a file only if you named --report. Nothing is saved but the report."),
                # The saving sentence split in two: its tail would be left.
                ("picture", confirmation.SYNTHETIC_PICTURE_NOTICE,
                 "which picture was shown, printed on this terminal and written",
                 "which picture was shown. It is printed on this terminal and written"),
                # The camera sentence's tail reworded as a sentence of its own.
                ("targets", confirmation.SYNTHETIC_TARGETS_NOTICE,
                 "come from no camera: no camera is opened by this command and nothing is detected.",
                 "come from no camera. This command opens no camera and detects nothing.")):
            changed = notice.replace(old, new)
            with self.subTest(kind=kind, new=new):
                self.assertNotEqual(changed, notice)
                with self.assertRaisesRegex(ValueError, "left on the page|no longer holds"):
                    confirmation.paired_page(changed, kind)
                confirmation.paired_page(notice, kind)  # The approved notice derives cleanly.

    def test_the_flows_their_steps_and_the_canarys_camera_script(self):
        self.assertEqual(flows.PAIRED_FLOWS, ("canary_picture", "alignment_targets"))
        self.assertEqual({flow: (flows.STEP_OF[flow], *flows.PAIRED[flow]) for flow in flows.PAIRED_FLOWS},
                         {"canary_picture": ("L-D2", "--synthetic-picture", "canary", "horse"),
                          "alignment_targets": ("B4", "--synthetic-targets", "targets", "bottle")})
        self.assertEqual(flows.WINDOW_SCHEMA_VERSION, 4)  # 4 since item L33: ``headset``, the app window's readings.
        self.assertEqual(flows.WINDOW_KEYS[-2:], ("paired", "watch"))
        # The canary's camera side: the panel alone (no real copy in view), then the real copy shown, inside a 30 s
        # run whose reader is ready within 4 s; its marks are the vocabulary's.
        steps = guidance.SCRIPTS[guidance.SCRIPT_CANARY]
        self.assertEqual([(step.label, step.advance, step.record_ms) for step in steps],
                         [("out_of_view", guidance.ADVANCE_CLOCK, 14000), ("in_view", guidance.ADVANCE_CLOCK, 10000)])
        self.assertLessEqual(sum(step.record_ms for step in steps) + 4000, guidance.DEFAULT_SECONDS["canary"] * 1000)
        self.assertTrue(all(step.label in marks.VOCABULARY for step in steps))
        guide = guidance.Guide("canary", 30, started_ns=T0)
        guide.ready(T0 + 4000 * MS)
        made = guide.advance(T0 + 4000 * MS) + guide.advance(T0 + 18_100 * MS)
        self.assertEqual([label for label, _ in made], ["out_of_view", "in_view"])
        self.assertEqual(guide.view(T0 + 19_000 * MS).instruction, guidance.CANARY_PRINT_TEXT)
        # The words name no kind of copy, a print or a screen (the owner's answer of 2026-12-06, "Yes, neutral words
        # (Recommended)", whose example the cue and the question follow exactly); the report keys keep their names.
        self.assertEqual(guidance.CANARY_PRINT_TEXT,
                         "Now show the cameras the real copy of the picture, straight ahead of you, and keep it there")
        self.assertEqual(guidance.CANARY_PANEL_TEXT,
                         "Keep your hands down and look straight ahead at the picture. Do not show the real copy yet")
        self.assertEqual([(name, text) for name, text, _, _ in flows.FLOW_QUESTIONS[flows.FLOW_CANARY]],
                         [("picture_solid", "Was the picture of horses solid, hiding the room behind it?"),
                          ("print_held", "Did you show the real copy when the screen asked?")])
        canary_words = " ".join((*guidance.PLANS["canary"], guidance.START_REMINDERS["canary"],
                                 *flows.PLANS[flows.FLOW_CANARY], guidance.CANARY_PANEL_TEXT,
                                 guidance.CANARY_PRINT_TEXT,
                                 *(text for _, text, _, _ in flows.FLOW_QUESTIONS[flows.FLOW_CANARY])))
        self.assertNotRegex(canary_words.lower(), r"\bprint|face down|hold")

    def test_the_canarys_counts_split_the_frames_at_the_print_inside_the_pictures_time(self):
        display = {"picture": {"first_presented_ns": 100, "last_presented_ns": 1000}}

        def frame(at, *labels):
            return {"observed_ns": at, "labels": list(labels), "detections": [{"label": label} for label in labels]}
        camera = {"detections": [frame(50, "horse"), frame(200), frame(300, "person"), frame(600, "horse"),
                                 frame(700), frame(1200, "horse")],
                  "marks": {"recorded": [{"label": "out_of_view", "monotonic_ns": 150},
                                         {"label": "in_view", "monotonic_ns": 500}]}}
        counts = flows.canary_counts(display, camera, "horse")
        self.assertEqual({key: counts[key] for key in flows.CANARY_KEYS},
                         {"label": "horse", "basis": "host_monotonic_ns", "frames": 6, "frames_panel_only": 2,
                          "label_frames_panel_only": 0, "frames_print": 2, "label_frames_print": 1,
                          "frames_outside_picture": 2, "no_label_while_panel_only": True, "print_detected": True})
        camera["detections"][1]["labels"] = ["horse"]  # A horse while only the panel showed it.
        self.assertFalse(flows.canary_counts(display, camera)["no_label_while_panel_only"])
        for broken in ({}, {"picture": {"first_presented_ns": None}}):
            self.assertIsNone(flows.canary_counts(broken, camera))
        self.assertIsNone(flows.canary_counts(display, {"detections": "frames"}))

    @unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
    def test_the_canarys_counts_read_each_frames_whole_answer_from_the_real_frame_record(self):
        # Review of #142, item 5: the listed detections stop at 20; ``labels`` is the detector's whole answer.
        from types import SimpleNamespace
        from sightcircuit.commands import camera_recognize
        from sightcircuit.frame import Detection, DetectionResult
        frame = SimpleNamespace(sequence=1, metadata={}, source="camera", observed_ns=500, width=640, height=480)
        found = [Detection("person", 0.9, (0, 0, 10, 10))] * 20 + [Detection("horse", 0.5, (0, 0, 10, 10))]
        record = camera_recognize.frame_record(frame, DetectionResult(tuple(found), 1.0),
                                               SimpleNamespace(shape=(300, 300, 3)), 1.0, 1.0)
        self.assertEqual(len(record["detections"]), camera_recognize.MAX_LISTED_DETECTIONS)
        self.assertNotIn("horse", [item["label"] for item in record["detections"]])
        display = {"picture": {"first_presented_ns": 100, "last_presented_ns": 1000}}
        counts = flows.canary_counts(display, {"detections": [record], "marks": {"recorded": []}})
        self.assertEqual((counts["frames_panel_only"], counts["label_frames_panel_only"],
                          counts["no_label_while_panel_only"]), (1, 1, False))
        del record["labels"]  # A record without its labels list is not a frame without a horse.
        self.assertIsNone(flows.canary_counts(display, {"detections": [record], "marks": {"recorded": []}}))
        # Item G(2): nor is one whose detector failed, or whose labels are not all names.
        for spoiled in ({"labels": [], "run_detector_failed": True}, {"labels": [None]}, {"labels": [1]}):
            frame_record = dict(record, **spoiled)
            with self.subTest(spoiled=spoiled):
                self.assertIsNone(flows.canary_counts(display, {"detections": [frame_record],
                                                                "marks": {"recorded": []}}))

    @unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
    def test_the_paired_block_holds_only_what_a_report_may_hold_and_the_page_says_the_solvers_words(self):
        solution = {"status": "solved", "for_scope_record": True, "refusals": [], "caution": ["worst_case_x_over_bottle_size"],
                    "staging": "usable, to be checked by first boxes: within 0.03 of the panel (3 cm) …",
                    "given": {"region": "0.070000,0.330000,0.930000,0.970000", "rotation": 90,
                              "alignment": "1.093121,0.874402,0.012310,-0.031077,0",
                              "numbers": {"scale_x": 1.093121, "scale_y": 0.874402, "offset_x": 0.01231,
                                          "offset_y": -0.031077}}}
        summary = flows.alignment_summary(solution, (0.07, 0.33, 0.93, 0.97), 90)
        self.assertEqual(summary["given_alignment"], {"scale_x": 1.093121, "scale_y": 0.874402, "offset_x": 0.01231,
                                                      "offset_y": -0.031077, "turn": 0})
        self.assertIs(summary["staging"], True)  # Prose stays out of the report.
        paired = {"camera_script": "targets", "camera_target": "bottle",
                  "camera_report": {"saved": True, "sha256": "a" * 64, "bytes": 10, "status": "recognized",
                                    "reason": None, "cleanup_ok": True},
                  "camera_started_ns": T0, "camera_ready_ns": T0 + 1, "ended_pair": "neither", "canary": None,
                  "alignment": summary, "camera_derived": True,
                  "camera_data": flows.PAIRED_CAMERA_DATA[flows.FLOW_TARGETS]}
        self.assertEqual(set(paired), set(flows.PAIRED_KEYS))
        self.assertEqual(set(summary), set(flows.ALIGNMENT_KEYS))
        camera_stage.check_report({"window": {"paired": paired}}, {"window": ("paired",)})
        lines = flows.paired_lines(paired, solution)
        self.assertIn(f"Alignment: {solution['staging']}", lines)
        self.assertIn("Caution: worst_case_x_over_bottle_size", lines)
        self.assertIn("For the L-D4 record: --region 0.070000,0.330000,0.930000,0.970000 --rotation 90 "
                      "--alignment 1.093121,0.874402,0.012310,-0.031077,0", lines)
        # Item G(3): an unconfirmed end whose report could not be written says both.
        unclean = flows.paired_lines(dict(paired, camera_report=dict(paired["camera_report"], cleanup_ok=False,
                                                                     saved=False, reason="guide_worker_unresponsive")))
        self.assertEqual(unclean, [guidance.LINE_INTERRUPTED, "The camera run's report was NOT saved.",
                                   guidance.TELL_THE_MANAGER])
        refused = flows.paired_lines(dict(paired, alignment=flows.alignment_summary(
            {"status": "refused", "refusals": ["target_left_too_few_frames"]}, None, 90)),
            {"status": "refused", "refusals": ["target_left_too_few_frames"]})
        self.assertIn("Alignment: refused (target_left_too_few_frames)", refused)
        self.assertFalse([line for line in refused if line.startswith("For the L-D4 record")])


class CameraWorker(part1.FakeWorker):
    """The camera half's scripted worker; stops are logged beside the display's."""
    made = []

    def __init__(self, spec, on_event, log):
        self.log, self.marks = log, []
        super().__init__(spec, on_event)
        part1.FakeWorker.made.remove(self)
        CameraWorker.made.append(self)

    def stop(self):
        self.log.append("camera_stop")
        super().stop()

    def mark(self, label, monotonic_ns):
        self.marks.append(label)

    def close(self, join_seconds=None):
        self.join_seconds = join_seconds
        super().close()


def camera_report(status="recognized", reason=None, frames=(), cleanup_ok=True):
    report = guided_run.unstarted_report(guided_run.Config(script="canary", helper="h", report_path=Path("x.json"),
                                                           limits=guided_run.run_limits("canary")), "x")
    report.update(status=status, reason=reason, cleanup_ok=cleanup_ok, confirmation=confirmation.OPERATOR_WINDOW,
                  detections=list(frames), marks={"recorded": []})
    return report


@unittest.skipUnless(QT and hud_tests.NUMPY_CV2, "Needs PySide6, NumPy and OpenCV")
class PairedWindowTests(unittest.TestCase):
    """The window with both halves scripted and its own clock: Start, the order of the halves, every end."""
    advance, offered, press = part1.WindowTests.advance, part1.WindowTests.offered, part1.WindowTests.press

    @classmethod
    def setUpClass(cls):
        from PySide6 import QtWidgets
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self):
        part1.FakeWorker.made, part1.FakeWorker.fail_start, CameraWorker.made = [], False, []
        self.now, self.log, self.finished = T0, [], []
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def window(self, flow=flows.FLOW_CANARY, patience_seconds=guided_run.WORKER_PATIENCE_SECONDS, report_path=None):
        camera = guided_run.Config(script=flows.PAIRED[flow][1], helper="/pinned/helper",
                                   report_path=report_path or Path(self.directory.name) / "camera.json",
                                   limits=guided_run.run_limits(flows.PAIRED[flow][1]), target=flows.PAIRED[flow][2],
                                   presence_watcher="/pinned/watcher", region=(0.07, 0.33, 0.93, 0.97), rotation=90)
        log = self.log

        class DisplayWorker(part1.FakeWorker):
            def stop(self):
                log.append("display_stop")
                super().stop()

        def finish(report, block, reason):
            final = dict(report or {}, window=block)
            if reason is not None:
                final.update(status="error", reason=reason)
            self.finished.append(final)
            return final
        half = camera_hud.CameraHalf(camera, flow, worker_factory=lambda spec, on_event: CameraWorker(spec, on_event, log),
                                     clock=lambda: self.now, patience_seconds=patience_seconds)
        notices = (contract.EXPORT_NOTICE, confirmation.SYNTHETIC_PICTURE_NOTICE)
        config = display_window.Config(
            flow=flow, notices=camera_hud.window_notices(notices), bounds="130 seconds.", spec={"argv": []},
            worker_command=["/nonexistent"], unstarted=lambda reason: {"status": "error", "reason": reason},
            finish=finish, companion=half)
        window = display_window.create_window(config, worker_factory=DisplayWorker, clock=lambda: self.now)
        window.timer.stop()
        window.show()
        self.addCleanup(window.hide)
        self.app.processEvents()
        self.current = window
        return window

    def started(self, flow=flows.FLOW_CANARY, **options):
        window = self.window(flow, **options)
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_NEXT)  # The camera half's export notice is the first page.
        self.advance(int(display_window.START_DWELL_SECONDS * 1000))
        self.press(display_window.TEXT_START)
        return window, part1.FakeWorker.made[-1]

    def displayed(self, window, display):
        display.on_event(("display", "first_presented", self.now))
        self.advance(100)
        return CameraWorker.made[-1]

    def end_display(self, display, status="completed", reason="schedule", launched=True):
        display.on_event(("report", part1.run_report(status, reason, launched=launched)))
        self.advance(100)

    def finish_pages(self, window):
        """The pages after the run as a wearer goes through them: Yes to each question, the watch held."""
        if window.phase == display_window.PHASE_QUESTIONS:
            for question, _, _, _ in window.answers.questions():
                self.advance(display_window.GUARD_SECONDS * 1000 + 50)
                window.answer_buttons[(question, flows.YES)].click()
            self.press(display_window.TEXT_NEXT)
        self.advance(10_500)
        self.press(display_window.TEXT_UNCHANGED)
        return self.finished[-1]

    def saved_camera(self):
        return json.loads((Path(self.directory.name) / "camera.json").read_text())

    def test_start_comes_after_both_notices_and_starts_the_display_first_and_the_camera_on_its_first_update(self):
        window = self.window()
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.assertIn("Press Next to read the next page.", window.notice_label.text())
        self.assertFalse(window.buttons[display_window.TEXT_START].isVisible())
        self.press(display_window.TEXT_NEXT)
        self.assertIn("camera_hud --synthetic-picture", window.notice_label.text())
        self.advance(int(display_window.START_DWELL_SECONDS * 1000))
        self.assertEqual((part1.FakeWorker.made, CameraWorker.made), ([], []))
        self.press(display_window.TEXT_START)
        (display,) = part1.FakeWorker.made
        self.advance(2000)
        self.assertEqual(CameraWorker.made, [])  # Nothing shown yet: no camera.
        camera = self.displayed(window, display)
        self.assertTrue(camera.started)
        self.assertEqual((camera.spec["presence_watcher"], camera.spec["helper"], camera.spec["target"],
                          camera.spec["limits"]["max_seconds"], camera.spec["validation"], camera.spec["rotation"]),
                         ("/pinned/watcher", "/pinned/helper", "horse", 30, False, 90))
        # The run screen shows the camera half's script, timed from the reader's ready: the panel alone, then the
        # real copy.
        camera.on_event(("ready", self.now))
        self.advance(200)
        self.assertEqual(window.big.text(), guidance.CANARY_PANEL_TEXT)
        self.assertEqual(camera.marks, ["out_of_view"])
        self.advance(14_200)
        self.assertEqual((window.big.text(), camera.marks), (guidance.CANARY_PRINT_TEXT, ["out_of_view", "in_view"]))
        shown = {window.title.text(), window.body.text(), window.big.text(), window.line.text()}
        self.assertLessEqual(shown - {""}, {"Step L-D2", display_window.TEXT_RUNNING, guidance.CANARY_PRINT_TEXT})
        # The camera half ends on its own bound: the display runs on to its own end; then the pages after the run.
        camera.on_event(("report", camera_report()))
        self.advance(100)
        self.assertEqual((window.phase, self.log), (display_window.PHASE_RUN, []))
        self.end_display(display)
        self.assertEqual(window.phase, display_window.PHASE_QUESTIONS)

    def test_stop_ends_both_the_display_first(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        self.press(display_window.TEXT_STOP)
        self.assertEqual(self.log, ["display_stop", "camera_stop"])
        self.end_display(display, "cancelled", "stop_button")
        self.assertEqual(window.phase, display_window.PHASE_RUN)  # The camera half's end is waited for.
        camera.on_event(("report", camera_report("stopped", "stop_requested")))
        self.advance(100)
        self.assertNotEqual(window.phase, display_window.PHASE_RUN)
        self.assertEqual(self.finish_pages(window)["window"]["paired"]["ended_pair"], flows.PAIR_ENDED_BY_WINDOW)

    def test_the_camera_half_failing_ends_the_display_and_both_reports_are_saved(self):
        window, display = self.started(flows.FLOW_TARGETS)
        camera = self.displayed(window, display)
        camera.on_event(("report", camera_report("error", "presence_watch_not_armed")))
        self.advance(100)
        self.assertEqual(self.log, ["display_stop"])
        self.end_display(display, "cancelled", "stop_button")
        self.assertEqual(window.ended_by, flows.ENDED_CAMERA)
        final = self.finish_pages(window)
        paired = final["window"]["paired"]
        self.assertEqual((final["reason"], paired["ended_pair"], paired["camera_report"]["status"],
                          paired["camera_report"]["reason"]),
                         ("camera_half_ended", "camera_half", "error", "presence_watch_not_armed"))
        data = (Path(self.directory.name) / "camera.json").read_bytes()
        self.assertEqual((paired["camera_report"]["sha256"], paired["camera_report"]["bytes"]),
                         (hashlib.sha256(data).hexdigest(), len(data)))
        saved = json.loads(data)
        self.assertEqual((saved["guide"]["script"], saved["guide"]["paired_with"]["step"], saved["status"]),
                         ("targets", "B4", "error"))
        self.assertEqual(paired["alignment"]["status"], "refused")  # The solver names what it could not use.

    def test_a_display_refused_before_it_came_up_never_starts_the_camera_and_both_reports_are_saved(self):
        window, display = self.started()
        self.end_display(display, "refused", "scope_record_expired", launched=False)
        self.assertEqual((CameraWorker.made, self.log), ([], []))
        final = self.finished[-1]
        self.assertEqual((final["status"], final["window"]["paired"]["ended_pair"],
                          final["window"]["paired"]["camera_started_ns"]),
                         ("refused", "camera_not_started", None))
        saved = self.saved_camera()
        self.assertEqual((saved["status"], saved["reason"], saved["guide"]["started_by_start_button"]),
                         ("error", flows.CAMERA_NOT_STARTED, False))
        self.assertEqual(final["window"]["paired"]["canary"], None)  # No picture times, no counts.

    def test_the_display_ending_first_ends_the_camera_half_and_the_pages_wait_for_it(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        self.end_display(display, "error", "bridge_exited")
        self.assertEqual((self.log, window.phase, window.ended_pair),
                         (["camera_stop"], display_window.PHASE_RUN, flows.PAIR_ENDED_BY_DISPLAY))
        camera.on_event(("report", None))  # Its worker ended without a report: interrupted, its end unconfirmed.
        self.advance(100)
        self.assertEqual(window.phase, display_window.PHASE_INTERRUPTED)  # Its helper's bound is waited out.
        self.advance((window.camera.helper_gone_ns - self.now) / MS + 500, step=500)
        self.finish_pages(window)
        self.assertIn(guidance.LINE_INTERRUPTED, window.body.text())
        self.assertEqual(self.saved_camera()["guide"]["ended_by"], guidance.ENDED_HELPER)  # Nobody pressed Stop.
        saved = self.saved_camera()
        self.assertEqual((saved["reason"], saved["cleanup_ok"]), ("guide_worker_ended_without_report", False))

    def test_cancel_before_start_saves_an_unstarted_camera_report_with_nothing_launched(self):
        self.window()
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_CANCEL)
        self.assertEqual((part1.FakeWorker.made, CameraWorker.made), ([], []))
        self.assertEqual(self.saved_camera()["reason"], flows.CAMERA_NOT_STARTED)
        self.assertEqual(self.finished[-1]["window"]["paired"]["ended_pair"], flows.PAIR_CAMERA_NOT_STARTED)


    # ---- review of #142, item 1: a signal outranks the camera half's end and any stop in progress -------------------
    def signalled(self, window, number=2):
        window.signal_number, window.signal_count = number, window.signal_count + 1

    def assert_left_with_both_reports(self, window, number=2):
        final = self.finished[-1]
        self.assertEqual((window.phase, window.leave, final["reason"], final["command"]["exit_code"],
                          final["window"]["ended_by"]), (display_window.PHASE_RESULT, True, "signal", 128 + number,
                                                          "signal"))
        self.assertTrue((Path(self.directory.name) / "camera.json").is_file())
        self.assertTrue(final["window"]["paired"]["camera_report"]["saved"])

    def test_a_signal_and_the_camera_halfs_signalled_report_in_one_tick_leave_with_both_reports(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        camera.on_event(("report", camera_report("cancelled", "signal")))
        self.signalled(window)
        self.advance(50)
        self.assertEqual((self.log, window.ended_by), (["display_stop"], flows.ENDED_SIGNAL))
        self.end_display(display, "cancelled", "stop_button")
        self.assert_left_with_both_reports(window)

    def test_the_camera_halfs_signalled_report_one_tick_before_the_signal_still_leaves(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        camera.on_event(("report", camera_report("cancelled", "signal")))
        self.advance(50)
        self.assertEqual(window.ended_by, flows.ENDED_CAMERA)
        self.signalled(window, 15)
        self.advance(50)
        self.assertEqual(window.ended_by, flows.ENDED_SIGNAL)
        self.end_display(display, "cancelled", "stop_button")
        self.assert_left_with_both_reports(window, 15)

    def test_a_signal_first_stops_both_and_leaves_once_both_reports_are_in(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        self.signalled(window, 1)
        self.advance(50)
        self.assertEqual(self.log, ["display_stop", "camera_stop"])
        camera.on_event(("report", camera_report("cancelled", "signal")))
        self.advance(50)
        self.assertIsNone(window.final)
        self.end_display(display, "cancelled", "stop_button")
        self.assert_left_with_both_reports(window, 1)
        self.assertEqual(self.saved_camera()["guide"]["ended_by"], guidance.ENDED_SIGNAL)

    # ---- item 3: the camera report's guide block says what happened -------------------------------------------------
    def ran_to_the_pages(self, flow=flows.FLOW_CANARY):
        window, display = self.started(flow)
        camera = self.displayed(window, display)
        camera.on_event(("report", camera_report()))
        self.advance(100)
        self.end_display(display)
        return window

    def guide_watch(self):
        guide = self.saved_camera()["guide"]
        return (guide["watch"], guide["watch_seconds_required"], guide["observations"]["watch_seconds_elapsed"],
                guide["observations"]["watch_completed"], guide["ended_by"])

    def test_the_camera_reports_watch_is_the_windows_held_to_its_end(self):
        window = self.ran_to_the_pages()
        self.finish_pages(window)
        watch, required, elapsed, completed, ended_by = self.guide_watch()
        self.assertEqual((watch, required, completed, ended_by), ("held", 10, True, guidance.ENDED_HELPER))
        self.assertGreaterEqual(elapsed, 10.0)
        self.assertEqual(self.finished[-1]["window"]["watch"]["seconds_counted"], elapsed)

    def test_the_camera_reports_watch_changed_during_the_count(self):
        window = self.ran_to_the_pages()
        for question, _, _, _ in window.answers.questions():
            self.advance(display_window.GUARD_SECONDS * 1000 + 50)
            window.answer_buttons[(question, flows.YES)].click()
        self.press(display_window.TEXT_NEXT)
        self.advance(3_000)
        self.press(display_window.TEXT_CHANGED)
        self.press(display_window.TEXT_CONFIRM_CHANGED)
        watch, required, elapsed, completed, _ = self.guide_watch()
        self.assertEqual((watch, required, completed), ("held", 10, False))
        self.assertTrue(3.0 <= elapsed < 10.0, elapsed)
        self.assertEqual(self.saved_camera()["guide"]["observations"]["passthrough_after"], "changed")

    def test_the_camera_reports_watch_when_the_window_is_closed_during_it_and_before_it(self):
        window = self.ran_to_the_pages()
        for question, _, _, _ in window.answers.questions():
            self.advance(display_window.GUARD_SECONDS * 1000 + 50)
            window.answer_buttons[(question, flows.YES)].click()
        self.press(display_window.TEXT_NEXT)
        self.advance(3_000)
        window.close()
        self.advance(50)
        watch, required, elapsed, completed, _ = self.guide_watch()
        self.assertEqual((watch, required, completed), ("held", 10, False))
        self.assertTrue(3.0 <= elapsed < 10.0, elapsed)
        (Path(self.directory.name) / "camera.json").unlink()
        window = self.ran_to_the_pages()
        self.assertEqual(window.phase, display_window.PHASE_QUESTIONS)
        window.close()
        self.advance(50)
        self.assertEqual(self.guide_watch()[:4], ("run_not_started", 10, None, False))

    # ---- item 6: a camera half whose helper's end is not confirmed ----------------------------------------------------
    def test_an_unconfirmed_camera_end_makes_no_counts_says_so_and_holds_the_watch_until_the_helpers_bound(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        frames = [{"observed_ns": self.now, "labels": [], "detections": []}]
        camera.on_event(("report", camera_report("recognized", None, frames, cleanup_ok=False)))
        self.advance(100)
        self.assertEqual(self.log, ["display_stop"])  # Not a clean end: the display is ended too.
        report = part1.run_report("cancelled", "stop_button")
        report["picture"] = {"first_presented_ns": T0, "last_presented_ns": self.now + 10 * MS}
        display.on_event(("report", report))
        self.advance(100)
        self.assertEqual((window.phase, window.watch_started_ns), (display_window.PHASE_INTERRUPTED, None))
        self.assertEqual(window.title.text(), guided_run.INTERRUPTED_TEXT)
        half = window.camera
        self.assertLess(self.now, half.helper_gone_ns)
        self.advance((half.helper_gone_ns - self.now) / MS - 1_000, step=500)
        self.assertEqual(window.phase, display_window.PHASE_INTERRUPTED)  # Not before the bound.
        self.advance(2_000, step=500)
        self.assertNotEqual(window.phase, display_window.PHASE_INTERRUPTED)
        final = self.finish_pages(window)
        paired = final["window"]["paired"]
        self.assertEqual((paired["canary"], paired["camera_derived"], paired["camera_data"],
                          paired["camera_report"]["cleanup_ok"]), (None, False, None, False))
        page = window.body.text()
        self.assertIn(guidance.TELL_THE_MANAGER, page)
        self.assertIn(guidance.LINE_UNCLEAN, page)
        self.assertNotIn("Picture only", page)

    def test_a_closed_window_with_an_unconfirmed_display_cleanup_still_waits_out_the_helpers_bound(self):
        # Review of #142, item A: only a close that writes the report at once is exempt from the helper's wait.
        window, display = self.started()
        camera = self.displayed(window, display)
        window.close()
        self.advance(50)
        self.assertEqual(self.log, ["display_stop", "camera_stop"])
        camera.on_event(("report", None))  # The camera worker ends without a report: its helper's end unconfirmed.
        self.advance(50)
        display.on_event(("report", part1.run_report("cancelled", "stop_button", cleanup_ok=False)))
        self.advance(50)
        half = window.camera
        self.assertEqual((window.phase, window.final), (display_window.PHASE_INTERRUPTED, None))
        self.advance((half.helper_gone_ns - self.now) / MS - 1_000, step=500)
        self.assertEqual((window.phase, window.watch_started_ns), (display_window.PHASE_INTERRUPTED, None))
        self.advance(2_000, step=500)
        self.assertEqual(window.phase, display_window.PHASE_PANEL)  # Then the panel question and the watch.

    # ---- item 10: giving up on a camera worker does not hold the tick --------------------------------------------------
    def test_giving_up_on_the_camera_worker_sends_the_displays_stop_in_the_same_tick(self):
        window, display = self.started(patience_seconds=0.2)
        self.displayed(window, display)
        half = window.camera
        self.advance((half.deadline_ns - self.now) / MS + 100, step=500)
        self.assertEqual(self.log, ["camera_stop"])  # Past its own deadline: stopped, and it does not answer.
        while not half.done:
            self.now += 50 * MS
            window.tick()
        self.assertEqual((self.log, display.stopped), (["camera_stop", "display_stop"], 1))
        self.assertEqual((CameraWorker.made[-1].terminated, half.report["reason"]),
                         (1, "guide_worker_unresponsive"))

    def test_a_display_worker_given_up_on_takes_the_camera_half_with_it_and_asks_about_the_panel(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        self.press(display_window.TEXT_STOP)
        self.assertEqual(self.log, ["display_stop", "camera_stop"])
        self.advance(31_000, step=500)  # Neither answers: SIGTERM after 15 s, then the display worker is killed.
        self.assertEqual((display.terminated, getattr(display, "killed", 0), window.phase),
                         (1, 1, display_window.PHASE_PANEL))
        self.assertTrue(window.camera.done)
        self.assertEqual(window.camera.report["reason"], "guide_worker_unresponsive")
        self.assertEqual(camera.join_seconds, 0)  # Its reader is not waited for.

    # ---- items 13 and 16(c): the paired block, the camera report's statement, the result page --------------------------
    def test_the_canarys_block_and_page_and_the_camera_reports_statement(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        camera.on_event(("ready", self.now))
        self.advance(100)
        frames = [{"observed_ns": self.now + offset * MS, "labels": labels, "detections": []}
                  for offset, labels in ((10, []), (20, ["person"]), (30, ["horse"]))]
        report = camera_report(frames=frames)
        report["marks"] = {"recorded": [{"label": "in_view", "monotonic_ns": self.now + 25 * MS}]}
        camera.on_event(("report", report))
        self.advance(100)
        self.assertEqual(window.big.text(), flows.CAMERA_DONE_TEXT[flows.FLOW_CANARY])  # Item 12: the display runs on.
        shown = part1.run_report()
        shown["picture"] = {"first_presented_ns": T0, "last_presented_ns": self.now + 100 * MS}
        display.on_event(("report", shown))
        self.advance(100)
        final = self.finish_pages(window)
        paired = final["window"]["paired"]
        self.assertEqual((paired["camera_derived"], paired["camera_data"], paired["canary"]["frames_panel_only"],
                          paired["canary"]["label_frames_panel_only"], paired["canary"]["label_frames_print"]),
                         (True, "label_counts_from_the_camera_reports_frames", 2, 0, 1))
        for line in flows.paired_lines(paired):
            self.assertIn(line, window.body.text())
        self.assertIn("frames had a horse. Real copy shown: 1 of ", window.body.text())
        self.assertNotIn("Print held", window.body.text())
        statement = self.saved_camera()["camera_data"]["statement"]
        self.assertIn("names with --camera-report", statement)
        self.assertNotIn("names with --report", statement)

    def test_finish_on_a_window_ended_during_the_camera_run_stops_it_and_saves_it_as_interrupted(self):
        window, display = self.started()
        camera = self.displayed(window, display)
        half = window.camera
        paired = half.finish(None, watch=flows.watch_block(10, state=flows.WATCH_SKIPPED), starting_state="colour_stable",
                             ended_by=flows.ENDED_SIGNAL, ended_pair=flows.PAIR_ENDED_BY_WINDOW, started_ns=T0)
        self.assertEqual(camera.stopped, 1)
        saved = self.saved_camera()
        self.assertEqual((saved["reason"], saved["cleanup_ok"], paired["camera_report"]["cleanup_ok"],
                          saved["guide"]["ended_by"]), ("guide_window_ended_during_run", False, False, "signal"))

    def test_a_camera_report_that_cannot_be_written_goes_to_the_terminal_and_fails_the_command(self):
        import contextlib
        import io
        window = self.window(report_path=Path(self.directory.name) / "gone" / "camera.json")
        half = window.camera
        half.not_started()
        paired = half.finish(None, watch=flows.watch_block(10, state="run_not_started"), starting_state=None,
                             ended_by=flows.ENDED_CANCEL, ended_pair=flows.PAIR_CAMERA_NOT_STARTED, started_ns=None)
        self.assertFalse(paired["camera_report"]["saved"])
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            final = camera_hud.camera_report_kept({"command": {"exit_code": 0}}, half)
        self.assertEqual(final["command"]["exit_code"], 1)
        self.assertIn("Camera report not written", err.getvalue())
        self.assertIn('"reason": "camera_half_not_started"', err.getvalue())


@unittest.skipUnless(QT and hud_tests.NUMPY_CV2, "Needs PySide6, NumPy and OpenCV")
class PairedReportFlagTests(unittest.TestCase):
    def test_camera_opened_follows_the_helpers_launch_or_an_unknown_end_and_camera_derived_stays_the_panels(self):
        # Review of #142, item 13: through the command's own finish, on its fallback report of the mode's schema.
        with tempfile.TemporaryDirectory() as directory:
            camera = camera_hud.camera_half_config(flows.FLOW_CANARY, {"region": None, "rotation": 0, "seconds": None},
                                                   Path(directory) / "c.json", helper=__file__, watcher=__file__)
            config = camera_hud.window_config(camera_hud.validation_prepared(flows.FLOW_CANARY), flows.FLOW_CANARY, [],
                                              camera=camera)
            # Item D: from the camera report's launch of the helper, not from the half's start.
            for started, launched, opened in ((T0, True, True), (T0, False, False), (None, None, False)):
                paired = dict.fromkeys(flows.PAIRED_KEYS)
                paired.update(camera_started_ns=started, camera_derived=False, camera_report=dict(dict.fromkeys(
                    flows.CAMERA_REPORT_KEYS), helper_launched=launched))
                block = flows.window_block(flows.FLOW_CANARY, flows.Answers(flows.FLOW_CANARY), starting_state=None,
                                           notices_shown=[1, 2], started_ns=T0, ended_by="run", start_hold=None,
                                           watch=flows.watch_block(10, state="run_not_started"), paired=paired)
                final = config.finish(None, block, flows.WORKER_NO_REPORT)
                with self.subTest(started=started, launched=launched):
                    self.assertEqual((final["camera_opened"], final["camera_derived"]), (opened, False))


@unittest.skipUnless(QT and hud_tests.NUMPY_CV2, "Needs PySide6, NumPy and OpenCV")
class UnknownEndOpenedTests(unittest.TestCase):
    """Review of #142, the second check's item 2: an end the window cannot see into counts as the camera opened."""

    def opened(self, play):
        with tempfile.TemporaryDirectory() as directory:
            camera = camera_hud.camera_half_config(flows.FLOW_CANARY, {"region": None, "rotation": 0, "seconds": None},
                                                   Path(directory) / "c.json", helper=__file__, watcher=__file__)
            config = camera_hud.window_config(camera_hud.validation_prepared(flows.FLOW_CANARY), flows.FLOW_CANARY, [],
                                              camera=camera)
            half, events = config.companion, []
            half.worker_factory = lambda spec, on_event: CameraWorker(spec, on_event, [])
            half.start(events.append, T0)
            play(half)
            paired = half.finish(None, watch=flows.watch_block(10, state="run_not_started"), starting_state=None,
                                 ended_by=flows.ENDED_RUN, ended_pair=flows.PAIR_ENDED_BY_DISPLAY, started_ns=T0)
            block = flows.window_block(flows.FLOW_CANARY, flows.Answers(flows.FLOW_CANARY), starting_state=None,
                                       notices_shown=[1, 2], started_ns=T0, ended_by="run", start_hold=None,
                                       watch=flows.watch_block(10, state="run_not_started"), paired=paired)
            return paired, config.finish(None, block, flows.WORKER_NO_REPORT)["camera_opened"]

    def test_a_worker_that_ends_without_a_report_after_its_ready_counts_as_opened(self):
        def play(half):
            half.on_event(("ready", T0 + 1_000 * MS), T0 + 1_000 * MS)
            half.on_event(("report", None), T0 + 2_000 * MS)
        paired, opened = self.opened(play)
        self.assertEqual((paired["camera_report"]["helper_launched"], paired["camera_ready_ns"] is not None, opened),
                         (False, True, True))

    def test_an_unresponsive_worker_counts_as_opened(self):
        def play(half):
            half.stop(T0 + 1_000 * MS)
            half.terminated_ns = T0 + 2_000 * MS
            half.give_up()
        paired, opened = self.opened(play)
        self.assertEqual((paired["camera_report"]["reason"], paired["camera_report"]["cleanup_ok"],
                          paired["camera_ready_ns"], opened), ("guide_worker_unresponsive", False, None, True))

    def test_a_half_refused_before_its_launch_counts_as_not_opened(self):
        def play(half):
            report = camera_report("error", "presence_watch_not_armed")  # A clean refusal: no capture, nothing ready.
            half.on_event(("report", report), T0 + 1_000 * MS)
        paired, opened = self.opened(play)
        self.assertEqual((paired["camera_report"]["helper_launched"], opened), (False, False))


@unittest.skipUnless(QT and hud_tests.NUMPY_CV2, "Needs PySide6, NumPy and OpenCV")
class ContractPrefetchTests(unittest.TestCase):
    """#145 joined with the paired half's pins: a binary that is not the pinned one is never executed in any mode, a
    wrong watcher launches nothing, and another contract digest launches nothing but the pinned helper's --describe."""

    def setUp(self):
        import os
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.base = Path(self.directory.name)
        runtime = self.base / "runtime"
        runtime.mkdir(mode=0o700)
        from unittest import mock
        patch = mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(runtime)})
        patch.start()
        self.addCleanup(patch.stop)

    def recorder(self, name, describe_digest="0" * 64):
        """An executable that appends its arguments to ``<name>.log`` and, asked --describe, states a digest."""
        log, path = self.base / f"{name}.log", self.base / name
        path.write_text(f"#!/bin/sh\necho \"$*\" >> {log}\nif [ \"$1\" = --describe ]; then\n"
                        f"  echo '{{\"event\":\"describe\",\"contract_digest\":\"{describe_digest}\"}}'\nfi\nexit 3\n")
        path.chmod(0o755)
        return path, log

    def run_recognize(self, helper, **options):
        from sightcircuit.commands import camera_recognize
        return camera_recognize.recognize(str(helper), {"fps": 5, "max_seconds": 2, "max_frames": 5}, (0,),
                                          detector_factory=camera_hud.ValidationDetector, confirmed=True, **options)

    @staticmethod
    def lines(log):
        return log.read_text().splitlines() if log.exists() else []

    def test_a_helper_that_is_not_the_pinned_one_is_never_run_in_any_mode(self):
        helper, helper_log = self.recorder("helper")
        watcher, _ = self.recorder("watcher")
        for options in ({}, {"presence_watcher": str(watcher), "watcher_sha256": camera_hud.file_sha256(watcher)}):
            with self.subTest(watched=bool(options)):
                report = self.run_recognize(helper, helper_sha256="0" * 64, **options)
                self.assertEqual(self.lines(helper_log), [])  # Not even --describe.
                self.assertEqual(report["frames_received"], 0)

    def test_a_watcher_that_is_not_the_pinned_one_runs_nothing(self):
        helper, helper_log = self.recorder("helper")
        watcher, watcher_log = self.recorder("watcher")
        report = self.run_recognize(helper, helper_sha256=camera_hud.file_sha256(helper), presence_watcher=str(watcher),
                                    watcher_sha256="0" * 64)
        self.assertEqual((self.lines(helper_log), self.lines(watcher_log)), ([], []))
        self.assertEqual((report["reason"], report["helper_launched"]), ("presence_watch_not_armed", False))

    def test_another_contract_digest_runs_only_the_pinned_helpers_describe_and_opens_no_camera(self):
        helper, helper_log = self.recorder("helper", describe_digest="f" * 64)
        watcher, watcher_log = self.recorder("watcher")
        report = self.run_recognize(helper, helper_sha256=camera_hud.file_sha256(helper), presence_watcher=str(watcher),
                                    watcher_sha256=camera_hud.file_sha256(watcher))
        self.assertEqual((self.lines(helper_log), self.lines(watcher_log)), (["--describe"], []))
        self.assertEqual((report["status"], report["reason"]), ("refused", "contract_digest_mismatch"))
        # Through the paired half and the command's finish: no helper launched, no camera opened.
        camera = camera_hud.camera_half_config(flows.FLOW_TARGETS, {"region": None, "rotation": 0, "seconds": None},
                                               self.base / "c.json", helper=helper, watcher=watcher)
        config = camera_hud.window_config(camera_hud.validation_prepared(flows.FLOW_TARGETS), flows.FLOW_TARGETS, [],
                                          camera=camera)
        half = config.companion
        half.worker_factory = lambda spec, on_event: CameraWorker(spec, on_event, [])
        half.start(lambda event: None, T0)
        half.on_event(("report", report), T0 + MS)
        paired = half.finish(None, watch=flows.watch_block(10, state="run_not_started"), starting_state=None,
                             ended_by=flows.ENDED_RUN, ended_pair=flows.PAIR_ENDED_BY_CAMERA, started_ns=T0)
        block = flows.window_block(flows.FLOW_TARGETS, flows.Answers(flows.FLOW_TARGETS), starting_state=None,
                                   notices_shown=[1, 2], started_ns=T0, ended_by="run", start_hold=None,
                                   watch=flows.watch_block(10, state="run_not_started"), paired=paired)
        final = config.finish(None, block, flows.WORKER_NO_REPORT)
        self.assertEqual((paired["camera_report"]["reason"], paired["camera_report"]["helper_launched"],
                          final["camera_opened"]), ("contract_digest_mismatch", False, False))

    def test_without_pins_the_describe_comes_first_as_on_main(self):
        # camera_guide alone and camera_recognize name no digest: the prefetch runs before the watch, as on main.
        from unittest import mock
        from sightcircuit.commands import camera_recognize
        helper, _ = self.recorder("helper")
        order = []
        with mock.patch.object(camera_recognize.camera_helper, "prefetch_contract_digest",
                               side_effect=lambda binary, **options: order.append(("prefetch", options))), \
                mock.patch.object(camera_recognize.camera_helper, "run_export",
                                  side_effect=AssertionError("stop here")):
            with self.assertRaises(AssertionError):
                self.run_recognize(helper)
        self.assertEqual(order, [("prefetch", {})])


@unittest.skipUnless(QT and hud_tests.NUMPY_CV2, "Needs PySide6, NumPy and OpenCV")
class ValidationOffscreenTests(unittest.TestCase):
    def test_validate_puts_its_windows_offscreen_whatever_the_environment_names(self):
        # L12's third review, item 11: forced, as camera_guide's validation forces it.
        import os
        from unittest import mock
        seen = []

        def drive(config, **_options):
            seen.append(os.environ.get("QT_QPA_PLATFORM"))
            raise TimeoutError("stopped here")
        with mock.patch.dict(os.environ, {"QT_QPA_PLATFORM": "xcb"}), \
                mock.patch.object(display_window, "drive_validation", side_effect=drive):
            for flow in flows.FLOWS:
                part = camera_hud.validate_window(flow, Path(__file__), Path("/nonexistent/bridge"), Path(__file__))
                self.assertEqual(part["ok"], False)
        self.assertEqual(seen, ["offscreen"] * len(flows.FLOWS))


class RealWorkerGiveUpTests(unittest.TestCase):
    def test_closing_a_worker_given_up_on_does_not_wait_for_its_reader(self):
        # A worker that ignores SIGTERM: closing it with no wait returns at once, and the window does not kill it.
        # The child says when its handler is in place, and SIGTERM is sent only then: sent earlier, the default
        # action killed the child before it could ignore anything (``RunWorker.start`` blocks only SIGHUP and SIGTSTP
        # in it), and the last assertion passed only because ``poll`` ran before the child was reaped (L12's fourth
        # review, 2026-12-06: -15 in 10 of 10 runs 200 ms later).
        import sys
        import time
        stubborn = ("import signal, sys, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                    "print('sigterm ignored', flush=True); time.sleep(30)")
        worker = guided_run.Worker({"run": 1}, lambda event: None, command=[sys.executable, "-c", stubborn])
        worker.start()
        self.addCleanup(worker.process.kill)
        deadline = time.monotonic() + 10
        while worker.unexpected_lines < 1 and worker.process.poll() is None and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(worker.unexpected_lines, 1, "the child never said its handler was in place")
        worker.terminate()
        started = time.monotonic()
        worker.close(join_seconds=0)
        self.assertLess(time.monotonic() - started, 0.5)
        self.assertIsNone(worker.process.poll())  # Never killed by the window: its helper is its own.
        time.sleep(0.2)  # Long enough for a SIGTERM that killed it to have been reaped.
        self.assertIsNone(worker.process.poll())  # It took the SIGTERM and lives on.


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class CommandLineTests(unittest.TestCase):
    DEVICE = ["--allow-hud-output", "--scope-record", "record.json", "--manifest", "manifest.json"]

    def test_refusals_before_anything_is_asked_and_the_display_workers_command_line(self):
        with tempfile.TemporaryDirectory() as directory:
            report, camera = str(Path(directory) / "run.json"), str(Path(directory) / "camera.json")
            picture = ["--synthetic-picture", *self.DEVICE, "--seconds", "130", "--window", "--report", report]
            for arguments, said in (
                    (picture, "it needs --camera-report and --allow-camera-input"),
                    ([*picture, "--camera-report", camera], "--allow-camera-input is required"),
                    ([*picture, "--allow-camera-input", "--camera-report", report], "a path of its own"),
                    ([*picture, "--allow-camera-input", "--camera-report", camera, "--camera-region", "0.9,0,0.1,1"],
                     "--camera-region"),
                    ([*picture, "--allow-camera-input", "--camera-report", camera, "--camera-seconds", "31"],
                     "invalid choice"),
                    (["--synthetic-boxes", *self.DEVICE, "--seconds", "20", "--window", "--report", report,
                      "--camera-report", camera], "belong to --window with --synthetic-picture"),
                    # Item 11: a pause blanks the picture while the camera runs.
                    ([*picture, "--allow-camera-input", "--camera-report", camera, "--stops", "1"], "takes no --stops"),
                    ([*picture, "--allow-camera-input", "--camera-report", camera, "--stops", "0"], "takes no --stops"),
                    ([*picture[:-3], "--camera-report", camera], "belong to --window with --synthetic-picture")):
                with self.subTest(said=said):
                    code, printed, shown = hud_tests.run_main(arguments)
                    self.assertEqual((code, printed), (2, None))
                    self.assertIn(said, shown)
            # Item 9: --report's file through a linked directory is still --report's file.
            linked = Path(directory) / "linked"
            linked.symlink_to(directory)
            code, printed, shown = hud_tests.run_main([*picture, "--allow-camera-input", "--camera-report",
                                                       str(linked / "run.json")])
            self.assertEqual((code, printed), (2, None))
            self.assertIn("a path of its own", shown)
        raw = ["--synthetic-targets", "--allow-hud-output", "--window", "--report", "r.json", "--allow-camera-input",
               "--camera-report", "c.json", "--camera-region=0,0,1,1", "--camera-rotation", "90", "--camera-seconds",
               "30", "--seconds", "110"]
        self.assertEqual(camera_hud.worker_arguments(raw, flows.FLOW_TARGETS),
                         ["--synthetic-targets", "--allow-hud-output", "--seconds", "110"])
        # Part 1's camera flows keep their opt-in in the worker.
        self.assertIn("--allow-camera-input", camera_hud.worker_arguments(
            ["--camera", "--allow-camera-input", "--window"], flows.FLOW_L_D4))

    def test_the_documented_window_commands_parse_and_agree_with_their_staging_commands(self):
        from scripts import stage_scope_record
        from sightcircuit.camera import region as regions
        from sightcircuit.runtime import scope
        commands = hud_tests.GuideAndTemplateTests.commands
        reader = type("Reader", (), {"GUIDE": hud_tests.GuideAndTemplateTests.GUIDE})()
        staged = {args.step: args for args in (stage_scope_record.build_parser().parse_args(arguments)
                                               for arguments in commands(reader, "scripts/stage_scope_record.py"))
                  if args.step in ("L-D2", "B4")}
        parsed = [camera_hud.build_parser().parse_args(arguments)
                  for arguments in commands(reader, "scripts/camera_hud.py")]
        windows = [args for args in parsed if args.window and (args.synthetic_picture or args.synthetic_targets)]
        self.assertEqual([("picture" if args.synthetic_picture else "targets") for args in windows],
                         ["picture", "targets"])
        released = re.findall(r"^\s*touch (\S+)$", hud_tests.GuideAndTemplateTests.GUIDE.read_text(), re.M)
        for args in windows:
            step = "L-D2" if args.synthetic_picture else "B4"
            with self.subTest(step=step):
                self.assertEqual(args.scope_record.name, staged[step].out.name)
                self.assertEqual(staged[step].layout, camera_stage.box_layout().layout_id)
                self.assertLessEqual(args.seconds + camera_hud.SYNTHETIC_ALLOWANCE_SECONDS, scope.STEPS[step][1])
                self.assertEqual(args.seconds, 130 if step == "L-D2" else 110)
                self.assertTrue(args.allow_hud_output and args.allow_camera_input and args.report and args.camera_report)
                self.assertNotEqual(args.report, args.camera_report)
                self.assertEqual((args.watch_seconds, args.camera_seconds, args.camera_rotation), (30, None, 90))
                regions.Region(*regions.parse_region(args.camera_region), rotation=args.camera_rotation)
                self.assertEqual(args.hold_start.name, args.report.with_suffix(".go").name)
                self.assertIn(str(args.hold_start), released)
                # Review of #142, item 7: the pins the terminal procedure's tests hold, here for the window's commands.
                self.assertEqual((args.cue, args.key_marks, args.mark_labels, args.stops), ([], False, "", None))
                script = flows.PAIRED[flows.FLOW_CANARY if args.synthetic_picture else flows.FLOW_TARGETS][1]
                self.assertEqual(guided_run.run_limits(script, args.camera_seconds)["max_seconds"], 30)
                if args.synthetic_picture:
                    from sightcircuit.hud import synthetic_picture, synthetic_rows
                    self.assertEqual((args.stop_seconds, args.dwell_seconds), (None, None))
                    plan = synthetic_picture.picture_schedule(args.seconds, 0, 3.0)
                    updates = sum(value for kind, value in plan if kind == "rows")
                    self.assertGreaterEqual(updates, 600)
                    self.assertGreaterEqual(updates / synthetic_rows.UPDATE_HZ, 120)
                else:
                    from sightcircuit.hud import alignment_solver as solver
                    from sightcircuit.hud import synthetic_targets
                    self.assertEqual((args.dwell_seconds, args.stop_seconds), (4.0, 3.0))
                    plan, names = synthetic_targets.targets_schedule(args.seconds, args.dwell_seconds,
                                                                     args.stop_seconds)
                    self.assertEqual((len(names), sum(kind == "stop" for kind, _ in plan)), (24, 4))
                    cycle = 5 * args.dwell_seconds + args.stop_seconds
                    settled = args.dwell_seconds - 0.2 - solver.SETTLE_SECONDS - solver.END_SECONDS
                    self.assertGreaterEqual(30 - 4, cycle + settled)  # The camera's 30 s, its reader ready in 4 s.
                    self.assertEqual(args.camera_region, "0.07,0.33,0.93,0.97")
                # The display worker's command line is the terminal path's own, which prepares as at the terminal.
                worker = camera_hud.build_parser().parse_args(camera_hud.worker_arguments(
                    [str(item) for item in commands(reader, "scripts/camera_hud.py")[parsed.index(args)]],
                    flows.FLOW_CANARY if args.synthetic_picture else flows.FLOW_TARGETS))
                self.assertFalse(worker.window or worker.report or worker.hold_start or worker.camera_report
                                 or worker.allow_camera_input)
        # The solver on the window's two reports, for the camera run's region and rotation.
        targets = windows[1]
        solves = [args for args in parsed if args.solve_alignment and "window" in args.solve_alignment[0].name]
        (solve,) = solves
        self.assertEqual(solve.solve_alignment, [targets.report, targets.camera_report])
        self.assertEqual((solve.region, solve.rotation), (targets.camera_region, targets.camera_rotation))
        self.assertIs(solve.accept_validation_reports, False)


PICTURE_PAGE = [
    "camera_hud --synthetic-picture: shows a public test picture on a panel in the middle of the view in the headset, "
    "for the bounds shown below, and the picture is gone about a second after its updates stop, at the end or in any "
    "scheduled pause.",
    "The picture is opaque and covers the middle of the view, about 62 degrees wide, so the wearer sits for this run.",
    "It is a public test picture from the project's evaluation set and comes from no camera.",
    "A camera run of the kind the previous page calls a recognition command runs beside it: it starts once the "
    "picture is up, shows nothing in the headset, and nothing it detects is shown in this window until both runs "
    "have ended.",
    "Nothing is saved but two reports: this run's report of counts, timings and which picture was shown, together "
    "with any counts worked out from the camera run, printed on this terminal and written to the file you named with "
    "--report; and the camera run's report, as the previous page describes it for a recognition command, written to "
    "the file you named with --camera-report.", LEDGER, WINDOW_END[0],
    "Pressing Start starts this run and, once the picture is up, the camera run; it is not an approval and creates "
    "no scope record."]
PICTURE_TAIL = (
    "\n\nStay seated. The headset shows a picture of horses over the middle of your view; a camera run without display "
    "starts once the picture is up. The screen says what to do: first hands down, looking at the picture; then show "
    "the cameras the real copy of the picture. The camera run ends after about 30 seconds and the picture stays "
    "until the run ends. Two questions follow the run. Press Stop at any passthrough change, any green input, or "
    "if you want to stop. Stop ends both runs.\n\nBounds of this run: 130 seconds, 5 updates a second, picture "
    "darknet-horses, 0 scheduled pauses. Bounds of the camera run beside it, without display: 150 frames, 30 "
    "seconds, 5 frames a second, cameras 0.")
TARGETS_PAGE = [
    "camera_hud --synthetic-targets: shows one target box at a time on a transparent panel in the middle of the view "
    "in the headset, for the bounds shown below: centre, left, right, up, down, a few seconds each, then again after "
    "a pause in which the panel must go blank within about a second.",
    "The wearer holds the bottle in the box, nearer or farther until it just fills the box from top to bottom, and "
    "moves it when the box moves.",
    "The boxes are drawn here and come from no camera.",
    "A camera run of the kind the previous page calls a recognition command runs beside it: it starts once the first "
    "box is up, shows nothing in the headset, and nothing it detects is shown in this window until both runs have "
    "ended.",
    "Nothing is saved but two reports: this run's report of counts and timings, together with any alignment result "
    "worked out from the two runs, printed on this terminal and written to the file you named with --report; and the "
    "camera run's report, as the previous page describes it for a recognition command, written to the file you named "
    "with --camera-report.",
    LEDGER, WINDOW_END[0],
    "Pressing Start starts this run and, once the first box is up, the camera run; it is not an approval and creates "
    "no scope record."]
TARGETS_TAIL = (
    "\n\nThe headset shows a box at five places in turn; a camera run without display starts once the first box is up. "
    "Hold the bottle inside each box, nearer or farther until it just fills it from top to bottom, and move it when "
    "the box moves. The camera run ends after about 30 seconds; keep holding until the boxes stop. One question "
    "follows the run, then the alignment's numbers. Press Stop at any passthrough change, any green input, or if you "
    "want to stop. Stop ends both runs.\n\nBounds of this run: 110 seconds, 5 updates a second. Bounds of the camera "
    "run beside it, without display: 150 frames, 30 seconds, 5 frames a second, cameras 0.")


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS)
class MainPairedTests(hud_tests.DeviceModeCase):
    """``main`` for both documented flows with the window replaced: what the window would be given (review of #142,
    items 4, 8, 14 and 16(a)). The fixture's pinned helper and watcher are the camera stand-ins."""

    def arguments(self, flow, **changes):
        seconds, extra = ("130", []) if flow == flows.FLOW_CANARY else ("110", ["--dwell-seconds", "4", "--stop-seconds", "3"])
        name = "l-d2" if flow == flows.FLOW_CANARY else "b4"
        record, _ = self.staged("L-D2" if flow == flows.FLOW_CANARY else "B4", hud_config=PANEL)
        return [flows.PAIRED[flow][0], "--allow-hud-output", "--scope-record", str(record),
                "--manifest", str(self.path), "--seconds", seconds, *extra, "--window",
                "--watch-seconds", "30", "--report", str(self.out / f"{name}-window-panel.json"), "--allow-camera-input",
                "--camera-report", str(self.out / f"{name}-window-camera.json"), "--camera-region",
                "0.07,0.33,0.93,0.97", "--camera-rotation", "90"]

    def captured(self, flow, arguments=None):
        from unittest import mock
        configs = []

        def window(config, **_options):
            configs.append(config)
            return {"command": {"exit_code": 0}}
        with mock.patch.object(display_window, "run_window", side_effect=window):
            code, printed, shown = hud_tests.run_main(arguments or self.arguments(flow))
        self.assertEqual(code, 0, shown)
        (config,) = configs
        return config

    def test_the_first_page_shows_both_runs_bounds_under_the_export_notice_that_says_they_are_below(self):
        # The owner's answer of 2026-12-03 ("Yes, show them (Recommended)"): the export notice, the paired flows' first
        # page, says its bounds are shown below; the paired bounds line (both runs, as the last page names them) is now
        # under it. The camera run's part is its own limits, the display's its own bounds; the notices are unchanged.
        from tests.test_display_window import notice_pages
        for flow in (flows.FLOW_CANARY, flows.FLOW_TARGETS):
            with self.subTest(flow=flow):
                config = self.captured(flow)
                camera = config.companion.config
                self.assertIn(confirmation.camera_bounds(camera.limits, (camera.camera,)), config.bounds)
                first, last = notice_pages(config)
                self.assertIn(display_window.SHOWN_BELOW, config.notices[0])
                self.assertEqual(first, config.notices[0] + "\n\n" + config.bounds_prefix + config.bounds)
                self.assertTrue(last.endswith("\n\n" + config.bounds_prefix + config.bounds))
                self.assertEqual(config.notices[0], confirmation.window_notice(contract.EXPORT_NOTICE, last=False))

    def test_both_flows_give_the_window_its_pages_its_companion_and_a_display_worker_without_the_camera(self):
        for flow, page, tail in ((flows.FLOW_CANARY, PICTURE_PAGE, PICTURE_TAIL),
                                 (flows.FLOW_TARGETS, TARGETS_PAGE, TARGETS_TAIL)):
            with self.subTest(flow=flow):
                config = self.captured(flow)
                self.assertEqual(config.notices[0], confirmation.window_notice(contract.EXPORT_NOTICE, last=False))
                shown = config.notices[1] + "\n\n" + " ".join(flows.PLANS[flow]) + "\n\n" + config.bounds_prefix + \
                    config.bounds
                self.assertEqual(shown, " ".join(page) + tail)  # The whole last page, sentence for sentence.
                camera = config.companion.config
                self.assertEqual((Path(camera.helper).resolve(), Path(camera.presence_watcher).resolve()),
                                 (self.helper.resolve(), self.watcher.resolve()))
                self.assertEqual(camera.limits, {"fps": 5, "max_seconds": 30, "max_frames": 150})
                self.assertEqual((camera.script, camera.target, camera.rotation, camera.validation),
                                 (flows.PAIRED[flow][1], flows.PAIRED[flow][2], 90, False))
                # Items 8 and E: the manifest's own digests of the two files travel in the spec.
                from sightcircuit.runtime import manifest, scope
                pins = scope.read_manifest(self.path)["pins"]
                spec = camera.spec()
                self.assertEqual((spec["helper_sha256"], spec["presence_watcher_sha256"]),
                                 (pins[manifest.CAMERA_HELPER], pins[manifest.PRESENCE_WATCHER]))
                argv = config.spec["argv"]
                self.assertFalse(set(argv) & {"--allow-camera-input", *camera_hud.CAMERA_HALF_OPTIONS})
                self.assertNotIn("0.07,0.33,0.93,0.97", argv)

    def test_a_helper_changed_before_the_window_opens_is_held_to_the_manifests_digest_not_its_own(self):
        # Item E: with the manifest's digest, a file changed before the window and swapped back for the display's
        # check at Start, then changed again, cannot pass the camera half's launch: the spec never holds its digest.
        from sightcircuit.runtime import manifest, scope
        pinned = scope.read_manifest(self.path)["pins"][manifest.CAMERA_HELPER]
        arguments = self.arguments(flows.FLOW_TARGETS)  # Staged first, while the checkout verifies.
        original = self.helper.read_bytes()
        self.helper.write_bytes(original + b"\n# changed\n")
        self.addCleanup(self.helper.write_bytes, original)
        spec = self.captured(flows.FLOW_TARGETS, arguments).companion.config.spec()
        self.assertEqual(spec["helper_sha256"], pinned)
        self.assertNotEqual(spec["helper_sha256"], hashlib.sha256(self.helper.read_bytes()).hexdigest())

    def test_a_manifest_other_than_the_records_cannot_set_the_camera_halfs_pins(self):
        # The second check's item 1: M' with the helper pin set to a changed helper's digest, written before main,
        # is refused before any window or camera process: its bytes are not the manifest the record binds.
        from unittest import mock
        arguments = self.arguments(flows.FLOW_TARGETS)  # The record is staged against the real manifest M.
        data = json.loads(self.path.read_text())
        from sightcircuit.runtime import manifest
        data[manifest.CAMERA_GROUP][manifest.CAMERA_HELPER] = "f" * 64
        original = self.path.read_bytes()
        self.path.write_text(json.dumps(data))
        self.addCleanup(self.path.write_bytes, original)
        with mock.patch.object(display_window, "run_window", side_effect=AssertionError("window")), \
                mock.patch.object(camera_hud.guided_run, "Worker", side_effect=AssertionError("camera")):
            code, printed, shown = hud_tests.run_main(arguments)
        self.assertEqual((code, printed), (2, None))
        self.assertIn("scope_manifest_digest_mismatch", shown)

    def test_a_signal_between_the_runs_end_and_its_report_line_neither_suspends_nor_ends_the_worker(self):
        # J1: the do-nothing handler that ``camera_guide.main`` installs for the worker's own process, pinned
        # deterministically. The real worker is launched as the window launches it, but through a test wrapper that
        # calls ``camera_guide.main`` with stdout wrapped so that, just before the report line is written (after the run
        # and its ``finally``), the worker sends itself the signal and waits for it to be taken. With the handler the
        # report arrives, the run's own ``recognized``, and the worker exits by itself, never stopped; without it
        # Ctrl-Z stops it and a hang-up ends it before the report.
        import queue
        import signal
        import time
        wrapper = self.out / "gap-worker.py"
        wrapper.write_text(GAP_WORKER.format(root=str(Path(__file__).resolve().parents[1])))
        spec = dict(self.captured(flows.FLOW_CANARY).companion.config.spec(),
                    limits={"fps": 5, "max_seconds": 2, "max_frames": 10})
        for number in (signal.SIGTSTP, signal.SIGHUP):
            with self.subTest(signal=number):
                events = queue.Queue()
                worker = guided_run.Worker(spec, events.put, env={"TEST_GAP_SIGNAL": str(int(number))},
                                           command=[sys.executable, str(wrapper), guided_run.WORKER_FLAG])
                worker.start()
                try:
                    report, states, deadline = None, [], time.monotonic() + 60
                    while report is None and time.monotonic() < deadline and worker.process.poll() is None:
                        try:
                            status = Path(f"/proc/{worker.process.pid}/status").read_text()
                            states.append(next(line.split()[1] for line in status.splitlines()
                                               if line.startswith("State:")))
                        except (OSError, StopIteration):
                            pass
                        try:
                            kind, value = events.get(timeout=0.02)
                        except queue.Empty:
                            continue
                        if kind == "report":
                            report = value
                    self.assertIsNotNone(report, "no report: the worker was stopped or ended by the signal")
                    self.assertEqual(report["status"], "recognized", report.get("reason"))
                    self.assertNotIn("T", states)
                    self.assertEqual(worker.process.wait(timeout=10), 0)
                finally:
                    if worker.process.poll() is None:
                        worker.process.send_signal(signal.SIGCONT)
                        worker.process.kill()
                        worker.process.wait()

    def test_a_signal_as_the_workers_report_arrives_neither_suspends_nor_ends_it(self):
        # Review of #150, H1: after its run, between the run's end and its report, and after the report, the worker's
        # own process keeps a handler that does nothing for SIGHUP and SIGTSTP (``camera_guide.main``), in every
        # thread. The real worker, launched as the window launches it, runs the stand-in for 2 s to its end; each
        # signal is sent as its report arrives: the worker is never stopped (state T) and exits by itself. Before,
        # the handlers went back to the defaults and a thread of the run took the signal: stopped, or ended.
        import os
        import queue
        import signal
        import time
        spec = dict(self.captured(flows.FLOW_CANARY).companion.config.spec(),
                    limits={"fps": 5, "max_seconds": 2, "max_frames": 10})
        for number in (signal.SIGTSTP, signal.SIGHUP):
            with self.subTest(signal=number):
                events, sent = queue.Queue(), []

                def on_event(event, sent=sent, number=number):
                    if event[0] == "report" and not sent:
                        os.kill(worker.process.pid, number)  # At once, from the reader thread, as the report lands.
                        sent.append(time.monotonic())
                    events.put(event)
                worker = guided_run.Worker(spec, on_event)
                worker.start()
                try:
                    report, deadline = None, time.monotonic() + 60
                    while report is None and time.monotonic() < deadline:
                        try:
                            kind, value = events.get(timeout=0.1)
                        except queue.Empty:
                            continue
                        if kind == "report":
                            report = value
                    self.assertIsNotNone(report)
                    self.assertEqual(report["status"], "recognized", report.get("reason"))
                    states = []
                    while worker.process.poll() is None and time.monotonic() < sent[0] + 10:
                        try:
                            status = Path(f"/proc/{worker.process.pid}/status").read_text()
                        except OSError:
                            break
                        states.append(next(line.split()[1] for line in status.splitlines() if line.startswith("State:")))
                        time.sleep(0.01)
                    self.assertNotIn("T", states)  # Never stopped.
                    self.assertEqual(worker.process.wait(timeout=10), 0)  # Ended by itself, not by the signal.
                finally:
                    if worker.process.poll() is None:
                        worker.process.send_signal(signal.SIGCONT)
                        worker.process.kill()
                        worker.process.wait()

    def test_a_signal_while_the_worker_is_still_starting_is_held_and_ends_the_run_with_its_report(self):
        # Review of #150, G3: the worker is launched as the window launches it (``guided_run.Worker``, which blocks
        # SIGHUP and SIGTSTP around the launch) and sent each signal 10 ms after ``start``, while it is still importing,
        # before its handlers exist. The blocked signal is held and delivered once its run begins: the run ends with
        # its report. Without the block it is suspended (SIGTSTP) or ended without a report (SIGHUP).
        import os
        import queue
        import signal
        import time
        spec = self.captured(flows.FLOW_CANARY).companion.config.spec()
        for number in (signal.SIGTSTP, signal.SIGHUP):
            with self.subTest(signal=number):
                events = queue.Queue()
                worker = guided_run.Worker(spec, lambda event: events.put(event))
                worker.start()
                try:
                    time.sleep(0.01)
                    os.kill(worker.process.pid, number)
                    report, deadline = None, time.monotonic() + 30
                    while report is None and time.monotonic() < deadline:
                        try:
                            kind, value = events.get(timeout=0.1)
                        except queue.Empty:
                            continue
                        if kind == "report":
                            report = value
                    self.assertIsNotNone(report, "no report: the worker was suspended or ended without one")
                    self.assertEqual((report["status"], report["reason"], report["signal"], report["cleanup_ok"]),
                                     ("cancelled", "signal", int(number), True))
                    self.assertEqual(worker.process.wait(timeout=10), 0)
                finally:
                    if worker.process.poll() is None:
                        worker.process.kill()
                        worker.process.wait()

    def test_the_camera_worker_ends_with_its_report_on_ctrl_z_or_a_hang_up_while_its_watch_arms(self):
        # Review of #150, F3: outside the export (while the presence watch arms, before any helper) nothing else takes
        # SIGTSTP or SIGHUP for the worker. Held there deterministically (a watcher that never says ready, for
        # presence.READY_WAIT_SECONDS), the real worker, launched as the window launches it, is sent each signal once
        # its watcher is up. Without the change it is suspended (SIGTSTP) or ended without a report (SIGHUP).
        import os
        import queue
        import signal
        import time
        from unittest import mock
        spec = self.captured(flows.FLOW_CANARY).companion.config.spec()
        for number in (signal.SIGTSTP, signal.SIGHUP):
            with self.subTest(signal=number):
                pid_file = self.out / f"watcher-{int(number)}.pid"
                events = queue.Queue()
                with mock.patch.dict(os.environ, {"FAKE_PRESENCE_SCENARIO": "noready",
                                                  "FAKE_PRESENCE_PID_FILE": str(pid_file)}):
                    worker = guided_run.Worker(spec, lambda event: events.put(event))
                    worker.start()
                try:
                    deadline = time.monotonic() + 20
                    while not pid_file.exists() and time.monotonic() < deadline:
                        time.sleep(0.02)
                    self.assertTrue(pid_file.exists(), "the watcher never started")
                    time.sleep(0.2)  # Its first line is awaited: the worker is inside the arming wait.
                    os.kill(worker.process.pid, number)
                    report = None
                    deadline = time.monotonic() + 10
                    while report is None and time.monotonic() < deadline:
                        try:
                            kind, value = events.get(timeout=0.1)
                        except queue.Empty:
                            continue
                        if kind == "report":
                            report = value
                    self.assertIsNotNone(report, "no report: the worker was suspended or ended without one")
                    self.assertEqual((report["status"], report["reason"], report["signal"], report["cleanup_ok"]),
                                     ("cancelled", "signal", int(number), True))
                    self.assertEqual(worker.process.wait(timeout=10), 0)
                    with self.assertRaises(ProcessLookupError):  # The watcher went with the run.
                        os.kill(int(pid_file.read_text()), 0)
                finally:
                    if worker.process.poll() is None:
                        worker.process.kill()
                        worker.process.wait()

    def test_no_window_without_the_helpers_lock_directory_or_the_pinned_watcher(self):
        import os
        from unittest import mock
        for flow in flows.PAIRED_FLOWS:
            with self.subTest(flow=flow), mock.patch.dict(os.environ), \
                    mock.patch.object(display_window, "run_window", side_effect=AssertionError("window")):
                os.environ.pop("XDG_RUNTIME_DIR")
                code, printed, shown = hud_tests.run_main(self.arguments(flow))
                self.assertEqual((code, printed), (2, None))
                self.assertIn("helper_runtime_dir_missing", shown)
        arguments = self.arguments(flows.FLOW_TARGETS)
        self.watcher.unlink()
        with mock.patch.object(display_window, "run_window", side_effect=AssertionError("window")):
            code, printed, shown = hud_tests.run_main(arguments)
        self.assertEqual((code, printed), (2, None))
        self.assertIn("the camera half:", shown)

    def test_a_detector_that_cannot_load_refuses_before_the_window(self):
        from unittest import mock
        with mock.patch.object(camera_hud, "create_detector", side_effect=RuntimeError("no model")), \
                mock.patch.object(display_window, "run_window", side_effect=AssertionError("window")):
            code, printed, shown = hud_tests.run_main(self.arguments(flows.FLOW_CANARY))
        self.assertEqual((code, printed), (2, None))
        self.assertIn("detector_unavailable", shown)


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS)
class OldWatcherBeforeTheWindowTests(hud_tests.DeviceModeCase):
    """Review of item L32, A1: a presence watcher built before its range was raised (1..120) cannot arm the watch of
    a LIVE run over 100 s. By window that is found before the window opens, a usage error with the record unspent,
    as a stale helper is; at the terminal, which has no such check, the record is spent and the run ends by name."""

    def live_arguments(self, record, seconds, step="LIVE"):
        return ["--camera", "--allow-camera-input", "--allow-hud-output", "--scope-record", str(record), "--manifest",
                str(self.path), "--step", step, "--seconds", str(seconds), "--fps", "5", "--layout", PANEL.layout_id,
                "--region", L_D_REGION, "--rotation", "90", "--alignment", L_D_ALIGNMENT,
                "--window", "--report", str(self.out / f"live-{self.records}.json")]

    def record(self, step="LIVE", **options):
        return self.staged(step, **{"hud_config": PANEL, **L_D_VIEW, **options})[0]

    def ledger_state(self):
        from sightcircuit.runtime import scope
        ledger = Path(scope.ROOT) / scope.LEDGER
        return sorted(entry.name for entry in ledger.iterdir()) if ledger.is_dir() else []

    def run_window_main(self, arguments, watcher_range=None):
        from unittest import mock
        opened, log = [], self.out / f"describes-{self.records}.log"
        env = {"FAKE_PRESENCE_DESCRIBE_LOG": str(log)}
        if watcher_range is not None:
            env["FAKE_PRESENCE_MAX_SECONDS"] = str(watcher_range)
        before = self.ledger_state()
        # Step LIVE opens the app's window (item L33), the others the test procedures'.
        with mock.patch.dict(os.environ, env), \
                mock.patch.object(app_window, "run_app", side_effect=lambda config, _following: opened.append(config) or
                                  config.after({"command": {"exit_code": 1}})), \
                mock.patch.object(display_window, "run_window",
                                  side_effect=lambda config, **_: opened.append(config) or {"command": {"exit_code": 1}}):
            code, printed, shown = hud_tests.run_main(arguments)
        self.assertEqual(self.ledger_state(), before)  # Nothing is spent before the window, whatever the watcher.
        return code, shown, len(opened), log.read_text().splitlines() if log.exists() else []

    def test_a_watcher_of_range_120_is_refused_before_a_live_window_of_ten_minutes_with_the_record_unspent(self):
        code, shown, opened, described = self.run_window_main(self.live_arguments(self.record(max_seconds=600), 600),
                                                              watcher_range=120)
        self.assertEqual((code, opened, described), (2, 0, ["--describe"]))
        self.assertIn("the camera run: presence_watcher_range_too_short", shown)
        self.assertIn("--describe states 1 to 120 seconds; this run's watch is 620 seconds", shown)
        self.assertIn("rebuild the presence watcher from this checkout before its next use", shown)
        # The same record then serves the run once the watcher is the rebuilt one: the window opens.
        code, shown, opened, described = self.run_window_main(self.live_arguments(self.record(max_seconds=600), 600))
        self.assertEqual((opened, described), (1, ["--describe"]), shown)

    def test_the_old_watcher_still_serves_every_run_whose_watch_it_can_hold(self):
        # 100 s and its 20 s margin are the old watcher's 120: L-D5, L-D4 and a LIVE run of 100 s open their windows.
        for step, seconds, options in (("LIVE", 100, {"max_seconds": 100}), ("L-D5", 100, {}), ("L-D4", 40, {})):
            with self.subTest(step=step):
                arguments = self.live_arguments(self.record(step, **options), seconds, step)
                if step != "LIVE":
                    arguments += ["--target-label", "bottle"]
                code, shown, opened, described = self.run_window_main(arguments, watcher_range=120)
                self.assertEqual((opened, described), (1, ["--describe"]), shown)
        # One second more than it can hold is refused.
        code, shown, opened, _ = self.run_window_main(self.live_arguments(self.record(max_seconds=101), 101),
                                                      watcher_range=120)
        self.assertEqual((code, opened), (2, 0))
        self.assertIn("this run's watch is 121 seconds", shown)

    def test_a_watcher_that_is_not_the_pin_or_states_no_range_is_refused_and_one_that_is_not_the_pin_never_run(self):
        import contextlib
        import hashlib
        import io
        from unittest import mock
        parser, log = camera_hud.build_parser(), self.out / "describes.log"
        good = hashlib.sha256(self.watcher.read_bytes()).hexdigest()
        with mock.patch.dict(os.environ, {"FAKE_PRESENCE_DESCRIBE_LOG": str(log)}):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as raised:
                camera_hud.pinned_watcher_preflight(parser, self.watcher, "f" * 64, 600, "the camera run")
            self.assertEqual((raised.exception.code, log.exists()), (2, False))  # Not executed.
            self.assertIn("the camera run: presence_watcher_digest_mismatch", err.getvalue())
            self.assertIsNone(camera_hud.pinned_watcher_preflight(parser, self.watcher, good, 1800, "the camera run"))
            self.assertEqual(log.read_text().splitlines(), ["--describe"])
        silent = self.out / "silent-watcher"
        silent.write_text("#!/bin/sh\nexit 0\n")
        silent.chmod(0o755)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            camera_hud.pinned_watcher_preflight(parser, silent, hashlib.sha256(silent.read_bytes()).hexdigest(), 20,
                                                "the camera run")
        self.assertIn("presence_watcher_range_too_short (--describe states no seconds range", err.getvalue())

    def test_at_the_terminal_the_old_watcher_is_found_only_after_the_record_is_spent(self):
        # What the window's check prevents, pinned as it is on the path that has no such check: the watch of a
        # 600-second run cannot be armed, nothing is launched, and the ledger has the run's entry.
        from unittest import mock
        path, record = self.staged("LIVE", max_seconds=600)
        limits = {"fps": 5, "max_seconds": 600, "max_frames": 3000}
        with mock.patch.dict(os.environ, {"FAKE_PRESENCE_MAX_SECONDS": "120"}):
            report = camera_hud.run_camera(limits, run_scope=self.camera_scope(path, seconds=600, step="LIVE"),
                                           detector_factory=camera_hud.ValidationDetector, confirmed=True)
        self.assertEqual((report["status"], report["reason"], report["bridge"]["started"],
                          report["frames"]["sent"], report["scope_record"]["consumed"]),
                         ("error", "presence_watch_not_armed", False, 0, True))
        self.assertEqual(self.ledger_state(), [f"{record['run_id']}.json"])


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS)
class StaleHelperBeforeTheWindowTests(hud_tests.DeviceModeCase):
    """L12's third review, item 2(b): a stale helper is refused before the window opens, the record unspent. The
    fixture's pinned helper is a stand-in whose --describe states another contract digest; the manifest pins it."""

    def install_binaries(self):
        super().install_binaries()
        from tests import fake_camera_export
        self.helper.write_text(fake_camera_export.SHEBANG_INSTALL_DIGEST.format(
            python=sys.executable, root=str(Path(__file__).resolve().parents[1]), digest="e" * 64))
        self.helper.chmod(0o755)

    def refused(self, arguments, record):
        from unittest import mock
        from sightcircuit.runtime import scope
        ledger = Path(scope.ROOT) / scope.LEDGER
        before = sorted(ledger.iterdir()) if ledger.exists() else []
        with mock.patch.object(display_window, "run_window", side_effect=AssertionError("window")):
            code, printed, shown = hud_tests.run_main(arguments)
        self.assertEqual((code, printed), (2, None))
        self.assertEqual(sorted(ledger.iterdir()) if ledger.exists() else [], before)  # The record is unspent.
        return shown

    def test_the_paired_flows_and_the_camera_window_refuse_another_contract_digest_before_the_window(self):
        record, _ = self.staged("B4", hud_config=PANEL)
        shown = self.refused(["--synthetic-targets", "--allow-hud-output", "--scope-record", str(record), "--manifest",
                              str(self.path), "--seconds", "110", "--dwell-seconds", "4", "--stop-seconds", "3",
                              "--window", "--report", str(self.out / "b4.json"), "--allow-camera-input",
                              "--camera-report", str(self.out / "b4-camera.json")], record)
        self.assertIn("the camera half: contract_digest_mismatch", shown)
        region, alignment = "0.07,0.33,0.93,0.97", "1.093121,0.874402,0.01231,-0.031077,0"
        record, _ = self.staged("L-D4", hud_config=PANEL, region=list(regions.parse_region(region)), rotation=90,
                                alignment={"scale_x": 1.093121, "scale_y": 0.874402, "offset_x": 0.01231,
                                           "offset_y": -0.031077, "turn": 0})
        shown = self.refused(["--camera", "--allow-camera-input", "--allow-hud-output", "--scope-record", str(record),
                              "--manifest", str(self.path), "--step", "L-D4", "--seconds", "40", "--fps", "5",
                              "--layout", PANEL.layout_id, "--region", region, "--rotation", "90",
                              "--alignment", alignment, "--target-label", "bottle", "--window",
                              "--report", str(self.out / "l-d4.json")], record)
        self.assertIn("the camera run: contract_digest_mismatch", shown)

    def test_a_helper_that_is_not_the_pinned_one_is_never_run_before_the_window(self):
        # Review of #150, F1: a helper changed after the manifest leaves the checkout unverified, so the record would
        # not be granted: nothing is launched before the window (it opens, as on main, and Start refuses by name),
        # and the changed file is executed in no mode.
        from unittest import mock
        record, _ = self.staged("L-D2", hud_config=PANEL)
        log = self.out / "ran.log"
        self.helper.write_text(f"#!/bin/sh\necho \"$*\" >> {log}\nexit 3\n")  # Changed after the manifest.
        opened = []
        with mock.patch.object(display_window, "run_window",
                               side_effect=lambda config, **_: opened.append(config) or {"command": {"exit_code": 1}}):
            hud_tests.run_main(["--synthetic-picture", "--allow-hud-output", "--scope-record", str(record), "--manifest",
                                str(self.path), "--seconds", "130", "--window", "--report", str(self.out / "l-d2.json"),
                                "--allow-camera-input", "--camera-report", str(self.out / "l-d2-camera.json")])
        self.assertEqual(len(opened), 1)
        self.assertFalse(log.exists())  # Not executed in any mode.


# J1: the real worker, entered through ``camera_guide.main``, with its stdout wrapped so that the signal named in
# TEST_GAP_SIGNAL is sent to itself, and taken, just before its report line is written.
GAP_WORKER = """import os, sys, time
sys.path.insert(0, {root!r})
from sightcircuit.commands import camera_guide
NUMBER = int(os.environ["TEST_GAP_SIGNAL"])


class Output:
    def __init__(self, inner):
        self.inner, self.sent = inner, False

    def write(self, text):
        if not self.sent and '"event": "report"' in text:
            self.sent = True
            os.kill(os.getpid(), NUMBER)
            time.sleep(0.2)  # Taken by its handler, or acted on by default, before the line is written.
        return self.inner.write(text)

    def flush(self):
        return self.inner.flush()


sys.stdout = Output(sys.stdout)
sys.exit(camera_guide.main(sys.argv[1:]))
"""

LOGGING_HELPER = ("#!{python}\nimport sys\nwith open({log!r}, 'a') as log:\n    log.write(' '.join(sys.argv[1:]) + '\\n')\n"
                  "sys.path.insert(0, {root!r})\nfrom tests.fake_camera_export import main\nsys.exit(main())\n")
L_D_REGION, L_D_ALIGNMENT = "0.07,0.33,0.93,0.97", "1.093121,0.874402,0.01231,-0.031077,0"
L_D_VIEW = dict(region=list(regions.parse_region(L_D_REGION)), rotation=90,
                alignment={"scale_x": 1.093121, "scale_y": 0.874402, "offset_x": 0.01231, "offset_y": -0.031077,
                           "turn": 0})


class CameraWindowArguments:
    """The four camera windows' command lines, each under a record given by path (``self`` is a DeviceModeCase)."""

    def window_arguments(self, flow, record, report=None):
        report = self.out / f"{flow}-{self.records}.json" if report is None else report
        if flow in (flows.FLOW_CANARY, flows.FLOW_TARGETS):
            extra = ["--synthetic-picture", "--seconds", "130"] if flow == flows.FLOW_CANARY else [
                "--synthetic-targets", "--seconds", "110", "--dwell-seconds", "4", "--stop-seconds", "3"]
            return [*extra, "--allow-hud-output", "--scope-record", str(record), "--manifest", str(self.path),
                    "--window", "--report", str(report), "--allow-camera-input", "--camera-report",
                    str(report.with_name(report.stem + "-camera.json"))]
        step, seconds = ("L-D4", "40") if flow == flows.FLOW_L_D4 else ("L-D5", "100")
        return ["--camera", "--allow-camera-input", "--allow-hud-output", "--scope-record", str(record), "--manifest",
                str(self.path), "--step", step, "--seconds", seconds, "--fps", "5", "--layout", PANEL.layout_id,
                "--region", L_D_REGION, "--rotation", "90", "--alignment", L_D_ALIGNMENT, "--target-label", "bottle",
                "--window", "--report", str(report)]

    def good_record(self, flow, **options):
        step = {flows.FLOW_CANARY: "L-D2", flows.FLOW_TARGETS: "B4", flows.FLOW_L_D4: "L-D4",
                flows.FLOW_L_D5: "L-D5"}[flow]
        view = L_D_VIEW if flow in (flows.FLOW_L_D4, flows.FLOW_L_D5) else {}
        return self.staged(step, **{"hud_config": PANEL, **view, **options})[0]


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS)
class PreWindowCheckOnlyForAGoodRecordTests(CameraWindowArguments, hud_tests.DeviceModeCase):
    """Review of #150, F1: the pinned helper's --describe runs before the window only when the record would be granted
    now (``RunScope.check``, which consumes and writes nothing), and as the last thing before the window. With any
    other record, or none, nothing is launched before the window, as on main; plain usage errors launch nothing."""
    FLOWS = (flows.FLOW_CANARY, flows.FLOW_TARGETS, flows.FLOW_L_D4, flows.FLOW_L_D5)

    def install_binaries(self):
        super().install_binaries()
        self.helper_log = self.out / "helper-invocations.log"
        self.helper.write_text(LOGGING_HELPER.format(python=sys.executable, log=str(self.helper_log),
                                                     root=str(Path(__file__).resolve().parents[1])))
        self.helper.chmod(0o755)

    def invocations(self):
        return self.helper_log.read_text().splitlines() if self.helper_log.exists() else []

    def run_window_main(self, arguments, *, now=None):
        from unittest import mock
        from sightcircuit.runtime import scope
        opened = []

        def window(config, **_options):
            opened.append(config)
            return {"command": {"exit_code": 1}}
        before = self.ledger_state()
        clock = mock.patch.object(scope.time, "time", return_value=now) if now is not None else mock.patch.dict({})
        with clock, mock.patch.object(display_window, "run_window", side_effect=window):
            code, printed, shown = hud_tests.run_main(arguments)
        self.assertEqual(self.ledger_state(), before)  # Nothing spent or created here.
        return code, shown, opened

    def ledger_state(self):
        from sightcircuit.runtime import scope
        ledger = Path(scope.ROOT) / scope.LEDGER
        if ledger.is_dir():
            return {entry.name: entry.read_bytes() for entry in ledger.iterdir()}
        return ledger.read_bytes() if ledger.exists() else None

    def test_a_record_that_would_be_granted_has_the_helper_described_once_before_the_window(self):
        for flow in self.FLOWS:
            with self.subTest(flow=flow):
                self.helper_log.unlink(missing_ok=True)
                code, shown, opened = self.run_window_main(self.window_arguments(flow, self.good_record(flow)))
                self.assertEqual((len(opened), self.invocations()), (1, ["--describe"]), shown)

    def test_a_record_that_would_not_be_granted_or_none_launches_nothing_before_the_window(self):
        # Review of #150, F1 and G4: each case with its own report path, so that every case reaches the record. Where
        # main opens the window (Start then refuses by name) it opens once here too; where main refuses before the
        # window (the paired flows read the record and the manifest's pins first) the same exit 2 names the cause.
        # In every case the pinned helper never runs, and the record and the ledger are as they were.
        import shutil
        import time
        from sightcircuit.hud.contract import HUD_CONFIG
        from sightcircuit.runtime import scope
        ledger = Path(scope.ROOT) / scope.LEDGER
        other_manifest = self.out / "another-manifest.json"
        other_manifest.write_bytes(self.path.read_bytes() + b"\n")
        paired = (flows.FLOW_CANARY, flows.FLOW_TARGETS)

        def spent(flow):
            record = self.good_record(flow)
            ledger.mkdir(parents=True, exist_ok=True)
            (ledger / f"{json.loads(record.read_text())['run_id']}.json").write_text("{}")
            return record, None, lambda: shutil.rmtree(ledger)

        def ledger_file(flow):
            ledger.parent.mkdir(parents=True, exist_ok=True)
            ledger.write_text("not a directory\n")
            return self.good_record(flow), None, ledger.unlink

        def garbled(flow):
            record = self.out / f"garbled-{flow}.json"
            record.write_text("{")
            return record, None, lambda: None
        number = 0
        for flow in self.FLOWS:
            other_step = "L-D3" if flow != flows.FLOW_L_D4 else "L-D5"
            layout_step = {flows.FLOW_L_D4: "L-D4", flows.FLOW_L_D5: "L-D5"}.get(flow, "L-D4")
            cases = {
                "expired": lambda flow=flow: (self.good_record(flow), time.time() + 3 * 3600, lambda: None),
                "another step": lambda flow=flow, step=other_step: (self.staged(step, hud_config=PANEL, **(
                    L_D_VIEW if step == "L-D5" else {}))[0], None, lambda: None),
                "another layout": lambda step=layout_step: (self.staged(step, hud_config=HUD_CONFIG)[0], None,
                                                            lambda: None),
                "spent": lambda flow=flow: spent(flow),
                "ledger path a file": lambda flow=flow: ledger_file(flow),
                "missing": lambda: (self.out / "no-such-record.json", None, lambda: None),
                "garbled": lambda flow=flow: garbled(flow),
                "manifest not the record's": lambda flow=flow: (self.good_record(flow), None, lambda: None),
            }
            for name, make in cases.items():
                with self.subTest(flow=flow, record=name):
                    number += 1
                    self.helper_log.unlink(missing_ok=True)
                    record, now, undo = make()
                    record_bytes = record.read_bytes() if record.exists() else None
                    arguments = self.window_arguments(flow, record, report=self.out / f"case-{number}.json")
                    if name == "manifest not the record's":
                        arguments[arguments.index("--manifest") + 1] = str(other_manifest)
                    try:
                        code, shown, opened = self.run_window_main(arguments, now=now)
                    finally:
                        undo()
                    refused_first = {"missing": "scope_record_missing", "garbled": "scope_record_invalid",
                                     "manifest not the record's": "scope_manifest_digest_mismatch"}
                    if flow in paired and name in refused_first:  # As on main: the pins are read before the window.
                        self.assertEqual((code, len(opened)), (2, 0), shown[-300:])
                        self.assertIn(f"the camera half: {refused_first[name]}", shown)
                    else:
                        self.assertEqual((code, len(opened)), (1, 1), shown[-300:])  # The window opened, once.
                    self.assertEqual(self.invocations(), [])  # The pinned helper never ran.
                    self.assertEqual(record.read_bytes() if record.exists() else None, record_bytes)
        # A checkout that moved after staging (the revision differs), for every window, staged before the move.
        records = {flow: self.good_record(flow) for flow in self.FLOWS}
        (self.root / "README.md").write_text("Another commit\n")
        self.git("commit", "-q", "-am", "the checkout moved after staging")
        for flow, record in records.items():
            with self.subTest(flow=flow, record="a moved checkout"):
                number += 1
                self.helper_log.unlink(missing_ok=True)
                code, shown, opened = self.run_window_main(self.window_arguments(flow, record,
                                                                                 report=self.out / f"case-{number}.json"))
                self.assertEqual((code, len(opened), self.invocations()), (1, 1, []), shown[-300:])

    def test_a_helper_whose_digest_is_not_the_pin_is_refused_and_never_run(self):
        # Review of #150, G8: the pre-window check compares the file's digest with the pin before it executes
        # anything, so a helper that is not the pinned one is never run, whatever the record says.
        import contextlib
        import hashlib
        import io
        parser = camera_hud.build_parser()
        good = hashlib.sha256(self.helper.read_bytes()).hexdigest()
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as raised:
            camera_hud.pinned_helper_preflight(parser, self.helper, "f" * 64, "the camera run")
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("the camera run: helper_digest_mismatch", err.getvalue())
        self.assertEqual(self.invocations(), [])  # Not executed.
        self.assertIsNone(camera_hud.pinned_helper_preflight(parser, self.helper, good, "the camera run"))
        self.assertEqual(self.invocations(), ["--describe"])  # The pinned one: described, once.

    def test_usage_errors_launch_nothing(self):
        existing = self.out / "existing.json"
        existing.write_text("{}")
        for flow in (flows.FLOW_CANARY, flows.FLOW_TARGETS):
            record = self.good_record(flow)
            arguments = self.window_arguments(flow, record)
            report_at = arguments.index("--report") + 1
            cases = {"--report naming an existing file": [*arguments[:report_at], str(existing),
                                                          *arguments[report_at + 1:]],
                     "--threshold 7": [*arguments, "--threshold", "7"],
                     "--window without --report": arguments[:report_at - 1] + arguments[report_at + 1:]}
            for name, line in cases.items():
                with self.subTest(flow=flow, case=name):
                    self.helper_log.unlink(missing_ok=True)
                    code, shown, opened = self.run_window_main(line)
                    self.assertEqual((code, opened, self.invocations()), (2, [], []), shown[-300:])


HANGING_HELPER = "#!{python}\nimport sys, time\nif sys.argv[1:] == ['--describe']:\n    time.sleep(60)\nsys.exit(3)\n"


@unittest.skipUnless(QT and hud_tests.RUNNABLE, hud_tests.NEEDS)
class PreWindowCheckSignalTests(CameraWindowArguments, hud_tests.DeviceModeCase):
    """Review of #150, F8: a signal while the pre-window --describe runs ends its group and the command, cancelled
    with 128 + the signal, nothing left running, no window, nothing spent."""

    def install_binaries(self):
        super().install_binaries()
        self.helper.write_text(HANGING_HELPER.format(python=sys.executable))
        self.helper.chmod(0o755)

    def test_each_signal_while_the_describe_hangs_cancels_and_leaves_nothing(self):
        import os
        import signal
        import subprocess
        import threading
        import time
        from unittest import mock
        from sightcircuit.runtime import scope
        for number in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT, signal.SIGTSTP):
            for flow in (flows.FLOW_CANARY, flows.FLOW_L_D4):
                with self.subTest(signal=number, flow=flow):
                    arguments = self.window_arguments(flow, self.good_record(flow))
                    ledger = Path(scope.ROOT) / scope.LEDGER
                    before = sorted(ledger.iterdir()) if ledger.exists() else []

                    def send():
                        deadline = time.monotonic() + 20
                        while time.monotonic() < deadline:
                            found = subprocess.run(["pgrep", "-f", str(self.helper)], capture_output=True, text=True)
                            if found.stdout.split():
                                time.sleep(0.2)
                                os.kill(os.getpid(), number)
                                return
                            time.sleep(0.02)
                    sender = threading.Thread(target=send)
                    previous = signal.getsignal(number)
                    started = time.monotonic()
                    sender.start()
                    try:
                        with mock.patch.object(display_window, "run_window", side_effect=AssertionError("window")):
                            code, printed, shown = hud_tests.run_main(arguments)
                    finally:
                        sender.join()
                    self.assertEqual(signal.getsignal(number), previous)  # The handlers are given back.
                    self.assertLess(time.monotonic() - started, 15)  # Not the describe's own bound.
                    self.assertEqual((code, printed["status"], printed["reason"], printed["command"]["exit_code"]),
                                     (128 + number, "cancelled", "signal", 128 + number), shown[-300:])
                    left = subprocess.run(["pgrep", "-f", str(self.helper)], capture_output=True, text=True)
                    self.assertEqual(left.stdout.split(), [])
                    self.assertEqual(sorted(ledger.iterdir()) if ledger.exists() else [], before)


class DigestTests(unittest.TestCase):
    """Item 8: the digests reach ``recognize`` through ``camera_guide``'s worker, which refuses a malformed one."""

    def test_the_worker_hands_both_digests_to_the_run(self):
        from tests import test_camera_guide as guide_tests
        from sightcircuit.commands import camera_recognize
        seen = {}

        def recognize(helper, limits, cameras, **options):
            seen.update(options)
            return camera_recognize.new_report("recognize")
        digests = {"helper_sha256": "a" * 64, "presence_watcher_sha256": "b" * 64}
        code, records = guide_tests.WorkerMainTests.run_worker(None, recognize, spec=digests)
        self.assertEqual((code, seen["helper_sha256"], seen["watcher_sha256"]), (0, "a" * 64, "b" * 64))
        code, records = guide_tests.WorkerMainTests.run_worker(
            None, lambda *a, **k: self.fail("ran"), spec={"helper_sha256": "A" * 64})
        self.assertEqual((code, records[-1]["report"]["reason"]), (1, "guide_worker_arguments_invalid"))
        # camera_guide's own window sends no digest: its spec is what it was.
        plain = guided_run.Config("removal", "/h", Path("/r.json"), guided_run.run_limits("removal")).spec()
        self.assertFalse({"helper_sha256", "presence_watcher_sha256"} & set(plain))

    @unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
    def test_a_helper_or_watcher_changed_since_its_digest_is_refused_before_any_frame(self):
        import os
        from sightcircuit.camera import presence_standin
        from sightcircuit.commands import camera_recognize
        limits = {"fps": 5, "max_seconds": 2, "max_frames": 5}
        with tempfile.TemporaryDirectory() as runtime, tempfile.TemporaryDirectory() as watching:
            os.chmod(runtime, 0o700)
            # Any executable will do: both digests are compared before anything is launched.
            helper = Path(watching) / "stand-in-helper"
            helper.write_text("#!/bin/sh\nexit 3\n")
            helper.chmod(0o755)
            from unittest import mock
            with mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": runtime}):
                report = camera_recognize.recognize(
                    str(helper), limits, (0,), detector_factory=lambda: part1.hud_tests.camera_hud.ValidationDetector(),
                    extra_args=guided_run.VALIDATION_HELPER_ARGS + ("export_nv12",), confirmed=True,
                    helper_sha256="0" * 64)
                self.assertEqual((report["status"], report["frames_received"]), ("error", 0))
                self.assertIn("helper_digest_mismatch", json.dumps(report))
                self.assertIs(flows.helper_launched(report), False)  # Item D: refused before any helper process.
                watcher = presence_standin.install(watching)
                report = camera_recognize.recognize(
                    str(helper), limits, (0,), detector_factory=lambda: part1.hud_tests.camera_hud.ValidationDetector(),
                    extra_args=guided_run.VALIDATION_HELPER_ARGS + ("export_nv12",), confirmed=True,
                    presence_watcher=str(watcher), watcher_sha256="0" * 64)
                self.assertEqual((report["reason"], report["frames_received"]), ("presence_watch_not_armed", 0))
                self.assertIn("watcher_not_pinned", json.dumps(report))
                self.assertIs(flows.helper_launched(report), False)
        self.assertIs(flows.helper_launched({"capture": {"supervision": {"worker_pid": 4242}}}), True)

if __name__ == "__main__":
    unittest.main()
