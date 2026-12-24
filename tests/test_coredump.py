"""No process that can hold frames from a live source can leave a core file (``sightcircuit.runtime.coredump``)."""
import ast
import json
import re
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sightcircuit.runtime import coredump  # noqa: E402

LINUX = sys.platform.startswith("linux")
# Every command that can hold frames from a live source: its entry function calls ``forbid_core_files()`` first.
LIVE = frozenset((
    "sightcircuit/commands/camera_recognize.py", "sightcircuit/commands/camera_guide.py",
    "sightcircuit/commands/camera_hud.py", "sightcircuit/commands/mirror_check.py",
    "sightcircuit/commands/mirror_recognize.py", "sightcircuit/commands/hud_marker_observer.py",
    "sightcircuit/commands/fallback_measure.py", "sightcircuit/commands/box_check.py",
    "scripts/shm_capture_check.py",
))
# What decodes an image or a recording: OpenCV's decoders, Qt's image loaders and PyAV. A command that calls one, or
# reaches a library module that does (the replay decoder, the evaluation and observer still loaders), makes the same
# call; ``decoders()`` finds them, so a new one cannot be forgotten.
DECODING = re.compile(r"cv2\.(imread|imdecode|VideoCapture)\(|QtGui\.(QImage|QPixmap|QImageReader)\(|\bav\.open\(")
# Entry modules that reach a live source's module and never open one, nor decode an image.
LEFT_ALONE = {
    "sightcircuit/commands/live_pipeline.py": "synthetic only: runtime.live.run_pipeline refuses a live source",
}
LIVE_MODULES = frozenset(("sightcircuit.sources.camera_helper", "sightcircuit.sources.mirror",
                          "sightcircuit.sources.mirror_device", "sightcircuit.camera.export_reader"))
# Reads the two facts from inside the process, independently of the module under test.
INSIDE = textwrap.dedent("""
    import ctypes
    def inside():
        line = next(l for l in open("/proc/self/limits") if l.startswith("Max core file size"))
        soft, hard = line.split()[4:6]
        prctl = ctypes.CDLL(None).prctl
        prctl.argtypes = (ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong)
        return {"soft": soft, "hard": hard, "dumpable": prctl(3, 0, 0, 0, 0)}
""")


def module_name(path):
    parts = list(path.relative_to(ROOT).with_suffix("").parts)
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


LIBRARY = {module_name(path): path for path in (ROOT / "sightcircuit").rglob("*.py")}


def imported(path):
    """The library modules (and their packages) a file imports, relative imports resolved."""
    name = module_name(path)
    package = name if path.name == "__init__.py" else name.rpartition(".")[0]
    found = set()
    for node in ast.walk(ast.parse(path.read_text(), str(path))):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package.split(".")[:len(package.split(".")) - node.level + 1] if node.level else []
            module = ".".join(base + ([node.module] if node.module else []))
            found.add(module)
            found.update(f"{module}.{alias.name}" for alias in node.names)
        elif (isinstance(node, ast.Call) and ast.unparse(node.func) in ("importlib.import_module", "import_module",
                                                                         "__import__")
              and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
            found.add(node.args[0].value)  # A dynamic import of a named module counts as an import.
    closed = {".".join(item.split(".")[:end]) for item in found for end in range(1, item.count(".") + 2)}
    return {item for item in closed if item in LIBRARY}


def reached(path):
    seen, pending = set(), list(imported(path))
    while pending:
        module = pending.pop()
        if module not in seen:
            seen.add(module)
            pending.extend(imported(LIBRARY[module]))
    return seen


def reaches_live_source(path):
    return bool(reached(path) & LIVE_MODULES)


def decodes(path):
    """Whether the file, or a library module it reaches, calls a decoder of images or recordings."""
    return bool(DECODING.search(path.read_text())) or any(DECODING.search(LIBRARY[module].read_text())
                                                          for module in reached(path))


def decoders():
    """Every command or script (with its own entry function) that can decode an image or a recording."""
    found = set()
    for path in entry_modules():
        if entry_function(ast.parse(path.read_text(), str(path))) is not None and decodes(path):
            found.add(str(path.relative_to(ROOT)))
    return found


def entry_modules():
    """Every file that can be run as a command: ``commands/``, ``scripts/`` and any library module with a ``__main__``
    block (``hud/still_panel.py`` is one)."""
    paths = {*(ROOT / "sightcircuit/commands").glob("*.py"), *(ROOT / "scripts").glob("*.py")}
    paths.update(path for path in (ROOT / "sightcircuit").rglob("*.py") if "__main__" in path.read_text())
    return sorted(paths)


def entry_function(tree):
    """The function the ``__main__`` block calls, when this module defines it; else ``main``; None when neither."""
    defined = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    for node in tree.body:
        if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test):
            for call in ast.walk(node):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in defined:
                    return defined[call.func.id]
    return defined.get("main")


