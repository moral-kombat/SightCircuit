"""Work-order item B4: the alignment targets on the box panel, their scope step, the guide's script and the solver.

The owner's decision of 2026-11-28 ("Yes go with B"): the panel's alignment
is found by matching. ``camera_hud --synthetic-targets`` shows a plain
target at five places in turn, ``camera_guide --script targets`` records the
bottle in the camera's picture beside it, and ``camera_hud
--solve-alignment`` computes the numbers from the two reports. Nothing here
reaches a device.
"""
import json
import math
from pathlib import Path
import random
import tempfile
import unittest

from sightcircuit import gates
from sightcircuit.camera import confirmation
from sightcircuit.runtime import scope
from tests import test_camera_hud_command as hud_tests

ROOT = Path(__file__).resolve().parents[1]
RUNNABLE, NEEDS = hud_tests.RUNNABLE, hud_tests.NEEDS
if hud_tests.NUMPY_CV2:
    from sightcircuit.camera import region as regions
    from sightcircuit.commands import camera_hud
    from sightcircuit.frame import Detection
    from sightcircuit.hud import alignment_solver as solver
    from sightcircuit.hud import camera_stage, synthetic_targets
    from sightcircuit.hud.boxes import Alignment, camera_boxes, turned
    from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
SECOND = 1_000_000_000
NATIVE, SPACE = (2464, 2464), (960, 960)  # The Frame's camera image and its whole-frame box space.


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class TargetPlanTests(unittest.TestCase):
    """The targets, their size and their schedule, without a bridge."""

    def test_five_targets_in_the_decided_order_one_upright_size_on_whole_pixels(self):
        self.assertEqual(synthetic_targets.TARGETS, (("centre", (0.5, 0.5)), ("left", (0.25, 0.5)), ("right", (0.75, 0.5)),
                                                     ("up", (0.5, 0.25)), ("down", (0.5, 0.75))))
        self.assertEqual((synthetic_targets.TARGET_SIZE, synthetic_targets.DWELL_SECONDS, synthetic_targets.DWELL_LIMITS),
                         ((10, 28), 4.0, (2.0, 10.0)))
        boxes = {name: synthetic_targets.target_box(name) for name, _ in synthetic_targets.TARGETS}
        self.assertEqual(boxes["centre"], (216, 144, 296, 368))
        for name, centre in synthetic_targets.TARGETS:
            x0, y0, x1, y1 = boxes[name]
            self.assertEqual(((x0 + x1) / 2 / 512, (y0 + y1) / 2 / 512), centre)
            self.assertEqual((x1 - x0, y1 - y0), (80, 224))  # Taller than wide, the same for all.
            self.assertTrue(0 < x0 and x1 < 512 and 0 < y0 and y1 < 512)  # Every side inside the panel.
        # The geometry the size is justified by: a 7 x 22 cm bottle at 0.6 m on a 0.9 m panel at 0.75 m, and at
        # the panel's own distance, fits with room on every side.
        for distance in (0.6, 0.75):
            grow = PANEL.distance_m / distance
            width, height = 0.07 * grow / PANEL.panel_width_m, 0.22 * grow / PANEL.panel_width_m
            self.assertLess(width * 1.2, 80 / 512)
            self.assertLess(height * 1.2, 224 / 512)

    def test_the_schedule_cycles_whole_segments_with_a_stop_after_each_whole_cycle(self):
        plan, names = synthetic_targets.targets_schedule(46, 4.0, 3.0)
        self.assertEqual(names, ["centre", "left", "right", "up", "down"] * 2)
        self.assertEqual(plan, [("rows", 20)] * 5 + [("stop", 3.0)] + [("rows", 20)] * 5)
        plan, names = synthetic_targets.targets_schedule(16, 2.0, 2.0)
        self.assertEqual((names, plan), (["centre", "left", "right", "up", "down", "centre", "left"],
                                         [("rows", 10)] * 5 + [("stop", 2.0)] + [("rows", 10)] * 2))
        self.assertEqual(synthetic_targets.targets_schedule(20, 4.0, 3.0)[0], [("rows", 20)] * 5)  # No stop at the end.
        for arguments, reason in (((19, 4.0, 3.0), "synthetic_targets_need_one_cycle"),
                                  ((121, 4.0, 3.0), "synthetic_targets_seconds_out_of_range"),
                                  ((60, 1.5, 3.0), "synthetic_targets_dwell_out_of_range"),
                                  ((60, 10.5, 3.0), "synthetic_targets_dwell_out_of_range"),
                                  ((60, 4.0, 1.0), "synthetic_targets_stop_seconds_out_of_range"),
                                  ((60, True, 3.0), "synthetic_targets_dwell_out_of_range")):
            with self.subTest(arguments=arguments), self.assertRaisesRegex(ValueError, reason):
                synthetic_targets.targets_schedule(*arguments)

    def test_the_notice_is_pinned_sentence_for_sentence(self):
        sentences = [
            "camera_hud --synthetic-targets: shows one target box at a time on a transparent panel in the middle of "
            "the view in the headset, for the bounds shown below: centre, left, right, up, down, a few seconds each, "
            "then again after a pause in which the panel must go blank within about a second.",
            "The wearer holds the bottle at arm's length so that it sits inside the box, and moves it when the box "
            "moves.",
            "The boxes are drawn here and come from no camera: no camera is opened by this command and nothing is "
            "detected.",
            "Nothing is saved but the report of counts and timings, printed on this terminal and written to a file "
            "only if you named --report.",
            "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks.",
            "Typing yes starts this one run; it is not an approval and creates no scope record."]
        self.assertEqual(confirmation.SYNTHETIC_TARGETS_NOTICE, " ".join(sentences))


