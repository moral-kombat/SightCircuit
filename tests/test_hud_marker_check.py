"""Marker-only expiry/control tests: generated pixels, no OpenVR session."""
import contextlib
import io
import json
import os
from pathlib import Path
import queue
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch

from scripts import hud_marker_check as marker
from sightcircuit.hud import HUD_CONFIG, contract
from sightcircuit.hud import marker as marker_client
from sightcircuit.overlay import DEFAULT_BRIDGE, OverlayClient, bridge_closed_cleanly

ROOT = Path(__file__).resolve().parents[1]


class MarkerGateTests(unittest.TestCase):
    def test_policy_failure_retains_native_evidence_and_truthful_resource_cleanup(self):
        native = {"mode": "--validate-calibration-marker", "status": "validated_marker", "exit_code": 0,
                  "cleanup_ok": True, "marker": {"visible_in_dashboard": False}}
        bridge = {"worker_reaped": True, "worker_exit_code": 0, "transport_threads_stopped": True,
                  "forced_termination": False, "error": None, "native_report": native}
        client = Mock(mode="--validate-calibration-marker")
        client.process.poll.return_value = 0
        client.close.return_value = bridge
        # The worker's function runs in this process, which goes on after it: the stop it arms is an event
        # here, not the process's stop relay, whose thread and wakeup descriptor would outlive the test.
        with patch.object(marker, "MarkerClient", return_value=client), \
                patch.object(marker, "stop_on_signals", return_value=threading.Event()) as armed, \
                contextlib.redirect_stderr(io.StringIO()):
            report = marker.worker({"seconds": 1, "validation_only": True})
        armed.assert_called_once_with()
        self.assertEqual(report["status"], "native_failed")
        self.assertEqual(report["exit_code"], 1)
        self.assertEqual(report["reason"], "invalid_marker_visibility_evidence")
        self.assertTrue(report["cleanup_ok"])
        self.assertEqual(report["bridge"]["native_report"], native)

    def test_validation_never_claims_runtime_visibility(self):
        native = {"marker": {"visible_in_dashboard": True}, "overlay_shown_event_seen": False,
                  "overlay_hidden_event_seen": False,
                  "visibility_after_submit": {"scope": "runtime_queries_not_physical_visibility", "sampled": False,
                                               "api_visible": None, "dashboard_visible": None, "visible_in_dashboard": None}}
        marker.validate_visibility_evidence(native, True)
        for key in ("api_visible", "dashboard_visible", "visible_in_dashboard"):
            changed = json.loads(json.dumps(native))
            changed["visibility_after_submit"][key] = True
            with self.subTest(key=key), self.assertRaises(ValueError):
                marker.validate_visibility_evidence(changed, True)
        native["overlay_shown_event_seen"] = True
        with self.assertRaises(ValueError):
            marker.validate_visibility_evidence(native, True)

    def test_real_visibility_policy_is_required_but_api_visibility_is_not_physical_proof(self):
        native = {"marker": {"visible_in_dashboard": True}, "overlay_shown_event_seen": True,
                  "overlay_hidden_event_seen": False,
                  "visibility_after_submit": {"scope": "runtime_queries_not_physical_visibility", "sampled": True,
                                               "api_visible": False, "dashboard_visible": True, "visible_in_dashboard": True}}
        marker.validate_visibility_evidence(native, False)
        for change in (lambda n: n["marker"].update(visible_in_dashboard=False),
                       lambda n: n["visibility_after_submit"].update(visible_in_dashboard=False),
                       lambda n: n["visibility_after_submit"].update(sampled=False),
                       lambda n: n["visibility_after_submit"].update(api_visible=None)):
            changed = json.loads(json.dumps(native))
            change(changed)
            with self.assertRaises(ValueError):
                marker.validate_visibility_evidence(changed, False)

    def test_default_and_incomplete_opt_ins_never_launch(self):
        with patch.object(marker, "supervise") as supervise, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(marker.main([]), 3)
        supervise.assert_not_called()
        for args in (["--calibrate"], ["--allow-calibration-output"],
                     ["--validate", "--allow-calibration-output"], ["--validate", "--seconds", "21"]):
            with self.subTest(args=args), patch.object(marker, "supervise") as supervise, \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                marker.main(args)
            supervise.assert_not_called()

    def test_the_calibration_output_is_retired_and_refused_by_name_before_anything_starts(self):
        # Work-order item L24: --calibrate, with or without its opt-in, is refused by name at the argument check;
        # no worker, no supervisor and no bridge.
        self.assertEqual(marker_client.CALIBRATION_OUTPUT_REFUSAL, "hud_marker_calibration_output_retired")
        for args in (["--calibrate", "--allow-calibration-output"], ["--calibrate"], ["--allow-calibration-output"],
                     ["--calibrate", "--allow-calibration-output", "--seconds", "20"]):
            stderr = io.StringIO()
            with self.subTest(args=args), patch.object(marker, "supervise") as supervise, \
                    patch.object(marker_client.subprocess, "Popen") as popen, contextlib.redirect_stderr(stderr), \
                    self.assertRaises(SystemExit) as raised:
                marker.main(args)
            self.assertEqual(raised.exception.code, 2)
            self.assertIn(marker_client.CALIBRATION_OUTPUT_REFUSAL, stderr.getvalue())
            supervise.assert_not_called()
            popen.assert_not_called()
        # The worker refuses a real-output option before any client exists, whatever opt-in it carries.
        for options in ({"seconds": 20, "validation_only": False},
                        {"seconds": 20, "validation_only": False, "allow_calibration_output": True}):
            with self.subTest(options=options), patch.object(marker, "MarkerClient") as client, \
                    patch.object(marker, "stop_on_signals") as signals, \
                    self.assertRaisesRegex(ValueError, f"^{marker_client.CALIBRATION_OUTPUT_REFUSAL}$"):
                marker.worker(options)
            client.assert_not_called()
            signals.assert_not_called()

    def test_maximum_budget_and_validation_forwarding_without_execution(self):
        with patch.object(marker, "supervise", return_value=marker.new_report()) as supervised, \
                contextlib.redirect_stdout(io.StringIO()):
            marker.main(["--validate", "--seconds", "20"])
        call = supervised.call_args
        options = json.loads(call.args[0][-1])
        self.assertEqual(call.args[2], 32)
        self.assertEqual(options, {"seconds": 20, "validation_only": True})
        self.assertTrue(call.kwargs["descendants"])

    def test_client_refuses_real_output_by_name_and_never_starts_image_writer(self):
        # Work-order item L24: whatever the opt-in, a real-output client is refused before the build check and
        # before any process; the validation client launches the validation marker mode only.
        for allow in (False, True):
            client = marker.MarkerClient(validation_only=False)
            with self.subTest(allow=allow), patch.object(marker_client.subprocess, "Popen") as popen, \
                    patch.object(marker.MarkerClient, "check_built") as built, \
                    self.assertRaisesRegex(ValueError, f"^{marker_client.CALIBRATION_OUTPUT_REFUSAL}$"):
                client.start_marker(20, threading.Event(), allow_calibration_output=allow)
            popen.assert_not_called()
            built.assert_not_called()
            self.assertIsNone(client.process)
        client = marker.MarkerClient(validation_only=True)
        client.ready.set()
        client.acknowledged = True
        with patch.object(Path, "is_file", return_value=True), patch.object(marker_client.os, "access", return_value=True), \
                patch.object(marker_client.subprocess, "Popen") as popen, patch.object(marker_client.threading, "Thread"):
            client.start_marker(20, threading.Event(), allow_calibration_output=True)
        self.assertEqual(popen.call_args.args[0][1:], ["--validate-calibration-marker", "--seconds", "20"])
        self.assertIsNone(client.writer)

    def test_production_hud_gate_remains_closed(self):
        client = OverlayClient(validation_only=False)
        with self.assertRaises(ValueError):
            client.freeze_settings(client.settings)
        self.assertIsNone(client.process)


