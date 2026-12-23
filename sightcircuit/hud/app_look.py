"""The app window's look and feel (work-order items L33 and L34): a neon instrument, drawn from shapes.

The owner asked for "some cyberpunk theming" on 2026-12-23, on seeing it for
something "less clunky", with a "feel" that goes "beyond the font color", and
then for as little as possible "when the app is running". So the look is built
from light, glass and movement, not from colour alone:

* **Tube letters.** Headings and the clock are bent neon tubes (``TUBES``):
  lines on a grid six high, their round corners cut at 45 degrees, drawn here
  for this project. No font file, no image, and nothing from any other work.
* **Glass.** A button is dark glass with a lit edge, in one of two widths
  (``ROLE_WIDTH``). Only Stop is solid, red and as wide as the page.
* **A button is a circuit that closes.** For a moment after it appears it
  cannot be pressed: its outline is open at the two cut corners and it fills
  with light, so that a wait looks like a wait. When it can be pressed its
  corners close and light up. Pointed at, the whole glass is lit.
* **One instrument.** A strip of readings, a framed panel with a dial on its
  left, the buttons below, in the same places from page to page; a notice's
  page alone has no dial and a taller panel. Panel and buttons have the same
  two cut corners. The panel's light says how things stand (``MOODS``), always
  beside words that say it too. Red is Stop's alone.
* **Quiet while it runs.** The strip, the frame and the floor are gone then
  (``bare``): the dial, one line and Stop, on near-black. Only a warning comes
  back, large, and the dial takes its colour.
* **Movement with a purpose, and short.** A page's parts arrive within
  ``ARRIVE_MS``; the ring moves because time does. While the boxes are on,
  nothing moves but the clock and its ring, once a second.

It has to be read through a headset, so the look never costs legibility:
every text keeps a contrast of at least 7 to 1 on its ground, a button that
cannot be pressed yet at least 4.5 to 1 for its words and 3 to 1 for its edge
(``tests/test_app_look.py`` computes and measures them), no line of the page
runs behind a text but the ends of a long last line, and the texts have four
sizes, the buttons two more.

It has to be cheap, too: it is painted without a graphics chip on a headset
that gets hot. Wide smoothed lines cost the most by far, so the light around a
line is no line: it is a few layers of whole pixels (``light``), worked out
once for each letter and frame, and kept.

The colours, letters and sizes are here; ``shapes`` makes the widgets, with Qt
passed in so that importing this module needs none.
"""
from functools import lru_cache
import math
from types import SimpleNamespace

NIGHT, DUSK = "#07060f", "#120a24"  # The ground: near-black, a little violet towards the bottom.
CYAN, MAGENTA, RED, AMBER = "#2af0ff", "#ff74df", "#ff4766", "#ffd166"
TEXT, SOFT, UNLIT = "#eefbff", "#b9c6dd", "#95a1bf"
GLASS = "#0a0814"  # The panel's and the buttons' glass before any light falls on it.
STOP_GLASS = ("#a80f27", "#84091c")  # Stop's, from its upper to its lower edge: ``TEXT`` is 7 to 1 on all of it.
# What a page's light says: all is well; something is wrong or needs the wearer first; or nothing goes on that asks for
# them (the boxes are on, the headset came off, nothing was started). Red is Stop's alone.
CALM, HEED, QUIET = MOODS = ("calm", "heed", "quiet")
MOOD_COLOUR = {CALM: CYAN, HEED: AMBER, QUIET: SOFT}

# Four text sizes, in body-text heights.
SMALL, BODY, QUESTION, HEADING = 0.77, 1.0, 1.54, 2.46
PITCH, PITCH_QUESTION = 1.38, 1.2  # From line to line, in the text's own height.

# Each button's part on its page: the one that goes on, that one beside a notice (which needs the page's room), Stop,
# and the others. Widths and heights in body-text heights; Stop is as wide as the page.
GO, NEXT, STOP, OTHER = ROLES = ("go", "next", "stop", "other")
ROLE_COLOUR = {GO: CYAN, NEXT: CYAN, STOP: RED, OTHER: MAGENTA}
ROLE_HEIGHT = {GO: 3.2, NEXT: 2.6, STOP: 6.03, OTHER: 2.6}
ROLE_WIDTH = {GO: 21.5, NEXT: 21.5, STOP: None, OTHER: 12.3}
ROLE_TEXT = {GO: 1.15, NEXT: 1.15, STOP: 2.35, OTHER: 1.0}
CUT = 0.72  # The corners cut off a button and, twice as large, off the panel.
HAIR, EDGE, ACCENT = 0.045, 0.085, 0.13  # Three weights of line: a quiet frame, a lit edge, a lit corner.
REACH = 0.3  # How far light reaches from a frame, a button and the ring. A heading and a text begin this far in.
# How much of its colour, of 255, lies on glass where it is brightest: on a button that can be pressed, on one that
# cannot yet, and on the panel. Then on the edge of a button that cannot be pressed yet, at least 3 to 1 on its ground;
# and at the front of the light that fills such a button, where its words, in ``UNLIT``, still stand at 4.5 to 1.
GLASS_LIT, GLASS_UNLIT, GLASS_PANEL, EDGE_UNLIT = 56, 18, 23, 175
FILL = {GO: 38, NEXT: 38, STOP: 72, OTHER: 55}
DIAL, DIAL_ALONE = 11.0, 13.0  # The dial's width beside a page's texts, and where it stands alone.
LEGEND, LEGEND_ABOVE = 0.76, 0.29  # Its small words: their height; their top above its middle, in the ring's width.
HORIZON = 0.7  # Where the floor of faint lines begins, down the page; it is drawn at the page's sides only.
GRID_STRENGTH = 26  # Of 255.
# The layers of light around a line, widest first: how far each reaches, as a part of the whole; its strength of 255.
GLOW_STEPS = ((1.0, 5), (0.8, 7), (0.62, 10), (0.45, 14), (0.29, 19), (0.14, 26))
ARRIVE_MS = 180  # A page's parts are there after this long.

