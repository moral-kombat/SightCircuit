"""Exercise the real bridge protocol without claiming hardware rendering."""
import json
import os
from pathlib import Path
import re
import signal
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest

from sightcircuit.hud.contract import VISIBILITY_EVENT_BOUND_NS, VISIBILITY_LINES
from sightcircuit.overlay import (DEFAULT_BRIDGE, MAX_SIDE, PANEL_LIMITS, OverlayClient, PanelSettings, packet,
                                  visibility_packet)
from sightcircuit.runtime.manifest import NATIVE_SOURCES

ROOT = Path(__file__).resolve().parents[1]
# The bridge's rendering unit decodes the settings packet and applies the panel limits.
RENDERING_UNIT = ROOT / "tools/overlay_bridge_rendering.cpp"


@unittest.skipUnless(DEFAULT_BRIDGE.is_file(), "Build scripts/build_overlay_bridge.sh first")
class OverlayBridgeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.env = dict(os.environ, VR_PATHREG_OVERRIDE=str(Path(self.temporary.name) / "absent.vrpath"))

    def run_bridge(self, *arguments, data=b""):
        result = subprocess.run([str(DEFAULT_BRIDGE), *arguments], input=data,
                                env=self.env, capture_output=True, timeout=5)
        return result, [json.loads(line) for line in result.stdout.splitlines()]

    def test_validation_runs_without_a_stderr(self):
        # Launched with fd 2 closed (2>&-), the bridge sends SDK chatter nowhere instead of refusing.
        data = PanelSettings(visible=False).encode() + packet(1, struct.pack("<II", 2, 1) + bytes(8)) + packet(3)
        result = subprocess.run([str(DEFAULT_BRIDGE), "--validate-stdin"], input=data, env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                preexec_fn=lambda: os.close(2), timeout=5)
        messages = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(result.returncode, 0, messages)
        self.assertEqual((messages[-1]["status"], messages[-1]["frames_received"]), ("validated", 1))
        self.assertTrue(messages[-1]["cleanup_ok"])

    def test_valid_frames_settings_and_quit_without_openvr(self):
        data = PanelSettings(visible=False).encode() + packet(1, struct.pack("<II", 2, 1) + bytes(8)) + packet(3)
        result, messages = self.run_bridge("--validate-stdin", data=data)
        self.assertEqual(result.returncode, 0, messages)
        self.assertTrue(messages[0]["validation_only"])
        final = messages[-1]
        self.assertEqual(final["status"], "validated")
        self.assertEqual(final["frames_received"], 1)
        self.assertEqual(final["settings_received"], 1)
        self.assertEqual(final["frames_submitted"], 0)
        self.assertFalse(final["runtime_initialized"])
        self.assertTrue(final["cleanup_ok"])

    def test_malformed_packets(self):
        for data in (b"short", struct.pack("<4sII", b"BAD!", 3, 0),
                     struct.pack("<4sII", b"FJO1", 1, 2**31),
                     packet(4), packet(3, b"extra"), packet(2, bytes(4)),
                     packet(1, struct.pack("<II", 0, 1)),
                     packet(1, struct.pack("<II", 513, 1) + bytes(513 * 4)),
                     packet(1, struct.pack("<II", 1, 1) + bytes(3)),
                     packet(2, struct.pack("<5fI", float("nan"), 1.5, 0, 0, 1, 1)),
                     packet(2, struct.pack("<5fI", .8, 1.5, 0, 0, 1, 2))):
            with self.subTest(data=data[:12]):
                result, messages = self.run_bridge("--validate-stdin", data=data)
                self.assertEqual(result.returncode, 1, messages)
                self.assertEqual(messages[-1]["status"], "error")
                self.assertTrue(messages[-1]["cleanup_ok"])
                self.assertFalse(messages[-1]["runtime_initialized"])

    def test_default_and_invalid_arguments_never_initialize_runtime(self):
        # The removed modes (work-order item L24: the test panel, the replay stream's real output --stdin and the
        # marker's real output) are unknown modes in every spelling, and the marker's opt-in word is gone with it.
        for args, expected in (([], 3), (["--unknown"], 64), (["--test-panel"], 64),
                               (["--test-panel", "--seconds", "1"], 64), (["--test-panel", "--seconds", "0"], 64),
                               (["--test-panel", "--connect-as", "background"], 64), (["--stdin"], 64),
                               (["--stdin", "--connect-as", "overlay"], 64),
                               (["--stdin", "--layout", "head-fixed-box-panel-v1"], 64),
                               (["--calibration-marker", "--seconds", "3", "--allow-calibration-output"], 64),
                               (["--calibration-marker", "--seconds", "3"], 64),
                               (["--validate-calibration-marker", "--seconds", "3", "--allow-calibration-output"], 64),
                               (["--allow-calibration-output"], 64)):
            with self.subTest(args=args):
                result, messages = self.run_bridge(*args)
                self.assertEqual(result.returncode, expected)
                self.assertFalse(messages[-1]["runtime_initialized"])

    def test_missing_runtime_is_named(self):
        result, messages = self.run_bridge("--fixed-hud")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(messages[-1]["error"], "vrserver_not_running:VRInitError_Init_PathRegistryNotFound")
        self.assertEqual(messages[-1]["frames_submitted"], 0)

    # The one mode that reaches the runtime since L24 removed --stdin's and the marker's real output.
    RUNTIME_MODES = (("--fixed-hud",),)

    def fake_installed_runtime(self):
        """A path registry naming a runtime directory without SteamVR in it."""
        root = Path(self.temporary.name)
        for name in ("runtime", "config", "log"):
            (root / name).mkdir()
        registry = root / "openvrpaths.vrpath"
        registry.write_text(json.dumps({"runtime": [str(root / "runtime")], "config": [str(root / "config")],
                                        "log": [str(root / "log")], "external_drivers": None,
                                        "jsonid": "vrpathreg", "version": 1}))
        return registry

    def test_every_runtime_mode_refuses_without_a_vrserver(self):
        # stdin stays open, so a mode that waited for input or a server would hang here.
        for registry, symbol in ((None, "VRInitError_Init_PathRegistryNotFound"),
                                 (self.fake_installed_runtime(), None)):
            env = self.env if registry is None else dict(self.env, VR_PATHREG_OVERRIDE=str(registry))
            for arguments in self.RUNTIME_MODES:
                with self.subTest(arguments=arguments, registry=registry):
                    started = time.monotonic()
                    process = subprocess.Popen([str(DEFAULT_BRIDGE), *arguments], stdin=subprocess.PIPE,
                                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
                    try:
                        output, _ = process.communicate(timeout=3)
                    finally:
                        if process.poll() is None:
                            process.kill()
                            process.wait(timeout=3)
                    self.assertLess(time.monotonic() - started, 3)
                    lines = output.splitlines()
                    self.assertEqual(len(lines), 1, output)  # exactly one parseable report
                    report = json.loads(lines[0])
                    self.assertEqual(process.returncode, 1)
                    self.assertEqual((report["event"], report["status"], report["exit_code"]), ("error", "error", 1))
                    connect = report["connect"]
                    if symbol is None:  # The loader's exact symbol for a missing vrclient varies by layout.
                        symbol = connect["background_probe_result"]
                        self.assertRegex(symbol, r"^VRInitError_Init_")
                        self.assertNotIn(symbol, ("VRInitError_Init_PathRegistryNotFound", "VRInitError_None"))
                    self.assertEqual(report["error"], "vrserver_not_running:" + symbol)
                    self.assertEqual(connect["sequence"], "background_probe_then_overlay")
                    self.assertEqual((connect["background_probes"], connect["background_probe_result"]), (1, symbol))
                    self.assertIs(connect["vrserver_running"], False)
                    self.assertIs(connect["overlay_connect_attempted"], False)
                    self.assertEqual((connect["overlay_connect_attempts"], connect["overlay_connect_errors"]), (0, []))
                    self.assertFalse(report["runtime_initialized"])
                    self.assertFalse(report["overlay_retirement_attempted"])
                    self.assertFalse(report["runtime_shutdown_returned"])
                    self.assertTrue(report["cleanup_ok"])
                    self.assertTrue(report["watchdog_armed_for_cleanup"])
                    self.assertEqual(report["frames_submitted"], 0)

    def test_connect_as_background_is_an_opt_in_for_runtime_modes_only(self):
        for arguments in self.RUNTIME_MODES:
            with self.subTest(arguments=arguments):
                result, messages = self.run_bridge(*arguments, "--connect-as", "background")
                self.assertEqual((result.returncode, len(messages)), (1, 1), messages)
                connect = messages[0]["connect"]
                self.assertEqual(connect["sequence"], "background_only_opt_in")
                self.assertEqual(connect["application_type"], "VRApplication_Background")
                self.assertIs(connect["background_only_requested"], True)
                self.assertIs(connect["overlay_connect_attempted"], False)
                self.assertTrue(messages[0]["error"].startswith("vrserver_not_running:"))
        result, messages = self.run_bridge("--fixed-hud", "--connect-as", "overlay")
        self.assertEqual(messages[-1]["connect"]["sequence"], "background_probe_then_overlay")
        self.assertIs(messages[-1]["connect"]["background_only_requested"], False)
        for arguments in (("--validate-stdin", "--connect-as", "background"),
                          ("--validate-calibration-marker", "--seconds", "1", "--connect-as", "background"),
                          ("--headset-view-record", "--allow-runtime-query", "--connect-as", "background"),
                          ("--fixed-hud", "--connect-as", "sideways"), ("--fixed-hud", "--connect-as"),
                          ("--stdin", "--connect-as", "background"),
                          ("--connect-as", "background")):
            with self.subTest(arguments=arguments):
                result, messages = self.run_bridge(*arguments)
                self.assertEqual(result.returncode, 64, messages)
                self.assertFalse(messages[-1]["runtime_initialized"])

    def test_headset_view_record_is_opt_in_background_only_and_never_sets(self):
        result, messages = self.run_bridge("--headset-view-record")
        self.assertEqual((result.returncode, len(messages)), (64, 1))
        self.assertEqual(messages[0]["error"], "view_record_requires_explicit_opt_in")
        self.assertFalse(messages[0]["runtime_initialized"])
        for registry in (None, self.fake_installed_runtime()):
            env = self.env if registry is None else dict(self.env, VR_PATHREG_OVERRIDE=str(registry))
            with self.subTest(registry=registry):
                result = subprocess.run([str(DEFAULT_BRIDGE), "--headset-view-record", "--allow-runtime-query"],
                                        env=env, capture_output=True, timeout=3)
                lines = result.stdout.splitlines()
                self.assertEqual((result.returncode, len(lines)), (1, 1), result.stdout)
                report = json.loads(lines[0])
                self.assertTrue(report["error"].startswith("vrserver_not_running:VRInitError_Init_"))
                self.assertEqual(report["connect"]["sequence"], "background_only")
                self.assertIs(report["connect"]["overlay_connect_attempted"], False)
                self.assertIsNone(report["view_record"])
                self.assertIs(report["set_calls_made"], False)
                self.assertFalse(report["runtime_initialized"])
        for path in NATIVE_SOURCES:  # GetHeadsetView* only, in every bridge unit; the mirror's mode is never changed
            with self.subTest(path=path):
                self.assertNotIn("SetHeadsetView", (ROOT / path).read_text())

    def test_validation_modes_stay_runtime_free_with_protocol_on_stdout(self):
        data = packet(1, struct.pack("<II", 1, 1) + bytes(4)) + packet(3)
        for arguments, payload in ((("--validate-stdin",), data),
                                   (("--validate-calibration-marker", "--seconds", "1"), b"")):
            with self.subTest(arguments=arguments):
                result = subprocess.run([str(DEFAULT_BRIDGE), *arguments], input=payload, env=self.env,
                                        capture_output=True, timeout=5)
                messages = [json.loads(line) for line in result.stdout.splitlines()]
                self.assertEqual(result.returncode, 0, messages)
                self.assertEqual(messages[0]["event"], "ready")
                self.assertNotIn("connect", messages[-1])
                self.assertFalse(messages[-1]["runtime_initialized"])
                self.assertFalse(messages[-1]["runtime_shutdown_returned"])
        result = subprocess.run([str(DEFAULT_BRIDGE), "--help"], env=self.env, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 0)
        self.assertIn(b"never starts a vrserver", result.stdout)

    def test_sigterm_interrupts_wait_for_input(self):
        process = subprocess.Popen([str(DEFAULT_BRIDGE), "--validate-stdin"],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=self.env)
        try:
            self.assertEqual(json.loads(process.stdout.readline())["event"], "ready")
            process.terminate()
            process.wait(timeout=3)  # Keep stdin open to test the signal, rather than EOF.
            output, _ = process.communicate(timeout=3)
            final = json.loads(output.splitlines()[-1])
            self.assertEqual(process.returncode, 0)
            self.assertEqual(final["status"], "stopped")
            self.assertTrue(final["cleanup_ok"])
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=3)

    def test_partial_payload_times_out(self):
        process = subprocess.Popen([str(DEFAULT_BRIDGE), "--validate-stdin"],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=self.env)
        try:
            self.assertEqual(json.loads(process.stdout.readline())["event"], "ready")
            process.stdin.write(struct.pack("<4sII", b"FJO1", 2, 24) + bytes(4))
            process.stdin.flush()
            process.wait(timeout=5)
            output, _ = process.communicate(timeout=1)
            self.assertEqual(process.returncode, 1)
            self.assertIn("stdin_timeout", json.loads(output.splitlines()[-1])["error"])
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=3)

    def test_client_streams_and_closes_cleanly(self):
        client = OverlayClient(validation_only=True, env=self.env).start()
        try:
            client.set_settings(PanelSettings(width=1.2, visible=False))
            client.submit_frame(2, 1, bytes([255, 0, 0, 255]) * 2)
            deadline = time.monotonic() + 3
            while client.frames_sent == 0 and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertGreater(client.frames_sent, 0)
        finally:
            summary = client.close()
        self.assertIsNone(summary["error"], summary)
        self.assertEqual(summary["native_report"]["status"], "validated")
        self.assertEqual(summary["native_report"]["frames_received"], 1)
        self.assertFalse(summary["native_report"]["runtime_initialized"])
        self.assertFalse(summary["forced_termination"])

    def test_client_startup_failure_is_actionable(self):
        # Work-order item L24: the stream client's real output (--stdin) is retired. It is refused by name before
        # any process exists (it used to reach the runtime and fail on the missing path registry here); a missing
        # build still names the build script.
        from sightcircuit.overlay import STREAM_OUTPUT_REFUSAL

        self.assertEqual(STREAM_OUTPUT_REFUSAL, "overlay_stream_real_output_retired")
        for value in (False, None, 1, "yes"):
            client = OverlayClient(env=self.env, validation_only=value)
            with self.subTest(validation_only=value), self.assertRaisesRegex(RuntimeError, f"^{STREAM_OUTPUT_REFUSAL}$"):
                client.start()
            self.assertIsNone(client.process)
        absent = OverlayClient(Path(self.temporary.name) / "absent-bridge", validation_only=True, env=self.env)
        with self.assertRaisesRegex(RuntimeError, "run bash scripts/build_overlay_bridge.sh"):
            absent.start()
        self.assertIsNone(absent.process)
        # A validation bridge that fails before its ready line: start closes the client and raises the bridge's
        # own reason (the path the real stream's runtime error used to take here), leaving no process running.
        failing = Path(self.temporary.name) / "failing-bridge"
        failing.write_text(f"#!{sys.executable}\nimport json\n"
                           "print(json.dumps({'event': 'error', 'error': 'fake_bridge_failed_before_ready'}), flush=True)\n"
                           "print(json.dumps({'event': 'closed', 'exit_code': 1, 'cleanup_ok': True, "
                           "'error': 'fake_bridge_failed_before_ready'}), flush=True)\n")
        failing.chmod(0o755)
        client = OverlayClient(failing, validation_only=True, env=self.env)
        with self.assertRaisesRegex(RuntimeError, "^fake_bridge_failed_before_ready$"):
            client.start()
        self.assertIsNotNone(client.process)
        self.assertIsNotNone(client.process.poll())
        self.assertIsNone(client.writer)


