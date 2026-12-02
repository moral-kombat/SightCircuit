"""Work-order item B4: the alignment targets on the box panel, their scope step, the guide's script and the solver.

The owner's decision of 2026-11-28 ("Yes go with B"): the panel's alignment
is found by matching. ``camera_hud --synthetic-targets`` shows a plain
target at five places in turn, ``camera_guide --script targets`` records the
bottle in the camera's picture beside it, and ``camera_hud
--solve-alignment`` computes the numbers from the two reports. Nothing here
reaches a device.
"""
import contextlib
import copy
import io
import json
import math
from pathlib import Path
import random
import tempfile
import unittest
from unittest import mock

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
    from sightcircuit.hud.contract import HUD_CONFIG as STRIP
SECOND = 1_000_000_000
NATIVE, SPACE = (2464, 2464), (960, 960)  # The Frame's camera image and its whole-frame box space.


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class TargetPlanTests(unittest.TestCase):
    """The targets, their size and their schedule, without a bridge."""

    def test_five_targets_in_the_decided_order_one_upright_size_on_whole_pixels(self):
        self.assertEqual(synthetic_targets.TARGETS, (("centre", (0.5, 0.5)), ("left", (0.25, 0.5)), ("right", (0.75, 0.5)),
                                                     ("up", (0.5, 0.25)), ("down", (0.5, 0.75))))
        self.assertEqual((synthetic_targets.TARGET_SIZE, synthetic_targets.DWELL_SECONDS, synthetic_targets.DWELL_LIMITS),
                         ((7, 20), 4.0, (3.0, 10.0)))
        boxes = {name: synthetic_targets.target_box(name) for name, _ in synthetic_targets.TARGETS}
        self.assertEqual(boxes["centre"], (228, 176, 284, 336))
        for name, centre in synthetic_targets.TARGETS:
            x0, y0, x1, y1 = boxes[name]
            self.assertEqual(((x0 + x1) / 2 / 512, (y0 + y1) / 2 / 512), centre)
            self.assertEqual((x1 - x0, y1 - y0), (56, 160))  # Taller than wide, the same for all.
            # Every side inside the panel, with room above for the name plate (glyphs, padding and casing).
            plate = 8 * PANEL.name_scale + 2 * PANEL.name_pad_px + 2 * PANEL.casing_px + PANEL.outline_px
            self.assertTrue(0 < x0 and x1 < 512 and plate < y0 and y1 < 512)
        # The geometry the size is justified by: the target is the bottle's own size at the holding distance. A
        # 22 cm bottle fills its height on the panel's plane (0.9 m wide at 0.75 m) at 0.59 m, arm's length; a 7 cm
        # bottle there is 0.099 of the panel wide, inside the 7/64 (0.109).
        distance = 0.22 * PANEL.distance_m / (PANEL.panel_width_m * 20 / 64)
        self.assertAlmostEqual(distance, 0.587, places=3)
        self.assertAlmostEqual(0.07 * PANEL.distance_m / distance / PANEL.panel_width_m, 0.0994, places=4)
        self.assertLess(0.0994, 7 / 64)
        self.assertGreater(0.0994, 6 / 64)  # And the next whole sixty-fourth down would not hold it.

    def test_the_schedule_cycles_whole_segments_with_a_stop_after_each_whole_cycle(self):
        plan, names = synthetic_targets.targets_schedule(46, 4.0, 3.0)
        self.assertEqual(names, ["centre", "left", "right", "up", "down"] * 2)
        self.assertEqual(plan, [("rows", 20)] * 5 + [("stop", 3.0)] + [("rows", 20)] * 5)
        plan, names = synthetic_targets.targets_schedule(20, 3.0, 2.0)
        self.assertEqual((names, plan), (["centre", "left", "right", "up", "down", "centre"],
                                         [("rows", 15)] * 5 + [("stop", 2.0)] + [("rows", 15)]))
        plan, names = synthetic_targets.targets_schedule(110, 4.0, 3.0)  # The guide's run: five cycles, four stops.
        self.assertEqual((len(names), sum(kind == "stop" for kind, _ in plan)), (24, 4))
        self.assertEqual((synthetic_targets.STEP, synthetic_targets.MAX_SECONDS), ("B4", scope.STEPS["B4"][1]))
        for arguments, reason in (((19, 4.0, 3.0), "synthetic_targets_need_one_cycle"),
                                  ((20, 4.0, 3.0), "synthetic_targets_need_a_stop"),  # One cycle, no stop.
                                  ((26, 4.0, 3.0), "synthetic_targets_need_a_stop"),
                                  ((121, 4.0, 3.0), "synthetic_targets_seconds_out_of_range"),
                                  ((60, 2.0, 3.0), "synthetic_targets_dwell_out_of_range"),  # Cannot be joined.
                                  ((60, 2.9, 3.0), "synthetic_targets_dwell_out_of_range"),
                                  ((60, 10.5, 3.0), "synthetic_targets_dwell_out_of_range"),
                                  ((60, 4.0, 1.0), "synthetic_targets_stop_seconds_out_of_range"),
                                  ((60, True, 3.0), "synthetic_targets_dwell_out_of_range")):
            with self.subTest(arguments=arguments), self.assertRaisesRegex(ValueError, reason):
                synthetic_targets.targets_schedule(*arguments)
        # The least dwell is the least the solver's default margins can join: five frames at 5 Hz.
        span = synthetic_targets.DWELL_LIMITS[0] - 1 / 5 - solver.SETTLE_SECONDS - solver.END_SECONDS
        self.assertGreaterEqual(round(span * 5) + 1, solver.MIN_FRAMES)

    def test_the_notice_is_pinned_sentence_for_sentence(self):
        sentences = [
            "camera_hud --synthetic-targets: shows one target box at a time on a transparent panel in the middle of "
            "the view in the headset, for the bounds shown below: centre, left, right, up, down, a few seconds each, "
            "then again after a pause in which the panel must go blank within about a second.",
            "The wearer holds the bottle in the box, nearer or farther until it just fills the box from top to bottom, "
            "and moves it when the box "
            "moves.",
            "The boxes are drawn here and come from no camera: no camera is opened by this command and nothing is "
            "detected.",
            "Nothing is saved but the report of counts and timings, printed on this terminal and written to a file "
            "only if you named --report.",
            # The owner's sentence of 2026-11-28 (item L21), worded since 2026-11-30 with the process id, in every
            # display notice after what is saved.
            "The approval record is marked as used (run id, step, time and process id; no camera data).",
            "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks.",
            "Typing yes starts this one run; it is not an approval and creates no scope record."]
        self.assertEqual(confirmation.SYNTHETIC_TARGETS_NOTICE, " ".join(sentences))


