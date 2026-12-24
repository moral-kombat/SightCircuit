"""How the app's boxes move and when they come and go, from one result to the next (work-order item L36).

The owner, in the headset on 2026-12-24 (session 2, E119): "I think we need to tighten the detection threshold a
little bit. There's a lot of false detects. Also, I'd like to make the boxes move a little bit smoother. They seem
jittery right now. Could they flow from one position to the next?" The session's reports show what they saw: a box
stood where the last result had it until the next one came, 5 or 8 times a second, and at 8 a second the names came up
238 times in 100 seconds, most of them for one result or two.

``Glide`` follows the things the detector finds from result to result and says, for any moment, which boxes to draw and
where. It holds no clock, no thread and no picture: it is told times and boxes in panel pixels, and answers in the same.
``box_presenter`` draws what it says, between the results too. Its rules:

* **A thing is shown once the detector has been sure enough of its name, and never for one look alone.** Every sighting
  adds belief in the name it gives, more for a better score; belief fades within a fraction of a second. A thing
  recognized well is up at its second look, one recognized less well after a few more; a name found once and not again
  is never shown, and a sighting under the run's threshold brings nothing up.
* **It stays until it has been missed for a while.** A shown thing is kept by weaker sightings than it needed to come,
  and one that is not found for a moment is not taken away at once, but at the latest by the first result whose picture
  was taken more than ``HOLD_NS`` after the last it was found in.
* **One thing has one box and one name.** What is found where a thing already is, is that thing, whatever its name in
  this result; the name shown changes only when another, found more than once too, has clearly more belief. Of two boxes
  that cover nearly the same, and of more things than can be shown, those that are up already stay, unless one of them
  has for a while been found under the threshold only and another has not.
* **Small corrections are taken a little at a time, large ones nearly whole.** The detector's boxes shake by a few
  pixels though nothing moves; a thing that has moved is followed.
* **Everything goes with the picture.** How far the camera's picture moved since the result before (``PictureShift``)
  says how far the head turned: every box is moved by it, those the detector missed too, and goes on moving a little
  while the next result is awaited. A picture can be misread, so more than a small movement does not count when the
  boxes found contradict it.
* **Nothing jumps.** What a result changes is not drawn at once: a box glides to its new place, quickly where the head
  turned and more gently where only its own sides are corrected.
* **A box is as solid as its match is strong** (work-order item L39). The owner on 2026-12-24: "Can the opacity of the
  box indicate the strength of the match 100 percent opacity doesn't equal 100 per certainty". With ``fade``, the
  scores between which a box goes from faint to solid (``detection.sure_scores``), a box follows the score of the name
  it shows, evened out over some looks so that it does not flicker; a look that calls the thing something else speaks
  against that name. A new box comes on within a moment, and one whose thing is no longer found fades before it goes.
"""
from dataclasses import dataclass
import math

from .contract import MAX_PANEL_BOXES, PanelBox

__all__ = ("DOUBT", "HOLD_NS", "THINGS", "Glide", "PictureShift", "Shown", "fade_valid")

SECOND = 1e9  # Times are in nanoseconds of the host's monotonic clock.
THINGS = MAX_PANEL_BOXES  # The most things of one result that are followed: more than are drawn.

# Belief in a name, in sightings of a well recognized thing. A score ``DOUBT`` under the threshold adds nothing and one
# ``SURE`` over it (or 1, the best there is) adds one, the most a sighting can; a thing is shown when a name of its has
# ``SHOWN``, so never for one sighting, and until that name has less than ``GONE``. Another name can take its place from
# ``AGAIN`` on: it was found twice in about half a second.
DOUBT, SURE, SHOWN, AGAIN, GONE, MOST = 0.2, 0.2, 1.4, 1.2, 0.3, 2.0
# Belief falls to a third (1/e) of what it was in ``FADES``. Between two results it fades for ``APART`` at most, however far
# apart they are, so that a slow detector's things come up after as many sightings as those of one that keeps the pace.
FADES, APART = 0.25 * SECOND, 0.125 * SECOND
HOLD_NS = 500_000_000  # A thing not found for longer than this is gone, whatever was believed of it.
WELL_NS = 2 * HOLD_NS  # One not found at the threshold or above for longer than this gives its box to one that is.
CLEARLY = 2.5  # Another name must have this many times the belief of the one shown to take its place.

