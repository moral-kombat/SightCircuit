"""The boxes in the app's look (work-order item L35), as geometry and as pixels.

All scenes are names and rectangles written here or drawn at random; no picture is read. Cloud checks only: nothing
here displays anything, and a panel drawn in the cloud is not the panel seen in the headset.
"""
import ast
from dataclasses import replace
import inspect
from pathlib import Path
import random
import unittest

from sightcircuit.detection import class_names
from sightcircuit.hud import app_look, box_neon
from sightcircuit.hud.box_neon import draw_neon_boxes, neon_layout
from sightcircuit.hud.box_render import PLACEMENTS, layout, outline_rect, plate_places
from sightcircuit.hud.contract import BOX_PANEL_CONFIG as CONFIG
from sightcircuit.hud.contract import PanelBox, row_label
from sightcircuit.labels import canonical
from tests.test_hud_box_panel import SCENES, contrast, digest, touch

try:
    import numpy as np
except ImportError:
    np = None
ROOT = Path(__file__).resolve().parents[1]
W, H, BAND = CONFIG.width_px, CONFIG.height_px, CONFIG.outline_band_px
# The names the wearer can read: what either detector knows, as ``camera_stage.plain_names`` writes it.
NAMES = sorted({canonical(name) for detector in ("mobilenet-ssd", "yolox-nano") for name in class_names(detector)})
# Digests of the RGBA bytes: whole numbers all the way, so they are the same on every machine and with every NumPy.
SCENE_DIGESTS = {
    "empty": "30e14955ebf1352266dc2ff8067e68104607e750abb9d3b36582b8af909fcb58",
    "one": "f344b845b7032d3cb79967d51e41dbaca074b4746fd42d7454b385519a562049",
    "edges": "99e8ad3c97a73899c76bda098675c004565d2403ee8cab745073c01cfb08be89",
    "tiny": "50281bcff2e34fc0ea7a40d69ca5256362512ea96e99527cf1c3bef91061b6cb",
    "full": "b3ec2459fa7e1194725ad9f8870ede426f6b6dc6c19e78ac804b391ec76af126",
    "alphabet": "909c9f91b13a626295ef35dc22f3cf577659e275fdec077d3491509cd04912ec",
}


def random_boxes(generator, count=None, sizes=(1, 14, 30, 60, 200, W), names=(*NAMES[::7], "W" * 20, "_", "-", "x_1 - 2")):
    boxes = []
    for index in range(count or generator.randint(1, CONFIG.max_boxes)):
        x0, y0 = generator.randint(0, W - 1), generator.randint(0, H - 1)
        if generator.random() < 0.3:
            x0 = generator.choice((0, x0))
            y0 = generator.choice((0, y0))
        x1 = generator.randint(x0 + 1, min(W, x0 + generator.choice(sizes)))
        y1 = generator.randint(y0 + 1, min(H, y0 + generator.choice(sizes)))
        boxes.append(PanelBox(generator.choice(names), 1 - index / 10, (x0, y0, x1, y1)))
    return tuple(boxes)


def between(name):
    """The clear pixels between each two neighbouring letters of a name."""
    letters = box_neon.placed(name)[1]
    return [after - before - box_neon.letter_lines(character)[1]
            for (character, before), (_, after) in zip(letters, letters[1:])]


