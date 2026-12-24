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
MOST_BOXES = 8  # The app shows five; its own window, if the wearer has it in view, has such lines too.
BEYOND = 200.0  # Where a side is put that lies above or below the picture.
WHOLE, SIDE = 0.88, 0.7  # How much of a box's lines must be there: on average, and of each side.
# From a box's edge to the middle of its line.
INSET = (BOX_PANEL_CONFIG.casing_px + BOX_PANEL_CONFIG.outline_px / 2) * PIXEL

CUT = 14  # A thing that comes this near the picture's upper or lower edge may go on beyond it.
SURE = 0.45  # The recognizer's score from which a thing is compared with a box,
CLEAR = 0.65  # and from which it should have one.
LIKE = 0.6  # How different in size a box and its thing may be: the logarithms of both ratios together.
DELAYS_S = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)  # How late the boxes could be, to begin with.
TOGETHER_S = 2.0  # Looks this close in time say one thing about a thing, not many.
LISTED = 1200  # The most comparisons a report lists.
SIZE_SAYS = 0.04  # How exactly the boxes' size tells how much they are spread.
# A number is said to be known when its error is no more than this. (The boxes' size alone tells a spread to 4 %.)
KNOWN = {"sideways_deg": 0.6, "updown_deg": 0.6, "spread_sideways_percent": 3.5, "spread_updown_percent": 3.5,
         "behind_ms": 60}
STILL, TURNING = 4 * DEGREE, 12 * DEGREE  # Pixels a second: slower is a still head, faster a turning one.
MOVED = (240, 136)  # The size in which two pictures are compared for how far the room moved between them.
MOVED_SURE, APART_S = 0.15, 0.6  # How much of it must agree; and pictures further apart in time are not compared.

# A box's edges in the level picture, and how much of its left, top, right and bottom side is there as line, 0 to 1;
# None for a side outside the picture.
SeenBox = namedtuple("SeenBox", "x0 y0 x1 y1 sides")
# What ``boxes_in`` finds: the boxes, how far the picture is turned (degrees), the matrix (2 x 3) that turns it level,
# and how strong a cyan was looked for.
Boxes = namedtuple("Boxes", "boxes tilt turn strength")
# One box beside its thing, both in the level picture; ``speed`` is the room's in the picture, or None.
Compared = namedtuple("Compared", "at_s box thing label score speed")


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


def expected(box, speed, wrong):
    """How far off ``box`` should be, right and down, if ``wrong`` (``fitted``) is what is wrong with the boxes."""
    x, y = middle(in_view(box))
    right, down = speed or (0.0, 0.0)
    return (wrong["sideways"] + wrong["spread_x"] * (x - WIDE / 2) - wrong["behind_s"] * right,
            wrong["updown"] + wrong["spread_y"] * (y - HIGH / 2) - wrong["behind_s"] * down)


def matched(boxes, things, speed=None, wrong=None):
    """``(box, thing, how well they match)``, the first two as places in both lists, for every box that has a thing of
    about its size near it: the likest first, each only once. A box is looked for where it should be if ``wrong`` is
    what is wrong with all of them."""
    likely = []
    for index, box in enumerate(boxes):
        x0, y0, x1, y1 = in_view(box)
        right, down = expected(box, speed, wrong) if wrong else (0.0, 0.0)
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


