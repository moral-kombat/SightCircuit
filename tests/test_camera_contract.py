"""Camera export v4 as data: the contract module, its generated header and the header script.

Standard library only; nothing here opens a camera or builds the helper.
"""
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from sightcircuit.camera import contract, native  # noqa: E402
from sightcircuit.hud import native as hud_native  # noqa: E402

HEADER = ROOT / "tools/camera_export_protocol.hpp"

# The wearer-facing notice of camera export v4, in full: version 2's text, which versions 3 and 4 left unchanged, with the
# watch sentence the owner revised on 2026-11-30 (it said "for 30 seconds afterwards"; the watch rule of 2026-11-28
# is 10 s after a run, 30 s on the first run of each displayed step). Changing it is a contract change (the digest
# follows).
EXPORT_NOTICE_V3 = (
    "sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough "
    "cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs "
    "object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and "
    "timings only to the report you name and shows nothing; a display command shows the names of detected objects in "
    "the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, "
    "labels, boxes and timings). Neither saves an image and "
    "neither shows a camera image. No camera control is "
    "written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is "
    "removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on "
    "the first run of a displayed step. Type yes to continue.")


class ContractTests(unittest.TestCase):
    def test_prefix_layout_is_sixteen_little_endian_bytes(self):
        self.assertEqual(contract.PREFIX_FORMAT, "<4sIII")
        self.assertEqual(contract.PREFIX_BYTES, 16)
        self.assertEqual(contract.MAGIC, b"SCCF")
        self.assertEqual(contract.VERSION, 4)  # Item L32: 1800 s and 18000 frames; version 3 had 100 and 1000.
        self.assertEqual(contract.PROTOCOL, "camera-export/4")
        prefix = contract.pack_prefix(5, 7)
        self.assertEqual(prefix, b"SCCF" + struct.pack("<III", 4, 5, 7))
        self.assertEqual(contract.unpack_prefix(prefix), (b"SCCF", 4, 5, 7))
        with self.assertRaises(ValueError):
            contract.unpack_prefix(prefix[:-1])

    def test_bounds_and_vocabulary(self):
        self.assertEqual((contract.MAX_HEADER_BYTES, contract.MAX_PAYLOAD_BYTES), (16384, 33554432))
        self.assertEqual(contract.KINDS, ("ready", "frame", "end"))
        self.assertEqual(contract.FOURCC, "BGR3")
        self.assertEqual(contract.END_REASONS, ("max_seconds", "max_frames", "stop_signal", "headset_removed",
                                                "standby", "sdk_error", "pixel_path_error", "watchdog",
                                                "consumer_stalled"))
        self.assertEqual(contract.CONFIRMATIONS, ("parent", "terminal"))
        self.assertEqual(contract.PARENT_CONFIRMED_FLAG, "--parent-confirmed")
        self.assertTrue(contract.EXPORT_NOTICE.startswith("sightcircuit-camera-helper --export-frames:"))
        self.assertIn("Camera Data", contract.EXPORT_NOTICE)
        # The watch sentence, the owner's of 2026-11-30, and nothing of the one it replaced.
        self.assertIn(" Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the "
                      "first run of a displayed step. Type yes to continue.", contract.EXPORT_NOTICE)
        self.assertNotIn("for 30 seconds afterwards", contract.EXPORT_NOTICE)
        # The whole text, pinned (item L4): one notice true for recognition without display and for display.
        self.assertEqual(contract.EXPORT_NOTICE, EXPORT_NOTICE_V3)
        self.assertNotIn("no image is saved or shown anywhere", contract.EXPORT_NOTICE)  # The v1 sentence.
        self.assertTrue(set(contract.BOUNDED_END_REASONS) <= set(contract.END_REASONS))
        self.assertEqual(contract.DERIVATIONS, {"cpu_linear": "cpu_converted", "gpu_convert": "gpu_converted"})
        self.assertEqual(tuple(contract.DERIVATIONS), contract.PIXEL_PATHS)
        self.assertEqual(contract.PIXEL_PATH_UNDECIDED, "undecided")
        self.assertNotIn(contract.PIXEL_PATH_UNDECIDED, contract.DERIVATIONS)
        ready = {field.name: field for field in contract.HEADERS["ready"]}
        self.assertEqual(ready["pixel_path"].choices, ("cpu_linear", "gpu_convert", "undecided"))
        self.assertEqual(contract.LIMITS, {"fps": (1, 10), "max_seconds": (1, 1800), "max_frames": (1, 18000)})
        frame = {field.name: field for field in contract.HEADERS["frame"]}
        self.assertEqual((frame["sequence"].minimum, frame["sequence"].maximum), (1, 18000))  # Follows LIMITS.
        self.assertEqual((ready["protocol"].minimum, ready["protocol"].maximum), (4, 4))
        self.assertEqual(contract.MAX_SIDE, 4096)
        self.assertEqual(contract.source_id(0), "arcturus_camera_left")
        self.assertEqual(contract.source_id(1), "arcturus_camera_right")
        with self.assertRaises(ValueError):
            contract.source_id(2)

    def test_every_kind_names_its_fields_once_starting_with_kind(self):
        for kind in contract.KINDS:
            names = contract.field_names(kind)
            with self.subTest(kind=kind):
                self.assertEqual(names[0], "kind")
                self.assertEqual(len(names), len(set(names)))
                self.assertEqual(contract.HEADERS[kind][0].choices, (kind,))
        self.assertEqual(contract.field_names("ready"),
                         ("kind", "protocol", "backend", "pixel_path", "build", "delivered_format", "cameras", "limits",
                          "confirmation"))
        self.assertEqual(contract.field_names("frame"),
                         ("kind", "sequence", "frame_set_sequence", "frame_id", "camera_index", "exposure_ns",
                          "monotonic_ns", "realtime_ns", "width", "height", "fourcc", "stride_bytes", "buffer_bytes",
                          "derivation", "acquisition_format", "dropped_since_last"))
        self.assertEqual(contract.field_names("end"),
                         ("kind", "reason", "counts", "elapsed_ns", "digests", "confirmation"))

    def test_field_kinds_are_the_documented_ones(self):
        kinds = set()

        def visit(field):
            kinds.add(field.kind)
            for nested in field.fields:
                visit(nested)
            if field.items is not None:
                visit(field.items)
        for fields in contract.HEADERS.values():
            for field in fields:
                visit(field)
        self.assertEqual(kinds, {"int", "enum", "str", "object", "array", "object_of", "scalars"})