def reap(client):
    """Failure-only recovery: never leave a marker helper running after a test."""
    if client.process is not None and client.process.poll() is None:
        client.process.kill()
        client.process.wait(timeout=3)


@unittest.skipUnless(os.name == "posix", "Executable local helper fixtures")
class MarkerStartupAndStopTests(unittest.TestCase):
    """Local helper processes stand in for the bridge; none ends on stdin's close, like marker mode."""

    def fake_bridge(self, *, ready):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        binary = Path(temporary.name) / "fake-marker-bridge"
        announce = {"event": "ready", "validation_only": True, "runtime_initialized": False}
        binary.write_text(f"#!{sys.executable}\nimport json, time\n" +
                          (f"print({json.dumps(announce)!r}, flush=True)\n" if ready else "") +
                          "time.sleep(30)\n")
        binary.chmod(0o700)
        client = marker.MarkerClient(binary, validation_only=True)
        self.addCleanup(reap, client)
        return client

    def assert_escalated(self, report):
        self.assertTrue(report["stop_requested"], report)
        self.assertTrue(report["escalated"])
        self.assertTrue(report["forced_termination"])
        self.assertTrue(report["worker_reaped"])
        self.assertEqual(report["worker_exit_code"], -signal.SIGTERM)
        self.assertFalse(report["cleanup_confirmed"])
        self.assertFalse(bridge_closed_cleanly(report))
        self.assertFalse(report["physical_display_recovery_verified"])

    def test_cancellation_before_startup_never_launches_the_bridge(self):
        stop = threading.Event()
        stop.set()
        client = marker.MarkerClient(validation_only=True)
        with patch.object(Path, "is_file", return_value=True), patch.object(marker_client.os, "access", return_value=True), \
                patch.object(marker_client.subprocess, "Popen") as popen, \
                patch.object(marker_client.threading, "Thread"), self.assertRaises(InterruptedError) as raised:
            client.start_marker(1, stop)
        popen.assert_not_called()
        self.assertEqual(str(raised.exception), "cancelled_before_marker_startup")
        self.assertIsNone(client.process)
        report = client.close()
        self.assertFalse(report["stop_requested"])
        self.assertFalse(report["escalated"])
        self.assertFalse(report["cleanup_confirmed"])

    def test_cancellation_during_startup_is_prompt_and_escalates_without_waiting(self):
        client = self.fake_bridge(ready=False)
        stop = threading.Event()
        timer = threading.Timer(.2, stop.set)
        timer.start()
        self.addCleanup(timer.cancel)
        started = time.monotonic()
        with self.assertRaisesRegex(InterruptedError, "cancelled_during_marker_startup"):
            client.start_marker(1, stop)
        self.assertLess(time.monotonic() - started, 2)  # Not the ready timeout.
        closing = time.monotonic()
        report = client.close()
        self.assertLess(time.monotonic() - closing, 1.5)  # Cancellation skips the cooperative wait.
        self.assert_escalated(report)

    def test_ready_timeout_escalates_at_once_and_reports_forced(self):
        # A bridge that missed its ready line may still be initializing; a
        # grace wait would let it show the marker after the run had failed.
        client = self.fake_bridge(ready=False)
        started = time.monotonic()
        with patch.object(marker_client, "READY_TIMEOUT_SECONDS", .3), \
                patch.object(marker_client, "STOP_GRACE_SECONDS", 5):
            with self.assertRaisesRegex(RuntimeError, "marker_ready_timeout"):
                client.start_marker(1, threading.Event())
            self.assertLess(time.monotonic() - started, 2)
            closing = time.monotonic()
            report = client.close()
        self.assertLess(time.monotonic() - closing, 1.5)  # No STOP_GRACE_SECONDS wait.
        self.assert_escalated(report)

    def test_connect_watchdog_report_names_the_stop_before_the_ready_wait_and_is_not_forced(self):
        # The bridge's connect watchdog (BRIDGE_CONNECT_BUDGET_SECONDS) writes one prepared error line
        # and exits 124 without cleanup; it fires inside the client's ready wait, so the client raises
        # the bridge's own reason instead of marker_ready_timeout, and escalates nothing.
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        binary = Path(temporary.name) / "fake-marker-bridge"
        final = {"event": "error", "status": "error", "error": "watchdog_expired:connect",
                 "mode": "--validate-calibration-marker",
                 "watchdog_phase": "connect", "watchdog_seconds": contract.BRIDGE_CONNECT_BUDGET_SECONDS,
                 "exit_code": 124, "cleanup_ok": False, "cleanup_skipped_by_watchdog": True,
                 "runtime_initialized": None, "physical_display_recovery_verified": False,
                 "report_kind": "sightcircuit_overlay_bridge", "schema_version": 1}
        binary.write_text(f"#!{sys.executable}\nimport json, os, time\ntime.sleep(.3)\n"
                          f"print({json.dumps(final)!r}, flush=True)\nos._exit(124)\n")
        binary.chmod(0o700)
        self.assertGreater(marker_client.READY_TIMEOUT_SECONDS, contract.BRIDGE_CONNECT_BUDGET_SECONDS)
        client = marker.MarkerClient(binary, validation_only=True)  # Real output is retired (L24); the client is the same.
        self.addCleanup(reap, client)
        started = time.monotonic()
        with self.assertRaisesRegex(RuntimeError, "^watchdog_expired:connect$"):
            client.start_marker(20, threading.Event())
        self.assertLess(time.monotonic() - started, marker_client.READY_TIMEOUT_SECONDS)
        report = client.close()
        self.assertFalse(report["forced_termination"], report)
        self.assertFalse(report["escalated"])
        self.assertEqual(report["worker_exit_code"], 124)
        self.assertEqual(report["native_report"]["error"], "watchdog_expired:connect")
        self.assertFalse(report["cleanup_confirmed"])
        self.assertFalse(bridge_closed_cleanly(report))

    def test_check_built_is_the_preparation_check_start_marker_applies(self):
        absent = marker.MarkerClient(Path(tempfile.gettempdir()) / "absent-sightcircuit-bridge", validation_only=True)
        with self.assertRaisesRegex(RuntimeError, "native_marker_bridge_not_built"):
            absent.check_built()
        with patch.object(marker_client.subprocess, "Popen") as popen, \
                self.assertRaisesRegex(RuntimeError, "native_marker_bridge_not_built"):
            absent.start_marker(1, threading.Event())
        popen.assert_not_called()
        self.assertIsNone(absent.process)
        if DEFAULT_BRIDGE.is_file():
            marker.MarkerClient(validation_only=True).check_built()

    def test_startup_error_after_the_final_report_gets_the_grace_to_exit(self):
        # Native startup failed and already sent its final report, so it is
        # exiting: the bounded grace avoids a spurious forced termination.
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        binary = Path(temporary.name) / "fake-marker-bridge"
        final = {"event": "error", "error": "fixture_startup_failed", "status": "error",
                 "exit_code": 1, "cleanup_ok": True}
        binary.write_text(f"#!{sys.executable}\nimport json, os, time\n"
                          f"print({json.dumps(final)!r}, flush=True)\n"
                          "os.close(1)\ntime.sleep(.3)\nos._exit(1)\n")
        binary.chmod(0o700)
        client = marker.MarkerClient(binary, validation_only=True)
        self.addCleanup(reap, client)
        with patch.object(marker_client, "STOP_GRACE_SECONDS", 5):
            with self.assertRaisesRegex(RuntimeError, "fixture_startup_failed"):
                client.start_marker(1, threading.Event())
            report = client.close()
        self.assertFalse(report["forced_termination"], report)
        self.assertFalse(report["escalated"])
        self.assertEqual(report["worker_exit_code"], 1)
        self.assertFalse(report["cleanup_confirmed"])
        self.assertFalse(bridge_closed_cleanly(report))

    def test_bridge_overrunning_its_own_deadline_is_escalated_and_reported_forced(self):
        client = self.fake_bridge(ready=True)
        with patch.object(marker_client, "STOP_GRACE_SECONDS", .2):
            client.start_marker(1, threading.Event())
            closing = time.monotonic()
            report = client.close()
        elapsed = time.monotonic() - closing
        self.assertGreater(elapsed, .9)  # Waited for the one-second marker deadline first.
        self.assertLess(elapsed, 3)
        self.assert_escalated(report)