@unittest.skipUnless(RUNNABLE, NEEDS)
class TargetsBridgeTests(unittest.TestCase):
    """The targets through the validation bridge, end to end: nothing is displayed."""

    def test_the_cycle_the_segments_times_a_megabyte_per_update_and_the_expiry_in_the_stop(self):
        report = camera_hud.run_synthetic_rows(20, stop_seconds=2.0, validation_only=True, targets=True,
                                               dwell_seconds=3.0, mode="validate")
        camera_stage.check_report(report, camera_hud.TARGETS_BLOCKS, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual((report["report_kind"], report["status"], report["reason"], report["complete"],
                          report["validation_only"], report["camera_opened"], report["camera_derived"],
                          report["config"]["row"], report["config"]["hud_config_id"], report["command"]["stops_requested"]),
                         ("camera_hud_synthetic_targets", "completed", "schedule", True, True, False, False,
                          "alignment_targets", PANEL.layout_id, 1))
        self.assertEqual({name: report[name] for name in gates.claims()}, hud_tests.ALL_CLOSED)
        updates, stops = report["updates"], report["stops"]
        self.assertEqual((updates["requested"], updates["submitted"], updates["acknowledged_presented"],
                          updates["replaced"], updates["acknowledged_refused"]), (90, 90, 90, 0, 0))
        # The stop after the first whole cycle: the panel went down by the bridge's own expiry, as the boxes'.
        self.assertEqual((stops["requested"], stops["reached"], stops["expired"]), (1, 1, 1))
        event, = stops["events"]
        self.assertEqual((event["last_frame_id"], event["expired"], event["deadline_after_observation_ms"]),
                         (75, True, 1000.0))
        self.assertEqual(report["frame_expired"]["count"], 1)
        # One megabyte per update: the bridge validated a panel of 512 x 512 RGBA for each.
        final = report["bridge"]["final_report"]
        self.assertEqual((final["validation_layout"]["config_id"], final["validation_layout"]["width"],
                          final["validation_layout"]["height"], final["observed_frames_received"]),
                         (PANEL.layout_id, 512, 512, 90))
        self.assertEqual(report["bridge"]["lines"].get("frame_presented"), 90)
        segments = report["segments"]
        self.assertEqual((segments["count"], segments["planned"], segments["dwell_seconds"], segments["timebase"],
                          segments["basis"]), (6, 6, 3.0, camera_stage.HOST_CLOCK, "bridge_presented_ns"))
        anchor = segments["anchor"]  # One monotonic time and the wall clock read with it.
        self.assertTrue(type(anchor["monotonic_ns"]) is int and type(anchor["utc_ns"]) is int)
        self.assertEqual([entry["target"] for entry in segments["events"]],
                         ["centre", "left", "right", "up", "down", "centre"])
        previous = 0
        for entry in segments["events"]:
            self.assertEqual((entry["planned_updates"], entry["updates"], entry["presented"], entry["label"]),
                             (15, 15, 15, entry["target"]))
            self.assertEqual(entry["box_fraction"], synthetic_targets.target_fractions(entry["target"]))
            # In order, each about its dwell long: fifteen updates at 5 Hz are 2.8 s from first to last.
            self.assertLess(previous, entry["first_presented_ns"])
            self.assertLess(entry["first_presented_ns"], entry["last_presented_ns"])
            self.assertAlmostEqual((entry["last_presented_ns"] - entry["first_presented_ns"]) / SECOND, 2.8, delta=0.3)
            previous = entry["last_presented_ns"]
        gap = segments["events"][5]["first_presented_ns"] - segments["events"][4]["last_presented_ns"]
        self.assertAlmostEqual(gap / SECOND, 2.2, delta=0.3)  # The stop between the cycles.
        # The tile the driver hands over is the panel's, a megabyte, and the target is its only box.
        from sightcircuit.observed_frames import ObservedFrameClient
        driver = synthetic_targets.SyntheticTargets(ObservedFrameClient("/nonexistent", layout=PANEL), seconds=27)
        width, height, rgba = driver._tile(21)
        self.assertEqual((width, height, len(rgba)), (512, 512, 1_048_576))
        import numpy
        image = numpy.frombuffer(rgba, dtype=numpy.uint8).reshape(512, 512, 4)
        drawn = numpy.argwhere(image[:, :, 3] > 0)
        x0, y0, x1, y1 = synthetic_targets.target_box("left")
        self.assertGreaterEqual(drawn[:, 1].min(), x0 - PANEL.casing_px - PANEL.outline_px)
        self.assertLessEqual(drawn[:, 1].max(), x1 + PANEL.name_max_px)  # The name plate may reach right of it.
        with self.assertRaisesRegex(ValueError, "synthetic_targets_client_layout_mismatch"):
            synthetic_targets.SyntheticTargets(ObservedFrameClient("/nonexistent"), seconds=27)
        with self.assertRaisesRegex(ValueError, "synthetic_targets_stops_follow_the_cycle"):
            synthetic_targets.SyntheticTargets(ObservedFrameClient("/nonexistent", layout=PANEL), seconds=27, stops=2)

    def test_after_an_early_stop_the_segments_are_what_was_sent(self):
        import threading
        stop = threading.Event()
        timer = threading.Timer(4.0, stop.set)
        timer.start()
        try:
            report = camera_hud.run_synthetic_rows(20, stop_seconds=2.0, validation_only=True, targets=True,
                                                   dwell_seconds=3.0, mode="validate", stop=stop)
        finally:
            timer.cancel()
        segments, updates = report["segments"], report["updates"]
        self.assertEqual((report["status"], segments["planned"]), ("stopped", 6))
        self.assertEqual(segments["count"], len(segments["events"]))
        self.assertLess(segments["count"], 6)
        self.assertEqual(sum(entry["updates"] for entry in segments["events"]), updates["submitted"])
        last = segments["events"][-1]
        self.assertLessEqual(last["updates"], last["planned_updates"])
        self.assertEqual(sum(entry["presented"] for entry in segments["events"]), updates["acknowledged_presented"])


@unittest.skipUnless(RUNNABLE, NEEDS)
class TargetsScopeTests(hud_tests.DeviceModeCase):
    """The B4 record runs the targets and nothing else; an L-D3 record never runs the targets."""

    def scope_for(self, path, step, layout=None, seconds=30):
        return scope.RunScope(path, self.path, runner="camera_hud", step=step, source=scope.SYNTHETIC, seconds=seconds,
                              hud_config=STRIP if layout is None else layout)

    def test_the_b4_record_is_accepted_for_the_targets_and_refused_for_the_other_synthetic_modes_and_the_reverse(self):
        b4, b4_record = self.staged("B4", hud_config=PANEL)
        self.assertEqual((b4_record["step"], b4_record["source"], b4_record["hud_config_id"], b4_record["max_seconds"],
                          b4_record["region"], b4_record["alignment"], b4_record["presence_watch"]),
                         ("B4", "synthetic", PANEL.layout_id, 120, None, None, False))
        targets = dict(targets=True, dwell_seconds=3.0, mode="synthetic_targets")
        boxes = dict(boxes=True, mode="synthetic_boxes")
        # Refused by the record: a scope that asks the driver's own step of another step's record.
        by_record = (
            ("the B4 record for the synthetic boxes", boxes, self.scope_for(b4, "L-D3", PANEL)),
            ("the B4 record for the synthetic rows", {}, self.scope_for(b4, "L-D3")),
            ("the panel's L-D3 record for the targets", targets,
             self.scope_for(self.staged("L-D3", hud_config=PANEL)[0], "B4", PANEL)),
            ("the strip's L-D3 record for the targets", targets, self.scope_for(self.staged("L-D3")[0], "B4", PANEL)))
        # Refused by the driver: a scope that asks another step than the driver's, whatever its record says. These
        # are the direct calls a caller other than ``main`` could make.
        by_driver = (
            ("the boxes asked under B4 with the B4 panel record", boxes, self.scope_for(b4, "B4", PANEL)),
            ("the rows asked under B4 with a B4 strip record", {}, self.scope_for(self.staged("B4")[0], "B4")),
            ("the targets asked under L-D3 with the L-D3 panel record", targets,
             self.scope_for(self.staged("L-D3", hud_config=PANEL)[0], "L-D3", PANEL)))
        for cases, refusal in ((by_record, "scope_step_mismatch"), (by_driver, "synthetic_scope_not_for_this_step")):
            for name, options, run_scope in cases:
                with self.subTest(case=name), self.launches() as seen:
                    report = camera_hud.run_synthetic_rows(20, stops=1, stop_seconds=2.0, run_scope=run_scope,
                                                           confirmed=True, **options)
                    blocks = camera_hud.TARGETS_BLOCKS if options.get("targets") else camera_hud.SYNTHETIC_BLOCKS
                    self.assertEqual((report["status"], report["command"]["refusal"]), ("refused", refusal))
                    self.assertEqual((seen, run_scope.consumed, report["scope_record"]["consumed"],
                                      report["updates"]["submitted"]), ([], False, False, 0))
                    if refusal == "synthetic_scope_not_for_this_step":  # Refused before the record was read.
                        self.assertIsNone(run_scope.record)
                    camera_stage.check_report(report, blocks, camera_hud.MAX_REPORT_BYTES)
        self.assertEqual(self.ledger(), [])
        # Accepted: the B4 record verifies for the targets and is spent, and the bridge is launched for the panel
        # (the launch is stopped here: nothing reaches a runtime).
        run_scope = self.scope_for(b4, "B4", PANEL)
        with self.launches(stop="launch_stopped_by_test") as seen:
            report = camera_hud.run_synthetic_rows(20, stop_seconds=2.0, run_scope=run_scope, confirmed=True, **targets)
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["step"], run_scope.consumed,
                          len(self.ledger())), ("revoked", "B4", True, 1))  # Granted, spent, and given back at the end.
        (argv, _), = seen
        self.assertIn("--fixed-hud", argv)
        self.assertIn(PANEL.layout_id, argv)
        self.assertEqual((report["status"], report["updates"]["submitted"]), ("error", 0))

    def test_a_direct_run_under_another_steps_scope_raises_the_name_with_nothing_read_or_launched(self):
        # ``SyntheticTargets.run`` raises its refusal (as it raises the gate's); ``run_synthetic_rows`` reports it.
        from sightcircuit.observed_frames import ObservedFrameClient
        path, _ = self.staged("L-D3", hud_config=PANEL)
        run_scope = self.scope_for(path, "L-D3", PANEL)
        client = ObservedFrameClient(camera_hud.pinned(scope.manifest.BRIDGE), validation_only=False, scope=run_scope,
                                     max_output_seconds=30, layout=PANEL)
        driver = synthetic_targets.SyntheticTargets(client, seconds=27)
        with self.launches() as seen, self.assertRaisesRegex(ValueError, "^synthetic_scope_not_for_this_step$"):
            driver.run()
        self.assertEqual((seen, run_scope.record, run_scope.consumed, self.ledger()), ([], None, False, []))

    def test_through_the_command_line_each_record_runs_only_its_own_step(self):
        # ``main`` asks each mode's own step; a B4 record against the boxes or the rows, and an L-D3 record against
        # the targets, are refused by the record, by name, the record unspent. (Were ``main`` to take the step from
        # the record, the drivers would refuse instead, under another name, and this test would fail.)
        b4, _ = self.staged("B4", hud_config=PANEL)
        l_d3, _ = self.staged("L-D3", hud_config=PANEL)
        cases = ((["--synthetic-targets", "--dwell-seconds", "3"], l_d3, "camera_hud_synthetic_targets", "B4"),
                 (["--synthetic-boxes", "--stops", "1", "--stop-seconds", "2"], b4, "camera_hud_synthetic_boxes", "L-D3"),
                 (["--synthetic-rows", "--stops", "1", "--stop-seconds", "2"], b4, "camera_hud_synthetic_rows", "L-D3"))
        for mode, record, kind, step in cases:
            terminal = hud_tests.Terminal()
            arguments = [*mode, "--allow-hud-output", "--scope-record", record, "--manifest", self.path,
                         "--seconds", "30"]
            with self.subTest(mode=mode[0]), self.launches() as seen:
                code, report, shown = hud_tests.run_main(arguments, terminal)
                self.assertEqual((code, terminal.asked, seen, report["report_kind"], report["command"]["refusal"],
                                  report["scope_record"]["requested_step"], report["scope_record"]["consumed"]),
                                 (1, 1, [], kind, "scope_step_mismatch", step, False))
        self.assertIn(confirmation.SYNTHETIC_TARGETS_NOTICE, hud_tests.run_main(
            [*cases[0][0], "--allow-hud-output", "--scope-record", l_d3, "--manifest", self.path, "--seconds", "30"],
            hud_tests.Terminal())[2])
        self.assertEqual(self.ledger(), [])
        # What the command line refuses before it asks anything, the record unread.
        base = ["--synthetic-targets", "--allow-hud-output", "--scope-record", b4, "--manifest", self.path]
        for extra, said in ((["--seconds", "30", "--stops", "1"], "takes no --stops"),
                            (["--seconds", "30", "--dwell-seconds", "2"], "dwell_out_of_range"),
                            (["--seconds", "26"], "synthetic_targets_need_a_stop"),
                            (["--seconds", "30", "--layout", PANEL.layout_id], "takes no camera arguments"),
                            (["--seconds", "30", "--accept-validation-reports"], "belongs to --solve-alignment")):
            terminal = hud_tests.Terminal()
            code, report, shown = hud_tests.run_main([*base, *extra], terminal)
            with self.subTest(extra=extra):
                self.assertEqual((code, report, terminal.asked), (2, None, 0))
                self.assertIn(said, shown)
        code, _, shown = hud_tests.run_main(["--synthetic-boxes", "--allow-hud-output", "--scope-record", l_d3,
                                             "--manifest", self.path, "--seconds", "20", "--dwell-seconds", "4"])
        self.assertEqual(code, 2)
        self.assertIn("--dwell-seconds belongs to --synthetic-targets", shown)
        self.assertEqual(self.ledger(), [])

    def test_the_staging_tool_refuses_a_b4_record_for_the_strip(self):
        from scripts import stage_scope_record
        out = self.out / "scope-B4-strip.json"
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            code = stage_scope_record.main(["--step", "B4", "--layout", STRIP.layout_id, "--approval", "A-1",
                                            "--valid-minutes", "10", "--checkpoint-manifest", str(self.path),
                                            "--out", str(out)])
        self.assertEqual((code, out.exists()), (1, False))
        self.assertIn("scope_step_layout_mismatch", error.getvalue())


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

    def __init__(self, footprint, rotation, *, dwell=4.0, cycles=2, noise=0.0, seed=7, start_ns=500 * SECOND,
                 bias=None):
        """``bias``: target -> (x, y) in panel fractions, where the wearer holds the bottle off the target's centre."""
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
                           "planned_updates": int(dwell * 5), "updates": int(dwell * 5),
                           "presented": int(dwell * 5), "first_presented_ns": first,
                           "last_presented_ns": last})
            centre = dict(synthetic_targets.TARGETS)[name]
            offset = (bias or {}).get(name, (0.0, 0.0))
            centre = (centre[0] + offset[0], centre[1] + offset[1])
            previous = dict(synthetic_targets.TARGETS)[names[index - 1]] if index else (0.5, 0.5)
            for step in range(int(dwell * 5)):
                observed = first + step * SECOND // 5 + 40_000_000
                # Before the settle margin the arm is still where the last target was: those frames must not count.
                held = previous if observed < first + int(1.0 * SECOND) else centre
                x, y = raw_point(held, footprint, rotation)
                x, y = x + rng.gauss(0, noise), y + rng.gauss(0, noise)
                frames.append(self.frame(observed, (x, y)))
            at += int(dwell * SECOND)
        # Both runs on one boot: their anchors' offsets differ by a few milliseconds of clock correction.
        boot = 1_790_000_000 * SECOND
        self.display = {"report_kind": "camera_hud_synthetic_targets", "status": "completed", "complete": True,
                        "validation_only": False,
                        "segments": {"count": len(events), "planned": len(events), "dwell_seconds": dwell,
                                     "timebase": "host_clock_monotonic", "basis": "bridge_presented_ns",
                                     "anchor": {"monotonic_ns": at, "utc_ns": boot + at},
                                     "events": events}}
        self.recognition = {"report_kind": "camera_recognition", "status": "recognized",
                            "guide": {"script": "targets", "validation_only": False},
                            "timebase": {"anchor": {"monotonic_ns": start_ns, "utc_ns": boot + start_ns + 3_000_000}},
                            "detections": frames}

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
        self.assertEqual((unsettled["status"], unsettled["refusals"]), ("refused", ["fit_x_mirrored", "fit_y_mirrored",
                                                                       "rotation_looks_a_half_turn_off"]))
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
        scan = dict(pair.recognition, guide={"script": "scan", "validation_only": False})
        self.assertEqual(solver.solve(pair.display, scan)["refusals"], ["recognition_report_not_targets"])
        for broken in ({"observed_ns": -1, "target": {"present": False}},
                       {"observed_ns": 5, "target": {"present": True, "centre_fraction": [0.5, 1.5]}},
                       {"observed_ns": 5, "target": {"present": True, "centre_fraction": [0.5]}},
                       {"observed_ns": 5.0, "target": {"present": False}}):
            bad = dict(pair.recognition, detections=[*frames, broken])
            with self.subTest(frame=broken):
                self.assertEqual(solver.solve(pair.display, bad)["refusals"], ["recognition_report_frame_invalid"])

    def display_refusal(self, pair, change):
        display = copy.deepcopy(pair.display)
        change(display["segments"]["events"], display)
        return solver.solve(display, pair.recognition)["refusals"]

    def test_a_fit_that_does_not_describe_the_data_and_malformed_segments_are_refused(self):
        pair = Pair((0.2, 0.15, 0.8, 0.75), 0, cycles=1)
        self.assertEqual(solver.solve(pair.display, pair.recognition)["status"], "solved")
        # The probe: the bottle 0.15 of the frame off in x during ``up`` only (a middle target on x).
        off = copy.deepcopy(pair)
        for index in off.frames_of("up"):
            frame = off.recognition["detections"][index]
            frame["target"]["centre_fraction"][0] = round(frame["target"]["centre_fraction"][0] + 0.15, 4)
        solved = solver.solve(off.display, off.recognition)
        self.assertEqual(solved["status"], "refused")
        self.assertIn("middle_targets_x_disagree", solved["refusals"])
        # Two targets given the same presented interval; a segment out of order; overlapping ones.
        events = pair.display["segments"]["events"]

        def same(found, _):
            found[1]["first_presented_ns"], found[1]["last_presented_ns"] = (
                events[0]["first_presented_ns"], events[0]["last_presented_ns"])

        def swapped(found, _):
            found[0], found[1] = found[1], found[0]

        for change in (same, swapped):
            with self.subTest(change=change.__name__):
                self.assertEqual(self.display_refusal(pair, change), ["display_report_segments_out_of_order"])
        # A segment that begins inside the previous one's span (a late last presentation) is skipped, not the
        # solve: here it is the one cycle's ``left``, so that target is left without frames.
        overlapping = copy.deepcopy(pair.display)
        overlapping["segments"]["events"][1]["first_presented_ns"] = events[0]["last_presented_ns"]
        solved = solver.solve(overlapping, pair.recognition)
        self.assertEqual((solved["refusals"], solved["segments_skipped"]),
                         (["target_left_too_few_frames"], [{"index": 2, "target": "left",
                                                            "reason": "overlaps_previous"}]))
        # A segment whose target is not the plan's for its index (a cycle's ``left`` relabelled ``centre``).
        relabelled = copy.deepcopy(pair.display)
        relabelled["segments"]["events"][1].update(target="centre", label="centre",
                                                   box_fraction=synthetic_targets.target_fractions("centre"))
        self.assertEqual(solver.solve(relabelled, pair.recognition)["refusals"],
                         ["display_report_segment_not_the_plan"])
        # A box that is not the solver's own: half the panel, x0 > x1, a corner moved, a key missing or added.
        own = synthetic_targets.target_fractions("centre")
        boxes = ({"x0": 0.25, "y0": 0.25, "x1": 0.75, "y1": 0.75},
                 dict(own, x0=own["x1"], x1=own["x0"]),
                 dict(own, x0=own["x0"] + 0.001),
                 {"x0": own["x0"], "y0": own["y0"], "x1": own["x1"]},
                 dict(synthetic_targets.target_fractions("centre"), z=0.5))
        for box in boxes:
            with self.subTest(box=box):
                self.assertEqual(self.display_refusal(pair, lambda found, _, box=box: found[0].update(box_fraction=box)),
                                 ["display_report_segment_box_not_the_targets"])
        # Malformed presentation times: only null means never presented.
        for value in (-1, 1.5, True, "1", [], 2 ** 63, 1e999, {}):
            for key in ("first_presented_ns", "last_presented_ns"):
                with self.subTest(key=key, value=value):
                    self.assertEqual(self.display_refusal(pair, lambda found, _, key=key, value=value:
                                                          found[2].update({key: value})),
                                     ["display_report_segment_time_invalid"])

        def reversed_times(found, _):
            found[0].update(first_presented_ns=found[0]["last_presented_ns"] + 1)
        self.assertEqual(self.display_refusal(pair, reversed_times), ["display_report_segment_time_invalid"])
        # Null for both is a segment never presented: with the second cycle's, the target still solves.
        two = Pair((0.2, 0.15, 0.8, 0.75), 0, cycles=2)
        never = copy.deepcopy(two.display)
        never["segments"]["events"][2].update(first_presented_ns=None, last_presented_ns=None)
        solved = solver.solve(never, two.recognition)
        self.assertEqual(solved["status"], "solved")
        self.assertEqual(next(entry for entry in solved["targets"] if entry["target"] == "right")["segments"], 1)

    def test_provenance_ended_runs_one_boot_validation_said_and_refused_unless_accepted(self):
        pair = Pair((0.2, 0.15, 0.8, 0.75), 90)
        solved = solver.solve(pair.display, pair.recognition, rotation=90,
                              inputs={"display": {"sha256": "a" * 64, "bytes": 10},
                                      "recognition": {"sha256": "b" * 64, "bytes": 20}})
        self.assertEqual((solved["status"], solved["inputs"]["display"], solved["inputs"]["recognition"]["bytes"],
                          solved["clock_offset_difference_ms"]),
                         ("solved", {"sha256": "a" * 64, "bytes": 10, "validation_only": False}, 20, 3.0))
        cases = (
            ("display", {"validation_only": True}, "display_report_validation_only"),
            ("display", {"status": "error"}, "display_report_status_not_usable"),
            ("display", {"status": "cancelled"}, "display_report_status_not_usable"),
            ("display", {"status": "refused"}, "display_report_status_not_usable"),
            ("recognition", {"status": "error"}, "recognition_report_not_recognized"),
            ("recognition", {"status": "cancelled"}, "recognition_report_not_recognized"),
            ("recognition", {"guide": {"script": "targets", "validation_only": True}},
             "recognition_report_validation_only"))
        for side, change, refusal in cases:
            reports = {"display": copy.deepcopy(pair.display), "recognition": copy.deepcopy(pair.recognition)}
            reports[side].update(change)
            with self.subTest(side=side, change=change):
                self.assertEqual(solver.solve(reports["display"], reports["recognition"], rotation=90)["refusals"],
                                 [refusal])
        # Validation runs are solved only when asked, and the solution says so.
        rehearsal = {"display": dict(copy.deepcopy(pair.display), validation_only=True),
                     "recognition": dict(copy.deepcopy(pair.recognition),
                                         guide={"script": "targets", "validation_only": True})}
        solved = solver.solve(rehearsal["display"], rehearsal["recognition"], rotation=90, accept_validation=True)
        self.assertEqual((solved["status"], solved["accept_validation"], solved["inputs"]["display"]["validation_only"],
                          solved["inputs"]["recognition"]["validation_only"], solved["for_scope_record"]),
                         ("rehearsal_solved", True, True, True, False))
        self.assertTrue(solved["clipped"]["alignment"])  # The strings stay: the rehearsal can go on.
        # A real solve that passes the checks is for a scope record; first boxes checks the alignment.
        real = solver.solve(pair.display, pair.recognition, rotation=90)
        self.assertEqual((real["status"], real["for_scope_record"], real["not_for_scope_record"]),
                         ("solved", True, None))
        # Two boots: the anchors' offsets differ by far more than the bound.
        rebooted = copy.deepcopy(pair.recognition)
        rebooted["timebase"]["anchor"]["utc_ns"] += 3 * SECOND
        solved = solver.solve(pair.display, rebooted, rotation=90)
        self.assertEqual((solved["refusals"], solved["clock_offset_difference_ms"]), (["reports_not_from_one_boot"], 3003.0))
        rebooted["timebase"]["anchor"]["utc_ns"] -= 3 * SECOND - int(1.9 * SECOND)  # 1.9 s off: within the bound.
        self.assertEqual(solver.solve(pair.display, rebooted, rotation=90)["status"], "solved")

    def test_a_rotation_a_quarter_or_a_half_turn_off_is_said_and_the_numbers_are_rounded(self):
        for made, given in ((90, 0), (90, 180), (270, 0), (0, 90), (0, 270)):
            pair = Pair((0.2, 0.15, 0.8, 0.75), made)
            solved = solver.solve(pair.display, pair.recognition, rotation=given)
            with self.subTest(made=made, given=given):
                self.assertEqual(solved["refusals"], ["rotation_looks_a_quarter_turn_off"])
        for made, given in ((90, 270), (0, 180)):
            pair = Pair((0.2, 0.15, 0.8, 0.75), made)
            solved = solver.solve(pair.display, pair.recognition, rotation=given)
            with self.subTest(made=made, given=given):
                self.assertEqual(solved["refusals"], ["fit_x_mirrored", "fit_y_mirrored", "rotation_looks_a_half_turn_off"])
        # Numbers outside the limits are reported rounded, as on every other path.
        tiny = Pair((0.45, 0.4, 0.55, 0.6), 0, cycles=1)
        solved = solver.solve(tiny.display, tiny.recognition, region=(0.0, 0.0, 1.0, 1.0))
        self.assertTrue(all(value == round(value, 6) for value in solved["given"]["numbers"].values()))

    def test_every_field_the_solver_reads_mistyped_is_a_named_refusal_never_an_exception(self):
        pair = Pair((0.2, 0.15, 0.8, 0.75), 0, cycles=1)
        paths = (("display", ("report_kind",)), ("display", ("status",)),
                 ("display", ("segments", "events", 0, "index")),
                 ("display", ("segments", "events", 0, "planned_updates")),
                 ("display", ("segments", "events", 0, "updates")),
                 ("display", ("segments", "events", 0, "presented")),
                 ("display", ("validation_only",)), ("display", ("segments",)), ("display", ("segments", "timebase")),
                 ("display", ("segments", "events")), ("display", ("segments", "anchor")),
                 ("display", ("segments", "anchor", "monotonic_ns")), ("display", ("segments", "anchor", "utc_ns")),
                 ("display", ("segments", "events", 0)), ("display", ("segments", "events", 0, "target")),
                 ("display", ("segments", "events", 0, "box_fraction")),
                 ("display", ("segments", "events", 0, "box_fraction", "x0")),
                 ("display", ("segments", "events", 0, "box_fraction", "y1")),
                 ("display", ("segments", "events", 0, "first_presented_ns")),
                 ("display", ("segments", "events", 0, "last_presented_ns")),
                 ("recognition", ("report_kind",)), ("recognition", ("status",)), ("recognition", ("guide",)),
                 ("recognition", ("guide", "script")), ("recognition", ("guide", "validation_only")),
                 ("recognition", ("timebase",)), ("recognition", ("timebase", "anchor")),
                 ("recognition", ("timebase", "anchor", "monotonic_ns")),
                 ("recognition", ("timebase", "anchor", "utc_ns")), ("recognition", ("detections",)),
                 ("recognition", ("detections", 3)), ("recognition", ("detections", 3, "observed_ns")),
                 ("recognition", ("detections", 3, "target")), ("recognition", ("detections", 3, "target", "present")),
                 ("recognition", ("detections", 12, "target", "centre_fraction")),
                 ("recognition", ("detections", 12, "target", "centre_fraction", 0)))
        wrong = ([], {}, ["centre"], {"centre": 1}, "x", 1.5, -1, True, None, 2 ** 64, float("nan"))
        for side, path in paths:
            for value in wrong:
                reports = {"display": copy.deepcopy(pair.display), "recognition": copy.deepcopy(pair.recognition)}
                holder = reports[side]
                for key in path[:-1]:
                    holder = holder[key]
                if holder[path[-1]] == value and type(holder[path[-1]]) is type(value):
                    continue  # Not a change.
                holder[path[-1]] = value
                with self.subTest(side=side, path=path, value=value):
                    solved = solver.solve(reports["display"], reports["recognition"])
                    self.assertEqual(solved["status"], "refused")
                    self.assertTrue(solved["refusals"] and all(isinstance(name, str) for name in solved["refusals"]))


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
            import hashlib
            self.assertEqual(report["inputs"]["display"], {"sha256": hashlib.sha256(display.read_bytes()).hexdigest(),
                                                           "bytes": display.stat().st_size, "validation_only": False})
            self.assertEqual(report["inputs"]["recognition"]["sha256"],
                             hashlib.sha256(recognition.read_bytes()).hexdigest())
            rehearsal = folder / "rehearsal.json"
            rehearsal.write_text(json.dumps(dict(pair.display, validation_only=True)))
            code, report, _ = hud_tests.run_main(["--solve-alignment", rehearsal, recognition, "--rotation", "270"])
            self.assertEqual((code, report["refusals"]), (1, ["display_report_validation_only"]))
            code, report, _ = hud_tests.run_main(["--solve-alignment", rehearsal, recognition, "--rotation", "270",
                                                  "--accept-validation-reports"])
            self.assertEqual((code, report["status"], report["inputs"]["display"]["validation_only"],
                              report["for_scope_record"]), (0, "rehearsal_solved", True, False))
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