@unittest.skipUnless(DEFAULT_BRIDGE.is_file(), "Build scripts/build_overlay_bridge.sh first")
class FixedHudModeTests(unittest.TestCase):
    """``--fixed-hud`` (work-order item L7): the one real-output mode with frame expiry, and nothing wider.

    No runtime exists in the cloud, so the mode itself never gets past its
    connect here. What it accepts is decided by the OpenVR-free helpers of
    ``tools/overlay_frame.hpp``, which the dispatch fixture exercises for every
    mode with a fake clock; these tests pin that the bridge's units use those
    helpers and nothing else, and that every other mode is as it was.
    """

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.env = dict(os.environ, VR_PATHREG_OVERRIDE=str(Path(self.temporary.name) / "absent.vrpath"))
        self.units = {Path(path).name: (ROOT / path).read_text() for path in NATIVE_SOURCES}

    def run_bridge(self, *arguments, data=b""):
        result = subprocess.run([str(DEFAULT_BRIDGE), *arguments], input=data, env=self.env, capture_output=True,
                                timeout=5)
        return result, [json.loads(line) for line in result.stdout.splitlines()]

    @unittest.skipUnless(DEFAULT_BRIDGE.is_file(), "Build scripts/build_overlay_bridge.sh first")
    def test_the_mode_takes_no_argument_and_reports_its_pinned_geometry_before_any_connect(self):
        from sightcircuit.hud.contract import (HUD_CONFIG, MAX_DISPLAY_AGE_NS, OBSERVATION_FUTURE_TOLERANCE_NS,
                                               config_digest)

        for extra in (("--seconds", "5"), ("--allow-calibration-output",), ("--width", "0.8"), ("extra",)):
            with self.subTest(extra=extra):
                result, messages = self.run_bridge("--fixed-hud", *extra)
                self.assertEqual((result.returncode, len(messages)), (64, 1), messages)
                self.assertFalse(messages[0]["runtime_initialized"])
        # Without a server the run ends at the Background probe; the report already names the placement.
        result, messages = self.run_bridge("--fixed-hud", data=PanelSettings().encode())
        self.assertEqual((result.returncode, len(messages)), (1, 1), messages)
        report = messages[0]
        self.assertTrue(report["error"].startswith("vrserver_not_running:"))
        self.assertEqual((report["mode"], report["frames_received"], report["settings_received"]), ("--fixed-hud", 0, 0))
        hud = report["fixed_hud"]
        self.assertEqual((hud["config_id"], hud["config_digest"], hud["width"], hud["height"]),
                         (HUD_CONFIG.layout_id, config_digest(HUD_CONFIG), HUD_CONFIG.width_px, HUD_CONFIG.height_px))
        for field, value in (("panel_width_m", HUD_CONFIG.panel_width_m), ("distance_m", HUD_CONFIG.distance_m),
                             ("x_m", HUD_CONFIG.x_m), ("y_m", HUD_CONFIG.y_m), ("opacity", HUD_CONFIG.opacity)):
            self.assertAlmostEqual(hud[field], value, places=6, msg=field)
        self.assertEqual(hud["max_display_age_ns"], MAX_DISPLAY_AGE_NS)
        self.assertIs(hud["settings_accepted"], False)
        self.assertIs(hud["frames_without_deadline_accepted"], False)
        self.assertIs(hud["frames_without_observation_accepted"], False)
        self.assertEqual(hud["observation_future_tolerance_ns"], OBSERVATION_FUTURE_TOLERANCE_NS)
        # No other mode carries the record.
        for arguments in (("--validate-stdin",),):
            self.assertNotIn("fixed_hud", self.run_bridge(*arguments)[1][-1], arguments)
        usage = subprocess.run([str(DEFAULT_BRIDGE), "--help"], env=self.env, capture_output=True,
                               timeout=5).stdout.decode()
        self.assertIn("sightcircuit-overlay-bridge --fixed-hud", usage)
        self.assertNotIn("--test-panel", usage)  # Removed (L24).

    @unittest.skipUnless(DEFAULT_BRIDGE.is_file(), "Build scripts/build_overlay_bridge.sh first")
    def test_the_validation_stream_is_unchanged_and_carries_no_fixed_hud_rule(self):
        # Settings, a frame without a deadline and a frame of another size are still taken by --validate-stdin.
        data = (PanelSettings().encode() + packet(1, struct.pack("<II", 2, 1) + bytes(8)) +
                packet(4, struct.pack("<QII", time.monotonic_ns() + 900_000_000, 3, 2) + bytes(24)) + packet(3))
        result, messages = self.run_bridge("--validate-stdin", data=data)
        self.assertEqual(result.returncode, 0, messages)
        self.assertEqual(messages[0], {"event": "ready", "validation_only": True, "frame_expiry_supported": True,
                                       "observed_frames_supported": True,
                                       "runtime_initialized": False, "overlay_interface": messages[0]["overlay_interface"],
                                       "report_kind": "sightcircuit_overlay_bridge", "schema_version": 1})
        final = messages[-1]
        self.assertEqual((final["status"], final["settings_received"], final["frames_received"],
                          final["expiring_frames_received"]), ("validated", 1, 2, 1))
        # A short expiring packet keeps the name the validation stream has always given it.
        result, messages = self.run_bridge("--validate-stdin", data=packet(4, bytes(8)))
        self.assertEqual((result.returncode, messages[-1]["error"]), (1, "expiring_frames_validation_only"))

    def test_expiry_is_reported_supported_by_validation_and_the_fixed_hud_only(self):
        reporting = self.units["overlay_bridge_reporting.cpp"]
        self.assertEqual(re.findall(r'ready\["frame_expiry_supported"\]=(.*);', reporting),
                         ['mode=="--validate-stdin" || mode=="--fixed-hud"'])
        self.assertEqual(re.findall(r'ready\["observed_frames_supported"\]=(.*);', reporting),
                         ['mode=="--validate-stdin" || mode=="--fixed-hud"'])
        # The packet rule is one helper, and it agrees: expiry everywhere but the replay stream.
        frame = self.units["overlay_frame.hpp"]
        self.assertIn("enum class StreamMode { Validation, FixedHud };", frame)  # The replay stream's mode is removed.
        self.assertNotIn("Replay", frame)
        # The entry point is the only place a stream mode is chosen: --fixed-hud alone selects the fixed HUD,
        # --validate-stdin alone validation, and --stdin (every other stream run) stays the replay stream.
        entry = self.units["overlay_bridge.cpp"]
        self.assertIn('const bool fixed_hud=mode=="--fixed-hud";', entry)
        self.assertEqual(re.findall(r"stream\(overlay,(.*?),\s*report\);", entry, re.S),
                         ["validate ? StreamMode::Validation : StreamMode::FixedHud"])
        for name, text in self.units.items():
            if name not in ("overlay_bridge.cpp", "overlay_frame.hpp"):
                self.assertNotIn("StreamMode::FixedHud", text, name)
            if name != "overlay_bridge.cpp":
                self.assertNotIn('"--fixed-hud"', text.replace('mode=="--validate-stdin" || mode=="--fixed-hud"', "")
                                 .replace('if (mode=="--fixed-hud") ready["fixed_hud"]=true;', ""), name)

    def test_the_stream_loop_decides_on_the_shared_helpers_and_the_marker_modes_keep_their_refusal(self):
        sensing = self.units["overlay_bridge_sensing.cpp"]
        loop = sensing.split("void stream(Overlay& overlay, StreamMode mode, Json::Value& report) {", 1)[1]
        loop, marker = loop.split("void MarkerInput::poll_input", 1)
        # One refusal call on the header, before the payload is read; the size and deadline rules after decode.
        self.assertEqual(loop.count("packet_refusal(mode, kind, size)"), 1)
        self.assertLess(loop.index("packet_refusal("), loop.index("std::vector<std::uint8_t> payload(size);"))
        self.assertEqual(loop.count("sightcircuit_overlay::check_frame_size(mode, frame);"), 1)
        self.assertEqual(loop.count("deadline.judge(frame, expiring, monotonic_ns())"), 1)
        self.assertLess(loop.index("deadline.judge("), loop.index("dispatch_frame(overlay, frame)"))
        self.assertLess(loop.index("deadline.judge("), loop.index("overlay.upload("))
        # A frame with a deadline is uploaded, then both deadlines are re-read, and only then is it committed
        # and presented: a late SetOverlayRaw return never initiates a show, and the tile it replaced is
        # recorded under its own deadline.
        staged = loop.split("overlay.upload(w, h, frame.rgba);", 1)[1].split("if (!validate) report", 1)[0]
        order = [staged.index(text) for text in (
            "const auto now = monotonic_ns();", "const bool late = frame.expiry <= now;",
            'deadline.due(now)) expired(passed, now, "replaced", false);',
            'expired(frame.expiry, now, "expired_before_show", true, &frame);',
            "deadline.commit(frame, expiring);", "overlay.present();")]
        self.assertEqual(order, sorted(order))
        self.assertEqual(loop.count("overlay.present();"), 1)
        self.assertNotIn("overlay.frame(", loop)
        # The loop holds no acceptance rule of its own: no opcode comparison decides a refusal, and the only
        # writer of the deadline is the helper.
        self.assertNotIn("expiring_frames_validation_only", sensing)
        self.assertNotIn("fixed_hud", sensing)
        self.assertEqual(re.findall(r"deadline\.expiry\s*=\s*(\w+)", loop), ["0"])  # cleared, never set, here
        # At a deadline: the image is withdrawn, visibility() hides, then the record is written.
        expire = loop.split("const auto expire = [&] {", 1)[1].split("};", 1)[0]
        self.assertIn('if (const auto passed = deadline.due(now)) expired(passed, now, "hidden", true);', expire)
        record = loop.split("const auto expired = [&]", 1)[1].split("};", 1)[0]
        # A failed hide: the record, then the end of the run. A hide that returned OK waits for its settling
        # (item L23: the Frame's runtime hides asynchronously), and its line is written when it settles or its
        # bound passes, before the run ends on a panel still visible.
        at = 0
        for text in ("Withdrawal withdrawal = overlay.withdraw();", "if (!withdrawal.hide_ok)",
                     "emit_frame_expired(record);", "throw"):
            at = record.index(text, at)  # Each after the one before (validation writes its record earlier).
        self.assertLess(record.index("pending = withdrawal; overlay.withdrawal_pending = true;"), len(record))
        conclude = loop.split("const auto conclude = [&]", 1)[1].split("};", 1)[0]
        order = [conclude.index(text) for text in ("emit_frame_expired(pending_record);", "if (!pending.ok())",
                                                   'throw std::runtime_error("overlay_visible_after_hide")')]
        self.assertEqual(order, sorted(order))
        # The withdrawal: what was already answered, hide, ask the runtime; the times around the hide call itself.
        # No texture call mid-run (L23 review): only the paced retirement clears the texture.
        withdraw = self.units["overlay_bridge_rendering.cpp"].split("Withdrawal Overlay::withdraw() noexcept {", 1)[1]
        withdraw = withdraw.split("\n}\n", 1)[0]
        order = [withdraw.index(text) for text in (
            "has_image = false;", "poll_overlay_events_quietly();", "result.already_not_visible =", "note_hide_call();",
            "result.hide_called_ns = monotonic_ns();", "api->HideOverlay(one.handle)",
            "result.hide_returned_ns = monotonic_ns();", "result.visible_after = read_visible();",
            "result.texture_cleared = false;")]
        self.assertEqual(order, sorted(order))
        self.assertNotIn("ClearOverlayTexture", withdraw)
        # The marker modes still take the visibility request alone, expiring frames included in the refusal.
        self.assertIn('if (kind != contract::kOpcodeVisibility) throw std::runtime_error("marker_accepts_visibility_only");',
                      marker)
        self.assertNotIn("kOpcodeExpiringFrame", marker)

    def test_the_fixed_hud_placement_comes_from_the_contract_and_is_applied_once(self):
        rendering = self.units["overlay_bridge_rendering.cpp"]
        body = rendering.split("Settings hud_settings() {", 1)[1].split("}", 1)[0]
        self.assertIn("return Settings{contract::kHudPanelWidthM, contract::kHudDistanceM, contract::kHudXM, "
                      "contract::kHudYM,", body)
        self.assertIn("contract::kHudOpacity, true", body)
        self.assertNotRegex(body, r"\d\.\d")  # no literal metres: the contract's values only
        entry = self.units["overlay_bridge.cpp"]
        self.assertEqual(entry.count("overlay.config=hud_settings();"), 1)
        self.assertLess(entry.index("overlay.config=hud_settings();"), entry.index("overlay.init("))

    def test_the_bridge_names_no_openvr_call_outside_the_present_set(self):
        """Exactly these: the calls made before the mode, since item L42 the two for its shared pictures, for the Vulkan
        pictures the three that say which extensions and which device, these in their own unit alone, since item L50
        the two for panels that stand in the room, and since item L51 the two that give a box's own panel its shape and
        its tint. Where the headset is, is asked at one place, and no unit that writes lines or reports names it."""
        calls = set()
        for name, text in self.units.items():
            calls |= {f"IVROverlay::{call}" for call in re.findall(r"\bapi->(\w+)\(", text)}
            calls |= {f"IVRSystem::{call}" for call in re.findall(r"\bsystem->(\w+)\(", text)}
            calls |= {f"IVRIPCResourceManagerClient::{call}" for call in re.findall(r"\bmanager->(\w+)\(", text)}
            calls |= {f"IVRIPCResourceManagerClient::{call}" for call in re.findall(r"VRIPCResourceManager\(\)->(\w+)\(", text)}
            calls |= {f"IVRCompositor::{call}" for call in re.findall(r"\bcompositor->(\w+)\(", text)}
            calls |= {f"IVRHeadsetView::{call}" for call in re.findall(r"\bview->(\w+)\(", text)}
            calls |= set(re.findall(r"\bvr::(VR\w*)\(", text))
            self.assertNotIn("SetHeadsetView", text, name)
            self.assertNotIn("IVRTrackedCamera", text, name)
            if name != "overlay_bridge_vulkan.cpp":
                self.assertNotIn("VRCompositor", text, name)
                self.assertNotIn("compositor->", text, name)
            self.assertEqual(text.count("TrackingPose("), int(name == "overlay_bridge_sensing.cpp"), name)
            if name == "overlay_bridge.hpp":  # Where it was is kept as long as a frame may be up, and no longer.
                self.assertIn("kKeptNs = contract::kMaxDisplayAgeNs+kCameraDelayMs*1000000ULL;", text)
            if name in ("overlay_bridge.cpp", "overlay_bridge_reporting.cpp"):
                self.assertIsNone(re.search(r"\bplaces\.|HmdMatrix|DevicePose", text), name)
        self.assertEqual(calls, {
            "VR_Init", "VR_Shutdown", "VR_GetVRInitErrorAsSymbol", "VROverlay", "VRHeadsetView",
            "IVROverlay::GetOverlayErrorNameFromEnum", "IVROverlay::CreateOverlay", "IVROverlay::SetOverlayInputMethod",
            "IVROverlay::SetOverlayTextureColorSpace",
            "IVROverlay::SetOverlayWidthInMeters", "IVROverlay::SetOverlayAlpha",
            "IVROverlay::SetOverlayTexelAspect", "IVROverlay::SetOverlayColor",
            "IVROverlay::SetOverlayTransformTrackedDeviceRelative", "IVROverlay::SetOverlayTransformAbsolute",
            "IVRSystem::GetDeviceToAbsoluteTrackingPose", "IVROverlay::ShowOverlay",
            "IVROverlay::HideOverlay", "IVROverlay::SetOverlayRaw", "IVROverlay::SetOverlayTexture",
            "IVROverlay::GetOverlayTextureSize",
            "IVROverlay::ClearOverlayTexture",
            "VRIPCResourceManager", "IVRIPCResourceManagerClient::GetDmabufModifiers",
            "IVRIPCResourceManagerClient::ImportDmabuf", "IVRIPCResourceManagerClient::RefResource",
            "IVRIPCResourceManagerClient::UnrefResource",
            "VRCompositor", "IVRCompositor::GetVulkanInstanceExtensionsRequired",
            "IVRCompositor::GetVulkanDeviceExtensionsRequired", "VRSystem", "IVRSystem::GetOutputDevice",
            "IVROverlay::DestroyOverlay", "IVROverlay::IsOverlayVisible",
            "IVROverlay::PollNextOverlayEvent",
            "IVRSystem::IsTrackedDeviceConnected", "IVRSystem::PollNextEvent", "IVRSystem::AcknowledgeQuit_Exiting",
            "IVRSystem::GetEyeToHeadTransform", "IVRSystem::GetProjectionRaw",
            "IVRHeadsetView::GetHeadsetViewSize", "IVRHeadsetView::GetHeadsetViewMode",
            "IVRHeadsetView::GetHeadsetViewCropped", "IVRHeadsetView::GetHeadsetViewAspectRatio",
            "IVRHeadsetView::GetHeadsetViewBlendRange"})


