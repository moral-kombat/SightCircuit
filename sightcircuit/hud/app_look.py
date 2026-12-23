"""The app window's look (work-order item L33): neon on near-black, drawn from shapes and the project's own letters.

The owner asked for "some cyberpunk theming" on 2026-12-23. The look is the
project's own: cut-corner buttons with a glow, headings in the letters that
also name the boxes in the headset (``box_font``), cyan and magenta on
near-black. No image, no font file and nothing from any other work is used.

It has to be read through a headset, so the look never costs legibility:

* every text keeps a contrast of at least 7 to 1 on its ground, and a button
  that cannot be pressed yet at least 4.5 to 1 (``tests/test_app_window.py``
  computes both);
* Stop is the only filled red shape in the app and the largest button on its
  page;
* a button that can be pressed is lit; one that cannot yet is only outlined;
* nothing moves by itself. A page is drawn when its text changes, at most once
  a second during a run, so the look adds no heat.

The colours and sizes are here; ``shapes`` makes the widgets, with Qt passed in
so that importing this module needs none.
"""
from types import SimpleNamespace

from . import box_font

NIGHT, DUSK = "#07060f", "#120a24"  # The ground: near-black, a little violet towards the bottom.
CYAN, MAGENTA, RED, AMBER = "#2af0ff", "#ff5ad9", "#ff4766", "#ffd166"
TEXT, SOFT, UNLIT = "#eefbff", "#b9c6dd", "#8b97b5"
# Each button's part on its page: the one that goes on, that one beside a notice (which needs the page's room), Stop,
# and the others.
GO, NEXT, STOP, OTHER = ROLES = ("go", "next", "stop", "other")
ROLE_COLOUR = {GO: CYAN, NEXT: CYAN, STOP: RED, OTHER: MAGENTA}
ROLE_HEIGHT = {GO: 3.0, NEXT: 2.2, STOP: 5.0, OTHER: 2.2}  # In body-text heights.
ROLE_TEXT = {GO: 1.25, NEXT: 1.1, STOP: 2.1, OTHER: 1.0}  # The button's words, beside a button's usual size.
HEADING, HEADING_NOTICE, CLOCK = 0.36, 0.24, 0.62  # One cell of a heading, in body-text heights.
GRID_STRENGTH = 26  # Of 255.
GLOW_STEPS = ((1.0, 26), (0.6, 44), (0.3, 80))  # (how far the glow reaches, in units of its width; its strength)
# Letters the headings need beyond ``box_font``'s: the clock's colon, one cell wide.
EXTRA_GLYPHS = {":": (".", ".", "#", ".", "#", ".", ".", ".", ".")}


def drawable(text):
    """Whether every character of ``text`` has a shape."""
    return all(character in box_font.GLYPHS or character in EXTRA_GLYPHS for character in text)


def cells(text):
    """``(columns, runs)`` of a heading: runs of set cells as ``(row, first column, length)``. A character without a
    shape is left out."""
    column, runs = 0, []
    for character in text:
        glyph = box_font.GLYPHS.get(character) or EXTRA_GLYPHS.get(character)
        if glyph is None:
            continue
        for row, line in enumerate(glyph[:box_font.CAP_ROWS]):
            start = None
            for index, cell in enumerate(line + "."):
                if cell == "#" and start is None:
                    start = index
                elif cell != "#" and start is not None:
                    runs.append((row, column + start, index - start))
                    start = None
        column += len(glyph[0]) + 1
    return max(0, column - 1), runs


