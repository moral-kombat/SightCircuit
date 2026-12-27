"""The app's launch and end pages, drawn: a sunset over a neon floor, from the 1980s (work-order item L45).

The owner asked on 2026-12-27 for a launch screen that is "fun in the 80s
retro vibe", saw a drawing of it and said yes. Everything here is painted from
lines and colours for this project: no image, no font file, nothing from any
other work. The letters are ``app_look``'s tubes.

The rules of the look stay: nothing is green (the light around cyan is blue,
because cyan over the dark reads as green), red is Stop's alone and amber a
warning's, and every text stands on near-black, never on the sun's stripes.

A page is drawn on a canvas of ``WIDE`` by ``HIGH`` and scaled to its window.
It stands still: a headset that gets hot draws it once.
"""
import random
from types import SimpleNamespace

from . import app_look as look

WIDE, HIGH = 1280, 800
HALO = "#2f7dff"  # The light around cyan, and the glass of what is chosen.
SMALLEST = 20  # Type, on the canvas.


def fitted(wide, high):
    """``(scale, left, top)`` of the canvas in a window of that size: whole, and in its middle."""
    scale = min(wide / WIDE, high / HIGH)
    return scale, (wide - WIDE * scale) / 2, (high - HIGH * scale) / 2


def whole(wide, high):
    """``(left, top, right, bottom)`` of the whole window on the canvas: the sky and the floor go to its edges."""
    scale, left, top = fitted(wide, high)
    return -left / scale, -top / scale, WIDE + left / scale, HIGH + top / scale