@unittest.skipUnless(DEFAULT_BRIDGE.is_file(), "Build scripts/build_overlay_bridge.sh first")
class VisibilityLineTests(unittest.TestCase):
    """The fallback's visibility lines (work item F1) on the validation bridge: software timing, no runtime.

    Without a runtime no overlay event can arrive, so every request ends in
    ``visibility_event_missing``: the fail-closed path is what these tests
    exercise. ``overlay_hidden`` and ``overlay_shown`` need a device run, and
    nothing is ever presented here, so every show returns ``no_image``.
    """

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.env = dict(os.environ, VR_PATHREG_OVERRIDE=str(Path(self.temporary.name) / "absent.vrpath"))

    def run_steps(self, steps):
        """Write each payload, wait the given seconds, then close stdin; returns the parsed lines and the exit code."""
        process = subprocess.Popen([str(DEFAULT_BRIDGE), "--validate-stdin"], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env)
        try:
            for data, wait in steps:
                process.stdin.write(data)
                process.stdin.flush()
                time.sleep(wait)
            output, _ = process.communicate(timeout=10)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=3)
        return [json.loads(line) for line in output.splitlines()], process.returncode

    @staticmethod
    def visibility_lines(messages):
        return [message for message in messages if message["event"] in VISIBILITY_LINES]

    def test_a_hide_without_its_event_fails_closed_after_the_bound_and_a_show_does_not(self):
        bound_seconds = VISIBILITY_EVENT_BOUND_NS / 1e9
        frame = packet(1, struct.pack("<II", 2, 1) + bytes(8))
        messages, code = self.run_steps([(frame, 0), (visibility_packet(7, False), bound_seconds + 0.2),
                                         (visibility_packet(8, True), bound_seconds + 0.2), (packet(3), 0)])
        self.assertEqual(code, 0, messages)
        lines = self.visibility_lines(messages)
        self.assertEqual([(line["event"], line["cycle"]) for line in lines],
                         [("hide_requested", 7), ("hide_returned", 7), ("visibility_event_missing", 7),
                          ("show_requested", 8), ("show_returned", 8), ("visibility_event_missing", 8)])
        requested, returned, missing, show_requested, show_returned, show_missing = lines
        self.assertEqual(set(requested), {"event", "cycle", "request_ns", "validation_only", "report_kind", "schema_version"})
        self.assertEqual(set(returned), {"event", "cycle", "returned_ns", "ok", "call", "validation_only", "report_kind",
                                         "schema_version"})
        self.assertEqual(set(missing), {"event", "cycle", "waited_ns", "validation_only", "report_kind", "schema_version"})
        self.assertTrue(all(line["validation_only"] is True for line in lines))
        # Validation makes no OpenVR call: the hide is the requested transition; a show has nothing to show.
        self.assertEqual((returned["ok"], returned["call"]), (True, "none"))
        self.assertEqual((show_returned["ok"], show_returned["call"], show_returned["reason"]), (False, "none", "no_image"))
        self.assertLessEqual(requested["request_ns"], returned["returned_ns"])
        self.assertLessEqual(returned["returned_ns"], show_requested["request_ns"])
        self.assertGreaterEqual(missing["waited_ns"], VISIBILITY_EVENT_BOUND_NS)
        self.assertLess(missing["waited_ns"], VISIBILITY_EVENT_BOUND_NS + 1_000_000_000)
        self.assertGreaterEqual(show_missing["waited_ns"], VISIBILITY_EVENT_BOUND_NS)
        # The bound is polled, not slept: the stdin loop went on reading, and the show after it carried the
        # tile's presentation state while the hide had switched it off.
        self.assertEqual(messages.index(missing), messages.index(show_requested) - 1)
        final = messages[-1]
        self.assertEqual((final["status"], final["frames_received"], final["visibility_requests_received"],
                          final["visibility_events_missing"]), ("validated", 1, 2, 2))
        self.assertIs(final["presentation_visible"], True)  # shown again, the frame still current
        self.assertNotIn("overlay_hidden", [line["event"] for line in lines])
        self.assertNotIn("overlay_shown", [line["event"] for line in lines])

    def test_a_hide_leaves_the_tile_off_in_the_report(self):
        frame = packet(1, struct.pack("<II", 2, 1) + bytes(8))
        messages, code = self.run_steps([(frame + visibility_packet(3, False) + packet(3), 0)])
        self.assertEqual(code, 0, messages)
        final = messages[-1]
        self.assertIs(final["content_current"], True)
        self.assertIs(final["presentation_visible"], False)
        # Input ended before the bound: the pending hide is still reported missing, fail closed.
        self.assertEqual([line["event"] for line in self.visibility_lines(messages)],
                         ["hide_requested", "hide_returned", "visibility_event_missing"])
        self.assertLess(self.visibility_lines(messages)[-1]["waited_ns"], VISIBILITY_EVENT_BOUND_NS)
        self.assertEqual(final["visibility_events_missing"], 1)

    def test_a_new_request_settles_the_pending_one_before_its_own_lines_hide_or_show(self):
        # Exactly one terminal line per request, written before the superseding request's lines; waited_ns is
        # then under the bound, as it is at input end.
        messages, code = self.run_steps([(visibility_packet(1, False), 0.05), (visibility_packet(2, False), 0.05),
                                         (visibility_packet(3, True), 0.05), (visibility_packet(4, False), 0.05),
                                         (packet(3), 0)])
        self.assertEqual(code, 0, messages)
        self.assertEqual([(line["event"], line["cycle"]) for line in self.visibility_lines(messages)],
                         [("hide_requested", 1), ("hide_returned", 1), ("visibility_event_missing", 1),
                          ("hide_requested", 2), ("hide_returned", 2), ("visibility_event_missing", 2),
                          ("show_requested", 3), ("show_returned", 3), ("visibility_event_missing", 3),
                          ("hide_requested", 4), ("hide_returned", 4), ("visibility_event_missing", 4)])
        missing = [line for line in self.visibility_lines(messages) if line["event"] == "visibility_event_missing"]
        self.assertTrue(all(line["waited_ns"] < VISIBILITY_EVENT_BOUND_NS for line in missing))
        self.assertEqual((messages[-1]["visibility_requests_received"], messages[-1]["visibility_events_missing"]), (4, 4))

    def test_the_settings_packet_is_unchanged_and_a_marker_run_without_input_counts_nothing(self):
        result = subprocess.run([str(DEFAULT_BRIDGE), "--validate-calibration-marker", "--seconds", "1"],
                                env=self.env, capture_output=True, timeout=5)
        messages = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(result.returncode, 0, messages)
        self.assertEqual([message["event"] for message in messages], ["ready", "closed"])
        # F3a: marker mode counts visibility requests as the stream report does; nothing arrived here.
        self.assertEqual((messages[-1]["visibility_requests_received"], messages[-1]["visibility_events_missing"]), (0, 0))
        self.assertIn("overlay_hidden_event_seen", messages[-1])
        # A visibility change through the settings packet is the pre-F1 path: no cycle, no lines.
        data = PanelSettings(visible=False).encode() + PanelSettings(visible=True).encode() + packet(3)
        result = subprocess.run([str(DEFAULT_BRIDGE), "--validate-stdin"], input=data, env=self.env,
                                capture_output=True, timeout=5)
        messages = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(result.returncode, 0, messages)
        self.assertEqual(self.visibility_lines(messages), [])
        self.assertEqual((messages[-1]["settings_received"], messages[-1]["visibility_requests_received"],
                          messages[-1]["visibility_events_missing"]), (2, 0, 0))