def fitted(pairs):
    """What is wrong with the boxes, from all of ``pairs`` together, or None when they are too few.

    A box's offset on an axis is taken as ``off + spread * place - behind * speed``: a fixed distance, one that grows
    from the middle outward, and what the room moved in the time a box is behind it. Least squares, and what lies far
    from the rest (a box compared with the wrong thing) loses its say. Where all things lie at one height, their places
    do not tell a fixed distance from a growing one; a spread makes the boxes larger too, so their size is asked as
    well. The recognizer sees one thing in one place wrong by the same amount again and again: looks within
    ``TOGETHER_S`` count as one in the errors given. Pixels and seconds.
    """
    import numpy as np

    rows, off = [], []
    for pair in pairs:
        if pair.speed is not None:
            for axis, by, place in offsets(pair):
                on_axis = (1, place / 100) if axis == 0 else (0, 0, 1, place / 100)
                rows.append((*on_axis, *[0] * (4 - len(on_axis)), -pair.speed[axis] / 10))
                off.append(by)
    if len(rows) < 30:
        return None
    looks = sorted({pair.at_s for pair in pairs})
    together = max(1.0, TOGETHER_S * len(looks) / max(TOGETHER_S, looks[-1] - looks[0]))
    # What the sizes say of the spread, as two more observations.
    said = [(axis, size - 1) for axis, size in enumerate(larger(pairs)) if size is not None]
    sizes = np.zeros((len(said), 5))
    sizes[range(len(said)), [1 + 2 * axis for axis, _size in said]] = 1 / (100 * SIZE_SAYS)
    told = np.array([size / SIZE_SAYS for _axis, size in said])
    rows, off, trust, noise = np.array(rows, float), np.array(off, float), np.ones(len(rows)), DEGREE
    for _ in range(30):
        weight = (trust / together) ** 0.5 / noise
        every, value = np.vstack([rows * weight[:, None], sizes]), np.concatenate([off * weight, told])
        found = np.linalg.lstsq(every, value, rcond=None)[0]
        left = off - rows @ found
        noise = max(0.5, 1.4826 * float(np.median(abs(left))))
        trust = np.clip(1 - (left / (4 * noise)) ** 2, 0, 1) ** 2
    error = np.sqrt(np.maximum(0, np.diag(np.linalg.pinv(every.T @ every))))
    unit = np.array([1, 1 / 100, 1, 1 / 100, 1 / 10])
    names = ("sideways", "spread_x", "updown", "spread_y", "behind_s")
    return {**dict(zip(names, map(float, found * unit))), "errors": dict(zip(names, map(float, error * unit))),
            "noise": noise, "values": len(off)}


class Travel:
    """How fast the room moves through the picture: each picture's move since the one before, by phase correlation."""

    def __init__(self):
        self.last, self.window, self.moves = None, None, []

    def picture(self, at_s, level):
        import cv2
        import numpy as np

        small = cv2.resize(level, MOVED, interpolation=cv2.INTER_AREA)
        small = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if self.window is None:
            self.window = cv2.createHanningWindow(MOVED, cv2.CV_32F)
        if self.last is not None and 0 < at_s - self.last[0] < APART_S:
            (right, down), sure = cv2.phaseCorrelate(self.last[1], small, self.window)
            if sure >= MOVED_SURE:
                self.moves.append((self.last[0], at_s, right * WIDE / MOVED[0], down * HIGH / MOVED[1]))
        self.last = at_s, small

    def speed(self, at_s):
        """Pixels a second, right and down, at a picture's time: over the moves before and after it, or None."""
        around = [move for move in self.moves if at_s in move[:2]]
        if len(around) != 2:
            return None
        seconds = sum(move[1] - move[0] for move in around)
        return sum(move[2] for move in around) / seconds, sum(move[3] for move in around) / seconds


