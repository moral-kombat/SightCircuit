"""How well the app's boxes sit on the things, measured in SteamVR's own picture (work-order item L38).

The owner on 2026-12-24, about the video stream that was given up as the app's input because it shows the whole
display: "Can't we use that display now to troubleshoot and assess how well the boxes are drawn as a
troubleshooting and diagnostic tool?" What made it useless as an input is what is needed here: the room and our boxes
in one picture, at the same moment, as the wearer sees them. ``BoxCheck`` looks at such pictures, one at a time, and
keeps numbers only:

* **Our boxes are found by their light** (``boxes_in``): thin straight lines in the window's cyan, or magenta where one
  box runs through another (``box_neon``), that meet as a box's sides do: two corners whole, two cut off. A box that
  lacks a side is not taken for one. The picture may be turned a little against the panel; it is looked at level.
* **Then they are painted out** (``without_boxes``), and the recognizer looks for the things in what is left. That is
  essential: with our lines in the picture it takes a line for the thing's edge, and in a trial with 240 photographs of
  rooms it reported half of how far a box was off. The names stay in: they made no difference there.
* **A box and a thing are compared** when they are of about the same size and near each other (``matched``). Names play
  no part.
* **What is wrong with the boxes is worked out from all comparisons together** (``fitted``): how far they are off
  straight ahead, how much too far out or in they are toward the edges, and how long they trail when the head turns.

Two things to keep in mind. The recognizer's own boxes shake by a few percent of a thing's size, so one comparison says
little and a hundred say a lot. And the picture is one eye's: the panel is nearer than most things, so sideways each eye
sees a box beside its thing by up to 2.4 degrees, the other eye by as much on the other side, however well it is placed.

Nothing here opens a device, shows or saves anything; ``commands/box_check`` reads the pictures.
"""
from collections import namedtuple
import hashlib
import math

from .box_neon import CUT as CUT_OFF, CYAN as LINE
from .contract import BOX_PANEL_CONFIG

__all__ = ("HIGH", "WIDE", "BoxCheck", "Boxes", "Compared", "SeenBox", "Travel", "boxes_in", "fitted", "levelled",
           "matched", "without_boxes")

# Every picture is looked at in this size, half of SteamVR's 1920 x 1080. It covers about 83 x 53 degrees: a tile of
# known size and place in it was 0.86 to 0.885 of its size there (E89, E90), which makes this the focal length.
WIDE, HIGH = 960, 540
FOCAL = 0.565 * WIDE
DEGREE = FOCAL * math.pi / 180  # Picture pixels per degree, near the middle.
PANEL = FOCAL * BOX_PANEL_CONFIG.panel_width_m / BOX_PANEL_CONFIG.distance_m  # The panel's width in the picture,
PIXEL = PANEL / BOX_PANEL_CONFIG.width_px  # and one of its pixels.

# How strong our cyan is: how much bluer and greener than red, 0 to 255. As drawn it is ``FULL``; the stream may show it
# darker or paler. A line has at least this part of that, and where it is magenta it is as much bluer and redder than
# green as the second number says.
FULL, FAINTEST = min(LINE.line[1:]) - LINE.line[0], 30
CYAN, MAGENTA = 0.48, 0.35
THICK = 7  # A line is thinner than this, and what is not is something in the room.
PIECE, LONGER = 13, 30  # The shortest pieces of line looked for: all cyan, and with magenta in them.
LEAST = 16  # The smallest side of a box that is looked for.
MOST_TILT = 12.0  # Degrees.
CORNER = 13  # How much of both lines must be there at a whole corner.
MOST_LINES, MOST_CORNERS = 60, 60  # Of lines each way, and of corners of either kind, no more are looked at.
GUESS_AFTER = 5  # So many pictures without a box of ours at full strength, and another strength is tried.
MOST_BOXES = 8  # The app shows five; its own window, if the wearer has it in view, has such lines too.
BEYOND = 200.0  # Where a side is put that lies above or below the picture.
WHOLE, SIDE = 0.88, 0.7  # How much of a box's lines must be there: on average, and of each side.
# From a box's edge to the middle of its line.
INSET = (BOX_PANEL_CONFIG.casing_px + BOX_PANEL_CONFIG.outline_px / 2) * PIXEL

CUT = 14  # A thing that comes this near the picture's upper or lower edge may go on beyond it.
SURE = 0.45  # The recognizer's score from which a thing is compared with a box,
CLEAR = 0.65  # and from which it should have one.
LIKE = 0.6  # How different in size a box and its thing may be: the logarithms of both ratios together.
# Where the search for what is wrong begins: how far off the boxes could be, right and down, and how late; and how many
# pictures are asked for it.
SHIFTS, DELAYS_S, ASKED = tuple(way * DEGREE for way in (-6, -3, 0, 3, 6)), (0.0, 0.1, 0.2, 0.3, 0.4, 0.5), 80
BEGINS = 5  # From so many places it is taken to its end.
# What is known of the delay before looking: about this, give or take; and the longest that is believed.
LATE_SAYS, MOST_LATE = (0.15, 0.3), 0.6
NEAR = 1.2 * DEGREE  # A box this near to where it should be is explained.
AS_WELL = 0.6  # Another answer that explains this part of the boxes the best one does could be the right one as well.
ITSELF, WANDERS = -1, 4.5 * DEGREE  # The number of what moves by itself: by more than this through the room,
WENT = 2 * DEGREE  # or not in the picture while the room went by this far.
LOOKED_AT = 12  # A thing with fewer values than that is not counted as one.
MOST_THINGS, FITTED = 40, 300  # Of things told apart, and of pictures asked in the end, no more.
LEAST_VALUES, LEAST_THINGS = 30, 3  # Fewer say nothing: of values in all, and of different things for where boxes sit.
TOGETHER_S = 2.0  # Looks this close in time say one thing about a thing, not many.
LISTED = 1200  # The most comparisons a report lists.
SIZE_SAYS = 0.04  # How exactly the boxes' size tells how much they are spread.
# A number is said to be known when its error is no more than this. (The boxes' size alone tells a spread to 4 %.)
KNOWN = {"sideways_deg": 0.6, "updown_deg": 0.6, "spread_sideways_percent": 3.5, "spread_updown_percent": 3.5,
         "behind_ms": 60}
STILL, TURNING = 4 * DEGREE, 12 * DEGREE  # Pixels a second: slower is a still head, faster a turning one.
FOLLOWED = (480, 270)  # The size of picture in which the room's points are followed.
LEAST_POINTS, APART_S = 12, 0.6  # Fewer say nothing; and pictures further apart in time are not compared.

# A box's edges in the level picture, and how much of its left, top, right and bottom side is there as line, 0 to 1;
# None for a side outside the picture.
SeenBox = namedtuple("SeenBox", "x0 y0 x1 y1 sides")
# What ``boxes_in`` finds: the boxes, how far the picture is turned (degrees), the matrix (2 x 3) that turns it level,
# and how strong a cyan was looked for.
Boxes = namedtuple("Boxes", "boxes tilt turn strength")
# One box beside its thing, both in the level picture; ``speed`` is the room's in the picture, or None.
Compared = namedtuple("Compared", "at_s box thing label score speed")
SHAPE = WIDE / HIGH


