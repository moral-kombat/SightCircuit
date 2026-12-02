"""The parts of a headset window that every window command shares: its run's worker process and its paths.

``camera_guide`` (work-order item L13) and ``camera_hud --window`` (item
L20) each put a Qt window in front of one bounded run and run that run in a
second process of the same command, on its main thread, as the supervision
primitive requires. What they share is here, moved out of ``camera_guide``
so that no command imports another: the handover of a token on an inherited
descriptor (``worker_handshake``), the window's handle on the worker
(``RunWorker``), the report's and the start hold's path checks, the
release's test, and the body text's size. Nothing here opens a camera, a
bridge or a window, and nothing lifts a gate: the worker runs only for the
window that launched it, which is a procedural control against mistakes,
not a cryptographic one.
"""
import json
import os
from pathlib import Path
import secrets
import select
import signal
import stat
import subprocess
import tempfile
import threading
import time

HANDSHAKE_SECONDS = 5.0
JOIN_SECONDS = 5.0  # How long the window waits for the worker's reader thread after the report.
# After a killed worker: how long its group (the bridge) has to retire on its death signal, as long as the client
# itself waits for the bridge's paced retirement (``overlay.BRIDGE_EXIT_SECONDS``, since #137).
RETIRE_SECONDS = 13.0  # Equal to ``overlay.BRIDGE_EXIT_SECONDS`` (pinned by ``tests/test_display_window.py``).


def group_retired(group, seconds):
    """Whether process group ``group`` has no member left within ``seconds`` (polled; nothing is signalled)."""
    deadline = time.monotonic() + seconds
    while True:
        try:
            os.killpg(group, 0)
        except ProcessLookupError:
            return True
        except PermissionError:
            pass  # A member is there, not ours to signal: still waited for.
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.05)
MIN_UNIT = 10  # The smallest body text, in pixels.


def check_report_path(path):
    """The report's path as it will be written, or ``ValueError``.

    A new ``.json`` file in an existing directory in which a file can be
    made: a probe file is created there and removed, so a run is never held
    for a report that could not be saved.
    """
    try:
        target = Path(path).expanduser()
    except RuntimeError:  # A ``~name`` the system does not know.
        raise ValueError("--report needs a path whose home directory exists") from None
    if target.suffix.lower() != ".json" or not target.parent.is_dir() or target.exists() or target.is_symlink():
        raise ValueError("--report needs a new .json path in an existing directory")
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".window-report-probe-"):
            pass
    except OSError:
        raise ValueError("--report needs a directory this command can write to") from None
    return target


def check_hold_path(path, report_path):
    """The start hold's release file as the window will look for it, or ``ValueError``. Nothing is created.

    The path is taken as written (made absolute, no link followed) and may
    not have a ``..`` in it: making ``link/..`` absolute would drop the
    link, and the window would watch one place while the operator's
    ``touch`` made a file in another. Nothing may be at it yet, a dangling
    link included, so a file left by an earlier run can never release this
    one. Its directory must exist and be a real directory, not a link to
    one; and it must be either the report's own directory, which
    ``check_report_path`` has just found writable, or a directory the user
    owns and can write to with no write permission for group or others, so
    that nobody else can say go. It may not be the report's own file, by
    whatever name: the two are compared by their resolved directories and
    their names. Only the path and its directory are examined otherwise: a
    link further up the path is the operator's to know about.
    """
    try:
        written, report = Path(path).expanduser(), Path(report_path).expanduser()
    except RuntimeError:  # A ``~name`` the system does not know.
        raise ValueError("--hold-start needs a path whose home directory exists") from None
    if ".." in written.parts:
        raise ValueError("--hold-start needs a path without '..' in it")
    target = Path(os.path.abspath(written))
    if (os.path.realpath(target.parent), target.name) == (os.path.realpath(report.parent), report.name):
        raise ValueError("--hold-start needs a path of its own, not the report's")
    try:
        directory = os.lstat(target.parent)
    except OSError:
        raise ValueError("--hold-start needs a path in an existing directory") from None
    if not stat.S_ISDIR(directory.st_mode):
        raise ValueError("--hold-start needs a path in a real directory, not a link to one")
    if os.path.lexists(target):
        raise ValueError("--hold-start needs a path where nothing exists yet; remove what an earlier run left there")
    mode = stat.S_IMODE(directory.st_mode)
    private = directory.st_uid == os.geteuid() and mode & 0o300 == 0o300 and not mode & 0o022
    try:
        beside_report = os.path.samefile(target.parent, report.parent)
    except OSError:
        beside_report = False
    if mode & 0o002:  # Anyone on the machine could say go (the review of #133: /tmp/x.go beside /tmp/x.json).
        raise ValueError("--hold-start needs a directory that others cannot write to")
    if not private and not (beside_report and os.access(target.parent, os.W_OK | os.X_OK)):
        raise ValueError("--hold-start needs a directory that only you can write to, or the report's directory")
    if inside_checkout(target) and not ignored_by_git(target):
        # A release file the work tree does not ignore makes the tree dirty, and the record then refuses the run
        # after Start (``scope_manifest_not_verified``): refused here, before the notices.
        raise ValueError("--hold-start needs a path outside the checkout or in a directory git ignores "
                         "(artifacts/ is)")
    return target