@unittest.skipUnless(RUNNABLE, NEEDS)
class TargetsBridgeTests(unittest.TestCase):
    """The targets through the validation bridge, end to end: nothing is displayed."""

    def test_the_cycle_the_segments_times_a_megabyte_per_update_and_the_expiry_in_the_stop(self):
        report = camera_hud.run_synthetic_rows(16, stop_seconds=2.0, validation_only=True, targets=True,
                                               dwell_seconds=2.0, mode="validate")
        camera_stage.check_report(report, camera_hud.TARGETS_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual((report["report_kind"], report["status"], report["reason"], report["complete"],
                          report["validation_only"], report["camera_opened"], report["camera_derived"],
                          report["config"]["row"], report["config"]["hud_config_id"], report["command"]["stops_requested"]),
                         ("camera_hud_synthetic_targets", "completed", "schedule", True, True, False, False,
                          "alignment_targets", PANEL.layout_id, 1))
        self.assertEqual({name: report[name] for name in gates.claims()}, hud_tests.ALL_CLOSED)
        updates, stops = report["updates"], report["stops"]
        self.assertEqual((updates["requested"], updates["submitted"], updates["acknowledged_presented"],
                          updates["replaced"], updates["acknowledged_refused"]), (70, 70, 70, 0, 0))
        # The stop after the first whole cycle: the panel went down by the bridge's own expiry, as the boxes'.
        self.assertEqual((stops["requested"], stops["reached"], stops["expired"]), (1, 1, 1))
        event, = stops["events"]
        self.assertEqual((event["last_frame_id"], event["expired"], event["deadline_after_observation_ms"]),
                         (50, True, 1000.0))
        self.assertEqual(report["frame_expired"]["count"], 1)
        # One megabyte per update: the bridge validated a panel of 512 x 512 RGBA for each.
        final = report["bridge"]["final_report"]
        self.assertEqual((final["validation_layout"]["config_id"], final["validation_layout"]["width"],
                          final["validation_layout"]["height"], final["observed_frames_received"]),
                         (PANEL.layout_id, 512, 512, 70))
        self.assertEqual(report["bridge"]["lines"].get("frame_presented"), 70)
        segments = report["segments"]
        self.assertEqual((segments["count"], segments["dwell_seconds"], segments["timebase"], segments["basis"]),
                         (7, 2.0, camera_stage.HOST_CLOCK, "bridge_presented_ns"))
        self.assertEqual([entry["target"] for entry in segments["events"]],
                         ["centre", "left", "right", "up", "down", "centre", "left"])
        previous = 0
        for entry in segments["events"]:
            self.assertEqual((entry["updates"], entry["presented"], entry["label"]), (10, 10, entry["target"]))
            box = entry["box_fraction"]
            x0, y0, x1, y1 = synthetic_targets.target_box(entry["target"])
            self.assertEqual(box, {"x0": x0 / 512, "y0": y0 / 512, "x1": x1 / 512, "y1": y1 / 512})
            # In order, each about its dwell long: ten updates at 5 Hz are 1.8 s from first to last.
            self.assertLess(previous, entry["first_presented_ns"])
            self.assertLess(entry["first_presented_ns"], entry["last_presented_ns"])
            self.assertAlmostEqual((entry["last_presented_ns"] - entry["first_presented_ns"]) / SECOND, 1.8, delta=0.3)
            previous = entry["last_presented_ns"]
        gap = segments["events"][5]["first_presented_ns"] - segments["events"][4]["last_presented_ns"]
        self.assertAlmostEqual(gap / SECOND, 2.2, delta=0.3)  # The stop between the cycles.
        # The tile the driver hands over is the panel's, a megabyte, and the target is its only box.
        from sightcircuit.observed_frames import ObservedFrameClient
        driver = synthetic_targets.SyntheticTargets(ObservedFrameClient("/nonexistent", layout=PANEL), seconds=10,
                                                    dwell_seconds=2.0)
        width, height, rgba = driver._tile(11)
        self.assertEqual((width, height, len(rgba)), (512, 512, 1_048_576))
        import numpy
        image = numpy.frombuffer(rgba, dtype=numpy.uint8).reshape(512, 512, 4)
        drawn = numpy.argwhere(image[:, :, 3] > 0)
        x0, y0, x1, y1 = synthetic_targets.target_box("left")
        self.assertGreaterEqual(drawn[:, 1].min(), x0 - PANEL.casing_px - PANEL.outline_px)
        self.assertLessEqual(drawn[:, 1].max(), x1 + PANEL.name_max_px)  # The name plate may reach right of it.
        with self.assertRaisesRegex(ValueError, "synthetic_targets_client_layout_mismatch"):
            synthetic_targets.SyntheticTargets(ObservedFrameClient("/nonexistent"), seconds=10, dwell_seconds=2.0)
        with self.assertRaisesRegex(ValueError, "synthetic_targets_stops_follow_the_cycle"):
            synthetic_targets.SyntheticTargets(ObservedFrameClient("/nonexistent", layout=PANEL), seconds=10, stops=2)


@unittest.skipUnless(RUNNABLE, NEEDS)
class TargetsScopeTests(hud_tests.DeviceModeCase):
    """The B4 record runs the targets and nothing else; an L-D3 record never runs the targets."""

    def targets_scope(self, path, step="B4", seconds=20, layout=None):
        return scope.RunScope(path, self.path, runner="camera_hud", step=step, source=scope.SYNTHETIC, seconds=seconds,
                              hud_config=PANEL if layout is None else layout)

    def test_the_b4_record_is_accepted_for_the_targets_and_refused_for_the_other_synthetic_modes_and_the_reverse(self):
        b4, b4_record = self.staged("B4", hud_config=PANEL)
        self.assertEqual((b4_record["step"], b4_record["source"], b4_record["hud_config_id"], b4_record["max_seconds"],
                          b4_record["region"], b4_record["alignment"], b4_record["presence_watch"]),
                         ("B4", "synthetic", PANEL.layout_id, 120, None, None, False))
        # Refused, each by name and before any launch, the record unspent.
        crossings = (
            ("the B4 record for the synthetic boxes", dict(boxes=True, mode="synthetic_boxes"),
             scope.RunScope(b4, self.path, runner="camera_hud", step="L-D3", source=scope.SYNTHETIC, seconds=18,
                            hud_config=PANEL), "camera_hud_synthetic_boxes"),
            ("the B4 record for the synthetic rows", {},
             scope.RunScope(b4, self.path, runner="camera_hud", step="L-D3", source=scope.SYNTHETIC, seconds=18),
             "camera_hud_synthetic_rows"),
            ("the panel's L-D3 record for the targets", dict(targets=True, dwell_seconds=2.0, mode="synthetic_targets"),
             self.targets_scope(self.staged("L-D3", hud_config=PANEL)[0]), "camera_hud_synthetic_targets"),
            ("the strip's L-D3 record for the targets", dict(targets=True, dwell_seconds=2.0, mode="synthetic_targets"),
             self.targets_scope(self.staged("L-D3")[0]), "camera_hud_synthetic_targets"),
        )
        for name, options, run_scope, kind in crossings:
            with self.subTest(case=name), self.launches() as seen:
                report = camera_hud.run_synthetic_rows(10, stops=1, stop_seconds=2.0, run_scope=run_scope,
                                                       confirmed=True, **options)
                blocks = camera_hud.TARGETS_BLOCKS if options.get("targets") else camera_hud.SYNTHETIC_BLOCKS
                self.assertEqual((report["report_kind"], report["status"], report["command"]["refusal"]),
                                 (kind, "refused", "scope_step_mismatch"))
                self.assertIn(report["reason"], ("fixed_hud_output_not_approved", "fixed_hud_layout_not_approved"))
                self.assertEqual((seen, run_scope.consumed, report["scope_record"]["consumed"],
                                  report["updates"]["submitted"]), ([], False, False, 0))
                camera_stage.check_report(report, blocks, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual(self.ledger(), [])
        # Accepted: the B4 record verifies for the targets and is spent, and the bridge is launched for the panel
        # (the launch is stopped here: nothing reaches a runtime).
        run_scope = self.targets_scope(b4)
        with self.launches(stop="launch_stopped_by_test") as seen:
            report = camera_hud.run_synthetic_rows(10, run_scope=run_scope, confirmed=True, targets=True,
                                                   dwell_seconds=2.0, mode="synthetic_targets")
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["step"], run_scope.consumed,
                          len(self.ledger())), ("revoked", "B4", True, 1))  # Granted, spent, and given back at the end.
        (argv, _), = seen
        self.assertIn("--fixed-hud", argv)
        self.assertIn(PANEL.layout_id, argv)
        self.assertEqual((report["status"], report["updates"]["submitted"]), ("error", 0))

    def test_through_the_command_line_an_l_d3_record_does_not_run_the_targets(self):
        record, _ = self.staged("L-D3", hud_config=PANEL)
        arguments = ["--synthetic-targets", "--allow-hud-output", "--scope-record", record, "--manifest", self.path,
                     "--seconds", "20", "--dwell-seconds", "2"]
        terminal = hud_tests.Terminal()
        with self.launches() as seen:
            code, report, shown = hud_tests.run_main(arguments, terminal)
        self.assertEqual((code, terminal.asked, seen, report["report_kind"], report["command"]["mode"],
                          report["command"]["refusal"], report["scope_record"]["requested_step"],
                          report["scope_record"]["consumed"]),
                         (1, 1, [], "camera_hud_synthetic_targets", "synthetic_targets", "scope_step_mismatch", "B4", False))
        self.assertIn(confirmation.SYNTHETIC_TARGETS_NOTICE, shown)
        self.assertEqual(self.ledger(), [])
        # What the command line refuses before it asks anything.
        for extra, said in ((["--stops", "1"], "takes no --stops"), (["--dwell-seconds", "1"], "dwell_out_of_range"),
                            (["--layout", PANEL.layout_id], "takes no camera arguments")):
            terminal = hud_tests.Terminal()
            code, report, shown = hud_tests.run_main([*arguments, *extra], terminal)
            with self.subTest(extra=extra):
                self.assertEqual((code, report, terminal.asked), (2, None, 0))
                self.assertIn(said, shown)
        code, _, shown = hud_tests.run_main(["--synthetic-boxes", "--allow-hud-output", "--scope-record", record,
                                             "--manifest", self.path, "--seconds", "20", "--dwell-seconds", "4"])
        self.assertEqual(code, 2)
        self.assertIn("--dwell-seconds belongs to --synthetic-targets", shown)


