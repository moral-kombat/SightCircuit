"""What the app watches by itself during a run (work-order item L47): the kernel's journal and the free memory.

Cloud checks only: a pretend ``journalctl`` on PATH, a made-up ``/proc/meminfo`` and the test's own clock. What the
app's window does with it is ``tests/test_app_launch.py``'s.
"""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from sightcircuit.runtime import run_guard

ROOT = Path(__file__).resolve().parents[1]
S = 1_000_000_000
PROGRAMS = os.environ["PATH"]
DRIVER = ("[drm:dpu_encoder_phys_vid_wait_for_commit_done:729] [dpu error]DSI-35 phys.split_role 1 vblank timeout: 400000\n"
          "[drm:_dpu_encoder_wait:101] [dpu error]wait for enc DSI-35 commit done returned -110\n")
HINT = ("Hint: You are currently not seeing messages from other users and the system.\n"
        "      Users in groups 'adm', 'systemd-journal' can see all messages.\n")
# Pretend journals. ``said``: what a test writes to the file of that name, once it is there; then silence.
SAID = 'while [ ! -e "$here/said" ]; do sleep 0.02; done\ncat "$here/said"\nexec sleep 60'
SILENT, ENDS, FLOODS, ENDLESS = "exec sleep 60", "exit 1", "exec yes 'usb 1-1: new device'", "exec cat /dev/zero"


class Journal:
    """A pretend ``journalctl``, alone on PATH before the system's own; without a ``script`` there is none at all.
    ``memory`` is what the made-up ``/proc/meminfo`` says is available."""

    def __init__(self, case, script=SILENT):
        directory = tempfile.TemporaryDirectory()
        case.addCleanup(directory.cleanup)
        self.root, programs = Path(directory.name), Path(directory.name) / "bin"
        programs.mkdir()
        (self.root / "proc").mkdir()
        self.memory(5 * 10 ** 9)
        if script is not None:
            program = programs / "journalctl"
            # As the real one: what was logged before is left out for ``-n 0`` alone.
            program.write_text(f"#!/bin/sh\nhere='{self.root}'\necho $$ >>\"$here/started\"\n"
                               f"case \"$*\" in '-k -f -n 0 -o cat') ;; *) cat \"$here/before\" ;; esac\n{script}\n")
            program.chmod(0o755)
        (self.root / "before").write_text(DRIVER)
        path = str(programs) if script is None else f"{programs}{os.pathsep}{PROGRAMS}"
        patched = mock.patch.dict(os.environ, {"PATH": path})
        patched.start()
        case.addCleanup(patched.stop)
        case.addCleanup(self.end)

    def memory(self, available):
        """``available`` bytes; None: a file that does not say."""
        said = "" if available is None else f"MemAvailable:   {available // 1024} kB\n"
        (self.root / "proc/meminfo").write_text(f"MemTotal:       15900000 kB\nMemFree:          200000 kB\n{said}")

    def say(self, text):
        part = self.root / "part"
        part.write_text(text)
        part.rename(self.root / "said")

    def children(self):
        """The process numbers of every pretend journalctl that was started."""
        path = self.root / "started"
        return [int(line) for line in path.read_text().split()] if path.is_file() else []

    def running(self):
        return [pid for pid in self.children() if alive(pid)]

    def end(self):
        for pid in self.running():
            os.kill(pid, signal.SIGKILL)


def alive(pid):
    try:
        return Path(f"/proc/{pid}/stat").read_text().rpartition(")")[2].split()[0] not in "ZX"
    except OSError:
        return False


def until(condition, seconds=20):
    deadline = time.monotonic() + seconds
    while not condition():
        if time.monotonic() > deadline:
            return False
        time.sleep(0.01)
    return True