class BoxCheck:
    """Looks at one picture after the other (``look``) and says at the end how well the boxes sit (``report``).

    ``detector`` finds the things (``detection.create_detector``). Of every picture only numbers are kept, and a small
    grey copy until the next has come.
    """

    def __init__(self, detector):
        self.detector, self.travel = detector, Travel()
        self.seen = []  # Of every picture: its time, our boxes, the things, how far it was turned.
        self.colours = []  # Of every picture with boxes, the colour of their lines.
        self.strength = None

    def find(self, picture):
        """Our boxes in ``picture``, at the strength our lines have shown so far; before there are any, at full strength
        and then at what the picture itself suggests."""
        if self.strength is not None:
            return boxes_in(picture, self.strength)
        found = boxes_in(picture)
        guess = None if found.boxes else strongest(picture)
        return found if guess is None or guess > 0.8 * FULL else boxes_in(picture, guess)

    def look(self, picture, at_s):
        """Take in one picture (BGR, any size of SteamVR's shape), taken at ``at_s`` seconds."""
        import cv2
        import numpy as np

        if picture.shape[:2] != (HIGH, WIDE):
            picture = cv2.resize(picture, (WIDE, HIGH), interpolation=cv2.INTER_AREA)
        found = self.find(picture)
        level = levelled(picture, found)
        colour = line_colour(level, found.boxes)
        if colour is not None:
            self.colours.append(colour)
            blue, green, red = np.median(self.colours[-50:], axis=0)
            if len(self.colours) >= 3:
                self.strength = max(FAINTEST, min(blue, green) - red)
        room = without_boxes(level, found)
        self.travel.picture(at_s, room)
        # Things are looked for where the panel is, and a little beyond it on either side.
        left = round((WIDE - PANEL) / 2 * 0.8)
        things = []
        for item in self.detector.detect(room[:, left:WIDE - left].copy(), 0.3).detections:
            x0, y0, x1, y1 = map(float, item.box_xyxy)
            things.append((item.label, item.confidence, (x0 + left, y0, x1 + left, y1)))
        self.seen.append((at_s, found.boxes, things, found.tilt))

    def pairs(self, wrong=None):
        """Every box that could be compared with its thing, in all pictures, and how well they match in all. ``wrong``
        is what is known to be wrong with the boxes (``matched``)."""
        found, well = [], 0.0
        for at_s, boxes, things, _tilt in self.seen:
            speed, things = self.travel.speed(at_s), [thing for thing in things if thing[1] >= SURE]
            for index, number, how_well in matched(boxes, things, speed, wrong):
                label, score, rect = things[number]
                found.append(Compared(at_s, tuple(boxes[index][:4]), rect, label, score, speed))
                well += how_well
        return found, well

    def judged(self):
        """All comparisons, and what is wrong with the boxes (``fitted``).

        A box that is late lies beside another thing while the head turns, or beside none. So several delays are tried,
        and the one under which most boxes have their thing is where the search for what is wrong begins.
        """
        nothing = dict.fromkeys(("sideways", "spread_x", "updown", "spread_y", "behind_s"), 0.0)
        wrong = max((dict(nothing, behind_s=late) for late in DELAYS_S), key=lambda guess: self.pairs(guess)[1])
        for _ in range(3):
            pairs, _well = self.pairs(wrong)
            fit = fitted(pairs)
            if fit is None:
                break
            wrong = fit
        return pairs, fit

    def report(self, alignment=None):
        """The numbers: what was seen, and how well the boxes sit. ``alignment`` is the run's own (``boxes.Alignment``);
        with it the report names one that would put the boxes where the things are."""
        import numpy as np

        pairs, fit = self.judged()
        boxes = [box for _at, found, _things, _tilt in self.seen for box in found]
        moving = [(pair, math.hypot(*pair.speed)) for pair in pairs if pair.speed is not None]
        # Things a wearer would expect a box on: well recognized, and not at the panel's edge.
        clear = boxed = 0
        for at_s, found, things, _tilt in self.seen:
            having = {number for _index, number, _well in matched(found, things, self.travel.speed(at_s), fit)}
            for number, (_label, score, rect) in enumerate(things):
                x, y = middle(rect)
                if score >= CLEAR and max(abs(x - WIDE / 2), abs(y - HIGH / 2)) < 0.8 * PANEL / 2:
                    clear, boxed = clear + 1, boxed + (number in having)
        report = {
            "pictures": len(self.seen), "pictures_with_boxes": sum(bool(found) for _at, found, *_rest in self.seen),
            "boxes": len(boxes), "clear_things": clear, "clear_things_with_a_box": boxed, "compared": len(pairs),
            "still": placed([pair for pair, speed in moving if speed < STILL]),
            "turning": placed([pair for pair, speed in moving if speed >= TURNING], fit),
            "places": places(pairs, fit), "fit": None if fit is None else in_degrees(fit),
            "size": {name: None if size is None else round(size, 3)
                     for name, size in zip(("wide", "high"), larger(pairs))},
            "line_colour_rgb": None if not self.colours else [
                round(float(part)) for part in np.median(self.colours, axis=0)[::-1]],
            "line_colour_drawn_rgb": list(LINE.line),
            "tilt_deg": quantiles([abs(tilt) for _at, found, _things, tilt in self.seen if found]),
            "pixels_per_degree": round(DEGREE, 3), "alignment": None, "comparisons": listed(pairs)}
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


