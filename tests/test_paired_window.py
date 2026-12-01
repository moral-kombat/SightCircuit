"""Work-order item L20, part 2: the canary (L-D2) and the alignment targets (B4) by window, two runs under one Start.

The display half is part 1's worker under its own record; the camera half is ``camera_guide``'s worker, the camera
run without display, started once the display's first update was presented. Cloud checks only: offscreen windows,
scripted workers, parsers. Nothing here reaches a device. The whole path on the validation bridge and the fake
helper is ``camera_hud --validate``'s ``window_canary`` and ``window_targets`` (``tests/test_camera_hud_command.py``).
"""
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest

from sightcircuit.camera import confirmation, contract, guided_run, marks
from sightcircuit.camera import guide as guidance
from sightcircuit.hud import display_guide as flows
from tests import test_camera_hud_command as hud_tests
from tests import test_display_window as part1

QT = part1.QT
if hud_tests.NUMPY_CV2:
    from sightcircuit.commands import camera_hud
    from sightcircuit.hud import camera_stage
if QT:
    from sightcircuit.hud import display_window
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

    def test_the_flows_their_steps_and_the_canarys_camera_script(self):
        self.assertEqual(flows.PAIRED_FLOWS, ("canary_picture", "alignment_targets"))
        self.assertEqual({flow: (flows.STEP_OF[flow], *flows.PAIRED[flow]) for flow in flows.PAIRED_FLOWS},
                         {"canary_picture": ("L-D2", "--synthetic-picture", "canary", "horse"),
                          "alignment_targets": ("B4", "--synthetic-targets", "targets", "bottle")})
        self.assertEqual(flows.WINDOW_SCHEMA_VERSION, 3)
        self.assertEqual(flows.WINDOW_KEYS[-2:], ("paired", "watch"))
        # The canary's camera side: the panel alone (no print in view), then the print held, inside a 30 s run whose
        # reader is ready within 4 s; its marks are the vocabulary's.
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

    def test_the_canarys_counts_split_the_frames_at_the_print_inside_the_pictures_time(self):
        display = {"picture": {"first_presented_ns": 100, "last_presented_ns": 1000}}

        def frame(at, *labels):
            return {"observed_ns": at, "detections": [{"label": label} for label in labels]}
        camera = {"detections": [frame(50, "horse"), frame(200), frame(300, "person"), frame(600, "horse"),
                                 frame(700), frame(1200, "horse")],
                  "marks": {"recorded": [{"label": "out_of_view", "monotonic_ns": 150},
                                         {"label": "in_view", "monotonic_ns": 500}]}}
        counts = flows.canary_counts(display, camera, "horse")
        self.assertEqual({key: counts[key] for key in flows.CANARY_KEYS},
                         {"label": "horse", "basis": "host_monotonic_ns", "frames": 6, "frames_panel_only": 2,
                          "label_frames_panel_only": 0, "frames_print": 2, "label_frames_print": 1,
                          "frames_outside_picture": 2, "no_label_while_panel_only": True, "print_detected": True})
        camera["detections"][1]["detections"] = [{"label": "horse"}]  # A horse while only the panel showed it.
        self.assertFalse(flows.canary_counts(display, camera)["no_label_while_panel_only"])
        for broken in ({}, {"picture": {"first_presented_ns": None}}):
            self.assertIsNone(flows.canary_counts(broken, camera))
        self.assertIsNone(flows.canary_counts(display, {"detections": "frames"}))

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
                                    "reason": None},
                  "camera_started_ns": T0, "camera_ready_ns": T0 + 1, "ended_pair": "neither", "canary": None,
                  "alignment": summary}
        self.assertEqual(set(paired), set(flows.PAIRED_KEYS))
        self.assertEqual(set(summary), set(flows.ALIGNMENT_KEYS))
        camera_stage.check_report({"window": {"paired": paired}}, {"window": ("paired",)})
        lines = flows.paired_lines(paired, solution)
        self.assertIn(f"Alignment: {solution['staging']}", lines)
        self.assertIn("Caution: worst_case_x_over_bottle_size", lines)
        self.assertIn("For the L-D4 record: --region 0.070000,0.330000,0.930000,0.970000 --rotation 90 "
                      "--alignment 1.093121,0.874402,0.012310,-0.031077,0", lines)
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


def camera_report(status="recognized", reason=None, frames=()):
    report = guided_run.unstarted_report(guided_run.Config(script="canary", helper="h", report_path=Path("x.json"),
                                                           limits=guided_run.run_limits("canary")), "x")
    report.update(status=status, reason=reason, cleanup_ok=True, confirmation=confirmation.OPERATOR_WINDOW,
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

    def window(self, flow=flows.FLOW_CANARY):
        camera = guided_run.Config(script=flows.PAIRED[flow][1], helper="/pinned/helper",
                                   report_path=Path(self.directory.name) / "camera.json",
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
                                     clock=lambda: self.now)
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

    def started(self, flow=flows.FLOW_CANARY):
        window = self.window(flow)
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
        # The run screen shows the camera half's script and the clock: the panel alone, then the print.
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
        self.assertNotEqual(window.phase, display_window.PHASE_RUN)
        self.finish_pages(window)
        saved = self.saved_camera()
        self.assertEqual((saved["reason"], saved["cleanup_ok"]), ("guide_worker_ended_without_report", False))

    def test_cancel_before_start_saves_an_unstarted_camera_report_with_nothing_launched(self):
        self.window()
        self.press(display_window.TEXT_COLOUR_STABLE)
        self.press(display_window.TEXT_CANCEL)
        self.assertEqual((part1.FakeWorker.made, CameraWorker.made), ([], []))
        self.assertEqual(self.saved_camera()["reason"], flows.CAMERA_NOT_STARTED)
        self.assertEqual(self.finished[-1]["window"]["paired"]["ended_pair"], flows.PAIR_CAMERA_NOT_STARTED)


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
                    ([*picture[:-3], "--camera-report", camera], "belong to --window with --synthetic-picture")):
                with self.subTest(said=said):
                    code, printed, shown = hud_tests.run_main(arguments)
                    self.assertEqual((code, printed), (2, None))
                    self.assertIn(said, shown)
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


if __name__ == "__main__":
    unittest.main()