def threads():
    return [one for one in threading.enumerate() if one.name == "run-guard-journal"]


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux only: /proc and the parent-death signal")
class RunGuardTests(unittest.TestCase):
    def started(self, script=SILENT, wait=True):
        self.journal = Journal(self, script)
        guard = run_guard.RunGuard(self.journal.root)
        self.addCleanup(guard.stop)
        guard.start(100 * S)
        if wait:
            self.assertTrue(until(self.journal.children))
        return guard

    def ended(self, guard):
        """``stop`` returns at once, and then neither the child nor its thread is left."""
        began = time.monotonic()
        guard.stop()
        self.assertLess(time.monotonic() - began, 0.2)
        self.assertTrue(until(lambda: not threads()))
        self.assertEqual([pid for pid in self.journal.children() if os.path.exists(f"/proc/{pid}")], [])  # Collected too.

    def test_the_drivers_line_ends_the_run_once_and_its_child_is_gone(self):
        guard = self.started(SAID)
        self.assertIsNone(guard.look(101 * S))
        self.journal.say("usb 1-1: new device\n" + DRIVER * 3)
        self.assertTrue(until(lambda: guard.journal.error))
        self.assertEqual(guard.look(199 * S), "display_error")
        self.journal.memory(10 ** 9)
        self.assertEqual(guard.look(250 * S), "display_error")  # The first reason and its time stay.
        self.assertEqual(guard.report(), {"display_watched": True, "memory_watched": True, "noticed": "display_error", "ended_run": "display_error",
                                          "after_seconds": 99.0})
        self.assertTrue(until(lambda: not self.journal.running() and not threads()))
        self.ended(guard)

    def test_a_line_that_is_not_the_drivers_and_one_from_before_the_run_end_nothing(self):
        guard = self.started(SAID)
        self.journal.say("i915 0000:00:02.0: vblank timeout on pipe A\ndpu: ready\nother: vblank timeout: 400000\n"
                         "[dpu error]wait for enc DSI-35 commit done returned -110\n")
        time.sleep(0.4)
        self.assertIsNone(guard.look(101 * S))
        self.assertEqual(guard.report()["display_watched"], True)
        self.ended(guard)
        self.assertEqual(guard.report(), {"display_watched": True, "memory_watched": True, "noticed": None, "ended_run": None,
                                          "after_seconds": None})

    def test_a_line_that_comes_in_two_parts_is_one(self):
        guard = self.started(f"printf '%s' '{DRIVER[:92]}'\nsleep 0.2\nprintf '%s' '{DRIVER[92:114]}'\nexec sleep 60")
        self.assertNotIn("vblank timeout", DRIVER[:92])
        self.assertTrue(until(lambda: guard.journal.error))

    def test_a_journal_that_cannot_be_followed_ends_nothing_and_is_said(self):
        for name, script in (("none", None), ("exits", ENDS), ("not allowed", f"printf '%s' \"{HINT}\" >&2\nexec sleep 60"),
                             ("ends later", "sleep 0.2")):
            with self.subTest(name=name):
                guard = self.started(script, wait=False)
                self.assertTrue(until(lambda: not guard.journal.followed))
                self.assertIsNone(guard.look(110 * S))
                self.ended(guard)
                self.assertEqual(guard.report(), {"display_watched": False, "memory_watched": True, "noticed": None, "ended_run": None,
                                                  "after_seconds": None})
                self.journal.memory(10 ** 9)
                self.assertEqual(guard.look(120 * S), "memory")  # The other watch goes on.
        for target, error in ((run_guard.subprocess, OSError("no more processes")), (run_guard.threading, RuntimeError("no thread"))):
            name = "Popen" if target is run_guard.subprocess else "Thread"
            with self.subTest(name=name), mock.patch.object(target, name, side_effect=error):
                guard = self.started(wait=False)
                self.assertTrue(until(lambda: not guard.journal.followed))
                guard.stop()

    def test_a_flood_and_an_endless_line_are_read_in_bounds_and_the_child_ends(self):
        for script in (FLOODS, ENDLESS):
            with self.subTest(script=script):
                guard = self.started(script)
                kept, real = [], os.read
                with mock.patch.object(run_guard.os, "read", side_effect=lambda fd, most: kept.append(most) or real(fd, most)):
                    used = time.process_time()
                    time.sleep(0.5)
                    self.assertLess(time.process_time() - used, 0.4)
                self.assertLess(len(kept), 0.5 / run_guard.PAUSE_SECONDS + 5)
                self.assertEqual(set(kept), {run_guard.READ_BYTES})
                self.assertIsNone(guard.look(101 * S))
                self.assertTrue(guard.report()["display_watched"])
                self.ended(guard)
        guard = self.started("head -c 200000 /dev/zero\necho\ncat \"$here/before\"\nexec sleep 60")
        self.assertTrue(until(lambda: guard.journal.error))  # And what comes after it is still found.

    def test_what_is_kept_of_a_line_without_an_end_is_bounded(self):
        seen, pattern = [], run_guard.DRIVER_LINE
        with mock.patch.object(run_guard, "DRIVER_LINE") as line:
            line.search.side_effect = lambda text: seen.append(len(text)) or pattern.search(text)
            guard = self.started(ENDLESS)
            self.assertTrue(until(lambda: len(seen) > 10))
            self.ended(guard)
        self.assertLessEqual(max(seen), run_guard.READ_BYTES + run_guard.LINE_BYTES)

    def test_the_memory_is_looked_at_every_few_seconds_against_its_value_at_the_start(self):
        guard = self.started()
        for second, fallen, ended in ((106, 0.9, None), (112, 1.0, None), (118, 0.2, None), (120, 1.1, None),
                                      (123.5, 1.1, "memory"), (130, 0, "memory")):
            self.journal.memory(5 * 10 ** 9 - round(fallen * 10 ** 9))
            with self.subTest(second=second):
                self.assertEqual(guard.look(round(second * S)), ended)
        self.assertEqual(guard.report(), {"display_watched": True, "memory_watched": True, "noticed": "memory", "ended_run": "memory",
                                          "after_seconds": 23.5})
        self.ended(guard)

    def test_a_memory_that_cannot_be_read_ends_nothing_and_is_said(self):
        guard = self.started()
        self.journal.memory(None)
        self.assertIsNone(guard.look(106 * S))
        self.journal.memory(1)
        self.assertIsNone(guard.look(112 * S))
        self.assertFalse(guard.report()["memory_watched"])
        self.assertIsNone(run_guard.memory_available(self.journal.root / "none"))
        self.assertGreater(run_guard.memory_available(), 10 ** 7)

    def test_a_stop_before_the_child_was_there_and_a_run_that_never_began_leave_nothing(self):
        guard = self.started(wait=False)
        self.ended(guard)
        self.assertTrue(guard.report()["display_watched"])
        guard.stop()
        later = run_guard.RunGuard(self.journal.root)
        later.stop()  # The window's pages before the run.
        self.assertIsNone(later.report())
        self.addCleanup(later.stop)
        started = len(self.journal.children())
        later.start(0)
        self.assertTrue(until(lambda: len(self.journal.children()) > started))

    def test_the_child_ends_with_an_app_that_is_killed(self):
        journal = Journal(self)
        for number in (signal.SIGKILL, signal.SIGTERM):
            app = subprocess.Popen([sys.executable, "-c", "import time\nfrom sightcircuit.runtime import run_guard\n"
                                    "run_guard.RunGuard().start(0)\nprint('on', flush=True)\ntime.sleep(60)"], cwd=ROOT,
                                   stdout=subprocess.PIPE)
            self.addCleanup(app.stdout.close)
            self.addCleanup(app.wait)
            self.addCleanup(app.kill)
            with self.subTest(signal=number):
                self.assertEqual(app.stdout.readline(), b"on\n")
                self.assertTrue(until(journal.running))
                app.send_signal(number)
                app.wait()
                self.assertTrue(until(lambda: not journal.running(), 5))


if __name__ == "__main__":
    unittest.main()
