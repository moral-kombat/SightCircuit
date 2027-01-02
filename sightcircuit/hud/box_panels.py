"""A panel for each box (work-order item L51): which box stands on which, and when one needs a new picture.

Until now one panel, as wide as the view, held all boxes, and whenever a box had moved, faded or changed its number, the
whole of it was drawn again and handed to SteamVR as a copy: 21 to 30 times a second until session 7. The display driver
reported an error about once in 4,150 of these copies (E124), and the app ends its run at each (item L47).

But SteamVR can move a panel, make it larger or fainter without a new picture. So each box has a panel of its own, as large
as the box and its name. Its picture is drawn again only when it would look different:

* the box is new, or has another name;
* its number is another, and it has shown the old one for ``NUMBER_WAITS_NS``;
* it has become sure or unsure (its colour);
* its name stands elsewhere beside it;
* another box reaches into it, or no longer does, or by more than ``CROSSED_PX`` elsewhere: its line is magenta there;
* its picture would have to be drawn out by more than ``STRETCHED``. For ``STEADY_PX`` it is not drawn out at all.

For everything else ``BoxPanels`` says where each box's picture is to be: a few numbers in place of a megabyte. Of a box
whose thing rests it says so, too. The bridge knows where the headset was, and leaves the box where it stands in the room as
long as that is right: put in its place anew with every look it would tremble by as much as the looks differ. It draws
with ``box_neon`` and knows no frame, no thread and no clock. It is told when what it said did not get to the panels
(``forget``), and then draws every box anew.
"""
from collections import namedtuple

from . import box_neon
from .contract import BOX_ANOTHER, BOX_PLACED, BOX_RESTS, BOX_STAYS

__all__ = ("BoxOnPanel", "BoxPanels")

# One box as it is handed on: its slot (the number of its panel), where its picture is on the large panel the layout
# describes, in pixels and parts of them; how much of it is there, and how much of its green (``box_neon.greens``); how it
# comes to stand there (``contract.BOX_PLACED`` and the next three); and its new picture, or None when it keeps the one it has.
BoxOnPanel = namedtuple("BoxOnPanel", "slot rect alpha green how image")

STRETCHED = 0.1  # By so much more or less than it was drawn for: a letter 13 pixels high is then one pixel higher.
# A box that is wider than its picture by so little is put where the middles agree: each side is then off by half of it. Drawn
# out it would take its name along, which is often several times as wide: with a box of 16 pixels that trembles by one pixel
# the ends of "BOTTLE 87%" would go to and fro by seven.
STEADY_PX = 2.0
NUMBER_WAITS_NS = 2_000_000_000
CROSSED_PX, SIGN_PX = 12.0, 12.0
# A new place, or strength, is worth a word from so much on: a seventh of the width of a box's line, and two in a hundred.
MOVED_PX, LIT = 0.4, 0.02
MELTS = box_neon.SHADES // 2  # A colour on its way from unsure to sure is drawn half way, and where it ends.

# What one box's panel has: the picture's ``place`` is where it was on the large panel when it was drawn for the box at ``rect``.
Picture = namedtuple("Picture", "slot name text tail rect place placement corners plate crossed shade drawn_ns")


def drawn_out(rect, picture):
    """A function that says where a rectangle of ``picture`` is now that its box is at ``rect``, within ``STEADY_PX / 2``."""
    ways = []  # Across and down: from where, to where, and how much larger.
    for low, high, was, end in ((rect[at], rect[at + 2], picture.rect[at], picture.rect[at + 2]) for at in (0, 1)):
        off = ((high - low) - (end - was)) / 2
        off = min(max(off, -STEADY_PX / 2), STEADY_PX / 2)
        ways.append((was, low + off, (high - low - 2 * off) / (end - was)))
    return lambda box: tuple(to + (side - was) * larger for side, (was, to, larger) in zip(box, ways * 2))


def furthest(one, other):
    return max(abs(a - b) for a, b in zip(one, other))


