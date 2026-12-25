"""How well the boxes sit, measured in one picture of room and panel together (work-order item L38).

The pictures are made here: a wall with coloured things on it, and over it the panel as the app draws it, at the size at
which SteamVR's own picture showed a known tile (E89, E90). So it is known where every box and every thing is. The
stand-in recognizer finds the things by their colour in the picture it is given, and like a real one it can be misled by
what is drawn over them. Cloud checks only: no device is read, and the headset's picture may differ from these.
"""
import ast
from functools import lru_cache
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sightcircuit.hud.boxes import Alignment
from sightcircuit.hud.contract import BOX_PANEL_CONFIG as CONFIG
from sightcircuit.hud.contract import PanelBox

try:
    import cv2
    import numpy as np
except ImportError:
    np = None
if np is not None:
    from sightcircuit.frame import Detection, DetectionResult
    from sightcircuit.hud import box_check
    from sightcircuit.hud.box_check import (DEGREE, HIGH, PANEL, PIXEL, WIDE, BoxCheck, Compared, Travel, boxes_in,
                                            fitted, levelled, without_boxes)
    from sightcircuit.hud.box_neon import SURE, neon_layout, painted

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "sightcircuit" / "hud" / "box_check.py"
# Things on the wall: where their middles are, in degrees right and down of straight ahead, and their size.
THINGS = ((-14, -8, 9, 7), (-3, 4, 7, 11), (12, -5, 10, 9), (17, 9, 8, 6), (-17, 11, 6, 8), (3, -13, 8, 6))
EDGE = 2300, 1500  # The wall's size in pixels; its middle is straight ahead.


def wall():
    """A plastered wall with red things on it, in BGR."""
    rng = np.random.default_rng(4)
    image = cv2.resize(rng.integers(90, 200, (EDGE[1] // 25, EDGE[0] // 25), np.uint8), EDGE,
                       interpolation=cv2.INTER_CUBIC)
    image = cv2.merge([image, cv2.add(image, 6), cv2.add(image, 12)])
    for x, y, wide, high in THINGS:
        x0, y0 = EDGE[0] / 2 + (x - wide / 2) * DEGREE, EDGE[1] / 2 + (y - high / 2) * DEGREE
        x1, y1 = x0 + wide * DEGREE, y0 + high * DEGREE
        cv2.rectangle(image, (round(x0), round(y0)), (round(x1) - 1, round(y1) - 1), (40, 45, 190), -1)
    return image


@lru_cache(maxsize=1)
def grain():
    return np.random.default_rng(1).normal(0, 2, (HIGH, WIDE, 3)).astype(np.float32)


def turned(yaw, pitch):
    """From directions as the head has them (right, down, ahead) to the room's, the head turned right and down."""
    a, b = math.radians(yaw), math.radians(pitch)
    return (np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @
            np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]]))


def seen_through(wide, high):
    """What turns directions into the pixels of a picture of that size with the stream's focal length."""
    return np.array([[box_check.FOCAL, 0, (wide - 1) / 2], [0, box_check.FOCAL, (high - 1) / 2], [0, 0, 1]])