@unittest.skipUnless(DEFAULT_BRIDGE.is_file(), "Build scripts/build_overlay_bridge.sh first")
class MarkerVisibilityLineTests(unittest.TestCase):
    """Marker mode accepts the visibility request on stdin (fallback item F3a), on the validation bridge.

    The marker's display timer stays the authority: a run that receives nothing
    is the run the observer has always had, end of input never ends it, and
    only the visibility request is accepted. As in ``VisibilityLineTests``, no
    runtime means no overlay event, so every request ends in
    ``visibility_event_missing`` and every show returns ``no_image``.
    """

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.env = dict(os.environ, VR_PATHREG_OVERRIDE=str(Path(self.temporary.name) / "absent.vrpath"))

    def run_marker(self, seconds, steps, *, close_stdin=True, after_ready=False):
        """Run the validation marker for ``seconds``, writing each payload then waiting; returns lines, code, elapsed."""
        process = subprocess.Popen([str(DEFAULT_BRIDGE), "--validate-calibration-marker", "--seconds", str(seconds)],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env)
        started = time.monotonic()
        lines = []
        try:
            if after_ready:
                lines.append(json.loads(process.stdout.readline()))
            for data, wait in steps:
                process.stdin.write(data)
                process.stdin.flush()
                time.sleep(wait)
            if close_stdin:
                process.stdin.close()
            output = process.stdout.read()
            process.wait(timeout=seconds + 10)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=3)
            for stream in (process.stdin, process.stdout, process.stderr):
                stream.close()
        elapsed = time.monotonic() - started
        return lines + [json.loads(line) for line in output.splitlines()], process.returncode, elapsed

    @staticmethod
    def visibility_lines(messages):
        return [message for message in messages if message["event"] in VISIBILITY_LINES]

    def test_a_run_without_input_is_the_observer_run_however_stdin_is_provided(self):
        # The observer closes stdin as its stop request and the timer ignores it; a closed or null stdin is the same.
        for options in ({"input": b""}, {"stdin": subprocess.DEVNULL}, {"preexec_fn": lambda: os.close(0)}):
            with self.subTest(options=list(options)):
                started = time.monotonic()
                result = subprocess.run([str(DEFAULT_BRIDGE), "--validate-calibration-marker", "--seconds", "1"],
                                        env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5,
                                        **options)
                elapsed = time.monotonic() - started
                messages = [json.loads(line) for line in result.stdout.splitlines()]
                self.assertEqual(result.returncode, 0, messages)
                self.assertEqual([message["event"] for message in messages], ["ready", "closed"])
                final = messages[-1]
                self.assertGreaterEqual(elapsed, 1)  # the timer, not the input, ended the run
                self.assertEqual((final["status"], final["seconds_requested"], final["calibration_only"]),
                                 ("validated_marker", 1, True))
                self.assertEqual((final["visibility_requests_received"], final["visibility_events_missing"]), (0, 0))
                self.assertIs(final["overlay_hidden_event_seen"], False)
                self.assertTrue(final["cleanup_ok"])
                self.assertFalse(final["runtime_initialized"])

    def test_hide_and_show_requests_write_the_stream_modes_lines_and_the_timer_still_ends_the_run(self):
        bound_seconds = VISIBILITY_EVENT_BOUND_NS / 1e9
        messages, code, elapsed = self.run_marker(2, [(visibility_packet(7, False), bound_seconds + 0.2),
                                                      (visibility_packet(8, True), bound_seconds + 0.2)])
        self.assertEqual(code, 0, messages)
        self.assertGreaterEqual(elapsed, 2)  # closing stdin did not end the run; the display timer did
        lines = self.visibility_lines(messages)
        self.assertEqual([(line["event"], line["cycle"]) for line in lines],
                         [("hide_requested", 7), ("hide_returned", 7), ("visibility_event_missing", 7),
                          ("show_requested", 8), ("show_returned", 8), ("visibility_event_missing", 8)])
        requested, returned, missing, show_requested, show_returned, show_missing = lines
        # The same fields as the stream mode's lines (VisibilityLineTests), from the same reporting unit.
        self.assertEqual(set(requested), {"event", "cycle", "request_ns", "validation_only", "report_kind", "schema_version"})
        self.assertEqual(set(returned), {"event", "cycle", "returned_ns", "ok", "call", "validation_only", "report_kind",
                                         "schema_version"})
        self.assertEqual(set(missing), {"event", "cycle", "waited_ns", "validation_only", "report_kind", "schema_version"})
        self.assertTrue(all(line["validation_only"] is True for line in lines))
        self.assertEqual((returned["ok"], returned["call"]), (True, "none"))
        self.assertEqual((show_returned["ok"], show_returned["call"], show_returned["reason"]), (False, "none", "no_image"))
        self.assertLessEqual(requested["request_ns"], returned["returned_ns"])
        self.assertLessEqual(returned["returned_ns"], show_requested["request_ns"])
        self.assertGreaterEqual(missing["waited_ns"], VISIBILITY_EVENT_BOUND_NS)
        self.assertGreaterEqual(show_missing["waited_ns"], VISIBILITY_EVENT_BOUND_NS)
        self.assertEqual(messages.index(missing), messages.index(show_requested) - 1)
        final = messages[-1]
        self.assertEqual((final["status"], final["visibility_requests_received"], final["visibility_events_missing"]),
                         ("validated_marker", 2, 2))
        # The lines lie on the marker's own clock, inside its display window.
        self.assertLessEqual(final["marker_submit_returned_ns"], requested["request_ns"])
        self.assertLess(show_missing["waited_ns"] + show_requested["request_ns"], final["display_deadline_ns"])
        # The rest of the marker report is the report of a run without input.
        quiet, quiet_code, _ = self.run_marker(1, [])
        self.assertEqual(quiet_code, 0, quiet)
        self.assertEqual(set(final), set(quiet[-1]))
        self.assertNotIn("frames_submitted_after_marker", final)

    def test_a_request_pending_when_the_timer_ends_is_reported_missing_before_the_report(self):
        # The request lands under the bound before the display deadline, so the timer settles it, fail closed.
        messages, code, elapsed = self.run_marker(1, [(visibility_packet(3, False), 0)], close_stdin=False,
                                                  after_ready=True)
        self.assertEqual(code, 0, messages)
        lines = self.visibility_lines(messages)
        self.assertEqual([line["event"] for line in lines], ["hide_requested", "hide_returned", "visibility_event_missing"])
        self.assertEqual(messages[-1]["event"], "closed")
        self.assertEqual((messages[-1]["visibility_requests_received"], messages[-1]["visibility_events_missing"]), (1, 1))
        self.assertLessEqual(lines[0]["request_ns"] + lines[-1]["waited_ns"], messages[-1]["cutoff_requested_ns"])

    def test_only_the_visibility_request_is_accepted(self):
        frame = packet(1, struct.pack("<II", 2, 1) + bytes(8))
        expiring = packet(4, struct.pack("<QII", 10 ** 18, 1, 1) + bytes(4))
        for data, error in ((PanelSettings().encode(), "marker_accepts_visibility_only"),
                            (frame, "marker_accepts_visibility_only"), (expiring, "marker_accepts_visibility_only"),
                            (packet(3), "marker_accepts_visibility_only"), (packet(6), "marker_accepts_visibility_only"),
                            (b"FJO0" + visibility_packet(1, True)[4:], "invalid_packet_magic"),
                            (packet(5, bytes(7)), "invalid_packet_size"), (packet(5, bytes(9)), "invalid_packet_size"),
                            (packet(5, struct.pack("<II", 1, 2)), "invalid_visibility"),
                            (visibility_packet(1, True)[:7], "truncated_packet")):
            with self.subTest(error=error, data=data[:12]):
                messages, code, elapsed = self.run_marker(3, [(data, 0.2)])
                self.assertEqual(code, 1, messages)
                self.assertLess(elapsed, 3)  # the invalid-packet path ends the run before its timer
                final = messages[-1]
                self.assertEqual((final["event"], final["status"], final["error"]), ("error", "error", error))
                self.assertTrue(final["cleanup_ok"])
                self.assertFalse(final["runtime_initialized"])
                self.assertEqual(final["visibility_requests_received"], 0)
                # Never accepted as an image, whatever the packet: pinned here as in test_hud_marker_check.
                self.assertEqual((final["frames_submitted"], final["input_frames_accepted"]), (0, False))

    def test_a_request_may_arrive_in_pieces(self):
        data = visibility_packet(4, False)
        messages, code, _ = self.run_marker(1, [(data[:5], 0.05), (data[5:14], 0.05), (data[14:], 0.05)])
        self.assertEqual(code, 0, messages)
        self.assertEqual([(line["event"], line["cycle"]) for line in self.visibility_lines(messages)],
                         [("hide_requested", 4), ("hide_returned", 4), ("visibility_event_missing", 4)])

    def test_the_marker_loop_shares_the_stream_loops_request_handling(self):
        # One decoded request path in the sensing unit, called from both loops; main writes no visibility line.
        sensing = (ROOT / "tools/overlay_bridge_sensing.cpp").read_text()
        self.assertEqual(sensing.count("visibility_request(payload, validate, report)"), 2)
        self.assertEqual(sensing.count("bool Overlay::visibility_request("), 1)
        self.assertNotIn("emit_visibility_", (ROOT / "tools/overlay_bridge.cpp").read_text())