# ---- the solver ------------------------------------------------------------------------------------------------------

def upright_of(footprint, rotation):
    """The upright rectangle of a raw footprint, as the solver turns it."""
    return solver.upright_rectangle(footprint, rotation)


def raw_point(panel, footprint, rotation):
    """Where in the raw frame a bottle sits when the wearer holds it on the panel point ``panel``."""
    a0, b0, a1, b1 = upright_of(footprint, rotation)
    upright = (a0 + panel[0] * (a1 - a0), b0 + panel[1] * (b1 - b0))
    return turned(*upright, (360 - rotation) % 360)


class Pair:
    """A display report and a recognition report made with a known footprint, on one host clock."""

    def __init__(self, footprint, rotation, *, dwell=4.0, cycles=2, noise=0.0, seed=7, start_ns=500 * SECOND):
        self.footprint, self.rotation = footprint, rotation
        rng = random.Random(seed)
        events, frames, at = [], [], start_ns
        names = [name for name, _ in synthetic_targets.TARGETS] * cycles
        for index, name in enumerate(names):
            if index and index % 5 == 0:
                at += 3 * SECOND  # The stop between cycles.
            first, last = at, at + int((dwell - 0.2) * SECOND)
            x0, y0, x1, y1 = synthetic_targets.target_box(name)
            events.append({"index": index + 1, "target": name, "label": name,
                           "box_fraction": {"x0": x0 / 512, "y0": y0 / 512, "x1": x1 / 512, "y1": y1 / 512},
                           "updates": int(dwell * 5), "presented": int(dwell * 5), "first_presented_ns": first,
                           "last_presented_ns": last})
            centre = dict(synthetic_targets.TARGETS)[name]
            previous = dict(synthetic_targets.TARGETS)[names[index - 1]] if index else (0.5, 0.5)
            for step in range(int(dwell * 5)):
                observed = first + step * SECOND // 5 + 40_000_000
                # Before the settle margin the arm is still where the last target was: those frames must not count.
                held = previous if observed < first + int(1.0 * SECOND) else centre
                x, y = raw_point(held, footprint, rotation)
                x, y = x + rng.gauss(0, noise), y + rng.gauss(0, noise)
                frames.append(self.frame(observed, (x, y)))
            at += int(dwell * SECOND)
        self.display = {"report_kind": "camera_hud_synthetic_targets",
                        "segments": {"count": len(events), "dwell_seconds": dwell, "timebase": "host_clock_monotonic",
                                     "basis": "bridge_presented_ns", "events": events}}
        self.recognition = {"report_kind": "camera_recognition", "guide": {"script": "targets"}, "detections": frames}

    @staticmethod
    def frame(observed, point, present=True):
        inside = present and all(0 <= value <= 1 for value in point)
        return {"observed_ns": observed, "labels": ["bottle"] if inside else ["chair"],
                "target": {"present": inside, "count": int(inside), "confidence": 0.8 if inside else None,
                           "centre_fraction": [round(point[0], 4), round(point[1], 4)] if inside else None}}

    def frames_of(self, name):
        """The recognition frames inside ``name``'s first segment, as indices."""
        event = next(event for event in self.display["segments"]["events"] if event["target"] == name)
        return [index for index, frame in enumerate(self.recognition["detections"])
                if event["first_presented_ns"] <= frame["observed_ns"] <= event["last_presented_ns"]]