# The letters: lines through points on a grid six high, right and down from the upper left corner. What is round in a
# letter has its corners cut at 45 degrees; what is square in it stays square, so that D cannot be taken for O or 0, B
# for 8, or 5 for S. (O and 0 differ only in width; they never stand in one text.) A line of one point is a dot.
_RING = ((1.2, 0), (3.4, 0), (4.6, 1.2), (4.6, 4.8), (3.4, 6), (1.2, 6), (0, 4.8), (0, 1.2), (1.2, 0))
TUBES = {
    "A": (((0, 6), (0, 1.8), (1.8, 0), (2.8, 0), (4.6, 1.8), (4.6, 6)), ((0.2, 3.8), (4.4, 3.8))),
    "B": (((0.2, 2.9), (3, 2.9), (4, 1.9), (4, 1), (3, 0), (0, 0), (0, 6), (3.1, 6), (4.3, 4.8), (4.3, 4.2),
           (3, 2.9)),),
    "C": (((4.2, 1.2), (3, 0), (1.2, 0), (0, 1.2), (0, 4.8), (1.2, 6), (3, 6), (4.2, 4.8)),),
    "D": (((0, 0), (2.8, 0), (4.4, 1.6), (4.4, 4.4), (2.8, 6), (0, 6), (0, 0)),),
    "E": (((3.7, 0), (0, 0), (0, 6), (3.7, 6)), ((0.2, 2.9), (3.1, 2.9))),
    "F": (((3.7, 0), (0, 0), (0, 6)), ((0.2, 3), (3.1, 3))),
    "G": (((4.4, 1.2), (3.2, 0), (1.2, 0), (0, 1.2), (0, 4.8), (1.2, 6), (3.2, 6), (4.4, 4.8), (4.4, 3.2),
           (2.6, 3.2)),),
    "H": (((0, 0), (0, 6)), ((4.3, 0), (4.3, 6)), ((0.2, 2.9), (4.1, 2.9))),
    "I": (((0, 0), (0, 6)),),
    "J": (((3.4, 0), (3.4, 4.8), (2.2, 6), (1.2, 6), (0, 4.8)),),
    "K": (((0, 0), (0, 6)), ((4, 0), (1, 3), (4, 6)), ((0.2, 3), (1, 3))),
    "L": (((0, 0), (0, 6), (3.5, 6)),),
    "M": (((0, 6), (0, 0), (2.6, 3.2), (5.2, 0), (5.2, 6)),),
    "N": (((0, 6), (0, 0), (4.4, 6), (4.4, 0)),),
    "O": (_RING,),
    "P": (((0, 6), (0, 0), (3, 0), (4.1, 1.1), (4.1, 2.4), (3, 3.5), (0.2, 3.5)),),
    "Q": (_RING, ((2.9, 4.3), (4.6, 6))),
    "R": (((0, 6), (0, 0), (3, 0), (4.1, 1.1), (4.1, 2.3), (3, 3.4), (0.2, 3.4)), ((1.8, 3.5), (4.3, 6))),
    "S": (((4, 1.2), (2.8, 0), (1.2, 0), (0, 1.2), (0, 1.7), (1.2, 2.9), (2.8, 2.9), (4, 4.1), (4, 4.8), (2.8, 6),
           (1.2, 6), (0, 4.8)),),
    "T": (((0, 0), (4.4, 0)), ((2.2, 0.2), (2.2, 6))),
    "U": (((0, 0), (0, 4.8), (1.2, 6), (3.2, 6), (4.4, 4.8), (4.4, 0)),),
    "V": (((0, 0), (2.3, 6), (4.6, 0)),),
    "W": (((0, 0), (1.5, 6), (3.1, 1.6), (4.7, 6), (6.2, 0)),),
    "X": (((0, 0), (4.4, 6)), ((4.4, 0), (0, 6))),
    "Y": (((0, 0), (2.2, 2.9), (4.4, 0)), ((2.2, 2.9), (2.2, 6))),
    "Z": (((0, 0), (4.2, 0), (0, 6), (4.2, 6)),),
    "0": (((1.4, 0), (2.6, 0), (4, 1.4), (4, 4.6), (2.6, 6), (1.4, 6), (0, 4.6), (0, 1.4), (1.4, 0)),),
    "1": (((0.8, 1.4), (2.2, 0), (2.2, 5.8)), ((0.7, 6), (3.7, 6))),
    "2": (((0, 1.2), (1.2, 0), (2.8, 0), (4, 1.2), (4, 2), (0, 6), (4, 6)),),
    "3": (((0, 1.2), (1.2, 0), (2.7, 0), (3.8, 1.1), (3.8, 1.8), (2.7, 2.9), (1.5, 2.9)),
          ((2.7, 2.9), (4, 4.2), (4, 4.8), (2.8, 6), (1.2, 6), (0, 4.8))),
    "4": (((3, 6), (3, 0), (0, 4.2), (4, 4.2)),),
    "5": (((3.7, 0), (0.2, 0), (0.2, 2.6), (2.8, 2.6), (4, 3.8), (4, 4.8), (2.8, 6), (1.2, 6), (0, 4.8)),),
    "6": (((3.8, 1.1), (2.7, 0), (1.2, 0), (0, 1.2), (0, 4.8), (1.2, 6), (2.8, 6), (4, 4.8), (4, 3.7), (2.8, 2.5),
           (0.2, 2.5)),),
    "7": (((0, 0), (4, 0), (1.4, 6)),),
    "8": (((2.8, 2.9), (3.8, 1.9), (3.8, 1), (2.8, 0), (1.2, 0), (0.2, 1), (0.2, 1.9), (1.2, 2.9), (0, 4.1), (0, 4.8),
           (1.2, 6), (2.8, 6), (4, 4.8), (4, 4.1), (2.8, 2.9)), ((1.2, 2.9), (2.8, 2.9))),
    "9": (((0.2, 4.9), (1.3, 6), (2.8, 6), (4, 4.8), (4, 1.2), (2.8, 0), (1.2, 0), (0, 1.2), (0, 2.3), (1.2, 3.5),
           (3.8, 3.5)),),
    ":": (((0, 1.7),), ((0, 4.3),)),
    "-": (((0.5, 3), (3.5, 3)),),
}
GRID_HIGH = 6
SPACE, GAP = 2.4, 2.1  # A space, and the room between two letters.
# Every letter is as wide as it is drawn, and every digit four, so a clock stands still.
WIDTHS = {**{character: max(x for line in lines for x, _ in line) for character, lines in TUBES.items()},
          **dict.fromkeys("0123456789", 4)}
# How much nearer the next letter comes on a letter's left and right where that side is open. A digit's never is.
OPEN = {"A": (0.25, 0.25), "C": (0, 0.2), "E": (0, 0.2), "F": (0, 0.45), "J": (0.4, 0), "K": (0, 0.3), "L": (0, 0.6),
        "P": (0, 0.3), "R": (0, 0.15), "S": (0.1, 0.1), "T": (0.35, 0.35), "V": (0.5, 0.5), "W": (0.4, 0.4),
        "X": (0.3, 0.3), "Y": (0.5, 0.5), "Z": (0.2, 0.2)}