# The one command that may do something before the call: it removes its last report before it imports anything of the
# checkout (tests/test_evaluation.py pins that), and imports all of it inside the function.
PREAMBLE_ALLOWED = {"scripts/smoke_check.py"}


def starts_with_the_protection(path):
    function = entry_function(ast.parse(path.read_text(), str(path)))
    preamble = str(path.relative_to(ROOT)) in PREAMBLE_ALLOWED if path.is_relative_to(ROOT) else False
    if function is None:
        return False
    body = function.body[1:] if ast.get_docstring(function) else function.body
    # Before the call, for that command only: nothing that imports or decodes. For every other one the call is first.
    while preamble and body and not any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(body[0])) and \
            not DECODING.search(ast.unparse(body[0])) and "forbid_core_files" not in ast.unparse(body[0]):
        body = body[1:]
    if body and ast.unparse(body[0]) == "from sightcircuit.runtime import coredump":
        body = body[1:]
    call = body[0].value if body and isinstance(body[0], ast.Expr) else None
    return (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and
            call.func.attr == "forbid_core_files" and ast.unparse(call.func.value) == "coredump")


class StaticTests(unittest.TestCase):
    def test_every_command_that_can_open_a_live_source_forbids_core_files_first(self):
        reaching = set()
        for path in entry_modules():
            tree = ast.parse(path.read_text(), str(path))
            if entry_function(tree) is not None and reaches_live_source(path):
                reaching.add(str(path.relative_to(ROOT)))
        found = decoders()
        self.assertEqual(reaching - set(LEFT_ALONE) - found, LIVE - found,
                         "add the command to LIVE (and call coredump.forbid_core_files() first in its entry "
                         "function) or to LEFT_ALONE with the reason")
        self.assertLessEqual(set(LEFT_ALONE), reaching)
        self.assertEqual(set(LEFT_ALONE) & found, set())
        for name in sorted(LIVE | found):
            with self.subTest(command=name):
                self.assertTrue(starts_with_the_protection(ROOT / name), "call coredump.forbid_core_files() first")

    def test_the_decoder_scan_finds_what_is_known_to_decode(self):
        # The commands this change protects for decoding recordings or stills: the scan must see each of them.
        known = {"sightcircuit/commands/replay_window.py", "sightcircuit/commands/evaluate_detectors.py",
                 "sightcircuit/commands/annotate_boxes.py", "scripts/replay_decode_check.py",
                 "scripts/evaluate_mask_fill.py", "sightcircuit/hud/still_panel.py", "scripts/smoke_check.py"}
        self.assertLessEqual(known, decoders())

    def test_the_scan_sees_what_a_command_could_hide_behind(self):
        # A dynamic import, an entry function not named main, and an entry module outside commands/ and scripts/.
        with tempfile.TemporaryDirectory(dir=ROOT / "sightcircuit") as directory:
            hidden = Path(directory) / "hidden.py"
            hidden.write_text("import importlib\n\ndef run():\n    importlib.import_module("
                              "'sightcircuit.sources.camera_helper')\n\nif __name__ == '__main__':\n    run()\n")
            self.assertIn(hidden, entry_modules())
            self.assertEqual(entry_function(ast.parse(hidden.read_text())).name, "run")
            self.assertTrue(reaches_live_source(hidden))
            self.assertFalse(starts_with_the_protection(hidden))
            hidden.write_text("from sightcircuit.camera.export_reader import ExportReader\n\ndef main():\n    "
                              "ExportReader\n")
            self.assertTrue(reaches_live_source(hidden))
            hidden.write_text("import cv2\n\ndef main():\n    cv2.imread('x.png')\n")
            self.assertTrue(decodes(hidden))

    def test_the_mirror_worker_interpreter_forbids_core_files_itself(self):
        # The worker is a new interpreter: the dumpable flag does not survive exec, so it sets it again.
        tree = ast.parse((ROOT / "sightcircuit/sources/mirror.py").read_text())
        worker = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "run_worker")
        body = worker.body[1:] if ast.get_docstring(worker) else worker.body
        self.assertEqual(ast.unparse(body[0]), "coredump.forbid_core_files()")


