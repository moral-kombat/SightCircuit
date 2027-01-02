"""One HUD, marker, packet and limit contract for Python and the native bridge.

``tools/hud_contract.hpp`` is generated from the Python values. The bridge can
render its calibration marker without OpenVR, so its pixels are compared with
the observer's template. Generated and validation-only checks; never headset
evidence.
"""
import contextlib
import dataclasses
import functools
import io
import importlib.util
import json
import os
from pathlib import Path
import queue
import signal
import struct
import subprocess
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from sightcircuit import overlay
from sightcircuit.hud import contract, native
from sightcircuit.hud.contract import HUD_CONFIG, MARKER
from sightcircuit.overlay import DEFAULT_BRIDGE, PANEL_LIMITS, OverlayClient, PanelSettings, packet
from sightcircuit.runtime import manifest

ROOT = Path(__file__).resolve().parents[1]
HAVE_NUMPY = importlib.util.find_spec("numpy") is not None
HAVE_CV2 = importlib.util.find_spec("cv2") is not None
LINUX_BRIDGE = os.name == "posix" and DEFAULT_BRIDGE.is_file()


def changed(value):
    """A different value of the same type, for mutation checks."""
    if type(value) is bool:
        return not value
    if type(value) in (int, float):
        return value + 1
    if type(value) is str:
        return value + "x"
    if type(value) is bytes:
        return value[:-1] + b"X"
    if type(value) is tuple:
        return value[:-1] + (changed(value[-1]),)
    raise TypeError(type(value))


class GeneratedHeaderTests(unittest.TestCase):
    def test_committed_header_matches_the_python_contract(self):
        self.assertEqual((ROOT / "tools/hud_contract.hpp").read_text(), native.header_text(),
                         "stale header: run python3 scripts/hud_contract_header.py --write")

    def test_every_python_contract_value_reaches_the_header(self):
        committed = native.header_text()
        cases = [(contract, name, dataclasses.replace(record, **{field.name: changed(getattr(record, field.name))}),
                  f"{name}.{field.name}")
                 for name, record in (("HUD_CONFIG", HUD_CONFIG), ("MARKER", MARKER))
                 for field in dataclasses.fields(record)]
        for name in ("MARKER_MIN_SECONDS", "MARKER_MAX_SECONDS", "MAX_DISPLAY_AGE_NS", "MAX_SIDE", "RGBA_BYTES",
                     "BRIDGE_CONNECT_BUDGET_SECONDS", "OPCODE_FRAME", "OPCODE_SETTINGS", "OPCODE_STOP", "OPCODE_EXPIRING_FRAME",
                     "OPCODE_VISIBILITY", "VISIBILITY_EVENT_BOUND_NS", "PACKET_MAGIC", "OPCODE_OBSERVED_FRAME",
                     "OBSERVATION_FUTURE_TOLERANCE_NS"):
            cases.append((contract, name, changed(getattr(contract, name)), name))
        for name in ("PACKET_HEADER_FIELDS", "SETTINGS_FIELDS", "FRAME_PREFIX_FIELDS",
                     "EXPIRING_FRAME_PREFIX_FIELDS", "VISIBILITY_FIELDS", "OBSERVED_FRAME_PREFIX_FIELDS"):
            layout = getattr(contract, name)
            cases.append((contract, name, layout[::-1], f"{name} order"))
            cases.append((contract, name, layout[:-1] + ((layout[-1][0], "Q"),), f"{name} width"))
        for index, (name, low, high) in enumerate(PANEL_LIMITS):
            for position, bound in ((1, "low"), (2, "high")):
                limit = list(PANEL_LIMITS[index])
                limit[position] = changed(limit[position])
                limits = PANEL_LIMITS[:index] + (tuple(limit),) + PANEL_LIMITS[index + 1:]
                cases.append((overlay, "PANEL_LIMITS", limits, f"PANEL_LIMITS {name} {bound}"))
        for field in dataclasses.fields(PanelSettings):
            factory = functools.partial(PanelSettings, **{field.name: changed(getattr(PanelSettings(), field.name))})
            cases.append((overlay, "PanelSettings", factory, f"PanelSettings.{field.name}"))
        for module, name, value, label in cases:
            with self.subTest(value=label), patch.object(module, name, value):
                self.assertNotEqual(native.header_text(), committed)

    def test_check_mode_fails_on_a_stale_header_and_write_restores_it(self):
        from scripts import hud_contract_header as command

        with tempfile.TemporaryDirectory() as temporary, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            header = Path(temporary) / "hud_contract.hpp"
            header.write_text((ROOT / "tools/hud_contract.hpp").read_text())
            self.assertEqual(command.main(["--check", "--header", str(header)]), 0)
            header.write_text(header.read_text().replace("kHudWidthPx = 320", "kHudWidthPx = 321"))
            self.assertEqual(command.main(["--check", "--header", str(header)]), 1)
            self.assertEqual(command.main(["--write", "--header", str(header)]), 0)
            self.assertEqual(header.read_text(), native.header_text())
            self.assertEqual(command.main(["--check", "--header", str(header)]), 0)
            self.assertEqual(sorted(path.name for path in Path(temporary).iterdir()), ["hud_contract.hpp"])
            with self.assertRaises(SystemExit):
                command.main([])

    def test_contract_digest_is_in_the_header_and_follows_the_contract(self):
        digest = native.contract_digest()
        self.assertRegex(digest, "^[0-9a-f]{64}$")
        self.assertIn(f'kContractDigest[] = "{digest}";', native.header_text())
        with patch.object(contract, "MAX_SIDE", contract.MAX_SIDE + 1):
            self.assertNotEqual(native.contract_digest(), digest)