TUBE = 0.98  # How wide a tube is, in grid steps.
# A tube from its edge inward: how much of its width; how much of its colour, of 255, is left there; how white it is.
TUBE_STEPS = ((1.04, 150, 0), (0.84, 255, 60), (0.58, 255, 255))
SLIM = 0.64  # A symbol's tube against a letter's: it is drawn larger, and is to stand behind the heading.
BEND, JOIN = 0.55, 0.18  # How round a tube is where it turns a little, as at a cut corner, and where it turns sharply.

# What the dial shows when it shows no time: drawn on the letters' grid, about its middle. ``look`` is the panel's own
# frame, small, around something seen.
SYMBOLS = {
    "look": (((-1, 1.9), (-1, 0), (0.9, 0)), ((3.1, 0), (3.8, 0), (5, 1.2), (5, 1.9)), ((5, 4.1), (5, 6), (3.1, 6)),
             ((0.9, 6), (0.2, 6), (-1, 4.8), (-1, 4.1)), ((2, 3),)),
    "ask": (((0.1, 1.3), (1.4, 0), (2.7, 0), (4, 1.3), (4, 1.9), (2, 3.9), (2, 4.1)), ((2, 5.9),)),
    "done": (((-0.6, 3), (1.3, 4.9), (4.8, 1.4)),),
    "heed": (((2, 0), (2, 3.9)), ((2, 5.9),)),
    "idle": (((0.3, 3), (3.7, 3)),),
}


def placed(text):
    """``(width, [(character, where it begins)])`` of a heading on the letters' grid, without what has no shape."""
    at, letters, before = 0.0, [], None
    for character in text:
        if character == " ":
            at, before = at + SPACE, None
        elif character in TUBES:
            if letters:
                at += GAP
            if before is not None:
                at -= OPEN.get(before, (0, 0))[1] + OPEN.get(character, (0, 0))[0]
            letters.append((character, at))
            at, before = at + WIDTHS[character], character
    return (at if letters else 0.0), letters