FOOTPRINT = (0.30, 0.25, 0.72, 0.80)  # The reviewers' probe footprint: unequal scales on the two axes.


def held(seed, spread):
    """Where an honest wearer holds the bottle off each target's centre: ``spread`` is "inside" (uniform anywhere
    the bottle sits wholly inside the target) or a standard deviation in panel fractions."""
    rng = random.Random(seed)
    if spread == "inside":
        return {name: tuple(rng.uniform(-slack, slack) for slack in solver.SLACK) for name, _ in synthetic_targets.TARGETS}
    return {name: (rng.gauss(0, spread), rng.gauss(0, spread)) for name, _ in synthetic_targets.TARGETS}


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class BoundsAcceptanceTests(unittest.TestCase):
    """The acceptance of the bounds: honest holding is rarely refused, a target held off at an end is refused."""

    def test_the_bounds_are_derived_from_the_slack(self):
        # The assumed holding precision (to be checked against the first device run), and on both axes the bounds
        # derived for it: spacing 1.32 slack, middle agreement 2.5 slack.
        self.assertEqual(solver.SLACK, (0.03, 0.03))
        self.assertEqual((solver.SPACING_BOUND, solver.MIDDLE_BOUND), ((0.0396, 0.0396), (0.075, 0.075)))

    def test_holding_within_the_assumed_precision_is_refused_in_about_three_runs_in_a_hundred(self):
        # 200 seeded runs, one cycle, frame noise 0.004, each target held off uniformly within +-0.03 on both axes.
        # 7 of 200 were refused when the bounds were set (29 of 1,000 over a longer run: about 3 in 100, a little
        # over the 2 in 100 asked, because a bound low enough to refuse an end held 0.10 off, 0.0417, sits at the
        # honest 98th to 99th percentile on each axis, 0.039 to 0.041); the bound asserted is 10 of 200.
        refused = []
        for seed in range(200):
            pair = Pair(FOOTPRINT, 90, noise=0.004, seed=seed, bias=held(seed, "inside"), cycles=1)
            solved = solver.solve(pair.display, pair.recognition, rotation=90)
            if solved["status"] != "solved":
                refused.append(solved["refusals"])
        self.assertLessEqual(len(refused), 10, refused)
        # Holding with a standard deviation of 0.01 of the panel on each axis: at most 2 of 200.
        refused = [seed for seed in range(200) if solver.solve(
            *(lambda pair: (pair.display, pair.recognition))(
                Pair(FOOTPRINT, 90, noise=0.004, seed=seed, bias=held(seed, 0.01), cycles=1)),
            rotation=90)["status"] != "solved"]
        self.assertLessEqual(len(refused), 2, refused)

    def test_the_seeded_table_what_five_matches_refuse_and_the_estimate_covers_every_accepted_run(self):
        # The reviewers' experiment, deterministic: 300 fixed seeds per case, every target held within +-0.03 of
        # its place and, in all but the first case, one target held 0.10 of the panel further off. Frame noise
        # 0.004, one cycle. The refusal rates are asserted as bounds around the counts measured when this was
        # written (in the comments); the point of the table is the last column: in every accepted run, on each
        # axis, the true landing error (a bottle at the place, through the solution's line) is within the
        # solution's worst case (``worst_if_one_target_held_off``), within the targets' span and at the panel's
        # edge; and in the honest case the error is within the expected estimate (``expected_if_held_well``, a
        # model's 95th percentile) in at least 93 of 100 axis-runs (97.5 measured).
        cases = {"honest": None, "end outward on x": ("right", (0.10, 0.0)), "end outward on y": ("down", (0.0, 0.10)),
                 "end inward on x": ("right", (-0.10, 0.0)), "end inward on y": ("down", (0.0, -0.10)),
                 "middle on x": ("up", (0.10, 0.0)), "middle on y": ("left", (0.0, 0.10))}
        # case: (refused at most, refused at least) of 300; measured 7, 182, 162, 261, 254, 290, 286.
        bounds = {"honest": (15, 0), "end outward on x": (300, 150), "end outward on y": (300, 130),
                  "end inward on x": (300, 240), "end inward on y": (300, 230), "middle on x": (300, 280),
                  "middle on y": (300, 275)}
        upright = solver.upright_rectangle(FOOTPRINT, 90)
        table = {}
        for name, case in cases.items():
            refused, accepted, recorded, uncovered, expected_within = 0, 0, 0, [], {"span": 0, "edge": 0}
            for seed in range(300):
                rng = random.Random(10_000 + seed)
                bias = {target: (rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03))
                        for target, _ in synthetic_targets.TARGETS}
                if case:
                    bias[case[0]] = (bias[case[0]][0] + case[1][0], bias[case[0]][1] + case[1][1])
                pair = Pair(FOOTPRINT, 90, noise=0.004, seed=seed, bias=bias, cycles=1)
                solved = solver.solve(pair.display, pair.recognition, rotation=90)
                if solved["status"] != "solved":
                    refused += 1
                    continue
                accepted += 1
                recorded += solved["for_scope_record"]
                for index, axis in enumerate("xy"):
                    low, high = upright[index], upright[index + 2]
                    line = solved["fit"][axis]

                    def error(place, line=line, low=low, high=high):
                        return abs(line["intercept"] + line["slope"] * (low + place * (high - low)) - place)
                    estimate = solved["landing_estimate"]["worst_if_one_target_held_off"][axis]
                    if (estimate["span"] is None or max(error(0.25), error(0.75)) > estimate["span"] + 1e-6
                            or max(error(0.0), error(1.0)) > estimate["edge"] + 1e-6):
                        uncovered.append((seed, axis))
                    expected = solved["landing_estimate"]["expected_if_held_well"][axis]
                    expected_within["span"] += max(error(0.25), error(0.75)) <= expected["span"]
                    expected_within["edge"] += max(error(0.0), error(1.0)) <= expected["edge"]
            table[name] = (refused, accepted, recorded, uncovered, expected_within)
            with self.subTest(case=name):
                self.assertLessEqual(refused, bounds[name][0])
                self.assertGreaterEqual(refused, bounds[name][1])
                self.assertEqual(uncovered, [])  # The estimate covers what the checks cannot see.
        # Every accepted run is for a scope record: the gate is the consistency checks, first boxes the check.
        for name, (refused, accepted, recorded, uncovered, within) in table.items():
            with self.subTest(case=name):
                self.assertEqual(recorded, accepted)
        _, accepted, _, _, within = table["honest"]
        for part in ("span", "edge"):
            self.assertGreaterEqual(within[part], 0.93 * 2 * accepted, (part, within, accepted))

    def test_the_worst_case_covers_corner_holdings_with_frame_noise(self):
        # Every target held at a corner of its precision (+-0.03 on each axis, the sign seeded) and one target held
        # off on one axis, either way, by half, three quarters or all of the limit (0.139), with frame noise 0.004
        # and 0.008: no accepted run lands outside the reported worst case, within the span or at the edge, on
        # either axis.
        upright = solver.upright_rectangle(FOOTPRINT, 90)
        names = [target for target, _ in synthetic_targets.TARGETS]
        accepted, over = 0, []
        for noise in (0.004, 0.008):
            for seed in range(1000):
                rng = random.Random(20_000 + seed)
                bias = {target: (rng.choice((-0.03, 0.03)), rng.choice((-0.03, 0.03))) for target in names}
                off, axis_off, sign = rng.choice(names), rng.randrange(2), rng.choice((-1, 1))
                held = list(bias[off])
                held[axis_off] = sign * rng.choice((0.5, 0.75, 1.0)) * solver.FREE_TARGET_LIMIT
                bias[off] = tuple(held)
                pair = Pair(FOOTPRINT, 90, noise=noise, seed=seed, bias=bias, cycles=1)
                solved = solver.solve(pair.display, pair.recognition, rotation=90, max_spread=1.0)
                if solved["status"] != "solved":
                    continue
                accepted += 1
                for index, axis in enumerate("xy"):
                    low, high = upright[index], upright[index + 2]
                    line = solved["fit"][axis]

                    def error(place, line=line, low=low, high=high):
                        return abs(line["intercept"] + line["slope"] * (low + place * (high - low)) - place)
                    estimate = solved["landing_estimate"]["worst_if_one_target_held_off"][axis]
                    if (estimate["span"] is None or max(error(0.25), error(0.75)) > estimate["span"]
                            or max(error(0.0), error(1.0)) > estimate["edge"]):
                        over.append((noise, seed, axis))
        self.assertEqual((over, accepted > 150), ([], True), accepted)

    def test_the_gate_is_the_checks_and_both_estimates_are_reported_with_a_staging_line(self):
        # Perfect matches (every target exactly on its place, no noise) under the assumed 0.03: solved and for a
        # scope record, the first displayed boxes being the check. Both estimates are reported: expected 0.032 in
        # the span (1.86 * 0.03 / sqrt(3)) and 0.0553 at the edge (3.19 times); worst, with one target let go, 0.118 and 0.197,
        # above the bottle's 0.0994 on x, which is a caution and refuses nothing.
        pair = Pair(FOOTPRINT, 90, cycles=1)
        solved = solver.solve(pair.display, pair.recognition, rotation=90)
        self.assertEqual((solved["status"], solved["for_scope_record"], solved["not_for_scope_record"],
                          solved["caution"]), ("solved", True, None, ["worst_case_x_over_bottle_size"]))
        estimate = solved["landing_estimate"]
        self.assertEqual(set(estimate), {"expected_if_held_well", "worst_if_one_target_held_off", "units",
                                         "panel_width_cm"})
        self.assertEqual(estimate["expected_if_held_well"]["x"], {"span": 0.0322, "edge": 0.0553})
        self.assertAlmostEqual(estimate["worst_if_one_target_held_off"]["x"]["span"], 0.1185, delta=0.002)
        self.assertIs(estimate["worst_if_one_target_held_off"]["x"]["unbounded"], False)
        # The limit is the target's width plus the precision, 7/64 + 0.03.
        self.assertEqual(solver.FREE_TARGET_LIMIT, 7 / 64 + 0.03)
        self.assertEqual(round(solver.FREE_TARGET_LIMIT, 4), 0.1394)
        # A noisier run gets a larger expected estimate: each median's own noise is part of it.
        noisy = Pair(FOOTPRINT, 90, noise=0.02, cycles=1)
        louder = solver.solve(noisy.display, noisy.recognition, rotation=90, max_spread=1.0)["landing_estimate"]
        for axis in "xy":
            for part in ("span", "edge"):
                self.assertGreater(louder["expected_if_held_well"][axis][part],
                                   estimate["expected_if_held_well"][axis][part])
        self.assertEqual((estimate["expected_if_held_well"]["quantile"], estimate["panel_width_cm"]), (0.95, 90.0))
        self.assertIn("not a guarantee", estimate["expected_if_held_well"]["assumes"])
        self.assertIn("held off unnoticed", estimate["worst_if_one_target_held_off"]["assumes"])
        self.assertEqual(solver.BOTTLE_ON_PANEL, (0.0994, 0.3125))
        self.assertTrue(solved["staging"].startswith("usable, to be checked by first boxes: x expected 0.032 (2.9 cm)"))
        self.assertIn("worst 0.118 (10.7 cm) in the span", solved["staging"])
        # A refused solve says so and has no staging line; a rehearsal is not for a scope record either.
        off = Pair(FOOTPRINT, 90, cycles=1, bias={"up": (0.12, 0.0)})
        refused = solver.solve(off.display, off.recognition, rotation=90)
        self.assertEqual((refused["status"], refused["for_scope_record"], refused["not_for_scope_record"],
                          refused["staging"]), ("refused", False, "refused", None))
        rehearsal = solver.solve(dict(pair.display, validation_only=True), pair.recognition, rotation=90,
                                 accept_validation=True)
        self.assertEqual((rehearsal["status"], rehearsal["for_scope_record"], rehearsal["not_for_scope_record"]),
                         ("rehearsal_solved", False, "validation_reports"))
        # With a tighter precision the worst case fits the bottle and the caution goes.
        with mock.patch.object(solver, "SLACK", (0.015, 0.015)), \
                mock.patch.object(solver, "FREE_TARGET_LIMIT", 7 / 64 + 0.015):
            tighter = solver.solve(pair.display, pair.recognition, rotation=90)
        self.assertEqual((tighter["status"], tighter["for_scope_record"], tighter["caution"]), ("solved", True, []))

    def test_the_worst_landing_error_on_one_axis(self):
        places = (0.5, 0.25, 0.75, 0.5, 0.5)
        # All five on their places, a line u = P: within +-0.03 for all five, 0.034 in the span and 0.068 at the
        # edge; with one target let go (up to the limit) 0.118 and 0.197; nothing consistent when two are far off.
        # (Each bound is rounded up: the reported number is never below the computed one.)
        self.assertEqual(solver.worst_landing([(p, p, 0.03, 0.03) for p in places], (0.0, 1.0)),
                         {"span": 0.0341, "edge": 0.0682, "unbounded": False})
        self.assertEqual(solver.worst_landing([(p, p, 0.03, solver.FREE_TARGET_LIMIT) for p in places], (0.0, 1.0)),
                         {"span": 0.1185, "edge": 0.1974, "unbounded": False})
        far = [(0.5, 0.5, 0.03, 0.14), (0.25, 0.05, 0.03, 0.14), (0.75, 0.95, 0.03, 0.14), (0.5, 0.2, 0.03, 0.14),
               (0.5, 0.8, 0.03, 0.14)]
        self.assertEqual(solver.worst_landing(far, (0.0, 1.0)), {"span": None, "edge": None, "unbounded": False})
        # Widths that reach the places' spacing (0.25) leave the set of mappings unbounded: said, never a number.
        self.assertEqual(solver.worst_landing([(p, p, 0.26, 0.26) for p in places], (0.0, 1.0)),
                         {"span": None, "edge": None, "unbounded": True})
        self.assertEqual(solver.worst_landing([(p, p, 0.25, 0.25) for p in places], (0.0, 1.0))["unbounded"], True)

    def test_a_run_that_lost_updates_or_ended_on_a_stop_is_solved_from_its_intact_segments(self):
        pair = Pair(FOOTPRINT, 90, noise=0.002, cycles=2)
        events = pair.display["segments"]["events"]
        damaged = copy.deepcopy(pair.display)
        damaged.update(complete=False, stops={"within_bound": False})
        found = damaged["segments"]["events"]
        found[0]["presented"] = found[0]["planned_updates"] - 1  # One update lost: still intact.
        found[1]["presented"] = found[1]["planned_updates"] - 3  # Three lost: skipped.
        found[2]["last_presented_ns"] = events[2]["first_presented_ns"] + 1_000_000_000  # Off the cadence: skipped.
        solved = solver.solve(damaged, pair.recognition, rotation=90)
        self.assertEqual(solved["status"], "solved")
        self.assertEqual(solved["segments_skipped"], [{"index": 2, "target": "left", "reason": "updates_missing"},
                                                      {"index": 3, "target": "right", "reason": "span_off_cadence"}])
        self.assertEqual(solved["display_notes"], ["display_not_complete", "stops_not_within_bound"])
        self.assertEqual({entry["target"]: entry["segments"] for entry in solved["targets"]},
                         {"centre": 2, "left": 1, "right": 1, "up": 2, "down": 2})
        # A run stopped after its first cycle's last segment was cut short: solved from what it has, and said so.
        stopped = copy.deepcopy(pair.display)
        stopped.update(status="stopped", complete=False)
        stopped["segments"]["events"] = stopped["segments"]["events"][:6]
        stopped["segments"]["events"][5].update(updates=4, presented=4)
        solved = solver.solve(stopped, pair.recognition, rotation=90)
        self.assertEqual((solved["status"], solved["display_notes"], solved["segments_skipped"]),
                         ("solved", ["display_not_complete", "display_stopped_early"],
                          [{"index": 6, "target": "centre", "reason": "updates_missing"}]))
        # When a target is left without an intact segment, the solve is refused by that target's name.
        lost = copy.deepcopy(pair.display)
        for event in lost["segments"]["events"]:
            if event["target"] == "up":
                event["presented"] = 0
        self.assertEqual(solver.solve(lost, pair.recognition, rotation=90)["refusals"], ["target_up_too_few_frames"])

    def test_segment_intact_is_the_planned_cadence_less_at_most_one_update(self):
        second = 1_000_000_000
        self.assertIsNone(solver.segment_intact(20, 20, int(3.8 * second)))
        self.assertIsNone(solver.segment_intact(20, 19, int(3.6 * second)))  # One lost at an end.
        self.assertEqual(solver.segment_intact(20, 18, int(3.8 * second)), "updates_missing")
        self.assertEqual(solver.segment_intact(20, 20, int(3.5 * second)), "span_off_cadence")
        self.assertEqual(solver.segment_intact(20, 20, int(4.1 * second)), "span_off_cadence")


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
                    # The terminal procedure's; the window's (part 2, with --camera-report) are tests/test_paired_window.py's.
                    if (args.synthetic_targets and not args.window)
                    or (args.solve_alignment and "window" not in args.solve_alignment[0].name)]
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
        # The guide's margins: 110 s, five cycles of 23 s with four stops; a camera run of 30 s from Start whose
        # reader is ready within 4 s records one whole cycle and a target's whole settled window.
        self.assertEqual((display.seconds, display.dwell_seconds, display.stop_seconds), (110, 4.0, 3.0))
        self.assertEqual((len(names), sum(kind == "stop" for kind, _ in plan)), (24, 4))
        cycle = 5 * display.dwell_seconds + display.stop_seconds
        settled = display.dwell_seconds - 0.2 - solver.SETTLE_SECONDS - solver.END_SECONDS
        self.assertGreaterEqual(guide.seconds - 4, cycle + settled)
        self.assertEqual((guide.script, guide.target_label, guide.allow_camera_input, guide.seconds, guide.rotation,
                          guide.region), ("targets", "bottle", True, 30, 90, "0.07,0.33,0.93,0.97"))
        self.assertEqual(guide.hold_start.name, guide.report.with_suffix(".go").name)  # The release file.
        self.assertEqual(solve.solve_alignment, [display.report, guide.report])
        self.assertEqual((solve.region, solve.rotation, solve.accept_validation_reports),
                         ("0.07,0.33,0.93,0.97", 90, False))
        # The documented region parses for both commands, and its rectangle holds the five likely bottle places.
        regions.Region(*regions.parse_region(guide.region), rotation=guide.rotation)
        # The operator's release names the window's hold file.
        import re
        released = re.findall(r"^\s*touch (\S+)$", hud_tests.GuideAndTemplateTests.GUIDE.read_text(), re.M)
        self.assertIn(str(guide.hold_start), released)


    def test_the_worked_staging_example_from_a_solution_parses_and_is_a_given_solution(self):
        # The panel's L-D4 staging command, which since L12's third review is the worked example staged from a
        # solution's ``given`` part (REGION and ALIGNMENT), through the staging tool's own parser and the
        # alignment's own check. The guide has no ``sh`` block any more: the example is the procedure's command.
        import re
        from scripts import stage_scope_record
        self.assertEqual(re.findall(r"```sh\n", hud_tests.GuideAndTemplateTests.GUIDE.read_text()), [])
        reader = type("Reader", (), {"GUIDE": hud_tests.GuideAndTemplateTests.GUIDE})()
        (args,) = [args for args in (stage_scope_record.build_parser().parse_args(arguments) for arguments in
                                     hud_tests.GuideAndTemplateTests.commands(reader, "scripts/stage_scope_record.py"))
                   if args.step == "L-D4" and args.layout == PANEL.layout_id]
        self.assertEqual((args.step, args.layout, args.presence_watch, args.region, args.rotation),
                         ("L-D4", PANEL.layout_id, "required", [0.07, 0.33, 0.93, 0.97], 90))
        alignment = ",".join(str(value) for value in args.alignment.values())
        self.assertEqual(camera_hud.parse_alignment(alignment), Alignment(**args.alignment))
        # It is the shape of a solution's ``given`` part: the same region string and an alignment string.
        pair = Pair(FOOTPRINT, 90, noise=0.002, cycles=1)
        solved = solver.solve(pair.display, pair.recognition, rotation=90, region=tuple(args.region))
        self.assertEqual(regions.parse_region(solved["given"]["region"]), tuple(args.region))
        self.assertEqual(len(solved["given"]["alignment"].split(",")), 5)


if __name__ == "__main__":
    unittest.main()
