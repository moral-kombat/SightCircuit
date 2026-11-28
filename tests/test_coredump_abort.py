"""An abort after ``coredump.forbid_core_files()`` leaves no core file where this host writes core files.

The proof needs a host that would have written one: a control child, with
the core limit raised to the hard limit, aborts first, and its core file must
appear. Once any test in this interpreter has applied the protection, the
hard limit is 0 and no child can raise it again, so this module proves
nothing after such a test: it says so and skips. CI therefore runs it first,
alone, in a fresh interpreter with the core pattern pointed at a temporary
directory, pinned so that it cannot skip there (``check-jobs.yml``). In the
shared run ``tests/test_coredump.py`` still asserts, from inside an aborting
child, that both settings held when it aborted.
"""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]
LINUX = sys.platform.startswith("linux")


def core_files(directory):
    return {path.name for path in Path(directory).iterdir() if path.name.startswith("core")}


@unittest.skipUnless(LINUX, "the core pattern and RLIMIT_CORE are read from /proc on Linux")
class AbortTests(unittest.TestCase):
    def setUp(self):
        import resource
        self.pattern = Path("/proc/sys/kernel/core_pattern").read_text().strip()
        if self.pattern.startswith("|"):
            self.skipTest(f"the core pattern pipes to a program ({self.pattern!r}): no file to look for here; CI points "
                          "it at a temporary directory for this module")
        if resource.getrlimit(resource.RLIMIT_CORE)[1] == 0:
            self.skipTest("this interpreter's hard core limit is already 0 (a test that ran before applied the "
                          "protection), so no control can dump: run this module alone in a fresh interpreter, as CI does")

    def abort_in(self, directory, protected):
        prelude = (f"import sys\nsys.path.insert(0, {str(ROOT)!r})\nfrom sightcircuit.runtime import coredump\n"
                   "print(__import__('json').dumps(coredump.forbid_core_files()), flush=True)\n" if protected else
                   "import resource\nhard = resource.getrlimit(resource.RLIMIT_CORE)[1]\n"
                   "resource.setrlimit(resource.RLIMIT_CORE, (hard, hard))\n")
        return subprocess.run([sys.executable, "-c", prelude + textwrap.dedent("""
            import os
            os.abort()
        """)], cwd=directory, capture_output=True, text=True, timeout=60)

    def test_the_control_dumps_and_the_protected_process_does_not(self):
        with tempfile.TemporaryDirectory() as directory:
            # Where this host writes: an absolute pattern names its directory, a relative one the working directory.
            target = Path(self.pattern).parent if self.pattern.startswith("/") else Path(directory)
            before = core_files(target)
            control = self.abort_in(directory, protected=False)
            self.assertEqual(control.returncode, -signal.SIGABRT, control.stderr)
            dumped = core_files(target) - before
            self.assertTrue(dumped, f"the control left no core file in {target} (pattern {self.pattern!r}): the host "
                                    "cannot show the protection working")
            for name in dumped:
                (target / name).unlink()
            protected = self.abort_in(directory, protected=True)
            self.assertEqual(protected.returncode, -signal.SIGABRT, protected.stderr)
            self.assertEqual(json.loads(protected.stdout), {"core_limit_zero": True, "not_dumpable": True})
            self.assertEqual(core_files(target) - before, set())
            self.assertEqual(os.listdir(directory), [])


if __name__ == "__main__":
    unittest.main()