# Which sighting is which thing, by how much their boxes overlap (the part of both that is in both): one of a name the
# thing has had needs little, or to be this near (the distance of the middles, as a part of both boxes' diagonals);
# one of another name must cover nearly the same.
SAME_OVERLAP, SAME_NEAR, OTHER_OVERLAP = 0.15, 0.35, 0.55
# Two things that overlap by more than this get one box: when both have one already, and when one of them has not. In
# between nothing changes, or a box would come and go with every shake of the detector's.
TWINS, NEW_TWINS = 0.75, 0.55

# How much of a correction is taken: a side that is off by about what the detector shakes by (pixels, and a part of the
# box's size) is moved a little; one that is off by four and a half times as much and more, nearly all the way.
SHAKE_PX, SHAKE_PART = 1.5, 0.03
A_LITTLE, NEARLY_ALL = 0.3, 0.85

# How a correction is drawn: what is left of it falls to a third in this time, for what the whole picture did and for
# what one box did.
SETTLES_ALL, SETTLES_ONE = 0.03 * SECOND, 0.08 * SECOND
# While the next result is awaited the boxes go on with the picture at a part of its speed, for a while; a slow sway
# of the head is not followed so, or the boxes would sway with every error in it.
AHEAD, AHEAD_FOR, SWAY = 0.5, 0.22 * SECOND, 25 / SECOND
UNASKED_PX = 10.0  # A movement of the picture by less than this is taken without asking the boxes.
SEEN_PX = 1.0  # A picture is worth drawing again when a side of a box is this far from where it was drawn,
SEEN_LIGHT = 0.04  # or its light this much stronger or weaker.

# A box's light: how solid it is by its score, and how much of it is there while it comes and goes, both 0 to 1. Of a
# look's score so much is taken that what was before falls to a third in ``EVENS_OUT``; what a look changes is drawn as
# fast as ``SETTLES_LIGHT``. A new box begins with ``COMES_ON`` of its light. One not found again fades from
# ``FADES_FROM`` after the last picture it was found in, so not for one missed look at 7 looks a second or more, to
# ``GOES_AT`` at ``HOLD_NS``.
EVENS_OUT, SETTLES_LIGHT, FADES_FROM = 0.4 * SECOND, 0.1 * SECOND, 0.15 * SECOND
COMES_ON, GOES_AT = 0.4, 0.2


def overlap(a, b):
    """The part of two boxes together that is in both, 0 to 1."""
    wide, high = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if wide <= 0 or high <= 0:
        return 0.0
    both = wide * high
    return both / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - both)


def distance(a, b):
    """How far apart the middles of two boxes are, as a part of the two diagonals together."""
    return math.hypot(b[0] + b[2] - a[0] - a[2], b[1] + b[3] - a[1] - a[3]) / (
        math.hypot(a[2] - a[0], a[3] - a[1]) + math.hypot(b[2] - b[0], b[3] - b[1]))


def fade_valid(fade):
    """Whether ``fade`` is two scores, the one of a faint box and the higher one of a solid box."""
    return (isinstance(fade, (tuple, list)) and len(fade) == 2 and all(type(score) in (int, float) for score in fade) and
            0 <= fade[0] < fade[1] <= 1)


class Thing:
    """One thing followed from result to result."""
    __slots__ = ("boxed", "left", "light", "name", "names", "rect", "scores", "seen_ns", "stood", "sure_ns", "up_ns",
                 "was_light")

    def __init__(self, box, seen_ns):
        self.name, self.names = box.label, {}  # The name shown, and the belief in each name it was found under.
        self.scores = {box.label: box.confidence}  # The score of each of these names, evened out.
        self.light = self.was_light = (0.0, 0.0)  # Its box's light by the last result, and as drawn when that came.
        self.rect = [float(side) for side in box.box_xyxy]  # Where it was when the last result's picture was taken.
        self.left = [0.0] * 4  # How far from there it was still drawn when that result came.
        self.seen_ns = self.sure_ns = seen_ns  # When it was last found, and when at the threshold or above.
        self.up_ns = None  # Since which result its name is believed enough to be shown; None when it is not.
        self.boxed = False  # Whether it had one of the panel's boxes when the last result came.
        self.stood = None  # Where beside its box its name stood in the last picture: the presenter's note.

    @property
    def belief(self):
        """In the name shown."""
        return self.names.get(self.name, 0.0)


