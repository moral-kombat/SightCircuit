"""What the app reads of the headset around a run: SteamVR's processes, heat, battery and charger (item L33).

Between two starts in one app window no Frame manager takes the readings the
session's rules ask for (``docs/live-capture.md``, "The running program", rules
4 and 6), so the app takes them itself. Reading only, from ``/proc`` and
``/sys``: no SteamVR call, no camera, no service. A value that cannot be read
is ``None`` and is never taken for a good one where a rule needs it
(``again_refusal``). Nothing here is camera data, and none of it proves that a
view is normal: the wearer answers that.
"""
import os

from . import sensors

# The three processes the rules name. SteamVR's compositor and server must be the same processes after a run as
# before it; a tracking service that came back is reported, and that run is not counted.
PROCESSES = {"compositor": "vrcompositor", "server": "vrserver", "tracking": "XRService"}
MUST_STAY = ("compositor", "server")
READING_KEYS = ("processes", "charger_online", "battery_pct", "throttled", "cpu_temp_max")


def processes(root="/"):
    """``{name: "pid-start"}`` for ``PROCESSES``; ``None`` for one that is not there, or there more than once.

    The start is the kernel's own (clock ticks since the boot), so a process that ended and came back under the
    same number is told apart. One that has ended and still has its entry (a zombie) is not there.
    """
    found = {name: [] for name in PROCESSES}
    names = {program: name for name, program in PROCESSES.items()}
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
    return {name: values[0] if len(values) == 1 else None for name, values in found.items()}


def read(root="/", sampler=None):
    """One reading (``READING_KEYS``); ``None`` for what cannot be read."""
    row = (sensors.SensorSampler(root) if sampler is None else sampler).sample()
    cooling = [row[name] for name in ("throttle_cpu", "throttle_gpu") if row.get(name) is not None]
    return {"processes": processes(root),
            "charger_online": {"1": True, "0": False}.get(row.get("charger_online")),
            "battery_pct": row.get("bat_pct"), "throttled": any(cooling) if cooling else None,
            "cpu_temp_max": row.get("cpu_temp_max")}


def same(before, after, name):
    """Whether process ``name`` is the same in both readings; ``None`` when either could not read it before the run,
    ``False`` when it was read before and is gone or another one after."""
    old = ((before or {}).get("processes") or {}).get(name)
    if old is None or after is None:
        return None
    return (after.get("processes") or {}).get(name) == old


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