# ---- our boxes ------------------------------------------------------------------------------------------------------

def thin(mask):
    """``mask`` without what is as thick as ``THICK`` both ways."""
    import cv2
    import numpy as np

    thick = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((THICK, THICK), np.uint8))
    return mask & (1 - cv2.dilate(thick, np.ones((3, 3), np.uint8)))


def tilt_of(mask):
    """How far the lines of ``mask`` are turned (degrees): the turn that gathers them in the fewest rows and columns."""
    import numpy as np

    down, across = np.nonzero(mask)
    if len(down) < 60:
        return 0.0
    if len(down) > 6000:
        pick = np.linspace(0, len(down) - 1, 6000).astype(int)
        down, across = down[pick], across[pick]
    # Somewhere within their pixels: as they are, all in whole rows, they would seem best gathered unturned.
    down, across = np.random.default_rng(0).uniform(-0.5, 0.5, (2, len(down))) + (down - HIGH / 2, across - WIDE / 2)

    def gathered(degrees):
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        ways = across * c + down * s, down * c - across * s
        counts = [np.bincount((2 * way + WIDE * 1.5).astype(int)).astype(float) for way in ways]  # Half a pixel wide.
        return sum(float((count * count).sum()) for count in counts)
    best, reach = 0.0, MOST_TILT
    for step in (1.0, 0.25, 0.0625):
        turns = np.arange(best - reach, best + reach + step / 2, step)
        best, reach = float(turns[int(np.argmax([gathered(turn) for turn in turns]))]), step
    return best


def pieces(mask, lying, least):
    """The straight pieces of line of ``least`` pixels and more: ``(where it lies, from, to)``."""
    import cv2
    import numpy as np

    def along(length):
        return np.ones((1, length) if lying else (length, 1), np.uint8)
    lines = cv2.morphologyEx(cv2.morphologyEx(mask, cv2.MORPH_CLOSE, along(5)), cv2.MORPH_OPEN, along(least))
    _count, _labels, stats, middles = cv2.connectedComponentsWithStats(lines, connectivity=8)
    return [(float(y), float(left), float(left + wide)) if lying else (float(x), float(top), float(top + high))
            for (left, top, wide, high, _area), (x, y) in zip(stats[1:], middles[1:])
            if (high if lying else wide) <= THICK]


def joined(found):
    """Pieces that lie in one line, put together: ``[(where, [(from, to), ...]), ...]``, the ``MOST_LINES`` longest."""
    lines = []
    for at, start, end in sorted(found):
        if lines and at - lines[-1][0] <= 2.5:
            before, spans = lines[-1]
            length = sum(b - a for a, b in spans)
            lines[-1] = (before * length + at * (end - start)) / (length + end - start), [*spans, (start, end)]
        else:
            lines.append((at, [(start, end)]))
    return sorted(lines, key=lambda line: sum(a - b for a, b in line[1]))[:MOST_LINES]


def cyan_in(picture):
    """How much bluer and greener than red each pixel is."""
    import cv2

    blue, green, red = cv2.split(picture)
    return cv2.subtract(cv2.min(blue, green), red)


def strongest(picture):
    """How strong our cyan could be in ``picture``: what the strongest tenth of all thin things of such a colour has."""
    import numpy as np

    cyan = cyan_in(picture)
    found = cyan[thin((cyan >= FAINTEST).astype(np.uint8)) > 0]
    return float(np.quantile(found, 0.9)) if len(found) >= 60 else None


def line_colour(level, boxes):
    """The colour (blue, green, red) of the lines of ``boxes`` in the level picture, or None without boxes: along every
    side the strongest of three pixels across, and of all those the middle one."""
    import numpy as np

    found = []
    for box in boxes:
        x0, y0, x1, y1 = box.x0 + INSET, box.y0 + INSET, box.x1 - INSET, box.y1 - INSET
        cut = cut_off(x0, y0, x1, y1) + 3
        for lying, at, start, end in ((False, x0, y0, y1 - cut), (True, y0, x0, x1 - cut),
                                      (False, x1, y0 + cut, y1), (True, y1, x0 + cut, x1)):
            along = np.arange(max(0, math.ceil(start)), min(WIDE if lying else HIGH, math.floor(end)), 3)
            if len(along) and 1 <= round(at) < (HIGH if lying else WIDE) - 1:
                across = np.arange(round(at) - 1, round(at) + 2)[:, None]
                spots = (level[across, along] if lying else level[along, across]).astype(np.int16)
                best = (np.minimum(spots[..., 0], spots[..., 1]) - spots[..., 2]).argmax(axis=0)
                found.append(spots[best, np.arange(len(along))])
    return tuple(float(part) for part in np.median(np.concatenate(found), axis=0)) if found else None


class Lines:
    """The lines of ours in one picture, turned level, and how much of any other line is there."""

    def __init__(self, picture, strength):
        import cv2
        import numpy as np

        blue, green, red = cv2.split(picture)
        cyan = thin((cyan_in(picture) >= CYAN * strength).astype(np.uint8))
        magenta = thin((cv2.subtract(cv2.min(blue, red), green) >= MAGENTA * strength).astype(np.uint8))
        self.tilt = tilt_of(cyan)
        self.turn = cv2.getRotationMatrix2D((WIDE / 2, HIGH / 2), self.tilt, 1.0)
        cyan, magenta = ((self.level(mask * 255) >= 128).astype(np.uint8) for mask in (cyan, magenta))
        # A line that ends within another box ends in magenta; such pieces are looked for as parts of longer ones.
        self.rows, self.columns = (joined(pieces(cyan, lying, PIECE) + pieces(cyan | magenta, lying, LONGER))
                                   for lying in (True, False))
        known = self.level(np.full_like(cyan, 255)) >= 128  # What of the level picture there is.
        self.there = cv2.dilate(cyan | magenta, np.ones((3, 3), np.uint8)) & known
        self.sums = [np.cumsum(np.pad(mask, before).astype(np.int32), axis=axis) for mask in (self.there, known)
                     for axis, before in ((1, ((0, 0), (1, 0))), (0, ((1, 0), (0, 0))))]

    def level(self, image):
        import cv2

        return cv2.warpAffine(image, self.turn, (WIDE, HIGH)) if self.tilt else image

    def part(self, lying, at, start, end):
        """How much of a line is there, 0 to 1; None when more than half of it lies outside the picture."""
        at, start, end = round(at), max(0, round(start)), min(WIDE if lying else HIGH, round(end))
        if not 0 <= at < (HIGH if lying else WIDE) or end - start < 3:
            return None
        lines, known = (table[at, end] - table[at, start] if lying else table[end, at] - table[start, at]
                        for table in self.sums[0 if lying else 1::2])
        return None if known < (end - start) / 2 else float(lines / known)

    def none_at(self, x, y):
        """Whether there is no line at a point, as there is none in a corner that is cut off."""
        x, y = round(x), round(y)
        return not (2 <= x < WIDE - 2 and 2 <= y < HIGH - 2) or self.there[y - 1:y + 2, x - 1:x + 2].mean() < 0.5


def cut_off(x0, y0, x1, y1):
    """How much is cut off two of a box's corners, in picture pixels (``box_neon.CUT``)."""
    return min(CUT_OFF[0] * PIXEL, min(x1 - x0, min(y1, HIGH) - max(y0, 0)) / CUT_OFF[1])