def place(solution, part, pair, size=(28, 90)):
    """Each target's bottle, as ``camera_boxes`` maps it with the solution's region and alignment: the panel box
    centres, by target."""
    entry = solution[part]
    region = regions.Region(*regions.parse_region(entry["region"]), rotation=entry["rotation"])
    mapping = regions.Mapping(NATIVE, region.pixels(*NATIVE), (100, 100), region.rotation, SPACE)
    alignment = camera_hud.parse_alignment(entry["alignment"])
    placed = {}
    for name, centre in synthetic_targets.TARGETS:
        x, y = raw_point(centre, pair.footprint, pair.rotation)
        half_w, half_h = (size[0], size[1]) if pair.rotation in (0, 180) else (size[1], size[0])
        box = (x * SPACE[0] - half_w / 2, y * SPACE[1] - half_h / 2, x * SPACE[0] + half_w / 2, y * SPACE[1] + half_h / 2)
        selection = camera_boxes([Detection("bottle", 0.9, box)], mapping, PANEL, threshold=0.5, alignment=alignment)
        (shown,) = selection.boxes
        x0, y0, x1, y1 = shown.box_xyxy
        placed[name] = ((x0 + x1) / 2 / PANEL.width_px, (y0 + y1) / 2 / PANEL.height_px, shown.box_xyxy)
    return placed


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class SolverTests(unittest.TestCase):
    """Synthetic pairs with a known footprint, solved, and the numbers fed back through ``camera_boxes``."""

    def assert_on_targets(self, solution, part, pair, tolerance=0.006):
        for name, (x, y, box) in place(solution, part, pair).items():
            centre = dict(synthetic_targets.TARGETS)[name]
            with self.subTest(part=part, target=name, rotation=pair.rotation):
                self.assertAlmostEqual(x, centre[0], delta=tolerance)
                self.assertAlmostEqual(y, centre[1], delta=tolerance)
                tx0, ty0, tx1, ty1 = synthetic_targets.target_box(name)
                self.assertTrue(tx0 <= (box[0] + box[2]) / 2 <= tx1 and ty0 <= (box[1] + box[3]) / 2 <= ty1)

    def test_the_round_trip_puts_each_bottle_box_on_its_target_for_each_rotation(self):
        # The footprint lies inside the frame or partly outside it; the given region (the E103 centre half for the
        # first) holds the five bottles, which lie in the inner half of the footprint on each axis.
        for footprint, given in (((0.2, 0.15, 0.8, 0.75), (0.25, 0.25, 0.75, 0.75)),
                                 ((-0.08, 0.1, 0.62, 1.12), (0.05, 0.3, 0.5, 0.92))):
            for rotation in (0, 90, 270):
                pair = Pair(footprint, rotation)
                solution = solver.solve(pair.display, pair.recognition, rotation=rotation, region=given)
                with self.subTest(footprint=footprint, rotation=rotation):
                    self.assertEqual((solution["status"], solution["refusals"]), ("solved", []))
                    inside = all(0 <= value <= 1 for value in footprint)
                    self.assertEqual(solution["footprint"]["inside_frame"], inside)
                    found = [float(value) for value in solution["footprint"]["region"].split(",")]
                    for got, want in zip(found, footprint):
                        self.assertAlmostEqual(got, want, delta=0.002)
                    for entry in solution["targets"]:
                        self.assertEqual(entry["frames_used"], 2 * 10)  # Two cycles: 1.5 s to 3.55 s of each segment at 5 Hz.
                        self.assertLess(max(abs(entry["residual"]["x"]), abs(entry["residual"]["y"])), 0.002)
                    if inside:  # The footprint is the region for which the alignment is neutral.
                        numbers = camera_hud.parse_alignment(solution["clipped"]["alignment"])
                        for got, want in zip((numbers.scale_x, numbers.scale_y, numbers.offset_x, numbers.offset_y),
                                             (1, 1, 0, 0)):
                            self.assertAlmostEqual(got, want, delta=0.01)
                self.assert_on_targets(solution, "clipped", pair)
                self.assert_on_targets(solution, "given", pair)
                # The strings are the forms the two commands take.
                from scripts import stage_scope_record
                for part in ("clipped", "given"):
                    staged = stage_scope_record.alignment(solution[part]["alignment"])
                    self.assertEqual(Alignment(**staged), camera_hud.parse_alignment(solution[part]["alignment"]))
                    regions.parse_region(solution[part]["region"])

    def test_noise_a_wrong_label_frame_and_a_stray_detection_do_not_move_the_answer(self):
        pair = Pair((0.2, 0.15, 0.8, 0.75), 90, noise=0.004)
        frames = pair.recognition["detections"]
        settled = [index for index in pair.frames_of("left") if frames[index]["observed_ns"] >
                   pair.display["segments"]["events"][1]["first_presented_ns"] + 2 * SECOND]
        frames[settled[0]] = Pair.frame(frames[settled[0]]["observed_ns"], (0.9, 0.05), present=False)  # A chair only.
        frames[settled[1]] = Pair.frame(frames[settled[1]]["observed_ns"], (0.95, 0.95))  # A stray bottle far off.
        solution = solver.solve(pair.display, pair.recognition, rotation=90, region=(0.25, 0.25, 0.75, 0.75))
        self.assertEqual(solution["status"], "solved")
        left = next(entry for entry in solution["targets"] if entry["target"] == "left")
        self.assertEqual(left["frames_used"], 2 * 10 - 1)  # The wrong-label frame is not used; the stray one is.
        self.assert_on_targets(solution, "given", pair, tolerance=0.01)

    def test_frames_in_the_settle_margin_are_ignored(self):
        # In each segment's first 1.4 s the bottle is still at the previous target, in more frames than the rest of
        # the segment holds: with no settle margin they count and pull the answer off; with the default they are
        # ignored.
        pair = Pair((0.2, 0.15, 0.8, 0.75), 0)
        names = [event["target"] for event in pair.display["segments"]["events"]]
        for index, event in enumerate(pair.display["segments"]["events"]):
            previous = dict(synthetic_targets.TARGETS)[names[index - 1] if index else "down"]
            point = raw_point(previous, pair.footprint, 0)
            pair.recognition["detections"].extend(
                Pair.frame(event["first_presented_ns"] + step * 50_000_000, point) for step in range(1, 29))
        settled = solver.solve(pair.display, pair.recognition)
        unsettled = solver.solve(pair.display, pair.recognition, settle_seconds=0.0, max_spread=1.0)
        self.assertEqual((settled["status"], settled["refusals"]), ("solved", []))
        self.assertEqual({entry["frames_used"] for entry in settled["targets"]}, {20})
        self.assertEqual({entry["frames_used"] for entry in unsettled["targets"]}, {36 + 2 * 28})
        # Counted, the margin's frames are the majority: every median is the previous target's, and the fit
        # runs backwards on both axes.
        self.assertEqual((unsettled["status"], unsettled["refusals"]), ("refused", ["fit_x_mirrored", "fit_y_mirrored"]))
        self.assertLess(max(abs(entry["residual"][axis]) for entry in settled["targets"] for axis in "xy"), 0.002)
        self.assertEqual((settled["join"]["settle_seconds"], settled["join"]["end_seconds"],
                          settled["join"]["min_frames"], settled["join"]["max_spread"]), (1.5, 0.25, 5, 0.05))

    def test_refusals_by_name(self):
        pair = Pair((0.2, 0.15, 0.8, 0.75), 0, cycles=1)
        frames = pair.recognition["detections"]
        few = dict(pair.recognition, detections=[frame for index, frame in enumerate(frames)
                                                 if index not in pair.frames_of("up")[-8:]])
        self.assertEqual(solver.solve(pair.display, few)["refusals"], ["target_up_too_few_frames"])
        noisy = Pair((0.2, 0.15, 0.8, 0.75), 0, cycles=1, noise=0.15, seed=3)
        self.assertIn("spread_too_large", " ".join(solver.solve(noisy.display, noisy.recognition)["refusals"]))
        flat = dict(pair.recognition, detections=[Pair.frame(frame["observed_ns"], (0.5, 0.5)) for frame in frames])
        self.assertEqual(solver.solve(pair.display, flat)["refusals"], ["fit_x_degenerate", "fit_y_degenerate"])
        mirrored = Pair((0.2, 0.15, 0.8, 0.75), 0, cycles=1)  # The picture runs right to left.
        for frame in mirrored.recognition["detections"]:
            frame["target"]["centre_fraction"][0] = round(1 - frame["target"]["centre_fraction"][0], 4)
        self.assertEqual(solver.solve(mirrored.display, mirrored.recognition)["refusals"], ["fit_x_mirrored"])
        tiny = Pair((0.45, 0.4, 0.55, 0.6), 0, cycles=1)  # A tenth of the frame wide: the whole frame needs scale 10.
        solved = solver.solve(tiny.display, tiny.recognition, region=(0.0, 0.0, 1.0, 1.0))
        self.assertEqual((solved["status"], solved["refusals"], solved["given"]["refusal"]),
                         ("refused", ["given_alignment_outside_limits"], "alignment_outside_limits"))
        self.assertIsNone(solved["clipped"]["refusal"])
        late = dict(pair.display, report_kind="camera_hud_synthetic_boxes")
        self.assertEqual(solver.solve(late, pair.recognition)["refusals"], ["display_report_kind_invalid"])
        scan = dict(pair.recognition, guide={"script": "scan"})
        self.assertEqual(solver.solve(pair.display, scan)["refusals"], ["recognition_report_not_targets"])
        for broken in ({"observed_ns": -1, "target": {"present": False}},
                       {"observed_ns": 5, "target": {"present": True, "centre_fraction": [0.5, 1.5]}},
                       {"observed_ns": 5, "target": {"present": True, "centre_fraction": [0.5]}},
                       {"observed_ns": 5.0, "target": {"present": False}}):
            bad = dict(pair.recognition, detections=[*frames, broken])
            with self.subTest(frame=broken):
                self.assertEqual(solver.solve(pair.display, bad)["refusals"], ["recognition_report_frame_invalid"])
        events = pair.display["segments"]["events"]
        moved = json.loads(json.dumps(pair.display))
        moved["segments"]["events"][1]["box_fraction"]["x0"] += 0.1
        self.assertIn("target_left_not_where_named", solver.solve(moved, pair.recognition)["refusals"])
        reversed_times = json.loads(json.dumps(pair.display))
        reversed_times["segments"]["events"][0]["first_presented_ns"] = events[0]["last_presented_ns"] + 1
        self.assertEqual(solver.solve(reversed_times, pair.recognition)["refusals"], ["display_report_segment_invalid"])

    def test_the_command_reads_both_files_defensively_and_prints_the_solution(self):
        pair = Pair((0.2, 0.15, 0.8, 0.75), 270)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            display, recognition = folder / "display.json", folder / "recognition.json"
            display.write_text(json.dumps(pair.display))
            recognition.write_text(json.dumps(pair.recognition))
            code, report, _ = hud_tests.run_main(["--solve-alignment", display, recognition, "--rotation", "270",
                                                  "--region", "0.25,0.25,0.75,0.75", "--report", folder / "out.json"])
            self.assertEqual((code, report["status"], report["command"]["mode"], report["command"]["exit_code"],
                              report["command"]["report_saved_by_operator"], report["given"]["rotation"]),
                             (0, "solved", "solve_alignment", 0, True, 270))
            self.assertEqual(json.loads((folder / "out.json").read_text())["clipped"], report["clipped"])
            self.assertEqual({name: report[name] for name in gates.claims()}, hud_tests.ALL_CLOSED)
            cases = (("large.json", "x" * (solver.MAX_DISPLAY_BYTES + 1), "display_report_too_large"),
                     ("nan.json", '{"report_kind": NaN}', "display_report_not_json"),
                     ("twice.json", '{"report_kind": 1, "report_kind": 2}', "display_report_not_json"),
                     ("list.json", "[]", "display_report_not_an_object"),
                     ("deep.json", "[" * 100_000 + "]" * 100_000, "display_report_not_json"))
            for name, text, refusal in cases:
                (folder / name).write_text(text)
                code, report, _ = hud_tests.run_main(["--solve-alignment", folder / name, recognition])
                with self.subTest(case=name):
                    self.assertEqual((code, report["status"], report["refusals"], report["command"]["refusal"]),
                                     (1, "refused", [refusal], refusal))
            code, report, _ = hud_tests.run_main(["--solve-alignment", display, folder / "absent.json"])
            self.assertEqual((code, report["refusals"]), (1, ["recognition_report_unreadable"]))
            (folder / "link.json").symlink_to(display)
            code, report, _ = hud_tests.run_main(["--solve-alignment", folder / "link.json", recognition])
            self.assertEqual(report["refusals"], ["display_report_unreadable"])
            code, report, _ = hud_tests.run_main(["--solve-alignment", folder, recognition])
            self.assertEqual(report["refusals"][0][:15], "display_report_")
            for extra, said in ((["--seconds", "3"], "takes only --region"), (["--layout", PANEL.layout_id], "takes only"),
                                (["--alignment", "1,1,0,0,0"], "takes only"), (["--dwell-seconds", "4"], "takes only"),
                                (["--region", "0,0,1"], "--region"), (["--rotation", "45"], "--rotation")):
                with self.subTest(extra=extra):
                    code, report, shown = hud_tests.run_main(["--solve-alignment", display, recognition, *extra])
                    self.assertEqual((code, report), (2, None))
                    self.assertIn(said, shown)
        self.assertTrue(math.isclose(solver.SETTLE_SECONDS, 1.5) and solver.MIN_FRAMES == 5 and solver.MAX_SPREAD == 0.05)