def places(pairs, fit):
    """Three rows of three parts of the view: in each, how far the boxes are off sideways and up or down (degrees, the
    middle value, positive right and down), without what comes from the head's turning."""
    import numpy as np

    parts = [[([], []) for _across in range(3)] for _down in range(3)]
    for pair in pairs:
        if pair.speed is None:
            continue
        x, y = ((at - half) / (PANEL / 2) for at, half in zip(middle(pair.thing), (WIDE / 2, HIGH / 2)))
        part = parts[int(y > -1 / 3) + int(y > 1 / 3)][int(x > -1 / 3) + int(x > 1 / 3)]
        for axis, off, _place in offsets(pair):
            part[axis].append(off + (fit["behind_s"] * pair.speed[axis] if fit else 0.0))
    return [[{"values": len(x), "sideways_deg": round(float(np.median(x)) / DEGREE, 2) if x else None,
              "updown_deg": round(float(np.median(y)) / DEGREE, 2) if y else None} for x, y in row] for row in parts]


def listed(pairs):
    """The comparisons themselves, at most ``LISTED`` spread over the time, one line each: when (seconds from the
    first), the recognizer's name and score, the box, the thing (left, top, right, bottom) and the room's speed (right,
    down), in pixels of the level picture. With them the sums can be done anew without another look."""
    if not pairs:
        return []
    began, step = pairs[0].at_s, max(1, math.ceil(len(pairs) / LISTED))
    return [" ".join((f"{pair.at_s - began:.2f}", pair.label.replace(" ", "_"), f"{pair.score:.2f}",
                      *(f"{side:.1f}" for side in (*pair.box, *pair.thing)),
                      *(("-", "-") if pair.speed is None else (f"{part:.0f}" for part in pair.speed))))
            for pair in pairs[::step]]


def in_degrees(fit):
    """``fitted``'s numbers as reported: degrees near the middle, percent and milliseconds, each with its error and
    whether that is small enough to rely on it."""
    units = {"sideways": ("sideways_deg", 1 / DEGREE, 2), "updown": ("updown_deg", 1 / DEGREE, 2),
             "spread_x": ("spread_sideways_percent", 100, 1), "spread_y": ("spread_updown_percent", 100, 1),
             "behind_s": ("behind_ms", 1000, 0)}
    numbers = {name: {"value": round(fit[key] * unit, digits),
                      "error": round(fit["errors"][key] * unit, max(digits, 1)),
                      "known": fit["errors"][key] * unit <= KNOWN[name]}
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
    if fit is None:
        return [*said, "Too few comparisons to say what is wrong."]
    across, down = fit["sideways_deg"], fit["updown_deg"]
    if across["known"] and down["known"]:
        said.append(f"Straight ahead the boxes sit {sided(across['value'], 'far left', 'far right')} sideways, "
                    f"{sided(down['value'], 'high', 'low')} up and down.")
    else:
        said.append("Not enough was seen to say where the boxes sit straight ahead.")
    for name, way in (("spread_sideways_percent", "left and right"), ("spread_updown_percent", "upper and lower")):
        value = fit[name]["value"]
        far = "in place" if abs(value) < 1 else f"{abs(value):.0f} % too far {'out' if value > 0 else 'in'}"
        said.append(f"Toward the {way} edge they are {far}." if fit[name]["known"] else
                    f"Not enough was seen near the {way} edge to say how the boxes sit there.")
    said.append(f"When the head turns they are drawn about {max(0, fit['behind_ms']['value']):.0f} ms late."
                if fit["behind_ms"]["known"] else "The head turned too little to say how late they are.")
    return [*said, "The picture is one eye's: sideways that eye sees a box up to 2.4 degrees beside a far thing, the "
                   "other eye as much on the other side."]