def corners(lines, upper):
    """The points where a box's upper left (or lower right) corner can be: both lines are there and end there. With
    each, how many of the two go on beyond it, as they do where only two boxes cross."""
    def reaches(spans, at):
        return any(start <= at + 5 and end >= at + CORNER - 1 for start, end in spans) if upper else any(
            start <= at - CORNER + 1 and end >= at - 5 for start, end in spans)

    def goes_on(lying, at, end):
        start, stop = (end - 12, end - 4) if upper else (end + 4, end + 12)
        return (lines.part(lying, at, start, stop) or 0) >= 0.6
    found = {(x, y): goes_on(True, y, x) + goes_on(False, x, y)
             for y, across in lines.rows for x, down in lines.columns if reaches(across, x) and reaches(down, y)}
    # A room full of such lines (a grid, a blind in blue light) has more crossings than five boxes ever have.
    return dict(sorted(found.items(), key=lambda item: item[1])[:MOST_CORNERS])


def boxes_in(picture, strength=FULL):
    """The app's boxes in ``picture`` (BGR, ``WIDE`` x ``HIGH``), as ``Boxes`` in the level picture's pixels.
    ``strength`` is how strong our cyan is in it."""
    import cv2
    import numpy as np

    lines = Lines(picture, strength)
    upper, lower = corners(lines, True), corners(lines, False)
    # The panel is taller than the picture: a box can go on above it or below it.
    tried = [(x0, y0, x1, y1) for x0, y0 in upper for x1, y1 in lower]
    tried += [(x0, y0, x1, HIGH + BEYOND) for x0, y0 in upper for x1, _down in lines.columns]
    tried += [(x0, -BEYOND, x1, y1) for x1, y1 in lower for x0, _down in lines.columns]
    good = []
    for x0, y0, x1, y1 in tried:
        if x1 - x0 < LEAST or y1 - y0 < LEAST:
            continue
        cut = cut_off(x0, y0, x1, y1)
        sides = (lines.part(False, x0, y0, y1 - cut - 3), lines.part(True, y0, x0, x1 - cut - 3),
                 lines.part(False, x1, y0 + cut + 3, y1), lines.part(True, y1, x0 + cut + 3, x1))
        there = [side for side in sides if side is not None]
        if (sides[0] is None or sides[2] is None or len(there) < 3 or
                min(there) < SIDE or sum(there) < WHOLE * len(there)):
            continue
        # The sides of a box that goes on beyond the picture run up to its edge.
        edge = (HIGH - 45, HIGH - 10) if y1 > HIGH else (10, 45) if y0 < 0 else None
        if edge and min(lines.part(False, x, *edge) or 0 for x in (x0, x1)) < 0.6:
            continue
        odd = upper.get((x0, y0), 0) + lower.get((x1, y1), 0)
        if cut >= 6:
            odd += (y0 > 0 and not lines.none_at(x1, y0)) + (y1 < HIGH and not lines.none_at(x0, y1))
        good.append((odd, -len(there), -sum(there), SeenBox(x0, y0, x1, y1, sides)))
    # Two boxes that cross make further boxes out of parts of both: the likeliest are taken first, and one that is
    # mostly made of lines already explained is none.
    kept, explained = [], np.zeros((HIGH, WIDE), np.uint8)
    for odd, _sides, _there, box in sorted(good, key=lambda item: item[:3])[:MOST_LINES]:
        if len(kept) == MOST_BOXES:
            break
        own = np.zeros_like(explained)
        top, bottom = max(-20, round(box.y0)), min(HIGH + 20, round(box.y1))
        cv2.rectangle(own, (round(box.x0), top), (round(box.x1), bottom), 1, 5)
        own &= lines.there
        if int((own & (1 - explained)).sum()) >= (0.5 if odd else 0.35) * max(1, int(own.sum())):
            kept.append(SeenBox(box.x0 - INSET, box.y0 - INSET, box.x1 + INSET, box.y1 + INSET, box.sides))
            explained |= own
    return Boxes(tuple(kept), lines.tilt, lines.turn, strength)


def levelled(picture, found):
    """``picture`` as ``found`` (``boxes_in``) has its boxes: turned level."""
    import cv2

    return cv2.warpAffine(picture, found.turn, (WIDE, HIGH), borderMode=cv2.BORDER_REPLICATE) if found.tilt else picture


def without_boxes(level, found):
    """The level picture with the lines of its boxes painted out from what is beside them."""
    import cv2
    import numpy as np

    if not found.boxes:
        return level
    mask, corner = np.zeros((HIGH, WIDE), np.uint8), np.zeros((HIGH, WIDE), np.uint8)
    for x0, y0, x1, y1, _sides in found.boxes:
        low, high = ((round(16 * x), round(16 * y)) for x, y in ((x0 + INSET, y0 + INSET), (x1 - INSET, y1 - INSET)))
        cv2.rectangle(mask, low, high, 1, 9, cv2.LINE_8, 4)  # Sixteenths of a pixel.
        for x, y in ((x1, y0), (x0, y1)):  # The slanted lines of its cut corners.
            cv2.circle(corner, (round(x), round(y)), 24, 1, -1)
    blue, green, red = (part.astype(np.int16) for part in cv2.split(level))
    ours = np.maximum(np.minimum(blue, green) - red, np.minimum(blue, red) - green) >= 0.3 * found.strength
    mask |= cv2.dilate(ours.astype(np.uint8) & corner, np.ones((7, 7), np.uint8))
    return cv2.inpaint(level, mask, 3, cv2.INPAINT_TELEA)


# ---- boxes and things ------------------------------------------------------------------------------------------------

def middle(box):
    return (box[0] + box[2]) / 2, (box[1] + box[3]) / 2


def in_view(box):
    """The part of a box that is in the picture."""
    return max(box[0], 0), max(box[1], 0), min(box[2], WIDE), min(box[3], HIGH)


def faster(place):
    """How much faster than the picture's middle something ``place`` pixels from it goes by when the head turns."""
    return 1 + (place / FOCAL) ** 2


def expected(box, wrong, moved):
    """How far off ``box`` should be, right and down, if ``wrong`` (``fitted``) is what is wrong with the boxes and the
    room has ``moved`` so far since what the box shows; ``moved`` is None when that is not known."""
    x, y = middle(in_view(box))
    x, y, (right, down) = x - WIDE / 2, y - HIGH / 2, moved or (0.0, 0.0)
    return (wrong["sideways"] + wrong["spread_x"] * x - right * faster(x),
            wrong["updown"] + wrong["spread_y"] * y - down * faster(y))


