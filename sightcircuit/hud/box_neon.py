"""The boxes as the app shows them: the window's light, drawn around things (work-order item L35).

The owner asked on 2026-12-23, when the app's window had its neon look: "Can the boxes them selves have some of this
theme", and, shown whole frames and corners alone, for "full frames, otherwise it gets confusing when the overlap,
maybe on overlapping linel goes magenta when they do?". ``draw_neon_boxes`` draws the boxes that
``box_render.draw_boxes`` draws, where it draws them, in that look. Step ``LIVE`` shows it; every other step draws the
plain boxes, as before. Like the plain renderer it takes names and rectangles in panel pixels and a
``BoxPanelConfig``, and nothing else: no frame, no scene image and no camera pixel can reach the panel through it. It
displays nothing; what it returns is an array.

What a box may cover, how small it may be and where a name goes are ``box_render``'s rules, and its ``layout`` decides
them here too. The drawing differs:

* **A box has all four sides, wherever it lies.** The plain look leaves a side on the panel's edge open, since the thing
  may go on beyond it. In the headset that looked broken: "A boxes look cut off at the bottom, like I see vertical lines
  down and no bottom uh, boundary on a lot of times" (the owner, 2026-12-24, E119).
* **An outline is the window's panel in the air.** A thin line of cyan light in a dark casing, with the panel's two cut
  corners, upper right and lower left. There the light gathers, as it does in the window: the slanted piece is a pixel
  wider with a pale thread in its middle, and the light goes over into the sides'. Nothing else changes along a line,
  neither its width nor its colour. A small box has less of this and a tiny one nothing.
* **A line that runs through another box is magenta there.** Of two boxes that overlap, the smaller stands in front:
  its frame stays whole in its own colour, and the larger one's line turns magenta where it passes through it. So each frame can
  be followed around, and a line of another colour inside it is not its own. Which is in front depends on the sizes
  alone: the detector's confidence changes from one result to the next, and the colours would change with it. (Two boxes
  of nearly the same size can still change places.)
* **A name is a small neon sign.** The window's tube letters (``app_look.TUBES``), in capitals, on dark glass cut like
  its buttons. They are taller than the plain look's small letters and stand on a lower plate, which touches its box's
  line and takes a little of its light. A name is cut short only when there is no room for all of it, and it stays on the
  side of its box where it stood in the picture before while it can (``stood``).
* **The strength of a match stands after its name**, where the caller gives it (``strengths``): "CAT 87%", in the same
  letters. Where there is no room for both it gives way before a letter of the name does (``box_render.name_drawn``).
* **A sure box is cyan, an unsure one white**, its name included (work-order item L40). The owner on 2026-12-24: "Maybe
  sure vs unsure can be a color instead of opacity?" and, shown violet, yellow and white, "White". ``painted`` is told
  which box is which, and while one becomes the other draws it in between (``mixed``); ``draw_neon_boxes`` draws every
  box as a sure one.
* **A box is solid, but for the moment in which it comes or goes** (``painted``). A pixel is ``(0, 0, 0, 0)`` or has its
  box's one alpha; no edge is softened, and the glow lies on the glass and in the casing, never over the room. How the
  headset reads a half-clear pixel is not known. As the runtime's documentation has it (the colour is not multiplied
  beforehand), it looks as drawn here; otherwise such a box is lighter for that moment, and still there.
* **No green, red or amber.** Nothing drawn is greener than it is blue, so that a green view can only be the fault it
  is a sign of (the wearer stops at once then); red is Stop's and amber the warnings'. The magenta is the window's. A
  half-clear cyan would look green before wood or cream paint, so while a box comes or goes it is bluer (``bluer``).

Everything is worked out here in whole numbers: a pixel is looked at in 25 places, and what is counted there mixes its
colour (``looks``, ``laid``). No library draws a line or a letter, no font is read, and the picture is the same on
every machine. Letters, signs and corners are kept once drawn (``prepare`` draws every letter before a run).
"""
from collections import namedtuple
from functools import lru_cache

from .app_look import GAP, OPEN, TUBES
from .box_render import Lettering, layout, within
from .contract import BOX_PANEL_CONFIG

__all__ = ("draw_neon_boxes", "in_front", "neon_layout", "painted", "painted_alone", "prepare")