CHECKOUT = Path(__file__).resolve().parents[2]


def inside_checkout(path):
    """Whether ``path`` lies in this checkout's work tree (by its resolved directory)."""
    try:
        Path(os.path.realpath(Path(path).parent)).relative_to(CHECKOUT)
    except ValueError:
        return False
    return True


def ignored_by_git(path):
    """Whether git ignores ``path`` in this checkout: a read-only ``git check-ignore``; anything else is no."""
    try:
        return subprocess.run(["git", "-C", str(CHECKOUT), "check-ignore", "-q", "--", str(path)],
                              capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def hold_released(path):
    """Whether the release file is there: a regular file at the path itself. Its contents are never read."""
    try:
        return stat.S_ISREG(os.lstat(path).st_mode)
    except OSError:
        return False


def worker_handshake(descriptor, patience_seconds=None):
    """The token the launching window wrote for this worker, or None: the worker then runs nothing.

    The descriptor must be a pipe this process inherited, carrying one JSON
    line ``{"token", "window_pid"}`` and then its end, where ``window_pid``
    is this process's parent. A worker started by hand has no such
    descriptor. Read before anything is read from stdin.
    """
    try:
        if type(descriptor) is not int or descriptor < 3 or not stat.S_ISFIFO(os.fstat(descriptor).st_mode):
            return None
        patience = HANDSHAKE_SECONDS if patience_seconds is None else patience_seconds
        data, deadline = b"", time.monotonic() + patience
        while len(data) < 4096:
            if not select.select([descriptor], [], [], max(0.0, deadline - time.monotonic()))[0]:
                return None  # The writer never finished: not a window's handover.
            chunk = os.read(descriptor, 4096)
            if not chunk:
                break
            data += chunk
        os.close(descriptor)
        record = json.loads(data)
        token = record["token"]
        if record["window_pid"] != os.getppid() or type(token) is not str or len(token) != 32:
            return None
        int(token, 16)
        return token
    except (OSError, ValueError, KeyError, TypeError):
        return None


class RunWorker:
    """The window's handle on the run's process: start it, send it marks and a stop, receive its two events.

    ``start`` hands the worker a fresh token on a pipe it inherits (see
    ``worker_handshake``). Events reach ``on_event`` on the reader thread as
    ``("ready", monotonic_ns)``, the time the line was read, and
    ``("report", report)``; a worker that ends without a report gives
    ``("report", None)``. Only those two are passed on, and only when they
    carry the token: any other line the worker writes is counted
    (``unexpected_lines``) and dropped, so nothing else can reach the window.
    """

    def __init__(self, spec, on_event, *, command, env=None, token=None, name="window-worker", fd_flag="--worker-fd",
                 labelled_events=None, new_session=False, blocked_signals=()):
        self.spec, self.on_event = spec, on_event
        self.env = dict(os.environ, **(env or {}))
        self.command, self.name, self.fd_flag = list(command), name, fd_flag
        # Further events a worker may send, each with one label from a closed vocabulary: event -> vocabulary.
        self.labelled_events = dict(labelled_events or {})
        # In a session of its own, the worker and what it launches can be killed as one group (``kill``).
        self.new_session = new_session
        # Signals the worker starts with blocked (the calling thread's mask, which the child keeps across exec): the
        # worker unblocks them once it can take them (``guided_run.WORKER_TERMINAL_SIGNALS``).
        self.blocked_signals = tuple(blocked_signals)
        self.token = secrets.token_hex(16) if token is None else token
        self.process = self.thread = None
        self.unexpected_lines = 0
        self.retired = None  # After ``kill``: whether the worker's group emptied (``None``: not waited for).
        self.lock = threading.Lock()

    def start(self):
        read_fd, write_fd = os.pipe()
        mask = signal.pthread_sigmask(signal.SIG_BLOCK, self.blocked_signals) if self.blocked_signals else None
        try:
            self.process = subprocess.Popen([*self.command, self.fd_flag, str(read_fd)], stdin=subprocess.PIPE,
                                            stdout=subprocess.PIPE, text=True, bufsize=1, env=self.env,
                                            pass_fds=(read_fd,), start_new_session=self.new_session)
        except OSError:
            os.close(write_fd)
            raise
        finally:
            os.close(read_fd)
            if mask is not None:  # This thread's own mask again: the window takes these signals as before.
                signal.pthread_sigmask(signal.SIG_SETMASK, mask)
        os.write(write_fd, json.dumps({"token": self.token, "window_pid": os.getpid()}).encode() + b"\n")
        os.close(write_fd)
        self._send(self.spec)
        self.thread = threading.Thread(target=self._read, name=f"{self.name}-output", daemon=True)
        self.thread.start()

    def _send(self, record):
        with self.lock:
            try:
                self.process.stdin.write(json.dumps(record) + "\n")
                self.process.stdin.flush()
            except (OSError, ValueError):
                pass  # The worker has gone; its reader thread reports that.

    def _read(self):
        delivered = False
        for line in self.process.stdout:
            try:
                record = json.loads(line)
            except ValueError:
                record = None
            mine = isinstance(record, dict) and record.get("token") == self.token
            event = record.get("event") if mine else None
            if event == "ready" and not delivered:
                self.on_event(("ready", time.monotonic_ns()))
            elif (event in self.labelled_events and not delivered and type(record.get("label")) is str
                  and record["label"] in self.labelled_events[event]):
                self.on_event((event, record["label"], time.monotonic_ns()))
            elif event == "report" and not delivered and isinstance(record.get("report"), dict):
                delivered = True
                self.on_event(("report", record["report"]))
            else:
                self.unexpected_lines += 1
        self.process.wait()
        if not delivered:
            self.on_event(("report", None))

    def mark(self, label, monotonic_ns):
        self._send({"mark": label, "monotonic_ns": monotonic_ns})

    def stop(self):
        self._send({"stop": True})

    def terminate(self):
        try:
            self.process.send_signal(signal.SIGTERM)
        except (OSError, ValueError):
            pass

    def kill(self, wait_seconds=JOIN_SECONDS, retire_seconds=RETIRE_SECONDS):
        """SIGKILL to the worker alone, then reap it, then wait for what it launched in its group to retire.

        Never to the whole group: the overlay bridge shares the worker's group
        and retires itself, paced, on the SIGTERM its parent's death sends it
        (``PR_SET_PDEATHSIG``); a group SIGKILL would skip that retirement, the
        unpaced end evidence E109 is about. The camera helper and the presence
        watcher have groups of their own and end on their own bounds. With a
        session of its own, the worker's group is waited for up to
        ``retire_seconds`` (whatever is still in it then is left to its own
        death signal); ``retired`` says whether it emptied.
        """
        if self.process is None:
            return
        try:
            self.process.kill()
        except (OSError, ValueError):
            pass
        try:
            self.process.wait(timeout=wait_seconds)
        except subprocess.TimeoutExpired:
            pass
        if self.new_session:
            self.retired = group_retired(self.process.pid, retire_seconds)
        self.close()

    def close(self, join_seconds=JOIN_SECONDS):
        """After the report: close the pipes and collect the process. ``join_seconds`` is how long the reader thread
        is waited for (0 when a worker is given up on, so that the caller's tick is not held)."""
        if self.process is None:
            return
        with self.lock:
            try:
                self.process.stdin.close()
            except (OSError, ValueError):
                pass
        if self.thread is not None:
            self.thread.join(join_seconds)
            if not self.thread.is_alive():
                self.process.stdout.close()


def unit_for(width, height):
    """The body text's pixel size for a window: large for a headset, and small enough that button texts stay whole."""
    return max(MIN_UNIT, int(min(height / 30, width / 46)))