def matched(boxes, things, off=None):
    """``(box, thing, how well they match)``, the first two as places in both lists, for every box that has a thing of
    about its size near it: the likest first, each only once. A box is looked for where it should be if it is ``off``
    so far, right and down (``expected``, one for each box)."""
    likely = []
    for index, box in enumerate(boxes):
        x0, y0, x1, y1 = in_view(box)
        right, down = off[index] if off else (0.0, 0.0)
        for number, (_label, _score, rect) in enumerate(things):
            wide, high = rect[2] - rect[0], rect[3] - rect[1]
            if min(x1 - x0, y1 - y0, wide, high) <= 0:
                continue
            like = abs(math.log((x1 - x0) / wide)) + abs(math.log((y1 - y0) / high))
            x, y = middle(rect)
            away = math.dist(((x0 + x1) / 2 - right, (y0 + y1) / 2 - down), (x, y))
            away /= 30 + min(x1 - x0, y1 - y0) / 2
            if like < LIKE and away < 1:
                likely.append((like / LIKE + away, index, number))
    pairs, boxed, taken = [], set(), set()
    for unlike, index, number in sorted(likely):
        if index not in boxed and number not in taken:
            boxed.add(index)
            taken.add(number)
            pairs.append((index, number, 2 - unlike))
    return pairs


def offsets(pair):
    """``[(axis, how far the box is off, where the thing is from the picture's middle)]``, only of what is whole on that
    axis: not cut by the picture's edge, nor by the panel's on either side."""
    found, half = [], PANEL / 2 * 0.93  # Which eye's picture it is moves the panel's edge by up to 0.07 of that.
    for axis, limit, least, most in ((0, WIDE, WIDE / 2 - half, WIDE / 2 + half), (1, HIGH, CUT, HIGH - CUT)):
        if min(pair.box[axis], pair.thing[axis]) > least and max(pair.box[axis + 2], pair.thing[axis + 2]) < most:
            thing = middle(pair.thing)[axis]
            found.append((axis, middle(pair.box)[axis] - thing, thing - limit / 2))
    return found


def larger(pairs):
    """How large the boxes are against their things, wide and high: 1.05 is 5 % too large; None where none is whole."""
    import numpy as np

    ratios = ([], [])
    for pair in pairs:
        for axis, _off, _place in offsets(pair):
            ratios[axis].append((pair.box[axis + 2] - pair.box[axis]) / (pair.thing[axis + 2] - pair.thing[axis]))
    return tuple(float(np.median(values)) if values else None for values in ratios)


def bearing(box):
    """The direction of a box's middle, right and down, in pixels as near the picture's middle. When the head turns, all
    that stands still goes by equally fast in this; in the picture, what is further out goes faster (``faster``)."""
    x, y = middle(box)
    x, y = x - WIDE / 2, y - HIGH / 2
    return FOCAL * math.atan2(x, FOCAL), FOCAL * math.atan2(y, math.hypot(x, FOCAL))


def unlike(size, other):
    """How different two sizes, wide and high, are."""
    return max(abs(math.log(one / two)) for one, two in zip(size, other))


def size_of(box):
    return box[2] - box[0], box[3] - box[1]


def carried(pairs, where):
    """The places in ``pairs`` of those whose thing goes with the head, as a person does whom the wearer looks after:
    in the last moments the room went by in the picture and it did not."""
    looks, found = {}, set()
    for index, pair in enumerate(pairs):
        looks.setdefault(pair.at_s, []).append((index, bearing(pair.thing), size_of(pair.thing)))
    times = sorted(looks)
    for number, at_s in enumerate(times):
        stretch, right, down = where(at_s)
        earlier = []  # What was seen then: its size, its place, where that has gone with the room, and how far.
        for before in reversed(range(number)):
            then, was_right, was_down = where(times[before])
            if then != stretch or at_s - times[before] >= APART_S:
                break
            went = right - was_right, down - was_down
            if (far := math.hypot(*went)) >= WENT:
                earlier += [(size, (x, y), (x + went[0], y + went[1]), far)
                            for _index, (x, y), size in looks[times[before]]]
        for index, here, size in looks[at_s]:
            like = [(math.dist(here, place), math.dist(here, gone), far) for other, place, gone, far in earlier
                    if unlike(size, other) < 0.4]
            stayed = [from_place for from_place, _from_gone, far in like if from_place < far / 2]
            if stayed and min(stayed) + DEGREE < min(from_gone for _from_place, from_gone, _far in like):
                found.add(index)
    return found


def numbered(pairs, where):
    """Which thing each comparison is about: a number for each, given out as they come, or ``ITSELF`` for one that moves
    by itself, such as a person the wearer looks after: such a one says nothing of the boxes' delay. ``where(at_s)`` is
    ``(stretch, right, down)``, how far the room has moved until then (``Travel.where``). In one stretch a thing is told
    by its place in the room, after a break by its size, so that nothing counts as two things too easily. A room has at
    most ``MOST_THINGS``; whatever is none of them then counts as one more."""
    things, numbers = [], []  # Of each thing: its size, in which stretch it was last where, and where it has been.
    with_the_head = carried(pairs, where)
    for index, pair in enumerate(pairs):
        stretch, right, down = where(pair.at_s)
        (x, y), size = bearing(pair.thing), size_of(pair.thing)
        x, y = x - right, y - down
        within = 25 + min(size) / 4
        near = min(((apart, number) for number, thing in enumerate(things) if thing["stretch"] == stretch and
                    (apart := math.dist((x, y), thing["place"])) <= within and unlike(size, thing["size"]) < 0.7),
                   default=None)
        if near is None and index in with_the_head:
            numbers.append(ITSELF)
            continue
        if near is None:
            before = [(unlike(size, thing["size"]), number) for number, thing in enumerate(things)
                      if thing["stretch"] != stretch and unlike(size, thing["size"]) < 0.3]
            near = min(before, default=(0, len(things)))
            if near[1] == MOST_THINGS:
                numbers.append(MOST_THINGS)
                continue
            if near[1] == len(things):
                things.append({"been": {}})
        thing = things[near[1]]
        thing.update(stretch=stretch, place=(x, y), size=size)
        for axis, _off, _place in offsets(pair):  # What is cut off at an edge seems to move.
            thing["been"].setdefault((stretch, axis), []).append((x, y)[axis])
        numbers.append(near[1])
    moving = {number for number, thing in enumerate(things) if any(map(wanders, thing["been"].values()))}
    return [ITSELF if number in moving or index in with_the_head else number for index, number in enumerate(numbers)]


def wanders(places):
    """Whether something changes its place in the room (on one axis), by more than a recognizer's boxes shake: of every
    five looks the middle one counts."""
    import numpy as np

    fives = [float(np.median(places[start:start + 5])) for start in range(0, len(places) - 4, 5)]
    return len(fives) > 1 and max(fives) - min(fives) > WANDERS