@unittest.skipUnless(os.name == "posix", "Fake bridge uses POSIX shebangs and signals")
class OverlayCloseTests(unittest.TestCase):
    BODIES = {
        "cooperative": "sys.stdin.buffer.read()\nprint(json.dumps({'exit_code': 0, 'cleanup_ok': True}), flush=True)",
        "terminable": "time.sleep(60)",
        "ignores_term": "signal.signal(signal.SIGTERM, signal.SIG_IGN)\ntime.sleep(60)",
    }

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)

    def open_fake_bridge(self, behavior):
        path = Path(self.temporary.name) / behavior
        path.write_text("#!" + sys.executable + "\n"
                        "import json, signal, sys, time\n"
                        "sys.stdout.write(json.dumps({'event': 'ready', 'validation_only': True, "
                        "'runtime_initialized': False}) + '\\n')\n"
                        "sys.stdout.flush()\n" + self.BODIES[behavior] + "\n")
        path.chmod(0o755)
        # The stream client starts the validation stream only since L24; its close path is the one under test.
        return OverlayClient(binary=path, validation_only=True).start()

    def close_fake_bridge(self, behavior):
        client = self.open_fake_bridge(behavior)
        return client, client.close()

    def test_cooperative_exit_is_confirmed_without_forced_termination(self):
        client, summary = self.close_fake_bridge("cooperative")
        self.assertIsNone(summary["error"], summary)
        self.assertFalse(summary["forced_termination"])
        self.assertTrue(summary["cleanup_confirmed"])
        self.assertEqual(client.process.returncode, 0)

    def test_terminate_escalation_is_reported_as_forced(self):
        client, summary = self.close_fake_bridge("terminable")
        self.assertTrue(summary["forced_termination"], summary)
        self.assertFalse(summary["cleanup_confirmed"])
        self.assertIsNotNone(summary["error"])
        self.assertEqual(client.process.returncode, -signal.SIGTERM)

    def test_kill_escalation_is_reported_as_forced(self):
        client, summary = self.close_fake_bridge("ignores_term")
        self.assertTrue(summary["forced_termination"], summary)
        self.assertFalse(summary["cleanup_confirmed"])
        self.assertEqual(client.process.returncode, -signal.SIGKILL)

    def test_full_pipe_write_has_its_own_deadline(self):
        client = self.open_fake_bridge("terminable")
        try:
            started = time.monotonic()
            client.submit_frame(MAX_SIDE, MAX_SIDE, bytes(MAX_SIDE * MAX_SIDE * 4))
            self.assertTrue(client.writer is not None)
            client.writer.join(timeout=3)
            self.assertFalse(client.writer.is_alive(), "Writer stalled on a full anonymous pipe")
            self.assertLess(time.monotonic() - started, 3)
            self.assertEqual(client.error, "overlay_write_timeout")
        finally:
            report = client.close()
        self.assertTrue(report["worker_reaped"])
        self.assertTrue(report["transport_threads_stopped"])
        self.assertFalse(report["cleanup_confirmed"])
        self.assertFalse(report["physical_display_recovery_verified"])