class NeonLayoutTests(unittest.TestCase):
    """Where things go: ``box_render``'s rules, for these larger letters and lower plates."""

    def test_the_rules_are_the_plain_looks_for_smaller_plates(self):
        for name, boxes in SCENES.items():
            with self.subTest(scene=name):
                plain, neon = layout(boxes, CONFIG), neon_layout(boxes, CONFIG)
                self.assertEqual([box.rect for box in neon], [box.rect for box in plain])
                # But for the sides on the panel's edge: the plain look leaves them open.
                self.assertEqual({box.opened for box in neon} - {(False,) * 4}, set())
                self.assertEqual([(box.casing, box.core) for box in neon],
                                 [(box.casing, box.core) for box in layout(boxes, CONFIG, closed=True)])
        (box,) = neon_layout(SCENES["one"], CONFIG)
        self.assertEqual((box.text, box.placement, box.plate), ("bottle", "above", (200, 131, 200 + 76, 150)))

    def test_every_name_a_detector_knows_is_written_whole(self):
        self.assertGreaterEqual(len(NAMES), 80)
        for name in NAMES:
            (box,) = neon_layout((PanelBox(name, 0.9, (150, 200, 350, 300)),), CONFIG)
            self.assertEqual(box.text, name)

    def test_the_strength_of_a_match_stands_after_its_name_and_gives_way_before_a_letter_does(self):
        without = []
        for name in NAMES:
            (box,) = neon_layout((PanelBox(name, 0.9, (150, 200, 350, 300)),), CONFIG, (), (88,))
            self.assertIn(box.text, (name, f"{name} 88%"))
            without += [name] * (box.text == name)
        self.assertEqual(without, ["baseball glove"])  # It is wider with the number than any name may be.
        written, inside = box_neon.lettering(CONFIG), 0
        for wide in range(20, 220):  # A box that fills the panel's height, ever wider: inside it as soon as both have room.
            (box,) = neon_layout((PanelBox("potted plant", 0.9, (4, 0, 4 + wide, H)),), CONFIG, ("inside",), (7,))
            left, _top, right, _bottom = written.room(box.rect, box.opened)
            fits = written.width("potted plant 7%") + 2 * written.pad_px <= right - left
            self.assertEqual((box.text, box.placement), ("potted plant 7%", "inside" if fits else "right"))
            inside += fits
        self.assertTrue(0 < inside < 200)

    def test_a_name_without_room_for_its_number_keeps_its_letters_and_then_its_place(self):
        dog, cat = PanelBox("dog", 0.9, (221, 17, 511, 497)), PanelBox("cat", 0.9, (68, 7, 107, 505))
        for boxes, strengths, expected in (
                ((dog, cat), (87, 72), [("dog 87%", "right"), ("cat", "right")]),  # Beside the dog: no number, and no "C".
                ((PanelBox("potted plant", 0.9, (176, 0, 331, 512)),), (64,), [("potted plant", "inside")]),
                ((PanelBox("cat", 0.9, (0, 0, W, H)),), (64,), [("cat 64%", "inside")])):
            placed = neon_layout(boxes, CONFIG, (), strengths)
            found = [(box.text, box.placement) for box in placed]
            self.assertEqual([text for text, _ in found], [text for text, _ in expected], found)
            # It stays where it stood, though another place would be as good, with its number or without.
            for place in ("inside", "right", "left", "above", "below"):
                again = neon_layout(boxes, CONFIG, [place] * len(boxes), strengths)
                once_more = neon_layout(boxes, CONFIG, [box.placement for box in again], strengths)
                self.assertEqual([box.plate for box in once_more], [box.plate for box in again])

    def test_a_number_costs_no_letter_and_hardly_a_place_in_random_scenes(self):
        generator, cut, moved, numbered = random.Random(49), [0, 0], [0, 0], 0
        for _ in range(600):
            boxes = []
            for _ in range(generator.randint(1, 5)):  # Many of them tall, with no room above or below.
                wide, high = generator.choice(((30, 110), (110, 400))), generator.choice(((60, 300), (430, 510)))
                wide, high = generator.randint(*wide), generator.randint(*high)
                x0, y0 = generator.randint(1, W - 1 - wide), generator.randint(1, H - 1 - high)
                boxes.append(PanelBox(generator.choice(NAMES), 0.9, (x0, y0, x0 + wide, y0 + high)))
            strengths, stood = [generator.randint(40, 99) for _ in boxes], [None, None]
            for _ in range(4):  # The boxes shake by a pixel.
                shaken = [PanelBox(box.label, box.confidence, tuple(side + generator.randint(-1, 1) for side in box.box_xyxy))
                          for box in boxes]
                for way, numbers in enumerate(((), strengths)):
                    placed = neon_layout(shaken, CONFIG, stood[way] or (), numbers)
                    cut[way] += sum(box.text not in (source.label, f"{source.label} {number}%")
                                    for box, source, number in zip(placed, shaken, strengths))
                    moved[way] += sum(was != box.placement for was, box in zip(stood[way] or (), placed))
                    stood[way] = [box.placement for box in placed]
                    numbered += way and sum(box.text.endswith("%") for box in placed)
        self.assertGreater(numbered, 6_000)
        self.assertLessEqual(cut[1], cut[0] + 2)  # A neighbour's number can still be in the way; its own never is.
        self.assertLess(moved[1], 2 * moved[0])

    def test_plates_with_numbers_keep_to_the_rules_for_random_scenes(self):
        generator, numbered = random.Random(48), 0
        for _ in range(1_000):
            boxes = random_boxes(generator, names=NAMES)
            strengths = [generator.randint(1, 99) for _ in boxes]
            for box, source, strength in zip(neon_layout(boxes, CONFIG, (), strengths), boxes, strengths):
                self.assertTrue(0 <= box.plate[0] < box.plate[2] <= W and 0 <= box.plate[1] < box.plate[3] <= H)
                self.assertFalse(any(touch(box.plate, strip) for strip in box.casing), (boxes, box))
                self.assertTrue(source.label.startswith(box.text) or box.text == f"{source.label} {strength}%", box.text)
                numbered += box.text.endswith("%")
        self.assertGreater(numbered, 2_500)

    def test_a_name_too_long_for_its_place_is_cut_by_these_letters(self):
        for rect, expected in (((150, 200, 350, 300), ("W" * 12, "above", (150, 181, 341, 200))),
                               ((190, 5, 322, 500), ("W" * 6, "inside", (194, 9, 295, 28)))):
            (box,) = neon_layout((PanelBox("W" * 20, 0.9, rect),), CONFIG)
            self.assertEqual((box.text, box.placement, box.plate), expected)

    def test_plates_stay_on_the_panel_and_off_their_own_outline_for_random_scenes(self):
        generator, places = random.Random(35), set()
        for index in range(3_000):
            boxes = random_boxes(generator)
            if index % 20 == 0:  # And one that leaves no room around it.
                x0, y0, x1, y1 = (generator.randint(0, 18) for _ in range(4))
                boxes = (PanelBox("bed", 1.0, (x0, y0, W - x1, H - y1)), *boxes[1:])
            for box in neon_layout(boxes, CONFIG):
                places.add(box.placement)
                self.assertTrue(0 <= box.plate[0] < box.plate[2] <= W and 0 <= box.plate[1] < box.plate[3] <= H)
                self.assertFalse(any(touch(box.plate, strip) for strip in box.casing), (boxes, box))
        self.assertEqual(places, set(PLACEMENTS))

    def test_a_name_is_cut_short_only_where_there_is_no_room_for_all_of_it(self):
        couch = PanelBox("couch", 0.9, (62, 214, 402, 400))
        bottles = PanelBox("bottle", 0.8, (330, 300, 358, 392)), PanelBox("bottle", 0.7, (366, 306, 392, 390))
        self.assertEqual([box.text for box in neon_layout((couch, *bottles), CONFIG)], ["couch", "bottle", "bottle"])
        self.assertIn("b", [box.text for box in layout((couch, *bottles), CONFIG)])  # The plain look keeps its rule.
        generator, written = random.Random(5), box_neon.lettering(CONFIG)
        for _ in range(1_500):
            boxes = random_boxes(generator, names=NAMES)
            placed = neon_layout(boxes, CONFIG)
            for index, (box, made) in enumerate(zip(boxes, placed)):
                if made.text != box.label:
                    whole = [plate for _, text, plate in plate_places(made.rect, made.opened, box.label, CONFIG, written)
                             if text == box.label]
                    self.assertTrue(all(any(touch(plate, other.plate) for other in placed[:index]) for plate in whole), boxes)

    def test_a_lone_box_of_any_size_anywhere_has_its_whole_name_beside_its_line(self):
        for name in ("tv", "bottle", "potted plant"):
            for wide in (1, 18, 60, 94, 200, W):
                for high in (1, 19, 75, 200, H):
                    for x0 in {*range(0, W - wide, 43), W - wide}:
                        for y0 in {*range(0, H - high, 43), H - high}:
                            (box,) = neon_layout((PanelBox(name, 0.9, (x0, y0, x0 + wide, y0 + high)),), CONFIG)
                            self.assertEqual(box.text, name)
                            self.assertFalse(any(touch(box.plate, strip) for strip in box.casing), box)
                            # The name lies over the thing itself only when the thing fills nearly the whole panel.
                            self.assertTrue(not touch(box.plate, box.rect) or min(wide, high) > 0.8 * H, box)

    def test_small_things_keep_their_whole_names_beside_a_large_one_in_a_row_and_as_they_grow(self):
        tv, person = neon_layout((PanelBox("tv", 0.9, (78, 0, W, 507)), PanelBox("person", 0.8, (14, 236, 32, 255))), CONFIG)
        self.assertEqual((tv.text, person.text, touch(person.plate, person.rect)), ("tv", "person", False))
        row = [PanelBox("bottle", 0.9 - index / 10, (100 + 34 * index, 200, 128 + 34 * index, 300)) for index in range(5)]
        self.assertEqual([box.text for box in neon_layout(row, CONFIG)], ["bottle"] * 5)
        places = {neon_layout((PanelBox("bottle", 0.9, (150, 200, 150 + wide, 200 + high)),), CONFIG)[0].plate
                  for wide in range(12, 130) for high in (12, 13, 75, 76, 129)}
        self.assertEqual(len(places), 1)  # A name stays put while its box grows by a pixel, and another.

    def test_a_plate_is_lit_on_just_the_edges_that_touch_its_boxs_line(self):
        cases = {"above": (200, 150, 300, 400), "below": (200, 5, 300, 200), "above_right": (500, 150, W, 400),
                 "below_right": (500, 5, W, 200), "right": (100, 5, 200, 505), "left": (400, 5, 500, 505), "inside": (20, 5, 500, 505)}
        self.assertEqual((set(cases), set(box_neon.STANDS)), (set(PLACEMENTS), set(PLACEMENTS)))
        for placement, rect in cases.items():
            for name, _, (left, upper, right, lower) in plate_places(rect, (False,) * 4, "tv", CONFIG, box_neon.lettering(CONFIG)):
                if name == placement:
                    x0, y0, x1, y1 = rect
                    touching = {"lower": lower == y0, "upper": upper in (y1, y0 + BAND), "left": left in (x1, x0 + BAND), "right": right == x0}
                    self.assertEqual({edge for edge, on in touching.items() if on}, set(box_neon.STANDS[placement]), placement)
                    break
            else:
                self.fail(placement)

    def test_a_name_stays_where_it_stood_while_it_can_stand_there_whole_and_clear_of_the_others(self):
        tall = PanelBox("tv", 0.9, (200, 150, 300, 300))
        self.assertEqual(neon_layout((tall,), CONFIG)[0].placement, "above")
        for stood in PLACEMENTS:  # Anywhere it has room: it moves only when it has none.
            self.assertEqual(neon_layout((tall,), CONFIG, (stood,))[0].placement, stood)
        low = PanelBox("tv", 0.9, (200, 150, 300, H))
        self.assertEqual(neon_layout((low,), CONFIG, ("below",))[0].placement, "above")
        beside = PanelBox("cup", 0.8, (200, 40, 300, 125))  # Its name below would lie over the first one's above.
        for stood, places in ((("above", "below"), ("above", "above")), ((None, "below"), ("above", "above")),
                              (("below", "below"), ("below", "below")), ((), ("above", "above")), (("above",), ("above", "above"))):
            self.assertEqual(tuple(box.placement for box in neon_layout((tall, beside), CONFIG, stood)), places, stood)
        wide = PanelBox("W" * 20, 0.9, (190, 5, 322, 500))  # A name that was cut stays cut only while it must.
        self.assertEqual(neon_layout((wide,), CONFIG, ("inside",))[0].placement, "inside")

    def test_a_box_counts_as_large_as_before_while_it_is_not_a_tenth_larger_or_smaller(self):
        from sightcircuit.hud.box_render import counts_as
        rect = (10, 10, 110, 110)  # 10,000 pixels.
        for before, counts in ((None, 10000), (10000, 10000), (9091, 9091), (9090, 10000), (11111, 11111), (11112, 10000), (400, 10000)):
            self.assertEqual(counts_as(rect, before), counts, before)
        cup, bowl = PanelBox("cup", 0.9, (100, 100, 200, 200)), PanelBox("bowl", 0.8, (150, 150, 248, 250))
        for sizes, counted, order in (((), (10000, 9800), [0, 1]), ((None, None), (10000, 9800), [0, 1]), ((9500, 9800), (9500, 9800), [1, 0]),
                                      ((9500,), (9500, 9800), [1, 0]), ((None, 10100), (10000, 10100), [1, 0]), ((8000, 9800), (10000, 9800), [0, 1])):
            placed = neon_layout((cup, bowl), CONFIG, sizes=sizes)
            self.assertEqual((tuple(box.size for box in placed), box_neon.back_to_front(placed)), (counted, order), sizes)
            # And with the order goes whose line is magenta where the two cross.
            self.assertEqual([box_neon.in_front(placed, index) for index in (0, 1)], [[1], []] if order == [0, 1] else [[], [0]])

    def test_letters_are_the_windows_and_every_character_a_label_can_hold_has_one(self):
        possible = {chr(code) for code in range(128) if row_label("x" + chr(code) + "x") == "x" + chr(code) + "x"}
        self.assertEqual({character.upper() for character in possible} - {" "} - set(box_neon.LETTERS), set())
        self.assertEqual({name: box_neon.LETTERS[name] for name in app_look.TUBES}, app_look.TUBES)
        self.assertEqual(box_neon.placed("bottle"), box_neon.placed("BOTTLE"))
        for text in ("", " ", "_", "-"):  # A name with little or nothing to draw still has a plate.
            self.assertGreaterEqual(box_neon.placed(text)[0], 1)
        clear = between("potted plant")
        self.assertGreater(clear[5], 3 * max(clear[:5] + clear[6:]))  # Two words are plainly two.
        for name in NAMES:
            self.assertGreaterEqual(min(between(name)), 1, name)  # And two letters never touch: T and V would.

    def test_every_colour_contrasts_with_the_dark_it_lies_in_and_none_is_green_red_or_amber(self):
        for light in (box_neon.CYAN, box_neon.MAGENTA, box_neon.WHITE):
            for bright in (light.line, light.hot):
                self.assertGreaterEqual(contrast(bright, light.casing), 7)
                self.assertGreaterEqual(contrast(bright, (0, 0, 0)), 7)  # In a black room the light is the edge,
            self.assertGreaterEqual(contrast(light.casing, (255, 255, 255)), 7)  # before a white wall the casing.
        for red, green, blue in (*box_neon.CYAN, *box_neon.MAGENTA, *box_neon.WHITE, box_neon.GLASS,
                                 *(look[part] for look in (box_neon.SURE, box_neon.UNSURE) for part in (1, 2))):
            self.assertTrue(green <= blue and 5 * red <= 6 * blue, (red, green, blue))
        self.assertTrue(all(red < green for red, green, _ in box_neon.CYAN))  # Each shade of the two is told by this.
        self.assertTrue(all(red > green for red, green, _ in box_neon.MAGENTA))
        for colour, named in ((box_neon.CYAN.line, app_look.CYAN), (box_neon.MAGENTA.line, app_look.MAGENTA)):
            self.assertEqual("#{:02x}{:02x}{:02x}".format(*colour), named)  # The window's own two.

    def test_the_sizes_are_those_the_reference_states(self):
        text = " ".join((ROOT / "docs/reference/box-panel.md").read_text().split())
        self.assertEqual((*box_neon.CUT, box_neon.CUT_LEAST, box_neon.RUN[0] + box_neon.FADE[0]), (12, 7, 3, 24))
        self.assertIn("12 pixels, or a seventh of a small box's shorter side, and nothing under 3", text)
        self.assertIn("its light fades along both sides within 24 pixels", text)
        self.assertEqual((box_neon.CAPITAL, box_neon.TUBE, box_neon.CAPITAL + 2 * box_neon.PAD_Y, box_neon.PAD_X), (13, 2, 19, 6))
        self.assertIn("13 pixels tall", text)
        self.assertIn("strokes of two pixels", text)
        self.assertIn("19 pixels tall (24 in the plain look) and as wide as the name plus 6 pixels each side", text)

    def test_it_takes_boxes_and_a_config_and_imports_no_frame_camera_or_library_that_draws(self):
        self.assertEqual(list(inspect.signature(draw_neon_boxes).parameters), ["boxes", "config"])
        text = (ROOT / "sightcircuit/hud/box_neon.py").read_text()
        imported = set()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Import):
                imported.update((alias.name, None) for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.update(("." * node.level + (node.module or ""), alias.name) for alias in node.names)
        self.assertEqual(imported, {("collections", "namedtuple"), ("functools", "lru_cache"), ("numpy", None),
                                    (".contract", "BOX_PANEL_CONFIG"),
                                    *((".box_render", name) for name in ("Lettering", "layout", "within")),
                                    *((".app_look", name) for name in ("GAP", "OPEN", "TUBES"))})
        for word in ("cv2", "putText", "PIL", "freetype", "PySide6"):
            self.assertNotIn(word, text, word)


@unittest.skipIf(np is None, "NumPy is required for the panel's pixels")
class NeonPixelTests(unittest.TestCase):
    def test_scenes_are_pinned_and_the_same_every_time(self):
        self.assertEqual(set(SCENE_DIGESTS), set(SCENES))
        for name, boxes in SCENES.items():
            with self.subTest(scene=name):
                image = draw_neon_boxes(boxes, CONFIG)
                self.assertEqual((image.shape, image.dtype, image.nbytes), ((H, W, 4), np.uint8, CONFIG.update_bytes))
                self.assertFalse(image.flags.writeable)
                self.assertEqual(digest(image), SCENE_DIGESTS[name])
                self.assertEqual(digest(draw_neon_boxes(list(boxes), CONFIG)), SCENE_DIGESTS[name])

    def test_any_scene_keeps_the_panels_rules(self):
        """Alpha is 0 or 255 where every box is solid, a clear pixel is all zero, nothing drawn is green, red or amber, and nothing lies outside
        the boxes' own rectangles but their names; inside them it is clear beyond the outline."""
        generator = random.Random(351)
        for _ in range(250):
            boxes = random_boxes(generator)
            image = draw_neon_boxes(boxes, CONFIG)
            drawn = image[..., 3] > 0
            self.assertTrue(np.isin(image[..., 3], (0, 255)).all())
            self.assertFalse(image[~drawn].any())
            red, green, blue = (image[..., index].astype(int) for index in range(3))
            self.assertTrue((green <= blue).all() and (5 * red <= 6 * blue + 6).all(), boxes)
            allowed = np.zeros((H, W), dtype=bool)
            for box in neon_layout(boxes, CONFIG):
                x0, y0, x1, y1 = box.rect
                inner, turn = np.zeros((y1 - y0, x1 - x0), dtype=bool), box_neon.CUT[0] + BAND
                inner[:BAND], inner[-BAND:], inner[:, :BAND], inner[:, -BAND:] = True, True, True, True
                inner[:turn, -turn:], inner[-turn:, :turn] = True, True  # Where the line turns at a cut corner.
                allowed[y0:y1, x0:x1] |= inner
                allowed[box.plate[1]:box.plate[3], box.plate[0]:box.plate[2]] = True
            self.assertFalse((drawn & ~allowed).any(), boxes)

    def test_an_unsure_box_is_white_and_its_name_too_and_nothing_else_of_it_changes(self):
        generator = random.Random(39)
        for _ in range(60):
            boxes = random_boxes(generator)
            placed, sure = neon_layout(boxes, CONFIG), draw_neon_boxes(boxes, CONFIG)
            self.assertEqual(digest(box_neon.painted(placed, CONFIG, [(1.0, 1.0)] * len(boxes))), digest(sure))
            image = box_neon.painted(placed, CONFIG, [(0.0, 1.0)] * len(boxes))
            self.assertTrue((image[..., 3] == sure[..., 3]).all())  # The same pixels, and all of them solid.
            red, green, blue = (image[..., part].astype(int) for part in range(3))
            magenta = (red - green > 30) & (image[..., 3] > 0)  # A line in another box is magenta all the same.
            self.assertTrue((magenta == ((sure[..., 0].astype(int) - sure[..., 1] > 30) & (sure[..., 3] > 0))).all())
            self.assertLessEqual((np.maximum(blue, green) - red)[(image[..., 3] > 0) & ~magenta].max(), 24)  # No cyan left.
        one = neon_layout(SCENES["one"], CONFIG)
        x0, y0, _x1, y1 = one[0].rect
        for sure, look in ((1.0, box_neon.SURE), (0.0, box_neon.UNSURE)):
            image = box_neon.painted(one, CONFIG, [(sure, 1.0)])
            self.assertEqual(tuple(map(int, image[(y0 + y1) // 2, x0 + 1])), (*look.light.line, 255))
            plate = image[one[0].plate[1]:one[0].plate[3], one[0].plate[0]:one[0].plate[2]].reshape(-1, 4)
            self.assertIn((*look.ink, 255), set(map(tuple, plate.tolist())))
            self.assertIn((*look.rim, 255), set(map(tuple, plate.tolist())))

    def test_while_one_becomes_the_other_a_box_goes_over_in_small_steps_and_nothing_of_it_is_green_or_red(self):
        placed, lines = neon_layout(SCENES["full"], CONFIG), []
        x0, y0, _x1, y1 = placed[-1].rect
        for part in range(33):
            image = box_neon.painted(placed, CONFIG, [(part / 32, 1.0)] * len(placed))
            red, green, blue = (image[..., index].astype(int) for index in range(3))
            self.assertTrue((green <= blue).all() and (5 * red <= 6 * blue + 6).all(), part)
            lines.append(box_neon.mixed(round(box_neon.SHADES * part / 32)).light.line)
        self.assertEqual((lines[0], lines[-1], len(set(lines))), (box_neon.WHITE.line, box_neon.CYAN.line, box_neon.SHADES + 1))
        for channel, most in ((0, 23), (1, 2), (2, 3)):  # From one shade to the next, always the same way.
            steps = [abs(b[channel] - a[channel]) for a, b in zip(lines, lines[1:])]
            self.assertLessEqual(max(steps), most)
            self.assertEqual(sum(steps), abs(box_neon.CYAN.line[channel] - box_neon.WHITE.line[channel]))
        self.assertEqual([box_neon.mixed(shade) for shade in (0, box_neon.SHADES)], [box_neon.UNSURE, box_neon.SURE])

    def test_of_two_boxes_each_has_its_own_colour(self):
        boxes = (PanelBox("cup", 0.9, (40, 100, 200, 260)), PanelBox("tv", 0.9, (300, 100, 460, 260)))
        placed = neon_layout(boxes, CONFIG)
        image = box_neon.painted(placed, CONFIG, [(1.0, 1.0), (0.0, 1.0)])
        self.assertTrue((image[:, :256] == box_neon.painted(placed, CONFIG)[:, :256]).all())
        self.assertTrue((image[:, 256:] == box_neon.painted(placed, CONFIG, [(0.0, 1.0)] * 2)[:, 256:]).all())
        # And its own strength while it comes or goes, line and name.
        image = box_neon.painted(placed, CONFIG, [(1.0, 1.0), (1.0, 0.4)])
        self.assertEqual([set(map(int, np.unique(half))) for half in (image[:, :256, 3], image[:, 256:, 3])], [{0, 255}, {0, 102}])
        # Also where its line runs through a smaller box, in magenta, whichever of the two comes first.
        tv, cup = (PanelBox("tv", 0.9, (40, 100, 300, 400)), (1.0, 0.4)), (PanelBox("cup", 0.9, (200, 200, 400, 300)), (1.0, 1.0))
        for first, (boxes, lights) in (("tv", zip(tv, cup)), ("cup", zip(cup, tv))):
            with self.subTest(first=first):
                image = box_neon.painted(neon_layout(boxes, CONFIG), CONFIG, lights)
                self.assertEqual((int(image[250, 297, 3]), bool(image[250, 297, 0] > image[250, 297, 1])), (102, True))

    def test_a_box_that_comes_or_goes_is_as_solid_as_its_light_says(self):
        generator = random.Random(40)
        for _ in range(60):
            boxes = random_boxes(generator)
            placed = neon_layout(boxes, CONFIG)
            lights = [(generator.choice((0.0, 0.4, 1.0)), generator.uniform(0.2, 1)) for _ in boxes]
            solid = box_neon.painted(placed, CONFIG, [(sure, 1.0) for sure, _there in lights])
            image = box_neon.painted(placed, CONFIG, lights)
            self.assertTrue(((image[..., 3] > 0) == (solid[..., 3] > 0)).all())  # The same picture in the same colours,
            self.assertTrue((image[..., [0, 2]] == solid[..., [0, 2]]).all() and (image[..., 1] <= solid[..., 1]).all())  # or bluer,
            alphas = {round(255 * there) for _sure, there in lights}
            self.assertLessEqual(set(map(int, np.unique(image[..., 3]))), {0, *alphas})  # and one alpha for each box.
        one = neon_layout(SCENES["one"], CONFIG)
        for there, alpha in ((1.0, 255), (0.5, 128), (0.4, 102), (0.2, 51), (0.0, 1), (-1.0, 1), (7.0, 255)):
            self.assertEqual(set(map(int, np.unique(box_neon.painted(one, CONFIG, [(1.0, there)])[..., 3]))), {0, alpha}, there)

    def test_a_half_clear_box_is_bluer_so_that_nothing_of_it_looks_green_before_wood_or_cream_paint(self):
        """Green is what the wearer is told to stop at. A pale cyan line over an oak table was green, before this."""
        warm = [(230, 215, 190), (225, 205, 165), (175, 130, 85), (190, 155, 110), (200, 150, 125), (90, 60, 40), (180, 180, 180)]
        generator = random.Random(120)
        for _ in range(200):
            red = generator.randint(0, 255)
            green = generator.randint(0, red)
            warm.append((red, green, generator.randint(max(0, green - box_neon.WARM), 255)))
        placed = neon_layout(SCENES["full"], CONFIG)
        for there in (1.0, 0.8, 0.65, 0.5, 0.4, 0.3, 0.2, 0.0):
            for sure in (1.0, 0.7, 0.3, 0.0):
                image = box_neon.painted(placed, CONFIG, [(sure, there)] * len(placed))
                pixels = np.unique(image[image[..., 3] > 0], axis=0).astype(float)
                colour, alpha = pixels[:, None, :3], pixels[:, None, 3:] / 255
                room = (1 - alpha) * np.array(warm, dtype=float)[None]
                for seen in (alpha * colour + room, np.minimum(colour + room, 255)):  # Whichever way the headset reads them.
                    self.assertTrue((seen[..., 1] <= np.maximum(seen[..., 0], seen[..., 2]) + 1e-6).all(), (there, sure))
        blue = [box_neon.bluer(box_neon.CYAN.line, alpha).tolist() for alpha in (76, 121, 166, 210, 255)]
        self.assertEqual(blue, [[42, 113, 255], [42, 188, 255], [42, 222, 255], [42, 240, 255], [42, 240, 255]])

    def test_an_outline_is_one_even_line_in_a_dark_casing_whose_light_gathers_in_two_cut_corners(self):
        x0, y0, x1, y1 = SCENES["one"][0].box_xyxy  # 100 wide and 250 high.
        image = draw_neon_boxes(SCENES["one"], CONFIG)
        clear, casing, line = (0, 0, 0, 0), (*box_neon.CYAN.casing, 255), (*box_neon.CYAN.line, 255)
        band = [clear, casing, line, line, casing, clear]

        def across(points):
            return [tuple(int(value) for value in image[y, x]) for x, y in points]
        middle = (y0 + y1) // 2
        self.assertEqual(across((x, middle) for x in range(x0 - 1, x0 + 5)), band)
        self.assertEqual(across((x, middle) for x in range(x1 - 5, x1 + 1)), band)
        self.assertEqual(across((x1 - 20, y) for y in range(y1 - 5, y1 + 1)), band)
        # The same width everywhere along a side, in the light too: casing, two of the line, casing, nothing.
        for y in range(y0 + 20, y1 - 20):
            for x in (x0, x1 - 4):
                self.assertEqual([int(value) for value in image[y, x - 1:x + 5, 3]], [0, 255, 255, 255, 255, 0], (x, y))
                self.assertEqual((tuple(image[y, x]), tuple(image[y, x + 3])), (casing, casing), (x, y))
        # The upper left and lower right corner are square and plain.
        for corner in (image[y0:y0 + 12, x0:x0 + 12], image[y1 - 12:y1, x1 - 12:x1][::-1, ::-1]):
            self.assertEqual({tuple(int(value) for value in pixel) for pixel in corner.reshape(-1, 4)}, {clear, casing, line})
            self.assertEqual((tuple(corner[0, 0]), tuple(corner[1, 1]), tuple(corner[3, 3])), (casing, line, casing))
        # The other two are cut, by the same amount, and brighter: palest in the slanted piece, then only fading.
        cut, reach = box_neon.CUT[0], box_neon.CUT[0] + BAND + box_neon.RUN[0] + box_neon.FADE[0]
        for corner in (image[y0:y0 + 60, x1 - 60:x1][:, ::-1], image[y1 - 60:y1, x0:x0 + 60][::-1]):
            down, right = np.mgrid[0:60, 0:60]
            self.assertFalse(corner[down + right < cut - 1].any())
            self.assertTrue(corner[cut + 1, 0].any() and corner[0, cut + 1].any())
            # Across the slanted piece, at 45 degrees: about three pixels of light, where a side has two.
            row = corner[cut // 2]
            self.assertEqual(((row[:, 3] > 0).sum(), (row[:, :3].astype(int).sum(axis=1) > 330).sum()), (8, 4))
            red = corner[..., 0].astype(int)
            palest = red[(down < cut + BAND) & (right < cut + BAND)].max()
            self.assertGreater(palest, 150)
            for along in (red[1, cut + BAND + 1:], red[cut + BAND + 1:, 1]):
                self.assertLess(along[0], palest)
                self.assertGreater(along[0], 100)
                self.assertTrue((np.diff(along) <= 0).all() and np.diff(along).min() > -10, along)  # In small steps.
                self.assertEqual(set(along[reach - cut - BAND - 1:]), {box_neon.CYAN.line[0]})

    def test_a_box_at_the_panels_edge_is_drawn_as_whole_as_any_other(self):
        """The owner, in the headset (2026-12-24): "I see vertical lines down and no bottom uh, boundary"."""
        for wide, high in ((80, 100), (13, 40), (300, 200)):
            middle = self.alone(neon_layout((PanelBox("a", 0.9, (200, 200, 200 + wide, 200 + high)),), CONFIG)[0], box_neon.CYAN)
            for x0 in (0, W - wide):
                for y0 in (0, H - high):
                    (box,) = neon_layout((PanelBox("a", 0.9, (x0, y0, x0 + wide, y0 + high)),), CONFIG)
                    there = self.alone(box, box_neon.CYAN)[y0:y0 + high, x0:x0 + wide]
                    self.assertTrue((there == middle[200:200 + high, 200:200 + wide]).all(), box.rect)
        whole = draw_neon_boxes((PanelBox("a", 0.9, (0, 0, W, H)),), CONFIG)  # Also one that fills the panel.
        self.assertTrue(whole[BAND // 2, 40:-40].any(axis=1).all() and whole[-BAND // 2, 40:-40].any(axis=1).all())

    def test_a_line_lies_where_the_plain_looks_does_but_for_its_two_cut_corners(self):
        rects = [(x, y, x + 100, y + 90) for x in (0, 200, W - 100) for y in (0, 200, H - 90)]  # At every edge and corner,
        rects += [(0, 60, W, 300), (60, 0, 300, H), (0, 0, W, 90)]  # from edge to edge,
        rects += [(200, 200, 212, 212), (200, 200, 220, 260), (200, 200, 221, 260)]  # and at and under the least cut.
        for rect in rects:
            (box,) = neon_layout((PanelBox("tv", 0.9, rect),), CONFIG)
            x0, y0, x1, y1 = box.rect
            image = self.alone(box, box_neon.CYAN)
            corners = [np.s_[y0:y0 + 24, max(x0, x1 - 24):x1], np.s_[max(y0, y1 - 24):y1, x0:x0 + 24]]
            corners = corners if min(x1 - x0, y1 - y0) >= 21 else []
            for found, laid_out in ((image[..., 3] > 0, box.casing), (image[..., :3].astype(int).sum(axis=2) > 380, box.core)):
                strips = np.zeros((H, W), dtype=bool)
                for a, b, c, d in laid_out:
                    strips[b:d, a:c] = True
                for corner in corners:
                    self.assertTrue((strips[corner] & ~found[corner]).any(), rect)
                    strips[corner] = found[corner] = False
                self.assertTrue((found == strips).all(), rect)

    def test_a_box_of_any_size_has_a_closed_line_around_a_clear_middle(self):
        for width in (1, 12, 13, 15, 16, 20, 23, 24, 31, 44, 60, 200):
            for height in (1, 12, 16, 24, 30, 120):
                rect = (100, 200, 100 + width, 200 + height)
                image = draw_neon_boxes((PanelBox("tv", 0.9, rect),), CONFIG)
                (x0, y0, x1, y1), _ = outline_rect(rect, CONFIG)
                bright = image[y0:y1, x0:x1].astype(int).sum(axis=2) - 255 > 380  # The light, not the casing.
                with self.subTest(size=(width, height)):
                    # From the middle, no way leads out over dark or clear pixels, corner to corner included.
                    reached = np.zeros_like(bright)
                    reached[(y1 - y0) // 2, (x1 - x0) // 2] = True
                    self.assertFalse(bright[(y1 - y0) // 2, (x1 - x0) // 2])
                    while True:
                        grown = reached.copy()
                        grown[1:] |= reached[:-1]
                        grown[:-1] |= reached[1:]
                        grown[:, 1:] |= reached[:, :-1]
                        grown[:, :-1] |= reached[:, 1:]
                        grown &= ~bright
                        if (grown == reached).all():
                            break
                        reached = grown
                    self.assertFalse(reached[0].any() or reached[-1].any() or reached[:, 0].any() or reached[:, -1].any())
                    self.assertFalse(image[(y0 + y1) // 2, (x0 + x1) // 2].any())

    def beside_letters(self, name, stands, look):
        """A name's plate has whole letters. How many pixels of them, and the colours of the glass right beside them."""
        drawn, colour = box_neon.sign(name, (True, "left" not in stands), stands, look)
        stroke = np.zeros((colour.shape[0] + 2 * box_neon.HALO, colour.shape[1] + 2 * box_neon.HALO), dtype=int)
        for character, at in box_neon.placed(name)[1]:
            tile = box_neon.letter(character)[0]
            spot = stroke[box_neon.PAD_Y:, box_neon.PAD_X + at:][:tile.shape[0], :tile.shape[1]]
            np.maximum(spot, tile, out=spot)
        stroke = stroke[box_neon.HALO:-box_neon.HALO, box_neon.HALO:-box_neon.HALO]
        ink, beside = stroke == box_neon.SEEN, np.zeros(stroke.shape, dtype=bool)
        for down in (-1, 0, 1):
            for across in (-1, 0, 1):
                beside |= np.roll(ink, (down, across), axis=(0, 1))
        self.assertTrue(drawn[stroke > 0].all(), name)  # No letter reaches a corner that is cut.
        self.assertEqual({tuple(int(value) for value in pixel) for pixel in colour[ink]}, {look.ink})
        return ink.sum(), [tuple(int(value) for value in glass) for glass in np.unique(colour[beside & (stroke == 0)], axis=0)]

    def test_every_name_stands_out_from_the_brightest_glass_beside_its_letters(self):
        for look in (box_neon.SURE, box_neon.UNSURE):
            for name in NAMES:
                for stands in (("lower",), ("upper", "left")):
                    ink, glasses = self.beside_letters(name, stands, look)
                    self.assertGreater(ink, 12 * len(name.replace(" ", "")), name)
                    for glass in glasses:
                        self.assertGreaterEqual(contrast(look.ink, glass), 7, name)

    def test_a_plate_is_whole_but_for_the_corners_cut_and_its_letters_stand_in_its_middle(self):
        for name in NAMES:
            for cut in ((True, False), (False, True), (True, True), (False, False)):
                drawn, _ = box_neon.sign(name, cut, ())
                down, across = np.mgrid[0:drawn.shape[0], 0:drawn.shape[1]]
                upper_right, lower_left = down + across[:, ::-1] < box_neon.PLATE_CUT, down[::-1] + across < box_neon.PLATE_CUT
                self.assertTrue((drawn == ~(upper_right & cut[0] | lower_left & cut[1])).all(), (name, cut))
        lit = box_neon.laid(box_neon.CYAN.line, box_neon.flat(box_neon.GLASS, 1, 1), np.array([[box_neon.FALLS[0]]]), 100)
        for stands in box_neon.STANDS.values():  # A rim on every edge but those on the line, where the glass is lit.
            _, colour = box_neon.sign(" ", (False, False), stands)
            for edge, pixels in (("upper", colour[0]), ("lower", colour[-1]), ("left", colour[:, 0]), ("right", colour[:, -1])):
                self.assertTrue((pixels[4:-4] == (lit if edge in stands else box_neon.SURE.rim)).all(), (stands, edge))
        for character in box_neon.LETTERS:  # No letter lacks a stroke: every point of each is on it.
            stroke = box_neon.letter(character)[0]
            for line in box_neon.LETTERS[character]:
                for x, y in box_neon.letter_points(line):
                    down, across = (box_neon.HALO + box_neon.TUBE // 2 + part // box_neon.UNIT for part in (y, x))
                    self.assertTrue(stroke[down - 1:down + 1, across - 1:across + 1].any(), (character, line))
        ink = (box_neon.sign("bed", (True, False), ("lower",))[1] == box_neon.SURE.ink).all(axis=2)
        down, across = np.flatnonzero(ink.any(axis=1)), np.flatnonzero(ink.any(axis=0))
        self.assertEqual((ink.shape, down[0], down[-1], across[0], across[-1]), ((19, 44), 3, 15, 6, 37))
        self.assertEqual(ink[6, 5:12].tolist(), [False, True, True, False, False, False, False])  # The B's stem: two pixels.

    def test_no_place_for_a_name_covers_any_of_its_own_boxs_line_the_slanted_corners_included(self):
        written, inside = box_neon.lettering(CONFIG), 0
        for name in ("tv", "bottle", "potted plant"):
            plate = written.width(name) + 2 * written.pad_px
            for wide in range(plate + 8, plate + 24):  # Inside a box this wide the name comes near the cut corner.
                for high in (*range(27, 33), 60, 200):
                    (box,) = neon_layout((PanelBox(name, 0.9, (100, 100, 100 + wide, 100 + high)),), CONFIG)
                    drawn = self.alone(box, box_neon.CYAN)[..., 3] > 0
                    for placement, _, (x0, y0, x1, y1) in plate_places(box.rect, box.opened, name, CONFIG, written):
                        self.assertFalse(drawn[y0:y1, x0:x1].any(), (name, wide, high, placement))
                        inside += placement == "inside"
        self.assertGreater(inside, 200)

    def test_a_names_plate_touches_its_boxs_line_without_a_gap_wherever_it_stands(self):
        cases = {"above": (200, 150, 300, 400), "below": (200, 5, 300, 200), "right": (100, 5, 200, 505),
                 "left": (400, 5, 500, 505), "inside": (20, 5, 500, 505)}
        for placement, rect in cases.items():
            with self.subTest(placement=placement):
                (box,) = neon_layout((PanelBox("tv", 0.9, rect),), CONFIG)
                self.assertEqual(box.placement, placement)
                left, upper, right, lower = box.plate
                image = draw_neon_boxes((PanelBox("tv", 0.9, rect),), CONFIG)
                self.assertTrue(image[upper:lower, left:right, 3].any())
                edge = {"above": image[lower - 1, left:right], "below": image[upper, left:right], "right": image[upper:lower, left],
                        "left": image[upper:lower, right - 1], "inside": image[upper, left:right]}[placement]
                self.assertTrue(edge[:, 3].all())  # The whole edge on the line is drawn, its corners too,
                next_to = {"above": image[lower, left:right], "below": image[upper - 1, left:right],
                           "right": image[upper:lower, left - 1], "left": image[upper:lower, right],
                           "inside": image[upper - 1, left:right]}[placement]
                if placement in ("above", "left", "inside"):  # and the line is right beside it (below and on the right
                    # its cut corner leaves a notch).
                    self.assertTrue(next_to[:, 3].all())
                cut = box_neon.free_corners(box)
                self.assertEqual(cut, {"above": (True, False), "below": (False, True), "right": (True, False),
                                       "left": (False, True), "inside": (False, False)}[placement])

    def frame(self, box):
        """Where a box's frame reaches: its rectangle without what is cut off two of its corners."""
        x0, y0, x1, y1 = box.rect
        down, across = np.mgrid[0:H, 0:W]
        cut = box_neon.cut_off(box.rect)
        return ((x0 <= across) & (across < x1) & (y0 <= down) & (down < y1) & (x1 - 1 - across + down - y0 >= cut) &
                (across - x0 + y1 - 1 - down >= cut))

    def alone(self, box, light):
        image = np.zeros((H, W, 4), dtype=np.uint8)
        box_neon.outline(image, box, CONFIG, light)
        return image

    def test_a_line_is_magenta_only_where_it_runs_through_a_smaller_box_whose_own_frame_stays_whole(self):
        def size(box):
            return (box.rect[2] - box.rect[0]) * (box.rect[3] - box.rect[1])
        generator, crossed = random.Random(2312), 0
        for _ in range(120):
            boxes = random_boxes(generator, count=generator.randint(2, 5), sizes=(30, 200, W))
            image, placed = draw_neon_boxes(boxes, CONFIG), neon_layout(boxes, CONFIG)
            open_view = np.ones((H, W), dtype=bool)  # Where no name lies over the outlines.
            for box in placed:
                open_view[box.plate[1]:box.plate[3], box.plate[0]:box.plate[2]] = False
            expected, (taken, smaller, through) = np.zeros_like(image), np.zeros((3, H, W), dtype=bool)
            for box in sorted(placed, key=size):  # From the front: of two as large the earlier is in front.
                cyan, magenta = self.alone(box, box_neon.CYAN), self.alone(box, box_neon.MAGENTA)
                line = (cyan[..., 3] > 0) & ~taken
                expected[line & ~smaller], expected[line & smaller] = cyan[line & ~smaller], magenta[line & smaller]
                crossed += (line & smaller).any()
                through |= line & smaller
                taken |= line
                smaller |= self.frame(box)
            self.assertTrue((image[open_view] == expected[open_view]).all(), boxes)
            self.assertTrue(((image[..., 0] > image[..., 1]) == through)[open_view].all(), boxes)  # By the colour itself.
        self.assertGreater(crossed, 10)

    def test_of_two_boxes_as_large_the_more_confident_is_in_front(self):
        one, other = PanelBox("cup", 0.9, (100, 100, 200, 200)), PanelBox("vase", 0.8, (150, 150, 250, 250))
        for boxes, light in (((one, other), box_neon.MAGENTA), ((other, one), box_neon.CYAN)):
            self.assertEqual(tuple(draw_neon_boxes(boxes, CONFIG)[190, 151, :3]), light.line)

    def test_a_box_within_another_and_boxes_side_by_side_are_all_cyan_whatever_the_detectors_confidence(self):
        def magenta(image):
            return (image[..., 0].astype(int) > image[..., 1].astype(int) + 60).any()
        table, bottle = PanelBox("dining table", 0.9, (60, 200, 460, 480)), PanelBox("bottle", 0.8, (240, 250, 280, 400))
        chair = PanelBox("chair", 0.7, (400, 60, 500, 190))
        for boxes in ((table, bottle, chair), (bottle, chair, table), (chair, table, bottle)):
            self.assertFalse(magenta(draw_neon_boxes(boxes, CONFIG)))
        bottle = PanelBox("bottle", 0.8, (240, 150, 280, 400))  # Now it stands up over the table's edge.
        images = [draw_neon_boxes(boxes, CONFIG) for boxes in ((table, bottle), (bottle, table))]
        for image in images:
            self.assertEqual([tuple(image[201, x, :3]) for x in (239, 260, 281)],
                             [box_neon.CYAN.line, box_neon.MAGENTA.line, box_neon.CYAN.line])
        self.assertTrue((images[0][176:, :] == images[1][176:, :]).all())  # Below the names nothing changes with the order.

    def test_no_outline_lies_over_a_name_and_only_an_earlier_name_does(self):
        generator, hidden = random.Random(77), 0
        crowd = tuple(PanelBox(name, 0.9, (0, 0, side, side)) for name, side in (("cup", 30), ("fork", 20), ("spoon", 12)))
        for boxes in (crowd, *(random_boxes(generator) for _ in range(60))):  # The crowd's names have to overlap.
            image, taken = draw_neon_boxes(boxes, CONFIG), np.zeros((H, W), dtype=bool)
            for box in neon_layout(boxes, CONFIG):
                x0, y0, x1, y1 = box.plate
                drawn, colour = box_neon.sign(box.text, box_neon.free_corners(box), box_neon.STANDS[box.placement])
                seen = drawn & ~taken[y0:y1, x0:x1]
                self.assertTrue((image[y0:y1, x0:x1, :3][seen] == colour[seen]).all(), boxes)
                hidden += (drawn & taken[y0:y1, x0:x1]).any()
                taken[y0:y1, x0:x1] |= drawn
        self.assertGreater(hidden, 0)

    def test_what_the_plain_look_refuses_is_refused_alike_and_so_is_any_other_panel(self):
        box = PanelBox("bottle", 0.9, (10, 10, 50, 50))
        for boxes, config, reason in (((box,) * 6, CONFIG, "box_panel_box_budget_exceeded"), ((None,), CONFIG, "box_panel_box_invalid"),
                                      ((box,), None, "box_panel_config_invalid"),
                                      ((box,), replace(CONFIG, outline_px=CONFIG.outline_px + 1), "box_panel_config_invalid")):
            with self.assertRaisesRegex(ValueError, reason):
                draw_neon_boxes(boxes, config)


if __name__ == "__main__":
    unittest.main()