def fitted(pairs, moved, late=0.0, things=None):
    """What is wrong with the boxes, from all of ``pairs`` together, or None when they are too few.

    A box's offset on an axis is taken as ``off + spread * place - moved``: a fixed distance, one that grows from the
    middle outward, and what the room moved while the box was behind it: ``moved(at_s, late)``, right and down in the
    ``late`` seconds before a picture, or None (``Travel.moved``), and a little more further out (``faster``). Least
    squares, begun at the delay ``late``; what lies far from the rest (a box compared with the wrong thing) loses its
    say. Where all things lie at one height, their places do not tell a fixed distance from a growing one; a spread
    makes the boxes larger too, so their size is asked as well.

    The recognizer sees one thing in one place wrong by the same amount again and again. So in the errors given, looks
    within ``TOGETHER_S`` count as one, and what each of the ``things`` (``numbered``, one for each pair) does to the
    numbers counts too: how much they change when it is left out. Pixels and seconds.
    """
    import numpy as np

    used = [(pair, thing) for pair, thing in zip(pairs, things or [0] * len(pairs)) if thing != ITSELF]
    rows = [(pair.at_s, axis, place, by, thing) for pair, thing in used for axis, by, place in offsets(pair)]
    if len(rows) < LEAST_VALUES:
        return None
    at, axis, place, by, thing = map(np.array, zip(*rows))
    times, which = np.unique(at, return_inverse=True)
    together = max(1.0, TOGETHER_S * len(times) / max(TOGETHER_S, times[-1] - times[0]))
    # What else is known: the spread as the boxes' sizes tell it, and that a delay is some tenths of a second.
    said = [(1 + 2 * way, (size - 1) / SIZE_SAYS, 1 / (100 * SIZE_SAYS))
            for way, size in enumerate(larger([pair for pair, _thing in used])) if size is not None]
    known_rows, known_values = np.zeros((len(said) + 1, 5)), np.zeros(len(said) + 1)
    for number, (column, value, weight) in enumerate(said):
        known_rows[number, column], known_values[number] = weight, value
    known_rows[-1, 4] = 1 / (10 * LATE_SAYS[1])
    trust, noise, step = np.ones(len(rows)), DEGREE, 0.02
    for turn in range(30):
        # Where the room was that long ago, and how that changes with the delay: right and down for every picture.
        ago = [[moved(float(time), max(0.0, late + by_s)) for time in times] for by_s in (0.0, -step, step)]
        there = np.array([None not in three for three in zip(*ago)])[which]
        if there.sum() < LEAST_VALUES:
            return None
        ago, back, on = (np.array([way or (0.0, 0.0) for way in ways])[which, axis] * faster(place) for ways in ago)
        slope = (on - back) / (step + min(step, late))
        across, down = axis == 0, axis == 1
        rows = np.stack([across, across * place / 100, down, down * place / 100, -slope / 10], axis=1)
        off = by + ago
        weight = (trust * there / together) ** 0.5 / noise
        known_values[-1] = (LATE_SAYS[0] - late) / LATE_SAYS[1]
        every, value = np.vstack([rows * weight[:, None], known_rows]), np.concatenate([off * weight, known_values])
        found = np.linalg.lstsq(every, value, rcond=None)[0]
        left = off - rows @ found
        noise = max(0.5, 1.4826 * float(np.median(abs(left[there]))))
        trust = np.clip(1 - (left / (4 * noise)) ** 2, 0, 1) ** 2
        longer = min(max(found[4] / 10, -0.1), 0.1)
        late, before = min(max(late + longer, 0.0), MOST_LATE), late
        if turn >= 8 and abs(late - before) < 1e-3:
            break
    square = np.diag(np.linalg.pinv(every.T @ every))
    seen = [number for number in np.unique(thing[there]) if (there & (thing == number)).sum() >= LOOKED_AT]
    if len(seen) > 1:
        without = [np.linalg.lstsq(every[kept], value[kept], rcond=None)[0] for kept in (
            np.concatenate([thing != number, np.ones(len(known_rows), bool)]) for number in seen)]
        # Two numbers on each axis are taken from them, so that few things say less than their number.
        square = square + (len(seen) - 1) * np.var(without, axis=0) * len(seen) / max(1, len(seen) - 2)
    unit = np.array([1, 1 / 100, 1, 1 / 100, 1 / 10])
    names = ("sideways", "spread_x", "updown", "spread_y", "behind_s")
    return {**dict(zip(names, (*map(float, (found * unit)[:4]), float(late)))),
            "errors": dict(zip(names, map(float, np.sqrt(np.maximum(0, square)) * unit))),
            "noise": noise, "values": int(there.sum()), "things": len(seen)}


def beside(boxes, wide, high):
    """A mask (0 where not) of a picture of ``wide`` x ``high`` without what our drawing can be on: a box's lines, and
    its name's plate, which stands above or below the box, beside it or in its corner (``box_render.PLACEMENTS``)."""
    import cv2
    import numpy as np

    free, scale = np.full((high, wide), 255, np.uint8), wide / WIDE
    for x0, y0, x1, y1, _sides in boxes:
        name, plate = 170, 28  # A long name's plate, and what it is high; a little more than is drawn.
        for left, top, right, bottom in (
                (x0 - name, y0 - 4, x1 + name, y0 + plate),  # Beside it on either hand, and in its corner.
                (x0 - 6, y0 - plate, x0 + name, y0), (x1 - name, y0 - plate, x1 + 6, y0),  # Above it,
                (x0 - 6, y1, x0 + name, y1 + plate), (x1 - name, y1, x1 + 6, y1 + plate),  # and below it.
                (x0 - 8, y0 - 8, x0 + 8, y1 + 8), (x1 - 8, y0 - 8, x1 + 8, y1 + 8),  # Its sides.
                (x0 - 8, y0 - 8, x1 + 8, y0 + 8), (x0 - 8, y1 - 8, x1 + 8, y1 + 8)):
            low, high_ = ((round(x * scale), round(y * scale)) for x, y in ((left, top), (right, bottom)))
            cv2.rectangle(free, low, high_, 0, -1)
    return free