@dataclass(frozen=True)
class Shown:
    """What one picture shows: the boxes, the ``Thing`` behind each, when the one seen longest ago was seen, and each
    box's light: how solid it is by its score, and how much of it is there while it comes or goes, both 0 to 1."""
    boxes: tuple
    things: tuple
    seen_ns: int
    lights: tuple


class Glide:
    """Follows things from result to result; see the module's rules. ``threshold`` is the run's detection threshold, and
    ``fade`` the scores between which a box goes from faint to solid; without it every box is solid."""

    def __init__(self, config, threshold, fade=None):
        self.config, self.threshold, self.fade = config, threshold, fade
        self.clear()

    def clear(self):
        """Forget everything: nothing is shown until something is found again."""
        self.things = []
        self.taken_ns = self.told_ns = None  # When the last result's picture was taken, and when the result came.
        self.speed = self.left = (0.0, 0.0)  # Pixels a nanosecond, and what is left of the last turn to be drawn.
        self.drawn = None  # The names, the sides and the lights of the boxes last drawn.

    # -- a result ------------------------------------------------------------------------------------------------

    def result(self, boxes, taken_ns, now_ns, shift=None):
        """Take in one result: its ``PanelBox`` values, when its picture was taken and when it is told; and, if it is
        known, how far the picture moved since the last result's, in panel pixels. Returns the names now shown."""
        since = None if self.taken_ns is None else max(0, taken_ns - self.taken_ns)
        moved = shift if shift is not None and since is not None and self.agree(boxes, shift) else (0.0, 0.0)
        # Where everything is drawn at this moment is where it glides on from.
        going, settled = self.carried(now_ns), self.unsettled(now_ns, SETTLES_ONE)
        lights = {thing: self.lit(thing, now_ns) for thing in self.standing(now_ns).things}
        speed = (moved[0] / since, moved[1] / since) if since else (0.0, 0.0)
        self.speed = speed if math.hypot(*speed) >= SWAY else (0.0, 0.0)
        self.taken_ns, self.told_ns, self.left = taken_ns, now_ns, (0.0, 0.0)
        ahead = self.carried(now_ns)
        self.left = tuple(was - by - now for was, by, now in zip(going, moved, ahead))
        faded = math.exp(-min(since or 0, APART) / FADES)
        for thing in self.things:
            thing.rect = [side + moved[index % 2] for index, side in enumerate(thing.rect)]
            thing.left = [part * settled for part in thing.left]
            thing.names = {name: belief * faded for name, belief in thing.names.items()}
        for box, thing in self.matched(boxes):
            if thing is None:
                self.things.append(thing := Thing(box, taken_ns))
            else:
                self.correct(thing, box.box_xyxy)
                self.even_out(thing, box, taken_ns - thing.seen_ns)
            self.believe(thing, box, taken_ns)
        self.things = [thing for thing in self.things if taken_ns - thing.seen_ns <= HOLD_NS]
        for thing in self.things:
            if thing.belief < GONE:
                thing.up_ns = None
            thing.light = self.light(thing)
            thing.was_light = lights.get(thing, (thing.light[0], COMES_ON))
        self.drawn = None  # A new result is always drawn: it renews how long the picture may stand.
        shown = self.standing(now_ns)
        for thing in self.things:
            thing.boxed = thing in shown.things
        return tuple(dict.fromkeys(box.label for box in shown.boxes))

    def agree(self, boxes, shift):
        """Whether the boxes found lie on the things as well when all have moved by ``shift`` as when none has."""
        def covered(by):
            return sum(max((overlap([side + by[index % 2] for index, side in enumerate(thing.rect)], box.box_xyxy)
                            for thing in self.things if box.label in thing.names), default=0.0) for box in boxes)
        return math.hypot(*shift) < UNASKED_PX or covered(shift) >= covered((0.0, 0.0))

    def matched(self, boxes):
        """``(box, its thing or None)`` for every box: the nearest first, a name the thing has had before any other."""
        pairs = []
        for index, box in enumerate(boxes):
            for number, thing in enumerate(self.things):
                same = box.label in thing.names
                common, apart = overlap(thing.rect, box.box_xyxy), distance(thing.rect, box.box_xyxy)
                if (same and (common > SAME_OVERLAP or apart < SAME_NEAR)) or common > OTHER_OVERLAP:
                    pairs.append((same, common - apart, -index, -number))
        found, taken = {}, set()
        for _same, _near, index, number in sorted(pairs, reverse=True):
            if index not in found and number not in taken:
                found[index] = self.things[-number]
                taken.add(number)
        return [(box, found.get(-index)) for index, box in enumerate(boxes)]

    def believe(self, thing, box, seen_ns):
        """One more sighting of ``thing``, under the box's name, which may be the one to show from now on."""
        nothing, one = self.threshold - DOUBT, min(self.threshold + SURE, 1.0)
        much = min(1.0, max(0.0, (box.confidence - nothing) / (one - nothing)))
        belief = thing.names[box.label] = min(MOST, thing.names.get(box.label, 0.0) + much)
        thing.seen_ns = seen_ns
        if box.confidence < self.threshold:
            return  # Such a sighting keeps a name up, but brings none up.
        thing.sure_ns = seen_ns
        if thing.up_ns is None:
            if belief >= SHOWN:
                thing.name, thing.up_ns = box.label, seen_ns
        elif belief >= AGAIN and belief >= CLEARLY * thing.belief:
            thing.name = box.label

    def even_out(self, thing, box, since):
        """One more look's score for each name ``thing`` was found under, ``since`` after the last look that found it:
        none for the names it was not called this time."""
        much = 1 - math.exp(-max(0, since) / EVENS_OUT)
        for name in {*thing.scores, box.label}:
            before = thing.scores.get(name, 0.0)
            thing.scores[name] = before + much * ((box.confidence if name == box.label else 0.0) - before)

    def correct(self, thing, found):
        """Move ``thing``'s sides toward where they were found. What it is moved by, it is still drawn short of."""
        for low, high, end in ((0, 2, self.config.width_px), (1, 3, self.config.height_px)):
            off = [found[low] - thing.rect[low], found[high] - thing.rect[high]]
            # A side found on the panel's edge says only that the thing goes on beyond it.
            if found[low] <= 0 and thing.rect[low] <= 0:
                off[0] = 0.0
            if found[high] >= end and thing.rect[high] >= end:
                off[1] = 0.0
            shakes = max(map(abs, off)) / (SHAKE_PX + SHAKE_PART * (found[high] - found[low]))
            much = A_LITTLE + (NEARLY_ALL - A_LITTLE) * min(1.0, max(0.0, shakes / 3 - 0.5))
            for side, by in zip((low, high), off):
                thing.rect[side] += much * by
                thing.left[side] -= much * by

    # -- a moment ------------------------------------------------------------------------------------------------

    def unsettled(self, now_ns, settles):
        """The part of a correction still to be drawn at ``now_ns``."""
        return 0.0 if self.told_ns is None else math.exp(-max(0, now_ns - self.told_ns) / settles)

    def carried(self, now_ns):
        """How far everything is drawn at ``now_ns`` from where it was in the last result's picture."""
        if self.taken_ns is None:
            return 0.0, 0.0
        on, still = AHEAD * min(max(now_ns - self.taken_ns, 0), AHEAD_FOR), self.unsettled(now_ns, SETTLES_ALL)
        return tuple(speed * on + left * still for speed, left in zip(self.speed, self.left))

    def light(self, thing):
        """The light ``thing``'s box is to have (``Shown.lights``) by the score of its name and when it was last found."""
        faint, solid = self.fade or (0.0, 1.0)
        lost = max(0, self.taken_ns - thing.seen_ns - FADES_FROM) / (HOLD_NS - FADES_FROM)
        return min(1.0, max(0.0, (thing.scores[thing.name] - faint) / (solid - faint))), max(GOES_AT, 1 - lost)

    def lit(self, thing, now_ns):
        """The light it is drawn with at ``now_ns``."""
        if self.fade is None:
            return 1.0, 1.0
        still = self.unsettled(now_ns, SETTLES_LIGHT)
        return tuple(light + (was - light) * still for light, was in zip(thing.light, thing.was_light))

    def turn(self, thing):
        """Who gets a box before whom: what has one and is well found, then what is well found, then what has one."""
        well = self.taken_ns - thing.sure_ns <= WELL_NS
        return (0 if thing.boxed else 1) if well else (2 if thing.boxed else 3)

    def standing(self, now_ns):
        """Everything shown at ``now_ns``: whole boxes on the panel, the one that is up longest first."""
        width, height, least = self.config.width_px, self.config.height_px, self.config.min_box_px
        by, still, kept = self.carried(now_ns), self.unsettled(now_ns, SETTLES_ONE), {}
        up = sorted((thing for thing in self.things if thing.up_ns is not None), key=lambda thing: thing.up_ns)
        for thing in sorted(up, key=self.turn):
            x0, y0, x1, y1 = (side + by[index % 2] + thing.left[index] * still for index, side in enumerate(thing.rect))
            if (min(x1, width) - max(x0, 0) < min(least, x1 - x0) or
                    min(y1, height) - max(y0, 0) < min(least, y1 - y0)):
                continue  # Next to nothing of it is left on the panel.
            (x0, x1), (y0, y1) = whole(x0, x1, width), whole(y0, y1, height)
            if len(kept) < self.config.max_boxes and all(
                    overlap((x0, y0, x1, y1), rect) <= (TWINS if thing.boxed and other.boxed else NEW_TWINS)
                    for other, rect in kept.items()):
                kept[thing] = x0, y0, x1, y1
        up = tuple(thing for thing in up if thing in kept)
        return Shown(tuple(PanelBox(thing.name, thing.belief / MOST, kept[thing]) for thing in up), up,
                     min((thing.seen_ns for thing in up), default=now_ns), tuple(self.lit(thing, now_ns) for thing in up))

    def picture(self, now_ns):
        """What to draw at ``now_ns``, or None when it is what was last drawn as far as can be seen."""
        shown = self.standing(now_ns)
        drawn = [(box.label, box.box_xyxy, light) for box, light in zip(shown.boxes, shown.lights)]
        if self.drawn is not None and [name for name, *_rest in drawn] == [name for name, *_rest in self.drawn] and all(
                all(abs(new - old) <= SEEN_PX for new, old in zip(rect, was)) and
                all(abs(new - old) <= SEEN_LIGHT for new, old in zip(light, was_light))
                for (_name, rect, light), (_same, was, was_light) in zip(drawn, self.drawn)):
            return None
        self.drawn = drawn
        return shown