class PythonWireFormatTests(unittest.TestCase):
    def split(self, data):
        header_bytes = struct.calcsize(contract.PACKET_HEADER_FORMAT)
        magic, opcode, size = struct.unpack(contract.PACKET_HEADER_FORMAT, data[:header_bytes])
        self.assertEqual((magic, size), (contract.PACKET_MAGIC, len(data) - header_bytes))
        return opcode, data[header_bytes:]

    def test_marker_tags_match_their_declared_order_and_bits(self):
        self.assertEqual(len(MARKER.corner_ids), len(MARKER.corner_order.split(",")))
        self.assertEqual(len(set(MARKER.corner_ids)), len(MARKER.corner_ids))
        self.assertTrue(all(0 < value < 2 ** MARKER.bits for value in MARKER.corner_ids))
        self.assertEqual(contract.PACKET_HEADER_FIELDS[0], ("magic", f"{len(contract.PACKET_MAGIC)}s"))

    def test_settings_frames_and_stop_use_the_contract_layout(self):
        settings = PanelSettings(width=.3, distance=.6, x=-.5, y=.4, opacity=.7, visible=False)
        opcode, payload = self.split(settings.encode())
        self.assertEqual(opcode, contract.OPCODE_SETTINGS)
        decoded = dict(zip((name for name, _ in contract.SETTINGS_FIELDS),
                           struct.unpack(contract.SETTINGS_FORMAT, payload)))
        self.assertEqual(set(decoded), {field.name for field in dataclasses.fields(PanelSettings)})
        for name, value in decoded.items():
            self.assertAlmostEqual(value, getattr(settings, name), places=6)
        client = OverlayClient(validation_only=True)
        client.submit_frame(3, 2, bytes(3 * 2 * contract.RGBA_BYTES))
        opcode, payload = self.split(client.pending_frame)
        prefix = struct.calcsize(contract.FRAME_PREFIX_FORMAT)
        self.assertEqual(opcode, contract.OPCODE_FRAME)
        self.assertEqual(dict(zip((name for name, _ in contract.FRAME_PREFIX_FIELDS),
                                  struct.unpack(contract.FRAME_PREFIX_FORMAT, payload[:prefix]))),
                         {"width": 3, "height": 2})
        client.frame_expiry_supported = True
        deadline = time.monotonic_ns() + contract.MAX_DISPLAY_AGE_NS // 2
        client.submit_frame(3, 2, bytes(3 * 2 * contract.RGBA_BYTES), expires_ns=deadline)
        opcode, payload = self.split(client.pending_frame)
        prefix = struct.calcsize(contract.EXPIRING_FRAME_PREFIX_FORMAT)
        self.assertEqual(opcode, contract.OPCODE_EXPIRING_FRAME)
        self.assertEqual(dict(zip((name for name, _ in contract.EXPIRING_FRAME_PREFIX_FIELDS),
                                  struct.unpack(contract.EXPIRING_FRAME_PREFIX_FORMAT, payload[:prefix]))),
                         {"expires_ns": deadline, "width": 3, "height": 2})
        self.assertEqual(self.split(packet(contract.OPCODE_STOP)), (contract.OPCODE_STOP, b""))

    def test_observed_frames_use_the_contract_layout(self):
        # Work-order item L7: identity, observation time and deadline ahead of the pixels; encoding only.
        self.assertEqual(contract.OBSERVED_FRAME_PREFIX_FIELDS,
                         (("frame_id", "Q"), ("observed_ns", "Q"), ("expires_ns", "Q"), ("width", "I"), ("height", "I")))
        self.assertEqual(len({contract.OPCODE_FRAME, contract.OPCODE_SETTINGS, contract.OPCODE_STOP,
                              contract.OPCODE_EXPIRING_FRAME, contract.OPCODE_VISIBILITY,
                              contract.OPCODE_OBSERVED_FRAME}), 6)
        self.assertEqual(contract.OBSERVATION_FUTURE_TOLERANCE_NS, 10_000_000)
        self.assertLess(contract.OBSERVATION_FUTURE_TOLERANCE_NS, contract.MAX_DISPLAY_AGE_NS // 50)
        pixels = bytes(3 * 2 * contract.RGBA_BYTES)
        seen, limit = 5_000, 5_000 + contract.MAX_DISPLAY_AGE_NS
        opcode, payload = self.split(overlay.observed_frame_packet(2 ** 40, seen, limit, 3, 2, pixels))
        prefix = struct.calcsize(contract.OBSERVED_FRAME_PREFIX_FORMAT)
        self.assertEqual(opcode, contract.OPCODE_OBSERVED_FRAME)
        self.assertEqual(dict(zip((name for name, _ in contract.OBSERVED_FRAME_PREFIX_FIELDS),
                                  struct.unpack(contract.OBSERVED_FRAME_PREFIX_FORMAT, payload[:prefix]))),
                         {"frame_id": 2 ** 40, "observed_ns": seen, "expires_ns": limit, "width": 3, "height": 2})
        self.assertEqual(payload[prefix:], pixels)
        # The encoder refuses what the bridge would: a deadline past the observation's bound, or not after it.
        for arguments, reason in (((1, seen, limit + 1, 3, 2, pixels), "invalid_frame_expiry"),
                                  ((1, seen, seen, 3, 2, pixels), "invalid_frame_expiry"),
                                  ((1, seen, 0, 3, 2, pixels), "invalid_frame_expiry"),
                                  ((-1, seen, limit, 3, 2, pixels), "observed_frame_number_out_of_range"),
                                  ((1.0, seen, limit, 3, 2, pixels), "observed_frame_number_out_of_range"),
                                  ((1, True, limit, 3, 2, pixels), "observed_frame_number_out_of_range"),
                                  ((1, seen, 2 ** 64, 3, 2, pixels), "observed_frame_number_out_of_range"),
                                  ((1, seen, limit, 3, 2, pixels[:-1]), "Invalid RGBA overlay frame"),
                                  ((1, seen, limit, contract.MAX_SIDE + 1, 1, pixels), "Invalid RGBA overlay frame")):
            with self.subTest(reason=reason, arguments=arguments[:5]), self.assertRaisesRegex(ValueError, reason):
                overlay.observed_frame_packet(*arguments)
        # No client sends it: the encoder is a function, and neither OverlayClient nor OverlaySink names it.
        classes = (ROOT / "sightcircuit/overlay.py").read_text().split("class OverlayClient:", 1)[1]
        self.assertNotIn("OPCODE_OBSERVED_FRAME", classes)
        self.assertNotIn("observed_frame_packet", classes)

    def test_visibility_requests_use_the_contract_layout(self):
        # Work item F1: the show or hide request of one fallback cycle; encoding only, no client sends it yet.
        for cycle, visible in ((7, False), (0, True), (2 ** 32 - 1, True)):
            with self.subTest(cycle=cycle, visible=visible):
                opcode, payload = self.split(overlay.visibility_packet(cycle, visible))
                self.assertEqual(opcode, contract.OPCODE_VISIBILITY)
                self.assertEqual(dict(zip((name for name, _ in contract.VISIBILITY_FIELDS),
                                          struct.unpack(contract.VISIBILITY_FORMAT, payload))),
                                 {"cycle": cycle, "visible": int(visible)})
        self.assertEqual(len({contract.OPCODE_FRAME, contract.OPCODE_SETTINGS, contract.OPCODE_STOP,
                              contract.OPCODE_EXPIRING_FRAME, contract.OPCODE_VISIBILITY}), 5)
        for cycle, visible, reason in ((-1, True, "visibility_cycle_out_of_range"),
                                       (2 ** 32, True, "visibility_cycle_out_of_range"),
                                       (1.0, True, "visibility_cycle_out_of_range"), (True, True, "visibility_cycle_out_of_range"),
                                       (1, 1, "Panel visibility must be boolean"), (1, "no", "Panel visibility must be boolean")):
            with self.subTest(cycle=cycle, visible=visible), self.assertRaisesRegex(ValueError, reason):
                overlay.visibility_packet(cycle, visible)


class PythonLimitSitesTests(unittest.TestCase):
    """Each Python limit site follows the single library constant, not a copy."""

    @staticmethod
    def outcome(call, seconds):
        """The error a site raised for ``seconds`` (its own reason), or None when it returned."""
        stderr = io.StringIO()
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(stderr):
                call(seconds)
        except (ValueError, RuntimeError) as error:
            return type(error).__name__, str(error)
        except SystemExit as error:
            return "SystemExit", error.code, "argument --seconds: invalid choice" in stderr.getvalue()
        return None

    def test_bridge_connect_budget_and_ready_wait_move_together(self):
        """A3 (2026-11-07): the bridge's connect watchdog and its clients' ready wait share one source.

        The bridge gives up on its connect after ``BRIDGE_CONNECT_BUDGET_SECONDS``
        and names the stop; the clients wait that long plus the margin, so the
        named report arrives before any escalation. The default observer run
        must still leave at least three reads after the baseline window, the
        ready wait and the marker warmup. The numbers are cloud choices; the
        headset check of the budget is a separately approved device step.
        """
        from sightcircuit.hud import marker
        from scripts import hud_marker_observer

        self.assertGreaterEqual(contract.BRIDGE_CONNECT_BUDGET_SECONDS, 1)
        self.assertGreaterEqual(contract.BRIDGE_READY_MARGIN_SECONDS, 1)
        self.assertEqual(contract.BRIDGE_READY_WAIT_SECONDS,
                         contract.BRIDGE_CONNECT_BUDGET_SECONDS + contract.BRIDGE_READY_MARGIN_SECONDS)
        self.assertEqual(marker.READY_TIMEOUT_SECONDS, contract.BRIDGE_READY_WAIT_SECONDS)
        header = (ROOT / "tools/hud_contract.hpp").read_text()
        self.assertIn(f"constexpr std::uint32_t kBridgeConnectBudgetSeconds = {contract.BRIDGE_CONNECT_BUDGET_SECONDS};",
                      header)
        # The budget constant is declared once, in the bridge's shared header, and no unit redefines it.
        self.assertIn("constexpr unsigned kWatchdogConnectSeconds = contract::kBridgeConnectBudgetSeconds;",
                      (ROOT / "tools/overlay_bridge.hpp").read_text())
        for path in manifest.NATIVE_SOURCES:
            self.assertNotRegex((ROOT / path).read_text(), r"kWatchdogConnectSeconds\s*=\s*\d", path)
        client = (ROOT / "sightcircuit/overlay.py").read_text()
        self.assertIn("self.ready.wait(BRIDGE_READY_WAIT_SECONDS)", client)
        self.assertNotRegex(client, r"ready\.wait\(\d")
        self.assertNotRegex((ROOT / "sightcircuit/hud/marker.py").read_text(), r"READY_TIMEOUT_SECONDS\s*=\s*\d")
        # The documented run (docs/guides/hud-checkpoint.md) is --seconds 20: three samples at five reads per
        # second must fit after the worst-case baseline, ready wait and warmup.
        self.assertEqual(hud_marker_observer.MARKER_WARMUP_SECONDS, 2.0)
        remaining = (20 - hud_marker_observer.BASELINE_WINDOW_SECONDS - contract.BRIDGE_READY_WAIT_SECONDS -
                     hud_marker_observer.MARKER_WARMUP_SECONDS)
        self.assertGreaterEqual(remaining, 3 / 5)
        # A healthy connect inside the budget leaves the marker displayed for most of the run.
        self.assertLess(contract.BRIDGE_CONNECT_BUDGET_SECONDS, 20 / 2)

    def test_visibility_event_bound_is_a_cloud_default_the_bridge_takes_from_the_header(self):
        """The bound on a hide request's hidden event (F1) is one pinned value, unmeasured on the Frame.

        Its derivation: at least a dozen of the bridge's 20 ms event polls, ten
        times the illustrative 25 ms request-to-hidden term of the fallback
        costing, and at most half of the fastest costed cycle (500 ms at two
        per second). The hidden-event delivery measurement (F3) replaces it.
        """
        bound = contract.VISIBILITY_EVENT_BOUND_NS
        self.assertEqual(bound, 250_000_000)
        self.assertGreaterEqual(bound, 12 * 20_000_000)
        self.assertGreaterEqual(bound, 10 * 25_000_000)
        self.assertLessEqual(bound, 500_000_000 // 2)
        self.assertIn(f"constexpr std::uint64_t kVisibilityEventBoundNs = {bound}ULL;",
                      (ROOT / "tools/hud_contract.hpp").read_text())
        sensing = (ROOT / "tools/overlay_bridge_sensing.cpp").read_text()
        self.assertIn("contract::kVisibilityEventBoundNs", sensing)
        for path in manifest.NATIVE_SOURCES:
            if path != "tools/hud_contract.hpp":
                self.assertNotIn(str(bound), (ROOT / path).read_text(), path)
        # The seven lines are named once each in the Python contract and written by the reporting unit alone.
        self.assertEqual(len(set(contract.VISIBILITY_LINES)), 7)
        self.assertEqual(set(contract.VISIBILITY_LINES),
                         {"hide_requested", "hide_returned", "overlay_hidden", "show_requested", "show_returned",
                          "overlay_shown", "visibility_event_missing"})
        reporting = (ROOT / "tools/overlay_bridge_reporting.cpp").read_text()
        for line in contract.VISIBILITY_LINES:
            with self.subTest(line=line):
                self.assertIn(f'"{line}"', reporting)
                for path in manifest.NATIVE_SOURCES:
                    if path != "tools/overlay_bridge_reporting.cpp":
                        self.assertNotIn(f'"{line}"', (ROOT / path).read_text(), path)

    def test_marker_duration_sites(self):
        from sightcircuit.hud import marker, observation
        from scripts import hud_marker_check, hud_marker_observer

        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        absent_bridge = Path(temporary.name) / "absent-bridge"
        stop = threading.Event()
        observer_report = dict(hud_marker_observer.new_report(), status="rejected", exit_code=1,
                               maximum_processing_fps=5, eye_identity_assigned=False, composition_verified=False,
                               unseen_or_occluded_copies_established=False)
        argparse_rejected = ("SystemExit", 2, True)
        past_bound = object()  # Any outcome except the bound's own rejection.

        def worker(seconds):
            # Stubs stop a worker that passed its bound before it installs handlers, starts the process's stop
            # relay (whose thread would outlive the test in this process) or starts a marker.
            with patch.object(hud_marker_check, "stop_on_signals", return_value=threading.Event()), patch.object(
                    hud_marker_check, "MarkerClient", side_effect=RuntimeError("marker_run_not_started")):
                return hud_marker_check.worker({"seconds": seconds, "validation_only": True})

        # (module, call, outcome below and above the bounds, outcome at each bound)
        sites = (
            (marker, lambda s: marker.MarkerClient(absent_bridge, validation_only=True).start_marker(s, stop),
             ("ValueError", "marker_duration_out_of_bounds"), ("RuntimeError", "native_marker_bridge_not_built")),
            (marker, lambda s: marker.validate_worker_report(
                dict(marker.new_report(), status="error", exit_code=1, seconds_requested=s), 1),
             ("ValueError", "invalid_marker_worker_report"), None),
            (hud_marker_check, worker, ("ValueError", "invalid_marker_options"), past_bound),
            (hud_marker_check, lambda s: hud_marker_check.main(["--seconds", str(s)]), argparse_rejected, None),
            # A validation marker client: since L24 a real-output one (or none) is refused before the bound.
            (hud_marker_observer, lambda s: hud_marker_observer.observe(
                None, s, stop, backend_factory=None, marker_client=marker.MarkerClient(absent_bridge, validation_only=True)),
             ("ValueError", "observer_duration_out_of_bounds"), ("ValueError", "observer_mirror_opt_in_required")),
            (hud_marker_observer, lambda s: hud_marker_observer.main(["--seconds", str(s)]), argparse_rejected, None),
            # The observer command's report contract, also applied before a mapping candidate.
            (observation, lambda s: observation.validate_observer_report(
                dict(observer_report, seconds_requested=s), 1),
             ("ValueError", "invalid_observer_worker_report"), None),
        )
        for index, (module, call, rejected, accepted) in enumerate(sites):
            for low, high in ((contract.MARKER_MIN_SECONDS, contract.MARKER_MAX_SECONDS), (2, 3)):
                with patch.object(module, "MARKER_MIN_SECONDS", low), patch.object(module, "MARKER_MAX_SECONDS", high):
                    for seconds in (low - 1, high + 1):
                        with self.subTest(site=index, bounds=(low, high), seconds=seconds):
                            self.assertEqual(self.outcome(call, seconds), rejected)
                    for seconds in (low, high):
                        with self.subTest(site=index, bounds=(low, high), seconds=seconds):
                            result = self.outcome(call, seconds)
                            if accepted is past_bound:
                                self.assertNotEqual(result, rejected)
                            else:
                                self.assertEqual(result, accepted)

    def test_display_age_sites(self):
        from sightcircuit.hud import qualification
        from sightcircuit.runtime import live

        client = OverlayClient(validation_only=True)
        client.frame_expiry_supported = True
        frame = (1, 1, bytes(contract.RGBA_BYTES))
        for cap in (contract.MAX_DISPLAY_AGE_NS, 50_000_000):
            with self.subTest(cap=cap), patch.object(overlay, "MAX_DISPLAY_AGE_NS", cap):
                with self.assertRaisesRegex(ValueError, "invalid_frame_expiry"):
                    client.submit_frame(*frame, expires_ns=time.monotonic_ns() + cap + 250_000_000)
                # The site reads the clock after this one, so exactly now + cap is within its bound.
                client.submit_frame(*frame, expires_ns=time.monotonic_ns() + cap)
        source, stopped = SimpleNamespace(kind="synthetic"), threading.Event()
        stopped.set()
        candidate = Mock(spec=qualification.MappingCandidate)
        for cap_ms in (contract.MAX_DISPLAY_AGE_MS, 20):
            with self.subTest(cap_ms=cap_ms), patch.object(live, "MAX_DISPLAY_AGE_MS", cap_ms), \
                    patch.object(qualification, "MAX_DISPLAY_AGE_NS", cap_ms * 1_000_000):
                with self.assertRaisesRegex(ValueError, "pipeline_limits_invalid"):
                    live.run_pipeline(source, None, None, 1, max_age_ms=cap_ms + 1, stop=stopped)
                self.assertEqual(live.run_pipeline(source, None, None, 1, max_age_ms=cap_ms, stop=stopped)["status"],
                                 "cancelled")
                with self.assertRaisesRegex(ValueError, "maximum_age"):
                    qualification.ValidationLedger(candidate, {}, 0, max_age_ns=cap_ms * 1_000_000 + 1)
                qualification.ValidationLedger(candidate, {}, 0, max_age_ns=cap_ms * 1_000_000)
        self.assertEqual(contract.MAX_DISPLAY_AGE_MS * 1_000_000, contract.MAX_DISPLAY_AGE_NS)

    def test_frame_side_site(self):
        client = OverlayClient(validation_only=True)
        side = contract.MAX_SIDE
        client.submit_frame(side, 1, bytes(side * contract.RGBA_BYTES))
        with self.assertRaisesRegex(ValueError, "Invalid RGBA overlay frame"):
            client.submit_frame(side + 1, 1, bytes((side + 1) * contract.RGBA_BYTES))
        with patch.object(overlay, "MAX_SIDE", 4), self.assertRaisesRegex(ValueError, "Invalid RGBA overlay frame"):
            client.submit_frame(5, 1, bytes(5 * contract.RGBA_BYTES))


@unittest.skipUnless(LINUX_BRIDGE, "Build scripts/build_overlay_bridge.sh first")
class NativeContractTests(unittest.TestCase):
    """The rebuilt bridge applies the generated values: validation modes, no OpenVR."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.env = dict(os.environ, VR_PATHREG_OVERRIDE=str(self.directory / "absent.vrpath"))

    def run_bridge(self, *arguments, data=b""):
        result = subprocess.run([str(DEFAULT_BRIDGE), *arguments], input=data, env=self.env,
                                capture_output=True, timeout=10)
        return result, [json.loads(line) for line in result.stdout.splitlines()]

    def render(self, name):
        path = self.directory / name
        result, messages = self.run_bridge("--render-calibration-marker", str(path))
        self.assertEqual(result.returncode, 0, messages)
        report = messages[-1]
        self.assertEqual((report["status"], report["exit_code"]), ("rendered", 0))
        self.assertIs(report["runtime_initialized"], False)
        self.assertIs(report["validation_only"], True)
        self.assertEqual(report["contract_digest"], native.contract_digest(), "rebuild the bridge")
        return path.read_bytes(), report

    def test_built_bridge_reports_the_current_contract(self):
        _, report = self.render("marker.rgba")
        self.assertEqual(report["config_digest"], contract.config_digest(HUD_CONFIG))
        described = report["marker"]
        self.assertEqual((described["width"], described["height"]), (HUD_CONFIG.width_px, HUD_CONFIG.height_px))
        self.assertEqual(described["corner_ids"], list(MARKER.corner_ids))
        self.assertEqual(described["corner_order"], MARKER.corner_order)
        self.assertEqual((described["border_pixels"], described["tag_size_pixels"], described["tag_inset_pixels"]),
                         (MARKER.border_px, MARKER.tag_size_px, MARKER.tag_inset_px))
        self.assertEqual(described["config_id"], HUD_CONFIG.layout_id)
        for key in ("panel_width_m", "distance_m", "x_m", "y_m", "opacity"):
            self.assertAlmostEqual(described[key], getattr(HUD_CONFIG, key), places=6)

    def test_render_is_validation_only_and_never_replaces_a_file(self):
        existing = self.directory / "existing.rgba"
        existing.write_bytes(b"keep")
        for arguments, code in (((str(existing),), 1), ((), 64), (("",), 64),
                                ((str(self.directory / "a"), str(self.directory / "b")), 64)):
            with self.subTest(arguments=arguments):
                result, messages = self.run_bridge("--render-calibration-marker", *arguments)
                self.assertEqual((result.returncode, messages[-1]["exit_code"]), (code, code))
                self.assertEqual(messages[-1]["status"], "error")
                self.assertIs(messages[-1]["runtime_initialized"], False)
        self.assertEqual(existing.read_bytes(), b"keep")
        self.assertEqual(sorted(path.name for path in self.directory.iterdir()), ["existing.rgba"])

    @unittest.skipUnless(HAVE_NUMPY, "NumPy is required for the observer template")
    def test_native_marker_matches_observer_template_pixel_for_pixel(self):
        import numpy as np
        from sightcircuit.hud.observation import marker_template

        template = marker_template()
        self.assertEqual(template.shape, (HUD_CONFIG.height_px, HUD_CONFIG.width_px))
        for frame in (1, 2, 3):
            with self.subTest(frame=frame):
                data, _ = self.render(f"frame-{frame}.rgba")
                self.assertEqual(len(data), HUD_CONFIG.width_px * HUD_CONFIG.height_px * contract.RGBA_BYTES)
                rgba = np.frombuffer(data, np.uint8).reshape(HUD_CONFIG.height_px, HUD_CONFIG.width_px, 4)
                self.assertTrue((rgba[:, :, 3] == 255).all(), "native marker must be opaque")
                for channel in range(3):
                    mismatched = np.argwhere(rgba[:, :, channel] != template)
                    self.assertEqual(len(mismatched), 0, f"channel {channel}: first (y, x) {mismatched[:5].tolist()}")

    @unittest.skipUnless(HAVE_NUMPY and HAVE_CV2, "NumPy and OpenCV are required for the observer")
    def test_frame_three_decodes_the_native_tag_bits(self):
        """V4's shape: two clear baseline reads, then the marker analysed on read 3."""
        import numpy as np
        from sightcircuit.hud.contract import CaptureFormat
        from sightcircuit.hud.observation import BaselineGate, EmpiricalObservation, ObserverConfig

        data, report = self.render("marker.rgba")
        gray = np.frombuffer(data, np.uint8).reshape(HUD_CONFIG.height_px, HUD_CONFIG.width_px, 4)[:, :, 0]
        decoded = []
        for tag in range(len(MARKER.corner_ids)):
            x, y = MARKER.tag_origin(tag)
            value = 0
            for bit in range(MARKER.bits):
                bx, by = MARKER.bit_origin(bit)
                centre = gray[y + by + MARKER.bit_size_px // 2, x + bx + MARKER.bit_size_px // 2]
                value |= int(centre == MARKER.bit_set_value) << bit
            decoded.append(value)
        self.assertEqual(decoded, list(MARKER.corner_ids))
        self.assertEqual(decoded, report["marker"]["corner_ids"])

        frames = [np.full((360, 640, 3), level, np.uint8) for level in (40, 41, 40)]
        left, top = 100, 80
        frames[2][top:top + HUD_CONFIG.height_px, left:left + HUD_CONFIG.width_px] = gray[:, :, None]
        baseline = BaselineGate(deadline=10 ** 18)
        self.assertFalse(baseline.accept(frames[0], 1, 1, 0))
        self.assertTrue(baseline.accept(frames[1], 2, 2, 0))
        observation = EmpiricalObservation(ObserverConfig(expected_copies=1))
        observation.accept(frames[2], CaptureFormat.bgr(frames[2]), 3, 3, config_id=HUD_CONFIG.layout_id)
        diagnostics = observation.last_match_diagnostics
        self.assertEqual((diagnostics["sequence"], diagnostics["status"]), (3, "complete_copies"))
        self.assertEqual((diagnostics["complete_copy_count"], diagnostics["orphan_fragment_count"]), (1, 0))
        best = diagnostics["best_candidates"][0]
        self.assertEqual(best["failed_checks"], [])
        self.assertEqual((best["maximum_tag_mae"], best["maximum_bit_mae"]), (0.0, 0.0))
        right, bottom = left + HUD_CONFIG.width_px - 1, top + HUD_CONFIG.height_px - 1
        corners = np.array(observation.last_corners)
        expected = np.array([[[left, top], [right, top], [right, bottom], [left, bottom]]])
        self.assertEqual(corners.shape, expected.shape)
        self.assertLessEqual(np.abs(corners - expected).max(), 1)

    def test_marker_duration_bounds_follow_the_contract(self):
        for seconds in (contract.MARKER_MIN_SECONDS - 1, contract.MARKER_MAX_SECONDS + 1):
            with self.subTest(seconds=seconds):
                result, messages = self.run_bridge("--validate-calibration-marker", "--seconds", str(seconds))
                self.assertEqual(result.returncode, 64)
                self.assertEqual(messages[-1]["error"], "seconds_out_of_range")
        process = subprocess.Popen([str(DEFAULT_BRIDGE), "--validate-calibration-marker", "--seconds",
                                    str(contract.MARKER_MAX_SECONDS)], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, env=self.env)
        try:
            self.assertEqual(json.loads(process.stdout.readline())["event"], "ready")
            process.send_signal(signal.SIGTERM)
            output, _ = process.communicate(timeout=5)
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate(timeout=3)
        report = json.loads(output.splitlines()[-1])
        self.assertEqual((report["status"], report["seconds_requested"]), ("stopped", contract.MARKER_MAX_SECONDS))
        self.assertEqual(report["display_deadline_ns"] - report["native_started_ns"],
                         contract.MARKER_MAX_SECONDS * 1_000_000_000)

    def test_packet_limits_follow_the_contract(self):
        def frame(width, height):
            return packet(contract.OPCODE_FRAME, struct.pack(contract.FRAME_PREFIX_FORMAT, width, height) +
                          bytes(width * height * contract.RGBA_BYTES))

        def settings(**values):
            fields = dict(dataclasses.asdict(PanelSettings()), **values)
            return packet(contract.OPCODE_SETTINGS, struct.pack(
                contract.SETTINGS_FORMAT, *(fields[name] for name, _ in contract.SETTINGS_FIELDS)))

        accepted = frame(contract.MAX_SIDE, 1) + frame(1, contract.MAX_SIDE)
        for name, low, high in PANEL_LIMITS:
            accepted += settings(**{name: low}) + settings(**{name: high})
        accepted += overlay.visibility_packet(0, True) + overlay.visibility_packet(2 ** 32 - 1, True)
        result, messages = self.run_bridge("--validate-stdin", data=accepted + packet(contract.OPCODE_STOP))
        self.assertEqual(result.returncode, 0, messages)
        self.assertEqual((messages[-1]["frames_received"], messages[-1]["settings_received"],
                          messages[-1]["visibility_requests_received"]), (2, 2 * len(PANEL_LIMITS), 2))
        opcodes = (contract.OPCODE_FRAME, contract.OPCODE_SETTINGS, contract.OPCODE_STOP,
                   contract.OPCODE_EXPIRING_FRAME, contract.OPCODE_VISIBILITY, contract.OPCODE_OBSERVED_FRAME,
                   contract.OPCODE_OBSERVED_BOXES)
        rejected = [(frame(contract.MAX_SIDE + 1, 1), "invalid_rgba_frame"),
                    (frame(1, contract.MAX_SIDE + 1), "invalid_rgba_frame"),
                    (packet(max(opcodes) + 1), "invalid_packet_header"), (packet(0), "invalid_packet_header"),
                    (packet(contract.OPCODE_OBSERVED_BOXES), "boxes_need_a_panel_each"),  # Validation shows nothing of a box.
                    (packet(contract.OPCODE_SETTINGS, bytes(struct.calcsize(contract.SETTINGS_FORMAT) - 1)),
                     "invalid_packet_size"),
                    (packet(contract.OPCODE_VISIBILITY, bytes(struct.calcsize(contract.VISIBILITY_FORMAT) - 1)),
                     "invalid_packet_size"),
                    (packet(contract.OPCODE_VISIBILITY, bytes(struct.calcsize(contract.VISIBILITY_FORMAT) + 1)),
                     "invalid_packet_size"),
                    (packet(contract.OPCODE_VISIBILITY, struct.pack(contract.VISIBILITY_FORMAT, 1, 2)), "invalid_visibility"),
                    (b"FJO0" + packet(contract.OPCODE_STOP)[4:], "invalid_packet_magic")]
        for name, low, high in PANEL_LIMITS:
            rejected += [(settings(**{name: low - .01}), "panel_setting_out_of_range"),
                         (settings(**{name: high + .01}), "panel_setting_out_of_range")]
        for data, error in rejected:
            with self.subTest(data=data[:12], error=error):
                result, messages = self.run_bridge("--validate-stdin", data=data)
                self.assertEqual(result.returncode, 1, messages)
                self.assertIn(error, messages[-1]["error"])

    def test_expiry_cap_follows_the_contract(self):
        def expiring(deadline):
            return packet(contract.OPCODE_EXPIRING_FRAME,
                          struct.pack(contract.EXPIRING_FRAME_PREFIX_FORMAT, deadline, 1, 1) +
                          bytes(contract.RGBA_BYTES))

        process = subprocess.Popen([str(DEFAULT_BRIDGE), "--validate-stdin"], stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, env=self.env)
        events = queue.Queue()
        reader = threading.Thread(target=lambda: [events.put(json.loads(line)) for line in process.stdout],
                                  daemon=True)
        try:
            reader.start()
            self.assertEqual(events.get(timeout=3)["event"], "ready")
            # The bridge reads CLOCK_MONOTONIC after this, so exactly now + cap is within its bound and a
            # lower native cap rejects it. Rejection one nanosecond past the cap is in overlay_dispatch_fixture.cpp.
            process.stdin.write(expiring(time.monotonic_ns() + contract.MAX_DISPLAY_AGE_NS))
            process.stdin.flush()
            self.assertEqual(events.get(timeout=3)["event"], "frame_validated")
            process.stdin.write(expiring(time.monotonic_ns() + contract.MAX_DISPLAY_AGE_NS + 400_000_000))
            process.stdin.flush()
            while (event := events.get(timeout=3))["event"] == "frame_expired":
                pass
            self.assertEqual(event["error"], "invalid_frame_expiry")
            self.assertEqual(process.wait(timeout=3), 1)
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=3)
            process.stdin.close()
            reader.join(timeout=3)
            process.stdout.close()


if __name__ == "__main__":
    unittest.main()
