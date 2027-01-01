"""The thread that draws the app's boxes, also between one result and the next (work-order item L36).

``BoxPresenter`` stands between the stage's pipeline and its client. The pipeline tells it each result; what is to be
seen at any moment is ``box_glide.Glide``'s to say, and how it looks ``box_neon``'s. A result is drawn at once. For a
short while after it the boxes still glide, and a new picture is drawn up to ``pictures_per_second`` times a second;
then nothing is drawn until the next result. A picture is drawn only when something in it has changed far enough to be
seen (also a result's own, item L48), and two or three times a second at least while there are results. When nothing
is left to show, the panel is taken down.

Everything the app shows goes out through this one thread, so pictures cannot overtake each other and nothing is sent
after the panel was taken down. A picture made for one result is dropped if the next has come, or if everything was
cleared, before it could be sent. It knows no camera frame and no gate; what it calls is the stage's.
"""
import math
import threading
import time

from . import box_neon
from .box_glide import Glide, PictureShift

__all__ = ("GLIDES_NS", "BoxPresenter")

# How long after a result its boxes may still be moving: until then pictures are drawn, or longer where they are to glide
# more softly (not shorter: going on with a turn, and a change of colour, take their time all the same).
GLIDES_NS = 500_000_000
JOIN_SECONDS = 2.0


class BoxPresenter:
    """Draws what a ``Glide`` says and hands it on.

    ``send(image, shown, token, first)`` is called with each picture, the ``box_glide.Shown`` it was drawn from, the
    ``token`` of the result it belongs to and whether it is that result's own, drawn as it came, and not one drawn later;
    it answers False when the picture was not handed on. ``take_down()`` is called when there is
    nothing to show any more; ``failed(error)`` once, if anything here raises: nothing more is drawn then; and
    ``drawn(milliseconds)`` with what each picture took to draw. All are called on this object's own thread. ``names``
    gives the boxes the names that are written. ``scale`` is how much larger the camera's picture is on the panel,
    across and down (the wearer's alignment), ``sure_scores`` the two that part sure boxes from unsure ones, and ``soft``
    how softly the boxes glide (``Glide``). With ``strength`` each name has the strength of its match after it, in per cent.
    """

    def __init__(self, config, threshold, *, pictures_per_second, scale, names, send, take_down, failed, drawn,
                 sure_scores=None, soft=1.0, strength=False):
        self.config, self.glide = config, Glide(config, threshold, sure_scores, soft, strength)
        self.shift, self.moves = PictureShift(), []  # And how far each result's picture had moved, in panel pixels.
        self.period_ns, self.scale, self.names = round(1e9 / pictures_per_second), scale, names
        self.send, self.take_down, self.failed, self.drawn = send, take_down, failed, drawn
        self.wake = threading.Condition()  # Over everything below.
        self.token = None  # The last result's.
        self.fresh = False  # A result, or a clearing, that no picture has been made for yet.
        self.turn = 0  # Counts results and clearings: a picture is sent only if none came while it was drawn.
        self.up = False  # Whether the last thing done was to send a picture, not to take the panel down.
        self.ended = False
        self.thread = threading.Thread(target=self._run, name="camera-hud-boxes", daemon=True)

    def start(self):
        self.thread.start()

    def stop(self):
        """Draw nothing more; True when the thread has ended. Any thread, any number of times."""
        with self.wake:
            self.ended, self.shift.last = True, None
            self.wake.notify_all()
        if self.thread.is_alive() and self.thread is not threading.current_thread():
            self.thread.join(JOIN_SECONDS)
        return not self.thread.is_alive()

    def result(self, boxes, taken_ns, small, token):
        """Take in one result; the names now shown. ``small`` is its picture's grey copy (``PictureShift.small``)."""
        with self.wake:
            moved = None if small is None else self.shift.since_last(small)
            if moved is not None:
                moved = tuple(part * size * by for part, size, by in zip(
                    moved, (self.config.width_px, self.config.height_px), self.scale))
                self.moves.append(math.hypot(*moved))
            shown = self.glide.result(boxes, taken_ns, time.monotonic_ns(), moved)
            self._told(token)
        return shown

    def clear(self):
        """Forget every thing, the last picture's grey copy too, and take the panel down."""
        with self.wake:
            self.shift.last = None
            self.glide.clear()
            self._told(None)

    def _told(self, token):
        self.token, self.fresh, self.turn = token, True, self.turn + 1
        self.wake.notify_all()

    def _run(self):
        try:
            due_ns = 0
            while True:
                with self.wake:
                    while not (self.ended or self.fresh):
                        now_ns = time.monotonic_ns()
                        gliding = (self.glide.told_ns is not None and
                                   now_ns < self.glide.told_ns + GLIDES_NS * max(1.0, self.glide.soft))
                        if gliding and now_ns >= due_ns:
                            break
                        self.wake.wait((due_ns - now_ns) / 1e9 if gliding else None)
                    if self.ended:
                        return
                    now_ns = time.monotonic_ns()
                    due_ns, first, self.fresh = now_ns + self.period_ns, self.fresh, False
                    turn, token, shown = self.turn, self.token, self.glide.picture(now_ns)
                self._present(shown, turn, token, first)
        except Exception as error:  # Anything: the run ends by this error's name, as when the pipeline draws.
            self.failed(error)

    def _present(self, shown, turn, token, first):
        if shown is None:
            return
        if not shown.boxes:
            with self.wake:
                if turn != self.turn or self.ended:
                    self.glide.not_sent()
                elif self.up:
                    self.up = False
                    self.take_down()
            return
        started = time.perf_counter()
        placed = box_neon.neon_layout(self.names(shown.boxes), self.config, [thing.stood for thing in shown.things],
                                      shown.strengths)
        image = box_neon.painted(placed, self.config, shown.lights)
        self.drawn((time.perf_counter() - started) * 1e3)
        for thing, box in zip(shown.things, placed):
            thing.stood = box.placement
        with self.wake:  # Held while it is sent, so that no clearing falls between the question and the sending.
            if turn == self.turn and not self.ended:
                self.up = True
                if self.send(image, shown, token, first) is not False:
                    return
            self.glide.not_sent()