@unittest.skipUnless(sys.platform.startswith("linux") and DEFAULT_BRIDGE.is_file(), "Linux native bridge required")
class MarkerNativeTests(unittest.TestCase):
    def launch(self, *arguments):
        process = subprocess.Popen([str(DEFAULT_BRIDGE), *arguments], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.close_process, process)
        events = queue.Queue()
        def read():
            for line in process.stdout:
                events.put(json.loads(line))
        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        return process, events

    def close_process(self, process):
        if process.poll() is None:
            process.kill()
        process.wait(timeout=3)
        for stream in (process.stdin, process.stdout, process.stderr):
            stream.close()

    def final(self, process, events):
        while True:
            report = events.get(timeout=5)
            if "exit_code" in report:
                break
        self.assertEqual(process.wait(timeout=3), report["exit_code"])
        return report

    def test_native_generated_marker_deadline_bounds_opacity_and_config(self):
        process, events = self.launch("--validate-calibration-marker", "--seconds", "1")
        ready = events.get(timeout=3)
        self.assertTrue(ready["validation_only"])
        self.assertFalse(ready["runtime_initialized"])
        report = self.final(process, events)
        self.assertEqual(report["status"], "validated_marker")
        self.assertTrue(report["cleanup_ok"])
        self.assertEqual(report["display_deadline_ns"] - report["native_started_ns"], 1000000000)
        self.assertLess(report["marker_submit_returned_ns"], report["display_deadline_ns"])
        self.assertGreaterEqual(report["cutoff_requested_ns"], report["display_deadline_ns"])
        self.assertLess(report["software_deadline_overshoot_ms"], 750)
        self.assertGreaterEqual(report["cleanup_returned_ns"], report["cutoff_requested_ns"])
        generated = report["marker"]
        self.assertEqual((generated["width"], generated["height"]), (320, 128))
        self.assertEqual(generated["opaque_pixels"], 320 * 128)
        self.assertEqual(generated["corner_ids"], [1, 2, 3, 4])
        for key in ("panel_width_m", "distance_m", "x_m", "y_m", "opacity"):
            self.assertAlmostEqual(generated[key], getattr(HUD_CONFIG, key))
        self.assertEqual(generated["config_id"], HUD_CONFIG.layout_id)
        self.assertTrue(generated["visible_in_dashboard"])
        marker.validate_visibility_evidence(report, True)
        self.assertFalse(report["visibility_after_submit"]["sampled"])
        self.assertIsNone(report["visibility_after_submit"]["api_visible"])
        self.assertFalse(report["physical_display_recovery_verified"])
        self.assertFalse(report["input_frames_accepted"])
        self.assertEqual(report["frames_submitted"], 0)
        self.assertEqual(report["generated_marker_frames"], 1)

    def test_native_marker_never_accepts_arbitrary_input_as_an_image(self):
        # Since F3a marker mode reads stdin for the fallback's visibility request only; anything else ends the
        # run through the invalid-packet path, with cleanup, before its timer, and nothing is taken as an image.
        process, events = self.launch("--validate-calibration-marker", "--seconds", "3")
        self.assertEqual(events.get(timeout=3)["event"], "ready")
        process.stdin.write(b"not a frame or settings packet")
        process.stdin.flush()
        report = self.final(process, events)
        self.assertEqual((report["status"], report["error"], report["exit_code"]), ("error", "invalid_packet_magic", 1))
        self.assertLess(report["cutoff_requested_ns"], report["display_deadline_ns"])
        self.assertTrue(report["cleanup_ok"])
        self.assertFalse(report["input_frames_accepted"])
        self.assertEqual((report["frames_submitted"], report["generated_marker_frames"]), (0, 1))
        self.assertEqual(report["visibility_requests_received"], 0)
        with self.assertRaises(ValueError):
            marker.validate_worker_report(dict(marker.new_report(), status="completed", exit_code=0, seconds_requested=3,
                                               bridge={"native_report": report, "validation_only": True}), 0)

    def test_native_signal_abort_at_twenty_second_configuration(self):
        process, events = self.launch("--validate-calibration-marker", "--seconds", "20")
        self.assertEqual(events.get(timeout=3)["event"], "ready")
        process.send_signal(signal.SIGTERM)
        report = self.final(process, events)
        self.assertEqual(report["status"], "stopped")
        self.assertTrue(report["cleanup_ok"])
        self.assertFalse(report["physical_display_recovery_verified"])
        self.assertLess(report["cutoff_requested_ns"], report["display_deadline_ns"])

    def test_requested_stop_waits_for_native_timer_and_is_not_forced(self):
        # V4's early stop (E75): marker mode reads stdin for the visibility request only and its timer
        # ignores end of input, so the stop request is stdin EOF plus a bounded wait for the native timer.
        client = marker.MarkerClient(validation_only=True)
        self.addCleanup(reap, client)
        started = time.monotonic()
        client.start_marker(2, threading.Event())
        self.assertIsNone(client.process.poll())
        report = client.close()
        elapsed = time.monotonic() - started
        self.assertFalse(report["forced_termination"], report)
        self.assertTrue(report["cleanup_confirmed"], report)
        self.assertTrue(bridge_closed_cleanly(report))
        self.assertTrue(report["stop_requested"])
        self.assertFalse(report["escalated"])
        native = report["native_report"]
        self.assertEqual(native["status"], "validated_marker")
        self.assertGreaterEqual(native["cutoff_requested_ns"], native["display_deadline_ns"])
        self.assertFalse(report["physical_display_recovery_verified"])
        self.assertLess(elapsed, 2 + marker_client.STOP_GRACE_SECONDS + 2)

    def test_cancellation_during_requested_stop_escalates_promptly(self):
        client = marker.MarkerClient(validation_only=True)
        self.addCleanup(reap, client)
        stop = threading.Event()
        client.start_marker(20, stop)
        timer = threading.Timer(.3, stop.set)
        timer.start()
        self.addCleanup(timer.cancel)
        started = time.monotonic()
        report = client.close()
        self.assertLess(time.monotonic() - started, 4)
        self.assertTrue(report["stop_requested"], report)
        self.assertTrue(report["escalated"])
        self.assertTrue(report["forced_termination"])
        self.assertFalse(report["cleanup_confirmed"])
        # The native SIGTERM handler still stops in order; that is not a clean run.
        self.assertEqual(report["native_report"]["status"], "stopped")
        self.assertLess(report["native_report"]["cutoff_requested_ns"], report["native_report"]["display_deadline_ns"])

    def test_marker_that_reached_its_timer_needs_no_stop_request(self):
        client = marker.MarkerClient(validation_only=True)
        self.addCleanup(reap, client)
        client.start_marker(1, threading.Event())
        client.process.wait(timeout=5)
        report = client.close()
        self.assertFalse(report["stop_requested"], report)
        self.assertFalse(report["escalated"])
        self.assertFalse(report["forced_termination"])
        self.assertTrue(report["cleanup_confirmed"])

    def test_native_rejects_unapproved_or_invalid_modes_before_vr(self):
        for args in (("--calibration-marker", "--seconds", "1"),
                     ("--calibration-marker", "--seconds", "21", "--allow-calibration-output"),
                     ("--validate-calibration-marker", "--seconds", "0"),
                     ("--stdin", "--allow-calibration-output")):
            with self.subTest(args=args):
                process, events = self.launch(*args)
                report = self.final(process, events)
                self.assertEqual(report["exit_code"], 64)
                self.assertFalse(report["runtime_initialized"])

    def test_controller_guardian_success_and_report_contract(self):
        result = subprocess.run([sys.executable, "-m", "scripts.hud_marker_check", "--validate", "--seconds", "1"],
            cwd=ROOT, capture_output=True, timeout=20)
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0, report)
        self.assertTrue(report["cleanup_ok"])
        self.assertTrue(report["worker_reaped"])
        self.assertTrue(report["worker_tree_reaped"])
        self.assertTrue(report["guardian_reaped"])
        self.assertFalse(report["capture_started"])
        self.assertFalse(report["inference_started"])
        marker.validate_worker_report(report, 0, validation_only=True)
        for key in ("production_hud_enabled", "capture_started", "physical_display_recovery_verified", "mapping_qualified"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                marker.validate_worker_report(dict(report, **{key: True}), 0, validation_only=True)
        late = json.loads(json.dumps(report))
        native = late["bridge"]["native_report"]
        native["marker_submit_returned_ns"] = native["display_deadline_ns"] + 1
        with self.assertRaises(ValueError):
            marker.validate_worker_report(late, 0, validation_only=True)
        with self.assertRaises(ValueError):
            marker.validate_worker_report(report, 0, validation_only=False)
        missing = dict(report)
        missing.pop("seconds_requested")
        with self.assertRaises(ValueError):
            marker.validate_worker_report(missing, 0, validation_only=True)
        for field, value in (("worker_reaped", False), ("forced_termination", True), ("worker_exit_code", 7)):
            changed = json.loads(json.dumps(report))
            changed["bridge"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                marker.validate_worker_report(changed, 0, validation_only=True)

    def test_controller_cancellation_reports_api_cleanup_separately_from_recovery(self):
        process = subprocess.Popen([sys.executable, "-m", "scripts.hud_marker_check", "--validate", "--seconds", "20"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            import selectors
            with selectors.DefaultSelector() as selector:
                selector.register(process.stderr, selectors.EVENT_READ)
                self.assertTrue(selector.select(timeout=8))
                self.assertIn(b"CALIBRATION MARKER READY", process.stderr.readline())
            process.send_signal(signal.SIGINT)
            output, _ = process.communicate(timeout=15)
            report = json.loads(output)
            self.assertEqual(report["status"], "cancelled")
            self.assertTrue(report["worker_reaped"])
            self.assertTrue(report["guardian_reaped"])
            self.assertFalse(report["physical_display_recovery_verified"])
            self.assertFalse(report["cleanup_ok"])
            self.assertTrue(report["bridge"]["forced_termination"])
        finally:
            if process.poll() is None:
                process.kill()
            process.communicate(timeout=3)

    def test_unresponsive_native_helper_is_reaped_without_cleanup_claim(self):
        # SIGSTOP deterministically models a native call that cannot return to
        # the event loop; it is not a simulation of driver/GPU recovery.
        code = """import json, os, signal
from scripts import hud_marker_check as marker
original = marker.MarkerClient.start_marker
def stopped(self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    os.kill(self.process.pid, signal.SIGSTOP)
    return result
marker.MarkerClient.start_marker = stopped
print(json.dumps(marker.worker({'seconds':1, 'validation_only':True})))
"""
        result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, timeout=15)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "timed_out")
        self.assertFalse(report["cleanup_ok"])
        self.assertTrue(report["bridge"]["forced_termination"])
        self.assertTrue(report["bridge"]["worker_reaped"])
        self.assertFalse(report["physical_display_recovery_verified"])