def contrast(first, second):
    """The contrast ratio of two ``#rrggbb`` colours, 1 to 21 (WCAG's relative luminance)."""
    def luminance(colour):
        parts = [int(colour[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        red, green, blue = (part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts)
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def small(unit, smallest):
    """The smallest type of a page whose body text is ``unit`` pixels."""
    return max(smallest, int(unit * 0.8))


def style_sheet(unit, smallest):
    """The texts' sizes and colours for a body text of ``unit`` pixels; the shapes are painted, not styled. The two
    texts of a notice page get their size from the page (``app_window``'s ``fit_notice``)."""
    return (f"QWidget {{ background: transparent; color: {TEXT}; font-size: {unit}px; }}"
            f"QLabel#big {{ font-size: {int(unit * 1.25)}px; font-weight: bold; }}"
            f"QLabel#small {{ font-size: {small(unit, smallest)}px; color: {SOFT}; }}"
            f"QLabel#hint {{ font-size: {small(unit, smallest)}px; color: {SOFT}; }}"
            f"QLabel#line {{ color: {CYAN}; }}"
            f"QLabel#line[warning=\"true\"] {{ color: {AMBER}; font-weight: bold; }}"
            f"QLabel#tagline {{ color: {MAGENTA}; }}"
            f"QPushButton {{ font-size: {int(unit * 1.15)}px; font-weight: bold; }}"
            f"QScrollBar:vertical {{ background: {DUSK}; width: {max(10, unit)}px; }}"
            f"QScrollBar::handle:vertical {{ background: {CYAN}; min-height: {unit * 2}px; }}"
            f"QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}")


def shapes(QtCore, QtGui, QtWidgets, PointerButton):
    """The look's widgets for this Qt: ``Heading``, ``NeonButton`` and ``paint_ground``."""
    Qt = QtCore.Qt

    def tint(colour, strength):
        value = QtGui.QColor(colour)
        value.setAlpha(strength)
        return value

    def glow(painter, path, colour, width):
        """Light around ``path``: a few wide, faint strokes, widest first."""
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for reach, strength in GLOW_STEPS:
            painter.setPen(QtGui.QPen(tint(colour, strength), max(1.0, 2 * width * reach), Qt.PenStyle.SolidLine,
                                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawPath(path)

    def cut(rect, corner):
        """``rect`` with its top right and bottom left corners cut off."""
        path = QtGui.QPainterPath()
        path.addPolygon(QtGui.QPolygonF([
            QtCore.QPointF(rect.left(), rect.top()), QtCore.QPointF(rect.right() - corner, rect.top()),
            QtCore.QPointF(rect.right(), rect.top() + corner), QtCore.QPointF(rect.right(), rect.bottom()),
            QtCore.QPointF(rect.left() + corner, rect.bottom()), QtCore.QPointF(rect.left(), rect.bottom() - corner)]))
        path.closeSubpath()
        return path

    class Heading(QtWidgets.QWidget):
        """One line in the project's own letters, lit; as wide as its text at ``size`` cells to the body text's
        height, smaller only when the page is too narrow. ``text`` and ``setText`` as a label has them."""

        def __init__(self, size, colour=CYAN):
            super().__init__()
            self.size_, self.colour, self.unit, self._text, self._cells = size, colour, 16, "", (0, [])
            self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Preferred, QtWidgets.QSizePolicy.Policy.Fixed)

        def text(self):
            return self._text

        def setText(self, text):
            if text != self._text:
                self._text, self._cells = text, cells(text)
                self.setAccessibleName(text)
                self.updateGeometry()
                self.update()

        def set_unit(self, unit, size=None):
            if (unit, size or self.size_) != (self.unit, self.size_):
                self.unit, self.size_ = unit, size or self.size_
                self.updateGeometry()
                self.update()

        def cell(self, width):
            """One cell's side in whole pixels, so that every letter's edges stay sharp."""
            columns = self._cells[0] + 2  # A cell of room for the glow on each side.
            return max(1, min(max(2, round(self.unit * self.size_)), int(width // columns)))

        def rows_high(self, cell):
            return cell * (box_font.CAP_ROWS + 2)

        def sizeHint(self):
            cell = max(2, round(self.unit * self.size_))
            return QtCore.QSize(cell * (self._cells[0] + 2), self.rows_high(cell))

        def minimumSizeHint(self):
            return QtCore.QSize(self._cells[0] + 2, self.rows_high(2))

        def paintEvent(self, _event):
            columns, runs = self._cells
            if not runs:
                return
            cell = min(self.cell(self.width()), max(1, self.height() // (box_font.CAP_ROWS + 2)))
            left, top = (self.width() - columns * cell) / 2, (self.height() - box_font.CAP_ROWS * cell) / 2
            path = QtGui.QPainterPath()
            path.setFillRule(Qt.FillRule.WindingFill)
            for row, start, length in runs:
                path.addRect(QtCore.QRectF(left + start * cell, top + row * cell, length * cell, cell))
            path = path.simplified()  # One outline: the light runs around a letter, not around its cells.
            painter = QtGui.QPainter(self)
            painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
            glow(painter, path, self.colour, cell * 0.8)
            painter.setPen(Qt.PenStyle.NoPen)
            if cell >= 4:  # The other colour just behind, as if the sign were not quite in register.
                painter.setBrush(tint(MAGENTA, 150))
                painter.drawPath(path.translated(cell * 0.3, cell * 0.22))
            painter.setBrush(QtGui.QColor(TEXT if cell >= 4 else self.colour))
            painter.drawPath(path)
            painter.end()

    class NeonButton(PointerButton):
        """A cut-corner button: outlined until it can be pressed, then lit. ``go`` and ``stop`` are filled when lit."""

        def __init__(self, text, role):
            super().__init__(text)
            self.role = role
            self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.setAutoDefault(False)
            self.setEnabled(False)  # Until its page has been up for the guard interval, as every button here.
            self.setAttribute(Qt.WidgetAttribute.WA_Hover)
            self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)

        def shown_text(self):
            return self.text() if self.role == OTHER else self.text().upper()

        def shown_font(self):
            font = QtGui.QFont(self.font())
            font.setPixelSize(max(1, round(self.fontInfo().pixelSize() * ROLE_TEXT[self.role])))
            return font

        def sizeHint(self):
            metrics, height = QtGui.QFontMetrics(self.shown_font()), self.fontMetrics().height()
            return QtCore.QSize(metrics.horizontalAdvance(self.shown_text()) + 2 * height,
                                round(height * ROLE_HEIGHT[self.role] / 1.15))

        def minimumSizeHint(self):
            metrics = QtGui.QFontMetrics(self.shown_font())
            return QtCore.QSize(metrics.horizontalAdvance(self.shown_text()) + self.fontMetrics().height(),
                                round(metrics.height() + self.fontMetrics().height() * 0.7))

        def paintEvent(self, _event):
            painter = QtGui.QPainter(self)
            painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
            reach = max(3.0, self.fontMetrics().height() * 0.22)
            rect = QtCore.QRectF(self.rect()).adjusted(reach, reach, -reach, -reach)
            path = cut(rect, min(rect.height() * 0.3, self.fontMetrics().height()))
            colour, lit = ROLE_COLOUR[self.role], self.isEnabled()
            near = lit and (self.underMouse() or self.isDown())
            if lit:
                glow(painter, path, colour, reach * (1.0 if near or self.role != OTHER else 0.6))
            fill = QtGui.QColor(colour) if lit and self.role != OTHER else tint(colour, 46 if near else 14)
            if near and self.role != OTHER:
                fill = fill.lighter(118)
            painter.setBrush(fill)
            painter.setPen(QtGui.QPen(QtGui.QColor(colour) if lit else tint(colour, 90), max(1.5, reach * 0.3)))
            painter.drawPath(path)
            painter.setPen(QtGui.QColor((NIGHT if self.role != OTHER else TEXT) if lit else UNLIT))
            painter.setFont(self.shown_font())
            painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), self.shown_text())
            painter.end()

    def paint_ground(widget, unit, title_bottom=None):
        """The page behind everything: near-black, corner brackets, and a line under the heading."""
        painter = QtGui.QPainter(widget)
        rect = QtCore.QRectF(widget.rect())
        ground = QtGui.QLinearGradient(rect.topLeft(), rect.bottomLeft())
        ground.setColorAt(0.0, QtGui.QColor(NIGHT))
        ground.setColorAt(1.0, QtGui.QColor(DUSK))
        painter.fillRect(rect, ground)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        # A floor of faint lines running to a horizon: too dark to disturb a text that stands on it.
        horizon, floor = rect.top() + rect.height() * 0.5, rect.height() * 0.5
        painter.setPen(QtGui.QPen(tint(MAGENTA, GRID_STRENGTH), max(1.0, unit * 0.05)))
        for step in range(1, 9):
            y = horizon + floor * (step / 8) ** 2.2
            painter.drawLine(QtCore.QPointF(rect.left(), y), QtCore.QPointF(rect.right(), y))
        painter.setPen(QtGui.QPen(tint(CYAN, GRID_STRENGTH), max(1.0, unit * 0.05)))
        for step in range(-12, 13):
            painter.drawLine(QtCore.QPointF(rect.center().x() + step * rect.width() * 0.028, horizon),
                             QtCore.QPointF(rect.center().x() + step * rect.width() * 0.16, rect.bottom()))
        inset, arm = unit * 0.45, unit * 2.2
        frame = rect.adjusted(inset, inset, -inset, -inset)
        for corner, colour in (((frame.left(), frame.top(), 1, 1), CYAN), ((frame.right(), frame.top(), -1, 1), MAGENTA),
                               ((frame.left(), frame.bottom(), 1, -1), MAGENTA),
                               ((frame.right(), frame.bottom(), -1, -1), CYAN)):
            x, y, across, down = corner
            path = QtGui.QPainterPath(QtCore.QPointF(x + across * arm, y))
            path.lineTo(x, y)
            path.lineTo(x, y + down * arm)
            glow(painter, path, colour, unit * 0.16)
            painter.setPen(QtGui.QPen(QtGui.QColor(colour), max(1.5, unit * 0.09)))
            painter.drawPath(path)
        if title_bottom is not None:
            line = QtGui.QLinearGradient(rect.left(), 0, rect.right(), 0)
            for at, colour in ((0.12, tint(CYAN, 0)), (0.4, tint(CYAN, 200)), (0.6, tint(MAGENTA, 200)),
                               (0.88, tint(MAGENTA, 0))):
                line.setColorAt(at, colour)
            painter.fillRect(QtCore.QRectF(rect.left(), title_bottom, rect.width(), max(1.5, unit * 0.09)), line)
        painter.end()

    return SimpleNamespace(Heading=Heading, NeonButton=NeonButton, paint_ground=paint_ground)