# An outline's colours, as R, G, B: the line, the window's own two; the pale thread in a cut corner; the dark casing.
Light = namedtuple("Light", "line hot casing")
CYAN = Light((42, 240, 255), (205, 251, 255), (6, 38, 56))
MAGENTA = Light((255, 116, 223), (255, 214, 245), (46, 8, 48))  # Where it runs through another box.
WHITE = Light((222, 228, 234), (255, 255, 255), (34, 38, 44))
GLASS = (8, 18, 30)  # A name's plate.
# How a box is drawn: its line, and on its name's plate the letters and the rim. (A sure one's letters are so much paler
# than its line that ``box_check`` does not look for boxes in them: not while the pictures it gets show a line at more
# than three quarters of its drawn strength, over 150 of 198.)
Look = namedtuple("Look", "light ink rim")
SURE, UNSURE = Look(CYAN, (176, 248, 255), (20, 96, 116)), Look(WHITE, (244, 246, 250), (112, 120, 128))
SHADES = 8  # In so many steps one becomes the other.

UNIT = 10  # Points are in tenths of a pixel,
LOOKS = (1, 3, 5, 7, 9)  # and a pixel is looked at this far in, across and down.
SEEN = len(LOOKS) ** 2
HALF = SEEN // 2 + 1  # A pixel is drawn when more than half of it is.

# What is cut off a corner, in pixels, and how far its light runs along both sides and then fades. A small box has less:
# at most one part in so many of its shorter side.
CUT, RUN, FADE = (12, 7), (6, 8), (18, 4)
CUT_LEAST, THREAD_LEAST = 3, 4  # The least worth cutting; and there is pale light in a corner cut this deep.
THREAD, SHARE = 9, 6  # How far the thread reaches from its middle, and how much of its light the sides get, in tenths.

STEP = 18  # One step of the letters' grid, six of which are a letter's height, in tenths of a pixel.
TUBE = 2  # A letter's stroke, in pixels.
CAPITAL = 13  # A letter's height with its stroke.
WORD = 8  # How much further apart two words stand than two letters.
PAD_X, PAD_Y = 6, 3  # Glass beside a name, and above and below it.
PLATE_CUT = 5  # Less than would bring the rim up to a letter.
WARM = 60  # How much more green than blue a surface can have without a half-clear line looking green on it; oak has 45.
# On which of its edges a plate stands on its box's line, and how much of the line's light falls on the glass there, of
# 100, from the first row on.
STANDS = {"above": ("lower",), "above_right": ("lower",), "below": ("upper",), "below_right": ("upper",), "right": ("left",),
          "left": ("right",), "inside": ("upper", "left")}
FALLS = (24, 10, 3)
HALO = 4  # A letter's light ends within this many pixels of it.
# The light around a letter, widest first: how far from its middle line, in tenths, and how much of it, of 100.
GLOW = ((38, 8), (26, 9), (17, 12))
# Every character that can be written here but the space: what a label can hold, and what stands after a number.
LETTERS = {**TUBES, "_": (((0, 6), (4, 6)),),
           "%": (((1, 6), (5, 0)), ((0, 0), (2, 0), (2, 2), (0, 2), (0, 0)), ((4, 4), (6, 4), (6, 6), (4, 6), (4, 4)))}


def looks(layers, wide, high):
    """For each of ``layers``, how many of its 25 looks see each of ``wide`` x ``high`` pixels in it.

    A layer is ``(line, radius)`` pairs and sees what lies within a radius of its line. Lines are points in tenths of a
    pixel, a line of one point being a dot. Whole numbers only: the square of a distance is compared, times the square
    of the line's length.
    """
    import numpy as np

    across = np.array([[x * UNIT + part for x in range(wide) for part in LOOKS]], dtype=np.int64)
    down = np.array([[y * UNIT + part] for y in range(high) for part in LOOKS], dtype=np.int64)

    @lru_cache(maxsize=None)
    def away(start, end):
        dx, dy, px, py = end[0] - start[0], end[1] - start[1], across - start[0], down - start[1]
        length = max(1, dx * dx + dy * dy)
        along = px * dx + py * dy
        foot = np.clip(along, 0, length)
        return (px * px + py * py) * length - 2 * foot * along + foot * foot, length
    counts = []
    for layer in layers:
        seen = np.zeros((high * len(LOOKS), wide * len(LOOKS)), dtype=bool)
        for line, radius in layer:
            for start, end in zip(line, line[1:] or line):
                square, length = away(start, end)
                seen |= square <= radius * radius * length
        counts.append(seen.reshape(high, len(LOOKS), wide, len(LOOKS)).sum(axis=(1, 3)))
    return counts


