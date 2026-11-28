"""No process that can hold frames from a live source can leave a core file (``sightcircuit.runtime.coredump``)."""
import ast
import json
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
# Every command that can hold frames from a live source: it calls ``forbid_core_files()`` first in ``main``.
COVERED = frozenset((
    "sightcircuit/commands/camera_recognize.py", "sightcircuit/commands/camera_guide.py",
    "sightcircuit/commands/camera_hud.py", "sightcircuit/commands/mirror_check.py",
    "sightcircuit/commands/mirror_recognize.py", "sightcircuit/commands/hud_marker_observer.py",
    "sightcircuit/commands/fallback_measure.py", "scripts/shm_capture_check.py",
))
# Commands that import a live source's module and never open one.
LEFT_ALONE = {
    "sightcircuit/commands/evaluate_detectors.py": "file-only: mirror_device's grayscale helpers on saved stills",
    "sightcircuit/commands/live_pipeline.py": "synthetic only: runtime.live.run_pipeline refuses a live source",
}
LIVE_MODULES = frozenset(("sightcircuit.sources.camera_helper", "sightcircuit.sources.mirror",
                          "sightcircuit.sources.mirror_device"))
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
    closed = {".".join(item.split(".")[:end]) for item in found for end in range(1, item.count(".") + 2)}
    return {item for item in closed if item in LIBRARY}


def reaches_live_source(path):
    seen, pending = set(), list(imported(path))
    while pending:
        module = pending.pop()
        if module not in seen:
            seen.add(module)
            pending.extend(imported(LIBRARY[module]))
    return bool(seen & LIVE_MODULES)


def main_starts_with_the_protection(path):
    tree = ast.parse(path.read_text(), str(path))
    main = next((node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main"), None)
    if main is None:
        return False
    body = main.body[1:] if ast.get_docstring(main) else main.body
    call = body[0].value if body and isinstance(body[0], ast.Expr) else None
    return (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and
            call.func.attr == "forbid_core_files" and ast.unparse(call.func.value) == "coredump")


class StaticTests(unittest.TestCase):
    def test_every_command_that_can_open_a_live_source_forbids_core_files_first(self):
        candidates = [*(ROOT / "sightcircuit/commands").glob("*.py"), *(ROOT / "scripts").glob("*.py")]
        reaching = {str(path.relative_to(ROOT)) for path in candidates
                    if "def main" in path.read_text() and reaches_live_source(path)}
        self.assertEqual(reaching, COVERED | set(LEFT_ALONE), "add the command to COVERED (and call "
                         "coredump.forbid_core_files() first in its main) or to LEFT_ALONE with the reason")
        for name in sorted(COVERED):
            with self.subTest(command=name):
                self.assertTrue(main_starts_with_the_protection(ROOT / name))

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
            before = coredump.refusal()
            did = coredump.forbid_core_files()
            print(json.dumps({{"did": did, "inside": inside(), "before": before, "after": coredump.refusal()}}))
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

    def test_an_abort_after_the_call_leaves_no_core_file(self):
        pattern = Path("/proc/sys/kernel/core_pattern").read_text().strip()
        with tempfile.TemporaryDirectory() as control:
            # Without the call, and with the limit raised as far as allowed: does this host write a core here?
            self.run_python(textwrap.dedent("""
                import os, resource
                hard = resource.getrlimit(resource.RLIMIT_CORE)[1]
                resource.setrlimit(resource.RLIMIT_CORE, (hard, hard))
                os.abort()
            """), cwd=control)
            observable = any(Path(control).iterdir())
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
            # A core pattern cannot be pointed at a temporary directory from an unprivileged container; a relative
            # pattern would have written into the working directory, which stays empty.
            self.assertEqual(list(Path(directory).iterdir()), [])
        if not observable:
            self.skipTest(f"this host writes no core file into the working directory (core_pattern {pattern!r}); "
                          "the limits above were asserted")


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