def contrast(first, second):
    """The contrast ratio of two ``#rrggbb`` colours, 1 to 21 (WCAG's relative luminance)."""
    def luminance(colour):
        parts = [int(colour[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        red, green, blue = (part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts)
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def over(colour, ground, strength):
    """``colour`` at ``strength`` of 255 laid over ``ground``, as ``#rrggbb``."""
    pairs = ((int(colour[index:index + 2], 16), int(ground[index:index + 2], 16)) for index in (1, 3, 5))
    return "#" + "".join(f"{round((top * strength + under * (255 - strength)) / 255):02x}" for top, under in pairs)


def eased(part):
    """A movement's way at ``part`` of its time, both 0 to 1: fast at first, then settling."""
    return 1 - (1 - min(1.0, max(0.0, part))) ** 3


def marks(seconds):
    """Where the marks of a ring of ``seconds`` stand, 0 to 1: one for each second, 5 or 10 seconds, minute or 5
    minutes, twelve at most, so that they can be counted and the ring is not taken for a clock on the wall."""
    step = next((step for step in (1, 5, 10, 60) if seconds <= 12 * step), 300)
    return tuple(at * step / seconds for at in range(int((seconds - 1) // step) + 1)) if seconds > 0 else ()


def small(unit, smallest):
    """The smallest type of a page whose body text is ``unit`` pixels."""
    return max(smallest, round(unit * SMALL))


def style_sheet(unit, smallest):
    """The texts' sizes and colours for a body text of ``unit`` pixels; the shapes are painted, not styled. The texts
    of a page may be set smaller by the page itself, so that they fit (``app_window``'s ``fit_page``)."""
    return (f"QWidget {{ background: transparent; color: {TEXT}; font-size: {unit}px; }}"
            f"QLabel#big {{ font-size: {round(unit * QUESTION)}px; font-weight: 600; }}"
            f"QLabel#small {{ color: {SOFT}; }}"
            f"QLabel#hint {{ font-size: {small(unit, smallest)}px; color: {SOFT}; }}"
            f"QLabel#line {{ color: {CYAN}; }}"
            f"QLabel#line[warning=\"true\"] {{ color: {AMBER}; font-weight: bold; }}"
            f"QLabel#tagline {{ color: {MAGENTA}; }}"
            f"QScrollBar:vertical {{ background: {DUSK}; width: {max(10, unit)}px; }}"
            f"QScrollBar::handle:vertical {{ background: {CYAN}; min-height: {unit * 2}px; }}"
            f"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}")


def shapes(QtCore, QtGui, QtWidgets, PointerButton):
    """The look's widgets for this Qt: ``Heading``, ``Dial``, ``Prose``, ``NeonButton``, ``Strip`` and ``Panel``; and
    ``painted`` and ``paint_ground`` for the page that holds them."""
    Qt = QtCore.Qt
    Policy = QtWidgets.QSizePolicy.Policy
    Smooth = QtGui.QPainter.RenderHint.Antialiasing
    Point = QtCore.QPointF

    def tint(colour, strength):
        value = QtGui.QColor(colour)
        value.setAlpha(max(0, min(255, round(strength))))
        return value

    def pen(colour, width, cap=Qt.PenCapStyle.RoundCap):
        return QtGui.QPen(QtGui.QColor(colour), width, Qt.PenStyle.SolidLine, cap, Qt.PenJoinStyle.RoundJoin)

    def blend(start, end, *stops):
        """A brush that goes from ``start`` to ``end`` through ``stops``, each ``(where, colour)``."""
        brush = QtGui.QLinearGradient(start, end)
        for where, colour in stops:
            brush.setColorAt(where, QtGui.QColor(colour))
        return QtGui.QBrush(brush)

    def lines_path(*lines):
        path = QtGui.QPainterPath()
        for line in lines:
            path.addPolygon(QtGui.QPolygonF([Point(x, y) for x, y in line]))
        return path

    def type_of(widget):
        """The widget's font as the look paints with it: its letters' edges smoothed in shades of their own colour. A
        desktop may ask for red and blue edges, which suit the rows of dots of a flat monitor. In a headset they would
        be seen as such, and red is Stop's alone."""
        font = QtGui.QFont(widget.font())
        font.setStyleStrategy(QtGui.QFont.StyleStrategy.NoSubpixelAntialias)
        return font

    def painted(paint):
        """A ``paintEvent`` that is handed its painter and always puts it away: one that an error leaves open stays on
        the window's paint device, and can end the process long after."""
        def paintEvent(self, event):
            with QtGui.QPainter(self) as painter:
                painter.setRenderHint(Smooth)
                paint(self, painter, event)
        return paintEvent

    # ---- light -----------------------------------------------------------------------------------------------------
    def light(path, width, reach):
        """The light around a line of ``width`` along ``path``: ``[(its strength, rows of whole pixels)]``, widest
        first. Each layer is too faint for its edge to be seen, so none is smoothed, and all together cost less to
        paint than the line."""
        layers, stroker = [], QtGui.QPainterPathStroker()
        stroker.setCapStyle(Qt.PenCapStyle.RoundCap)
        stroker.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        for part, strength in GLOW_STEPS:
            stroker.setWidth(width + 2 * reach * part)
            area = stroker.createStroke(path).toFillPolygon().toPolygon()
            layers.append((strength, list(QtGui.QRegion(area, Qt.FillRule.WindingFill))))
        return layers

    def shine(painter, layers, colour, strength=1.0):
        painter.setRenderHint(Smooth, False)
        painter.setPen(Qt.PenStyle.NoPen)
        for part, rows in layers:
            painter.setBrush(tint(colour, part * strength))
            painter.drawRects(rows)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setRenderHint(Smooth, True)

    # ---- letters ---------------------------------------------------------------------------------------------------
    def bent(line, cell):
        """``line`` as a tube of glass: bent where it turns a little, and joined where it turns sharply."""
        points = [Point(x * cell, y * cell) for x, y in line]
        if points[0] == points[-1] and len(points) > 1:  # A closed one begins amid a side, where no end is seen.
            points = [(points[0] + points[1]) / 2, *points[1:], (points[0] + points[1]) / 2]
        path = QtGui.QPainterPath(points[0])
        for before, here, after in zip(points, points[1:], points[2:]):
            back, on = QtCore.QLineF(here, before), QtCore.QLineF(here, after)
            gentle = abs(180 - back.angleTo(on)) < 60
            room = min((BEND if gentle else JOIN) * cell, back.length() / 2, on.length() / 2)
            path.lineTo(back.pointAt(room / back.length()))
            path.quadTo(here, on.pointAt(room / on.length()))
        path.lineTo(points[-1] if len(points) > 1 else points[0] + Point(0.01, 0))  # A dot: too short for a direction.
        return path

    @lru_cache(maxsize=512)
    def lamp(name, cell):
        """A letter or symbol at ``cell`` pixels a grid step: ``(its lines, its dots, its tube's width, its light)``."""
        glass, dots = QtGui.QPainterPath(), QtGui.QPainterPath()
        for line in SYMBOLS.get(name) or TUBES[name]:
            (glass if len(line) > 1 else dots).addPath(bent(line, cell))
        width, both = cell * TUBE * (SLIM if name in SYMBOLS else 1.0), QtGui.QPainterPath(glass)
        both.addPath(dots)
        return glass, dots, width, light(both, width, width * 0.77) if width > 3 else ()

    def draw_lamp(painter, name, x, y, cell, colour, strength=1.0):
        """A tube lit to ``strength``, 0 to 1: its light, and its glass from the coloured edge to the white-hot gas in
        it. A dot is a little larger. A tube that comes on is darker, not see-through, which costs twice as much."""
        if strength <= 0:
            return
        glass, dots, width, around = lamp(name, cell)
        if around:  # Its light lies on whole pixels. Small letters go where they belong, or their gaps would be uneven.
            x, y = round(x), round(y)
        painter.translate(x, y)
        shine(painter, around, colour, strength)
        steps = TUBE_STEPS if around else ((max(0.82, 1.3 / width), 255, 0),)  # A thin one has no inside to show.
        for part, left, white in steps:
            shade = over(over(TEXT, over(colour, GLASS, left), white), GLASS, 255 * strength)
            for path, wide in ((glass, width * part), (dots, width * part * 1.25)):
                if not path.isEmpty():
                    painter.setPen(pen(shade, wide))
                    painter.drawPath(path)
        painter.translate(-x, -y)

    def step_size(size):
        """A grid step in pixels, in steps fine enough for the eye, so that a letter's shape is worked out seldom."""
        return round(size * 16) / 16

    # ---- glass -----------------------------------------------------------------------------------------------------
    def line_widths(unit, edge, accent):
        """An outline's and its lit corners' widths in whole pixels, both odd or both even: then both lie sharp on the
        pixels, which a thin line needs to be as bright as its colour."""
        edge = max(1, round(unit * edge))
        return edge, edge + 2 * max(1, round((unit * accent - edge) / 2))

    @lru_cache(maxsize=64)
    def pane(wide, high, corner, arm, edge, accent, reach, whole):
        """A pane of glass with its top right and bottom left corners cut off: ``area``; ``sides``, the outline without
        the two cut corners; ``corners``, those two with an ``arm`` to each side, their outer side flush with the
        outline's; and the light around its ``whole`` outline, or around the corners alone."""
        area = lines_path(((0, 0), (wide - corner, 0), (wide, corner), (wide, high), (corner, high), (0, high - corner),
                           (0, 0)))
        sides = lines_path(((0, high - corner), (0, 0), (wide - corner, 0)),
                           ((wide, corner), (wide, high), (corner, high)))
        inner = (accent - edge) / 2
        near, far = corner + inner * 0.41, corner + arm
        corners = lines_path(((wide - far, inner), (wide - near, inner), (wide - inner, near), (wide - inner, far)),
                             ((inner, high - far), (inner, high - near), (near, high - inner), (far, high - inner)))
        return SimpleNamespace(area=area, sides=sides, corners=corners,
                               light=light(area, edge, reach) if whole else light(corners, accent, reach))

    class Arriving:
        """A part of the page that arrives with it: ``arrive(part)`` sets how much of it is there, 0 to 1."""
        there = 1.0

        def arrive(self, part):
            if part != self.there:
                self.there = part
                self.update()

    class Heading(Arriving, QtWidgets.QWidget):
        """One line in tube letters; smaller only when the page is too narrow. ``text`` and ``setText`` as a label
        has them. Its letters come on from left to right."""

        def __init__(self):
            super().__init__()
            self.size_, self.unit, self.colour = HEADING, 16, CYAN
            self._text, self._placed = "", (0, [])
            self.setSizePolicy(Policy.Expanding, Policy.Fixed)

        def text(self):
            return self._text

        def setText(self, text):
            if text != self._text:
                self._text, self._placed = text, placed(text)
                self.setAccessibleName(text)
                self.updateGeometry()
                self.update()

        def set_unit(self, unit, size=None):
            if (unit, size or self.size_) != (self.unit, self.size_):
                self.unit, self.size_ = unit, size or self.size_
                self.updateGeometry()
                self.update()

        def set_colour(self, colour):
            if colour != self.colour:
                self.colour = colour
                self.update()

        def cell(self, width):
            """The letters' grid step in ``width`` pixels, with room for the light on both sides."""
            room = max(1.0, width - 2 * REACH * self.unit)
            return max(0.5, step_size(min(self.unit * self.size_ / GRID_HIGH, room / (self._placed[0] + TUBE)) - 0.03))

        def sizeHint(self):
            cell = self.unit * self.size_ / GRID_HIGH
            return QtCore.QSize(round(cell * (self._placed[0] + TUBE) + 2 * REACH * self.unit) + 1,
                                round(cell * (GRID_HIGH + 2.4)))

        def minimumSizeHint(self):
            return QtCore.QSize(round(self._placed[0]) + 4, self.sizeHint().height())

        @painted
        def paintEvent(self, painter, _event):
            cell, letters = self.cell(self.width()), self._placed[1]
            left = REACH * self.unit + TUBE / 2 * cell  # So the first tube stands above the first letter of a text.
            top = (self.height() - GRID_HIGH * cell) / 2
            for index, (character, at) in enumerate(letters):
                lit = min(1.0, max(0.0, self.there * (len(letters) + 2) - index) / 3) if self.there < 1 else 1.0
                draw_lamp(painter, character, left + at * cell, top, cell, self.colour, lit)

    class Dial(Arriving, QtWidgets.QWidget):
        """The round instrument at the panel's left: a time in tube letters, with small words over it that say what it
        counts, or a symbol; in a ring lit for a part of its round (``turn``, 0 to 1: what is over of a run, what is
        left of a count; None for a ring that measures nothing: it is lit where the panel's corners are)."""

        def __init__(self):
            super().__init__()
            self.unit, self.size_, self.colour, self._text, self.symbol, self.turn = 16, DIAL, CYAN, "", None, None
            self.legend, self.marks = "", ()
            self.setSizePolicy(Policy.Fixed, Policy.Preferred)

        def text(self):
            return self._text

        def setText(self, text):
            if text != self._text:
                self._text = text
                self.setAccessibleName(text)
                self.update()

        def show_symbol(self, symbol):
            if symbol != self.symbol:
                self.symbol = symbol
                self.update()

        def set_legend(self, legend):
            """The small words over the time."""
            if legend != self.legend:
                self.legend = legend
                self.update()

        def set_length(self, seconds):
            """How long the ring's whole round is, for its marks."""
            if marks(seconds) != self.marks:
                self.marks = marks(seconds)
                self.update()

        def set_turn(self, turn):
            shown = None if turn is None else round(min(1.0, max(0.0, turn)), 3)
            if shown != self.turn:
                self.turn = shown
                self.update()

        def set_unit(self, unit, size=DIAL):
            if (unit, size) != (self.unit, self.size_):
                self.unit, self.size_ = unit, size
                self.updateGeometry()
                self.update()

        def set_colour(self, colour):
            if colour != self.colour:
                self.colour = colour
                self.update()

        def sizeHint(self):
            return QtCore.QSize(round(self.unit * self.size_), round(self.unit * self.size_))

        def minimumSizeHint(self):
            return QtCore.QSize(round(self.unit * self.size_), round(self.unit * 5))

        @painted
        def paintEvent(self, painter, _event):
            unit, there, centre = self.unit, self.there, Point(self.width() / 2, self.height() / 2)
            reach, thick = unit * REACH, max(2.0, unit * ACCENT * 1.35)
            side = min(self.width(), self.height()) - 2 * reach - thick
            radius = side / 2 * (1 - 0.1 * (1 - there))  # The ring opens as the page arrives.
            ring = QtCore.QRectF(centre.x() - radius, centre.y() - radius, 2 * radius, 2 * radius)
            painter.setRenderHint(Smooth, False)  # The ring covers the edge.
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(tint(self.colour, 10 * there))
            painter.drawEllipse(ring)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setRenderHint(Smooth, True)
            painter.setPen(QtGui.QPen(tint(self.colour, 95 * there), 0))  # A pixel of the screen: wider costs far more.
            painter.drawEllipse(ring)
            if self.turn is None:  # Two short arcs, where the panel has its lit corners.
                arcs = ((28 * 16, 34 * 16), (208 * 16, 34 * 16))
            else:  # A scale, and from the top clockwise its lit part. Angles are in sixteenths of a degree.
                arcs = ((90 * 16, -round(5760 * max(0.002, self.turn))),)
                scale = [QtCore.QLineF(*(centre + QtCore.QLineF.fromPolar(radius * part, 90 - 360 * mark).p2()
                                         for part in (0.86, 0.915))) for mark in self.marks]
                past = sum(mark < self.turn for mark in self.marks)
                for part, strength in ((scale[:past], 235), (scale[past:], 95)):
                    if part:
                        painter.setPen(pen(tint(self.colour, strength * there), max(1.2, unit * EDGE)))
                        painter.drawLines(part)
            outer = radius + reach
            around = QtGui.QRadialGradient(centre, outer)
            for part, strength in ((-1, 0), (-0.6, 14), (-0.25, 60), (0, 90), (0.25, 60), (0.6, 14), (1, 0)):
                around.setColorAt((radius + part * reach) / outer, tint(self.colour, strength * there))
            soft = QtGui.QPen(QtGui.QBrush(around), 2 * reach, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap)
            for begin, span in arcs:
                painter.setRenderHint(Smooth, False)  # The light has faded out where its edge is.
                painter.setPen(soft)
                painter.drawArc(ring, begin, span)
                painter.setRenderHint(Smooth, True)
                painter.setPen(pen(tint(self.colour, (255 if self.turn is not None else 200) * there), thick))
                painter.drawArc(ring, begin, span)
            if self.turn is not None and self.turn < 1:  # The hand: where the time stands now.
                tip = centre + QtCore.QLineF.fromPolar(radius, 90 - 360 * self.turn).p2()
                halo = QtGui.QRadialGradient(tip, reach * 1.3)
                for part, strength in ((0, 150), (0.45, 60), (1, 0)):
                    halo.setColorAt(part, tint(self.colour, strength * there))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(halo)
                painter.drawEllipse(tip, reach * 1.3, reach * 1.3)
                painter.setBrush(tint(TEXT, 255 * there))
                painter.drawEllipse(tip, thick * 0.95, thick * 0.95)
            wide, letters = placed(self._text) if self._text else (4, [(self.symbol, 0)] if self.symbol else [])
            if letters:
                cell = step_size(min(side * 0.69 / max(wide, 1), side * (0.27 if self._text else 0.36) / GRID_HIGH))
                left, top = centre.x() - wide * cell / 2, centre.y() - GRID_HIGH * cell / 2
                for name, at in letters:
                    draw_lamp(painter, name, left + at * cell, top, cell, self.colour, there)
            if self.legend:
                cell, (wide, letters) = step_size(unit * LEGEND / GRID_HIGH), placed(self.legend)
                left, top = centre.x() - wide * cell / 2, centre.y() - side * LEGEND_ABOVE
                for name, at in letters:
                    draw_lamp(painter, name, left + at * cell, top, cell, self.colour, there)

    class Prose(Arriving, QtWidgets.QLabel):
        """A text with room between its lines; a label in every other respect. It rises a little into its place as the
        page arrives."""

        def __init__(self, name, align=Qt.AlignmentFlag.AlignLeft, pitch=PITCH):
            super().__init__("")
            self.setObjectName(name)
            self.align, self.pitch, self.unit, self._laid = align, pitch, 16, {}
            self.setWordWrap(True)
            self.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)

        def set_unit(self, unit):
            self.unit = unit
            self._laid.clear()

        def set_align(self, align):
            if align != self.align:
                self.align = align
                self._laid.clear()
                self.update()

        def set_size(self, size):
            """This text's type size in pixels, in place of the window's."""
            self.setStyleSheet(f"font-size: {size}px;")

        def height_at(self, width, size, text=None):
            """How high the text, or ``text`` in its place, stands in ``width`` pixels at a type size of ``size``."""
            font = type_of(self)
            font.setPixelSize(max(1, size))
            return self.laid(width, font, self.text() if text is None else text)[0]

        def laid(self, width, font=None, text=None):
            """``(height, [(a line's layout, the line)])`` of the text in ``width`` pixels. The last few are kept: a
            page asks for the same ones again and again."""
            even = font is None and text is None  # As it is shown, not only measured: broken evenly, just as high.
            font, text = type_of(self) if font is None else font, self.text() if text is None else text
            key = (width, font.key(), text, even)
            if key not in self._laid:
                if len(self._laid) > 7:
                    self._laid.clear()
                self._laid[key] = self._lay(width, font, text, even)
            return self._laid[key]

        def _lay(self, width, font, text, even):
            centred = bool(self.align & Qt.AlignmentFlag.AlignHCenter)
            edge = 0.0 if centred else REACH * self.unit  # As far in as the heading above it.
            metrics, room = QtGui.QFontMetricsF(font), max(1.0, width - edge)
            step, y, every = metrics.height() / 1.19 * self.pitch, 0.0, []
            option = QtGui.QTextOption()
            option.setWrapMode(QtGui.QTextOption.WrapMode.WordWrap)

            def broken(paragraph, room_):
                layout = QtGui.QTextLayout(paragraph, font)
                layout.setTextOption(option)
                layout.beginLayout()
                lines, line = [], layout.createLine()
                while line.isValid():
                    line.setLineWidth(room_)
                    lines.append((layout, line))
                    line = layout.createLine()
                layout.endLayout()
                return lines
            for paragraph in text.split("\n"):
                if not paragraph:  # A blank line between two paragraphs takes half a line.
                    y += step / 2
                    continue
                lines = broken(paragraph, room)
                if even and 1 < len(lines) < 4:  # No word alone on the last line: the narrowest room for as many lines.
                    least, most = room * 0.4, room
                    while most - least > room * 0.02:
                        middle = (least + most) / 2
                        enough = len(broken(paragraph, middle)) == len(lines)
                        least, most = (least, middle) if enough else (middle, most)
                    lines = broken(paragraph, most)
                for layout, line in lines:
                    slack = max(0.0, room - line.naturalTextWidth())
                    line.setPosition(Point(slack / 2 if centred else edge, y + (step - metrics.height()) / 2))
                    y += step
                every += lines
            return y, every

        def heightForWidth(self, width):
            return math.ceil(self.laid(width)[0]) if self.text() else 0

        def sizeHint(self):
            metrics = QtGui.QFontMetrics(self.font())
            widest = max((metrics.horizontalAdvance(line) for line in self.text().split("\n")), default=0)
            width = widest + 2 + round(REACH * self.unit)
            return QtCore.QSize(width, self.heightForWidth(width))

        def minimumSizeHint(self):
            return QtCore.QSize(self.unit * 4, 0)

        @painted
        def paintEvent(self, painter, _event):
            if self.there <= 0:
                return
            # Darker while it arrives, not see-through, which costs twenty times as much.
            colour = self.palette().color(self.foregroundRole()).name()
            painter.setPen(QtGui.QColor(over(colour, GLASS, 255 * self.there)))
            for layout in dict.fromkeys(layout for layout, _ in self.laid(self.width())[1]):
                layout.draw(painter, Point(0, round((1 - self.there) * self.unit * 0.5)))

    class NeonButton(PointerButton):
        """A cut-corner button of dark glass. Until it can be pressed its outline is open at the cut corners and it
        fills with light (``charge``); then the outline closes, its corners are lit and its words bright. Pointed at,
        the glass itself is lit and the words are dark; held down, it is hotter. Stop is solid red as soon as it can
        be pressed, and stays so when it is pointed at: a broad white outline says it."""

        def __init__(self, text, role):
            super().__init__(text)
            self.role, self.unit, self.charge = role, 16, 0.0
            self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.setAutoDefault(False)
            self.setEnabled(False)  # Until its page has been up for the guard interval, as every button here.
            self.setAttribute(Qt.WidgetAttribute.WA_Hover)
            self.setSizePolicy(Policy.Expanding if role == STOP else Policy.Maximum, Policy.Fixed)

        def set_unit(self, unit):
            if unit != self.unit:
                self.unit = unit
                self.updateGeometry()
                self.update()

        def set_charge(self, charge):
            shown = round(min(1.0, max(0.0, charge)), 2)
            if shown != self.charge:
                self.charge = shown
                self.update()

        def shown_text(self):
            return self.text().upper() if self.role == STOP else self.text()

        def shown_font(self):
            font = type_of(self)
            font.setPixelSize(max(1, round(self.fontInfo().pixelSize() * ROLE_TEXT[self.role])))
            font.setWeight(QtGui.QFont.Weight.DemiBold if self.role != STOP else QtGui.QFont.Weight.Bold)
            if self.role == STOP:
                font.setLetterSpacing(QtGui.QFont.SpacingType.PercentageSpacing, 112)
            return font

        def sizeHint(self):
            metrics = QtGui.QFontMetrics(self.shown_font())
            words = metrics.horizontalAdvance(self.shown_text()) + round(2.6 * self.unit)
            return QtCore.QSize(max(words, round((ROLE_WIDTH[self.role] or 0) * self.unit)),
                                max(round(metrics.height() * 1.3), round(ROLE_HEIGHT[self.role] * self.unit)))

        def minimumSizeHint(self):
            metrics = QtGui.QFontMetrics(self.shown_font())
            return QtCore.QSize(metrics.horizontalAdvance(self.shown_text()) + self.unit, self.sizeHint().height())

        @painted
        def paintEvent(self, painter, _event):
            unit, colour, stop = self.unit, ROLE_COLOUR[self.role], self.role == STOP
            lit = self.isEnabled()
            held = lit and self.isDown()
            near = held or lit and self.underMouse()
            through = near if not stop else held  # The glass is lit through, and the words on it are dark.
            reach = max(3, round(unit * REACH))
            wide, high = self.width() - 2 * reach, self.height() - 2 * reach
            corner = round(unit * CUT * (1.5 if stop else 1.0))
            quiet = self.role == OTHER and not near
            edge, accent = line_widths(unit, HAIR if quiet or not lit else EDGE * (2 if near and stop else 1),
                                       ACCENT * (1.7 if stop else 0.9 if quiet else 1.3))
            glass = pane(wide, high, corner, round(unit * (1.0 if stop else 0.5)), edge, accent, reach, True)
            painter.translate(reach, reach)
            down = (Point(0, 0), Point(0, high))
            if lit:
                shine(painter, glass.light, colour, 0.5 if quiet else 1.0)
            painter.setPen(Qt.PenStyle.NoPen)
            if through:  # Brightest at its upper edge.
                hot = 190 if held and not stop else 90
                painter.setBrush(blend(*down, (0.0, over(TEXT, colour, hot)), (0.5, over(TEXT, colour, hot * 0.5)),
                                       (1.0, over(TEXT, colour, hot * 0.5))))
            elif lit and stop:
                painter.setBrush(blend(*down, (0.0, STOP_GLASS[0]), (1.0, STOP_GLASS[0 if near else 1])))
            else:  # Dark glass, so that nothing of the page behind it meets the words.
                strength = GLASS_LIT if lit else GLASS_UNLIT
                painter.setBrush(blend(*down, *((where, over(colour, GLASS, strength * part))
                                                for where, part in ((0.0, 1.0), (0.5, 0.4), (1.0, 0.6)))))
            painter.drawPath(glass.area)
            if not lit and self.charge > 0:  # Its front is a step in the light, no line: it passes behind the words.
                front = round(wide * self.charge)
                painter.save()
                painter.setClipRect(QtCore.QRectF(0, 0, front, high))
                painter.setBrush(blend(Point(0, 0), Point(max(1.0, front), 0), (0.0, tint(colour, 12)),
                                       (1.0, tint(colour, FILL[self.role]))))
                painter.drawPath(glass.area)
                painter.restore()
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.translate(edge % 2 / 2, edge % 2 / 2)
            if lit:
                painter.setPen(pen(TEXT if near and stop else colour, edge))
                painter.drawPath(glass.sides)
                painter.setPen(pen(TEXT if near else colour, accent, Qt.PenCapStyle.FlatCap))
                painter.drawPath(glass.corners)
            else:
                painter.setPen(pen(tint(colour, EDGE_UNLIT), edge))
                painter.drawPath(glass.sides)
            painter.setPen(QtGui.QColor((NIGHT if through else TEXT) if lit else UNLIT))
            painter.setFont(self.shown_font())
            painter.drawText(QtCore.QRectF(0, 0, wide, high), int(Qt.AlignmentFlag.AlignCenter), self.shown_text())

    class Strip(QtWidgets.QWidget):
        """The line of readings along the top: the app's name, then the run's number, the heat when it is too high,
        the charger and the battery, as far as they are known. ``warn`` ones are amber, and say so in words. With
        nothing to say it is not drawn."""

        def __init__(self):
            super().__init__()
            self.unit, self.name, self.items, self.battery, self.large = 16, "", (), None, False
            self.setSizePolicy(Policy.Expanding, Policy.Fixed)

        def set_unit(self, unit):
            if unit != self.unit:
                self.unit = unit
                self.updateGeometry()
                self.update()

        def set_items(self, name, items, battery=None, large=False):
            """``items`` are ``(words, warn)``, from left to right; ``battery`` is its charge, 0 to 1, drawn last.
            ``large``: they are warnings on a bare page, whose words stand in the middle in the body's size."""
            if (name, items, battery, large) != (self.name, self.items, self.battery, self.large):
                self.name, self.items, self.battery, self.large = name, items, battery, large
                self.setAccessibleName(", ".join(self.words()))
                self.update()

        def words(self):
            return tuple(words for words, _ in self.items)

        def sizeHint(self):
            return QtCore.QSize(self.unit * 10, round(self.unit * 1.5))

        def minimumSizeHint(self):
            return self.sizeHint()

        @painted
        def paintEvent(self, painter, _event):
            if not self.name and not self.items:
                return
            unit, middle, edge = self.unit, self.height() * 0.45, self.unit * REACH
            hair, high = max(1, round(unit * HAIR)), self.height()
            if self.large:
                font = type_of(self)
                font.setPixelSize(unit)
                font.setWeight(QtGui.QFont.Weight.DemiBold)
                painter.setFont(font)
                painter.setPen(QtGui.QColor(AMBER))
                painter.drawText(self.rect(), int(Qt.AlignmentFlag.AlignCenter), "     ".join(self.words()))
                return
            cell = step_size(unit * SMALL * 0.76 / GRID_HIGH)
            for character, at in placed(self.name)[1]:
                draw_lamp(painter, character, edge + at * cell, round(middle - GRID_HIGH * cell / 2), cell, CYAN)
            font = type_of(self)
            font.setPixelSize(max(1, round(unit * SMALL)))
            font.setLetterSpacing(QtGui.QFont.SpacingType.PercentageSpacing, 104)
            painter.setFont(font)
            metrics, right = QtGui.QFontMetricsF(font), self.width() - edge
            if self.battery is not None:
                wide, tall, notch = unit * 1.3, unit * 0.6, unit * 0.14
                left, top = right - wide - unit * 0.12, middle - tall / 2
                colour = AMBER if self.battery < 0.2 else CYAN
                painter.setPen(pen(tint(colour, 210), hair))
                painter.translate(left, top)
                painter.drawPath(lines_path(((0, 0), (wide - notch, 0), (wide, notch), (wide, tall), (notch, tall),
                                             (0, tall - notch), (0, 0))))
                painter.translate(-left, -top)
                painter.fillRect(QtCore.QRectF(right - unit * 0.05, middle - unit * 0.11, unit * 0.08, unit * 0.22),
                                 tint(colour, 210))
                room = unit * 0.14
                full = (wide - 2 * room) * min(1.0, max(0.0, self.battery))
                painter.fillRect(QtCore.QRectF(left + room, top + room, full, tall - 2 * room), tint(colour, 210))
                right = left - unit * 0.45
            for index, (words, warn) in reversed(tuple(enumerate(self.items))):
                wide = metrics.horizontalAdvance(words)
                painter.setPen(QtGui.QColor(AMBER if warn else SOFT))
                painter.drawText(QtCore.QRectF(right - wide - 2, middle - unit, wide + 4, unit * 2),
                                 int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft), words)
                right -= wide + unit * 1.3
                if index:
                    painter.fillRect(QtCore.QRectF(right + unit * 0.62, middle - unit * 0.28, hair, unit * 0.56),
                                     tint(SOFT, 110))
            left = max(3, round(edge))  # As wide as the panel's frame below it.
            painter.fillRect(QtCore.QRectF(left, high - hair, self.width() - 2 * left, hair), blend(
                Point(left, 0), Point(self.width() - left, 0),
                (0.0, tint(CYAN, 150)), (0.4, tint(CYAN, 40)), (1.0, tint(MAGENTA, 110))))

    class Panel(Arriving, QtWidgets.QWidget):
        """The framed pane of glass that a page's dial and texts stand on. Its light is the page's mood, at its two cut
        corners; they draw apart as the page arrives."""

        def __init__(self):
            super().__init__()
            self.unit, self.colour, self.bare = 16, CYAN, False

        def set_unit(self, unit):
            self.unit = unit
            self.update()

        def set_bare(self, bare):
            """Without its glass and its frame, or with them: what stands on it stays."""
            if bare != self.bare:
                self.bare = bare
                self.update()

        def set_colour(self, colour):
            if colour != self.colour:
                self.colour = colour
                self.update()

        @painted
        def paintEvent(self, painter, event):
            if self.bare:
                return
            unit, there, reach = self.unit, self.there, max(3, round(self.unit * REACH))
            wide, high = self.width() - 2 * reach, self.height() - 2 * reach
            hair, accent = line_widths(unit, HAIR, ACCENT)
            glass = pane(wide, high, round(unit * CUT * 2), round(unit * 1.7), hair, accent, reach, False)
            painter.translate(reach, reach)
            # Brightest along its upper edge, and nowhere brighter than a text on it allows.
            lights = ((where, over(self.colour, GLASS, strength))
                      for where, strength in ((0.0, GLASS_PANEL), (0.35, 10), (1.0, 13)))
            painter.fillPath(glass.area, blend(Point(0, 0), Point(0, high), *lights))
            if not self.rect().adjusted(unit, unit, -unit, -unit).contains(event.rect()):  # Not for the ring's second.
                painter.setPen(pen(tint(self.colour, 90), hair))
                painter.translate(hair % 2 / 2, hair % 2 / 2)
                painter.drawPath(glass.area)
                apart = round(unit * 1.2 * (1 - there))
                for part, shift in ((QtCore.QRect(wide // 2, -reach, wide, high // 2), Point(-apart, apart)),
                                    (QtCore.QRect(-reach, high // 2, wide // 2, high), Point(apart, -apart))):
                    painter.save()
                    painter.setClipRect(part)
                    painter.translate(shift)
                    shine(painter, glass.light, self.colour, there)
                    painter.setPen(pen(tint(self.colour, 255 * there), accent, Qt.PenCapStyle.FlatCap))
                    painter.drawPath(glass.corners)
                    painter.restore()

    def paint_ground(painter, wide, high, bare=False):
        """The page behind everything: near-black, and at both sides a floor of faint lines, behind no text but the
        ends of a long last line. A ``bare`` page is near-black and nothing else."""
        if bare:
            painter.fillRect(QtCore.QRect(0, 0, wide, high), QtGui.QColor(NIGHT))
            return
        painter.fillRect(QtCore.QRect(0, 0, wide, high),
                         blend(Point(0, 0), Point(0, high), (0.0, NIGHT), (1.0, DUSK)))
        middle, far, horizon = wide / 2, high * (HORIZON - 0.24), high * HORIZON
        across = blend(Point(0, 0), Point(wide, 0), (0.0, tint(MAGENTA, GRID_STRENGTH * 1.5)), (0.17, tint(MAGENTA, 0)),
                       (0.83, tint(MAGENTA, 0)), (1.0, tint(MAGENTA, GRID_STRENGTH * 1.5)))
        for step in range(1, 7):
            painter.fillRect(QtCore.QRectF(0, round(horizon + (high - horizon) * (step / 6.5) ** 1.9), wide, 1), across)
        painter.setPen(QtGui.QPen(tint(CYAN, GRID_STRENGTH), 0))  # A pixel of the screen: wider costs far more.
        near = (horizon - far) / (high - far)
        ends = [side * wide * (0.4 + 0.1 * step) for side in (-1, 1) for step in range(9)]
        painter.drawLines([QtCore.QLineF(middle + end * near, horizon, middle + end, high) for end in ends])

    return SimpleNamespace(Heading=Heading, Dial=Dial, Prose=Prose, NeonButton=NeonButton, Strip=Strip, Panel=Panel,
                           painted=painted, paint_ground=paint_ground)
