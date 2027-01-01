"""What the app watches by itself while a run is on: the display driver's errors and the free memory (item L47).

On 2026-12-25 SteamVR's compositor was killed in a long run. The kernel's
display driver had logged "vblank timeout" before it, and the free memory had
fallen by about 0.9 GB. Until item L47 somebody beside the wearer followed
both and asked for Stop. Nobody is beside an app that was opened by its icon,
so its window asks a ``RunGuard`` at every tick and ends the run itself.

The kernel's journal is followed by ``journalctl``, as the headset's own user.
A thread starts it, reads it and ends it, so that the window waits for none of
that. Of what it writes nothing is kept but whether the driver's line was
there. It is killed with the run, and by the kernel when the app is gone,
however that ended (``supervision.enter_worker``). A watch that cannot be held
ends no run: ``report`` says that it was not.
"""
import os
import re
import select
import signal
import subprocess
import sys
import threading
import time

from . import guard, supervision

ENDS = (DISPLAY_ERROR, MEMORY) = ("display_error", "memory")  # What ended the run, in the report.
KEYS = ("display_watched", "memory_watched", "noticed", "after_seconds", "ended_run")
FOLLOW = ("journalctl", "-k", "-f", "-n", "0", "-o", "cat")  # From now on: no line from before the run.
FOLLOWER = ("import sys; sys.path.insert(0, sys.argv[1]); "
            "from sightcircuit.runtime.run_guard import exec_follower; exec_follower(sys.argv[2:])")
# "[drm:dpu_encoder_phys_vid_wait_for_commit_done:729] [dpu error]DSI-35 phys.split_role 1 vblank timeout: 400000"
DRIVER_LINE = re.compile(rb"dpu[^\n]{0,200}vblank timeout")
# What journalctl says when this user may read their own journal and not the system's; it then goes on without it.
NOT_ALLOWED = b"not seeing messages from"
READ_BYTES, LINE_BYTES = 16_384, 1024  # Read at once, and kept of a line that is not whole yet.
PAUSE_SECONDS = 0.02  # After each read, so that a journal that floods costs the app little.
WAKE_SECONDS = 0.25  # How soon the thread sees, at the latest, that the run is over.
MEMORY_SECONDS = 5.0
MEMORY_FALL = 10 ** 9  # Bytes. A fall of more than this ends the run.


def exec_follower(command):
    """In the launched process: end with the thread that launched it, then become ``command``."""
    if supervision.enter_worker(signal.SIGKILL):
        os.environ.pop(supervision.SUPERVISOR_PID_VARIABLE, None)
        os.execvp(command[0], command)


def memory_available(root="/"):
    """The kernel's MemAvailable in bytes, or None."""
    try:
        with open(os.path.join(root, "proc/meminfo")) as handle:
            found = re.search(r"^MemAvailable:\s+(\d+) kB$", handle.read(), re.MULTILINE)
    except (OSError, UnicodeDecodeError):
        return None
    return None if found is None else int(found[1]) * 1024


class JournalWatch:
    """The kernel's journal from ``start`` to ``stop``, on a thread of its own. ``error``: the driver's line came.
    ``followed``: the journal is followed, or was until the line came or ``stop``."""

    def __init__(self):
        self.error = self.followed = False
        self.ending = threading.Event()

    def start(self):
        self.followed = True
        try:
            threading.Thread(target=self._follow, name="run-guard-journal", daemon=True).start()
        except RuntimeError:  # No thread to be had.
            self.followed = False

    def stop(self):
        """Never waits: the thread ends the child, ``WAKE_SECONDS`` from now at the latest."""
        self.ending.set()

    def _follow(self):
        try:
            # From this thread, which outlives the child: the kernel ends it with the thread that launched it.
            process = subprocess.Popen(
                [sys.executable, "-I", "-c", FOLLOWER, str(guard.ROOT), *FOLLOW], stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0, start_new_session=True,
                env={**os.environ, supervision.SUPERVISOR_PID_VARIABLE: str(os.getpid())})
        except (OSError, ValueError):
            self.followed = False
            return
        try:
            self.error = self._read(process.stdout.fileno())
        finally:
            if not self.error and not self.ending.is_set():
                self.followed = False
            process.kill()
            process.wait()
            process.stdout.close()

    def _read(self, descriptor):
        """Whether the driver's line came before the run's end or the journal's."""
        rest = b""
        while not self.ending.is_set():
            if not select.select([descriptor], [], [], WAKE_SECONDS)[0]:
                continue
            read = os.read(descriptor, READ_BYTES)
            text = rest + read
            if DRIVER_LINE.search(text):
                return True
            if not read or NOT_ALLOWED in text:
                return False
            rest = text.rpartition(b"\n")[2][-LINE_BYTES:]
            self.ending.wait(PAUSE_SECONDS)
        return False


class RunGuard:
    """Both watches of one run. ``now_ns`` is the window's clock."""

    def __init__(self, root="/"):
        self.root = root
        self.journal = self.started_ns = self.looked_ns = self.memory = self.noticed = self.after_seconds = None
        self.memory_watched, self.in_time = False, True
        self.noticed_at = None  # When something was noticed, in seconds on the host's monotonic clock.

    def start(self, now_ns):
        self.started_ns = self.looked_ns = now_ns
        self.memory = memory_available(self.root)
        self.memory_watched = self.memory is not None
        self.journal = JournalWatch()
        self.journal.start()

    def look(self, now_ns):
        """Why the run is to end now (``ENDS``), or None. The first reason stays."""
        if self.noticed is None:
            if self.journal.error:
                self.noticed = DISPLAY_ERROR
            elif self.memory_watched and (now_ns - self.looked_ns) / 1e9 >= MEMORY_SECONDS:
                self.looked_ns, memory = now_ns, memory_available(self.root)
                self.memory_watched = memory is not None
                if self.memory_watched and self.memory - memory > MEMORY_FALL:
                    self.noticed = MEMORY
            if self.noticed is not None:
                self.after_seconds = round((now_ns - self.started_ns) / 1e9, 1)
                self.noticed_at = time.monotonic()
        return self.noticed

    def too_late(self):
        """The run was at its end already when something was noticed: that did not end it."""
        self.in_time = False

    def stop(self):
        """The run is over, or it has not begun: nothing is stopped then, and ``start`` still watches."""
        if self.journal is not None:
            self.journal.stop()

    def report(self):
        """``KEYS`` for the report's window block; None when no run was started."""
        if self.started_ns is None:
            return None
        return dict(zip(KEYS, (self.journal.followed, self.memory_watched, self.noticed, self.after_seconds,
                               self.noticed if self.in_time else None)))
