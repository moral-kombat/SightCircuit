"""No core file from a process that can hold frames from a live source.

The consent rule lets a camera run save counts, labels, boxes, timings and
format metadata, never pixels. A core file is a copy of a process's memory,
and the memory of a process that receives exported frames holds pixels; the
headset collects core files (systemd-coredump). So every command that can
hold frames from a live source calls ``forbid_core_files()`` first thing in
its ``main``, before any source is opened (``tests/test_coredump.py`` holds
the list and finds a command that forgets it), and the two live sources
refuse to start in a process where it was called and did not take
(``refusal``).

What it does, on Linux: ``RLIMIT_CORE`` soft and hard to 0, which every child
inherits and an unprivileged child cannot raise again, and
``prctl(PR_SET_DUMPABLE, 0)`` through ``ctypes``, which the kernel resets on
``execve`` (a launched program is covered by the inherited limit, and the
camera helper sets both for itself). Elsewhere: the limit where the
``resource`` module has it (macOS), nothing on Windows (no ``resource``, no
``prctl``); the run goes on and the report's booleans say what holds.

SIGABRT, which native code raises on a failed assertion, dumps core by
default and cannot be made safe by a handler (the process is already in an
unknown state); only the limit and the dumpable flag cover it.
"""
import ctypes
import sys

try:
    import resource
except ImportError:  # Windows: no rlimits.
    resource = None

PR_GET_DUMPABLE, PR_SET_DUMPABLE = 3, 4  # <linux/prctl.h>
REFUSAL = "core_files_not_prevented"
FIELDS = ("core_limit_zero", "not_dumpable")
_attempted = False


def _prctl():
    """libc's ``prctl`` on Linux, typed; None elsewhere or when it cannot be found."""
    if not sys.platform.startswith("linux"):
        return None
    try:
        prctl = ctypes.CDLL(None, use_errno=True).prctl
    except (OSError, AttributeError):
        return None
    prctl.argtypes = (ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong)
    prctl.restype = ctypes.c_int
    return prctl


def status():
    """What holds for this process now: ``{"core_limit_zero": bool, "not_dumpable": bool}`` (format metadata)."""
    limit_zero = False
    if resource is not None and hasattr(resource, "RLIMIT_CORE"):
        try:
            limit_zero = resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
        except (OSError, ValueError):
            limit_zero = False
    prctl = _prctl()
    return {"core_limit_zero": limit_zero, "not_dumpable": prctl is not None and prctl(PR_GET_DUMPABLE, 0, 0, 0, 0) == 0}


def forbid_core_files():
    """Make this process unable to leave a core file; returns ``status()`` afterwards, for the report.

    Never raises: a step the platform does not have, or that fails, is left
    out, and the returned booleans say so (on Linux ``refusal`` then stops a
    live source from starting).
    """
    global _attempted
    _attempted = True
    if resource is not None and hasattr(resource, "RLIMIT_CORE"):
        try:
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        except (OSError, ValueError):
            pass
    prctl = _prctl()
    if prctl is not None:
        prctl(PR_SET_DUMPABLE, 0, 0, 0, 0)
    return status()


def refusal():
    """``REFUSAL`` on Linux when ``forbid_core_files`` was called in this process and either part does not hold."""
    if _attempted and sys.platform.startswith("linux") and not all(status().values()):
        return REFUSAL
    return None
