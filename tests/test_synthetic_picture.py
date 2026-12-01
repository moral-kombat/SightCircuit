"""Work-order item L21: the canary's public picture on the box panel under its own step (L-D2), and its notice.

The owner's decision of 2026-11-28 ("Yes, record and notice (Recommended)"):
the canary, whose picture covers the middle of the view, runs under a one-run
scope record and a notice like every other displayed step, through the
observed-frame path with its deadlines. ``camera_hud --synthetic-picture``
does it; the still panel's real output is retired. Nothing here reaches a
device: the validation bridge, and a fixture checkout whose launches are
stopped.
"""
import contextlib
import io
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest import mock

from sightcircuit import gates
from sightcircuit.camera import confirmation
from sightcircuit.hud import still_panel
from sightcircuit.runtime import scope
from tests import test_camera_hud_command as hud_tests

ROOT = Path(__file__).resolve().parents[1]
HORSES = still_panel.SEED_DOWNLOADS / "darknet-horses.jpg"
RUNNABLE = hud_tests.RUNNABLE and HORSES.is_file()
NEEDS = hud_tests.NEEDS + " and the fetched seed images (scripts/evaluate_detectors.py --fetch)"
if hud_tests.NUMPY_CV2:
    from sightcircuit.commands import camera_hud
    from sightcircuit.hud import camera_stage, synthetic_picture, synthetic_rows
    from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
    from sightcircuit.hud.contract import HUD_CONFIG as STRIP
    from sightcircuit.hud.contract import MAX_DISPLAY_AGE_NS, config_digest
    from sightcircuit.observed_frames import ObservedFrameClient
    from sightcircuit.overlay import DEFAULT_BRIDGE
SECOND = 1_000_000_000
OWNER_SENTENCE = "The approval record is marked as used (run id, step, time and process id; no camera data)."


class NoticeTests(unittest.TestCase):
    """The picture's notice, and the owner's sentence in every display notice, sentence for sentence."""

    def test_the_picture_notice_is_pinned_sentence_for_sentence(self):
        sentences = [
            "camera_hud --synthetic-picture: shows a public test picture on a panel in the middle of the view in the "
            "headset, for the bounds shown below, and the picture is gone about a second after its updates stop, at "
            "the end or in any scheduled pause.",
            "The picture is opaque and covers the middle of the view, about 62 degrees wide, so the wearer sits for "
            "this run.",
            "It is a public test picture from the project's evaluation set and comes from no camera: no camera is "
            "opened by this command and nothing is detected.",
            "Nothing is saved but the report of counts, timings and which picture was shown, printed on this "
            "terminal and written to a file only if you named --report.",
            OWNER_SENTENCE,
            "Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks.",
            "Typing yes starts this one run; it is not an approval and creates no scope record."]
        self.assertEqual(confirmation.SYNTHETIC_PICTURE_NOTICE, " ".join(sentences))
        shown = io.StringIO()
        self.assertIsNone(confirmation.confirm_synthetic_rows(130, 5, stdin=hud_tests.Terminal(), output=shown,
                                                              notice=confirmation.SYNTHETIC_PICTURE_NOTICE,
                                                              picture="darknet-horses", stops=0))
        self.assertEqual(shown.getvalue(), confirmation.SYNTHETIC_PICTURE_NOTICE + "\nBounds: 130 seconds, 5 updates a "
                         "second, picture darknet-horses, 0 scheduled pauses, no camera.\nType yes to continue: ")

    def test_every_display_notice_carries_the_owners_sentence_directly_after_what_is_saved(self):
        # The owner's sentence (2026-11-28, with the process id since 2026-11-30), exactly, once, and right after the
        # sentence that says what is saved.
        saved = {"DISPLAY_NOTICE": "The command saves no image;", "BOX_DISPLAY_NOTICE": "The command saves no image;",
                 "SYNTHETIC_NOTICE": "Nothing is saved but", "SYNTHETIC_BOXES_NOTICE": "Nothing is saved but",
                 "SYNTHETIC_TARGETS_NOTICE": "Nothing is saved but", "SYNTHETIC_PICTURE_NOTICE": "Nothing is saved but"}
        for name, opening in saved.items():
            notice = getattr(confirmation, name)
            with self.subTest(notice=name):
                self.assertEqual(notice.count(OWNER_SENTENCE), 1)
                before, after = notice.split(OWNER_SENTENCE)
                self.assertTrue(before.endswith("written to a file only if you named --report. "), before[-60:])
                self.assertIn(opening, before.rsplit(". ", 2)[-2])
                self.assertTrue(after.startswith(" Stop with Ctrl-C at any passthrough change"))
        # The sentence is true of what the scope writes when a record verifies: the run id, the step and the time
        # (and the process id); nothing else, nothing from a camera.
        with tempfile.TemporaryDirectory() as directory:
            record = {"run_id": "a" * 32, "step": "L-D2"}
            self.assertIsNone(scope._consume(directory, record))
            import json
            entry = json.loads((Path(directory) / scope.LEDGER / f"{'a' * 32}.json").read_text())
            self.assertEqual(set(entry), {"run_id", "step", "consumed_utc", "process_id"})
            self.assertEqual((entry["run_id"], entry["step"]), ("a" * 32, "L-D2"))


