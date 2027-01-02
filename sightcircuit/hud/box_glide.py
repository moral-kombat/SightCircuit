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
  pixels though nothing moves; a thing that has moved is followed. And a box rests while its thing does: what stays
  within the detector's shaking, evened out over some looks, moves nothing. (The owner in session 4, 2026-12-25, E121:
  the boxes "do flicker and seem a little bit jittery"; the box of a still thing went to and fro by a pixel or two.)
* **Everything goes with the picture.** How far the camera's picture moved since the result before (``PictureShift``)
  says how far the head turned: every box is moved by it, those the detector missed too, and goes on moving, slower and
  slower, while the next result is awaited. A picture can be misread, so more than a small movement does not count when
  the boxes found contradict it.
* **Nothing jumps and nothing darts.** What a result changes is not drawn at once: a box glides to its new place, as a
  spring would draw it. It sets off gently, settles gently and takes its speed along from one result to the next;
  quickly where the head turned or the thing itself has clearly moved, and in more time where the detector only shakes.
  (The owner, after a first
  version that set off at full speed and was there at once: "The gliding was better but it could also be a little more
  pronounced". In a steady turn of the head its boxes all but stood still and then went at 2.6 times the turn's speed,
  eight times a second; now it is 0.7 to 1.2 times. They trail the turn by 30 ms more for it.)
* **A box is sure or unsure, and says so by its colour** (work-order item L40). The owner on 2026-12-24 asked for the
  strength of a match to be seen, first as the box's opacity (item L39), saw no difference in the headset, and then:
  "Maybe sure vs unsure can be a color instead of opacity?" With ``sure_scores``, the two scores that part them
  (``detection.sure_scores``), a box goes by the score of the name it shows, evened out over some looks; a look that
  calls the thing something else speaks against that name. Between the two scores it stays what it was, so that it
  seldom changes, and then one colour melts into the other. A new box comes on within a moment, and one whose thing is
  no longer found fades before it goes.
* **A box can say how strong its match is, as a number** (work-order item L48). The owner on 2027-01-01, after session 7
  (E124): "Maybe it'd be nice to see a number that showed how strong our recognition was." It is the same evened-out
  score, in per cent. The detector's score shakes from look to look, and a number that shook with it could not be read: a
  number stands until the score is ``FURTHER`` away from it, and then for ``STANDS_NS`` at least. The name and the colour
  never go with a number that was another's: when either changes, the number is the score of that moment.