@unittest.skipUnless(LINUX, "RLIMIT_CORE and PR_SET_DUMPABLE are Linux facts here")
class ProcessTests(unittest.TestCase):
    def run_python(self, code, cwd=None):
        return subprocess.run([sys.executable, "-c", code], cwd=cwd or ROOT, capture_output=True, text=True,
                              timeout=120)

    def test_the_function_sets_both_and_says_so(self):
        result = self.run_python(INSIDE + textwrap.dedent(f"""
            import json, sys
            sys.path.insert(0, {str(ROOT)!r})
            from sightcircuit.runtime import coredump
            did = coredump.forbid_core_files()
            print(json.dumps({{"did": did, "inside": inside(), "before": None, "after": coredump.apply_or_refuse()}}))
        """))
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertEqual(answer["did"], {"core_limit_zero": True, "not_dumpable": True})
        self.assertEqual(answer["inside"], {"soft": "0", "hard": "0", "dumpable": 0})
        self.assertEqual((answer["before"], answer["after"]), (None, None))

    def test_a_validation_run_has_no_core_limit_and_is_not_dumpable(self):
        # camera_recognize --validate in its own interpreter: the report's booleans and the process's own view.
        result = self.run_python(INSIDE + textwrap.dedent(f"""
            import contextlib, io, json, sys
            sys.path.insert(0, {str(ROOT)!r})
            from sightcircuit.commands import camera_recognize
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                code = camera_recognize.main(["--validate"])
            report = json.loads(printed.getvalue())
            print(json.dumps({{"code": code, "status": report["status"], "core_limit_zero": report["core_limit_zero"],
                               "not_dumpable": report["not_dumpable"], "inside": inside()}}))
        """))
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertEqual((answer["code"], answer["status"]), (0, "validated"))
        self.assertEqual((answer["core_limit_zero"], answer["not_dumpable"]), (True, True))
        self.assertEqual(answer["inside"], {"soft": "0", "hard": "0", "dumpable": 0})

    def test_a_mirror_command_without_a_device_reports_the_protection_too(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/mirror_check.py")], cwd=ROOT,
                                capture_output=True, text=True, timeout=120)
        report = json.loads(result.stdout)
        self.assertEqual((report["core_limit_zero"], report["not_dumpable"]), (True, True), report)

    def test_a_launched_child_inherits_the_zero_limit_and_cannot_raise_it(self):
        # What the bridge, the watcher, the helper and a mirror worker get: the limit, not the flag (exec resets it).
        child = INSIDE + textwrap.dedent("""
            import json, resource
            try:
                resource.setrlimit(resource.RLIMIT_CORE, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))
                raised = True
            except (OSError, ValueError):
                raised = False
            print(json.dumps(dict(inside(), raised=raised)))
        """)
        result = self.run_python(textwrap.dedent(f"""
            import os, subprocess, sys
            sys.path.insert(0, {str(ROOT)!r})
            from sightcircuit.runtime import coredump
            coredump.forbid_core_files()
            sys.exit(subprocess.run([sys.executable, "-c", {child!r}]).returncode)
        """))
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertEqual((answer["soft"], answer["hard"]), ("0", "0"))
        if os_is_unprivileged():
            self.assertFalse(answer["raised"])

    def test_both_settings_hold_in_a_process_as_it_aborts(self):
        # What the shared run can still assert: the aborting child had no core limit and was not dumpable. That no
        # core file follows on a host that writes them is proved by tests/test_coredump_abort.py, which needs a
        # fresh interpreter (after any in-process main() the hard limit here is 0 and no control could dump).
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_python(INSIDE + textwrap.dedent(f"""
                import json, os, sys
                sys.path.insert(0, {str(ROOT)!r})
                from sightcircuit.runtime import coredump
                coredump.forbid_core_files()
                print(json.dumps(inside()), flush=True)
                os.abort()
            """), cwd=directory)
            self.assertEqual(result.returncode, -signal.SIGABRT, result.stderr)
            self.assertEqual(json.loads(result.stdout), {"soft": "0", "hard": "0", "dumpable": 0})
            self.assertEqual(list(Path(directory).iterdir()), [])