@unittest.skipUnless(hud_tests.NUMPY_CV2, "Needs NumPy and OpenCV")
class PlanTests(unittest.TestCase):
    def test_the_step_its_bound_the_schedule_and_the_commands_longest_run(self):
        self.assertEqual(scope.STEPS["L-D2"], (scope.SYNTHETIC, 180))
        self.assertEqual((synthetic_picture.STEP, synthetic_picture.MAX_SECONDS, camera_hud.PICTURE_STEP,
                          camera_hud.MAX_PICTURE_SECONDS), ("L-D2", 180, "L-D2", 170))
        # The documented run: 130 s, no stop, 650 updates, at least the acceptance row's 600 over 120 s.
        self.assertEqual(synthetic_picture.picture_schedule(130, 0, 3.0), [("rows", 650)])
        self.assertEqual(synthetic_picture.picture_schedule(170, 0, 3.0), [("rows", 850)])
        self.assertEqual(synthetic_picture.picture_schedule(5, 1, 2.0), [("rows", 8), ("stop", 2.0), ("rows", 7)])
        for arguments, reason in (((171 + 10, 0, 3.0), "synthetic_picture_seconds_out_of_range"),
                                  ((0, 0, 3.0), "synthetic_picture_seconds_out_of_range"),
                                  ((130.0, 0, 3.0), "synthetic_picture_seconds_out_of_range"),
                                  ((130, 9, 3.0), "synthetic_rows_stops_out_of_range"),
                                  ((130, 1, 1.0), "synthetic_rows_stop_seconds_out_of_range"),
                                  ((3, 1, 2.0), "synthetic_rows_schedule_too_short")):
            with self.subTest(arguments=arguments), self.assertRaisesRegex(ValueError, f"^{reason}$"):
                synthetic_picture.picture_schedule(*arguments)
        # The rows' own bound is unchanged by the picture's.
        with self.assertRaisesRegex(ValueError, "synthetic_rows_seconds_out_of_range"):
            synthetic_rows.schedule(130, 0, 3.0)