class HeaderTests(unittest.TestCase):
    def test_committed_header_matches_the_python_contract(self):
        self.assertEqual(HEADER.read_text(), native.header_text(),
                         "stale header: run python3 scripts/camera_contract_header.py --write")

    def test_every_contract_value_reaches_the_header(self):
        text = native.header_text()
        for name, value in (("kMagic", '"SCCF"'), ("kVersion", "4"), ("kProtocol", '"camera-export/4"'), ("kPrefixBytes", "16"),
                            ("kMaxHeaderBytes", "16384"), ("kMaxPayloadBytes", "33554432"), ("kFourcc", '"BGR3"'),
                            ("kMaxSide", "4096"), ("kMaxFrames", "18000"), ("kMaxSeconds", "1800"), ("kMaxFps", "10"),
                            ("kMinFps", "1"), ("kCameraCount", "2"), ("kSourceIdLeft", '"arcturus_camera_left"')):
            with self.subTest(name=name):
                self.assertIn(f" {name}[] = {value};" if value.startswith('"') else f" {name} = {value};", text)
        for value in (*contract.END_REASONS, *contract.PIXEL_FORMATS, *contract.ENCODINGS, *contract.TRANSFERS,
                      *contract.PRIMARIES, *contract.BACKENDS, *contract.PIXEL_PATHS, *contract.DERIVATIONS.values(),
                      *contract.CONFIRMATIONS, contract.PARENT_CONFIRMED_FLAG, contract.EXPORT_NOTICE,
                      contract.PIXEL_PATH_UNDECIDED):
            with self.subTest(value=value):
                self.assertIn(f'"{value}";', text)
        for kind in contract.KINDS:
            self.assertIn(f'"{",".join(contract.field_names(kind))}";', text)
        self.assertIn('"' + ",".join(contract.STREAM_RULES) + '";', text)
        self.assertIn(f'kContractDigest[] = "{native.contract_digest()}";', text)
        self.assertIn("namespace sightcircuit_camera_export {", text)

    def test_digest_follows_every_value(self):
        digest = native.contract_digest()
        original = contract.MAX_HEADER_BYTES
        try:
            contract.MAX_HEADER_BYTES = original + 1
            self.assertNotEqual(native.contract_digest(), digest)
        finally:
            contract.MAX_HEADER_BYTES = original
        self.assertEqual(native.contract_digest(), digest)
        self.assertNotEqual(digest, hud_native.contract_digest(), "the two contracts must not share a digest")

    def test_check_mode_fails_on_a_stale_header_and_write_restores_it(self):
        from scripts import camera_contract_header as command
        with tempfile.TemporaryDirectory() as temporary:
            header = Path(temporary) / "camera_export_protocol.hpp"
            header.write_text(HEADER.read_text())
            self.assertEqual(command.main(["--check", "--header", str(header)]), 0)
            header.write_text(header.read_text().replace("kMaxFrames = 18000", "kMaxFrames = 18001"))
            self.assertEqual(command.main(["--check", "--header", str(header)]), 1)
            self.assertEqual(command.main(["--write", "--header", str(header)]), 0)
            self.assertEqual(header.read_text(), native.header_text())
            self.assertEqual(command.main(["--check", "--header", str(header)]), 0)
            self.assertEqual(command.main(["--check", "--header", str(Path(temporary) / "missing.hpp")]), 1)
            self.assertEqual(sorted(path.name for path in Path(temporary).iterdir()), ["camera_export_protocol.hpp"])

    def test_unrenderable_values_fail_closed(self):
        from sightcircuit import native_header
        for ctype, value in (("char[]", 'quote"d'), ("char[]", "back\\slash"), ("std::uint32_t", -1),
                             ("std::uint32_t", 2**32), ("float", float("nan")), ("int", 2**31), ("bool", 1)):
            with self.subTest(value=value), self.assertRaises(ValueError):
                native_header.literal(ctype, value)
        with self.assertRaises(ValueError):
            native_header.entries_of((("a", [("kX", "int", 1), ("kX", "int", 2)]),))

    def test_hud_header_still_renders_through_the_shared_renderer(self):
        self.assertEqual((ROOT / "tools/hud_contract.hpp").read_text(), hud_native.header_text())

    def test_header_is_valid_c_plus_plus_shape(self):
        text = HEADER.read_text()
        self.assertTrue(text.startswith("// Generated by scripts/camera_contract_header.py"))
        self.assertIn("#pragma once", text)
        declarations = [line for line in text.splitlines() if line.startswith("constexpr ")]
        self.assertTrue(all(line.endswith(";") for line in declarations))
        self.assertEqual(len(declarations), len({line.split("=")[0] for line in declarations}))
        json.dumps(declarations)  # ASCII, printable.


if __name__ == "__main__":
    unittest.main()