class BoxPanels:
    """See the module. ``names`` gives the boxes the names that are written."""

    def __init__(self, config, names):
        self.config, self.names = config, names
        self.pictures = 0  # How many were drawn.
        self.forget()

    def forget(self):
        """No panel has a picture, as far as is known."""
        self.up = {}  # thing -> its Picture.
        self.said = {}  # thing -> the BoxOnPanel last handed on for it, without its picture.

    def crossing(self, things, placed, index):
        """The boxes in front of this one through which its line runs, and where they are."""
        x0, y0, x1, y1 = placed[index].rect
        found = {}
        for other in box_neon.in_front(placed, index):
            a0, b0, a1, b1 = placed[other].rect
            if a0 < x1 and x0 < a1 and b0 < y1 and y0 < b1 and not (x0 + 3 <= a0 and a1 <= x1 - 3 and y0 + 3 <= b0 and b1 <= y1 - 3):
                found[things[other]] = placed[other].rect
        return found

    def outdated(self, picture, box, rect, name, tail, crossed, shade, ends, now_ns):
        """Whether the box would look different from its ``picture``, drawn out to ``rect``."""
        if picture.name != name or picture.placement != box.placement or picture.corners != box_neon.free_corners(box):
            return True
        if picture.text != box.text and (not (tail and picture.tail) or now_ns - picture.drawn_ns >= NUMBER_WAITS_NS):
            return True
        if picture.shade != shade and (shade == ends or abs(shade - picture.shade) >= MELTS):
            return True
        now = drawn_out(rect, picture)
        size, drawn = ((box[2] - box[0], box[3] - box[1]) for box in (now(picture.rect), picture.rect))
        if any(abs(is_ / was - 1) > STRETCHED for is_, was in zip(size, drawn)):
            return True
        plate = now(picture.plate)
        if furthest(plate[:2], box.plate[:2]) > SIGN_PX and furthest(plate[2:], box.plate[2:]) > SIGN_PX:
            return True
        return crossed.keys() != picture.crossed.keys() or any(
            furthest(now(picture.crossed[other]), crossed[other]) > CROSSED_PX for other in crossed)

    def found_again(self, things, adrift):
        """The pictures of the things that are up, and what was said of them last. A new thing that has the name of one
        ``adrift`` is taken for it, and takes its box over: the head has turned by nobody knows how much, and for a moment the
        same thing would have two."""
        up, said = dict(self.up), dict(self.said)
        for thing in things:
            before = None if thing in up else next((other for other, _light in adrift if other in up and other.name == thing.name), None)
            if before is not None:
                up[thing], said[thing] = up.pop(before), said.pop(before)
        return up, said

    def boxes(self, shown, adrift, now_ns, fresh):
        """What to hand on at ``now_ns``: ``[BoxOnPanel]`` for ``shown`` (``box_glide.Shown``) and for those ``adrift``
        (``(thing, light)``; they stay where they are), from back to front, and what ``handed_on`` is to be given when it was.
        None when nothing has changed as far as can be seen, and it is not a result's own (``fresh``)."""
        names = self.names(shown.boxes)
        placed = box_neon.neon_layout(names, self.config, [thing.stood for thing in shown.things], shown.strengths,
                                      [thing.size for thing in shown.things])
        room = self.config.max_boxes - len(placed)
        up, before = self.found_again(shown.things, adrift)
        adrift = sorted((one for one in adrift if one[0] in up), key=lambda one: -one[0].seen_ns)[:max(0, room)]
        known = {*shown.things, *(thing for thing, _light in adrift)}
        up = {thing: picture for thing, picture in up.items() if thing in known}
        taken = {picture.slot for picture in up.values()}
        free = [slot for slot in range(self.config.max_boxes) if slot not in taken]
        out, said, drawn = [], {}, 0
        for index in box_neon.back_to_front((*placed, *(thing for thing, _light in adrift))):  # By their sizes, all of them.
            if index >= len(placed):
                thing, (_sure, there) = adrift[index - len(placed)]
                picture, alpha = up[thing], min(max(there, 1 / 255), 1.0)
                out.append(before[thing]._replace(alpha=alpha, green=box_neon.greens(picture.shade, alpha), how=BOX_STAYS))
                said[thing] = out[-1]
                continue
            thing, named, box, sides, rests, (sure, there) = (
                each[index] for each in (shown.things, names, placed, shown.sides, shown.rests, shown.lights))
            # As drawn, a tiny box is larger than its thing: then it is where it is drawn, and no picture is outdated as it is made.
            rect = sides if box.rect == named.box_xyxy else tuple(map(float, box.rect))
            shade, ends = (round(box_neon.SHADES * min(max(part, 0.0), 1.0)) for part in (sure, thing.light[0]))
            name, tail = named.label, box.text[-1:] == "%"  # Not the thing's own: a result may just be giving it another.
            crossed, picture, image = self.crossing(shown.things, placed, index), up.get(thing), None
            how = BOX_RESTS if rests else BOX_PLACED
            if picture is None or self.outdated(picture, box, rect, name, tail, crossed, shade, ends, now_ns):
                drawn, how = drawn + 1, BOX_ANOTHER if picture is None else BOX_PLACED
                image, place = box_neon.painted_alone(placed, index, self.config, shade)
                picture = up[thing] = Picture(free.pop(0) if picture is None else picture.slot, name, box.text, tail, box.rect, place, box.placement,
                                              box_neon.free_corners(box), box.plate, crossed, shade, now_ns)
            place, alpha = drawn_out(rect, picture)(picture.place), min(max(there, 1 / 255), 1.0)
            out.append(BoxOnPanel(picture.slot, place, alpha, box_neon.greens(picture.shade, alpha), how, image))
            said[thing] = out[-1]._replace(image=None)
        if not fresh and not drawn and said.keys() == self.said.keys() and all(
                furthest(one.rect, self.said[thing].rect) < MOVED_PX and abs(one.alpha - self.said[thing].alpha) < LIT
                for thing, one in said.items()):
            return None
        return out, (up, said, drawn, placed, shown.things)

    def handed_on(self, what):
        """What ``boxes`` gave is on its way to the panels."""
        up, said, drawn, placed, things = what
        self.up, self.said, self.pictures = up, said, self.pictures + drawn
        for thing, box in zip(things, placed):
            thing.stood, thing.size = box.placement, box.size