@unittest.skipUnless(RUNNABLE, NEEDS)
class PictureBridgeTests(unittest.TestCase):
    """The picture through the validation bridge, end to end: nothing is displayed."""

    def driver(self, seconds=5, stops=1, **options):
        driver = synthetic_picture.SyntheticPicture(ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True,
                                                                        layout=PANEL),
                                                    seconds=seconds, stops=stops, stop_seconds=2.0, **options)
        sent, submit = [], driver.client.submit_observed

        def record(number, observed_ns, expires_ns, width, height, rgba, **more):
            sent.append((number, observed_ns, expires_ns, width, height, bytes(rgba)))
            return submit(number, observed_ns, expires_ns, width, height, rgba, **more)
        driver.client.submit_observed = record
        return driver, sent

    def test_a_tile_failure_with_the_stop_set_stays_an_error(self):
        # Python review of L23, item 2: the stop is set and the bridge then retires cleanly, but the driver's own
        # tile failed on frame 4, after frames were sent. That failure wins; the stop is still reported.
        driver, sent = self.driver()
        stop, tile = threading.Event(), driver._tile

        def failing(number):
            if number == 4:
                stop.set()
                raise RuntimeError("the tile failed on purpose")
            return tile(number)
        driver._tile = failing
        report = driver.run(stop)
        self.assertEqual((report["status"], report["reason"], report["error_type"], report["end"]["stop_requested"]),
                         ("error", "synthetic_rows_failed", "RuntimeError", True))
        self.assertIs(report["end"]["bridge_left_on_stop"], False)
        self.assertEqual(len(sent), 3)

    def test_the_picture_its_bytes_its_deadlines_its_presented_times_and_the_expiry_in_the_stop(self):
        driver, sent = self.driver()
        report = driver.run()
        camera_stage.check_report(report, synthetic_picture.REPORT_BLOCKS)
        self.assertEqual((report["report_kind"], report["status"], report["reason"], report["complete"],
                          report["validation_only"], report["camera_opened"], report["camera_derived"],
                          report["config"]["row"], report["config"]["hud_config_id"]),
                         ("camera_hud_synthetic_picture", "completed", "schedule", True, True, False, False,
                          "public_seed_picture", PANEL.layout_id))
        self.assertEqual({name: report[name] for name in gates.claims()}, hud_tests.ALL_CLOSED)
        updates, stops = report["updates"], report["stops"]
        self.assertEqual((updates["requested"], updates["submitted"], updates["acknowledged_presented"],
                          updates["replaced"], updates["acknowledged_refused"]), (15, 15, 15, 0, 0))
        # Every update is the seed picture as ``seed_tile`` builds it for the panel: a megabyte, the same bytes.
        rgba, source = still_panel.seed_tile(layout=PANEL)
        self.assertEqual(len(rgba), 512 * 512 * 4)
        self.assertEqual([item[0] for item in sent], list(range(1, 16)))
        for number, observed_ns, expires_ns, width, height, data in sent:
            self.assertEqual((width, height, expires_ns - observed_ns, data == rgba), (512, 512, MAX_DISPLAY_AGE_NS, True))
        final = report["bridge"]["final_report"]
        self.assertEqual((final["validation_layout"]["config_id"], final["validation_layout"]["width"],
                          final["validation_layout"]["height"], final["observed_frames_received"]),
                         (PANEL.layout_id, 512, 512, 15))
        # The stop: no frame, and the picture went down by the bridge's own expiry one second after its observation.
        self.assertEqual((stops["requested"], stops["reached"], stops["expired"]), (1, 1, 1))
        event, = stops["events"]
        self.assertEqual((event["last_frame_id"], event["expired"], event["deadline_after_observation_ms"]),
                         (8, True, 1000.0))
        # The presented times, in order of the updates, and the block that carries the first and the last.
        presented = driver.client.presented
        times = [presented[number]["presented_ns"] for number in sorted(presented)]
        self.assertEqual(sorted(presented), list(range(1, 16)))
        self.assertEqual(times, sorted(times))
        self.assertGreater(times[8] - times[7], 2 * SECOND - 0.3 * SECOND)  # The stop between the segments.
        picture = report["picture"]
        self.assertEqual({key: picture[key] for key in ("kind", "seed_id", "sha256", "fit", "picture_px",
                                                        "tile_sha256")},
                         {"kind": "public_seed_fixture", "seed_id": "darknet-horses", "sha256": source["sha256"],
                          "fit": "letterbox", "picture_px": source["picture_px"], "tile_sha256": source["tile_sha256"]})
        self.assertNotIn("present_labels", picture)  # The manifest's labels may nest alternatives: not reported.
        self.assertEqual((picture["layout_id"], picture["layout_sha256"], picture["opaque_picture"], picture["presented"],
                          picture["first_presented_ns"], picture["last_presented_ns"], picture["timebase"],
                          picture["basis"]),
                         (PANEL.layout_id, config_digest(PANEL), True, 15, times[0], times[-1],
                          camera_stage.HOST_CLOCK, "bridge_presented_ns"))
        anchor = picture["anchor"]
        self.assertTrue(type(anchor["monotonic_ns"]) is int and type(anchor["utc_ns"]) is int)
        self.assertGreaterEqual(anchor["monotonic_ns"], times[-1])
        self.assertTrue(set(synthetic_picture.PICTURE_KEYS) == set(picture))

    def test_every_image_of_the_committed_manifest_runs_end_to_end_and_its_report_holds(self):
        # The review of #130: ``darknet-dog``'s labels hold a nested list, which a report cannot carry, and the run
        # lost its report after the picture had been shown. Every image of the manifest, through the command's
        # function on the validation bridge: a complete run and a report that passes its checks.
        import json
        ids = [entry["id"] for entry in json.loads((ROOT / "evaluation/seed.json").read_text())["images"]]
        self.assertIn("darknet-dog", ids)
        for image_id in ids:
            with self.subTest(image_id=image_id):
                report = camera_hud.run_synthetic_rows(1, stops=0, validation_only=True, picture=True,
                                                       image_id=image_id, mode="validate")
                camera_stage.check_report(report, camera_hud.PICTURE_BLOCKS, camera_hud.MAX_REPORT_BYTES)
                self.assertEqual((report["status"], report["complete"], report["picture"]["seed_id"],
                                  report["picture"]["presented"], report["updates"]["acknowledged_presented"]),
                                 ("completed", True, image_id, 5, 5))
                self.assertEqual(report["picture"]["tile_sha256"],
                                 still_panel.seed_tile(image_id, layout=PANEL)[1]["tile_sha256"])

    def test_the_end_says_its_cause_the_clients_own_bound_or_the_bridges_failure(self):
        # A client that stops taking frames because its own output bound is over (real output only; here the flag
        # the writer sets is set by hand) and a bridge that failed with prose: each end is named.
        # The bound refuses update 5 itself; the bridge's failure is seen at the check before update 6.
        for cause, expected, submitted in (("bound", "output_bound_reached", 4), ("bridge", "overlay_bridge_failed", 5)):
            driver, _ = self.driver(seconds=4, stops=0)
            client, submit = driver.client, driver.client.submit_observed

            def failing(number, *rest, cause=cause, client=client, submit=submit, **more):
                if number == 5:
                    if cause == "bound":
                        client.output_bound_reached = True
                        return False
                    client._fail("Overlay bridge pipe closed")
                return submit(number, *rest, **more)
            client.submit_observed = failing
            with self.subTest(cause=cause):
                report = driver.run()
                self.assertEqual((report["status"], report["reason"], report["updates"]["submitted"]),
                                 ("error", expected, submitted))

    def test_a_frozen_driver_s_picture_is_taken_down_by_the_bridge_s_own_expiry(self):
        # The driver stops sending for 2.5 s after update 7 (it froze, nothing asked for a stop): the bridge takes
        # the picture down at that update's deadline, one second after its observation, by itself.
        driver, sent = self.driver(seconds=6, stops=0)
        tile = driver._tile

        def frozen(number):
            if number == 8:
                time.sleep(2.5)
            return tile(number)
        driver._tile = frozen
        report = driver.run()
        self.assertEqual((report["status"], report["stops"]["requested"]), ("completed", 0))
        expired = {event["frame_id"]: event for event in driver.client.expiry_events}
        self.assertIn(7, expired)
        event = expired[7]
        observed = next(observed for number, observed, *_ in sent if number == 7)
        self.assertEqual(event["deadline_ns"] - observed, MAX_DISPLAY_AGE_NS)
        noticed = event["observed_ns"] - event["deadline_ns"]
        self.assertGreaterEqual(noticed, 0)
        self.assertLess(noticed, SECOND // 2)  # Gone well within the next second, while the driver was still frozen.
        resumed = next(observed for number, observed, *_ in sent if number == 8)
        self.assertLess(event["observed_ns"], resumed)
        self.assertGreaterEqual(report["frame_expired"]["count"], 1)

    def test_an_unknown_or_tampered_seed_image_is_refused_before_anything_is_launched(self):
        launched = []
        real = ObservedFrameClient.start

        def start(client):
            launched.append(client)
            return real(client)
        with mock.patch.object(ObservedFrameClient, "start", start):
            for image_id in ("frame-still-1", "../../etc/passwd", "", None):
                with self.subTest(image_id=image_id):  # A named refusal with a report (finding 6 of L23).
                    report = camera_hud.run_synthetic_rows(5, stops=1, stop_seconds=2.0, validation_only=True,
                                                           picture=True, image_id=image_id, mode="validate")
                    self.assertEqual((report["status"], report["command"]["refusal"]),
                                     ("error", report["reason"]))
                    self.assertIn("seed_manifest", report["reason"])
                    self.assertEqual(launched, [])
            with tempfile.TemporaryDirectory() as directory:
                (Path(directory) / HORSES.name).write_bytes(HORSES.read_bytes() + b"\0")
                client = ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True, layout=PANEL)
                with self.assertRaisesRegex(ValueError, "still_panel_seed_image_digest_mismatch"):
                    synthetic_picture.SyntheticPicture(client, seconds=5, directory=directory)
                with self.assertRaisesRegex(FileNotFoundError, "still_panel_seed_image_missing"):
                    synthetic_picture.SyntheticPicture(client, seconds=5, directory=Path(directory) / "absent")
                self.assertIsNone(client.process)
        self.assertEqual(launched, [])
        # Only for a client that names the panel: the strip's bridge is never launched with this picture.
        with self.assertRaisesRegex(ValueError, "^synthetic_picture_client_layout_mismatch$"):
            synthetic_picture.SyntheticPicture(ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True), seconds=5)
        # The picture and nothing else: no option names pixels, a path, a source or a device.
        with self.assertRaises(TypeError):
            synthetic_picture.SyntheticPicture(ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True, layout=PANEL),
                                               seconds=5, rgba=b"\0" * (512 * 512 * 4))