def laid(colour, ground, part, whole):
    """``colour`` over ``ground``, ``part`` of ``whole`` of it, pixel by pixel: whole numbers, rounded."""
    return (ground * (whole - part[..., None]) + colour * part[..., None] + whole // 2) // whole


def flat(colour, high, wide):
    import numpy as np

    return np.full((high, wide, 3), colour, dtype=np.int64)


# ---- letters and signs ---------------------------------------------------------------------------------------------

def letter_points(line):
    """A letter's line in tenths of a pixel. What stands or lies in it is moved onto whole pixels, so that its stroke
    fills them and stays sharp."""
    points = [[round(x * STEP), round(y * STEP)] for x, y in line]
    for axis in (0, 1):
        for index in range(len(line) - 1):
            if line[index][axis] == line[index + 1][axis]:
                for point in points[index:index + 2]:
                    point[axis] = (point[axis] + UNIT // 2) // UNIT * UNIT
    return points


@lru_cache(maxsize=None)  # As many as there are characters.
def letter_lines(character):
    """``(lines, width)`` of a letter: its points within its own tile of light, and its width in pixels."""
    lines = [letter_points(line) for line in LETTERS[character]]
    edge = (HALO + TUBE // 2) * UNIT
    width = (max(x for line in lines for x, _y in line) + UNIT - 1) // UNIT + TUBE
    return [[(x + edge, y + edge) for x, y in line] for line in lines], width


@lru_cache(maxsize=None)
def letter(character):
    """A letter's stroke and the light around it, each as a count of looks, ``HALO`` pixels wider on every side."""
    lines, width = letter_lines(character)
    return looks([[(line, radius) for line in lines] for radius in (TUBE * UNIT // 2, *(reach for reach, _much in GLOW))],
                 width + 2 * HALO, CAPITAL + 2 * HALO)


def placed(text):
    """``(width, [(character, its left edge)])`` of a name, in whole pixels; spaced as the window's headings are."""
    at, letters, before = 0, [], None
    for character in text.upper():
        if character not in LETTERS:
            at, before = at + WORD, None
            continue
        if letters:
            nearer = 0 if before is None else OPEN.get(before, (0, 0))[1] + OPEN.get(character, (0, 0))[0]
            at += max(1, round((GAP - nearer) * STEP / UNIT) - TUBE)  # A dark pixel at least, between T and V too.
        letters.append((character, at))
        at, before = at + letter_lines(character)[1], character
    return max(1, at), letters


def lettering(config):
    """How names are written here, for ``box_render.layout`` to place them (after it has checked ``config``)."""
    def room(rect, opened):
        # A plate inside a box stands in its upper left corner; the slanted pieces of the two others reach further in
        # than the sides do, by one pixel less than is cut off.
        x0, y0, x1, y1 = within(rect, opened, config.outline_band_px)
        less = max(0, cut_off(rect) - 1)
        return x0, y0, x1 - less, y1 - less
    return Lettering(lambda text: placed(text)[0], PAD_X, CAPITAL + 2 * PAD_Y, room, whole_first=True)


def free_corners(box):
    """Whether the upper right and the lower left corner of a box's plate stand clear of the box. Such a corner is cut;
    one on the box's line is not, or the room would show between them."""
    (x0, y0, x1, y1), (left, upper, right, lower) = box.rect, box.plate
    return tuple(not (x0 <= x <= x1 and y0 <= y <= y1) for x, y in ((right, upper), (left, lower)))


@lru_cache(maxsize=256)
def sign(text, cut, stands, look=SURE):
    """A name's plate: ``(drawn, colour)``. ``cut`` says of its upper right and of its lower left corner whether it is cut
    off, and ``stands`` names the edges that touch its box's line and are lit by it."""
    import numpy as np

    width, letters = placed(text)
    high, wide = CAPITAL + 2 * PAD_Y, width + 2 * PAD_X
    layers = np.zeros((1 + len(GLOW), high + 2 * HALO, wide + 2 * HALO), dtype=np.int64)
    for character, at in letters:
        tiles = np.stack(letter(character))
        spot = layers[:, PAD_Y:PAD_Y + tiles.shape[1], PAD_X + at:PAD_X + at + tiles.shape[2]]
        np.maximum(spot, tiles, out=spot)
    stroke, *glow = layers[:, HALO:HALO + high, HALO:HALO + wide]
    down, across = np.mgrid[0:high, 0:wide]
    edges = {"upper": down, "lower": high - 1 - down, "left": across, "right": wide - 1 - across}  # How far a pixel is in.
    drawn, rim = np.ones((high, wide), dtype=bool), np.zeros((high, wide), dtype=bool)
    for name, away in edges.items():
        rim |= (away == 0) & (name not in stands)
    for is_cut, sides in zip(cut, (("upper", "right"), ("lower", "left"))):
        if is_cut:
            away = edges[sides[0]] + edges[sides[1]]
            drawn &= away >= PLATE_CUT
            rim |= away - PLATE_CUT < 2
    colour = flat(GLASS, high, wide)
    colour[rim] = look.rim
    for name in stands:
        falls = np.array((*FALLS, 0))[np.minimum(edges[name], len(FALLS))]
        colour = laid(look.light.line, colour, falls, 100)
    for light, (_reach, much) in zip(glow, GLOW):
        colour = laid(look.light.line, colour, light * much, SEEN * 100)
    return drawn, laid(look.ink, colour, stroke, SEEN).astype(np.uint8)


# ---- outlines ------------------------------------------------------------------------------------------------------

def cut_off(rect):
    """How many pixels are cut off a box's upper right and lower left corner; 0 on a tiny box."""
    x0, y0, x1, y1 = rect
    cut = part_of(CUT, min(x1 - x0, y1 - y0))
    return cut if cut >= CUT_LEAST else 0


def part_of(size, short):
    """``(most, part)``: ``most`` pixels, or one part in ``part`` of a box's shorter side if that is less."""
    return min(size[0], short // size[1])


@lru_cache(maxsize=256)
def cut_corner(cut, run, fade, line, casing, light):
    """A cut corner with its light, as the upper left one: ``(drawn, colour)``. ``cut`` pixels are gone from both sides.
    The line, ``line`` pixels in a casing of ``casing`` on either hand, turns there at 45 degrees, a pixel wider; from
    there its light runs on for ``run`` pixels and has gone over into the side's own after ``fade`` more."""
    import numpy as np

    band = line + 2 * casing
    reach = cut + band + run + fade
    middle, end = band * UNIT // 2, (reach + band) * UNIT
    # The slanted piece's middle line runs half its width inside the cut: times the square root of 2, along a side.
    turn = cut * UNIT + (band + 1) * UNIT * 99 // 140 - middle
    sides, slant = ([(middle, end), (middle, turn)], [(turn, middle), (end, middle)]), [(middle, turn), (turn, middle)]
    drawn, bright, slanted, thread = looks((
        [(side, band * UNIT // 2) for side in sides] + [(slant, (band + 1) * UNIT // 2)],
        [(side, line * UNIT // 2) for side in sides] + [(slant, (line + 1) * UNIT // 2)],
        [(slant, (line + 1) * UNIT // 2)], [(slant, THREAD)] if cut >= THREAD_LEAST else []), reach, reach)
    down, across = np.mgrid[0:reach, 0:reach]
    left = np.clip(reach - np.maximum(down, across), 0, fade) if cut >= THREAD_LEAST else np.zeros_like(down)
    colour = laid(light.hot, flat(light.line, reach, reach), left * SHARE, UNIT * max(1, fade))
    colour = laid(light.line, colour, slanted, SEEN)  # The thread has the line's own colour on either hand.
    colour = laid(light.hot, colour, thread, SEEN)
    return drawn >= HALF, laid(colour, flat(light.casing, reach, reach), bright, SEEN).astype(np.uint8)


def neon_layout(boxes, config, stood=(), strengths=(), sizes=()):
    """``box_render.layout`` for this look: one ``BoxLayout`` per box, with the room these names need. The line and the
    letters are made for the program's own panel, and any other is refused. ``strengths`` has for each box how strong its
    match is, in per cent, to be written after its name. ``stood`` and ``sizes`` are the picture before's."""
    if config != BOX_PANEL_CONFIG:
        raise ValueError("box_panel_config_invalid")
    return layout(boxes, config, lettering, closed=True, stood=stood, sizes=sizes,
                  tails=tuple(f" {strength}%" for strength in strengths))


def bluer(colour, alpha):
    """``colour`` as it is drawn at this ``alpha``: the more of the room shows through, the less green is in it.

    Wood, cardboard and cream paint have more green than blue in them. Before them a half-clear cyan is seen as a pale
    green, the colour of the fault at which the wearer stops. With this much taken out, green is not the strongest colour
    anywhere before a surface that has at most ``WARM`` more green than blue, unless the surface itself is more green
    than red. A solid colour stays what it is, and so does one that has more red than green."""
    import numpy as np

    colour = np.array(colour, dtype=np.int64)
    red, green, blue = colour[..., 0], colour[..., 1], colour[..., 2]
    colour[..., 1] = np.minimum(green, np.maximum(red, blue - (WARM * (255 - alpha) + alpha - 1) // alpha))
    return colour


def put(image, tile, x0, y0, alpha, right=False, bottom=False):
    """``tile``'s drawn pixels onto ``image`` at ``x0``, ``y0``: mirrored where it is a corner on the right or below."""
    drawn, colour = (part[::-1 if bottom else 1, ::-1 if right else 1] for part in tile)
    spot = image[y0:y0 + drawn.shape[0], x0:x0 + drawn.shape[1]]
    spot[drawn, :3], spot[drawn, 3] = bluer(colour[drawn], alpha), alpha


def outline(image, box, config, light, alpha=255):
    """Draw one box's outline: its four sides, each up to the next side or a cut corner's light, then those corners."""
    x0, y0, x1, y1 = box.rect
    short, cut = min(x1 - x0, y1 - y0), cut_off(box.rect)
    # A cut corner's tile, light and all, and how far it reaches along its two sides; nothing where nothing is cut.
    corner = cut and cut_corner(cut, part_of(RUN, short), part_of(FADE, short), config.outline_px, config.casing_px, light)
    reach = len(corner[0]) if corner else 0
    for inset, thick, colour in ((0, config.outline_band_px, light.casing), (config.casing_px, config.outline_px, light.line)):
        colour = (*bluer(colour, alpha), alpha)
        for a, b, c, d in ((x0 + inset, y0 + inset, x1 - (reach or inset), y0 + inset + thick),
                           (x1 - inset - thick, y0 + (reach or inset), x1 - inset, y1 - inset),
                           (x0 + (reach or inset), y1 - inset - thick, x1 - inset, y1 - inset),
                           (x0 + inset, y0 + inset, x0 + inset + thick, y1 - (reach or inset))):
            image[b:d, a:c] = colour
    if corner:
        put(image, corner, x1 - reach, y0, alpha, right=True)
        put(image, corner, x0, y1 - reach, alpha, bottom=True)


def back_to_front(boxes):
    """The places of ``boxes`` in the order their outlines are drawn: a larger one lies behind a smaller, by what they count
    as (``box_render.counts_as``; whatever has a ``size`` will do), and of two as large the later one behind the earlier."""
    return sorted(range(len(boxes)), key=lambda index: (boxes[index].size, index), reverse=True)


def draw_through(image, box, front, config, alpha):
    """Draw ``box``'s line in magenta where it runs through any box of ``front``, whose cut corners are not part of it."""
    import numpy as np

    x0, y0, x1, y1 = box.rect
    front = [other for other in front if other.rect[0] < x1 and x0 < other.rect[2] and other.rect[1] < y1 and y0 < other.rect[3]]
    if not front:
        return
    line = np.zeros_like(image)
    outline(line, box, config, MAGENTA, alpha)
    for other in front:
        x0, y0, x1, y1 = other.rect
        spot, through = image[y0:y1, x0:x1], line[y0:y1, x0:x1]
        inside = through[..., 3] > 0
        cut = cut_off(other.rect)
        inside[:cut, x1 - x0 - cut:] &= np.add.outer(np.arange(cut), np.arange(cut)[::-1]) >= cut
        inside[y1 - y0 - cut:, :cut] &= np.add.outer(np.arange(cut)[::-1], np.arange(cut)) >= cut
        spot[inside] = through[inside]


def draw_neon_boxes(boxes, config):
    """An RGBA image (``height_px`` x ``width_px`` x 4, ``uint8``, read-only) of ``boxes`` on the panel of ``config``, in
    the app's look. ``boxes`` is as ``box_render.layout`` takes them. Deliberately takes no scene image."""
    return painted(neon_layout(boxes, config), config)


@lru_cache(maxsize=None)  # As many as there are shades.
def mixed(shade):
    """The look ``shade`` steps of ``SHADES`` on the way from an unsure box to a sure one."""
    def between(unsure, sure):
        if isinstance(sure, tuple) and isinstance(sure[0], tuple):
            return Light(*map(between, unsure, sure))
        return tuple((old * (SHADES - shade) + new * shade + SHADES // 2) // SHADES for old, new in zip(unsure, sure))
    return Look(*map(between, UNSURE, SURE))


def painted(boxes, config, lights=None):
    """The image of ``draw_neon_boxes`` for boxes already laid out by ``neon_layout``. ``lights`` has for each box its
    colour, from 0 for an unsure one to 1 for a sure one, and how much of it is there, 0 to 1 (``box_glide.Shown``);
    without it every box is sure and solid."""
    import numpy as np

    image = np.zeros((config.height_px, config.width_px, 4), dtype=np.uint8)
    lights = [[min(max(part, 0.0), 1.0) for part in light] for light in lights or ((1.0, 1.0),) * len(boxes)]
    shown = [(mixed(round(SHADES * sure)), max(1, round(255 * there))) for sure, there in lights]
    order = back_to_front(boxes)
    for place, index in enumerate(order):
        box, (look, alpha) = boxes[index], shown[index]
        outline(image, box, config, look.light, alpha)
        draw_through(image, box, [boxes[other] for other in order[place + 1:]], config, alpha)
    for box, (look, alpha) in reversed(list(zip(boxes, shown))):
        put(image, sign(box.text, free_corners(box), STANDS[box.placement], look), *box.plate[:2], alpha)
    image.flags.writeable = False
    return image


def in_front(boxes, index):
    """The places of those of ``boxes`` that stand in front of the one at ``index``: its line is magenta where it runs
    through one of them."""
    order = back_to_front(boxes)
    return order[order.index(index) + 1:]


def painted_alone(boxes, index, config, shade):
    """One of ``boxes`` (``neon_layout``) as ``painted`` draws it, solid and ``shade`` steps of ``SHADES`` on the way to a
    sure one, and nothing of the others: ``(image, (left, top, right, bottom))``, as large as the box and its name with a
    clear pixel around them, and where that is on the panel, or beside it. (Without that pixel the outermost line would end
    with the picture, and not go over into the room as it does inside a larger one.) Where a picture as wide or as high as
    the panel leaves no room for it there is none. For a box with a panel of its own (``box_panels``)."""
    import numpy as np

    box, look = boxes[index], mixed(shade)
    image = np.zeros((config.height_px, config.width_px, 4), dtype=np.uint8)
    outline(image, box, config, look.light)
    draw_through(image, box, [boxes[other] for other in in_front(boxes, index)], config, 255)
    put(image, sign(box.text, free_corners(box), STANDS[box.placement], look), *box.plate[:2], 255)
    left, top, right, bottom = (pick(ends) for pick, ends in zip((min, min, max, max), zip(box.rect, box.plate)))
    beside, above = int(right - left + 2 <= config.width_px), int(bottom - top + 2 <= config.height_px)
    return (np.pad(image[top:bottom, left:right], ((above, above), (beside, beside), (0, 0))),
            (left - beside, top - above, right + beside, bottom + above))


def greens(shade, alpha):
    """How much of its green a box that is ``alpha`` there keeps, as a part: as much as ``bluer`` leaves its line."""
    line = mixed(shade).light.line
    return float(bluer(line, max(1, round(255 * alpha)))[1]) / line[1]


def prepare():
    """Draw every letter once, so that no name's first box waits for its own."""
    for character in LETTERS:
        letter(character)