class PanelLimitConsistencyTests(unittest.TestCase):
    def test_python_limits_match_native_bridge(self):
        import re

        tools = Path(__file__).resolve().parents[1] / "tools"
        # The bridge applies the generated header's values, never its own literals.
        header = (tools / "hud_contract.hpp").read_text()
        values = {name: float(value) for name, value in
                  re.findall(r"constexpr float (kPanel\w+) = (-?[\d.]+)f;", header)}
        source = RENDERING_UNIT.read_text()
        native = {name: (values[low], values[high]) for name, low, high in
                  re.findall(r"bounded\(s\.(\w+),\s*contract::(kPanel\w+Min),\s*contract::(kPanel\w+Max)\)", source)}
        native["opacity"] = native.pop("alpha")
        self.assertEqual({name: (float(low), float(high)) for name, low, high in PANEL_LIMITS}, native)
        self.assertEqual(MAX_SIDE, int(re.search(r"kMaxSide = (\d+)", header).group(1)))

    def test_defaults_are_within_limits(self):
        defaults = PanelSettings()
        for name, low, high in PANEL_LIMITS:
            self.assertTrue(low <= getattr(defaults, name) <= high, name)


class PanelSettingsTests(unittest.TestCase):
    def test_invalid_settings_are_rejected_before_sending(self):
        for settings in (PanelSettings(width=100), PanelSettings(opacity=float("nan")),
                         PanelSettings(distance=0), PanelSettings(visible="false")):
            with self.subTest(settings=settings):
                with self.assertRaises(ValueError):
                    settings.encode()