@unittest.skipUnless(RUNNABLE, NEEDS)
class PictureScopeTests(hud_tests.DeviceModeCase):
    """The L-D2 record runs the picture and nothing else; no other step's record runs the picture."""

    def scope_for(self, path, step, layout=None, seconds=30):
        return scope.RunScope(path, self.path, runner="camera_hud", step=step, source=scope.SYNTHETIC, seconds=seconds,
                              hud_config=STRIP if layout is None else layout)

    def test_the_l_d2_record_is_accepted_for_the_picture_and_every_crossing_is_refused_by_name(self):
        l_d2, l_d2_record = self.staged("L-D2", hud_config=PANEL)
        self.assertEqual((l_d2_record["step"], l_d2_record["source"], l_d2_record["hud_config_id"],
                          l_d2_record["max_seconds"], l_d2_record["region"], l_d2_record["alignment"],
                          l_d2_record["presence_watch"]), ("L-D2", "synthetic", PANEL.layout_id, 180, None, None, False))
        picture = dict(picture=True, mode="synthetic_picture")
        targets = dict(targets=True, dwell_seconds=3.0, mode="synthetic_targets")
        boxes = dict(boxes=True, mode="synthetic_boxes")
        # Refused by the record: each driver asks its own step of another step's record.
        by_record = (
            ("the L-D2 record for the synthetic boxes", boxes, self.scope_for(l_d2, "L-D3", PANEL)),
            ("the L-D2 record for the targets", targets, self.scope_for(l_d2, "B4", PANEL)),
            ("a strip L-D2 record for the synthetic rows", {}, self.scope_for(self.staged("L-D2")[0], "L-D3")),
            ("the panel's L-D3 record for the picture", picture,
             self.scope_for(self.staged("L-D3", hud_config=PANEL)[0], "L-D2", PANEL)),
            ("the B4 record for the picture", picture, self.scope_for(self.staged("B4", hud_config=PANEL)[0], "L-D2",
                                                                      PANEL)))
        # Refused by the driver: a scope asking another step than the driver's, whatever its record says.
        by_driver = (
            ("the boxes asked under L-D2 with the L-D2 record", boxes, self.scope_for(l_d2, "L-D2", PANEL)),
            ("the targets asked under L-D2 with the L-D2 record", targets, self.scope_for(l_d2, "L-D2", PANEL)),
            ("the rows asked under L-D2 with a strip L-D2 record", {}, self.scope_for(self.staged("L-D2")[0], "L-D2")),
            ("the picture asked under L-D3 with the panel's L-D3 record", picture,
             self.scope_for(self.staged("L-D3", hud_config=PANEL)[0], "L-D3", PANEL)),
            ("the picture asked under B4 with the B4 record", picture,
             self.scope_for(self.staged("B4", hud_config=PANEL)[0], "B4", PANEL)))
        for cases, refusal in ((by_record, "scope_step_mismatch"), (by_driver, "synthetic_scope_not_for_this_step")):
            for name, options, run_scope in cases:
                with self.subTest(case=name), self.launches() as seen:
                    report = camera_hud.run_synthetic_rows(20, stops=1, stop_seconds=2.0, run_scope=run_scope,
                                                           confirmed=True, **options)
                    self.assertEqual((report["status"], report["command"]["refusal"]), ("refused", refusal))
                    self.assertEqual((seen, run_scope.consumed, report["scope_record"]["consumed"],
                                      report["updates"]["submitted"]), ([], False, False, 0))
                    if refusal == "synthetic_scope_not_for_this_step":  # Refused before the record was read.
                        self.assertIsNone(run_scope.record)
        self.assertEqual(self.ledger(), [])
        # The camera steps: a camera step's scope never takes the L-D2 record (nor could it ask for L-D2, whose
        # source is synthetic), and the picture's scope never takes a camera record.
        camera = scope.RunScope(l_d2, self.path, runner="camera_hud", step="L-D4", source=scope.CAMERA_LEFT,
                                seconds=10, hud_config=PANEL, region=[0.0, 0.0, 1.0, 1.0], rotation=0,
                                alignment={"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0},
                                presence_watch=True)
        self.assert_scope_refused(camera, "scope_step_mismatch")
        self.assert_scope_refused(scope.RunScope(l_d2, self.path, runner="camera_hud", step="L-D2",
                                                 source=scope.CAMERA_LEFT, seconds=10, hud_config=PANEL,
                                                 presence_watch=True), "scope_step_source_mismatch")
        l_d4, _ = self.staged("L-D4", hud_config=PANEL,
                              alignment={"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0})
        with self.launches() as seen:
            report = camera_hud.run_synthetic_rows(20, stops=1, stop_seconds=2.0, confirmed=True,
                                                   run_scope=self.scope_for(l_d4, "L-D2", PANEL), **picture)
        self.assertEqual((report["status"], report["command"]["refusal"], seen), ("refused", "scope_step_mismatch", []))
        self.assertEqual(self.ledger(), [])
        # Accepted: the L-D2 record verifies for the picture and is spent, and the bridge is launched for the panel
        # (the launch is stopped here: nothing reaches a runtime).
        run_scope = self.scope_for(l_d2, "L-D2", PANEL, seconds=130 + camera_hud.SYNTHETIC_ALLOWANCE_SECONDS)
        with self.launches(stop="launch_stopped_by_test") as seen:
            report = camera_hud.run_synthetic_rows(130, stops=0, run_scope=run_scope, confirmed=True, **picture)
        self.assertEqual((report["scope_record"]["status"], report["scope_record"]["step"], run_scope.consumed,
                          len(self.ledger())), ("revoked", "L-D2", True, 1))
        (argv, _), = seen
        self.assertIn("--fixed-hud", argv)
        self.assertIn(PANEL.layout_id, argv)
        self.assertEqual((report["status"], report["updates"]["submitted"]), ("error", 0))
        camera_stage.check_report(report, camera_hud.PICTURE_BLOCKS, camera_hud.MAX_REPORT_BYTES)

    def assert_scope_refused(self, run_scope, reason):
        self.assertIs(run_scope.permit(scope.HUD_OUTPUT), False)
        self.assertEqual((run_scope.refusal, run_scope.consumed), (reason, False))

    def test_through_the_command_line_each_record_runs_only_its_own_step(self):
        l_d2, _ = self.staged("L-D2", hud_config=PANEL)
        l_d3, _ = self.staged("L-D3", hud_config=PANEL)
        b4, _ = self.staged("B4", hud_config=PANEL)
        alignment = {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0}
        l_d4, _ = self.staged("L-D4", hud_config=PANEL, alignment=alignment)
        picture = ["--synthetic-picture"]
        cases = ((picture, l_d3, "camera_hud_synthetic_picture", "L-D2"),
                 (picture, b4, "camera_hud_synthetic_picture", "L-D2"),
                 (picture, l_d4, "camera_hud_synthetic_picture", "L-D2"),
                 (["--synthetic-targets", "--dwell-seconds", "3"], l_d2, "camera_hud_synthetic_targets", "B4"),
                 (["--synthetic-boxes", "--stops", "1", "--stop-seconds", "2"], l_d2, "camera_hud_synthetic_boxes",
                  "L-D3"),
                 (["--synthetic-rows", "--stops", "1", "--stop-seconds", "2"], l_d2, "camera_hud_synthetic_rows",
                  "L-D3"))
        for mode, record, kind, step in cases:
            terminal = hud_tests.Terminal()
            arguments = [*mode, "--allow-hud-output", "--scope-record", record, "--manifest", self.path,
                         "--seconds", "30"]
            with self.subTest(mode=mode[0], record=Path(record).name), self.launches() as seen:
                code, report, shown = hud_tests.run_main(arguments, terminal)
                self.assertEqual((code, terminal.asked, seen, report["report_kind"], report["command"]["refusal"],
                                  report["scope_record"]["requested_step"], report["scope_record"]["consumed"]),
                                 (1, 1, [], kind, "scope_step_mismatch", step, False))
                if mode == picture:
                    self.assertIn(confirmation.SYNTHETIC_PICTURE_NOTICE, shown)
        # A camera run on the panel under the L-D2 record: refused by the record, unspent.
        terminal = hud_tests.Terminal()
        # The camera mode loads its detector before the record is read: a stand-in here, so the case needs no model.
        with self.launches() as seen, mock.patch.object(camera_hud, "create_detector",
                                                        return_value=camera_hud.ValidationDetector()):
            code, report, shown = hud_tests.run_main(
                ["--camera", "--allow-camera-input", "--allow-hud-output", "--seconds", "3", "--step", "L-D4",
                 "--layout", PANEL.layout_id, "--alignment", "1,1,0,0,0", "--scope-record", l_d2,
                 "--manifest", self.path], terminal)
        self.assertEqual((code, seen, report["command"]["refusal"], report["scope_record"]["consumed"]),
                         (1, [], "scope_step_mismatch", False))
        self.assertEqual(self.ledger(), [])
        # What the command line refuses before it asks anything, the record unread.
        base = ["--synthetic-picture", "--allow-hud-output", "--scope-record", l_d2, "--manifest", self.path]
        for extra, said in ((["--seconds", "171"], "--seconds must be 1..170 for --synthetic-picture"),
                            # The record does not name a picture: no option chooses another (finding 7 of L23).
                            (["--seconds", "30", "--image-id", "darknet-person"], "unrecognized arguments: --image-id"),
                            (["--seconds", "30", "--dwell-seconds", "4"], "--dwell-seconds belongs to --synthetic-targets"),
                            (["--seconds", "30", "--layout", PANEL.layout_id], "takes no camera arguments"),
                            (["--seconds", "30", "--step", "L-D4"], "takes no camera arguments"),
                            (["--seconds", "3", "--stops", "1"], "synthetic_rows_schedule_too_short")):
            terminal = hud_tests.Terminal()
            with self.subTest(extra=extra), self.launches() as seen:
                code, report, shown = hud_tests.run_main([*base, *extra], terminal)
                self.assertEqual((code, report, terminal.asked, seen), (2, None, 0, []))
                self.assertIn(said, shown)
        for arguments, said in (
                (["--synthetic-boxes", "--allow-hud-output", "--scope-record", l_d3, "--manifest", self.path,
                  "--seconds", "20", "--image-id", "darknet-horses"], "unrecognized arguments: --image-id"),
                (["--validate", "--image-id", "darknet-horses"], "unrecognized arguments: --image-id"),
                (["--step", "L-D2", "--camera"], "invalid choice")):
            code, _, shown = hud_tests.run_main(arguments)
            with self.subTest(arguments=arguments[0]):
                self.assertEqual(code, 2)
                self.assertIn(said, shown)
        self.assertEqual(self.ledger(), [])
        # The whole report path runs before the notice: a picture block the report would refuse at the end is
        # refused here, before the operator is asked anything and before the record is read.
        with mock.patch.object(synthetic_picture.SyntheticPicture, "_blocks",
                               lambda driver, withheld: {"picture": {"seed_id": ["nested", ["labels"]]}}):
            terminal = hud_tests.Terminal()
            with self.launches() as seen:
                code, report, shown = hud_tests.run_main([*base, "--seconds", "30"], terminal)
            self.assertEqual((code, report, terminal.asked, seen), (2, None, 0, []))
            self.assertIn("camera_hud_report_field_invalid", shown)
        # The bounds line names the picture and the stops.
        terminal = hud_tests.Terminal(answer="no\n")
        code, report, shown = hud_tests.run_main([*base, "--seconds", "30", "--stops", "1"], terminal)
        self.assertIn("Bounds: 30 seconds, 5 updates a second, picture darknet-horses, 1 scheduled pause, no camera.",
                      shown)
        self.assertEqual((code, report["command"]["refusal"]), (1, "confirmation_declined"))
        self.assertEqual(self.ledger(), [])
        # A picture that changes between the command's check and the run's own (after the typed yes): a named
        # refusal with a report, nothing launched and the record unspent (finding 6 of L23).
        real, made = synthetic_picture.SyntheticPicture, []

        def changed(*arguments, **options):
            made.append(options.get("image_id"))
            if len(made) > 1:
                raise ValueError("still_panel_seed_image_digest_mismatch")
            return real(*arguments, **options)
        terminal = hud_tests.Terminal()
        with self.launches() as seen, mock.patch.object(synthetic_picture, "SyntheticPicture", side_effect=changed):
            code, report, shown = hud_tests.run_main([*base, "--seconds", "30"], terminal)
        self.assertEqual((code, report["status"], report["reason"], report["command"]["refusal"], seen, len(made)),
                         (1, "error", "still_panel_seed_image_digest_mismatch",
                          "still_panel_seed_image_digest_mismatch", [], 2), shown)
        self.assertEqual(terminal.asked, 1)
        self.assertEqual(self.ledger(), [])

    def test_the_staging_tool_refuses_an_l_d2_record_for_the_strip(self):
        from scripts import stage_scope_record
        out = self.out / "scope-L-D2-strip.json"
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            code = stage_scope_record.main(["--step", "L-D2", "--layout", STRIP.layout_id, "--approval", "A-1",
                                            "--valid-minutes", "10", "--checkpoint-manifest", str(self.path),
                                            "--out", str(out)])
        self.assertEqual((code, out.exists()), (1, False))
        self.assertIn("scope_step_layout_mismatch", error.getvalue())


@unittest.skipUnless(hud_tests.RUNNABLE, hud_tests.NEEDS)
class DocumentedCommandTests(unittest.TestCase):
    """The picture's staging and run commands in the camera HUD guide, through the real parsers."""

    def test_the_staging_and_the_display_commands_parse_and_agree(self):
        commands = hud_tests.GuideAndTemplateTests.commands
        reader = type("Reader", (), {"GUIDE": hud_tests.GuideAndTemplateTests.GUIDE})()
        from scripts import stage_scope_record
        staged = [args for args in (stage_scope_record.build_parser().parse_args(arguments)
                                    for arguments in commands(reader, "scripts/stage_scope_record.py"))
                  if args.step == "L-D2"]
        displays = [args for args in (camera_hud.build_parser().parse_args(arguments)
                                      for arguments in commands(reader, "scripts/camera_hud.py"))
                    if args.synthetic_picture and not args.window]  # The window's: tests/test_paired_window.py.
        (stage,), (display,) = staged, displays
        self.assertEqual((stage.layout, stage.region, stage.rotation, stage.alignment, stage.presence_watch,
                          stage.max_seconds, stage.valid_minutes),
                         (PANEL.layout_id, None, None, None, None, None, 60))
        self.assertTrue(display.allow_hud_output)
        self.assertEqual(display.scope_record.name, stage.out.name)
        self.assertEqual((display.seconds, display.stops, display.stop_seconds), (130, None, None))
        self.assertFalse(hasattr(display, "image_id"))  # The one documented picture: no option chooses another.
        self.assertLessEqual(display.seconds + camera_hud.SYNTHETIC_ALLOWANCE_SECONDS, scope.STEPS["L-D2"][1])
        # The acceptance row: at least 600 acknowledged updates over at least 120 s.
        plan = synthetic_picture.picture_schedule(display.seconds, 0, 3.0)
        updates = sum(value for kind, value in plan if kind == "rows")
        self.assertGreaterEqual(updates, 600)
        self.assertGreaterEqual(updates / synthetic_rows.UPDATE_HZ, 120)
        self.assertTrue(display.report.stem.endswith("-panel"))
        # The preparation: the seed images are fetched, checksum-pinned, before the step.
        self.assertIn("scripts/evaluate_detectors.py --fetch", hud_tests.GuideAndTemplateTests.GUIDE.read_text())


if __name__ == "__main__":
    unittest.main()