def whole(low, high, end):
    """An interval as whole pixels of the panel: halves up, inside it, and at least one wide."""
    low = min(max(math.floor(low + 0.5), 0), end - 1)
    return low, min(max(math.floor(high + 0.5), low + 1), end)


class PictureShift:
    """How far the camera's picture moved between two results, from the pictures alone (phase correlation).

    Of each picture only a grey copy of ``SIDE`` x ``SIDE`` is kept, in memory, until the next result's; what comes out
    is two numbers.
    """
    SIDE = 128
    SURE = 0.2  # How much of the picture must agree on one movement: the same picture gives about 1, another about 0.
    FAR = 0.35  # A movement by more than this part of the picture is not believed.

    def __init__(self):
        self.window = self.last = None

    @classmethod
    def small(cls, image):
        """The grey copy of ``image`` (BGR) that is compared."""
        import cv2
        import numpy as np

        grey = cv2.cvtColor(cv2.resize(image, (cls.SIDE, cls.SIDE), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        return grey.astype(np.float32)

    def since_last(self, small):
        """``(right, down)`` as parts of the picture's width and height, or None when it cannot be told. ``small`` is then
        what the next is compared with."""
        import cv2

        last, self.last = self.last, small
        if last is None:
            return None
        if self.window is None:
            self.window = cv2.createHanningWindow((self.SIDE, self.SIDE), cv2.CV_32F)
        (right, down), sure = cv2.phaseCorrelate(last, small, self.window)
        right, down = right / self.SIDE, down / self.SIDE
        # A blank picture has no movement to find: the comparisons are written so that "not a number" fails them.
        return (right, down) if sure >= self.SURE and abs(right) <= self.FAR and abs(down) <= self.FAR else None