class SharedOverlayContractTests(unittest.TestCase):
    def test_commands_use_the_shared_sink_and_frozen_settings(self):
        from sightcircuit.overlay import OverlaySink
        from scripts import live_pipeline

        self.assertIs(live_pipeline.OverlaySink, OverlaySink)
        self.assertTrue(hasattr(OverlayClient, "freeze_settings"))

    def test_caller_owned_client_keeps_its_placement_visibility_and_close(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        from sightcircuit.hud import HUD_CONFIG
        from sightcircuit.overlay import OverlaySink

        client = Mock()
        sink = OverlaySink(client)
        sink.open()
        sink.submit(SimpleNamespace(image="tile", expires_ns=None))
        sink.submit(SimpleNamespace(image="tile", expires_ns=7))
        sink.clear()
        self.assertIs(sink.close(), True)
        self.assertEqual([call[0] for call in client.method_calls], ["submit_bgr", "submit_bgr"])
        self.assertEqual(client.submit_bgr.call_args_list[1].kwargs, {"expires_ns": 7})
        with self.assertRaisesRegex(ValueError, "hud_sink_requires_owned_validation_client"):
            OverlaySink(client, hud=HUD_CONFIG)

    def test_owned_hud_sink_freezes_placement_and_accepts_only_its_tiles(self):
        from types import SimpleNamespace
        from sightcircuit.hud import HUD_CONFIG, HudOutput
        from sightcircuit.overlay import OverlaySink

        class Client:
            def __init__(self, validation_only):
                self.validation_only, self.error, self.settings, self.sent = validation_only, None, None, []
            def start(self):
                return self
            def freeze_settings(self, settings):
                self.settings = settings
            def set_settings(self, settings):
                self.settings = settings
            def submit_bgr(self, image, *, expires_ns=None):
                self.sent.append(image)

        sink = OverlaySink(hud=HUD_CONFIG, client_factory=Client)
        sink.open()
        self.assertIs(sink.client.validation_only, True)
        self.assertEqual(sink.client.settings, sink.placement(False))
        tile = SimpleNamespace(shape=(HUD_CONFIG.height_px, HUD_CONFIG.width_px, 3))
        for bad in (SimpleNamespace(hud=None, image=tile, expires_ns=1),
                    SimpleNamespace(hud=HudOutput((), HUD_CONFIG), image=SimpleNamespace(shape=(1, 1, 3)),
                                    expires_ns=1)):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "hud_payload_contract_mismatch"):
                sink.submit(bad)
        self.assertEqual(sink.client.sent, [])
        sink.submit(SimpleNamespace(hud=HudOutput((), HUD_CONFIG), image=tile, expires_ns=1))
        self.assertEqual((sink.client.sent, sink.client.settings.visible), ([tile], True))
        sink.clear()
        self.assertEqual(sink.client.settings, sink.placement(False))
        # A failed transport is reported before a payload mismatch, and nothing more is sent.
        sink.client.error = "Overlay bridge disconnected without a final cleanup report"
        with self.assertRaisesRegex(RuntimeError, "Overlay bridge disconnected"):
            sink.submit(SimpleNamespace(hud=None, image=tile, expires_ns=1))
        self.assertEqual((sink.client.sent, sink.client.settings.visible), ([tile], False))
        # A changed contract is reported before the transport error.
        sink.client.validation_only = False
        with self.assertRaisesRegex(ValueError, "hud_sink_mode_or_placement_changed"):
            sink.submit(SimpleNamespace(hud=None, image=tile, expires_ns=1))
        self.assertEqual(sink.client.sent, [tile])

    @unittest.skipUnless(shutil.which("g++"), "C++ compiler required for fake native dispatch")
    def test_fake_dispatch_decodes_pixels_deadlines_and_cleanup_failures(self):
        fixture = Path(__file__).resolve().parent / "fixtures/overlay_dispatch_fixture.cpp"
        with tempfile.TemporaryDirectory() as temporary:
            binary = Path(temporary) / "overlay-dispatch"
            subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                            str(fixture), "-o", str(binary)], check=True, capture_output=True, timeout=20)
            subprocess.run([str(binary)], check=True, capture_output=True, timeout=3)


