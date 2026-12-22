"""The camera helper's ``--export-frames`` mode on the fake build: camera export protocol version 4.

The fake backend serves memfd-backed linear NV12 and P010 frame sets with
synthetic content (``tools/camera_backend_fake.cpp``); this module renders the
same content independently in Python, with the fixed-point conversion that
``tools/camera_ycbcr.hpp`` defines, and compares every delivered pixel. It also
pins the protocol constants, the packet framing byte for byte, pacing and the
dropped counts, every end reason the fake can provoke, the refusals, and that
the mode writes no file but its one empty lock file (on the CPU path, and on
the GPU path, where the helper turns the driver's shader cache off: nothing
under ``HOME`` or ``XDG_CACHE_HOME`` either). The GPU path runs when a software
Vulkan driver (lavapipe) is installed and is skipped otherwise; on the runner
CI installs it: the export through it, each of its import strategies against
the CPU path byte for byte (``tests/fixtures/camera_gpu_strategy_fixture.cpp``),
and the read-only ``--query-gpu`` mode, whose record's schema is pinned here
and which writes no file either.
No test touches a camera, the SDK headers or the Client Library.
"""
import glob
import hashlib
import json
import os
from pathlib import Path
import pty
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/build_camera_helper.sh"
PROTOCOL_HEADER = ROOT / "tools/camera_export_protocol.hpp"
MAGIC = b"SCCF"
PREFIX = struct.Struct("<4sIII")
END_REASONS = {"max_seconds", "max_frames", "stop_signal", "headset_removed", "standby", "sdk_error",
               "pixel_path_error", "watchdog", "consumer_stalled"}
# The exact header fields of each kind, as the generated contract header lists them (kReadyFields and so on).
READY_KEYS = ("kind", "protocol", "backend", "pixel_path", "build", "delivered_format", "cameras", "limits", "confirmation")
FRAME_KEYS = ("kind", "sequence", "frame_set_sequence", "frame_id", "camera_index", "exposure_ns", "monotonic_ns",
              "realtime_ns", "width", "height", "fourcc", "stride_bytes", "buffer_bytes", "derivation",
              "acquisition_format", "dropped_since_last")
END_KEYS = ("kind", "reason", "counts", "elapsed_ns", "digests", "confirmation")
ACQUISITION_KEYS = ("drm_fourcc", "modifier", "plane_count", "planes", "pixel_format", "encoding", "transfer", "primaries")
COUNT_KEYS = ("exported", "dropped", "acquire_failures", "release_failures")
# The run facts the helper puts under ready.build beyond --describe's (scalars, as the contract allows).
BUILD_KEYS = {"build_commit", "build_dirty", "sdk_release", "compiler", "contract_digest", "pixel_path_facts",
              "camera_index_mapping", "frame_timeout_ms", "presence_gap_ns", "hello_camera_count", "monotonic_ns",
              "realtime_ns", "controls_digest_start"}
# The fake's export scenarios: (pixel format, encoding, width, height).
SHAPES = {"export_nv12": ("nv12", "bt709", 62, 32), "export_nv12_tiny": ("nv12", "bt709", 8, 4),
          "export_nv12_bt601": ("nv12", "bt601", 62, 32), "export_p010": ("p010", "bt2020", 62, 32)}
KR_KB = {"bt601": (0.299, 0.114), "bt709": (0.2126, 0.0722), "bt2020": (0.2627, 0.0593)}
# The gpu_convert path's import strategies, in the order the driver is asked.
IMPORT_STRATEGIES = ("plane_views_uint", "plane_views_unorm", "ycbcr_sampler")
# What the GPU path reports about itself (ready.build.pixel_path_facts): scalars only.
GPU_FACT_KEYS = {"path", "device_name", "device_type", "api_version", "driver_version", "queue_family", "import",
                 "image_format_list", "sampler_ycbcr_conversion_feature", "device_extensions", "shader_source_sha256",
                 "chroma_siting", "fixed_point_bits", "import_strategy", "import_strategy_results", "chroma_location"}
# The --query-gpu record: its envelope, the "gpu" object, one format, one tiling, and the image-format rows.
QUERY_RECORD_KEYS = {"report_kind", "schema_version", "backend", "contract", "event", "opened", "error", "gpu",
                     "pixels_read", "images_saved", "controls_written", "exclusive_control_requested", "led_written",
                     "camera_data_fields", "persistence"}
QUERY_GPU_KEYS = {"device", "modifier_extension", "programs", "columns", "formats", "trial_image"}
QUERY_PROGRAM_KEYS = {"plane_views_uint", "plane_views_unorm", "ycbcr_sampler_nv12", "ycbcr_sampler_p010"}
QUERY_COLUMNS = ["mutable_format", "view_formats", "transfer_src", "vk_result", "max_width", "max_height",
                 "external_memory_features", "compatible_handle_types"]
QUERY_FORMAT_KEYS = {"format", "vk_format", "modifiers_listed", "tilings", "modifiers_omitted"}
QUERY_TILING_KEYS = {"tiling", "modifier", "listed", "plane_count", "features", "sampled_image", "midpoint_chroma_samples",
                     "cosited_chroma_samples", "ycbcr_linear_filter", "ycbcr_separate_reconstruction_filter",
                     "ycbcr_explicit_reconstruction", "ycbcr_explicit_forceable", "disjoint", "image_format"}
QUERY_TRIAL_KEYS = {"basis", "format", "modifier", "width", "height", "planes", "buffer_bytes", *IMPORT_STRATEGIES}
# MUTABLE_FORMAT off and on, by format list, by usage: the first three columns of the twelve rows, in order.
QUERY_ROW_HEADS = [[mutable, views, transfer] for mutable in (0, 1) for views in ("none", "uint", "unorm")
                   for transfer in (0, 1)]
UBWC_MODIFIER = "0x0500000000000001"
# How a GPU-path run of the fake's UBWC frame set may end (export_ubwc under auto), by where the driver stops it:
# the layout refused before any strategy is chosen (UBWC_LAYOUT_REFUSAL, gpu_convert's decide()), or a strategy
# chosen and the import of the fake's synthetic plane table refused (import_modifier()), as Turnip does with
# vkCreateImage(modifier):VkResult=-1000158000 (VK_ERROR_INVALID_DRM_FORMAT_MODIFIER_PLANE_LAYOUT_EXT).
UBWC_LAYOUT_REFUSAL = (r"camera_0:(modifier_import_unsupported_by_device|modifier_unknown_to_driver|"
                       r"modifier_plane_count_disagrees_with_driver|modifier_not_sampleable|no_import_strategy):")
UBWC_IMPORT_REFUSAL = (r"camera_0:((vkCreateImage\(modifier\)|vkGetMemoryFdPropertiesKHR|vkAllocateMemory\(import\)|"
                       r"vkBindImageMemory):VkResult=-\d+|buffer_smaller_than_driver_layout:\d+<\d+|"
                       r"no_memory_type_for_dma_buf_import)$")
UBWC_GPU_FAILURE = rf"^(gpu_convert_open_failed:|{UBWC_LAYOUT_REFUSAL}|{UBWC_IMPORT_REFUSAL})"
VK_FORMATS = {"nv12": 1000156003, "p010": 1000156013}  # G8_B8R8_2PLANE_420_UNORM, G10X6_B10X6R10X6_2PLANE_420_UNORM_3PACK16


# ---- the reference rendering: the fake's content and the shared conversion --------------

def q16(encoding):
    kr, kb = KR_KB[encoding]
    kg = 1 - kr - kb
    return [round(v * 65536) for v in (2 * (1 - kr), -2 * (1 - kb) * kb / kg, -2 * (1 - kr) * kr / kg, 2 * (1 - kb))]


def channel(accumulator, sample_max):
    accumulator += 32768
    if accumulator < 0:
        return 0
    value = min(accumulator >> 16, sample_max)
    return value if sample_max == 255 else (value * 255 + 511) // 1023


def to_bgr(y, cb, cr, sample_max, encoding):
    cr_r, cb_g, cr_g, cb_b = q16(encoding)
    half = (sample_max + 1) // 2
    d_cb, d_cr, luma = cb - half, cr - half, y << 16
    return (channel(luma + cb_b * d_cb, sample_max), channel(luma + cb_g * d_cb + cr_g * d_cr, sample_max),
            channel(luma + cr_r * d_cr, sample_max))


def synthetic(x, y, frame, camera, p010):
    """The fake's samples at (x, y) for the delivered frame set ``frame`` (from 1) and ``camera``."""
    if y < 2 and x < 2:
        y8 = 255
    elif y < 2 and x < 4:
        y8 = 0
    else:
        y8 = (x * 4 + y * 2 + frame * 7 + camera * 64) & 0xFF
    cx, cy = x // 2, y // 2
    exact_chroma = cy == 0 and cx < 2
    cb8 = 128 if exact_chroma else (cx * 8 + frame * 3 + 96) & 0xFF
    cr8 = 128 if exact_chroma else (cy * 8 + frame * 5 + camera * 32 + 160) & 0xFF
    if not p010:
        return y8, cb8, cr8
    exact_luma = y < 2 and x < 4
    y10 = (1023 if y8 else 0) if exact_luma else y8 * 4 + ((x + y) & 3)
    return y10, 512 if exact_chroma else cb8 * 4 + 1, 512 if exact_chroma else cr8 * 4 + 2


