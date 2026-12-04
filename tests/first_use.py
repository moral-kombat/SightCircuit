"""A first use of OpenCV that keeps the interpreter lock, as a cold host's first ``import cv2`` does.

CPython loads an extension module's shared libraries without releasing the
interpreter lock, so on a cold host the first ``import cv2`` (made inside the
functions the first camera frame calls) stops every other Python thread for
as long as the load takes: the reader of the helper's stream and the presence
watch's heartbeat reader among them (2026-12-03: 6.9 s, ``consumer_stalled``).
A test process has imported OpenCV long before, so ``slow_first_use`` puts a
stand-in in ``sys.modules["cv2"]`` whose first attribute access holds the lock
for ``seconds`` (libc's ``sleep`` through ``ctypes.PyDLL``, which does not
release it, unlike ``ctypes.CDLL``), then hands every attribute to the real
module.
"""
import contextlib
import ctypes
import sys
import types


class _SlowFirstUse(types.ModuleType):
    def __init__(self, real, seconds):
        super().__init__(real.__name__)
        self._real, self._seconds, self.held = real, seconds, 0

    def __getattr__(self, name):
        if not self.held:
            self.held = 1
            ctypes.PyDLL(None).sleep(self._seconds)  # The interpreter lock is held throughout.
        return getattr(self._real, name)


@contextlib.contextmanager
def slow_first_use(seconds=5, name="cv2"):
    """``sys.modules[name]`` replaced by the stand-in for the block; yields it (``held`` says whether it was used)."""
    __import__(name)
    real = sys.modules[name]
    stand_in = _SlowFirstUse(real, seconds)
    sys.modules[name] = stand_in  # Only this key is replaced and restored: modules first imported meanwhile stay.
    try:
        yield stand_in
    finally:
        sys.modules[name] = real
