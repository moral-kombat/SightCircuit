"""What the app reads of the headset around a run: SteamVR's processes, heat, battery and charger (item L33).

Between two starts in one app window no Frame manager takes the readings the
session's rules ask for (``docs/live-capture.md``, "The running program", rules
4 and 6), so the app takes them itself. During a run it reads them too, every
15 seconds, for the window's warnings alone (item L34). Reading only, from
``/proc`` and ``/sys``: no SteamVR call, no camera, no service. A value that
cannot be read is ``None`` and is never taken for a good one where a rule
needs it (``again_refusal``). Nothing here is camera data, and none of it
proves that a view is normal: the wearer answers that.
"""
import os
import queue
import threading
import time

from . import sensors

# The three processes the rules name, by the names the kernel may give them. SteamVR's compositor and server must be the
# same processes after a run as before it; a tracking service that came back is reported, and that run is not counted. On
# the Frame that service's main thread has renamed itself (E116), so until 2026-12-24 no run's report could say whether it
# had stayed (E119).
PROCESSES = {"compositor": ("vrcompositor",), "server": ("vrserver",), "tracking": ("XRService", "XRServiceLoopTh")}
MUST_STAY = ("compositor", "server")
READING_KEYS = ("processes", "charger_online", "battery_pct", "throttled", "cpu_temp_max")
READ_SECONDS = 1.0  # How long a page waits for a reading, where it waits at all; a usual one takes milliseconds.


def processes(root="/"):
    """``{name: ["pid-start", ...]}`` for ``PROCESSES``: every process there is of each name, usually one.

    The start is the kernel's own (clock ticks since the boot), so a process that ended and came back under the
    same number is told apart. One that has ended and still has its entry (a zombie) is not there. A second one of a
    name need not mean anything: a process that starts another has a copy of itself for a moment.
    """
    found = {name: [] for name in PROCESSES}
    names = {program: name for name, programs in PROCESSES.items() for program in programs}
    directory = os.path.join(root, "proc")
    try:
        entries = [entry for entry in os.listdir(directory) if entry.isdigit()]
    except OSError:
        entries = []
    for pid in entries:
        try:
            with open(os.path.join(directory, pid, "comm")) as handle:
                name = names.get(handle.read().strip())
            if name is None:
                continue
            with open(os.path.join(directory, pid, "stat")) as handle:
                fields = handle.read().rpartition(")")[2].split()  # From field 3 on; the name may hold spaces.
            if fields[0] not in ("Z", "X", "x"):  # Field 3 is the state, field 22 the start.
                found[name].append(f"{int(pid)}-{int(fields[19])}")
        except (OSError, ValueError, IndexError, UnicodeDecodeError):
            continue  # It ended while it was read, or is not ours to read.
    return {name: sorted(values) for name, values in found.items()}


def read(root="/", sampler=None):
    """One reading (``READING_KEYS``); ``None`` for what cannot be read."""
    row = (sensors.SensorSampler(root) if sampler is None else sampler).sample()
    cooling = [row[name] for name in ("throttle_cpu", "throttle_gpu") if row.get(name) is not None]
    return {"processes": processes(root),
            "charger_online": {"1": True, "0": False}.get(row.get("charger_online")),
            "battery_pct": row.get("bat_pct"), "throttled": any(cooling) if cooling else None,
            "cpu_temp_max": row.get("cpu_temp_max")}


class Reader:
    """``read`` on a thread of its own, one reading at a time. A file under ``/sys`` can hang on its driver: that is to
    cost the reading and nothing else, and a window that waited for it would keep Stop waiting too."""

    def __init__(self, read):
        self.read, self.readings, self.under_way = read, queue.SimpleQueue(), False

    def begin(self):
        """Start a reading unless one is still under way; ``arrived`` gives it."""
        if not self.under_way:
            self.under_way = True
            try:
                threading.Thread(target=self._take, name="headset-reading", daemon=True).start()
            except RuntimeError:  # No thread to be had.
                self.readings.put(None)

    def _take(self):
        try:
            reading = self.read()
        except Exception:  # A reading is never worth a window.
            reading = None
        self.readings.put(reading)

    def arrived(self, wait=0.0):
        """``(True, the reading under way)`` once it is there, waiting ``wait`` seconds at most; else ``(False, None)``.
        """
        if not self.under_way:
            return False, None
        try:
            reading = self.readings.get(timeout=wait) if wait > 0 else self.readings.get_nowait()
        except queue.Empty:
            return False, None
        self.under_way = False
        return True, reading

    def now(self, wait=READ_SECONDS):
        """A reading begun now, or ``None`` when it is not there after ``wait`` seconds."""
        until = time.monotonic() + wait
        if self.under_way and not self.arrived(wait)[0]:
            return None  # An earlier one still hangs.
        self.begin()
        return self.arrived(max(0.001, until - time.monotonic()))[1]


def running(reading, name):
    """The processes of ``name`` in a reading."""
    return tuple(((reading or {}).get("processes") or {}).get(name) or ())


def same(before, after, name):
    """Whether process ``name`` of the first reading is still there in the second; ``None`` when the first did not
    find exactly one, or there is no second."""
    old = running(before, name)
    return None if len(old) != 1 or after is None else old[0] in running(after, name)


def baseline(first, now):
    """What an app's runs are judged against: its first reading, with each process that one did not find, or found
    twice, taken from ``now``. For readings before the first run only."""
    if first is None or now is None:
        return first or now
    kept = {name: running(first if len(running(first, name)) == 1 else now, name) for name in PROCESSES}
    return {**first, "processes": kept}


def again_refusal(first, now):
    """Why no further start may follow without the Frame manager, by name, or ``None``.

    ``first`` is the reading before the window's first run, ``now`` the one after the last. SteamVR's compositor and
    server must have been read then and be the same now; the headset must not say that it is slowing itself, nor that
    the charger is off. The last two are refused only when read as such: the sensors' paths are not confirmed on every
    SteamOS, so a value that is missing there says nothing.
    """
    kept = [same(first, now, name) for name in MUST_STAY]
    if False in kept:
        return "steamvr_restarted"
    if None in kept:
        return "steamvr_not_read"
    if now.get("throttled") is True:
        return "headset_throttled"
    if now.get("charger_online") is False:
        return "charger_off"
    return None


def report_block(before, after):
    """The two readings as the report's window block keeps them: values and whether each process stayed, no numbers
    of processes. ``None`` when nothing was read before the run."""
    if before is None:
        return None
    values = ("charger_online", "battery_pct", "throttled", "cpu_temp_max")
    return {"basis": "proc_and_sys", **{f"{name}_same": same(before, after, name) for name in PROCESSES},
            "before": {name: before.get(name) for name in values},
            "after": None if after is None else {name: after.get(name) for name in values}}