def expected_rows(scenario, frame, camera):
    pixel_format, encoding, width, height = SHAPES[scenario]
    p010 = pixel_format == "p010"
    sample_max = 1023 if p010 else 255
    stride = ((width + 3) // 4) * 12
    rows = bytearray(stride * height)
    for y in range(height):
        for x in range(width):
            rows[y * stride + x * 3: y * stride + x * 3 + 3] = bytes(to_bgr(*synthetic(x, y, frame, camera, p010),
                                                                          sample_max, encoding))
    return bytes(rows), stride


def header_contract_digest():
    """``kContractDigest`` of the generated header: what a helper built from this checkout has compiled in."""
    return re.search(r'constexpr char kContractDigest\[\] = "([0-9a-f]{64})";', PROTOCOL_HEADER.read_text()).group(1)


def parse_packets(data):
    """Every packet of a stream, as (header, payload); fails on any trailing or torn bytes."""
    packets = []
    offset = 0
    while offset < len(data):
        magic, version, header_bytes, payload_bytes = PREFIX.unpack_from(data, offset)
        assert magic == MAGIC, (magic, offset)
        assert version == 4, version
        assert header_bytes <= 16384 and payload_bytes <= 33554432
        offset += PREFIX.size
        header = json.loads(data[offset:offset + header_bytes].decode("utf-8"))
        offset += header_bytes
        payload = data[offset:offset + payload_bytes]
        assert len(payload) == payload_bytes, "torn payload"
        offset += payload_bytes
        packets.append((header, payload))
    assert offset == len(data)
    return packets


def software_vulkan_present():
    """A software ICD (lavapipe) that always yields a device, or an explicit driver override that exists.

    Pointing ``VK_ICD_FILENAMES`` and ``VK_DRIVER_FILES`` at a missing file runs this module as a machine
    without any Vulkan driver would: the GPU tests skip and the driverless cases are exercised.
    """
    overrides = [os.environ.get(name) for name in ("VK_ICD_FILENAMES", "VK_DRIVER_FILES") if os.environ.get(name)]
    if overrides:
        return any(Path(path).is_file() for value in overrides for path in value.split(os.pathsep))
    return bool(lavapipe_manifests())


def lavapipe_manifests():
    """The installed lavapipe driver manifests, which the stderr-capture tests list beside the chatty fixture driver."""
    found = []
    for pattern in ("/usr/share/vulkan/icd.d/*.json", "/etc/vulkan/icd.d/*.json", "/usr/local/share/vulkan/icd.d/*.json"):
        for path in sorted(glob.glob(pattern)):
            try:
                if "lvp" in json.loads(Path(path).read_text()).get("ICD", {}).get("library_path", ""):
                    found.append(path)
            except (OSError, ValueError):
                continue
    return found


class ProtocolConstantsTests(unittest.TestCase):
    def test_the_protocol_header_pins_camera_export_v4(self):
        """The generated header (sightcircuit.camera.contract, S7) carries the values this module tests against."""
        text = PROTOCOL_HEADER.read_text()
        strings = dict(re.findall(r"constexpr char (\w+)\[\] = \"([^\"]*)\";", text))
        numbers = {name: int(value) for name, value in re.findall(r"constexpr std::uint32_t (\w+) = (\d+);", text)}
        self.assertEqual(strings["kMagic"], "SCCF")
        self.assertEqual(strings["kProtocol"], "camera-export/4")
        self.assertEqual((numbers["kVersion"], numbers["kPrefixBytes"], numbers["kMaxHeaderBytes"], numbers["kMaxPayloadBytes"]),
                         (4, 16, 16384, 33554432))
        self.assertEqual((numbers["kPrefixMagicOffset"], numbers["kPrefixVersionOffset"], numbers["kPrefixHeaderBytesOffset"],
                          numbers["kPrefixPayloadBytesOffset"]), (0, 4, 8, 12))
        self.assertEqual((strings["kKindReady"], strings["kKindFrame"], strings["kKindEnd"]), ("ready", "frame", "end"))
        self.assertEqual(tuple(strings["kReadyFields"].split(",")), READY_KEYS)
        self.assertEqual(tuple(strings["kFrameFields"].split(",")), FRAME_KEYS)
        self.assertEqual(tuple(strings["kEndFields"].split(",")), END_KEYS)
        self.assertEqual(tuple(strings["kAcquisitionFormatFields"].split(",")), ACQUISITION_KEYS)
        self.assertEqual(tuple(strings["kCountFields"].split(",")), COUNT_KEYS)
        self.assertEqual(strings["kPlaneFields"], "offset,stride,size")
        self.assertEqual(strings["kLimitFields"], "fps,max_seconds,max_frames")
        self.assertEqual(strings["kFourcc"], "BGR3")
        self.assertEqual((strings["kPixelPathCpuLinear"], strings["kPixelPathGpuConvert"]), ("cpu_linear", "gpu_convert"))
        self.assertEqual((strings["kDerivationCpuConverted"], strings["kDerivationGpuConverted"]), ("cpu_converted", "gpu_converted"))
        self.assertEqual({strings[f"kEndReason{name}"] for name in ("MaxSeconds", "MaxFrames", "StopSignal", "HeadsetRemoved",
                                                                     "Standby", "SdkError", "PixelPathError", "Watchdog",
                                                                     "ConsumerStalled")},
                         END_REASONS)
        self.assertEqual(strings["kPixelPathUndecided"], "undecided")
        self.assertEqual((numbers["kMinFps"], numbers["kMaxFps"], numbers["kMinSeconds"], numbers["kMaxSeconds"],
                          numbers["kMinFrames"], numbers["kMaxFrames"]), (1, 10, 1, 1800, 1, 18000))
        self.assertEqual((numbers["kMaxSide"], numbers["kMaxPlanes"], numbers["kCameraCount"]), (4096, 4, 2))
        self.assertRegex(strings["kContractDigest"], r"^[0-9a-f]{64}$")
        # Constants only: no function, no class, no include beyond <cstdint>.
        body = text.split("namespace sightcircuit_camera_export {", 1)[1]
        self.assertFalse(re.search(r"\b(class|struct|inline|return)\b", body))
        self.assertEqual(re.findall(r"#include <(\w+)>", text), ["cstdint"])

    def test_the_reference_coefficients_match_the_header(self):
        header = (ROOT / "tools/camera_ycbcr.hpp").read_text()
        for encoding in KR_KB:
            cr_r, cb_g, cr_g, cb_b = q16(encoding)
            self.assertIn(f"case YcbcrEncoding::{encoding}: c.cr_r = {cr_r}; c.cb_g = {cb_g}; c.cr_g = {cr_g}; c.cb_b = {cb_b};",
                          header)


@unittest.skipUnless(shutil.which("g++"), "C++ compiler required to build the fake camera helper")
class CameraExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = tempfile.TemporaryDirectory()
        result = subprocess.run(["bash", str(SCRIPT), "--fake", "--out", cls.build.name], cwd=ROOT,
                                capture_output=True, text=True, timeout=600)
        if result.returncode:
            cls.build.cleanup()
            raise AssertionError(result.stdout + result.stderr)
        cls.binary = Path(cls.build.name) / "sightcircuit-camera-helper-fake"
        cls.vulkan_warmup = cls.warm_software_vulkan()
        if cls.vulkan_warmup is not None:  # One line in every log that ran it: how long the first load took here.
            print(f"software Vulkan warm-up: {cls.vulkan_warmup}", file=sys.stderr, flush=True)

    # The software Vulkan driver's first load on a fresh runner (lavapipe and its LLVM, installed by the job just
    # before) is paid once, here, before any judged run. Twice (x86_64 on 2026-12-02, ARM64 on 2026-12-03) the
    # first GPU test of this class ended on the helper's 10 s watchdog around the GPU path's open(): its driver's
    # text never came back as notes, so open() had not returned. A warm-up run is the same gpu_convert export the
    # tests run, with a generous timeout of its own; if the helper's watchdog ends it, the libraries it was loading
    # stay loaded and it runs once more. Its outcome is reported in a failure's summary and judged nowhere: every
    # test judges its own runs exactly as before, and the helper's watchdog is the same.
    WARMUP_ATTEMPTS = 2

    @classmethod
    def warm_software_vulkan(cls):
        if not software_vulkan_present():
            return None
        attempts = []
        for _ in range(cls.WARMUP_ATTEMPTS):
            with tempfile.TemporaryDirectory() as runtime, tempfile.TemporaryDirectory() as cwd:
                env = {key: value for key, value in os.environ.items() if key != "XDG_RUNTIME_DIR"}
                env["XDG_RUNTIME_DIR"] = runtime
                started = time.monotonic()
                try:
                    code = subprocess.run(
                        [str(cls.binary), "--export-frames", "--fps", "10", "--max-seconds", "8", "--max-frames", "1",
                         "--cameras", "0", "--parent-confirmed", "--pixel-path", "gpu_convert",
                         "--fake-scenario", "export_nv12"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, env=env, cwd=cwd, timeout=120).returncode
                except subprocess.TimeoutExpired:
                    code = "timeout"
                attempts.append({"exit_code": code, "seconds": round(time.monotonic() - started, 3)})
            if code == 0:
                break
        return attempts

    @classmethod
    def tearDownClass(cls):
        cls.build.cleanup()

    def setUp(self):
        self.runtime = tempfile.TemporaryDirectory()
        self.cwd = tempfile.TemporaryDirectory()
        self.tmp = tempfile.TemporaryDirectory()
        for directory in (self.runtime, self.cwd, self.tmp):
            self.addCleanup(directory.cleanup)
        self.env = {key: value for key, value in os.environ.items() if key not in ("XDG_RUNTIME_DIR", "TMPDIR")}
        self.env["XDG_RUNTIME_DIR"] = self.runtime.name
        self.env["TMPDIR"] = self.tmp.name

    # -- running the helper ----------------------------------------------------------

    def start(self, args, scenario=None, tty=True, env=None, stdout=subprocess.PIPE):
        command = [str(self.binary), *map(str, args)]
        if scenario:
            command += ["--fake-scenario", scenario]
        if tty:
            master, slave = pty.openpty()
            process = subprocess.Popen(command, stdin=slave, stdout=stdout, stderr=subprocess.PIPE, env=env or self.env,
                                       start_new_session=True, cwd=self.cwd.name)
            os.close(slave)
            process.pty_master = master
        else:
            process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=stdout, stderr=subprocess.PIPE,
                                       env=env or self.env, start_new_session=True, cwd=self.cwd.name)
            process.pty_master = None
        self.addCleanup(self.reap, process)
        return process

    @staticmethod
    def reap(process):
        if process.poll() is None:
            process.kill()
            process.communicate(timeout=5)
        if process.pty_master is not None:
            try:
                os.close(process.pty_master)
            except OSError:
                pass
            process.pty_master = None

    def finish(self, process, timeout=30):
        try:
            out, err = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            self.fail("the helper did not exit")
        lines = [line for line in err.decode().splitlines() if line.strip()]
        # What the run left, for a failure message that names it (``run_summary``): kept before any check below.
        self.last_run = {"exit_code": process.returncode, "stdout": out, "stderr_lines": lines}
        records = []
        for line in lines:
            self.assertTrue(line.startswith("{"), f"stderr carries JSON lines only; got {line[:120]!r}")
            self.assertLessEqual(len(line), 8192)
            record = json.loads(line)
            self.assertEqual(record["report_kind"], "sightcircuit_camera_helper")
            self.assertEqual(record["backend"], "fake")
            records.append(record)
        return process.returncode, out, records

    def export(self, scenario, *extra, max_seconds=8, max_frames=4, fps=10, answer="yes\n", timeout=30, env=None):
        args = ["--export-frames", "--max-seconds", max_seconds, "--max-frames", max_frames, "--fps", fps, *extra]
        process = self.start(args, scenario, env=env)
        if answer is not None:
            os.write(process.pty_master, answer.encode())
        code, out, records = self.finish(process, timeout)
        packets = parse_packets(out) if out else []
        return code, packets, records

    def export_parent_confirmed(self, scenario, *extra, max_seconds=8, max_frames=4, fps=10, timeout=30):
        """As the Python supervisor runs it: stdin is /dev/null and the parent gives the confirmation."""
        args = ["--export-frames", "--max-seconds", max_seconds, "--max-frames", max_frames, "--fps", fps,
                "--parent-confirmed", *extra]
        process = self.start(args, scenario, tty=False)
        code, out, records = self.finish(process, timeout)
        return code, parse_packets(out) if out else [], records

    def final(self, records):
        """The run's one final record; without exactly one, the failure says what the run left instead."""
        finals = [record for record in records if record["event"] == "final"]
        if len(finals) != 1:
            raise AssertionError(f"{len(finals)} final records; {self.run_summary(records)}")
        return finals[0]

    def run_summary(self, records):
        """The last run's exit (the code, or the signal that ended it), its stderr records by event, its stdout
        packets with the end packet's reason (a watchdog writes an end packet and no final record), and the tail
        of stderr: what a failure message needs when the run did not end as expected."""
        run = getattr(self, "last_run", None)
        if run is None:
            return f"records: {[record.get('event') for record in records]}"
        code = run["exit_code"]
        if code is not None and code < 0:
            try:
                ended = f"signal {signal.Signals(-code).name}"
            except ValueError:
                ended = f"signal {-code}"
        else:
            ended = f"exit code {code}"
        try:
            packets = parse_packets(run["stdout"]) if run["stdout"] else []
            kinds = [header.get("kind") for header, _ in packets]
            end = next((header for header, _ in reversed(packets) if header.get("kind") == "end"), None)
            # The end packet's counts (exported, dropped, acquire and release failures), as of a watchdog message's
            # last rebuild. With the stderr records above (``hello`` follows the connect, which follows the pixel
            # path's open) they say how far the run got.
            stdout = (f"{len(run['stdout'])} stdout bytes in {len(packets)} packets {kinds}, end reason "
                      f"{None if end is None else end.get('reason')}, end counts "
                      f"{None if end is None else end.get('counts')}")
        except Exception as error:  # A torn stream is itself what the message must say.
            stdout = f"{len(run['stdout'])} stdout bytes that do not parse as packets ({type(error).__name__}: {error})"
        events = [record.get("event") for record in records]
        tail = [line[:300] for line in run["stderr_lines"][-6:]]
        warmup = getattr(type(self), "vulkan_warmup", None)
        return (f"{ended}; {len(records)} stderr records {events}; {stdout}; stderr tail: {tail}; "
                f"software Vulkan warm-up: {warmup}")

    # -- schema ------------------------------------------------------------------------

    def check_stream(self, packets, scenario=None, camera_indices=(0,), pixel_path="cpu_linear", undecided=False,
                     controls_read=True):
        """One ready first, one end last, frames in between, each with exactly the contract's fields in its order.

        The ready names the pixel path; ``undecided`` is the ready of a run that ended under ``auto`` before its
        first frame set chose the path, and no frame follows it. ``controls_read`` says whether the start control
        state had been read when the ready went out (the handshake's camera count is known once the connect succeeded).
        """
        self.assertGreaterEqual(len(packets), 2, packets)
        ready, end = packets[0][0], packets[-1][0]
        self.assertEqual(ready["kind"], "ready")
        self.assertEqual(end["kind"], "end")
        self.assertEqual([header["kind"] for header, _ in packets[1:-1]], ["frame"] * (len(packets) - 2))
        self.assertEqual(tuple(ready), READY_KEYS)
        self.assertEqual(ready["protocol"], 4)
        self.assertEqual(ready["backend"], "fake")
        self.assertEqual(ready["pixel_path"], "undecided" if undecided else pixel_path)
        if undecided:
            self.assertEqual(len(packets), 2, "a frame never follows an undecided ready")
        self.assertEqual(ready["delivered_format"], {"fourcc": "BGR3"})
        self.assertEqual(ready["cameras"], list(camera_indices))
        self.assertEqual(tuple(ready["limits"]), ("fps", "max_seconds", "max_frames"))
        self.assertIn(ready["confirmation"], ("terminal", "parent"))
        self.assertEqual(end["confirmation"], ready["confirmation"])
        build = ready["build"]
        self.assertEqual(set(build), BUILD_KEYS | ({"build_commit_reason"} if build["build_commit"] is None else set()))
        self.assertIsNone(build["sdk_release"])
        if build["pixel_path_facts"]:  # empty when the named path did not open
            self.assertEqual(build["pixel_path_facts"]["path"], "cpu_linear" if undecided else pixel_path)
        if controls_read:
            self.assertEqual(build["hello_camera_count"], 2)
            self.assertRegex(build["controls_digest_start"], r"^[0-9a-f]{64}$")
            self.assertEqual(end["digests"]["controls_start"], build["controls_digest_start"])
        else:
            self.assertIn(build["hello_camera_count"], (None, 2))  # null when the run ended before the connect
            self.assertIsNone(build["controls_digest_start"])
        self.assertRegex(build["contract_digest"], r"^[0-9a-f]{64}$")
        self.assertEqual(build["contract_digest"], header_contract_digest())  # The header it was built from.
        for value in build.values():  # scalars, or objects of scalars: no arrays anywhere
            for scalar in (value.values() if isinstance(value, dict) else [value]):
                self.assertIsInstance(scalar, (str, int, bool, type(None)), build)
        self.assertEqual(packets[0][1], b"")
        self.assertEqual(packets[-1][1], b"")
        self.assertEqual(tuple(end), END_KEYS)
        self.assertIn(end["reason"], END_REASONS)
        self.assertEqual(tuple(end["counts"]), COUNT_KEYS)
        self.assertEqual(end["counts"]["exported"], len(packets) - 2)
        self.assertLessEqual(set(end["digests"]), {"controls_start", "controls_end", "offline_cal"})
        for digest in end["digests"].values():
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
        derivation = "gpu_converted" if pixel_path == "gpu_convert" else "cpu_converted"
        sequence = 0
        last_set = 0
        for header, payload in packets[1:-1]:
            sequence += 1
            self.assertEqual(tuple(header), FRAME_KEYS)
            self.assertEqual(header["sequence"], sequence)
            # One frame set per exported set, from 1, the same on both cameras of a set.
            self.assertIn(header["frame_set_sequence"], (last_set, last_set + 1))
            self.assertGreaterEqual(header["frame_set_sequence"], 1)
            if header["frame_set_sequence"] == last_set:
                self.assertEqual(header["camera_index"], 1)
            last_set = header["frame_set_sequence"]
            self.assertIn(header["camera_index"], camera_indices)
            self.assertEqual(header["fourcc"], "BGR3")
            self.assertEqual(header["derivation"], derivation)
            self.assertGreaterEqual(header["stride_bytes"], header["width"] * 3)
            self.assertEqual(header["buffer_bytes"], header["stride_bytes"] * header["height"])
            self.assertEqual(len(payload), header["buffer_bytes"])
            self.assertEqual(tuple(header["acquisition_format"]), ACQUISITION_KEYS)
            self.assertEqual(header["acquisition_format"]["plane_count"], len(header["acquisition_format"]["planes"]))
            self.assertRegex(header["acquisition_format"]["modifier"], r"^0x[0-9a-f]{16}$")
            self.assertGreater(header["monotonic_ns"], header["exposure_ns"])
            self.assertGreater(header["realtime_ns"], 10 ** 17)
            if scenario:
                pixel_format, encoding, width, height = SHAPES[scenario]
                self.assertEqual((header["width"], header["height"]), (width, height))
                self.assertEqual(header["acquisition_format"]["pixel_format"], pixel_format)
                self.assertEqual(header["acquisition_format"]["encoding"], encoding)
                self.assertEqual(header["acquisition_format"]["drm_fourcc"], "0x30313050" if pixel_format == "p010" else "0x3231564e")
                self.assertEqual(header["acquisition_format"]["modifier"], "0x0000000000000000")
        return ready, end

    def check_pixels(self, scenario, header, payload):
        """Every pixel against the reference rendering; the fake's frame_id is pass * 10 + camera."""
        frame = header["frame_id"] // 10
        expected, stride = expected_rows(scenario, frame, header["camera_index"])
        self.assertEqual(header["stride_bytes"], stride)
        self.assertEqual(payload, expected, f"{scenario}: frame {frame} camera {header['camera_index']} differs")
        # The exact blocks: white and black at the top-left, whatever the frame or encoding.
        self.assertEqual(payload[0:6], b"\xff\xff\xff\xff\xff\xff")
        self.assertEqual(payload[stride:stride + 6], b"\xff\xff\xff\xff\xff\xff")
        self.assertEqual(payload[6:12], b"\x00" * 6)
        self.assertEqual(payload[stride + 6:stride + 12], b"\x00" * 6)

    # -- the CPU path ------------------------------------------------------------------------

    def test_cpu_linear_converts_nv12_and_p010_exactly_in_every_encoding(self):
        for scenario in ("export_nv12", "export_nv12_bt601", "export_p010"):
            with self.subTest(scenario=scenario):
                code, packets, records = self.export(scenario, "--cameras", "0,1", "--pixel-path", "cpu_linear")
                self.assertEqual(code, 0)
                ready, end = self.check_stream(packets, scenario, camera_indices=(0, 1))
                self.assertEqual(end["reason"], "max_frames")
                self.assertEqual(end["counts"]["exported"], 4)
                self.assertEqual(end["digests"]["controls_end"], end["digests"]["controls_start"])
                frames = packets[1:-1]
                self.assertEqual([header["camera_index"] for header, _ in frames], [0, 1, 0, 1])
                self.assertEqual([header["frame_set_sequence"] for header, _ in frames], [1, 1, 2, 2])
                self.assertEqual(frames[0][0]["frame_id"] // 10, frames[1][0]["frame_id"] // 10)  # one frame set
                self.assertLess(frames[1][0]["frame_id"] // 10, frames[2][0]["frame_id"] // 10)
                self.assertEqual(ready["confirmation"], "terminal")
                for header, payload in frames:
                    self.check_pixels(scenario, header, payload)
                final = self.final(records)
                self.assertEqual(final["pixel_path_notes"], {"dma_buf_sync": "not_supported_by_descriptor"})
                self.assertEqual(final["cameras"], [0, 1])
                self.assertEqual((final["reason"], final["exported"], final["pixel_path"]), ("max_frames", 4, "cpu_linear"))
                self.assertIs(final["cleanup_ok"], True)
                self.assertIs(final["reader_deactivated"], True)
                self.assertIs(final["images_saved"], False)
                self.assertIs(final["pixels_read"], True)
                self.assertEqual(final["persistence"], "stdout_pipe_to_parent_only")
                self.assertEqual(final["fake_calls"][:3], ["connect", "control_state", "set_reader:true"])
                self.assertEqual(final["fake_calls"][-3:], ["set_reader:false", "control_state", "disconnect"])
                self.assertEqual(final["fake_calls"].count("acquire"), final["fake_calls"].count("release"))

    def test_auto_picks_the_cpu_path_for_a_linear_buffer(self):
        code, packets, records = self.export("export_nv12", max_frames=1)
        self.assertEqual(code, 0)
        ready, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(ready["pixel_path"], "cpu_linear")  # named by the ready, once the first set chose it
        self.assertEqual(ready["cameras"], [0])
        self.assertEqual(ready["build"]["camera_index_mapping"], "assumed_avcam0_left")
        self.assertEqual(ready["limits"], {"fps": 10, "max_seconds": 8, "max_frames": 1})
        self.check_pixels("export_nv12", *packets[1])
        # The first frame set chose the path and was released unexported; the second was exported.
        self.assertEqual(packets[1][0]["frame_id"] // 10, 2)
        self.assertEqual(packets[1][0]["dropped_since_last"], 1)
        self.assertEqual(end["counts"]["dropped"], 1)
        final = self.final(records)
        self.assertEqual(final["pixel_path"], "cpu_linear")
        self.assertEqual(final["fake_calls"][3:5], ["acquire", "release"])

    def test_tiny_frame_framing_byte_for_byte(self):
        process = self.start(["--export-frames", "--max-seconds", 5, "--max-frames", 1, "--fps", 10, "--pixel-path",
                              "cpu_linear"], "export_nv12_tiny")
        os.write(process.pty_master, b"yes\n")
        code, out, _ = self.finish(process)
        self.assertEqual(code, 0)
        # Walk the raw bytes: three packets, each prefix exactly as the header says.
        offset = 0
        seen = []
        while offset < len(out):
            self.assertEqual(out[offset:offset + 4], MAGIC)
            version, header_bytes, payload_bytes = struct.unpack_from("<III", out, offset + 4)
            self.assertEqual(version, 4)
            header_text = out[offset + 16:offset + 16 + header_bytes]
            header = json.loads(header_text.decode("utf-8"))
            self.assertEqual(header_text, header_text.strip())  # no newline or padding around the JSON
            payload = out[offset + 16 + header_bytes:offset + 16 + header_bytes + payload_bytes]
            seen.append((header, payload))
            offset += 16 + header_bytes + payload_bytes
        self.assertEqual(offset, len(out))
        self.assertEqual([header["kind"] for header, _ in seen], ["ready", "frame", "end"])
        header, payload = seen[1]
        expected, stride = expected_rows("export_nv12_tiny", 1, 0)
        self.assertEqual((header["width"], header["height"], header["stride_bytes"], header["buffer_bytes"]), (8, 4, 24, 96))
        self.assertEqual(stride, 24)
        self.assertEqual(payload, expected)
        self.assertEqual(len(payload), 96)
        self.assertEqual(header["frame_id"], 10)
        self.assertEqual(header["sequence"], 1)
        self.assertEqual(header["dropped_since_last"], 0)
        self.assertEqual(header["acquisition_format"]["planes"], [{"offset": 0, "stride": 8, "size": 32},
                                                                  {"offset": 32, "stride": 8, "size": 16}])
        # Rebuild the frame packet from its parts: the prefix is exactly these sixteen bytes.
        prefix = out[out.index(b"SCCF", 16):out.index(b"SCCF", 16) + 16]
        self.assertEqual(prefix, MAGIC + struct.pack("<III", 4, len(json.dumps(header, separators=(",", ":"))), 96))
        self.assertEqual(seen[0][1], b"")
        self.assertEqual(seen[2][1], b"")

    # -- pacing and bounds ------------------------------------------------------------------

    def test_pacing_drops_frame_sets_and_counts_them(self):
        code, packets, records = self.export("export_nv12", "--pixel-path", "cpu_linear", fps=5, max_frames=3)
        self.assertEqual(code, 0)
        ready, end = self.check_stream(packets, "export_nv12")
        final = self.final(records)
        frames = [header for header, _ in packets[1:-1]]
        self.assertEqual(frames[0]["dropped_since_last"], 0)
        # The fake runs at about 60 Hz; at 5 frames a second about eleven sets fall between exports.
        for header in frames[1:]:
            self.assertGreaterEqual(header["dropped_since_last"], 5, header)
            self.assertLessEqual(header["dropped_since_last"], 20, header)
        self.assertEqual(end["counts"]["dropped"], sum(header["dropped_since_last"] for header in frames))
        self.assertEqual(final["frame_sets"], end["counts"]["dropped"] + 3)
        self.assertEqual(final["passes"], final["frame_sets"])
        self.assertEqual(final["dropped"], end["counts"]["dropped"])
        self.assertGreaterEqual(end["elapsed_ns"], 350_000_000)
        self.assertLess(end["elapsed_ns"], 1_500_000_000)
        self.assertGreater(frames[1]["monotonic_ns"] - frames[0]["monotonic_ns"], 150_000_000)
        self.assertLess(frames[1]["frame_id"] // 10 - frames[0]["frame_id"] // 10 - 1, 21)

    def test_max_frames_and_max_seconds_end_the_run(self):
        code, packets, _ = self.export("export_nv12", "--cameras", "0,1", max_frames=3)
        self.assertEqual(code, 0)
        _, end = self.check_stream(packets, "export_nv12", camera_indices=(0, 1))
        self.assertEqual((end["reason"], end["counts"]["exported"]), ("max_frames", 3))
        self.assertEqual([header["camera_index"] for header, _ in packets[1:-1]], [0, 1, 0])
        started = time.monotonic()
        code, packets, _ = self.export("export_nv12", max_seconds=1, max_frames=1000, fps=1)
        elapsed = time.monotonic() - started
        self.assertEqual(code, 0)
        ready, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(ready["limits"], {"fps": 1, "max_seconds": 1, "max_frames": 1000})  # Version 3's frame bound, inside v4's.
        self.assertEqual(end["reason"], "max_seconds")
        self.assertIn(end["counts"]["exported"], (1, 2))
        self.assertGreaterEqual(end["elapsed_ns"], 1_000_000_000)
        self.assertLess(end["elapsed_ns"], 2_500_000_000)
        self.assertLess(elapsed, 6)
        self.assertGreater(end["counts"]["dropped"], 20)
        # Camera export v4's time bound is accepted and echoed; the frame bound ends the run long before it.
        code, packets, _ = self.export("export_nv12", max_seconds=1800, max_frames=2)
        self.assertEqual(code, 0)
        ready, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(ready["limits"], {"fps": 10, "max_seconds": 1800, "max_frames": 2})
        self.assertEqual((ready["protocol"], end["reason"], end["counts"]["exported"]), (4, "max_frames", 2))

    # -- the ends the agreement asks for, and the others --------------------------------------

    def test_headset_removal_and_standby_end_the_export(self):
        code, packets, records = self.export("export_removal", max_frames=50)
        self.assertEqual(code, 0)
        _, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(end["reason"], "headset_removed")
        self.assertGreaterEqual(end["counts"]["exported"], 1)
        self.assertGreater(end["counts"]["acquire_failures"], 5)
        final = self.final(records)
        self.assertRegex(final["detail"], r"^no_frame_set_for_ns:\d+$")
        self.assertGreater(int(final["detail"].split(":")[1]), 2_000_000_000)
        self.assertEqual(final["outcome"], "ok")
        self.assertEqual(final["reason"], "headset_removed")
        self.assertIs(final["cleanup_ok"], True)
        self.assertIs(final["reader_deactivated"], True)
        self.assertEqual(final["outcome_counts"]["no_frame"], end["counts"]["acquire_failures"])

        code, packets, records = self.export("export_standby", max_frames=50)
        self.assertEqual(code, 0)
        _, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(end["reason"], "standby")
        self.assertGreaterEqual(end["counts"]["exported"], 1)
        self.assertRegex(self.final(records)["detail"], r"^no_frame_set_for_ns:\d+$")
        self.assertEqual(self.final(records)["outcome_counts"]["unavailable"], end["counts"]["acquire_failures"])

    def test_stop_signals_end_cleanly_with_the_end_packet_last(self):
        # SIGQUIT too: a direct SIGQUIT is a stop, never the default exit with a core dump.
        cases = [(signal.SIGTERM, "cpu_linear"), (signal.SIGINT, "cpu_linear"), (signal.SIGQUIT, "cpu_linear")]
        if software_vulkan_present():
            cases.append((signal.SIGTERM, "gpu_convert"))  # the driver's threads must inherit the blocked mask
        for stop, pixel_path in cases:
            with self.subTest(signal=stop.name, pixel_path=pixel_path):
                process = self.start(["--export-frames", "--max-seconds", 20, "--max-frames", 600, "--fps", 10,
                                      "--pixel-path", pixel_path], "export_nv12")
                os.write(process.pty_master, b"yes\n")
                time.sleep(1.2)
                process.send_signal(stop)
                started = time.monotonic()
                code, out, records = self.finish(process)
                self.assertLess(time.monotonic() - started, 5)
                self.assertEqual(code, 130)
                packets = parse_packets(out)
                _, end = self.check_stream(packets, "export_nv12", pixel_path=pixel_path)
                self.assertEqual(end["reason"], "stop_signal")
                self.assertGreaterEqual(end["counts"]["exported"], 1)
                final = self.final(records)
                self.assertEqual((final["reason"], final["stop_signal"]), ("stop_signal", stop.name))
                self.assertIs(final["cleanup_ok"], True)
                self.assertEqual(final["fake_calls"][-3:], ["set_reader:false", "control_state", "disconnect"])

    def test_the_protection_record_comes_before_anything_else_and_says_both_hold(self):
        # The helper holds the raw frames: no core limit and not dumpable, said before any other record or packet.
        for confirmed in (False, True):
            with self.subTest(parent_confirmed=confirmed):
                code, packets, records = (self.export_parent_confirmed("export_nv12", max_frames=1) if confirmed
                                          else self.export("export_nv12", max_frames=1))
                self.assertEqual(code, 0)
                self.assertTrue(packets)
                self.assertEqual(records[0]["event"], "protection", records[:2])
                self.assertEqual((records[0]["core_limit_zero"], records[0]["not_dumpable"]), (True, True))
                self.assertEqual([record["event"] for record in records].count("protection"), 1)

    def test_the_watchdog_ends_a_hung_acquire_with_an_end_packet(self):
        for pixel_path, undecided in (("cpu_linear", False), ("auto", True)):
            with self.subTest(pixel_path=pixel_path):
                started = time.monotonic()
                code, packets, records = self.export("export_hang_in_acquire", "--pixel-path", pixel_path, "--timeout-ms", 1,
                                                     max_seconds=5, max_frames=5, timeout=20)
                self.assertEqual(code, 124)
                self.assertLess(time.monotonic() - started, 8)
                # The watchdog's pre-built message carries the ready too when none went out yet (auto).
                self.check_stream(packets, undecided=undecided)
                end = packets[-1][0]
                self.assertEqual(tuple(end), END_KEYS)
                self.assertEqual(end["reason"], "watchdog")
                self.assertEqual(end["counts"]["exported"], 0)
                self.assertEqual(end["counts"]["acquire_failures"], 0)
                self.assertIn("controls_start", end["digests"])
                self.assertFalse([record for record in records if record["event"] == "final"])
                # A test that expected a final record says what the run left instead: the exit and the end packet.
                with self.assertRaises(AssertionError) as caught:
                    self.final(records)
                message = str(caught.exception)
                for part in ("0 final records", "exit code 124", "end reason watchdog", "stderr tail"):
                    self.assertIn(part, message)
                for part in ("end counts", "software Vulkan warm-up"):  # What a next sighting needs besides.
                    self.assertIn(part, message)

    def test_a_run_ended_by_a_signal_is_named_when_a_final_record_was_expected(self):
        # A helper killed outright (here SIGKILL, as a driver crash would end it with SIGSEGV or SIGABRT) writes no
        # final record; the failure message names the signal, the records and the packets that did arrive.
        args = ["--export-frames", "--max-seconds", 8, "--max-frames", 5, "--fps", 10, "--pixel-path", "cpu_linear",
                "--timeout-ms", 1, "--parent-confirmed"]
        process = self.start(args, "export_hang_in_acquire", tty=False)
        time.sleep(1.0)
        os.kill(process.pid, signal.SIGKILL)
        code, out, records = self.finish(process)
        self.assertEqual(code, -signal.SIGKILL)
        with self.assertRaises(AssertionError) as caught:
            self.final(records)
        message = str(caught.exception)
        for part in ("0 final records", "signal SIGKILL", "stderr records", "stdout bytes", "stderr tail"):
            self.assertIn(part, message)

    def test_transport_loss_and_bad_metadata_end_with_sdk_error(self):
        code, packets, records = self.export("export_transport_lost", "--pixel-path", "cpu_linear", max_frames=50)
        self.assertEqual(code, 1)
        _, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(end["reason"], "sdk_error")
        self.assertEqual(end["counts"]["exported"], 1)
        self.assertNotIn("controls_end", end["digests"])  # the session was lost before the end read
        final = self.final(records)
        self.assertEqual((final["detail"], final["outcome"], final["exit_code"]), ("transport_lost", "transport_lost", 1))
        self.assertIs(final["cleanup_ok"], False)
        self.assertEqual(final["reader_deactivated"], "session_closed")
        self.assertEqual(final["fake_calls"][-1], "disconnect")

    def test_pixel_path_errors_release_the_frame_set_and_end(self):
        cases = (("export_ubwc", ["--pixel-path", "cpu_linear"], "camera_0:modifier_not_linear"),
                 ("export_bad_fd", ["--pixel-path", "cpu_linear"], "camera_0:buffer_descriptor_missing"))
        for scenario, extra, detail in cases:
            with self.subTest(scenario=scenario):
                code, packets, records = self.export(scenario, *extra)
                self.assertEqual(code, 1)
                _, end = self.check_stream(packets)
                self.assertEqual(end["reason"], "pixel_path_error")
                self.assertEqual(end["counts"]["exported"], 0)
                final = self.final(records)
                self.assertEqual((final["reason"], final["detail"], final["exit_code"]), ("pixel_path_error", detail, 1))
                self.assertIs(final["cleanup_ok"], True)
                calls = final["fake_calls"]
                self.assertEqual(calls[calls.index("acquire") + 1], "release")
                self.assertEqual(calls[-3:], ["set_reader:false", "control_state", "disconnect"])
        # A tiled buffer under auto needs the GPU path. The fake's buffer holds linear samples under the UBWC
        # modifier with a synthetic plane table, so no driver can import it correctly: the path does not open
        # (the ready is then "undecided"), the driver refuses the layout before any strategy is chosen, or, where
        # the driver accepts the modifier (Turnip on the Frame), a strategy is chosen and the import step refuses
        # the plane table. Never a frame; the stream is complete, the frame set released and the end last.
        code, packets, records = self.export("export_ubwc")
        self.assertEqual(code, 1)
        final = self.final(records)
        self.assertEqual(final["reason"], "pixel_path_error")
        detail = final["detail"]
        self.assertRegex(detail, UBWC_GPU_FAILURE)
        self.assertEqual(final["exported"], 0)
        self.assertIs(final["cleanup_ok"], True)
        calls = final["fake_calls"]
        self.assertEqual(calls[calls.index("acquire") + 1], "release")
        self.assertEqual(calls[-3:], ["set_reader:false", "control_state", "disconnect"])
        opened = not detail.startswith("gpu_convert_open_failed:")
        ready, end = self.check_stream(packets, pixel_path="gpu_convert", undecided=not opened)
        self.assertEqual(end["reason"], "pixel_path_error")
        self.assertEqual(end["counts"]["exported"], 0)
        if opened:
            # The path was told the layout before the ready: the facts name the strategy the driver's query accepted,
            # or "none" when it refused the layout first, and the final notes agree.
            facts = ready["build"]["pixel_path_facts"]
            self.assertEqual(set(facts), GPU_FACT_KEYS)
            refused_before_import = re.match(UBWC_LAYOUT_REFUSAL, detail) is not None
            expected = "none" if refused_before_import else facts["import_strategy"]
            self.assertIn(expected, ("none", *IMPORT_STRATEGIES))
            self.assertEqual(facts["import_strategy"], expected)
            self.assertEqual(facts["chroma_location"] in ("midpoint", "cosited_even"), expected == "ycbcr_sampler")
            self.assertEqual(final["pixel_path_notes"]["import_strategy"], expected)
            self.assertEqual(final["pixel_path_notes"]["frames_imported"], 0)
        # Without any Vulkan driver (the loader is pointed at a driver file that does not exist) the GPU path
        # does not open: the path was never chosen, so the ready says "undecided" and the end follows at once.
        process = self.start(["--export-frames", "--max-seconds", 8, "--max-frames", 4, "--fps", 10], "export_ubwc",
                             env=dict(self.env, VK_ICD_FILENAMES="/nonexistent/icd.json", VK_DRIVER_FILES="/nonexistent/icd.json"))
        os.write(process.pty_master, b"yes\n")
        code, out, records = self.finish(process)
        self.assertEqual(code, 1)
        _, end = self.check_stream(parse_packets(out), undecided=True)
        self.assertEqual(end["reason"], "pixel_path_error")
        self.assertTrue(self.final(records)["detail"].startswith("gpu_convert_open_failed:"), self.final(records)["detail"])
        self.assertEqual(self.final(records)["fake_calls"][3:5], ["acquire", "release"])
        # Named, the path is known whether or not it opens: the ready says gpu_convert, no frame, the end at once,
        # before any connect (the connect's facts are null).
        process = self.start(["--export-frames", "--max-seconds", 8, "--max-frames", 4, "--fps", 10, "--pixel-path",
                              "gpu_convert"], "export_nv12",
                             env=dict(self.env, VK_ICD_FILENAMES="/nonexistent/icd.json", VK_DRIVER_FILES="/nonexistent/icd.json"))
        os.write(process.pty_master, b"yes\n")
        code, out, records = self.finish(process)
        self.assertEqual(code, 1)
        packets = parse_packets(out)
        _, end = self.check_stream(packets, pixel_path="gpu_convert", controls_read=False)
        self.assertEqual(end["reason"], "pixel_path_error")
        self.assertEqual(packets[0][0]["build"]["pixel_path_facts"], {})
        final = self.final(records)
        self.assertTrue(final["detail"].startswith("pixel_path_open_failed:"), final["detail"])
        self.assertEqual(final["fake_calls"], [])
        # A plane table that claims fewer bytes than its rows need is refused before any read, on both paths.
        paths = ["cpu_linear"] + (["gpu_convert"] if software_vulkan_present() else [])
        for pixel_path in paths:
            with self.subTest(scenario="export_bad_plane_size", pixel_path=pixel_path):
                code, packets, records = self.export("export_bad_plane_size", "--pixel-path", pixel_path)
                self.assertEqual(code, 1)
                _, end = self.check_stream(packets, pixel_path=pixel_path)
                self.assertEqual(end["reason"], "pixel_path_error")
                self.assertEqual(self.final(records)["detail"], "camera_0:plane_size_too_small")

    def test_camera_selection(self):
        code, packets, _ = self.export("export_nv12", "--cameras", "1", "--pixel-path", "cpu_linear", max_frames=2)
        self.assertEqual(code, 0)
        ready, end = self.check_stream(packets, "export_nv12", camera_indices=(1,))
        for header, payload in packets[1:-1]:
            self.assertEqual(header["camera_index"], 1)
            self.assertEqual(header["frame_id"] % 10, 1)
            self.check_pixels("export_nv12", header, payload)
        code, packets, _ = self.export("export_nv12", "--cameras", "1,0", "--pixel-path", "cpu_linear", max_frames=2)
        self.assertEqual(code, 0)
        ready, _ = self.check_stream(packets, "export_nv12", camera_indices=(0, 1))
        self.assertEqual([header["camera_index"] for header, _ in packets[1:-1]], [0, 1])
        code, packets, records = self.export("export_one_camera", "--cameras", "1", "--pixel-path", "cpu_linear")
        self.assertEqual(code, 1)
        _, end = self.check_stream(packets, camera_indices=(1,))
        self.assertEqual(end["reason"], "sdk_error")
        self.assertTrue(self.final(records)["detail"].startswith("camera_missing:--cameras 1"), self.final(records)["detail"])
        self.assertEqual(end["counts"]["exported"], 0)
        code, packets, records = self.export("export_one_camera", "--cameras", "0,1")  # auto: the same end, after the first set
        self.assertEqual(code, 1)
        _, end = self.check_stream(packets, camera_indices=(0, 1))
        self.assertEqual(end["reason"], "sdk_error")

    def test_a_run_that_ends_before_its_path_is_chosen_still_writes_ready_then_end(self):
        """Frames come only after a ready that names the path; an early end gets a ready (undecided under auto) and an end."""
        # The service never serves a frame set: standby after the presence gap, no frame, exit 0.
        for pixel_path, undecided in (("auto", True), ("cpu_linear", False)):
            with self.subTest(case="never_ready", pixel_path=pixel_path):
                code, packets, records = self.export_parent_confirmed("export_never_ready", "--pixel-path", pixel_path,
                                                                       max_frames=50)
                self.assertEqual(code, 0)
                _, end = self.check_stream(packets, pixel_path="cpu_linear", undecided=undecided)
                self.assertEqual((end["reason"], end["counts"]["exported"]), ("standby", 0))
                self.assertGreater(end["counts"]["acquire_failures"], 10)
                self.assertEqual(self.final(records)["reason"], "standby")
        # The connect's control read is refused: no frame set, exit 2, and the connect's facts stay null.
        for pixel_path, undecided in (("auto", True), ("cpu_linear", False)):
            with self.subTest(case="permission_denied", pixel_path=pixel_path):
                code, packets, records = self.export_parent_confirmed("permission_denied", "--pixel-path", pixel_path)
                self.assertEqual(code, 2)
                _, end = self.check_stream(packets, pixel_path="cpu_linear", undecided=undecided, controls_read=False)
                self.assertEqual(end["reason"], "sdk_error")
                self.assertEqual(end["digests"], {"offline_cal": end["digests"]["offline_cal"]})
                final = self.final(records)
                self.assertEqual((final["outcome"], final["exit_code"]), ("permission_denied", 2))
                self.assertEqual(final["fake_calls"], ["connect", "control_state", "disconnect"])
        code, packets, _ = self.export("export_one_camera", "--pixel-path", "cpu_linear", max_frames=2)
        self.assertEqual(code, 0)
        _, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(end["counts"]["exported"], 2)

    def test_the_helper_reports_the_contract_digest_of_the_checkout_it_was_built_from(self):
        # ready.build.contract_digest (and, since 2026-12-01, the --describe record's) is what tells a helper built
        # without a notice change from one built with it (the watch sentence of 2026-11-30 moved the digest and left
        # the version at 3); the source and the reader refuse any other digest by name. The freshly built helper
        # gives the Python contract's digest, which is the generated header's.
        import sys
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from sightcircuit.camera import native
        code, packets, _ = self.export_parent_confirmed("export_nv12", max_frames=1)
        self.assertEqual(code, 0)
        ready, _ = self.check_stream(packets, "export_nv12")
        self.assertEqual(ready["build"]["contract_digest"], native.contract_digest())
        self.assertEqual(header_contract_digest(), native.contract_digest())

    def test_the_source_refuses_a_real_helper_of_another_contract_by_name(self):
        """This binary against a checkout that expects another digest (patched): the --describe check refuses it with
        nothing launched for the export; past that check (patched to agree), the reader refuses its ready before
        any frame, and the helper is stopped and reaped."""
        import sys
        from unittest import mock
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from sightcircuit.camera import native
        from sightcircuit.runtime.supervision import RECORD_AND_POLL
        from sightcircuit.sources import camera_helper
        for number in RECORD_AND_POLL.numbers:
            self.addCleanup(signal.signal, number, signal.getsignal(number))
        actual, other = native.contract_digest(), "5" * 64
        limits = {"fps": 10, "max_seconds": 8, "max_frames": 4}
        frames = []

        def export():
            return camera_helper.run_export(self.binary, limits, (0,), on_frame=frames.append, confirmed=True,
                                            extra_args=("--fake-scenario", "export_nv12"))
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(native, "contract_digest", lambda: other):
            report = export()
            self.assertEqual((report["status"], report["reason"], report["frames_read"], report["supervision"]),
                             ("refused", "contract_digest_mismatch", 0, None))
            self.assertEqual((report["contract_digest"]["checkout"], report["contract_digest"]["helper"]), (other, actual))
            with mock.patch.object(camera_helper, "described_contract_digest", lambda path: (other, "patched to agree")):
                report = export()
        self.assertEqual((report["status"], report["reason"], report["frames_read"], frames),
                         ("refused", "contract_digest_mismatch", 0, []))
        self.assertIn(f"contract {actual}; this checkout's is {other}", report["error"])
        self.assertEqual((report["stream"]["refusal"]["reason"], report["stream"]["frames_read"]),
                         ("contract_digest_mismatch", 0))
        self.assertTrue(report["cleanup_ok"])
        self.assertTrue(report["supervision"]["worker_reaped"] and report["supervision"]["worker_tree_reaped"])

    def test_the_parent_may_give_the_confirmation_in_the_export_mode_only(self):
        code, packets, records = self.export_parent_confirmed("export_nv12", "--cameras", "0,1", "--pixel-path", "cpu_linear",
                                                               max_frames=4)
        self.assertEqual(code, 0, records[-1] if records else None)
        ready, end = self.check_stream(packets, "export_nv12", camera_indices=(0, 1))
        self.assertEqual((ready["confirmation"], end["confirmation"]), ("parent", "parent"))
        for header, payload in packets[1:-1]:
            self.check_pixels("export_nv12", header, payload)
        final = self.final(records)
        self.assertEqual((final["confirmation"], final["reason"], final["exported"]), ("parent", "max_frames", 4))
        # The notice is still recorded, as a JSON line, with the parent named as the confirming party.
        notices = [record["message"] for record in records if record["event"] == "note"]
        self.assertTrue(any("licence section 3.2" in message and "parent process" in message for message in notices), notices)
        # The helper's own export notice ends with the export's watch sentence (owner, 2026-11-30).
        self.assertTrue(any(message.endswith(
            " Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a "
            "displayed step. Confirmation given by the parent process (--parent-confirmed).") for message in notices), notices)
        self.assertFalse([message for message in notices if "for 30 seconds afterwards" in message])
        # The one file it writes is named (the owner's answer of 2026-12-06, "Names the lock file").
        self.assertTrue(any("This helper saves nothing and writes no file except one empty lock file; what the parent "
                            "does with the images" in message for message in notices), notices)
        self.assertEqual(final["fake_calls"][:3], ["connect", "control_state", "set_reader:true"])
        # Nowhere else: every other mode refuses the flag before any prompt or connect.
        for args in (["--hello", "--parent-confirmed"], ["--probe-frames", 1, "--max-seconds", 2, "--parent-confirmed"],
                     ["--describe", "--parent-confirmed"], ["--parent-confirmed"]):
            with self.subTest(args=args):
                result = subprocess.run([str(self.binary), *map(str, args)], stdin=subprocess.DEVNULL, capture_output=True,
                                        env=self.env, timeout=20)
                self.assertEqual(result.returncode, 64)
                record = json.loads(result.stdout.decode().splitlines()[0])
                self.assertEqual(record["reason"], "invalid_arguments")
        self.assertEqual(os.listdir(self.runtime.name), ["sightcircuit-camera-helper.lock"])

    def test_a_parent_that_stops_reading_ends_the_run_within_the_bound(self):
        """The pipe is left unread: the writes stall, and the run ends as consumer_stalled with the reader off."""
        process = self.start(["--export-frames", "--max-seconds", 20, "--max-frames", 600, "--fps", 10, "--cameras", "0,1",
                              "--pixel-path", "cpu_linear", "--parent-confirmed"], "export_nv12", tty=False)
        started = time.monotonic()
        try:
            code = process.wait(timeout=12)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            self.fail("the helper kept running against an unread pipe")
        elapsed = time.monotonic() - started
        with process.stdout, process.stderr:
            out = process.stdout.read()
            err = process.stderr.read()
        self.assertLess(elapsed, 8)  # a 64 KiB pipe fills within a second; the stall bound is two seconds
        self.assertEqual(code, 1)
        records = [json.loads(line) for line in err.decode().splitlines() if line.strip()]
        final = self.final(records)
        self.assertEqual((final["reason"], final["consumer_stalled"], final["exit_code"]), ("consumer_stalled", True, 1))
        self.assertEqual(final["detail"], "no_progress_for_ns:2000000000")
        self.assertIs(final["cleanup_ok"], True)
        self.assertIs(final["reader_deactivated"], True)
        self.assertEqual(final["fake_calls"][-3:], ["set_reader:false", "control_state", "disconnect"])
        self.assertGreaterEqual(final["exported"], 1)
        # What reached the pipe: a ready, whole frames and, unless a frame was torn, the end packet.
        offset = 0
        kinds = []
        torn = False
        while offset < len(out):
            if len(out) - offset < PREFIX.size:
                torn = True
                break
            magic, version, header_bytes, payload_bytes = PREFIX.unpack_from(out, offset)
            self.assertEqual((magic, version), (MAGIC, 4))
            if offset + PREFIX.size + header_bytes + payload_bytes > len(out):
                torn = True
                break
            kinds.append(json.loads(out[offset + PREFIX.size:offset + PREFIX.size + header_bytes])["kind"])
            offset += PREFIX.size + header_bytes + payload_bytes
        self.assertEqual(kinds[0], "ready")
        self.assertEqual(torn, final["stream_torn"])
        if torn:
            self.assertIs(final["end_packet_written"], False)
            self.assertNotIn("end", kinds)
        else:
            self.assertIs(final["end_packet_written"], True)
            self.assertEqual(kinds[-1], "end")
            packets = parse_packets(out)
            self.assertEqual(packets[-1][0]["reason"], "consumer_stalled")
            self.assertEqual(packets[-1][0]["counts"]["exported"], final["exported"])
        self.assertEqual(kinds.count("frame"), final["exported"])

    # -- refusals and bounds --------------------------------------------------------------------

    def test_refusals_write_no_packet_and_one_stderr_final(self):
        # stdout that is a file: refused before the lock and the prompt, and the file stays empty
        with open(Path(self.tmp.name) / "stdout.bin", "wb") as sink:
            process = self.start(["--export-frames", "--max-seconds", 2, "--max-frames", 1], "export_nv12", stdout=sink)
            os.write(process.pty_master, b"yes\n")
            code, _, records = self.finish(process)
        self.assertEqual(code, 5)
        self.assertEqual(self.final(records)["reason"], "stdout_not_a_pipe")
        self.assertEqual(self.final(records)["fake_calls"], [])
        self.assertEqual((Path(self.tmp.name) / "stdout.bin").stat().st_size, 0)
        self.assertEqual(list(Path(self.runtime.name).iterdir()), [])
        # stdin that is not a terminal
        process = self.start(["--export-frames", "--max-seconds", 2, "--max-frames", 1], "export_nv12", tty=False)
        code, out, records = self.finish(process)
        self.assertEqual((code, out), (5, b""))
        self.assertEqual(self.final(records)["reason"], "confirmation_required")
        self.assertEqual(self.final(records)["fake_calls"], [])
        notices = [record for record in records if record["event"] == "note"]
        self.assertTrue(any("licence section 3.2" in record["message"] for record in notices), notices)
        # a declined confirmation
        for answer in ("no\n", "y\n", "YES\n", "\n"):
            with self.subTest(answer=answer):
                code, packets, records = self.export("export_nv12", answer=answer, max_frames=1)
                self.assertEqual((code, packets), (5, []))
                self.assertEqual(self.final(records)["reason"], "confirmation_declined")
                self.assertEqual(self.final(records)["fake_calls"], [])
        # no runtime directory
        env = {key: value for key, value in self.env.items() if key != "XDG_RUNTIME_DIR"}
        process = self.start(["--export-frames", "--max-seconds", 2, "--max-frames", 1], "export_nv12", env=env)
        os.write(process.pty_master, b"yes\n")
        code, out, records = self.finish(process)
        self.assertEqual((code, out), (5, b""))
        self.assertEqual(self.final(records)["reason"], "runtime_dir_missing")

    def test_every_out_of_range_argument_is_refused_before_any_prompt(self):
        base = ["--export-frames", "--max-seconds", 2, "--max-frames", 3]
        cases = (
            ["--export-frames"], ["--export-frames", "--max-seconds", 2], ["--export-frames", "--max-frames", 3],
            ["--export-frames", "--max-seconds", 0, "--max-frames", 3], ["--export-frames", "--max-seconds", 1801, "--max-frames", 3],
            ["--export-frames", "--max-seconds", 2, "--max-frames", 0], ["--export-frames", "--max-seconds", 2, "--max-frames", 18001],
            base + ["--fps", 0], base + ["--fps", 11], base + ["--fps", "5.0"], base + ["--fps"],
            base + ["--cameras", "2"], base + ["--cameras"], base + ["--cameras", "left"], base + ["--cameras", "0,0"],
            base + ["--cameras", "0,1,"], base + ["--cameras", ",1"], base + ["--cameras", "0, 1"], base + ["--camera", "0"],
            base + ["--pixel-path", "magic"], base + ["--pixel-path"], base + ["--pixel-path", "cpu"],
            base + ["--interval-ms", 200], base + ["--probe-frames", 1], base + ["--hello"], base + ["--describe"],
            base + ["--parent-confirmed", "yes"], base + ["--yes"], base + ["--no-confirm"],
            base + ["--timeout-ms", 0], base + ["--timeout-ms", 10001], base + ["--fake-scenario", "no_such_scenario"],
            base + ["--unknown"],
        )
        for args in cases:
            with self.subTest(args=args):
                process = self.start(args, tty=False)
                code, out, records = self.finish(process)
                self.assertEqual((code, out), (64, b""))
                final = self.final(records)
                self.assertEqual(final["reason"], "invalid_arguments")
                self.assertIsNone(final["outcome"])
                self.assertTrue(final["detail"])
        self.assertEqual(list(Path(self.runtime.name).iterdir()), [])
        # The export-only arguments are refused on the metadata modes, which keep NDJSON on stdout.
        for args in (["--probe-frames", 1, "--max-seconds", 2, "--fps", 2], ["--hello", "--max-frames", 1],
                     ["--hello", "--cameras", "0"], ["--describe", "--pixel-path", "auto"],
                     ["--probe-frames", 1, "--max-seconds", 11]):
            with self.subTest(args=args):
                result = subprocess.run([str(self.binary), *map(str, args)], stdin=subprocess.DEVNULL, capture_output=True,
                                        env=self.env, timeout=20)
                self.assertEqual(result.returncode, 64)
                record = json.loads(result.stdout.decode().splitlines()[0])
                self.assertEqual(record["reason"], "invalid_arguments")

    def test_the_mode_writes_no_file_but_its_empty_lock(self):
        code, packets, _ = self.export("export_nv12", "--cameras", "0,1", "--pixel-path", "cpu_linear", max_frames=6)
        self.assertEqual(code, 0)
        self.assertEqual(len(packets), 8)
        self.assertEqual(os.listdir(self.cwd.name), [])
        self.assertEqual(os.listdir(self.tmp.name), [])
        self.assertEqual(os.listdir(self.runtime.name), ["sightcircuit-camera-helper.lock"])
        self.assertEqual((Path(self.runtime.name) / "sightcircuit-camera-helper.lock").stat().st_size, 0)
        # Nothing of a pixel reaches stderr: every line is JSON, and far too short for a frame.
        process = self.start(["--export-frames", "--max-seconds", 3, "--max-frames", 2, "--pixel-path", "cpu_linear"],
                             "export_nv12")
        os.write(process.pty_master, b"yes\n")
        code, out, records = self.finish(process)
        self.assertEqual(code, 0)
        self.assertEqual([record["event"] for record in records if record["event"] != "note"],
                         ["protection", "hello", "controls", "controls", "final"])
        self.assertNotIn("acquisition_format", json.dumps(records))
        # --help in the export mode is a JSON line too, and writes no packet.
        process = self.start(["--export-frames", "--help"], tty=False)
        code, out, records = self.finish(process)
        self.assertEqual((code, out), (0, b""))
        self.assertTrue(any(record["event"] == "note" and "--parent-confirmed" in record["message"] for record in records))
        # The usage line names the one file the helper writes (the owner's answer of 2026-12-06).
        self.assertTrue(any(record["event"] == "note" and "frame export; writes no file except one empty lock file.\n"
                            in record["message"] for record in records), records)

    # Variables that would turn the driver's cache off or move it, removed so that only the helper decides.
    DRIVER_CACHE_VARIABLES = ("MESA_SHADER_CACHE_DISABLE", "MESA_GLSL_CACHE_DISABLE", "MESA_SHADER_CACHE_DIR",
                              "MESA_GLSL_CACHE_DIR", "__GL_SHADER_DISK_CACHE", "__GL_SHADER_DISK_CACHE_PATH")

    @unittest.skipUnless(software_vulkan_present(), "a software Vulkan driver (lavapipe) is required")
    def test_the_gpu_path_and_the_query_write_no_file_but_the_lock(self):
        """The owner's answer of 2026-12-07, "Turn the cache off (Recommended)": the driver keeps no shader cache.

        Without it, a Mesa driver writes compiled shaders under $XDG_CACHE_HOME (else ~/.cache)/mesa_shader_cache
        whenever the GPU path opens or the query asks it (lavapipe: 11 and 8 files). Every run here starts with
        an empty HOME and an empty XDG_CACHE_HOME, and nothing may appear in either, in the working directory or
        in TMPDIR; the runtime directory holds only the empty lock file (and nothing for the query).
        """
        home, cache = tempfile.TemporaryDirectory(), tempfile.TemporaryDirectory()
        for directory in (home, cache):
            self.addCleanup(directory.cleanup)
        env = {key: value for key, value in self.env.items() if key not in self.DRIVER_CACHE_VARIABLES}
        # The other XDG base directories point at the empty HOME too, so that "nothing anywhere" is literal.
        env.update(HOME=home.name, XDG_CACHE_HOME=cache.name, XDG_CONFIG_HOME=home.name, XDG_DATA_HOME=home.name,
                   XDG_STATE_HOME=home.name)

        def left_behind():
            return {name: sorted(os.path.relpath(os.path.join(root, entry), directory.name)
                                 for root, dirs, files in os.walk(directory.name) for entry in dirs + files)
                    for name, directory in (("HOME", home), ("XDG_CACHE_HOME", cache), ("cwd", self.cwd),
                                            ("TMPDIR", self.tmp))}

        nothing = {"HOME": [], "XDG_CACHE_HOME": [], "cwd": [], "TMPDIR": []}
        code, record = self.query_gpu(env=env)  # first: it also checks that the runtime directory stays empty
        self.assertEqual((code, record["opened"]), (0, True))
        self.assertEqual(left_behind(), nothing)
        code, packets, records = self.export("export_nv12", "--cameras", "0,1", "--pixel-path", "gpu_convert",
                                             max_frames=2, env=env)
        self.assertEqual(code, 0, self.run_summary(records))
        self.assertEqual(self.final(records)["pixel_path"], "gpu_convert")
        self.assertEqual(len(packets), 4)  # the ready, two frames and the end
        self.assertEqual(left_behind(), nothing)
        self.assertEqual(os.listdir(self.runtime.name), ["sightcircuit-camera-helper.lock"])
        self.assertEqual((Path(self.runtime.name) / "sightcircuit-camera-helper.lock").stat().st_size, 0)
        # auto picks the GPU path for the fake's tiled (UBWC) buffer, wherever the driver then stops it.
        _, _, records = self.export("export_ubwc", "--cameras", "0", "--pixel-path", "auto", max_frames=1, env=env)
        self.assertEqual(self.final(records)["pixel_path"], "gpu_convert", self.run_summary(records))
        self.assertEqual(left_behind(), nothing)
        self.assertEqual(os.listdir(self.runtime.name), ["sightcircuit-camera-helper.lock"])

    def test_a_long_run_keeps_the_final_record_within_its_line_bound(self):
        """At camera rate the fake's call log grows two entries a set; the final record must still fit 8 KiB."""
        code, packets, records = self.export_parent_confirmed("export_nv12", "--pixel-path", "cpu_linear", max_seconds=3,
                                                               max_frames=600, fps=10, timeout=20)
        self.assertEqual(code, 0)
        _, end = self.check_stream(packets, "export_nv12")
        self.assertEqual(end["reason"], "max_seconds")
        final = self.final(records)  # parses, so it was not replaced by the oversized-record outcome
        self.assertEqual(final["reason"], "max_seconds")
        calls = final["fake_calls"]
        self.assertGreater(final["frame_sets"], 60)
        self.assertLess(len(calls), 60)
        omitted = [call for call in calls if call.endswith("calls omitted...")]
        self.assertEqual(len(omitted), 1, calls)
        self.assertEqual(calls[:3], ["connect", "control_state", "set_reader:true"])
        self.assertEqual(calls[-3:], ["set_reader:false", "control_state", "disconnect"])
        self.assertLessEqual(max(len(json.dumps(record, separators=(",", ":"))) for record in records), 8192)

    # -- the GPU path on a software device ---------------------------------------------------

    @unittest.skipUnless(software_vulkan_present(), "a software Vulkan driver (lavapipe) is required")
    def test_gpu_convert_imports_a_memfd_through_vulkan_and_matches_the_cpu_path(self):
        for scenario in ("export_nv12", "export_p010", "export_nv12_bt601"):
            with self.subTest(scenario=scenario):
                code, packets, records = self.export(scenario, "--cameras", "0,1", "--pixel-path", "gpu_convert", max_frames=2)
                self.assertEqual(code, 0, self.final(records) if records else None)
                ready, end = self.check_stream(packets, scenario, camera_indices=(0, 1), pixel_path="gpu_convert")
                facts = ready["build"]["pixel_path_facts"]
                self.assertIn(facts["import"], ("drm_format_modifier", "linear_copy_fallback"))
                self.assertTrue(facts["device_name"])
                self.assertIn("VK_EXT_external_memory_dma_buf", facts["device_extensions"].split(","))
                self.assertEqual(facts["shader_source_sha256"],
                                 hashlib.sha256((ROOT / "tools/camera_convert.comp").read_bytes()).hexdigest())
                # A named path writes its ready before any frame set: the strategy is not chosen yet there,
                # and the final record's notes say which one imported the frames.
                self.assertEqual(set(facts), GPU_FACT_KEYS)
                self.assertTrue(all(not isinstance(value, (dict, list)) for value in facts.values()), facts)
                self.assertEqual((facts["import_strategy"], facts["import_strategy_results"], facts["chroma_location"]),
                                 ("undecided", "", "not_applicable"))
                for header, payload in packets[1:-1]:
                    self.assertEqual(header["derivation"], "gpu_converted")
                    self.check_pixels(scenario, header, payload)
                notes = self.final(records)["pixel_path_notes"]
                self.assertEqual((notes["frames_imported"], notes["import"]), (2, facts["import"]))
                self.assertIn(notes["import_strategy"], IMPORT_STRATEGIES)
                if "lvp" in facts["device_name"] or "llvmpipe" in facts["device_name"]:
                    self.assertEqual(notes["import_strategy"], "plane_views_uint")  # lavapipe accepts the first
        # The first frame set of a run has the same content on either path: the bytes agree exactly.
        _, gpu, _ = self.export("export_nv12", "--pixel-path", "gpu_convert", max_frames=1)
        _, cpu, _ = self.export("export_nv12", "--pixel-path", "cpu_linear", max_frames=1)
        self.assertEqual(gpu[1][1], cpu[1][1])
        self.assertEqual(gpu[1][0]["frame_id"], cpu[1][0]["frame_id"])

    @unittest.skipUnless(software_vulkan_present(), "a software Vulkan driver (lavapipe) is required")
    def test_every_import_strategy_matches_the_cpu_path_byte_for_byte(self):
        # The helper has no flag that picks a strategy: the fixture links the two pixel paths and restricts the GPU
        # path to one strategy at a time, over NV12 and P010 in the three encodings, on a memfd it fills itself.
        fixture = Path(self.build.name) / "camera-gpu-strategy-fixture"
        probe = subprocess.run(["g++", "-std=c++17", "-x", "c++", "-fsyntax-only", "-"], input="#include <vulkan/vulkan.h>\n",
                               capture_output=True, text=True, timeout=60)
        includes = [] if probe.returncode == 0 else [f"-I{ROOT / '.cache/vulkan-headers/include'}"]
        subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Werror", f"-I{ROOT / 'tools'}", *includes,
                        str(ROOT / "tests/fixtures/camera_gpu_strategy_fixture.cpp"), str(ROOT / "tools/camera_pixels_gpu.cpp"),
                        str(ROOT / "tools/camera_pixels_cpu.cpp"), "-ldl", "-o", str(fixture)],
                       check=True, capture_output=True, text=True, timeout=600)
        result = subprocess.run([str(fixture)], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300,
                                env=self.env, cwd=self.cwd.name)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lines = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([line["strategy"] for line in lines], ["driver", *IMPORT_STRATEGIES])
        software = False
        for line in lines:
            with self.subTest(strategy=line["strategy"]):
                facts, notes = line["planned_facts"], line["notes"]
                self.assertEqual(set(facts), GPU_FACT_KEYS)
                software = "llvmpipe" in facts["device_name"]
                if line["status"] == "unsupported":
                    # A driver may refuse a strategy; it then says which answer each one got, and no frame came out.
                    self.assertFalse(software, line)  # lavapipe runs all three
                    self.assertNotEqual(line["strategy"], "driver", line)
                    self.assertEqual(line["detail"], "no_import_strategy:" + facts["import_strategy_results"])
                    self.assertEqual((facts["import_strategy"], line["cases"]), ("none", 0))
                    continue
                # Two formats by three encodings, every byte of every padded row equal to the CPU path's.
                self.assertEqual((line["status"], line["detail"], line["cases"]), ("identical", "", 6), line)
                self.assertEqual(line["bytes_per_case"], 72 * 3 * 38)
                # plan() chose from the layout alone, before any buffer was read, and convert() used that choice.
                chosen = facts["import_strategy"]
                self.assertEqual(notes["import_strategy"], chosen)
                self.assertEqual(notes["frames_imported"], 6)
                answers = dict(item.split("=", 1) for item in facts["import_strategy_results"].split(","))
                if line["strategy"] == "driver":
                    self.assertEqual(tuple(answers), IMPORT_STRATEGIES)  # every strategy is asked, in order
                    self.assertEqual(chosen, next(name for name in IMPORT_STRATEGIES if answers[name] == "ok"))
                else:
                    self.assertEqual((chosen, answers), (line["strategy"], {line["strategy"]: "ok"}))
                self.assertEqual(facts["chroma_location"] in ("midpoint", "cosited_even"), chosen == "ycbcr_sampler")
        if software:
            self.assertEqual(lines[0]["planned_facts"]["import_strategy"], "plane_views_uint")

    # -- library text on stderr while the GPU path opens -----------------------------------------

    def chatty_driver_env(self, *also, **extra):
        """An environment whose Vulkan loader loads the fixture driver that only writes text (and refuses), then ``also``."""
        manifest = Path(self.build.name) / "camera-chatty-icd.json"
        if not manifest.exists():
            library = Path(self.build.name) / "libcamera-chatty-icd.so"
            subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-shared", "-fPIC",
                            str(ROOT / "tests/fixtures/camera_chatty_vulkan_icd.cpp"), "-o", str(library)],
                           check=True, capture_output=True, text=True, timeout=300)
            manifest.write_text(json.dumps({"file_format_version": "1.0.0",
                                            "ICD": {"library_path": str(library), "api_version": "1.1.0"}}))
        drivers = os.pathsep.join([str(manifest), *also])
        return dict(self.env, VK_ICD_FILENAMES=drivers, VK_DRIVER_FILES=drivers, **extra)

    def check_library_notes(self, records, window, pipe_full=False):
        """The fixture driver's text came back as note records of ``window``, bounded, and nothing else changed form."""
        notes = [record for record in records if record["event"] == "note" and record.get("source") == "library_output"]
        self.assertEqual({note["window"] for note in notes}, {window})
        lines = [note for note in notes if "omitted_lines" not in note]
        summaries = [note for note in notes if "omitted_lines" in note]
        messages = [note["message"] for note in lines]
        self.assertIn("ATTENTION: default value of option vk_wsi_force_swapchain_to_current_extent overridden by environment.",
                      messages)
        # Written to stdout, which the helper points at stderr's file: captured the same way.
        self.assertIn("[Gamescope WSI] Failed to connect to gamescope socket: gamescope-0. Bypass layer will be unavailable.",
                      messages)
        self.assertIn("chatty-icd: bytes \ufffd\x01 end", messages)  # a stray byte becomes U+FFFD, a control byte escaped
        long_lines = [note for note in lines if note["message"].startswith("chatty-icd: long ")]
        self.assertTrue(long_lines)
        for note in lines:
            self.assertEqual(note["truncated"], note in long_lines)
            self.assertLessEqual(len(note["message"].encode()), 1024)
        self.assertTrue(all(len(note["message"]) == 1024 for note in long_lines))
        self.assertEqual(len(lines), 32)  # the bound; the fixture writes more lines than that
        self.assertEqual(len(summaries), 1)
        self.assertGreater(summaries[0]["omitted_lines"], 0)
        self.assertGreater(summaries[0]["omitted_bytes"], 0)
        self.assertIs(summaries[0]["pipe_full"], pipe_full)
        return notes

    def test_library_text_written_while_the_gpu_path_opens_becomes_note_records(self):
        """Driver, layer and loader text written to fds 1 and 2 during the open keeps the export mode's stderr JSON-only."""
        # Under auto, the GPU path opens at the first frame set and finds no usable driver: finish() checks that every
        # stderr line is one of the helper's JSON records, and the helper's own records are as without the text.
        process = self.start(["--export-frames", "--max-seconds", 8, "--max-frames", 4, "--fps", 10], "export_ubwc",
                             env=self.chatty_driver_env())
        os.write(process.pty_master, b"yes\n")
        code, out, records = self.finish(process)
        self.assertEqual(code, 1)
        _, end = self.check_stream(parse_packets(out), undecided=True)
        self.assertEqual(end["reason"], "pixel_path_error")
        final = self.final(records)
        self.assertTrue(final["detail"].startswith("gpu_convert_open_failed:"), final["detail"])
        self.assertEqual(final["fake_calls"][3:5], ["acquire", "release"])
        self.check_library_notes(records, "gpu_convert_open")
        self.assertEqual(records[-1]["event"], "final")  # the notes were written when the window closed, not later
        # Named, the path opens before any connect: the same capture, and the run ends there.
        code, packets, records = self.export("export_nv12", "--pixel-path", "gpu_convert", env=self.chatty_driver_env())
        self.assertEqual(code, 1)
        self.check_stream(packets, pixel_path="gpu_convert", controls_read=False)
        self.assertTrue(self.final(records)["detail"].startswith("pixel_path_open_failed:"))
        self.check_library_notes(records, "gpu_convert_open")
        # More text than the pipe holds: nothing waits on it, the rest is lost, and the summary says the pipe was full.
        code, packets, records = self.export("export_nv12", "--pixel-path", "gpu_convert", timeout=20,
                                             env=self.chatty_driver_env(CAMERA_CHATTY_ICD_BURST_BYTES="2000000"))
        self.assertEqual(code, 1)
        self.check_stream(packets, pixel_path="gpu_convert", controls_read=False)
        self.check_library_notes(records, "gpu_convert_open", pipe_full=True)
        # --query-gpu: stdout keeps its one record; the notes go to stderr, as JSON lines.
        result = subprocess.run([str(self.binary), "--query-gpu"], stdin=subprocess.DEVNULL, capture_output=True,
                                env=self.chatty_driver_env(), cwd=self.cwd.name, timeout=120)
        self.assertEqual(result.returncode, 1)
        lines = result.stdout.decode().splitlines()
        self.assertEqual(len(lines), 1, lines)
        self.assertEqual((json.loads(lines[0])["event"], json.loads(lines[0])["opened"]), ("gpu_query", False))
        notes = [json.loads(line) for line in result.stderr.decode().splitlines()]
        self.assertTrue(all(note["event"] == "note" for note in notes), notes)
        self.check_library_notes(notes, "query_gpu")

    @unittest.skipUnless(lavapipe_manifests() and not os.environ.get("VK_ICD_FILENAMES") and not os.environ.get("VK_DRIVER_FILES"),
                         "lavapipe is required beside the fixture driver")
    def test_a_driver_that_writes_text_does_not_change_the_frames(self):
        env = self.chatty_driver_env(*lavapipe_manifests())
        code, packets, records = self.export("export_nv12", "--cameras", "0,1", "--pixel-path", "gpu_convert", max_frames=2,
                                             env=env)
        self.assertEqual(code, 0, self.final(records))
        self.check_stream(packets, "export_nv12", camera_indices=(0, 1), pixel_path="gpu_convert")
        for header, payload in packets[1:-1]:
            self.check_pixels("export_nv12", header, payload)
        self.check_library_notes(records, "gpu_convert_open")
        result = subprocess.run([str(self.binary), "--query-gpu"], stdin=subprocess.DEVNULL, capture_output=True, env=env,
                                cwd=self.cwd.name, timeout=120)
        self.assertEqual(result.returncode, 0)
        self.assertTrue(json.loads(result.stdout.decode().splitlines()[0])["opened"])
        self.check_library_notes([json.loads(line) for line in result.stderr.decode().splitlines()], "query_gpu")

    # -- the read-only GPU query -------------------------------------------------------------

    def query_gpu(self, env=None):
        """Runs --query-gpu with no terminal and no runtime directory; returns (exit code, the one record)."""
        environment = {key: value for key, value in (env or self.env).items() if key != "XDG_RUNTIME_DIR"}
        result = subprocess.run([str(self.binary), "--query-gpu"], stdin=subprocess.DEVNULL, capture_output=True,
                                env=environment, cwd=self.cwd.name, timeout=120)
        self.assertEqual(result.stderr, b"")  # one record on stdout, nothing anywhere else
        lines = result.stdout.decode().splitlines()
        self.assertEqual(len(lines), 1, lines)
        self.assertLessEqual(len(lines[0]), 8192)
        record = json.loads(lines[0])
        self.assertEqual(set(record), QUERY_RECORD_KEYS)
        self.assertEqual((record["report_kind"], record["schema_version"], record["backend"], record["contract"],
                          record["event"]), ("sightcircuit_camera_helper", 1, "fake", "camera-helper/1", "gpu_query"))
        for claim in ("pixels_read", "images_saved", "controls_written", "exclusive_control_requested", "led_written"):
            self.assertIs(record[claim], False)
        self.assertEqual((record["camera_data_fields"], record["persistence"]), ([], "stdout_only"))
        # No lock was taken and nothing was written: the mode has no runtime directory and needs none.
        self.assertEqual(os.listdir(self.runtime.name), [])
        self.assertEqual(os.listdir(self.cwd.name), [])
        self.assertEqual(os.listdir(self.tmp.name), [])
        return result.returncode, record

    @unittest.skipUnless(software_vulkan_present(), "a software Vulkan driver (lavapipe) is required")
    def test_query_gpu_reports_what_the_driver_answers_in_one_record(self):
        code, record = self.query_gpu()
        self.assertEqual((code, record["opened"], record["error"]), (0, True, None))
        gpu = record["gpu"]
        self.assertEqual(set(gpu), QUERY_GPU_KEYS)
        device = gpu["device"]
        self.assertEqual(set(device), GPU_FACT_KEYS)
        self.assertEqual((device["path"], device["import_strategy"]), ("gpu_convert", "undecided"))
        self.assertEqual(gpu["modifier_extension"], device["import"] == "drm_format_modifier")
        software = "llvmpipe" in device["device_name"]
        # Each strategy's pipeline was built: "ok", with the chroma location for the sampler conversion, or why not.
        self.assertEqual(set(gpu["programs"]), QUERY_PROGRAM_KEYS)
        for name, answer in gpu["programs"].items():
            with self.subTest(program=name):
                self.assertIsInstance(answer, str)
                if software:
                    self.assertIn(answer, ("ok:midpoint", "ok:cosited_even") if name.startswith("ycbcr_sampler") else ("ok",))
        self.assertEqual(gpu["columns"], QUERY_COLUMNS)
        self.assertEqual([entry["format"] for entry in gpu["formats"]], ["nv12", "p010"])
        for entry in gpu["formats"]:
            with self.subTest(format=entry["format"]):
                self.assertEqual(set(entry), QUERY_FORMAT_KEYS)
                self.assertEqual(entry["vk_format"], VK_FORMATS[entry["format"]])
                tilings = entry["tilings"]
                kinds = [(tiling["tiling"], tiling["modifier"]) for tiling in tilings]
                self.assertEqual(kinds[-1], ("optimal", None))  # always last; the modifiers come before it
                self.assertEqual(len(set(kinds)), len(kinds))
                if gpu["modifier_extension"]:
                    # The UBWC modifier is asked about whether or not the driver lists it, then two others at most.
                    self.assertEqual(kinds[0], ("drm_format_modifier", UBWC_MODIFIER))
                    self.assertLessEqual(len(kinds), 4)
                    listed = sum(1 for tiling in tilings[:-1] if tiling["listed"])
                    self.assertEqual(listed + entry["modifiers_omitted"], entry["modifiers_listed"])
                else:
                    self.assertEqual((len(kinds), entry["modifiers_listed"], entry["modifiers_omitted"]), (1, 0, 0))
                for tiling in tilings:
                    self.assertEqual(set(tiling), QUERY_TILING_KEYS)
                    features = int(tiling["features"], 16)
                    self.assertRegex(tiling["features"], r"^0x[0-9a-f]{8}$")
                    for key, bit in (("sampled_image", 0x1), ("midpoint_chroma_samples", 0x20000),
                                     ("ycbcr_linear_filter", 0x40000), ("ycbcr_separate_reconstruction_filter", 0x80000),
                                     ("ycbcr_explicit_reconstruction", 0x100000), ("ycbcr_explicit_forceable", 0x200000),
                                     ("disjoint", 0x400000), ("cosited_chroma_samples", 0x800000)):
                        self.assertIs(tiling[key], bool(features & bit), key)
                    rows = tiling["image_format"]
                    self.assertEqual([row[:3] for row in rows], QUERY_ROW_HEADS)
                    for row in rows:
                        self.assertEqual(len(row), len(QUERY_COLUMNS))
                        self.assertTrue(all(isinstance(value, int) for value in row[4:]), row)
                        self.assertTrue(row[3] is None or isinstance(row[3], int), row)
                        if row[3] != 0:
                            self.assertEqual(row[4:], [0, 0, 0, 0])  # a refused combination reports nothing else
                        if tiling["tiling"] == "optimal":
                            self.assertEqual(row[6:], [0, 0])  # no external memory is asked about without a modifier
                if software:
                    # lavapipe takes every combination with optimal tiling: the three strategies all run in the cloud.
                    self.assertTrue(all(row[3] == 0 and row[4] >= 2464 and row[5] >= 2464 for row in tilings[-1]["image_format"]))
                    self.assertTrue(tilings[-1]["sampled_image"])
                    self.assertTrue(tilings[-1]["midpoint_chroma_samples"] or tilings[-1]["cosited_chroma_samples"])
        if gpu["modifier_extension"]:
            trial = gpu["trial_image"]
            self.assertEqual(set(trial), QUERY_TRIAL_KEYS)
            self.assertEqual((trial["basis"], trial["format"], trial["modifier"], trial["width"], trial["height"], trial["planes"],
                              trial["buffer_bytes"]),
                             ("e097", "nv12", UBWC_MODIFIER, 2464, 2464, "0/2560/6348800,6348800/2560/3215360", 9564160))
            for name in IMPORT_STRATEGIES:
                self.assertRegex(trial[name], r"^(not_created:query:VkResult=-?\d+|vkCreateImage:VkResult=-?\d+|"
                                              r"created:size=\d+:alignment=\d+:memory_type_bits=0x[0-9a-f]{8})$")
        else:
            self.assertIsNone(gpu["trial_image"])  # the delivered layout needs the modifier extension

    def test_query_gpu_without_a_driver_says_so_and_exits_one(self):
        code, record = self.query_gpu(env=dict(self.env, VK_ICD_FILENAMES="/nonexistent/icd.json",
                                               VK_DRIVER_FILES="/nonexistent/icd.json"))
        self.assertEqual((code, record["opened"], record["gpu"]), (1, False, None))
        self.assertTrue(record["error"])

    def test_query_gpu_takes_no_other_mode_or_bound(self):
        for arguments in (["--query-gpu", "--hello"], ["--query-gpu", "--describe"], ["--query-gpu", "--max-seconds", 1],
                          ["--query-gpu", "--pixel-path", "gpu_convert"], ["--query-gpu", "--parent-confirmed"],
                          ["--query-gpu", "--cameras", "0"], ["--query-gpu", "--import-strategy", "ycbcr_sampler"]):
            with self.subTest(arguments=arguments):
                result = subprocess.run([str(self.binary), *map(str, arguments)], stdin=subprocess.DEVNULL, capture_output=True,
                                        text=True, env=self.env, cwd=self.cwd.name, timeout=60)
                self.assertEqual(result.returncode, 64)
                self.assertNotIn("gpu_query", result.stdout)
                self.assertEqual(os.listdir(self.runtime.name), [])


if __name__ == "__main__":
    unittest.main()