"""
import collections
from dataclasses import dataclass
import math
import statistics

from .contract import MAX_PANEL_BOXES, PanelBox

__all__ = ("DOUBT", "HOLD_NS", "SOFT", "THINGS", "Glide", "PictureShift", "Shown", "sure_scores_valid")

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
# A box rests while its thing does: as long as no side is off, evened out over some looks, by more than this part of what
# the detector shakes by, nothing is corrected. ``EVENS_IN`` is how much of a look's correction goes into that evening out.
RESTS, EVENS_IN = 0.5, 0.3

# How a correction is drawn (``sprung``): half of it is done after 1.7 of these times, nine tenths after 3.9. The first is
# for what the whole picture did and for a thing that has clearly moved (nearly all of its correction is taken), the
# second for a little shake; what lies between takes a time between. With longer ones the boxes glide more and trail
# more: a run can ask for so many times theirs, from the first number of ``SOFT`` to the second.
SETTLES, SETTLES_SHAKE, SOFT = 0.05 * SECOND, 0.11 * SECOND, (0.25, 4.0)
# While the next result is awaited the boxes go on with the picture as fast as it last went, and slower and slower: a
# third of that speed is left after ``COASTS``. A slow sway of the head is not followed so, or the boxes would sway with
# every error in it.
COASTS, SWAY = 0.17 * SECOND, 25 / SECOND
RESTED_PX = 0.5  # With less than this of its way left a box is as good as there.
UNASKED_PX = 10.0  # A movement of the picture by less than this is taken without asking the boxes.
# A picture is worth drawing again when a side of a box is further than this from where it was drawn, or its light this much
# stronger or weaker; and, whatever has changed, with the first result that comes so long after the camera picture in which
# a thing in it was last seen, because a second after that it is taken down. Every picture costs: with copies the display
# driver reported an error about once in 4,150 of them (E124). So fewer are drawn than when any two pixels, and every
# result, were worth one (half as many at rest, two in three when looking around); at any moment a box is then 1 pixel
# further from where it is to be.
SEEN_PX, SEEN_LIGHT, RENEWS_NS = 2.0, 0.12, 400_000_000

# Of a look's score so much is taken that what was before falls to a third in ``EVENS_OUT``: a box changes its colour
# about twice a minute so, and four times a minute with half of it.
EVENS_OUT = 0.8 * SECOND
# A box's light: its colour, from 0 for an unsure box to 1 for a sure one, and how much of it is there while it comes and
# goes, 0 to 1. What a look changes is drawn as fast as ``SETTLES_LIGHT``: a third is left of it then, a twentieth after
# three times that. A new box begins with ``COMES_ON`` of it, in its own colour. One not found again fades from
# ``FADES_FROM`` after the last picture it was found in to ``GOES_AT`` at ``HOLD_NS``: not for two missed looks in a row
# at 8 looks a second, or for one at 4. (From 0.15 s on, a box dimmed at the second missed look and lit up again at the
# next, up to 26 times a minute in a made-up room. The owner in session 7, E124: "There was a little bit of flickering
# of the labels".)
SETTLES_LIGHT, FADES_FROM = 0.1 * SECOND, 0.25 * SECOND
COMES_ON, GOES_AT = 0.4, 0.2
# The number a box shows, in per cent: a new one when the score is so many of them away from it, and not sooner than so
# long after the last. A box changes its number every two to three seconds so (twice as often with 4 and half a second),
# and when a match gets much weaker the number has followed after one to two. One that is ``FAR`` off is corrected after
# ``FAR_NS``: so the number of a thing that has just got another name, low at first (the looks before it said something
# else), climbs while the looks go on. Never 100: no score is a certainty.
FURTHER, STANDS_NS, FAR, FAR_NS, MOST_PERCENT = 7, 1_000_000_000, 20, 350_000_000, 99


def sprung(left, goes, after, settles):
    """``(left, goes)``: what is left of a way and its speed, ``after`` so long, for a spring that settles without swinging."""
    pull, part = goes + left / settles, math.exp(-after / settles)
    return (left + pull * after) * part, (goes - pull * after / settles) * part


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


def sure_scores_valid(scores):
    """Whether these are two scores: the one under which a box is unsure, and the higher one from which it is sure."""
    return (isinstance(scores, (tuple, list)) and len(scores) == 2 and
            all(type(score) in (int, float) for score in scores) and 0 <= scores[0] < scores[1] <= 1)


class Thing:
    """One thing followed from result to result."""
    __slots__ = ("adrift", "boxed", "goes", "left", "light", "name", "names", "off", "rect", "scores", "seen_ns", "settles", "size", "stood",
                 "strength", "strength_ns", "strength_of", "sure", "sure_ns", "up_ns", "was_light")

    def __init__(self, box, seen_ns):
        self.name, self.names = box.label, {}  # The name shown, and the belief in each name it was found under.
        self.scores = {box.label: box.confidence}  # The score of each of these names, evened out.
        self.sure = None  # The name its box is sure of, or None.
        self.light = self.was_light = (0.0, 0.0)  # Its box's light by the last result, and as drawn when that came.
        self.rect = [float(side) for side in box.box_xyxy]  # Where it was when the last result's picture was taken.
        self.left, self.goes = [0.0] * 4, [0.0] * 4  # How far from there it was still drawn when that came, and its speed.
        self.settles = SETTLES_SHAKE  # In what time it gets there.
        self.off = [0.0] * 4  # How far each side was found from there of late, evened out.
        self.seen_ns = self.sure_ns = seen_ns  # When it was last found, and when at the threshold or above.
        self.up_ns = None  # Since which result its name is believed enough to be shown; None when it is not.
        self.boxed = False  # Whether it had one of the panel's boxes when the last result came.
        self.adrift = False  # Whether the head has turned by nobody knows how much since it was last found (``in_room``).
        # Where beside its box its name stood in the last picture, and how large the box counted: the presenter's notes.
        self.stood = self.size = None
        self.strength = self.strength_of = None  # The number it shows, and the name and the colour that is the number of.
        self.strength_ns = seen_ns  # Since which result's picture it shows that number.

    @property
    def belief(self):
        """In the name shown."""
        return self.names.get(self.name, 0.0)


@dataclass(frozen=True)
class Shown:
    """What one picture shows: the boxes, the ``Thing`` behind each, when the one seen longest ago was seen, each box's
    light (its colour, from 0 for an unsure box to 1 for a sure one, and how much of it is there, 0 to 1), how strong
    each match is, in per cent (none where that is not asked for), where each box is exactly, cut to the panel, and whether
    it is there for good, and not on its way."""
    boxes: tuple
    things: tuple
    seen_ns: int
    lights: tuple
    strengths: tuple
    sides: tuple = ()
    rests: tuple = ()
    waiting: tuple = ()  # And, where a box has a panel of its own, the things whose boxes stay up though ``adrift``.


class Glide:
    """Follows things from result to result; see the module's rules. ``threshold`` is the run's detection threshold,
    ``sure_scores`` the two that part sure boxes from unsure ones (without them every box is sure, and there at once),
    ``soft`` how many times longer than the program's own times the boxes take to settle (``SOFT``), and ``strength``
    whether the boxes say how strong their matches are."""

    def __init__(self, config, threshold, sure_scores=None, soft=1.0, strength=False):
        self.config, self.threshold, self.sure_scores, self.soft = config, threshold, sure_scores, soft
        self.strength, self.room, self.apart = strength, False, False  # ``in_room`` says what these two are.
        self.turned = 0  # How often a box that was up went from sure to unsure or back.
        self.clear()

    def in_room(self, apart=False):
        """From now on the panel stands in the room, where the headset was when the picture of the last result was taken
        (item L50). The head's turns are then the runtime's affair: no box goes on with the picture, and a picture that is
        up is still right after one, as far as the camera's picture says how far everything has moved. When that cannot be
        read, the things that were found again say it. When there is none, the others are ``adrift``: where they are on the
        new panel nobody knows. So they have no box until they are found again; and what is up stays, for it stands where it
        belongs, until something new is to be shown or the last of them is given up. ``apart``: each box has a panel of its own.
        Then those that are ``adrift`` stay up beside what is new, and fade as every other (``waiting``)."""
        self.room, self.apart = True, apart

    def clear(self):
        """Forget everything: nothing is shown until something is found again."""
        self.things = []
        self.taken_ns = self.told_ns = None  # When the last result's picture was taken, and when the result came.
        self.speed = (0.0, 0.0)  # The picture's, in pixels a nanosecond.
        self.left = self.goes = (0.0, 0.0)  # What was left of the last turn to be drawn when that result came, and its speed.
        # The names and numbers, the sides and the lights of the boxes last drawn; and when the one seen longest ago was seen.
        self.drawn = self.drawn_seen_ns = None

    # -- a result ------------------------------------------------------------------------------------------------

    def result(self, boxes, taken_ns, now_ns, shift=None):
        """Take in one result: its ``PanelBox`` values, when its picture was taken and when it is told; and, if it is
        known, how far the picture moved since the last result's, in panel pixels. Returns the names now shown."""
        since = None if self.taken_ns is None else max(0, taken_ns - self.taken_ns)
        known = shift is not None and since is not None and self.agree(boxes, shift)
        moved, adrift = shift if known else (0.0, 0.0), False
        if self.room and since is not None and not known:
            told = self.told_by(boxes)
            known, adrift, moved = told is not None, told is None, told or (0.0, 0.0)
        # Where everything is drawn at this moment is where it glides on from, and as fast as it goes now.
        (going, heading), after = self.carried(now_ns), self.after(now_ns)
        lights = {thing: self.lit(thing, now_ns) for thing in self.standing(now_ns).things}
        if self.apart:
            lights.update(self.waiting(now_ns))
        speed = (moved[0] / since, moved[1] / since) if since else (0.0, 0.0)
        self.speed = speed if math.hypot(*speed) >= SWAY else (0.0, 0.0)
        self.taken_ns, self.told_ns, self.left, self.goes = taken_ns, now_ns, (0.0, 0.0), (0.0, 0.0)
        if self.room:
            if self.drawn is not None:  # What is up is seen where the head's turn has put it, if that is known.
                self.drawn = (self.drawn[0], [(tuple(side + moved[index % 2] for index, side in enumerate(rect)), light)
                                              for rect, light in self.drawn[1]]) if known else None
        else:
            ahead, sets_off = self.carried(now_ns)
            self.left = tuple(was - by - now for was, by, now in zip(going, moved, ahead))
            self.goes = tuple(was - now for was, now in zip(heading, sets_off))
        faded = math.exp(-min(since or 0, APART) / FADES)
        for thing in self.things:
            thing.rect = [side + moved[index % 2] for index, side in enumerate(thing.rect)]
            thing.left, thing.goes = map(list, zip(*(sprung(left, goes, after, thing.settles * self.soft)
                                                     for left, goes in zip(thing.left, thing.goes))))
            thing.names = {name: belief * faded for name, belief in thing.names.items()}
        for box, thing in self.matched(boxes, named=adrift):
            if thing is None:
                self.things.append(thing := Thing(box, taken_ns))
            else:
                if thing.adrift:  # It stands at once where it was found: where it came from cannot be said.
                    thing.rect, thing.adrift = [float(side) for side in box.box_xyxy], False
                    thing.left, thing.goes, thing.off = [0.0] * 4, [0.0] * 4, [0.0] * 4
                else:
                    self.correct(thing, box.box_xyxy)
                self.even_out(thing, box, taken_ns - thing.seen_ns)
            self.believe(thing, box, taken_ns)
        self.things = [thing for thing in self.things if taken_ns - thing.seen_ns <= HOLD_NS]
        for thing in self.things:
            thing.adrift = thing.adrift or (adrift and thing.seen_ns < taken_ns)
            if thing.belief < GONE:
                thing.up_ns = None
            self.judge(thing, thing in lights)
            self.weigh(thing)
            thing.light = self.light(thing)
            thing.was_light = lights.get(thing) or self.taken_over(thing, lights) or (thing.light[0], COMES_ON)
        if self.drawn is not None and now_ns - self.drawn_seen_ns >= RENEWS_NS:
            self.drawn = None  # This result is drawn whatever it changes: it renews how long the picture may stand.
        shown = self.standing(now_ns)
        for thing in self.things:
            thing.boxed = thing in shown.things
        # What waits is up too: on one panel until there is something to draw, and each on its own panel in any case.
        waiting = self.waiting(now_ns) if self.apart or not shown.boxes else ()
        return tuple(dict.fromkeys((*(box.label for box in shown.boxes), *(thing.name for thing, _light in waiting))))

    def taken_over(self, thing, lights):
        """The light of the box that ``thing`` takes over: one that waits, with its name (``BoxPanels.found_again``). Else None."""
        return next((light for other, light in lights.items() if other.adrift and other.name == thing.name), None)

    def agree(self, boxes, shift):
        """Whether the boxes found lie on the things as well when all have moved by ``shift`` as when none has."""
        def covered(by):
            return sum(max((overlap([side + by[index % 2] for index, side in enumerate(thing.rect)], box.box_xyxy)
                            for thing in self.things if box.label in thing.names and not thing.adrift), default=0.0) for box in boxes)
        return math.hypot(*shift) < UNASKED_PX or covered(shift) >= covered((0.0, 0.0))

    def told_by(self, boxes):
        """How far the things that were found again have moved on the panel since the last result, right and down: the median.
        None when none was. A side on the panel's edge says nothing."""
        found, ways = [(box.box_xyxy, thing.rect) for box, thing in self.matched(boxes, named=True) if thing and not thing.adrift], []
        for side, end in ((0, self.config.width_px), (1, self.config.height_px)):
            gone = [[now[at] - was[at] for at in (side, side + 2) if 0 < now[at] < end and 0 < was[at] < end] for now, was in found]
            ways.append([statistics.mean(one) for one in gone if one])
        return tuple(statistics.median(way) if way else 0.0 for way in ways) if any(ways) else None

    def matched(self, boxes, named=False):
        """``(box, its thing or None)`` for every box: the nearest first, a name the thing has had before any other. With
        ``named``, and for a thing ``adrift``, no other name will do."""
        pairs = []
        for index, box in enumerate(boxes):
            for number, thing in enumerate(self.things):
                same = box.label in thing.names
                common, apart = overlap(thing.rect, box.box_xyxy), distance(thing.rect, box.box_xyxy)
                if (same and (common > SAME_OVERLAP or apart < SAME_NEAR)) or (
                        common > OTHER_OVERLAP and not named and not thing.adrift):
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
        moved, rests, corrections = 0.0, True, []  # Whether it has, and it is not the detector that shakes: 0 to 1.
        for low, high, end in ((0, 2, self.config.width_px), (1, 3, self.config.height_px)):
            off = [found[low] - thing.rect[low], found[high] - thing.rect[high]]
            # A side found on the panel's edge says only that the thing goes on beyond it.
            if found[low] <= 0 and thing.rect[low] <= 0:
                off[0] = 0.0
            if found[high] >= end and thing.rect[high] >= end:
                off[1] = 0.0
            shake = SHAKE_PX + SHAKE_PART * (found[high] - found[low])
            shakes = max(map(abs, off)) / shake
            clearly = min(1.0, max(0.0, shakes / 3 - 0.5))
            much, moved = A_LITTLE + (NEARLY_ALL - A_LITTLE) * clearly, max(moved, clearly)
            for side, by in zip((low, high), off):
                thing.off[side] += EVENS_IN * (by - thing.off[side])
                rests = rests and not clearly and abs(thing.off[side]) <= RESTS * shake
                corrections.append((side, much * by))
        if rests:
            return  # What is left of its way it still goes.
        for side, by in corrections:
            thing.rect[side] += by
            thing.left[side] -= by
            thing.off[side] -= by
        thing.settles = SETTLES_SHAKE + (SETTLES - SETTLES_SHAKE) * moved

    # -- a moment ------------------------------------------------------------------------------------------------

    def after(self, now_ns):
        """How long after the last result ``now_ns`` is."""
        return 0 if self.told_ns is None else max(0, now_ns - self.told_ns)

    def carried(self, now_ns):
        """How far everything is drawn at ``now_ns`` from where it was in the last result's picture, and how fast it goes:
        two pairs, right and down."""
        if self.taken_ns is None or self.room:
            return (0.0, 0.0), (0.0, 0.0)
        slower = math.exp(-max(0, now_ns - self.taken_ns) / COASTS)
        after, settles = self.after(now_ns), SETTLES * self.soft
        parts = [sprung(left, goes, after, settles) for left, goes in zip(self.left, self.goes)]
        return (tuple(speed * COASTS * (1 - slower) + left for speed, (left, _goes) in zip(self.speed, parts)),
                tuple(speed * slower + goes for speed, (_left, goes) in zip(self.speed, parts)))

    def sides(self, thing, now_ns):
        """Where ``thing``'s box is drawn at ``now_ns``, exactly, on the panel or beside it."""
        (by, _goes), after = self.carried(now_ns), self.after(now_ns)
        return [side + by[index % 2] + sprung(left, goes, after, thing.settles * self.soft)[0]
                for index, (side, left, goes) in enumerate(zip(thing.rect, thing.left, thing.goes))]

    def judge(self, thing, stood):
        """Say whether ``thing``'s box is sure of the name shown, by that name's score. ``stood``: it was drawn until now."""
        was = thing.sure
        if self.sure_scores is None or thing.up_ns is None:
            thing.sure = None  # A box that comes up again begins anew.
            return
        unsure, sure = self.sure_scores
        thing.sure = thing.name if thing.scores[thing.name] >= (unsure if was == thing.name else sure) else None
        self.turned += stood and (was is None) != (thing.sure is None)

    def weigh(self, thing):
        """Say how strong ``thing``'s match is: the score of the name shown, or the number it shows while that is near."""
        now, of = min(MOST_PERCENT, round(100 * thing.scores[thing.name])), (thing.name, thing.sure is None)
        off = abs(now - (thing.strength or 0))
        stands = STANDS_NS if off < FAR else FAR_NS
        if of != thing.strength_of or (off >= FURTHER and self.taken_ns - thing.strength_ns >= stands):
            thing.strength, thing.strength_of, thing.strength_ns = now, of, self.taken_ns

    def light(self, thing):
        """The light ``thing``'s box is to have (``Shown.lights``), by whether it is sure and by when it was last found."""
        lost = max(0, self.taken_ns - thing.seen_ns - FADES_FROM) / (HOLD_NS - FADES_FROM)
        return float(thing.sure is not None), max(GOES_AT, 1 - lost)

    def lit(self, thing, now_ns):
        """The light it is drawn with at ``now_ns``."""
        if self.sure_scores is None:
            return 1.0, 1.0
        still = math.exp(-self.after(now_ns) / SETTLES_LIGHT)
        return tuple(light + (was - light) * still for light, was in zip(thing.light, thing.was_light))

    def turn(self, thing):
        """Who gets a box before whom: what has one and is well found, then what is well found, then what has one."""
        well = self.taken_ns - thing.sure_ns <= WELL_NS
        return (0 if thing.boxed else 1) if well else (2 if thing.boxed else 3)

    def standing(self, now_ns):
        """Everything shown at ``now_ns``: whole boxes on the panel, the one that is up longest first."""
        width, height, least = self.config.width_px, self.config.height_px, self.config.min_box_px
        up = sorted((thing for thing in self.things if thing.up_ns is not None and not thing.adrift), key=lambda thing: thing.up_ns)
        kept, exact = {}, {}
        for thing in sorted(up, key=self.turn):
            x0, y0, x1, y1 = self.sides(thing, now_ns)
            if (min(x1, width) - max(x0, 0) < min(least, x1 - x0) or
                    min(y1, height) - max(y0, 0) < min(least, y1 - y0)):
                continue  # Next to nothing of it is left on the panel.
            exact[thing] = max(x0, 0.0), max(y0, 0.0), min(x1, float(width)), min(y1, float(height))
            (x0, x1), (y0, y1) = whole(x0, x1, width), whole(y0, y1, height)
            if len(kept) < self.config.max_boxes and all(
                    overlap((x0, y0, x1, y1), rect) <= (TWINS if thing.boxed and other.boxed else NEW_TWINS)
                    for other, rect in kept.items()):
                kept[thing] = x0, y0, x1, y1
        up, after = tuple(thing for thing in up if thing in kept), self.after(now_ns)
        rests = tuple(all(abs(sprung(left, goes, after, thing.settles * self.soft)[0]) < RESTED_PX for left, goes in zip(thing.left, thing.goes))
                      for thing in up)
        return Shown(tuple(PanelBox(thing.name, thing.belief / MOST, kept[thing]) for thing in up), up,
                     min((thing.seen_ns for thing in up), default=now_ns), tuple(self.lit(thing, now_ns) for thing in up),
                     tuple(thing.strength for thing in up) if self.strength else (), tuple(exact[thing] for thing in up), rests)

    def waiting(self, now_ns):
        """The things that were up and are ``adrift``, each with its light at ``now_ns``: where a box has a panel of its own
        (``box_panels``), it stays there until its thing is found again or given up."""
        return [(thing, self.lit(thing, now_ns)) for thing in self.things if thing.adrift and thing.up_ns is not None]

    def picture(self, now_ns):
        """What to draw at ``now_ns``, or None when it is what was last drawn as far as can be seen."""
        shown = self.standing(now_ns)
        if not shown.boxes and any(thing.adrift and thing.up_ns is not None for thing in self.things):
            return None  # What is up still stands where it belongs in the room.
        written = tuple(box.label for box in shown.boxes), shown.strengths
        drawn = written, [(box.box_xyxy, light) for box, light in zip(shown.boxes, shown.lights)]
        if self.drawn is not None and written == self.drawn[0] and all(
                all(abs(new - old) <= SEEN_PX for new, old in zip(rect, was)) and
                all(abs(new - old) <= SEEN_LIGHT for new, old in zip(light, was_light))
                for (rect, light), (was, was_light) in zip(drawn[1], self.drawn[1])):
            return None
        self.drawn, self.drawn_seen_ns = drawn, shown.seen_ns
        return shown

    def not_sent(self):
        """The picture last asked for did not get to the headset: the next is drawn whatever it changes."""
        self.drawn = None