@unittest.skipUnless(shutil.which("g++"), "C++ compiler required for the lifecycle fixture")
class OverlayLifecycleFixtureTests(unittest.TestCase):
    """The bridge's isolation, watchdog and connect helpers, driven by scripted fakes."""

    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        fixture = Path(__file__).resolve().parent / "fixtures/overlay_lifecycle_fixture.cpp"
        cls.binary = Path(cls.temporary.name) / "overlay-lifecycle"
        subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                        str(fixture), "-o", str(cls.binary)], check=True, capture_output=True, timeout=30)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def run_fixture(self, mode, timeout=5):
        started = time.monotonic()
        result = subprocess.run([str(self.binary), mode], capture_output=True, timeout=timeout)
        return result, time.monotonic() - started

    def test_connect_order_retry_bound_and_refusal(self):
        result, _ = self.run_fixture("connect")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"connect checks passed", result.stdout)

    def test_sdk_chatter_goes_to_stderr_and_protocol_to_real_stdout(self):
        result, _ = self.run_fixture("isolate")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b'{"event":"protocol"}\n')
        self.assertIn(b"sdk chatter on fd 1", result.stderr)
        self.assertIn(b"raw chatter", result.stderr)

    def test_watchdog_writes_one_json_error_and_exits(self):
        for mode, torn in (("watchdog", False), ("watchdog-torn", True)):
            with self.subTest(mode=mode):
                result, elapsed = self.run_fixture(mode)
                self.assertEqual(result.returncode, 124)
                self.assertLess(elapsed, 3)
                lines = result.stdout.splitlines()
                self.assertEqual(json.loads(lines[-1]), {"event": "error", "error": "watchdog_expired:run"})
                self.assertEqual(len(lines), 2 if torn else 1)
                if torn:
                    with self.assertRaises(json.JSONDecodeError):
                        json.loads(lines[0])

    def test_rearmed_watchdog_lets_a_healthy_loop_finish(self):
        result, elapsed = self.run_fixture("watchdog-rearm")
        self.assertEqual(result.returncode, 0)
        self.assertGreater(elapsed, 1.2)
        self.assertEqual(result.stdout, b'{"event":"closed"}\n')

    def test_watchdog_rejects_oversized_or_zero_budgets(self):
        result, _ = self.run_fixture("watchdog-oversize")
        self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
