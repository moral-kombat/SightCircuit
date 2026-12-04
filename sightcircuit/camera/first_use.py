"""The camera path's first use, paid before a camera run launches anything (``prime``).

NumPy and OpenCV are imported inside the functions each camera frame's
conversion calls (``convert.to_bgr``, ``region.prepare``), so the first call
loads their libraries with the interpreter lock held: on a cold host that took
seconds, during which no other Python thread ran, the reader of the helper's
stream and the presence watch's heartbeat reader included (2026-12-03). Paid
here, before the helper or a watcher is running, it holds up nothing.

Shared by the camera HUD stage (``CameraHudStage.prime``) and ``recognize()``.
It is a module of its own so that ``region.py``'s imports stay what they are.
"""

import time

from .. import convert
from ..frame import Frame
from . import region
from .contract import FOURCC

__all__ = ("PRIME_SIZE", "prime")

# The blank frame ``prime`` converts: the camera export's pixel format, larger than the processing size so that the
# resize is taken too.
PRIME_SIZE = (1280, 960)


def prime(views=None):
    """Pay the conversion's first use; returns ``(image, mapping)`` of the last conversion.

    A blank frame of the export's format goes through what each camera
    frame's conversion calls: ``convert.to_bgr`` without views, else
    ``region.prepare`` once for each distinct view (``mapping`` is None
    without views). Nothing is shown, saved, sent or counted, and no detector
    is called.
    """
    width, height = PRIME_SIZE
    frame = Frame(bytes(width * height * 3), FOURCC, width, height, width * 3, "prime", 0, time.monotonic_ns())
    if not views:
        return convert.to_bgr(frame), None
    image = mapping = None
    for view in dict.fromkeys(views):
        image, mapping = region.prepare(frame, view)
    return image, mapping