def whole(low, high, end):
    """An interval as whole pixels of the panel: halves up, inside it, and at least one wide."""
    low = min(max(math.floor(low + 0.5), 0), end - 1)
    return low, min(max(math.floor(high + 0.5), low + 1), end)


class PictureShift:
    """How far the camera's picture moved between two results, from the pictures alone (phase correlation).

    Of each picture only a grey copy of ``SIDE`` x ``SIDE`` is kept, in memory, until the next result's; what comes out
    is two numbers. And it counts the pictures that came ``again``: whose grey copy is, to the last bit, one of the
    ``KEPT`` before it, of which only a number each is kept. A camera's pictures always differ a little, so a picture that
    comes again is an old one. (With three ways of handing the boxes to SteamVR old boxes stood still in the headset,
    sessions 5 to 7, and no report could say whether it was the camera's pictures that stood still: item L48.)
    """
    SIDE, KEPT = 128, 64
    SURE = 0.2  # How much of the picture must agree on one movement: the same picture gives about 1, another about 0.
    FAR = 0.35  # A movement by more than this part of the picture is not believed.

    def __init__(self):
        self.window = self.last = None
        self.kept = collections.deque(maxlen=self.KEPT)
        self.again = self.most_again = self.in_a_row = 0  # So many pictures; the most of them in a row; and now.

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

        known = hash(small.tobytes())
        self.in_a_row = self.in_a_row + 1 if known in self.kept else 0
        self.again, self.most_again = self.again + (self.in_a_row > 0), max(self.most_again, self.in_a_row)
        self.kept.append(known)
        last, self.last = self.last, small
        if last is None:
            return None
        if self.window is None:
            self.window = cv2.createHanningWindow((self.SIDE, self.SIDE), cv2.CV_32F)
        # It works in the arrays it is given: ``last`` is done with, but ``small`` is what the next is compared with. (Until
        # item L42 it was handed over itself, and a picture that stood still was read as creeping, always the same way.)
        (right, down), sure = cv2.phaseCorrelate(last, small.copy(), self.window)
        right, down = right / self.SIDE, down / self.SIDE
        # A blank picture has no movement to find: the comparisons are written so that "not a number" fails them.
        return (right, down) if sure >= self.SURE and abs(right) <= self.FAR and abs(down) <= self.FAR else None