@unittest.skipUnless(LINUX, "the sources refuse on Linux only")
class SourceTests(unittest.TestCase):
    """The live sources apply the protection themselves and refuse, by name, when it does not hold."""

    def test_a_helper_run_with_no_call_first_is_still_protected(self):
        # A fresh interpreter that never called forbid_core_files: run_export applies it before the helper starts.
        result = subprocess.run([sys.executable, "-c", INSIDE + textwrap.dedent(f"""
            import json, sys, tempfile
            sys.path.insert(0, {str(ROOT)!r})
            from tests import fake_camera_export
            from sightcircuit.sources import camera_helper
            frames = []
            with tempfile.TemporaryDirectory() as directory:
                helper = fake_camera_export.install(directory)
                report = camera_helper.run_export(helper, {{"fps": 5, "max_seconds": 2, "max_frames": 3}}, (0,),
                                                  on_frame=frames.append, confirmed=True)
            print(json.dumps({{"status": report["status"], "frames": len(frames), "inside": inside(),
                               "protection": report["diagnostics"]["protection"]}}))
        """)], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertEqual((answer["status"], answer["frames"]), ("exported", 3))
        self.assertEqual(answer["inside"], {"soft": "0", "hard": "0", "dumpable": 0})
        self.assertEqual(answer["protection"], {"core_limit_zero": True, "not_dumpable": True})

    def test_without_the_flag_the_sources_refuse_by_name_before_anything_opens(self):
        from unittest import mock
        from sightcircuit.sources import camera_helper, mirror
        frames = []
        with mock.patch.object(coredump, "_prctl", return_value=None):
            report = camera_helper.run_export(sys.executable, {"fps": 5, "max_seconds": 2, "max_frames": 3}, (0,),
                                              on_frame=frames.append, confirmed=True)
            self.assertEqual((report["status"], report["reason"], report["helper"]), ("error", coredump.REFUSAL, None))
            opened = []
            captured, preview = mirror.capture({"path": "/dev/null"}, 1, __import__("threading").Event(),
                                               backend_factory=lambda candidate: opened.append(candidate))
            self.assertEqual((captured["status"], captured["reason"], opened, preview),
                             ("error", coredump.REFUSAL, [], None))
        self.assertEqual(frames, [])

    def test_a_helper_that_says_it_is_unprotected_has_no_frame_accepted(self):
        from sightcircuit.sources import camera_helper
        frames = []
        with tempfile.TemporaryDirectory() as directory:
            from tests import fake_camera_export
            helper = fake_camera_export.install(directory)
            report = camera_helper.run_export(helper, {"fps": 5, "max_seconds": 2, "max_frames": 3}, (0,),
                                              on_frame=frames.append, confirmed=True,
                                              extra_args=("--fake-scenario", "unprotected"))
        self.assertEqual((report["status"], report["reason"], frames), ("error", camera_helper.HELPER_UNPROTECTED, []))
        self.assertEqual(report["diagnostics"]["protection"], {"core_limit_zero": False, "not_dumpable": False})

    def test_a_reader_on_a_helper_the_caller_launched_itself_protects_the_process(self):
        # No run_export, no main: a fresh interpreter launches the stand-in and reads its stream with ExportReader.
        result = subprocess.run([sys.executable, "-c", INSIDE + textwrap.dedent(f"""
            import json, subprocess, sys, tempfile
            sys.path.insert(0, {str(ROOT)!r})
            from tests import fake_camera_export
            from sightcircuit.camera.export_reader import ExportReader
            with tempfile.TemporaryDirectory() as directory:
                helper = fake_camera_export.install(directory)
                producer = subprocess.Popen([str(helper), "--export-frames", "--fps", "5", "--max-seconds", "2",
                                             "--max-frames", "3", "--cameras", "0", "--parent-confirmed"],
                                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                frames = len(list(ExportReader(producer.stdout, limits={{"fps": 5, "max_seconds": 2,
                                                                       "max_frames": 3}}).frames()))
                producer.wait(timeout=20)
            print(json.dumps({{"frames": frames, "inside": inside()}}))
        """)], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        answer = json.loads(result.stdout)
        self.assertEqual(answer["frames"], 3)
        self.assertEqual(answer["inside"], {"soft": "0", "hard": "0", "dumpable": 0})

    def test_a_reader_refuses_by_name_before_reading_a_byte_without_the_flag(self):
        import io
        from unittest import mock
        from sightcircuit.camera import fake_export
        from sightcircuit.camera.export_reader import ExportReader, ExportRefused
        stream = io.BytesIO(fake_export.valid_stream())
        reader = ExportReader(stream, limits=fake_export.LIMITS)
        with mock.patch.object(coredump, "_prctl", return_value=None), self.assertRaises(ExportRefused) as caught:
            list(reader.frames())
        self.assertEqual((caught.exception.reason, reader.frames_read, stream.tell()), (coredump.REFUSAL, 0, 0))

    def test_a_validation_without_the_flag_fails_by_name(self):
        from unittest import mock
        from sightcircuit.commands import camera_recognize
        with mock.patch.object(coredump, "_prctl", return_value=None):
            report = camera_recognize.validate()
        self.assertEqual((report["status"], report["reason"], report["exit_code"], report["not_dumpable"]),
                         ("validation_failed", coredump.REFUSAL, 1, False))


def os_is_unprivileged():
    import os
    return os.geteuid() != 0


class ReportTests(unittest.TestCase):
    def test_the_status_is_two_booleans(self):
        status = coredump.status()
        self.assertEqual(tuple(status), coredump.FIELDS)
        self.assertTrue(all(type(value) is bool for value in status.values()))


if __name__ == "__main__":
    unittest.main()