def seen_from(room, yaw, pitch):
    """What of the wall is in the picture when the head is turned ``yaw`` right and ``pitch`` down (degrees)."""
    turn = seen_through(*EDGE) @ turned(yaw, pitch) @ np.linalg.inv(seen_through(WIDE, HIGH))
    return cv2.warpPerspective(room, turn, (WIDE, HIGH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)


def in_view(thing, yaw, pitch):
    """A thing's place on the wall, in pixels right and down of the picture's middle when the head is turned so."""
    x, y, wide, high = (side * DEGREE for side in thing)
    corners = [(x + a * wide / 2, y + b * high / 2, box_check.FOCAL) for a in (-1, 1) for b in (-1, 1)]
    seen = np.array(corners) @ turned(yaw, pitch)
    seen = seen[:, :2] / seen[:, 2:] * box_check.FOCAL
    return *seen.min(axis=0), *seen.max(axis=0)


def with_panel(view, boxes, tilt=0.0, light=1.0, pale=1.0, sure=None):
    """``view`` with the app's drawing of ``boxes`` over it, each as ``sure`` as that says, cyan at 1 and white at 0; both
    turned by ``tilt`` and shown at ``light``."""
    lights = None if sure is None else [(how, 1.0) for how in sure]
    drawn = painted(neon_layout(tuple(boxes), CONFIG), CONFIG, lights).astype(np.float32)
    alpha = drawn[..., 3:] / 255
    colour = drawn[..., 2::-1]
    colour = (colour.mean(axis=2, keepdims=True) * (1 - pale) + colour * pale) * alpha
    place = np.float64([[PIXEL, 0, (WIDE - PANEL + PIXEL - 1) / 2], [0, PIXEL, (HIGH - PANEL + PIXEL - 1) / 2]])
    alpha, colour = (cv2.warpAffine(part, place, (WIDE, HIGH), flags=cv2.INTER_AREA) for part in (alpha, colour))
    picture = view * (1 - alpha[..., None]) + colour
    if tilt:
        turn = cv2.getRotationMatrix2D((WIDE / 2, HIGH / 2), -tilt, 1.0)
        picture = cv2.warpAffine(picture, turn, (WIDE, HIGH), borderMode=cv2.BORDER_REPLICATE)
    return np.clip(picture * light + grain(), 0, 255).astype(np.uint8)


def in_picture(rect):
    """A rectangle in panel pixels, where it lies in the (level) picture."""
    return tuple(PIXEL * side + ((WIDE, HIGH)[index % 2] - PANEL) / 2 for index, side in enumerate(rect))


def on_panel(yaw, pitch, alignment=Alignment()):
    """The app's boxes for the things as the head is turned so: a camera that sees them exactly, and ``alignment``."""
    boxes = []
    for thing in THINGS:
        x0, y0, x1, y1 = in_view(thing, yaw, pitch)
        rect = [(0.5 + at / PANEL * scale + offset) * CONFIG.width_px for at, scale, offset in (
            (x0, alignment.scale_x, alignment.offset_x), (y0, alignment.scale_y, alignment.offset_y),
            (x1, alignment.scale_x, alignment.offset_x), (y1, alignment.scale_y, alignment.offset_y))]
        x0, y0, x1, y1 = (min(max(round(side), 0), CONFIG.width_px) for side in rect)
        if x1 - x0 >= 30 and y1 - y0 >= 30:
            boxes.append(PanelBox("chair", 0.9, (x0, y0, x1, y1)))
    return boxes[:CONFIG.max_boxes]


class ByColour:
    """A recognizer of red things. A line across a thing's edge misleads it: it takes what is red or lies between."""
    name = "by-colour"

    def __init__(self):
        self.pictures = []

    def detect(self, picture, threshold):
        self.pictures.append(picture)
        blue, green, red = (part.astype(np.int16) for part in cv2.split(picture))
        mask = (3 * (red - np.maximum(blue, green)) > np.maximum(red, 40)).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        _count, _labels, stats, _middles = cv2.connectedComponentsWithStats(mask)
        return DetectionResult(tuple(Detection("chair", 0.9, (int(x), int(y), int(x + wide), int(y + high)))
                                     for x, y, wide, high, area in stats[1:] if area > 300), 1.0)


@unittest.skipIf(np is None, "needs NumPy and OpenCV")
class OurBoxesTests(unittest.TestCase):
    """The boxes are found again where they were drawn, to a pixel of a picture 960 wide (a tenth of a degree)."""

    @classmethod
    def setUpClass(cls):
        cls.room = wall()
        cls.view = seen_from(cls.room, 0, 0)

    def check(self, rects, near=1.0, **look):
        found = boxes_in(with_panel(self.view, [PanelBox("chair", 0.9, rect) for rect in rects], **look),
                         look.pop("strength", box_check.FULL))
        self.assertEqual(len(found.boxes), len(rects), found.boxes)
        self.assertLess(abs(found.tilt - look.get("tilt", 0.0)), 0.2)
        left = list(found.boxes)
        for rect in rects:
            want = in_picture(rect)

            def off(box):
                return max(abs(a - b) for a, b, side in zip(box[:4], want, box.sides) if side is not None)
            best = min(left, key=off)
            self.assertLess(off(best), near, (rect, want, best))
            left.remove(best)
        return found

    def test_one_box_and_several_apart(self):
        found = self.check([(60, 120, 200, 300)])
        self.assertGreater(min(found.boxes[0].sides), 0.95)
        self.check([(60, 120, 200, 300), (260, 90, 330, 200), (380, 210, 500, 420)])

    def test_boxes_that_overlap_magenta_and_all(self):
        self.check([(60, 100, 300, 330), (200, 220, 420, 420)])
        self.check([(80, 90, 440, 430), (150, 160, 260, 300), (300, 200, 400, 400)])

    def test_a_side_that_two_boxes_share(self):
        # At the panel's edge many boxes end in the same line.
        self.check([(380, 100, 512, 220), (300, 260, 512, 420)])

    def test_a_box_that_lacks_a_side_is_not_taken_for_one(self):
        rect = (100, 120, 300, 300)
        x0, y0, x1, y1 = map(round, in_picture(rect))
        for side in ((x0 - 2, y0, x0 + 8, y1), (x0, y0 - 2, x1, y0 + 8),
                     (x1 - 8, y0, x1 + 2, y1), (x0, y1 - 8, x1, y1 + 2)):
            with self.subTest(side=side):
                picture = with_panel(self.view, [PanelBox("chair", 0.9, rect)])
                left, top, right, bottom = side
                picture[top:bottom, left:right] = self.view[top:bottom, left:right]
                self.assertEqual(boxes_in(picture).boxes, ())

    def test_a_box_that_goes_on_beyond_the_picture(self):
        found = self.check([(100, 300, 300, 512)])  # The panel is taller than the picture.
        self.assertIsNone(found.boxes[0].sides[3])
        found = self.check([(100, 0, 300, 200)])
        self.assertIsNone(found.boxes[0].sides[1])

    def test_a_turned_picture(self):
        for tilt in (-6.5, 1.0, 5.0):  # E90 has such a tile turned by 6.5 degrees.
            with self.subTest(tilt=tilt):
                self.check([(60, 120, 200, 300), (260, 140, 400, 330)], near=1.6, tilt=tilt)

    def test_nothing_is_found_where_nothing_is_drawn(self):
        self.assertEqual(boxes_in(with_panel(self.view, [])).boxes, ())
        room = self.view.copy()  # Things of our colour in the room: an area, a broad frame, a line or two.
        cv2.rectangle(room, (100, 100), (260, 220), (255, 240, 42), -1)
        cv2.rectangle(room, (400, 100), (600, 300), (255, 240, 42), 14)
        cv2.line(room, (700, 50), (700, 400), (255, 240, 42), 3)
        cv2.line(room, (640, 200), (900, 200), (255, 240, 42), 3)
        self.assertEqual(boxes_in(room).boxes, ())

    def test_a_room_full_of_such_lines_takes_no_longer(self):
        for step in (60, 24, 14):
            room = np.full((HIGH, WIDE, 3), 90, np.uint8)
            for at in range(5, WIDE, step):
                cv2.line(room, (at, 0), (at, HIGH - 1), (255, 240, 42), 2)
                cv2.line(room, (0, at), (WIDE - 1, at), (255, 240, 42), 2)
            lines = box_check.Lines(room, box_check.FULL)
            self.assertLessEqual(max(len(lines.rows), len(lines.columns)), box_check.MOST_LINES)
            self.assertLessEqual(len(box_check.corners(lines, True)), box_check.MOST_CORNERS)
            self.assertLessEqual(len(boxes_in(room).boxes), box_check.MOST_BOXES)

    def test_a_dark_and_a_pale_stream(self):
        for look in ({"light": 0.4}, {"pale": 0.6}, {"light": 0.6, "pale": 0.7}):
            with self.subTest(look=look):
                # Boxes around two of the wall's things. After a few pictures it looks for paler lines, and learns them.
                boxes, check = on_panel(0, 0)[:2], BoxCheck(ByColour())
                for at in range(14):
                    check.look(with_panel(seen_from(self.room, at / 50, 0), boxes, **look), at / 5)
                self.assertEqual([len(found) for _at, found, *_rest in check.seen[-8:]], [2] * 8)
                self.assertLess(check.strength, 0.8 * box_check.FULL)
                shown = check.report()["line_colour_rgb"]
                self.assertGreater(min(shown[1:]) - shown[0], 40)

    def test_what_our_lines_look_like_is_not_learned_from_the_room(self):
        # A window with frames in blue-green, paler than our lines, and nothing of ours; then our boxes come up.
        room, check = self.room.copy(), BoxCheck(ByColour())
        for x0, y0, x1, y1 in ((1000, 520, 1080, 640), (1110, 520, 1190, 640), (1250, 800, 1400, 900)):
            cv2.rectangle(room, (x0, y0), (x1, y1), (190, 180, 90), 2)
        for at in range(12):
            check.look(with_panel(seen_from(room, at / 50, 0), []), at / 5)
        self.assertIsNone(check.strength)
        for at in range(12, 24):
            check.look(with_panel(seen_from(room, at / 50, 0), on_panel(0, 0)[:2]), at / 5)
        self.assertEqual([len(found) for _at, found, *_rest in check.seen[-10:]], [2] * 10)
        self.assertGreater(check.strength, 0.8 * box_check.FULL)


@unittest.skipIf(np is None, "needs NumPy and OpenCV")
class PaintedOutTests(unittest.TestCase):
    def test_our_lines_are_gone_and_the_rest_is_untouched(self):
        view = seen_from(wall(), 0, 0)
        boxes = PanelBox("chair", 0.9, (60, 120, 200, 300)), PanelBox("tv", 0.8, (150, 200, 420, 400))
        picture = with_panel(view, boxes)
        found = boxes_in(picture)
        room = without_boxes(levelled(picture, found), found)
        self.assertEqual(boxes_in(room).boxes, ())
        ours = box_check.cyan_in(room)
        for x0, y0, x1, y1, _sides in found.boxes:  # No cyan along any side, away from the names.
            self.assertLess(ours[round(y1) - 4:round(y1) + 4, round(x0) + 20:round(x1) - 8].max(), 40)
            self.assertLess(ours[round(y0) + 30:round(y1) - 8, round(x1) - 4:round(x1) + 4].max(), 40)
        far = np.ones((HIGH, WIDE), bool)
        for x0, y0, x1, y1, _sides in found.boxes:
            far[round(y0) - 26:round(y1) + 26, round(x0) - 26:round(x1) + 26] = False
        self.assertTrue(np.array_equal(room[far], picture[far]))

    def test_a_picture_without_boxes_is_left_alone(self):
        view = with_panel(seen_from(wall(), 0, 0), [])
        found = boxes_in(view)
        self.assertIs(without_boxes(levelled(view, found), found), view)


def comparisons(count, sideways=0.0, updown=0.0, spread_x=0.0, spread_y=0.0, behind_s=0.0, noise=0.0, height=130.0):
    """Made-up comparisons with exactly that wrong (pixels, parts, seconds), five a second; things up to ``height`` from
    the middle."""
    rng, found = np.random.default_rng(7), []
    for index in range(count):
        x, y = rng.uniform(-200, 200), rng.uniform(-height, height)
        speed = (rng.uniform(-300, 300), rng.uniform(-100, 100)) if index % 2 else (0.0, 0.0)
        wide, high = rng.uniform(40, 90, 2)
        thing = WIDE / 2 + x - wide / 2, HIGH / 2 + y - high / 2, WIDE / 2 + x + wide / 2, HIGH / 2 + y + high / 2
        behind = [behind_s * way * box_check.faster(at) for way, at in zip(speed, (x, y))]
        bx = WIDE / 2 + x + sideways + spread_x * x - behind[0] + rng.normal(0, noise)
        by = HIGH / 2 + y + updown + spread_y * y - behind[1] + rng.normal(0, noise)
        wide, high = wide * (1 + spread_x), high * (1 + spread_y)
        box = bx - wide / 2, by - high / 2, bx + wide / 2, by + high / 2
        found.append(Compared(index / 5, box, thing, "chair", 0.9, speed))
    return found


def steady(pairs):
    """``Travel.moved`` for made-up comparisons: the room goes by at each picture's own speed."""
    speeds = {pair.at_s: pair.speed for pair in pairs}
    return lambda at_s, for_s: None if speeds[at_s] is None else tuple(speed * for_s for speed in speeds[at_s])


def fit(pairs, late=0.0):
    return fitted(pairs, steady(pairs), late)


@unittest.skipIf(np is None, "needs NumPy and OpenCV")
class SumsTests(unittest.TestCase):
    WRONG = {"sideways": 11.0, "updown": -7.0, "spread_x": 0.06, "spread_y": -0.04, "behind_s": 0.12}

    def test_what_is_wrong_is_found_again(self):
        found = fit(comparisons(120, **self.WRONG))
        for name, value in self.WRONG.items():
            self.assertAlmostEqual(found[name], value, delta=0.01 * abs(value) + 1e-3, msg=name)

    def test_shaking_boxes_and_some_beside_the_wrong_thing(self):
        pairs = comparisons(150, noise=5.0, **self.WRONG)
        pairs += [pair._replace(box=tuple(side + 60 for side in pair.box)) for pair in comparisons(12, **self.WRONG)]
        found = fit(pairs)
        for name, value in self.WRONG.items():
            self.assertLess(abs(found[name] - value), 3 * found["errors"][name], name)
        self.assertLess(found["errors"]["sideways"], 0.3 * DEGREE)
        self.assertLess(abs(found["noise"] - 5.0), 1.5)

    def test_things_all_at_one_height_leave_the_spread_to_the_sizes(self):
        found = fit(comparisons(120, updown=0.0, spread_y=0.08, height=6.0, noise=3.0))
        self.assertLess(abs(found["spread_y"] - 0.08), 0.02)
        self.assertLess(abs(found["updown"]), 1.5)

    def test_looks_that_follow_quickly_count_as_few(self):
        slow = comparisons(120, noise=5.0)
        quick = [pair._replace(at_s=pair.at_s / 4) for pair in slow]
        self.assertGreater(fit(quick)["errors"]["sideways"], 1.6 * fit(slow)["errors"]["sideways"])

    def test_too_few_say_nothing(self):
        self.assertIsNone(fit([]))
        self.assertIsNone(fit(comparisons(14)))
        self.assertIsNone(fit([pair._replace(speed=None) for pair in comparisons(100)]))

    def test_what_moves_by_itself_has_no_say(self):
        pairs = comparisons(150, noise=3.0, **self.WRONG)
        larger = [pair._replace(box=(*pair.box[:2], pair.box[2] + 40, pair.box[3] + 30)) for pair in comparisons(150)]
        both, numbers = pairs + larger, [0] * len(pairs) + [box_check.ITSELF] * len(larger)
        self.assertEqual(fitted(both, steady(both), 0.0, numbers), fitted(pairs, steady(pairs), 0.0, [0] * len(pairs)))

    def test_what_is_cut_off_is_not_asked(self):
        pair = comparisons(1)[0]
        whole = {axis for axis, _off, _place in box_check.offsets(pair)}
        self.assertEqual(whole, {0, 1})
        low = pair._replace(thing=(*pair.thing[:3], HIGH - 3.0))
        self.assertEqual([axis for axis, *_rest in box_check.offsets(low)], [0])
        edge = pair._replace(box=((WIDE - PANEL) / 2, *pair.box[1:]))
        self.assertEqual([axis for axis, *_rest in box_check.offsets(edge)], [1])


@unittest.skipIf(np is None, "needs NumPy and OpenCV")
class TravelTests(unittest.TestCase):
    def test_how_fast_the_room_goes_by(self):
        room, travel = wall(), Travel()
        for index in range(6):
            travel.picture(index / 5, seen_from(room, 4.0 * index / 5, -1.5 * index / 5))
        right, down = travel.speed(3 / 5)
        self.assertAlmostEqual(right / DEGREE, -4.0, delta=0.1)
        self.assertAlmostEqual(down / DEGREE, 1.5, delta=0.1)
        self.assertIsNone(travel.speed(0.0))  # Nothing before it,
        self.assertIsNone(travel.speed(1.0))  # nothing after it.

    def test_quick_turns_and_what_our_drawing_does_meanwhile(self):
        # Signs and lines of ours that come late and move otherwise than the room: they are not followed.
        room, travel, found = wall(), Travel(), []
        for index in range(12):
            yaw, pitch = 8 * math.sin(index * 0.9), 3 * math.sin(index * 0.7)  # Up to 7 degrees from one to the next.
            boxes = on_panel(8 * math.sin(index * 0.9 - 1.5), 3 * math.sin(index * 0.7 - 1.2))
            picture = with_panel(seen_from(room, yaw, pitch), boxes)
            seen = boxes_in(picture)
            travel.picture(index / 5, without_boxes(levelled(picture, seen), seen), seen.boxes)
            found.append((yaw, pitch))
        self.assertEqual(len(travel.paths), 1)
        for (_at, right, down), (yaw, pitch) in zip(travel.paths[0], found):
            self.assertAlmostEqual(right / DEGREE, found[0][0] - yaw, delta=0.2)
            self.assertAlmostEqual(down / DEGREE, found[0][1] - pitch, delta=0.2)

    def test_something_that_moves_by_itself_is_not_the_room(self):
        room, travel = wall(), Travel()
        rng = np.random.default_rng(2)
        cloth = cv2.resize(rng.integers(30, 220, (12, 9, 3), np.uint8), (170, 300), interpolation=cv2.INTER_NEAREST)
        for index in range(8):
            view = seen_from(room, 0.5 * index, 0)
            view[180:480, 80 + 45 * index:250 + 45 * index] = cloth  # Somebody walks through.
            travel.picture(index / 5, view)
        self.assertEqual(len(travel.paths), 1)
        self.assertAlmostEqual(travel.paths[0][-1][1] / DEGREE, -3.5, delta=0.3)

    def test_pictures_far_apart_in_time_or_of_another_place_say_nothing(self):
        room, travel = wall(), Travel()
        other = np.random.default_rng(9).integers(0, 255, (HIGH, WIDE, 3), np.uint8)
        here = seen_from(room, 1, 0)
        for at, view in ((0.0, seen_from(room, 0, 0)), (1.0, here), (1.2, other), (1.4, here)):
            travel.picture(at, view)
        self.assertEqual([len(path) for path in travel.paths], [1, 1, 1, 1])
        self.assertIsNone(travel.moved(1.2, 0.1))
        self.assertEqual(travel.moved(1.2, 0.0), (0.0, 0.0))

    def test_how_far_the_room_moved_in_the_last_moments(self):
        travel = Travel()
        for at_s, move in ((0.0, None), (0.2, (10.0, 0.0)), (0.5, (30.0, -6.0)), (0.6, (0.0, 0.0)), (1.6, None)):
            travel.add(at_s, move)
        self.assertEqual(travel.moved(0.6, 0.1), (0.0, 0.0))
        for for_s, right, down in ((0.4, 30.0, -6.0), (0.5, 35.0, -6.0), (0.6, 40.0, -6.0), (0.25, 15.0, -3.0)):
            moved = travel.moved(0.6, for_s)
            self.assertAlmostEqual(moved[0], right)
            self.assertAlmostEqual(moved[1], down)
        self.assertIsNone(travel.moved(0.6, 0.7))  # Before the first picture of the stretch.
        self.assertAlmostEqual(travel.speed(0.5)[0], 75.0)
        self.assertAlmostEqual(travel.speed(0.5)[1], -15.0)
        self.assertEqual(travel.where(0.5), (0, 40.0, -6.0))
        self.assertEqual(travel.where(1.6), (1, 0.0, 0.0))
        self.assertIsNone(travel.speed(1.6))


@unittest.skipIf(np is None, "needs NumPy and OpenCV")
class WholeCheckTests(unittest.TestCase):
    """A head that looks around for twelve seconds, and an app whose boxes are off by a known amount and late."""
    LATE = 0.12

    @classmethod
    def setUpClass(cls):
        cls.alignment = Alignment(1.06, 0.95, 0.02, -0.025, 0)
        cls.check, cls.exact = cls.run_with(cls.alignment, cls.LATE, 60), cls.run_with(Alignment(), 0.0)
        cls.report = cls.check.report(cls.alignment)

    @staticmethod
    def head(at_s):
        return 5.0 * math.sin(at_s * 1.1), 2.5 * math.sin(at_s * 0.7 + 1)

    @classmethod
    def run_with(cls, alignment, late, pictures=45):
        room, check = wall(), BoxCheck(ByColour())
        for index in range(pictures):
            at = index / 5
            check.look(with_panel(seen_from(room, *cls.head(at)), on_panel(*cls.head(at - late), alignment)), at)
        return check

    def test_the_numbers(self):
        report, fit = self.report, self.report["fit"]
        self.assertEqual((report["pictures"], report["pictures_with_boxes"]), (60, 60))
        self.assertGreater(report["compared"], 180)
        self.assertAlmostEqual(fit["sideways_deg"]["value"], 0.02 * PANEL / DEGREE, delta=0.15)
        self.assertAlmostEqual(fit["updown_deg"]["value"], -0.025 * PANEL / DEGREE, delta=0.15)
        self.assertAlmostEqual(fit["spread_sideways_percent"]["value"], 6.0, delta=1.5)
        self.assertAlmostEqual(fit["spread_updown_percent"]["value"], -5.0, delta=1.5)
        self.assertAlmostEqual(fit["behind_ms"]["value"], 1000 * self.LATE, delta=25)
        self.assertEqual(report["line_colour_drawn_rgb"], [42, 240, 255])
        self.assertLess(max(abs(a - b) for a, b in zip(report["line_colour_rgb"], report["line_colour_drawn_rgb"])), 40)
        self.assertGreater(report["clear_things_with_a_box"], 0.7 * report["clear_things"])
        self.assertLess(report["tilt_deg"]["p90"], 0.2)

    def test_the_alignment_to_try_puts_the_boxes_on_the_things(self):
        self.assertEqual(self.report["alignment"]["used"], self.alignment.report())
        better = Alignment(**self.report["alignment"]["to_try"])
        self.assertLess(max(abs(better.scale_x - 1), abs(better.scale_y - 1)), 0.015)
        self.assertLess(max(abs(better.offset_x), abs(better.offset_y)), 0.003)
        self.assertEqual(better.turn, self.alignment.turn)

    def test_boxes_that_are_very_late_are_not_taken_for_other_things_boxes(self):
        # Half a second late, a box lies beside another thing whenever the head turns fast.
        report = self.run_with(Alignment(), 0.45).report()
        self.assertAlmostEqual(report["fit"]["behind_ms"]["value"], 450, delta=60)
        self.assertGreater(report["compared"], 3 * report["pictures"])

    def test_boxes_of_which_some_are_white_are_measured_by_the_others(self):
        # As the app draws them since item L40: by the score. Every third box is unsure, so white, and is not looked for.
        room, check = wall(), BoxCheck(ByColour())
        for index in range(60):
            at = index / 5
            boxes = on_panel(*self.head(at - self.LATE), self.alignment)
            sure = [(1.0, 0.0, 1.0)[place % 3] for place in range(len(boxes))]
            check.look(with_panel(seen_from(room, *self.head(at)), boxes, sure=sure), at)
        report = check.report(self.alignment)
        self.assertTrue(0.5 * self.report["boxes"] < report["boxes"] < 0.8 * self.report["boxes"], report["boxes"])
        for name, number in report["fit"].items():
            if isinstance(number, dict):
                self.assertTrue(number["known"], name)
                self.assertAlmostEqual(number["value"], self.report["fit"][name]["value"],
                                       delta=30 if name == "behind_ms" else 2 if name.endswith("percent") else 0.2, msg=name)

    def test_what_was_not_seen_is_not_guessed(self):
        # A head that keeps still, and things in the middle only: nothing is known of delay and edges, and it says so.
        check = BoxCheck(ByColour())
        check.seen = [(pair.at_s, [box_check.SeenBox(*pair.box, (1.0,) * 4)], [("chair", 0.9, pair.thing)], 0.0)
                      for pair in comparisons(60, updown=8.0, height=4.0, noise=6.0)]
        for at in range(60):
            check.travel.add(at / 5, (0.01 * (at % 3 - 1), 0.0) if at else None)
        report = check.report(Alignment())
        self.assertFalse(report["fit"]["behind_ms"]["known"])
        self.assertFalse(report["fit"]["spread_updown_percent"]["known"])
        self.assertIsNone(report["alignment"]["to_try"])
        said = " ".join(report["summary"])
        self.assertIn("The head turned too little to say how late they are.", said)
        self.assertIn("Not enough was seen near the upper and lower edge", said)
        self.assertNotIn("ms late", said)

    def test_boxes_that_are_right_are_said_to_be(self):
        report = self.exact.report(Alignment())
        # A line painted out over a thing's very edge leaves that edge uncertain by about a pixel, a tenth of a degree.
        self.assertLess(max(abs(report["fit"][name]["value"]) for name in ("sideways_deg", "updown_deg")), 0.2)
        self.assertLess(abs(report["fit"]["behind_ms"]["value"]), 15)
        for block in (report["still"], report["turning"]):
            self.assertEqual((block["on"], block["touching"], block["off"]), (block["compared"], 0, 0))
        self.assertTrue(all(report["fit"][name]["known"] for name in ("sideways_deg", "updown_deg", "behind_ms")))

    def test_the_view_in_nine_parts(self):
        parts = self.report["places"]
        self.assertEqual([len(row) for row in parts], [3, 3, 3])
        seen = [part for row in parts for part in row if part["values"] >= 10 and part["sideways_deg"] is not None]
        self.assertGreaterEqual(len(seen), 4)
        # Spread too wide: on the left the boxes are further left of their things than on the right.
        self.assertLess(parts[1][0]["sideways_deg"], parts[1][2]["sideways_deg"])

    def test_a_names_letters_are_too_pale_to_be_looked_at_as_lines(self):
        # Also once the check has learnt how strong a line is in the pictures it gets: they show a thin line paler than it
        # is drawn. Nine made-up rooms gave 163 where ``FULL`` is 198; letters are as thin, and are shown paler too.
        red, *others = SURE.ink
        self.assertLess(min(others) - red, 0.96 * box_check.CYAN * 163)
        self.assertGreater(min(others) - red, 60)  # And yet they are cyan, beside an unsure name's white.

    def test_with_our_lines_left_in_it_would_be_wrong(self):
        # Why the lines are painted out: the recognizer is not to see them.
        for picture in self.check.detector.pictures[::7]:
            self.assertEqual(int((box_check.cyan_in(picture) > 90).sum() > 400), 0)

    def test_no_name_of_a_thing_is_in_the_report(self):
        self.assertNotIn("chair", json.dumps(self.report))

    def test_only_numbers_are_kept(self):
        text = json.dumps({name: value for name, value in self.report.items() if name not in ("comparisons", "room")})
        self.assertLess(len(text), 4000)

        def only_numbers(value):
            if isinstance(value, dict):
                return all(isinstance(key, str) and only_numbers(item) for key, item in value.items())
            return all(map(only_numbers, value)) if isinstance(value, (list, tuple)) else (
                value is None or type(value) in (bool, int, float, str))
        self.assertTrue(only_numbers(self.report))
        self.assertFalse([item for seen in self.check.seen for item in seen if isinstance(item, np.ndarray)])

    def test_the_comparisons_are_listed_so_that_the_sums_can_be_done_anew(self):
        lines, again = self.report["comparisons"], []
        self.assertEqual(len(lines), self.report["compared"])
        for line in lines:
            at, thing, score, *sides = line.split()
            self.assertEqual((thing.isdecimal(), len(sides)), (True, 10))
            speed = None if sides[8] == "-" else (float(sides[8]), float(sides[9]))
            box, thing = tuple(map(float, sides[:4])), tuple(map(float, sides[4:8]))
            again.append(Compared(float(at), box, thing, "", float(score), speed))
        travel = Travel()
        way = [tuple(map(float, line.split())) for line in self.report["room"]]
        self.assertEqual(len(way), self.report["pictures"])
        for number, at, right, down in way:
            path = travel.paths[int(number)][-1] if number < len(travel.paths) else None
            travel.add(at, path and (right - path[1], down - path[2]))
        fit = fitted(again, travel.moved)
        self.assertAlmostEqual(fit["sideways"] / DEGREE, self.report["fit"]["sideways_deg"]["value"], delta=0.03)
        self.assertAlmostEqual(1000 * fit["behind_s"], self.report["fit"]["behind_ms"]["value"], delta=5)
        many = comparisons(100) * 40
        self.assertLessEqual(len(box_check.listed(many, range(len(many)))), box_check.LISTED)
        self.assertEqual(box_check.listed([], []), [])
        (line,) = box_check.listed([many[0]._replace(speed=None)], [7])
        self.assertTrue(line.startswith("0.00 7 0.90 ") and line.endswith(" - -"), line)

    def test_plain_sentences(self):
        said = self.report["summary"]
        self.assertTrue(all(line.endswith(".") for line in said))
        text = " ".join(said)
        for words in ("60 pictures", "degrees too far right sideways", "degrees too high up and down", "ms late",
                      "one eye's"):
            self.assertIn(words, text)

    def test_a_stream_that_stands_still_says_nothing_new(self):
        check, picture = BoxCheck(ByColour()), with_panel(seen_from(wall(), 2, 1), on_panel(1, 1))
        for index in range(40):
            check.look(picture, index / 5)
        report = check.report(Alignment())
        self.assertEqual((report["pictures"], report["pictures_unchanged"]), (1, 39))
        self.assertIsNone(report["fit"])
        self.assertIn("the stream may stand still", " ".join(report["summary"]))

    def test_a_picture_of_another_shape_is_refused(self):
        with self.assertRaisesRegex(ValueError, "1024 x 1024"):
            BoxCheck(ByColour()).look(np.zeros((1024, 1024, 3), np.uint8), 0.0)

    def test_a_recognizer_gone_wild_is_no_harm(self):
        boxes = ((0, 0, float("inf"), 5), (float("nan"), 1, 2, 3), (5, 5, 5, 9), (9, 5, 5, 9), (100, 100, 200, 200))

        class Wild:
            def detect(self, picture, threshold):
                return SimpleNamespace(detections=[SimpleNamespace(label="chair", confidence=0.9, box_xyxy=box)
                                                   for box in boxes])
        check = BoxCheck(Wild())
        for index in range(3):
            check.look(with_panel(seen_from(wall(), index, 0), on_panel(0, 0)), index / 5)
        self.assertEqual({len(things) for _at, _boxes, things, _tilt in check.seen}, {1})
        json.dumps(check.report(Alignment()))

    def test_nothing_seen_is_a_report_too(self):
        empty = BoxCheck(ByColour()).report(Alignment())
        self.assertEqual([empty[name] for name in ("pictures", "boxes", "compared", "fit", "alignment")],
                         [0, 0, 0, None, None])
        json.dumps(empty)
        self.assertIn("Too few comparisons", empty["summary"][-1])
        check = BoxCheck(ByColour())
        check.look(np.zeros((1080, 1920, 3), np.uint8), 0.0)
        self.assertEqual(check.report()["pictures_with_boxes"], 0)


def looked(things, head, alignment, late, pictures=45):
    """The report of a check in a room with other ``things``."""
    with patch.object(sys.modules[__name__], "THINGS", things):
        room, check = wall(), BoxCheck(ByColour())
        for index in range(pictures):
            at = index / 5
            check.look(with_panel(seen_from(room, *head(at)), on_panel(*head(at - late), alignment)), at)
        return check.report(alignment)


def counted(things, head, late, looks=150):
    """The report of a check that was given numbers for pictures, five looks a second: ``things(at_s)`` on the wall as a
    recognizer finds them that shakes a little and misses one in ten, and the app's boxes of them, ``late`` seconds
    behind. What reaches beyond the picture, or the panel, is cut off there."""
    def shown(then, across, down):
        for thing in things(then):
            whole = in_view(thing, *head(then))
            x0, y0, x1, y1 = (min(max(side, -most), most) for side, most in zip(whole, (across, down) * 2))
            if (x1 - x0) * (y1 - y0) > 0.4 * (whole[2] - whole[0]) * (whole[3] - whole[1]) and rng.random() > 0.1:
                yield tuple(np.add((x0, y0, x1, y1), (WIDE / 2, HIGH / 2) * 2) + rng.normal(0, 2, 4))
    check, rng, before = BoxCheck(ByColour()), np.random.default_rng(1), None
    for at in np.arange(looks) / 5:
        seen, boxes = list(shown(at, 0.55 * PANEL, HIGH / 2)), list(shown(at - late, PANEL / 2, PANEL / 2))
        check.seen.append((at, tuple(box_check.SeenBox(*box, (1.0,) * 4) for box in boxes),
                           [("chair", 0.9, thing) for thing in seen], 0.0))
        check.travel.add(at, before and tuple((was - now) * DEGREE for was, now in zip(before, head(at))))
        before = head(at)
    return check.report(Alignment())


def shifted(right=0.0, down=0.0):
    return Alignment(1, 1, right * DEGREE / PANEL, down * DEGREE / PANEL, 0)


@unittest.skipIf(np is None, "needs NumPy and OpenCV")
class HardCaseTests(unittest.TestCase):
    """Cases in which a check could give a wrong number and be sure of it (independent review, 2026-12-24)."""

    def test_alike_things_side_by_side(self):
        # Each box lies nearer to the next thing than to its own. Another answer explains nearly as many: it says so.
        report = looked(tuple((-12 + 6 * k, 0, 5, 6) for k in range(5)), WholeCheckTests.head, shifted(right=3.9), 0.2)
        self.assertFalse(report["only_answer"])
        self.assertFalse(any(number["known"] for number in report["fit"].values() if isinstance(number, dict)))
        self.assertIsNone(report["alignment"]["to_try"])
        self.assertIn("cannot be told which box belongs to which", report["summary"][-1])

    def test_four_alike_things_of_which_box_and_judge_miss_one_each(self):
        # The recognizer here never finds the first of the row, and the app has no box on the last: moved on by one,
        # every box has its thing. (Numbers only.)
        for off in (1.0, 2.0, 3.0):
            check, rng, before = BoxCheck(ByColour()), np.random.default_rng(1), None
            for look in range(120):
                head = 5 * math.sin(look / 5), 2.5 * math.sin(look / 7)
                spots = [(WIDE / 2 + (6 * k - 9 - head[0]) * DEGREE, HIGH / 2 - head[1] * DEGREE) for k in range(4)]
                boxes, things = [], []
                for k, (x, y) in enumerate(spots):
                    if k < 3:
                        a, b = rng.normal(0, 2, 2) + (x + off * DEGREE, y)
                        boxes.append(box_check.SeenBox(a - 23, b - 38, a + 23, b + 38, (1.0,) * 4))
                    if k > 0:
                        a, b = rng.normal(0, 2, 2) + (x, y)
                        things.append(("chair", 0.9, (a - 23, b - 38, a + 23, b + 38)))
                check.seen.append((look / 5, tuple(boxes), things, 0.0))
                check.travel.add(look / 5, before and tuple((was - now) * DEGREE for was, now in zip(before, head)))
                before = head
            report = check.report(Alignment())
            self.assertFalse(report["only_answer"], off)
            self.assertIsNone(report["alignment"]["to_try"])

    def test_somebody_the_wearer_looks_after(self):
        # One person, kept in the middle of the view by a turning head: the box seems never late, and says nothing.
        room, check = wall(), BoxCheck(ByColour())
        for at in range(50):
            yaw = 8 * math.sin(at / 5)
            view = seen_from(room, yaw, 0)
            view[(3 * (view[..., 2].astype(int) - view[..., 1])) > 40] = 150  # Nothing else that has a box.
            x0, y0, x1, y1 = (round(side) for side in in_picture((210, 160, 290, 340)))
            view[y0:y1, x0:x1] = (40, 45, 190)
            boxes = [PanelBox("person", 0.9, (210, 160, 290, 340))] if at % 10 else []
            check.look(with_panel(view, boxes), at / 5)
        report = check.report(Alignment())
        self.assertGreater(report["compared_with_what_moves"], 0.8 * report["compared"])
        self.assertIsNone(report["fit"])
        self.assertIn("moved by itself", " ".join(report["summary"]))

    def test_somebody_who_walks_past_the_wearer(self):
        # Followed with the head at a walking pace, a person goes further from look to look than one thing is taken to.
        def walk(at_s, speed):  # To and fro on the wall, degrees a second.
            return 50 / math.pi * math.asin(math.sin(math.pi * at_s * speed / 50))
        for speed in (12, 17, 27):
            with self.subTest(speed=speed):
                report = counted(lambda at: ((walk(at, speed), 2, 9, 26),), lambda at: (walk(at - 0.15, speed), 0.0), 0.3)
                self.assertGreater(report["compared_with_what_moves"], report["compared"] / 2)
                self.assertFalse(any(number["known"] for number in (report["fit"] or {}).values()
                                     if isinstance(number, dict)))
                self.assertIn("moved by itself", report["summary"][-1])

    def test_a_head_that_turns_far_makes_nothing_move_by_itself(self):
        # Further out in the picture everything goes by faster, and alike things come to stand where others stood.
        for things in (THINGS, tuple((-15 + 6 * k, 3, 5, 7) for k in range(6))):
            report = counted(lambda _at: things, lambda at: (30 * math.sin(0.8 * at), 8 * math.sin(0.5 * at + 1)), 0.25)
            self.assertLess(report["compared_with_what_moves"], 0.15 * report["compared"])
            self.assertAlmostEqual(report["fit"]["behind_ms"]["value"], 250, delta=25)
            self.assertNotIn("moved by itself", " ".join(report["summary"]))

    def test_boxes_later_than_it_can_measure(self):
        report = counted(lambda _at: THINGS, WholeCheckTests.head, 0.8)
        self.assertFalse(report["fit"]["behind_ms"]["known"])
        self.assertIn("When the head turns they are drawn 600 ms late or more.", report["summary"])

    def test_a_delay_that_is_hard_to_believe_is_not_known(self):
        fit = dict.fromkeys(("sideways", "updown", "spread_x", "spread_y"), 0.0)
        for late, known in ((0.3, True), (box_check.MOST_LATE, False)):
            numbers = box_check.in_degrees({**fit, "behind_s": late, "errors": dict.fromkeys((*fit, "behind_s"), 0.0),
                                            "noise": 1.0, "values": 99, "things": 4}, True)
            self.assertEqual(numbers["behind_ms"]["known"], known)

    def test_when_another_answer_is_as_good(self):
        def answer(right=0.0, down=0.0, late=0.2):
            return {"sideways": right * DEGREE, "updown": down * DEGREE, "behind_s": late}
        check = BoxCheck(ByColour())
        for other, as_many, only in (
                (answer(6), 80, False), (answer(6), 55, True), (answer(0, -6), 65, False), (None, 0, True),
                (answer(late=0.5), 90, False), (answer(late=0.25), 99, True), (answer(1), 99, True)):
            with self.subTest(other=other, as_many=as_many):
                answers = iter([([], other, as_many), ([], answer(), 100)])
                with patch.object(check, "answer", lambda _wrong: next(answers, ([], None, 0))), \
                        patch.object(check, "pairs", lambda *_wrong: ([], 0.0)):
                    _pairs, fit, sure = check.judged()
                self.assertEqual((fit, sure), (answer(), only))

    def test_two_alike_things_among_others(self):
        things = (-6, 2, 5, 7), (0, 2, 5, 7), (12, -6, 9, 6), (-15, -7, 7, 5)
        report = looked(things, WholeCheckTests.head, shifted(right=5.0), 0.2)
        self.assertTrue(report["only_answer"])
        self.assertAlmostEqual(report["fit"]["sideways_deg"]["value"], 5.0, delta=0.25)

    def test_a_swinging_head_and_late_boxes_are_not_boxes_drawn_in(self):
        def swing(at_s):
            return 15 * math.sin(1.5 * at_s), 4 * math.sin(0.7 * at_s)
        report = looked(THINGS, swing, Alignment(), 0.3, 60)
        self.assertLess(abs(report["fit"]["spread_sideways_percent"]["value"]), 2.0)
        self.assertAlmostEqual(report["fit"]["behind_ms"]["value"], 300, delta=30)

    def test_too_few_things_say_nothing_of_where_boxes_sit(self):
        report = looked(THINGS[1:3], WholeCheckTests.head, shifted(right=2.0), 0.2)
        self.assertEqual(report["things"], 2)
        self.assertFalse(report["fit"]["sideways_deg"]["known"])
        self.assertTrue(report["fit"]["behind_ms"]["known"])
        self.assertIsNone(report["alignment"]["to_try"])
        self.assertIn("Too few different things", " ".join(report["summary"]))

    def test_errors_allow_for_things_always_seen_a_little_wrong(self):
        # Five things, each found wrong by the same few pixels in every look, another way in every trial.
        rng, near, trials = np.random.default_rng(3), 0, 40
        for _ in range(trials):
            pairs, wrong = [], rng.normal(0, 5, (5, 2))
            spots = np.stack([rng.uniform(-220, 220, 5), rng.uniform(-130, 130, 5)], axis=1)
            for look in range(60):
                for number, ((x, y), (dx, dy)) in enumerate(zip(spots, wrong)):
                    thing = WIDE / 2 + x - 40, HIGH / 2 + y - 40, WIDE / 2 + x + 40, HIGH / 2 + y + 40
                    box = thing[0] + dx, thing[1] + dy, thing[2] + dx, thing[3] + dy
                    pairs.append((number, Compared(look / 5, box, thing, "chair", 0.9, (0.0, 0.0))))
            numbers, pairs = zip(*pairs)
            found = fitted(pairs, steady(pairs), 0.0, numbers)
            near += abs(found["sideways"]) < 2 * found["errors"]["sideways"]
        self.assertGreaterEqual(near, 0.8 * trials)  # Not allowing for it, it was half of them.

    def test_which_thing_is_which(self):
        travel, pairs = Travel(), []
        for index, move in enumerate((None, (10.0, 0.0), (10.0, 0.0), None, (5.0, 0.0))):
            travel.add(index / 5, move)
            for x, wide in ((300, 50), (420, 50), (600, 120)):
                left = x + (20 if index > 2 else 10 * index)
                pairs.append(Compared(index / 5, (0, 0, 1, 1), (left, 200, left + wide, 280), "", 0.9, None))
        numbers = box_check.numbered(pairs, travel.where)
        self.assertEqual(numbers[:9], [0, 1, 2] * 3)
        # After the break the one large thing is known again, and nothing becomes many things.
        self.assertEqual({numbers[index] for index in (11, 14)}, {2})
        self.assertLessEqual(set(numbers), {0, 1, 2, 3})
        # Boxes all over the place are not more things than a room has: the sums end soon, whatever was seen.
        numbers = box_check.numbered(comparisons(900), lambda _at: (0, 0.0, 0.0))
        self.assertLessEqual(max(numbers), box_check.MOST_THINGS)

    def test_the_alignment_named(self):
        fit = {"sideways": 13.0, "updown": -6.5, "spread_x": 0.1, "spread_y": -0.05}
        better = box_check.better(Alignment(1.1, 0.95, 0.05, -0.02, 90), fit)
        self.assertEqual(better, {"scale_x": 1.0, "scale_y": 1.0, "offset_x": round((0.05 - 13 / PANEL) / 1.1, 4),
                                  "offset_y": round((-0.02 + 6.5 / PANEL) / 0.95, 4), "turn": 90})


class ModuleTests(unittest.TestCase):
    def test_it_opens_nothing_and_saves_nothing(self):
        tree = ast.parse(MODULE.read_text())
        names = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)
                 for alias in node.names}
        self.assertLessEqual(names, {"cv2", "hashlib", "math", "numpy"})
        self.assertLessEqual({node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)},
                             {"box_neon", "collections", "contract"})
        calls = {node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                 for node in ast.walk(tree) if isinstance(node, ast.Call)}
        self.assertFalse(calls & {"open", "imwrite", "imencode", "save", "tofile", "tobytes", "imshow", "write",
                                  "dump"})


if __name__ == "__main__":
    unittest.main()