def painters(QtCore, QtGui):
    """The drawing functions for this Qt; each takes a painter whose canvas is ``WIDE`` by ``HIGH``."""
    Qt, Point, Area = QtCore.Qt, QtCore.QPointF, QtCore.QRectF
    Round = (Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

    def tint(colour, strength):
        value = QtGui.QColor(colour)
        value.setAlpha(max(0, min(255, round(strength))))
        return value

    def slope(start, end, *stops):
        brush = QtGui.QLinearGradient(Point(*start), Point(*end))
        for where, colour in stops:
            brush.setColorAt(where, QtGui.QColor(colour))
        return QtGui.QBrush(brush)

    def glow(painter, path, colour, width, strength=1.0):
        """``path`` as a line of light: its halo from the widest layer inwards, then the line."""
        halo = HALO if colour == look.CYAN else colour
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for layer in range(7, 0, -1):
            painter.setPen(QtGui.QPen(tint(halo, (8 + (7 - layer) * 5) * strength), width * (1.5 + layer * 1.2), *Round))
            painter.drawPath(path)
        painter.setPen(QtGui.QPen(tint(colour, 255 * min(1.0, strength)), width, *Round))
        painter.drawPath(path)

    def tube(painter, text, middle, top, high, colour, widest=None, halo=1.0):
        """``text`` in the look's tube letters, ``high`` tall about ``middle``, smaller where ``widest`` asks for it, its
        light as strong as ``halo``."""
        wide, letters = look.placed(text)
        cell = high / look.GRID_HIGH
        if widest is not None and wide * cell > widest:
            cell = widest / wide
        left, path = middle - wide * cell / 2, QtGui.QPainterPath()
        for character, at in letters:
            for line in look.TUBES[character]:
                points = [Point(left + (at + x) * cell, top + y * cell) for x, y in line]
                path.moveTo(points[0])
                for point in points[1:] or [points[0] + Point(0.01, 0)]:
                    path.lineTo(point)
        glow(painter, path, colour, cell * 0.95, halo)
        painter.setPen(QtGui.QPen(tint(look.TEXT, 240), cell * 0.4, *Round))
        painter.drawPath(path)

    def words(painter, area, text, size, colour, *, bold=False, apart=0.0, left=False, right=False, wrap=False,
              fit=False):
        """``text`` in ``area``; ``wrap`` breaks its lines there, ``fit`` sets it smaller until it is no wider."""
        font = QtGui.QFont(painter.font())
        font.setPixelSize(max(SMALLEST, size))
        font.setBold(bold)
        font.setLetterSpacing(QtGui.QFont.SpacingType.AbsoluteSpacing, apart)
        while fit and font.pixelSize() > 12 and QtGui.QFontMetricsF(font).horizontalAdvance(text) > area[2] - 2:
            font.setPixelSize(font.pixelSize() - 1)
        font.setStyleStrategy(QtGui.QFont.StyleStrategy.NoSubpixelAntialias)
        painter.setFont(font)
        painter.setPen(QtGui.QColor(colour))
        side = Qt.AlignmentFlag.AlignLeft if left else Qt.AlignmentFlag.AlignRight if right else Qt.AlignmentFlag.AlignHCenter
        flags = side | Qt.AlignmentFlag.AlignVCenter
        painter.drawText(Area(*area), int(flags) | int(Qt.TextFlag.TextWordWrap.value if wrap else 0), text)

    def outline(left, top, wide, high, cut):
        path = QtGui.QPainterPath(Point(left, top))
        for x, y in ((left + wide - cut, top), (left + wide, top + cut), (left + wide, top + high),
                     (left + cut, top + high), (left, top + high - cut)):
            path.lineTo(x, y)
        path.closeSubpath()
        return path

    def glass(painter, area, colour, *, lit=0, width=2.0, cut=14, strength=1.0):
        """A pane of near-black glass with two cut corners, ``lit`` from inside with 0 to 255 of its colour."""
        path = outline(*area, cut)
        painter.fillPath(path, tint(look.GLASS, 240))
        if lit:
            painter.fillPath(path, tint(HALO if colour == look.CYAN else colour, lit))
        glow(painter, path, colour, width, strength)

    def shade(painter, top, high, edge=0.16, soft=0, below=False):
        """A dark band across the page, clear at its ends, for a text to stand on; its upper edge, and with ``below`` its
        lower one, ``soft`` tall."""
        steps = 12 if soft else 0
        bands = [(top - soft + index * soft / steps, soft / steps, (index + 1) / (steps + 1)) for index in range(steps)]
        if below:
            bands += [(2 * top + high - at - tall, tall, part) for at, tall, part in bands]
        for at, tall, part in (*bands, (top, high, 1.0)):
            dark = tint(look.NIGHT, 238 * part)
            painter.fillRect(Area(0, at, WIDE, tall), slope((0, 0), (WIDE, 0), (0, tint(look.NIGHT, 0)), (edge, dark),
                                                            (1 - edge, dark), (1, tint(look.NIGHT, 0))))

    def ground(painter, horizon, sun=None, strength=1.0, page=(0, 0, WIDE, HIGH)):
        """The sky with its stars, the striped ``sun`` (its middle's height and its radius), and the floor's grid, over
        all of ``page`` (``whole``)."""
        left, top, right, bottom = page
        sky, floor = Area(left, top, right - left, horizon - top), Area(left, horizon, right - left, bottom - horizon)
        painter.fillRect(sky, slope((0, top), (0, horizon), (0, "#05040d"), (0.55, "#130a2c"), (1, "#3a1258")))
        stars = random.Random(5)  # The same sky every time.
        painter.setPen(Qt.PenStyle.NoPen)
        for _ in range(80):
            painter.setBrush(tint(look.TEXT, stars.randint(40, 170)))
            size = stars.choice((0.8, 1.1, 1.5))
            painter.drawEllipse(Point(left + stars.random() * (right - left),
                                      top + stars.random() * (horizon - top) * 0.8), size, size)
        if sun is not None:
            middle, radius = sun
            around = QtGui.QRadialGradient(Point(WIDE / 2, middle), radius * 1.75)
            for where, colour, part in ((0, "#ff4fd0", 95), (0.57, "#c03cff", 55), (1, "#c03cff", 0)):
                around.setColorAt(where, tint(colour, part * strength))
            painter.fillRect(sky, QtGui.QBrush(around))
            disc, cuts = QtGui.QPainterPath(), QtGui.QPainterPath()
            disc.addEllipse(Point(WIDE / 2, middle), radius, radius)
            at, gap, band = middle, 5.0, radius * 0.17
            while at < middle + radius:  # Its stripes: thinner and further apart towards the horizon.
                cuts.addRect(Area(WIDE / 2 - radius, at + band, 2 * radius, gap))
                at, band, gap = at + band + gap, band * 0.86, gap * 1.28
            painter.save()
            painter.setClipRect(sky, Qt.ClipOperation.IntersectClip)
            painter.fillPath(disc.subtracted(cuts), slope(
                (0, middle - radius), (0, middle + radius), (0, tint("#ffb3ec", 255 * strength)),
                (0.45, tint("#ff5fd2", 255 * strength)), (1, tint("#7a35ff", 255 * strength))))
            painter.restore()
        painter.fillRect(floor, slope((0, horizon), (0, bottom), (0, "#1c0a35"), (1, look.NIGHT)))
        painter.save()
        painter.setClipRect(floor, Qt.ClipOperation.IntersectClip)
        painter.setPen(QtGui.QPen(tint(look.MAGENTA, 70 * strength), 1.4))
        painter.drawLines([QtCore.QLineF(WIDE / 2 + step * 34, horizon, WIDE / 2 + step * 250, bottom)
                           for step in range(-40, 41)])
        for step in range(1, 16):
            at = horizon + (bottom - horizon) * (step / 15) ** 2.3
            painter.setPen(QtGui.QPen(tint(look.MAGENTA, (40 + 6 * step) * strength), 1.4))
            painter.drawLine(Point(left, at), Point(right, at))
        painter.restore()
        edge = QtGui.QPainterPath(Point(left, horizon))
        edge.lineTo(right, horizon)
        glow(painter, edge, look.MAGENTA, 2, 0.8 * strength)

    return SimpleNamespace(tint=tint, glow=glow, tube=tube, words=words, glass=glass, shade=shade, ground=ground)