@unittest.skipUnless(RUNNABLE, NEEDS)
class DocumentedCommandTests(unittest.TestCase):
    """The step's commands in the camera HUD guide, through the real parsers."""

    def test_the_staging_the_display_the_guide_and_the_solver_commands_parse_and_agree(self):
        commands = hud_tests.GuideAndTemplateTests.commands
        reader = type("Reader", (), {"GUIDE": hud_tests.GuideAndTemplateTests.GUIDE})()
        from scripts import stage_scope_record
        from sightcircuit.commands import camera_guide
        staged = [args for args in (stage_scope_record.build_parser().parse_args(arguments)
                                    for arguments in commands(reader, "scripts/stage_scope_record.py"))
                  if args.step == "B4"]
        displays = [args for args in (camera_hud.build_parser().parse_args(arguments)
                                      for arguments in commands(reader, "scripts/camera_hud.py"))
                    if args.synthetic_targets or args.solve_alignment]
        guides = [camera_guide.build_parser().parse_args(arguments)
                  for arguments in commands(reader, "scripts/camera_guide.py")]
        (stage,), (display, solve), (guide,) = staged, displays, guides
        self.assertEqual((stage.layout, stage.region, stage.rotation, stage.alignment, stage.presence_watch),
                         (PANEL.layout_id, None, None, None, None))
        self.assertTrue(display.synthetic_targets and display.allow_hud_output)
        self.assertEqual(display.scope_record.name, stage.out.name)
        self.assertLessEqual(display.seconds + camera_hud.SYNTHETIC_ALLOWANCE_SECONDS, scope.STEPS["B4"][1])
        plan, names = synthetic_targets.targets_schedule(display.seconds, display.dwell_seconds or 4.0,
                                                         display.stop_seconds or 3.0)
        self.assertGreaterEqual(len(names), 10)  # Two whole cycles.
        self.assertEqual((guide.script, guide.target_label, guide.allow_camera_input), ("targets", "bottle", True))
        self.assertGreaterEqual(guide.seconds or 30, 25)
        self.assertEqual(solve.solve_alignment, [display.report, guide.report])
        self.assertEqual((solve.region, solve.rotation), ("0.25,0.25,0.75,0.75", 90))


if __name__ == "__main__":
    unittest.main()