class Travel:
    """Where the room is in the picture: each picture's move since the one before, added up.

    Points of the room are followed from one picture to the next, none of them on our drawing: that moves otherwise,
    and late. The room's move is the turn of the head that most of them agree on, as it shows in the picture's middle.
    """

    def __init__(self):
        self.last = None
        self.paths, self.stretch = [], {}  # Stretches without a break, each ``[(at_s, right, down), ...]``; the
        #                                    stretch and the place in it of every picture's time.

    def picture(self, at_s, level, boxes=()):
        """One more picture, turned level, with our ``boxes`` in it."""
        import cv2

        small = cv2.cvtColor(cv2.resize(level, FOLLOWED, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        move = None
        if self.last is not None and 0 < at_s - self.last[0] < APART_S:
            move = self.move(small)
        self.add(at_s, move)
        self.last = at_s, small, beside(boxes, *FOLLOWED)

    def move(self, small):
        """How far the room moved since the last picture, right and down, or None when that cannot be told."""
        import cv2
        import numpy as np

        _at, before, free = self.last
        points = cv2.goodFeaturesToTrack(before, 600, 0.003, 7, mask=free)
        if points is None:
            return None
        # The strongest first, but no part of the picture gives many: a patterned shirt is not the room.
        parts, some = {}, []
        for point in points:
            part = parts.setdefault(tuple((point[0] // (FOLLOWED[0] / 6)).astype(int)), [])
            if len(part) < 12:
                part.append(point)
                some.append(point)
        points = np.array(some)
        if len(points) < LEAST_POINTS:
            return None
        # Points are looked for near where they were, and near where the pictures as wholes say, after a quick turn.
        window = cv2.createHanningWindow(FOLLOWED, cv2.CV_32F)
        (right, down), _sure = cv2.phaseCorrelate(before.astype(np.float32), small.astype(np.float32), window)
        best = max((self.turn(before, small, points, guess) for guess in ((0.0, 0.0), (right, down))),
                   key=lambda turn: turn[0])
        return None if best[0] < LEAST_POINTS else tuple(float(way) * WIDE / FOLLOWED[0] for way in best[1])

    @staticmethod
    def turn(before, small, points, guess):
        """``(how many points agree, the move of the picture's middle)``, looking for the points ``guess`` further on. A
        head that turns moves near and far alike; the turn is found from the points' directions, and those that do not
        fit it (something that moves by itself) are left out."""
        import cv2
        import numpy as np

        how = {"winSize": (21, 21), "maxLevel": 3, "flags": cv2.OPTFLOW_USE_INITIAL_FLOW}
        near = (points + np.float32(guess)).astype(np.float32)
        now, found, _error = cv2.calcOpticalFlowPyrLK(before, small, points, near, **how)
        # Followed back again, a point that was really seen comes home.
        home, again, _error = cv2.calcOpticalFlowPyrLK(small, before, now, points.copy(), **how)
        followed = (found.ravel() == 1) & (again.ravel() == 1) & (np.abs(home - points).max(axis=(1, 2)) < 0.7)
        if followed.sum() < LEAST_POINTS:
            return 0, None
        focal, middle_ = FOCAL * FOLLOWED[0] / WIDE, np.array(FOLLOWED) / 2
        was, now = ((ends.reshape(-1, 2)[followed] - middle_) / focal for ends in (points, now))

        def direction(ends):
            ends = np.column_stack([ends, np.ones(len(ends))])
            return ends / np.linalg.norm(ends, axis=1, keepdims=True)
        first, second, went = direction(was), direction(now), now - was
        fits = np.linalg.norm(went - np.median(went, axis=0), axis=1) * focal < 8
        for _ in range(5):
            if fits.sum() < max(LEAST_POINTS, 0.4 * len(was)):
                return 0, None
            left, _size, right = np.linalg.svd(second[fits].T @ first[fits])
            turned = left @ np.diag((1, 1, np.linalg.det(left @ right))) @ right
            there = first @ turned.T
            fits = np.linalg.norm(there[:, :2] / there[:, 2:] - now, axis=1) * focal < 2
        return int(fits.sum()), turned[:2, 2] / turned[2, 2] * focal

    def add(self, at_s, move):
        """One more picture, and how far the room moved since the one before; None begins a new stretch."""
        if move is None:
            self.paths.append([(at_s, 0.0, 0.0)])
        else:
            _at, right, down = self.paths[-1][-1]
            self.paths[-1].append((at_s, right + move[0], down + move[1]))
        self.stretch[at_s] = len(self.paths) - 1, len(self.paths[-1]) - 1

    def where(self, at_s):
        """``(stretch, right, down)``: how far the room has moved since that stretch without a break began."""
        number, index = self.stretch[at_s]
        return number, *self.paths[number][index][1:]

    def moved(self, at_s, for_s):
        """How far the room moved, right and down, in the ``for_s`` seconds before the picture of ``at_s``; None when
        that is not known all the way."""
        number, index = self.stretch[at_s]
        path, then = self.paths[number], at_s - for_s
        if then < path[0][0]:
            return (0.0, 0.0) if for_s <= 0 else None
        while path[index][0] > then:
            index -= 1
        first, second = path[index], path[min(index + 1, len(path) - 1)]
        part = (then - first[0]) / (second[0] - first[0]) if second[0] > first[0] else 0.0
        now = path[self.stretch[at_s][1]]
        return tuple(now[way] - first[way] - part * (second[way] - first[way]) for way in (1, 2))

    def speed(self, at_s):
        """Pixels a second, right and down, at a picture's time: from the one before it to the one after, or None."""
        number, index = self.stretch[at_s]
        path = self.paths[number]
        if not 0 < index < len(path) - 1:
            return None
        before, after = path[index - 1], path[index + 1]
        return tuple((after[way] - before[way]) / (after[0] - before[0]) for way in (1, 2))


class BoxCheck:
    """Looks at one picture after the other (``look``) and says at the end how well the boxes sit (``report``).

    ``detector`` finds the things (``detection.create_detector``). Of every picture only numbers are kept, and a small
    grey copy until the next has come.
    """

    def __init__(self, detector):
        self.detector, self.travel = detector, Travel()
        self.seen = []  # Of every picture: its time, our boxes, the things, how far it was turned.
        self.unchanged, self.last = 0, None  # Pictures the same as the one before, and that one's digest.
        self.colours = []  # Of every picture with a box beside a thing of its size, the colour of such boxes' lines.
        self.strength = None

    def find(self, picture):
        """Our boxes in ``picture``: at the strength our lines have shown so far; before that at full strength, and when
        that has found none for a while, at what the picture itself suggests."""
        if self.strength is not None:
            return boxes_in(picture, self.strength)
        found = boxes_in(picture)
        if found.boxes or len(self.seen) < GUESS_AFTER or any(
                min(blue, green) - red > 0.8 * FULL for blue, green, red in self.colours):
            return found
        guess = strongest(picture)
        return found if guess is None or guess > 0.8 * FULL else boxes_in(picture, guess)

    def look(self, picture, at_s):
        """Take in one picture (BGR, of SteamVR's shape), taken at ``at_s`` seconds. One that is the same as the last
        says nothing new and is only counted."""
        import cv2
        import numpy as np

        high, wide = picture.shape[:2]
        if abs(wide / high / SHAPE - 1) > 0.02:
            raise ValueError(f"a picture of {wide} x {high} is not of SteamVR's shape")
        if (high, wide) != (HIGH, WIDE):
            picture = cv2.resize(picture, (WIDE, HIGH), interpolation=cv2.INTER_AREA)
        digest = hashlib.blake2b(np.ascontiguousarray(picture), digest_size=16).digest()
        if digest == self.last:
            self.unchanged += 1
            return
        self.last = digest
        found = self.find(picture)
        level = levelled(picture, found)
        room = without_boxes(level, found)
        # Things are looked for where the panel is, and a little beyond it on either side.
        left = round((WIDE - PANEL) / 2 * 0.8)
        things = []
        for item in self.detector.detect(room[:, left:WIDE - left].copy(), 0.3).detections:
            x0, y0, x1, y1 = map(float, item.box_xyxy)
            if all(map(math.isfinite, (x0, y0, x1, y1))) and x0 < x1 and y0 < y1:
                things.append((item.label, item.confidence, (x0 + left, y0, x1 + left, y1)))
        self.travel.picture(at_s, room, found.boxes)
        self.seen.append((at_s, found.boxes, things, found.tilt))
        # A room can have such lines too: ours are learned from boxes beside a thing of their size.
        colour = line_colour(level, [found.boxes[index] for index, _number, _well in matched(found.boxes, things)])
        if colour is not None:
            self.colours.append(colour)
            blue, green, red = np.median(self.colours[-50:], axis=0)
            if len(self.colours) >= 5:
                self.strength = max(FAINTEST, min(blue, green) - red)

    def off(self, at_s, boxes, wrong):
        """How far off each of a picture's boxes should be if ``wrong`` is what is wrong with them; None for no idea."""
        moved = self.travel.moved(at_s, wrong["behind_s"]) if wrong else None
        return [expected(box, wrong, moved) for box in boxes] if wrong else None

    def pairs(self, wrong=None, every=1):
        """Every box that could be compared with its thing, in ``every`` so manieth picture, and how well they match in
        all. ``wrong`` is what is known to be wrong with the boxes (``fitted``)."""
        found, well = [], 0.0
        for at_s, boxes, things, _tilt in self.seen[::every]:
            speed, things = self.travel.speed(at_s), [thing for thing in things if thing[1] >= SURE]
            for index, number, how_well in matched(boxes, things, self.off(at_s, boxes, wrong)):
                label, score, rect = things[number]
                found.append(Compared(at_s, tuple(boxes[index][:4]), rect, label, score, speed))
                well += how_well
        return found, well

    def answer(self, wrong):
        """What is wrong with the boxes, begun at ``wrong``: ``(comparisons, fitted, how many boxes that explains)``."""
        every = max(1, math.ceil(len(self.seen) / FITTED))
        for _ in range(3):
            pairs, _well = self.pairs(wrong, every)
            fit = fitted(pairs, self.travel.moved, wrong["behind_s"], numbered(pairs, self.travel.where))
            if fit is None:
                return pairs, None, 0
            wrong = fit
        explained = 0
        for pair, thing in zip(pairs, numbered(pairs, self.travel.where)):
            if thing == ITSELF:
                continue
            right, down = expected(pair.box, fit, self.travel.moved(pair.at_s, fit["behind_s"]))
            (x, y), (a, b) = middle(in_view(pair.box)), middle(pair.thing)
            explained += max(abs(x - a - right), abs(y - b - down)) < NEAR
        return pairs, fit, explained

    def judged(self):
        """All comparisons, what is wrong with the boxes (``fitted``), and whether something else could be as well.

        A box that is late lies beside another thing while the head turns, and one that is far off lies beside another
        all the time where alike things stand side by side. So the search begins at several places, and an answer counts
        as the only one when no other explains nearly as many of the boxes.
        """
        every = max(1, len(self.seen) // ASKED)

        def begun(right=0.0, down=0.0, late=0.2):
            return dict(sideways=right, spread_x=0.0, updown=down, spread_y=0.0, behind_s=late)

        def well(wrong):
            return self.pairs(wrong, every)[1]
        starts = sorted((begun(right, down) for right in SHIFTS for down in SHIFTS), key=well, reverse=True)
        # The best ones, each of which begins elsewhere than those before it.
        begins = []
        for start in starts:
            if len(begins) < BEGINS and all(math.dist((start["sideways"], start["updown"]), (
                    other["sideways"], other["updown"])) > 4 * DEGREE for other in begins):
                begins.append(start)
        answers = []
        for start in begins:
            late = max(DELAYS_S, key=lambda late: well(dict(start, behind_s=late)))
            answers.append(self.answer(dict(start, behind_s=late)))
        (pairs, fit, explained), *rest = sorted(answers, key=lambda answer: answer[2], reverse=True)
        only = fit is not None and not any(
            other is not None and as_many >= AS_WELL * explained and (
                abs(other["behind_s"] - fit["behind_s"]) > 0.15 or math.dist(
                    (other["sideways"], other["updown"]), (fit["sideways"], fit["updown"])) > 1.5 * DEGREE)
            for _pairs, other, as_many in rest)
        return self.pairs(fit)[0] if fit else pairs, fit, only

    def report(self, alignment=None):
        """The numbers: what was seen, and how well the boxes sit. ``alignment`` is the run's own (``boxes.Alignment``);
        with it the report names one that would put the boxes where the things are."""
        import numpy as np

        pairs, fit, only = self.judged()
        numbers = numbered(pairs, self.travel.where)
        fixed = [pair for pair, number in zip(pairs, numbers) if number != ITSELF]
        # Where most of what has a box moves by itself, the rest may be the same thing while it stands for a moment.
        sure = only and 2 * len(fixed) >= len(pairs)
        boxes = [box for _at, found, _things, _tilt in self.seen for box in found]
        moving = [(pair, math.hypot(*pair.speed)) for pair in fixed if pair.speed is not None]
        # Things a wearer would expect a box on: well recognized, and not at the panel's edge.
        clear = boxed = 0
        for at_s, found, things, _tilt in self.seen:
            having = {number for _index, number, _well in matched(found, things, self.off(at_s, found, fit))}
            for number, (_label, score, rect) in enumerate(things):
                x, y = middle(rect)
                if score >= CLEAR and max(abs(x - WIDE / 2), abs(y - HIGH / 2)) < 0.8 * PANEL / 2:
                    clear, boxed = clear + 1, boxed + (number in having)
        report = {
            "pictures": len(self.seen), "pictures_unchanged": self.unchanged,
            "pictures_with_boxes": sum(bool(found) for _at, found, *_rest in self.seen),
            "boxes": len(boxes), "clear_things": clear, "clear_things_with_a_box": boxed, "compared": len(pairs),
            "compared_with_what_moves": len(pairs) - len(fixed),
            "things": 0 if fit is None else fit["things"], "only_answer": only,
            "still": placed([pair for pair, speed in moving if speed < STILL]),
            "turning": placed([pair for pair, speed in moving if speed >= TURNING], fit),
            "places": places(fixed, fit, self.travel.moved), "fit": None if fit is None else in_degrees(fit, sure),
            "size": {name: None if size is None else round(size, 3)
                     for name, size in zip(("wide", "high"), larger(fixed))},
            "line_colour_rgb": None if not self.colours else [
                round(float(part)) for part in np.median(self.colours, axis=0)[::-1]],
            "line_colour_drawn_rgb": list(LINE.line),
            "tilt_deg": quantiles([abs(tilt) for _at, found, _things, tilt in self.seen if found]),
            "pixels_per_degree": round(DEGREE, 3), "alignment": None,
            "comparisons": listed(pairs, numbers),
            "room": [f"{number} {at - self.seen[0][0]:.2f} {right:.1f} {down:.1f}"
                     for number, path in enumerate(self.travel.paths) for at, right, down in path]}
        if fit is not None and alignment is not None:
            known = all(number["known"] for name, number in report["fit"].items() if name.endswith(("_deg", "_percent"))
                        and isinstance(number, dict))
            report["alignment"] = {"used": alignment.report(), "to_try": better(alignment, fit) if known else None}
        report["summary"] = summary(report)
        return report


def quantiles(values, unit=1.0):
    """The middle value and the one that nine of ten do not exceed, in ``unit``; None without values."""
    import numpy as np

    return {name: round(float(np.quantile(values, part)) / unit, 2) for name, part in (("p50", 0.5), ("p90", 0.9))
            } if values else None


def placed(pairs, fit=None):
    """How the boxes of ``pairs`` lie: on their thing (its middle is in the box), touching it, or off it, and how far
    their middles are apart. With ``fit``, how far a box is behind its thing the way the room moves, less what it is off
    with the head still."""
    counts = {"compared": len(pairs), "on": 0, "touching": 0, "off": 0}
    apart, behind = [], []
    for pair in pairs:
        (x0, y0, x1, y1), (a0, b0, a1, b1), (x, y) = pair.box, pair.thing, middle(pair.thing)
        on, touching = x0 <= x <= x1 and y0 <= y <= y1, x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1
        counts["on" if on else "touching" if touching else "off"] += 1
        by = offsets(pair)
        if len(by) == 2:
            apart.append(math.hypot(by[0][1], by[1][1]))
            if fit is not None:
                x, y = (off - fit[name] - fit[spread] * place for (_axis, off, place), name, spread in zip(
                    by, ("sideways", "updown"), ("spread_x", "spread_y")))
                behind.append(-(x * pair.speed[0] + y * pair.speed[1]) / math.hypot(*pair.speed))
    counts["apart_deg"] = quantiles(apart, DEGREE)
    if fit is not None:
        counts["behind_deg"] = quantiles(behind, DEGREE)
    return counts


def places(pairs, fit, moved):
    """Three rows of three parts of the view: in each, how far the boxes are off sideways and up or down (degrees, the
    middle value, positive right and down), without what comes from the head's turning."""
    import numpy as np

    parts = [[([], []) for _across in range(3)] for _down in range(3)]
    for pair in pairs:
        since = moved(pair.at_s, fit["behind_s"]) if fit else (0.0, 0.0)
        if since is None:
            continue
        x, y = ((at - half) / (PANEL / 2) for at, half in zip(middle(pair.thing), (WIDE / 2, HIGH / 2)))
        part = parts[int(y > -1 / 3) + int(y > 1 / 3)][int(x > -1 / 3) + int(x > 1 / 3)]
        for axis, off, place in offsets(pair):
            part[axis].append(off + since[axis] * faster(place))
    return [[{"values": len(x), "sideways_deg": round(float(np.median(x)) / DEGREE, 2) if x else None,
              "updown_deg": round(float(np.median(y)) / DEGREE, 2) if y else None} for x, y in row] for row in parts]


def listed(pairs, things):
    """The comparisons themselves, at most ``LISTED`` spread over the time, one line each: when (seconds from the
    first), which thing (a number, not its name), the recognizer's score, the box, the thing (left, top, right, bottom)
    and the room's speed (right, down), in pixels of the level picture. With them and the room's way the sums can be
    done anew without another look."""
    if not pairs:
        return []
    began, step = pairs[0].at_s, max(1, math.ceil(len(pairs) / LISTED))
    return [" ".join((f"{pair.at_s - began:.2f}", str(thing), f"{pair.score:.2f}",
                      *(f"{side:.1f}" for side in (*pair.box, *pair.thing)),
                      *(("-", "-") if pair.speed is None else (f"{part:.0f}" for part in pair.speed))))
            for pair, thing in list(zip(pairs, things))[::step]]


def in_degrees(fit, sure):
    """``fitted``'s numbers as reported: degrees near the middle, percent and milliseconds, each with its error and
    whether it is known: that error is small, no other answer is as good and most of what had a box stood still
    (``sure``), enough different things were seen to say where boxes sit, and the delay is not one that is hard to
    believe."""
    units = {"sideways": ("sideways_deg", 1 / DEGREE, 2), "updown": ("updown_deg", 1 / DEGREE, 2),
             "spread_x": ("spread_sideways_percent", 100, 1), "spread_y": ("spread_updown_percent", 100, 1),
             "behind_s": ("behind_ms", 1000, 0)}
    numbers = {name: {"value": round(fit[key] * unit, digits),
                      "error": round(fit["errors"][key] * unit, max(digits, 1)),
                      "known": bool(sure and fit["errors"][key] * unit <= KNOWN[name] and (
                          fit[key] < MOST_LATE if key == "behind_s" else fit["things"] >= LEAST_THINGS))}
               for key, (name, unit, digits) in units.items()}
    return {**numbers, "one_comparison_deg": round(fit["noise"] / DEGREE, 2), "values": fit["values"]}


def better(alignment, fit):
    """The alignment under which the boxes would lie where the things were: the five numbers of ``boxes.Alignment``."""
    def limited(value, low, high, digits):
        return round(min(max(value, low), high), digits)
    return {"scale_x": limited(alignment.scale_x / (1 + fit["spread_x"]), 0.25, 4, 3),
            "scale_y": limited(alignment.scale_y / (1 + fit["spread_y"]), 0.25, 4, 3),
            "offset_x": limited((alignment.offset_x - fit["sideways"] / PANEL) / (1 + fit["spread_x"]), -1, 1, 4),
            "offset_y": limited((alignment.offset_y - fit["updown"] / PANEL) / (1 + fit["spread_y"]), -1, 1, 4),
            "turn": alignment.turn}


def summary(report):
    """The report in plain sentences."""
    def looks(name, block, far, words):
        return f"{name}: on the thing in {block['on']} of {block['compared']} looks" + (
            f", typically {max(0.0, far['p50']):.1f} degrees {words}." if far else ".")

    def sided(value, less, more):
        return "in the middle" if abs(value) < 0.1 else f"{abs(value):.1f} degrees too {more if value > 0 else less}"
    still, turning, fit = report["still"], report["turning"], report["fit"]
    said = [f"{report['pictures']} pictures, {report['boxes']} boxes seen in them, {report['compared']} compared with "
            "their thing."]
    if still["compared"]:
        said.append(looks("Head still", still, still["apart_deg"], "apart"))
    if turning["compared"]:
        said.append(looks("Head turning", turning, turning.get("behind_deg"), "behind"))
    if report["pictures_unchanged"] >= report["pictures"]:
        said.append("Most of the pictures were the same as the one before: the stream may stand still.")
    if report["compared_with_what_moves"] > report["compared"] / 2:
        return [*said, "Most of what had a box moved by itself. Look at things that stay where they are."]
    if fit is None:
        return [*said, "Too few comparisons to say what is wrong."]
    if not report["only_answer"]:
        return [*said, "Alike things stand side by side: it cannot be told which box belongs to which. Look at other "
                       "things."]
    if report["things"] < LEAST_THINGS:
        said.append("Too few different things had a box to say where the boxes sit. Look at more of them.")
    across, down = fit["sideways_deg"], fit["updown_deg"]
    if across["known"] and down["known"]:
        said.append(f"Straight ahead the boxes sit {sided(across['value'], 'far left', 'far right')} sideways, "
                    f"{sided(down['value'], 'high', 'low')} up and down.")
    elif report["things"] >= LEAST_THINGS:
        said.append("Not enough was seen to say where the boxes sit straight ahead.")
    for name, way in () if report["things"] < LEAST_THINGS else (
            ("spread_sideways_percent", "left and right"), ("spread_updown_percent", "upper and lower")):
        value = fit[name]["value"]
        far = "in place" if abs(value) < 1 else f"{abs(value):.0f} % too far {'out' if value > 0 else 'in'}"
        said.append(f"Toward the {way} edge they are {far}." if fit[name]["known"] else
                    f"Not enough was seen near the {way} edge to say how the boxes sit there.")
    late = fit["behind_ms"]
    said.append(f"When the head turns they are drawn about {max(0, late['value']):.0f} ms late." if late["known"] else
                f"When the head turns they are drawn {1000 * MOST_LATE:.0f} ms late or more."
                if late["value"] >= 1000 * MOST_LATE and late["error"] <= KNOWN["behind_ms"] else
                "The head turned too little to say how late they are.")
    return [*said, "The picture is one eye's: sideways that eye sees a box up to 2.4 degrees beside a far thing, the "
                   "other eye as much on the other side."]
