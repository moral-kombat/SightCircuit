"""A panel for each box (``SIGHTCIRCUIT_PICTURES=copies-by-box``, work-order item L51): when a box needs a new picture
(``sightcircuit.hud.box_panels``), what is said of it, and what the bridge makes of that on a pretend runtime.

``tests/fixtures/fake_vrclient.cpp`` writes every call down; where a panel is and how large it looks is worked out from
them by what ``openvr.h`` says. Whether SteamVR does the same on the headset is not shown here.
"""
import importlib.util
import math
import tempfile
import threading
import time
import unittest
from unittest import mock

from sightcircuit.hud.contract import BOX_PANEL_CONFIG as PANEL
from sightcircuit.hud.contract import (BOX_ANOTHER, BOX_PLACED, BOX_RESTS, BOX_STAYS, OPCODE_OBSERVED_BOXES,
                                       PanelBox)
from sightcircuit.observed_frames import ObservedFrameClient
from sightcircuit.overlay import observed_boxes_packet, observed_frame_packet, packet, visibility_packet
from tests import fake_vrclient, test_box_panel_bridge as bridge, test_pictures_in_turn as turns

NUMPY = importlib.util.find_spec("numpy") is not None
if NUMPY:
    import numpy as np
    from sightcircuit.hud import box_glide, box_neon, box_panels
    from sightcircuit.hud.box_panels import BoxOnPanel, BoxPanels
MS, LIFE = bridge.MS, 950 * bridge.MS
W, H = PANEL.width_px, PANEL.height_px
FIRST, STANDS = 7, 5  # The fake's first panel; a stand's two are 7 and 8, then 9 and 10, and so on.
CLEAR = 2 * STANDS  # Copies that are clear all over, one for each panel.
# As ``kRoomDistanceM``, ``kNearer``, ``kRestsPx`` and ``kCameraDelayMs`` in tools/overlay_bridge.hpp.
FAR, NEARER, RESTS_PX, DELAY = 2.0, 0.015, 2.0, 30 * MS
PLACES, WITH_HEAD, IN_ROOM, in_view = turns.PLACES, turns.WITH_HEAD, turns.IN_ROOM, turns.in_view
TOLD = ("SetOverlayRaw", "SetOverlayAlpha", "ShowOverlay", "HideOverlay", *PLACES, "SetOverlayWidthInMeters", "SetOverlayTexelAspect",
        "SetOverlayColor")


def picture(mark, width=60, height=40):
    image = np.zeros((height, width, 4), dtype=np.uint8)
    image[0, 0, 0] = mark
    return image


def box(slot, rect, mark=None, alpha=1.0, green=1.0, how=BOX_PLACED, size=None):
    """``mark``: with a new picture, by which the fake's log tells it from others."""
    left, top, right, bottom = rect
    size = size or (round(right - left), round(bottom - top))
    return BoxOnPanel(slot, tuple(map(float, rect)), alpha, green, how, None if mark is None else picture(mark, *size))


def frame(number, observed_ns, *boxes, life_ns=LIFE):
    return observed_boxes_packet(number, observed_ns, observed_ns + life_ns, list(boxes), PANEL)


@unittest.skipUnless(NUMPY and bridge.RUNTIME, bridge.NEEDS_RUNTIME + " and NumPy")
class BoxPanelsRuntimeTests(unittest.TestCase):
    at = turns.InRoomTests.at

    def head(self, at_ns):
        """The headset's place at ``at_ns``: as in ``InRoomTests``, or only turned to the left and gone ahead."""
        if self.tilted:
            return turns.InRoomTests.head(self, at_ns)
        since = (at_ns - self.start) / 1e9
        a = math.radians(self.turns * since)
        return [[math.cos(a), 0, math.sin(a), 0], [0, 1, 0, 1.6], [-math.sin(a), 0, math.cos(a), -self.goes * since]]

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, _ = fake_vrclient.runtime(cls.directory.name)

    def run_bridge(self, loads="8", turn=turns.TURNS, tilted=True, goes=0.0, **fake):
        """``tilted``: the head looks down, hangs to the left and goes to the right while it turns; or it only turns, and goes ahead
        by so many metres a second."""
        self.start, self.turns, self.tilted, self.goes = time.monotonic_ns(), turn, tilted, goes
        head = {} if turn is None else {"FAKE_VR_HEAD": ",".join(map(str, (
            self.start, *(round(1000 * one) for one in (turn, *(turns.TILTS if tilted else (0, 0)))))))}
        head |= {} if tilted else {"FAKE_VR_HEAD_STANDS": "1", "FAKE_VR_HEAD_AHEAD": str(round(1000 * goes))}
        before = ",".join(["0" if loads == "0" else "1"] * CLEAR)  # A runtime that never says so does not say it of the clear ones.
        run = bridge.Run(self, **{"SIGHTCIRCUIT_PICTURES": "copies-by-box", "FAKE_VR_LOADS_MS": f"{before},{loads}", **head, **fake})
        self.number = 0
        return run

    def show(self, run, *boxes, taken_ms=None, life_ns=LIFE):
        """One frame of boxes, taken so many milliseconds after the start (or 60 ms ago); returns when it was."""
        self.number += 1
        taken = time.monotonic_ns() - 60 * MS if taken_ms is None else self.start + taken_ms * MS
        run.send(frame(self.number, taken + DELAY, *boxes, life_ns=life_ns))
        run.wait("frame_presented", self.number)
        return taken

    def own(self, run, *names):
        """The calls after every panel has got its clear picture."""
        calls = run.calls(*(names or TOLD))
        begun = [one["end_ns"] for one in run.calls("SetOverlayRaw")][CLEAR - 1]
        return [one for one in calls if one["start_ns"] >= begun]

    def now(self, run):
        """What the runtime was last told of each panel: ``{panel: {call: its log line}}``; ``place`` is either of ``PLACES``."""
        told = {}
        for one in run.calls(*TOLD):
            told.setdefault(one.get("panel", FIRST), {})["place" if one["call"] in PLACES else one["call"]] = one
        return told

    def seen(self, run, settle=0.06):
        """The panels that are in view after a moment, and the marks of their pictures: ``{panel: mark}``."""
        time.sleep(settle)
        return {panel: one["SetOverlayRaw"]["first"] for panel, one in self.now(run).items() if in_view(one["place"])}

    def assert_one_of_two_in_view(self, run):
        """Of a box's two panels one is in view at the most, and both only between the two calls of a change of places. What a
        panel is given it is given behind the head; so it does not matter whether the runtime lets a panel that is not to be
        seen hide another."""
        view, copies, goes = {}, 0, None
        for call in run.calls(*TOLD):
            panel = call.get("panel", FIRST)
            other = FIRST + ((panel - FIRST) ^ 1)
            self.assertTrue(goes is None or (panel == goes and call["call"] in PLACES and not in_view(call)), call)
            if call["call"] in PLACES:
                view[panel] = in_view(call)
                goes = other if view[panel] and view.get(other) else None
            elif call["call"] == "SetOverlayRaw":
                copies += 1
                self.assertFalse(view.get(panel), call)
        self.assertIsNone(goes)

    def seen_from(self, one, taken_ns):
        """A panel's matrix, by its call, as seen from where the headset was at ``taken_ns``."""
        head, there = self.head(taken_ns), [one["matrix"][at:at + 4] for at in (0, 4, 8)]
        return [[sum(head[at][row] * (there[at][column] - (head[at][3] if column == 3 else 0)) for at in range(3)) for column in range(4)]
                for row in range(3)]

    def looks_at(self, run, panel, taken_ns):
        """Where the corners of a panel in the room are on the large one, as seen from where the headset was."""
        told = self.now(run)[panel]
        matrix, given, wide = self.seen_from(told["place"], taken_ns), told["SetOverlayRaw"], told["SetOverlayWidthInMeters"]["value"]
        high = wide * given["height"] / given["width"] / told["SetOverlayTexelAspect"]["value"]
        pixel, seen = PANEL.panel_width_m / PANEL.distance_m / W, []
        for across, along in ((-0.5, 0.5), (0.5, 0.5), (-0.5, -0.5), (0.5, -0.5)):  # From the top left to the bottom right.
            x, y, z = (row[0] * across * wide + row[1] * along * high + row[3] for row in matrix)
            seen.append(((x / -z - PANEL.x_m / PANEL.distance_m) / pixel + W / 2, H / 2 - (y / -z - PANEL.y_m / PANEL.distance_m) / pixel))
        return seen

    def around(self, corners):
        """The sides of the upright rectangle around these corners."""
        return [pick(corner[side] for corner in corners) for pick in (min, max) for side in (0, 1)]

    def ahead(self, run, panel, taken_ns, *points):
        """How many metres ahead of the headset the panel is at these points of the large one."""
        matrix, pixel, found = self.seen_from(self.now(run)[panel]["place"], taken_ns), PANEL.panel_width_m / PANEL.distance_m / W, []
        normal, middle = [row[2] for row in matrix], [row[3] for row in matrix]
        for x, y in points:
            ray = ((x - W / 2) * pixel + PANEL.x_m / PANEL.distance_m, (H / 2 - y) * pixel + PANEL.y_m / PANEL.distance_m, -1)
            found.append(sum(a * b for a, b in zip(middle, normal)) / sum(a * b for a, b in zip(ray, normal)))
        return found

    def right_there(self, run, panel, taken_ns):
        """Where a panel that stands from before is seen now, as the rectangle that fits it best: for that alone it could stay."""
        corners = self.looks_at(run, panel, taken_ns)  # Top left, top right, bottom left, bottom right.
        now = [sum(corners[at][side] for at in pair) / 2 for pair, side in (((0, 2), 0), ((0, 1), 1), ((1, 3), 0), ((2, 3), 1))]
        self.assertLess(max(abs(corner[side] - now[side + 2 * (at in (high, 3))]) for at, corner in enumerate(corners)
                            for side, high in ((0, 1), (1, 2))), RESTS_PX - 0.1)
        return now

    def assert_in_front(self, run, front, back, here, there, taken_ns):
        """That one panel is nearer than another at each corner of what both cover (``here`` and ``there``); by how much at the
        least, as a part of the distance."""
        left, top, right, bottom = (pick(ends) for pick, ends in zip((max, max, min, min), zip(here, there)))
        self.assertTrue(left < right and top < bottom)
        points = [(x, y) for x in (left, right) for y in (top, bottom)]
        near, far = (self.ahead(run, which, taken_ns, *points) for which in (front, back))
        self.assertTrue(all(a < b for a, b in zip(near, far)), (near, far))
        return min(1 - a / b for a, b in zip(near, far))

    def assert_stands(self, run, panel, rect, taken_ns, ahead=FAR, delta=0.004):
        """That the panel looks, from that place of the headset, as its picture at ``rect`` on the large panel would, and stands
        so many metres ahead."""
        told = self.now(run)[panel]
        far = ahead / PANEL.distance_m
        pixel = PANEL.panel_width_m * far / W
        left, top, right, bottom = rect
        before = [[1, 0, 0, far * PANEL.x_m + ((left + right) / 2 - W / 2) * pixel], [0, 1, 0, far * PANEL.y_m - ((top + bottom) / 2 - H / 2) * pixel],
                  [0, 0, 1, -PANEL.distance_m * far]]
        for value, wanted in zip(told["place"]["matrix"], sum(turns.times(self.head(taken_ns), before), [])):
            self.assertAlmostEqual(value, wanted, delta=delta)
        given = told["SetOverlayRaw"]
        wide = told["SetOverlayWidthInMeters"]["value"]
        high = wide * given["height"] / given["width"] / told["SetOverlayTexelAspect"]["value"]
        self.assertAlmostEqual(wide, (right - left) * pixel, delta=0.1 * pixel)
        self.assertAlmostEqual(high, (bottom - top) * pixel, delta=0.2 * pixel)

    def finished(self, run, **options):
        """A clean end: all ten panels hidden, and by the runtime's word, then cleared, then destroyed."""
        code, report = run.finish(**options)
        self.assertEqual((code, report["exit_code"], report["cleanup_ok"], report["hide_returned_ok"], report["retirement_hide_confirmed"],
                          report["clear_texture_returned_ok"], report["destroy_returned_ok"]), (0, 0, True, True, True, True, True), report)
        self.assert_taken_away(run)
        self.assert_one_of_two_in_view(run)
        return report

    def assert_taken_away(self, run):
        last = run.calls("SetOverlayRaw", "ShowOverlay", "HideOverlay", "ClearOverlayTexture", "DestroyOverlay")[-3 * CLEAR:]
        self.assertEqual([one["call"] for one in last], [name for name in ("HideOverlay", "ClearOverlayTexture", "DestroyOverlay") for _ in range(CLEAR)])
        for at in range(0, 3 * CLEAR, CLEAR):
            self.assertEqual([one.get("panel", FIRST) for one in last[at:at + CLEAR]], list(range(FIRST, FIRST + CLEAR)))

    # -- a box and its two panels ---------------------------------------------------------------------------------

    def test_each_box_has_two_panels_of_its_own_and_its_picture_stands_where_the_headset_was(self):
        run = self.run_bridge()
        ready = run.wait("ready")
        self.assertEqual((ready["pictures"], ready["pictures_in_turn"], ready["pictures_in_room"], ready["pictures_by_box"], ready["layout_id"]),
                         ("copied", True, True, True, PANEL.layout_id))
        self.at(150)
        rects = {0: (100, 50, 220, 130), 3: (300, 200, 340, 300)}
        taken = self.show(run, box(0, rects[0], 11), box(3, rects[3], 33))
        self.assertEqual(self.seen(run), {8: 11, 14: 33})
        self.assert_stands(run, 8, rects[0], taken)
        self.assert_stands(run, 14, rects[3], taken)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["asked"], block["way"], block["by_box"], block["in_room"], block["in_turn"], block["copied"], block["boxes_placed"],
                          block["loaded"], block["not_loaded_in_time"], block["placed_in_room"], block["placed_with_head"], block["copied_px"]),
                         ("copies-by-box", "copied", True, True, True, 2, 2, 2, 0, 2, 0, 120 * 80 + 40 * 100))
        # Ten small pictures that are clear all over come first, and nothing is shown before them.
        clear = run.calls("SetOverlayRaw")[:CLEAR]
        self.assertEqual([(one.get("panel", FIRST), one["first"], one["width"], one["height"], one["visible"]) for one in clear],
                         [(FIRST + at, 0, 16, 16, False) for at in range(CLEAR)])

    def test_a_box_that_moves_grows_or_fades_is_moved_drawn_out_and_faded_without_a_new_picture(self):
        run = self.run_bridge()
        self.at(150)
        self.show(run, box(1, (100, 100, 200, 180), 5))
        self.seen(run)
        copies = len(run.calls("SetOverlayRaw"))
        for rect, alpha, green in (((110.5, 90.25, 210.5, 170.25), 1.0, 1.0), ((110, 90, 216, 172), 0.5, 0.75), ((-20, -10, 80, 70), 0.25, 0.5)):
            taken = self.show(run, box(1, rect, alpha=alpha, green=green))
            self.assert_stands(run, 10, rect, taken)
            told = self.now(run)[10]
            self.assertAlmostEqual(told["SetOverlayAlpha"]["value"], alpha * PANEL.opacity, places=5)
            self.assertEqual(told["SetOverlayColor"]["value"], [1.0, green, 1.0])
        self.assertEqual(len(run.calls("SetOverlayRaw")), copies)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["copied"], block["boxes_placed"], block["placed_in_room"]), (1, 4, 4))

    def test_what_the_runtime_knows_already_is_not_said_again(self):
        run = self.run_bridge()
        self.at(150)
        self.show(run, box(0, (10, 10, 110, 90), 5))
        self.seen(run)
        before = len(self.own(run))
        for _ in range(3):
            self.show(run, box(0, (20, 30, 120, 110)))
        self.assertEqual([one["call"] for one in self.own(run)[before:]], [IN_ROOM] * 3)
        self.finished(run)

    def test_a_new_picture_goes_to_the_panel_that_is_not_seen_and_until_it_is_loaded_the_old_one_stays_where_it_stands(self):
        run = self.run_bridge(loads="8,80")
        self.at(150)
        self.show(run, box(2, (100, 100, 200, 180), 1))
        self.assertEqual(self.seen(run), {12: 1})
        stood = self.now(run)[12]["place"]
        self.show(run, box(2, (200, 100, 320, 180), 2))
        taken = self.show(run, box(2, (210, 100, 330, 180), alpha=0.5, green=0.75))  # While it loads, its place is the new picture's affair,
        self.assertEqual(self.seen(run, settle=0), {12: 1})
        told = self.now(run)[12]
        self.assertEqual(told["place"], stood)
        self.assertAlmostEqual(told["SetOverlayAlpha"]["value"], 0.5 * PANEL.opacity, places=5)  # but not how much of the box is there.
        self.assertEqual(told["SetOverlayColor"]["value"], [1.0, 0.75, 1.0])
        self.assertEqual(self.seen(run, settle=0.12), {11: 2})
        self.assert_stands(run, 11, (210, 100, 330, 180), taken)
        copy = [one for one in run.calls("SetOverlayRaw") if one["first"] == 2][0]
        up, down = [one for one in run.calls(*PLACES) if one["start_ns"] > copy["end_ns"]]
        self.assertEqual((up.get("panel"), up["call"], down.get("panel"), in_view(down)), (11, IN_ROOM, 12, False))  # First the new one.
        self.assertTrue(80 * MS <= up["start_ns"] - copy["end_ns"] < 130 * MS, up["start_ns"] - copy["end_ns"])
        self.finished(run)

    def test_a_new_picture_is_put_where_the_last_word_of_it_says_also_when_the_old_one_is_right_there(self):
        run = self.run_bridge(loads="8,80", turn=0.001, tilted=False)
        self.at(150)
        self.show(run, box(0, (100, 100, 200, 180), 1))
        self.assertEqual(self.seen(run), {8: 1})
        self.show(run, box(0, (130, 100, 230, 180), 2))
        taken = self.show(run, box(0, (100, 100, 200, 180), how=BOX_RESTS))  # Where the old one stands, and is still seen.
        self.assertEqual(self.seen(run, settle=0), {8: 1})
        self.assertEqual(self.seen(run, settle=0.12), {7: 2})
        self.assert_stands(run, 7, (100, 100, 200, 180), taken)
        self.finished(run)

    def test_the_other_boxes_go_on_while_one_picture_loads(self):
        run = self.run_bridge(loads="8,8,200")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1), box(1, (200, 0, 300, 80), 2))
        self.seen(run)
        began = time.monotonic_ns()
        self.show(run, box(0, (0, 0, 120, 80), 3), box(1, (210, 0, 310, 80)))
        taken = self.show(run, box(0, (0, 0, 120, 80)), box(1, (220, 0, 320, 80)))
        self.assertLess(time.monotonic_ns() - began, 100 * MS)  # Nobody waited for the picture.
        self.assert_stands(run, 10, (220, 0, 320, 80), taken)
        self.assertEqual(self.seen(run, settle=0), {8: 1, 10: 2})
        self.assertEqual(self.seen(run, settle=0.25), {7: 3, 10: 2})
        self.finished(run)

    def test_a_picture_that_is_outdated_before_it_was_seen_is_followed_by_the_next_on_the_same_panel(self):
        run = self.run_bridge(loads="8,60,60")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        self.seen(run)
        self.show(run, box(0, (0, 0, 100, 80), 2))
        self.show(run, box(0, (0, 0, 100, 80), 3))
        self.assertEqual([one.get("panel", FIRST) for one in run.calls("SetOverlayRaw")[CLEAR:]], [8, 7, 7])
        self.assertEqual(self.seen(run, settle=0.15), {7: 3})
        # It changed places once, when the last one was loaded, and not with the one before.
        self.assertEqual(len([one for one in run.calls(*PLACES) if in_view(one)]), 2)
        self.finished(run)

    def test_a_box_that_is_not_named_any_more_is_gone_at_once_and_another_can_take_its_stand(self):
        run = self.run_bridge(loads="8,8,60")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1), box(1, (200, 0, 300, 80), 2))
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        self.show(run, box(1, (200, 0, 300, 80)))
        self.assertEqual(self.seen(run, settle=0), {10: 2})
        self.show(run, box(0, (50, 50, 90, 90), 4), box(1, (200, 0, 300, 80)))
        self.assertEqual(self.seen(run, settle=0), {10: 2})  # Never the box that stood there before.
        self.assertEqual(self.seen(run, settle=0.15), {7: 4, 10: 2})
        # Another can take it in the same frame: the one before is gone at once, and not when the other's picture is loaded.
        self.show(run, box(0, (300, 300, 400, 380), 5, how=BOX_ANOTHER), box(1, (200, 0, 300, 80)))
        self.assertEqual(self.seen(run, settle=0), {10: 2})
        self.assertEqual(self.seen(run, settle=0.15), {8: 5, 10: 2})
        # Also when the one before was not seen yet.
        self.show(run, box(0, (0, 0, 100, 80), 6, how=BOX_ANOTHER), box(1, (200, 0, 300, 80)))
        taken = self.show(run, box(0, (100, 0, 200, 80), 7, how=BOX_ANOTHER), box(1, (200, 0, 300, 80)))
        self.assertEqual(self.seen(run, settle=0.15), {7: 7, 10: 2})
        self.assert_stands(run, 7, (100, 0, 200, 80), taken)
        self.finished(run)

    def test_a_box_that_goes_while_its_next_picture_loads_does_not_come_back_with_it(self):
        run = self.run_bridge(loads="8,8,80")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1), box(1, (200, 0, 300, 80), 2))
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        self.show(run, box(0, (0, 0, 120, 80), 3), box(1, (200, 0, 300, 80)))
        self.show(run, box(1, (200, 0, 300, 80)))
        before = len([one for one in run.calls(*PLACES) if one.get("panel", FIRST) in (7, 8)])
        self.assertEqual(self.seen(run, settle=0.15), {10: 2})
        self.assertEqual(len([one for one in run.calls(*PLACES) if one.get("panel", FIRST) in (7, 8)]), before)
        self.finished(run)

    def test_new_pictures_at_the_very_place_of_the_old_ones_are_seen_each_time(self):
        run = self.run_bridge(turn=None)  # With the head: the place is the same to the last bit.
        for mark, panel in ((1, 8), (2, 7), (3, 8), (4, 7)):
            self.show(run, box(0, (100, 100, 200, 180), mark))
            self.assertEqual(self.seen(run), {panel: mark})
        self.finished(run)

    def test_a_box_that_stays_stands_where_it_stood_whatever_the_head_does(self):
        run = self.run_bridge(turn=-60.0)  # It is seen to go away from the other one.
        self.at(150)
        taken = self.show(run, box(0, (100, 100, 200, 180), 1), box(1, (300, 100, 400, 180), 2))
        self.seen(run)
        for _ in range(3):
            time.sleep(0.05)
            last = self.show(run, box(0, (100, 100, 200, 180), how=BOX_STAYS, alpha=0.6, green=0.8), box(1, (300, 100, 400, 180)))
        self.assert_stands(run, 8, (100, 100, 200, 180), taken, delta=0.02)
        self.assert_stands(run, 10, (300, 100, 400, 180), last, delta=0.02)
        self.assertAlmostEqual(self.now(run)[8]["SetOverlayAlpha"]["value"], 0.6 * PANEL.opacity, places=5)
        self.assertAlmostEqual(self.now(run)[8]["SetOverlayColor"]["value"][1], 0.8, places=5)
        self.finished(run)

    def test_a_box_that_rests_is_left_where_it_stands_while_that_is_right_within_two_pixels(self):
        rect = (200, 200, 260, 250)
        run = self.run_bridge(turn=4.0, tilted=False)
        self.at(150)
        self.show(run, box(0, rect, 1))
        self.assertEqual(self.seen(run), {8: 1})
        # The head turns, and where a thing of the room is seen on the panel moves; so much more each time it is said to be off.
        for off, left in (((0, 0), True), ((1.5, 1.5), True), ((0, 0), True), ((2.5, 0), False), ((0, 0), True), ((0, -2.5), False),
                          ((-1.5, 0), True), ((-1.5, 0), True), ((0, 0), True),
                          # And each side of it by itself: it has grown, or shrunk.
                          ((-2.5, 0, 0, 0), False), ((0, -2.5, 0, 0), False), ((0, 0, 2.5, 0), False), ((0, 0, 0, 2.5), False),
                          ((1.5, 1.5, -1.5, -1.5), True)):
            time.sleep(0.03)
            taken, before = (time.monotonic_ns() - self.start) // MS - 60, len(run.calls(*PLACES))
            (left_, top), _, _, (right, bottom) = self.looks_at(run, 8, self.start + taken * MS)
            there = [side + off[at % len(off)] for at, side in enumerate((left_, top, right, bottom))]
            self.show(run, box(0, there, how=BOX_RESTS), taken_ms=taken)
            self.assertEqual(len(run.calls(*PLACES)) - before, 0 if left else 1, off)
            for corner, wanted in zip(self.looks_at(run, 8, self.start + taken * MS)[::3], (there[:2], there[2:])):
                for side, should in zip(corner, wanted):
                    self.assertAlmostEqual(side, should, delta=RESTS_PX if left else 0.25)
        block = self.finished(run)["pictures"]  # It counts whether the place was known, and not which of them were put anew.
        self.assertEqual((block["boxes_placed"], block["placed_in_room"], block["placed_with_head"]), (15, 15, 0))

    def test_a_box_that_rests_is_put_there_anew_when_it_grew_went_with_the_head_or_the_room_has_another_origin(self):
        rect = (200, 200, 260, 250)
        for what, turn, second, fake in (("grew", None, (198, 198, 262, 252), {}), ("went along", 30.0, rect, {}),
                                         ("another origin", 1.0, rect, {"FAKE_VR_EVENTS": "260:801"})):
            with self.subTest(what):
                run = self.run_bridge(turn=turn or 0.001, tilted=False, **fake)
                self.at(150)
                others = [(20 + 100 * at, 20, 80 + 100 * at, 70) for at in range(4)]  # In all five slots, and both panels of one.
                self.show(run, box(0, rect, 1), *(box(1 + at, other, 2 + at) for at, other in enumerate(others)), taken_ms=90)
                self.assertEqual(self.seen(run), {8 + 2 * at: 1 + at for at in range(5)})
                self.at(400)
                before = len(run.calls(*PLACES))
                rest = [box(0, second, how=BOX_RESTS), *(box(1 + at, other, how=BOX_RESTS) for at, other in enumerate(others))]
                if what == "another origin":  # Until it is known where the headset was: with the head. Then in the room again.
                    self.show(run, *rest, taken_ms=240)
                    self.assertEqual([one["call"] for one in run.calls(*PLACES)[before:]], [WITH_HEAD] * 5)
                    before += 5
                self.show(run, *rest, taken_ms=340)
                self.assertEqual([(one.get("panel"), one["call"]) for one in run.calls(*PLACES)[before:]],
                                 [(8 + 2 * at, IN_ROOM) for at in range(1 if what == "grew" else 5)])
                self.finished(run)

    def test_a_box_that_grew_about_its_middle_and_rests_at_its_former_size_has_that_again(self):
        run, rect = self.run_bridge(turn=0, tilted=False), (200, 200, 300, 280)  # The head keeps still to the last bit, and so does the box's middle.
        self.at(150)
        self.show(run, box(0, rect, 1))
        self.seen(run)
        self.show(run, box(0, (192, 192, 308, 288)))
        taken = self.show(run, box(0, rect, how=BOX_RESTS))
        self.assert_stands(run, 8, rect, taken)
        self.finished(run)

    def test_while_nobody_knows_where_the_headset_was_a_box_that_rests_is_left_where_it_stands(self):
        run = self.run_bridge(turn=0.2, tilted=False, FAKE_VR_HEAD_LOST_MS="230,500")
        self.at(150)
        rest, goes, waits = (200, 200, 260, 250), (20, 200, 80, 250), (350, 50, 450, 150)
        self.show(run, box(0, rest, 1), box(1, goes, 2), box(2, waits, 3), taken_ms=90)
        self.assertEqual(self.seen(run), {8: 1, 10: 2, 12: 3})
        for at, taken, calls in ((400, 340, [(10, WITH_HEAD)]), (440, 380, [(10, WITH_HEAD)]), (640, 580, [(10, IN_ROOM)])):
            self.at(at)
            before = len(run.calls(*PLACES))
            goes = tuple(side + 5 for side in goes)
            self.show(run, box(0, rest, how=BOX_RESTS), box(1, goes), box(2, waits, how=BOX_STAYS), taken_ms=taken)
            self.assertEqual([(one.get("panel"), one["call"]) for one in run.calls(*PLACES)[before:]], calls)
        # One that has no place in the room yet, or another picture, goes with the head until it is known again.
        block = self.finished(run)["pictures"]
        self.assertEqual((block["placed_in_room"], block["placed_with_head"]), (5, 4))

    def test_then_one_that_rests_goes_with_the_head_too_if_another_over_it_does(self):
        """In the room and with the head they would have no order: the cup that is found on the table then could be hidden by it."""
        run = self.run_bridge(turn=0.2, tilted=False, FAKE_VR_HEAD_LOST_MS="230,600")
        self.at(150)
        table, tv, plant, cup = (100, 200, 300, 400), (20, 20, 180, 120), (20, 60, 80, 150), (150, 250, 200, 320)
        self.show(run, box(0, table, 1), box(3, tv, 4), box(1, plant, 2), taken_ms=90)
        self.assertEqual(self.seen(run), {8: 1, 10: 2, 14: 4})
        self.at(400)
        before = len(run.calls(*PLACES))
        # Two that rest and cover a part of the same have the order in which they were put there.
        self.show(run, box(0, table, how=BOX_RESTS), box(3, tv, how=BOX_RESTS), box(1, plant, how=BOX_RESTS), box(2, cup, 3), taken_ms=340)
        self.assertEqual(self.seen(run), {8: 1, 10: 2, 12: 3, 14: 4})
        calls = run.calls(*PLACES)[before:]
        self.assertEqual([(one.get("panel"), one["call"]) for one in calls], [(8, WITH_HEAD), (12, WITH_HEAD)])
        self.assertAlmostEqual(calls[1]["z"], calls[0]["z"] * (1 - NEARER), places=4)
        self.finished(run)

    def test_of_boxes_that_cover_a_part_of_the_same_the_one_in_front_is_nearer(self):
        # From back to front; the third lies over the first and the second.
        rects = [(0, 0, 500, 500), (380, 300, 505, 480), (430, 420, 510, 505), (20, 400, 60, 440), (-90, 40, 10, 120)]
        run = self.run_bridge()
        self.at(150)
        taken = self.show(run, *(box(slot, rect, slot + 1) for slot, rect in enumerate(rects)))
        self.assertEqual(self.seen(run), {8 + 2 * slot: slot + 1 for slot in range(5)})
        for slot, (rect, layers) in enumerate(zip(rects, (0, 1, 2, 1, 1))):  # So many lie behind it, one behind the other.
            self.assert_stands(run, 8 + 2 * slot, rect, taken, ahead=FAR * (1 - NEARER) ** layers)  # As large, however near.
        for front, back in ((1, 0), (2, 0), (2, 1), (3, 0), (4, 0)):
            self.assertGreater(self.assert_in_front(run, 8 + 2 * front, 8 + 2 * back, rects[front], rects[back], taken), 0.99 * NEARER)
        # The same ones in another order; and what touches nothing stands as far away as ever.
        taken = self.show(run, *(box(slot, rects[slot]) for slot in (3, 4, 0)), box(1, (600, 0, 640, 40)), box(2, (600, 41, 640, 80)))
        for slot, ahead in ((3, FAR), (4, FAR), (1, FAR), (2, FAR), (0, FAR * (1 - NEARER))):
            self.assertAlmostEqual(self.ahead(run, 8 + 2 * slot, taken, (0, 0))[0], ahead, places=3)
        self.finished(run)

    def test_a_box_over_two_is_nearer_than_each_of_them_also_when_the_nearer_one_is_named_first(self):
        rects = [(0, 0, 200, 200), (150, 150, 330, 330), (340, 150, 480, 370), (300, 200, 370, 300)]  # The third touches neither of the first two.
        run = self.run_bridge()
        self.at(150)
        taken = self.show(run, *(box(slot, rect, slot + 1) for slot, rect in enumerate(rects)))
        self.assertEqual(self.seen(run), {8 + 2 * slot: slot + 1 for slot in range(4)})
        for front, back in ((1, 0), (3, 1), (3, 2)):
            self.assertGreater(self.assert_in_front(run, 8 + 2 * front, 8 + 2 * back, rects[front], rects[back], taken), 0.99 * NEARER)
        self.finished(run)

    def test_boxes_that_touch_and_part_come_nearer_and_go_back_by_one_step(self):
        run = self.run_bridge()
        self.at(150)
        self.show(run, box(0, (0, 0, 400, 200), 1), box(1, (300, 210, 460, 400), 2))
        self.seen(run)
        for top, layers in ((199, 1), (201, 0), (120, 1), (200, 0), (60, 1)):  # Wherever they cross, and however far from its middle.
            taken = self.show(run, box(0, (0, 0, 400, 200)), box(1, (300, top, 460, 400)))
            self.assert_stands(run, 10, (300, top, 460, 400), taken, ahead=FAR * (1 - NEARER) ** layers)
            self.assert_stands(run, 8, (0, 0, 400, 200), taken)
        self.finished(run)

    def test_one_that_stays_has_its_order_with_those_that_it_covers_and_is_seen_where_it_was(self):
        """The head has turned since it was put there, or not, and its plane is tilted. It is named as behind the others (a large one,
        and smaller things are found first) or as before them (a cup, and the table is found first). It goes nearer or further
        away for that, and to the last line it is seen as before."""
        moved = []
        for turn, after_ms, before_them in ((24.0, 500, False), (-24.0, 500, False), (0.001, 300, False), (24.0, 500, True), (-24.0, 500, True), (0.001, 300, True)):
            with self.subTest(turn=turn, before_them=before_them):
                run = self.run_bridge(turn=turn, tilted=False)
                self.at(200)
                self.show(run, box(0, (200, 150, 360, 330), 1), taken_ms=120)
                self.assertEqual(self.seen(run), {8: 1})
                then = 120 + after_ms
                self.at(then + 50)
                taken = self.start + then * MS
                corners = self.looks_at(run, 8, taken)
                stands = self.around(corners)
                x, y = ((stands[at] + stands[at + 2]) / 2 for at in (0, 1))
                over, over_both, beside = (x, y, x + 120, y + 120), (x + 60, y - 120, x + 200, y + 60), (stands[2] + 5, 20, stands[2] + 45, 60)
                # What the frame says of its place is where it was for its picture, and is not looked at.
                others = [box(1, over, 2), box(2, over_both, 3)]
                waits, before = box(0, (0, 0, 160, 180), how=BOX_STAYS), len(run.calls(IN_ROOM))
                self.show(run, *([*others, waits] if before_them else [waits, *others]), box(3, beside, 4), taken_ms=then)
                self.assertEqual(self.seen(run), {8: 1, 10: 2, 12: 3, 14: 4})
                # Those that are found stand as if it were not there.
                self.assert_stands(run, 10, over, taken)
                self.assert_stands(run, 12, over_both, taken, ahead=FAR * (1 - NEARER))
                margins = [self.assert_in_front(run, *((8, one, stands, rect) if before_them else (one, 8, rect, stands)), taken)
                           for one, rect in ((10, over), (12, over_both))]
                moved.append(8 in [one.get("panel") for one in run.calls(IN_ROOM)[before:]])
                if moved[-1]:  # No further than it must.
                    self.assertAlmostEqual(min(margins), NEARER, delta=0.0005)
                else:
                    self.assertGreater(min(margins), 0.0015)
                for corner, was in zip(self.looks_at(run, 8, taken), corners):
                    self.assertLess(math.dist(corner, was), 0.02)
                self.assertAlmostEqual(self.ahead(run, 14, taken, beside[:2])[0], FAR, places=3)
                block = self.finished(run)["pictures"]
                self.assertEqual((block["boxes_placed"], block["placed_in_room"]), (5, 4))  # And no report says whether it was put anew.
        self.assertEqual(moved, [True, True, True, False, True, True])

    def test_a_large_one_that_stays_keeps_its_shape_whatever_its_order_asks_for_and_goes_where_that_is_too_much(self):
        """The table's box is as wide as the view. After such a turn its one side is seen less than half as high as the other, which
        has left the view. Or the wearer goes to it: by 65 centimetres, or by 130. Then the box is nearer than half way."""
        for turn, goes, cup, seen in ((90.0, 0, (420, 250, 470, 300), {8: 1, 10: 2}), (0.001, 1.3, (250, 250, 300, 300), {8: 1, 10: 2}),
                                      (0.001, 2.6, (250, 250, 300, 300), {10: 2})):
            with self.subTest(turn=turn, goes=goes):
                run = self.run_bridge(turn=turn, tilted=False, goes=goes)
                self.at(200)
                self.show(run, box(0, (20, 160, 400, 420), 1), taken_ms=120)
                self.assertEqual(self.seen(run), {8: 1})
                then = 620
                self.at(then + 50)
                taken = self.start + then * MS
                corners = self.looks_at(run, 8, taken)
                left, right = (corners[at + 2][1] - corners[at][1] for at in (0, 1))
                self.assertEqual(left < 0.5 * right, turn == 90)
                self.show(run, box(0, (20, 160, 400, 420), how=BOX_STAYS), box(1, cup, 2), taken_ms=then)
                self.assertEqual(self.seen(run), seen)
                self.assert_stands(run, 10, cup, taken, delta=0.01)
                if 8 in seen:
                    self.assertGreater(self.assert_in_front(run, 10, 8, cup, self.around(corners), taken), 0.0015)
                    for corner, was in zip(self.looks_at(run, 8, taken), corners):
                        self.assertLess(math.dist(corner, was), 0.1)
                self.finished(run)

    def test_two_that_stay_keep_their_order_when_one_of_them_goes_nearer(self):
        rects = {8: (100, 100, 400, 400), 10: (150, 150, 250, 250), 12: (60, 60, 460, 460)}
        run = self.run_bridge(turn=0.001, tilted=False)
        self.at(150)
        self.show(run, box(0, rects[8], 1), box(1, rects[10], 2))
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        # A still larger thing is found behind both. The one goes nearer for it: to where the other stands.
        taken = self.show(run, box(2, rects[12], 3), *(box(slot, (0, 0, 50, 50), how=BOX_STAYS) for slot in (0, 1)))
        self.assertEqual(self.seen(run), {8: 1, 10: 2, 12: 3})
        for front, back in ((8, 12), (10, 12), (10, 8)):
            self.assertGreater(self.assert_in_front(run, front, back, rects[front], rects[back], taken), 0.99 * NEARER)
        for panel, steps in ((12, 0), (8, 1), (10, 2)):
            self.assert_stands(run, panel, rects[panel], taken, ahead=FAR * (1 - NEARER) ** steps)
        self.finished(run)

    def test_one_that_stays_is_left_alone_while_its_order_holds(self):
        run = self.run_bridge(turn=24.0, tilted=False)
        self.at(200)
        self.show(run, box(0, (134, 227, 324, 277), 1), box(1, (153, 140, 407, 255), 2), taken_ms=120)
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        before = len(run.calls(*PLACES))
        for then in (400, 620):  # Both wait: the one is before the other as they were put there.
            self.at(then + 50)
            self.show(run, *(box(slot, (0, 0, 100, 50), how=BOX_STAYS) for slot in (0, 1)), taken_ms=then)
        self.assertEqual(len(run.calls(*PLACES)), before)
        self.finished(run)

    def test_one_that_stays_while_its_next_picture_loads_comes_up_where_that_belongs(self):
        run = self.run_bridge(loads="8,120", turn=24.0, tilted=False)
        self.at(200)
        self.show(run, box(0, (200, 150, 360, 330), 1), taken_ms=120)
        self.assertEqual(self.seen(run), {8: 1})
        taken = self.show(run, box(0, (100, 150, 260, 330), 2))
        # Where the old one stands does not count: put anew for the order in that direction, the new one would come up there.
        self.show(run, box(1, (90, 140, 400, 340), 3), box(0, (100, 150, 260, 330), how=BOX_STAYS))
        self.assertEqual(self.seen(run, settle=0.2), {7: 2, 10: 3})
        self.assert_stands(run, 7, (100, 150, 260, 330), taken)
        self.finished(run)

    def test_one_that_stays_and_is_out_of_sight_is_in_nobodys_way(self):
        run = self.run_bridge(turn=150.0, tilted=False)
        self.at(150)
        self.show(run, box(0, (200, 150, 360, 330), 1), taken_ms=90)
        self.assertEqual(self.seen(run), {8: 1})
        self.at(750)  # It stands beside the head now, and the plane it stands in runs through there.
        taken = self.show(run, box(0, (200, 150, 360, 330), how=BOX_STAYS), box(1, (200, 150, 360, 330), 2), taken_ms=690)
        self.assertEqual(self.seen(run), {10: 2})  # Nobody could say which hides the other. So it is out of view.
        self.assert_stands(run, 10, (200, 150, 360, 330), taken, delta=0.01)
        self.finished(run)

    def test_one_that_stays_and_was_out_of_sight_is_seen_where_it_stood_when_the_head_has_turned_back(self):
        run = self.run_bridge(turn=400.0, tilted=False)
        self.at(150)
        taken = self.show(run, box(0, (200, 150, 360, 330), 1), taken_ms=90)
        self.assertEqual(self.seen(run), {8: 1})
        for then, seen in ((315, {}), (540, {}), (990, {8: 1})):  # By a quarter of a turn, half of one, and round and round.
            self.at(then + 60)
            self.show(run, box(0, (200, 150, 360, 330), how=BOX_STAYS), taken_ms=then)
            self.assertEqual(self.seen(run, settle=0), seen)
        self.assert_stands(run, 8, (200, 150, 360, 330), taken)
        self.finished(run)

    def test_one_that_stays_goes_out_of_view_when_the_room_gets_another_origin(self):
        run = self.run_bridge(turn=1.0, tilted=False, FAKE_VR_EVENTS="260:801")
        self.at(150)
        self.show(run, box(0, (200, 150, 360, 330), 1), box(1, (20, 20, 80, 70), 2), taken_ms=90)
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        self.at(420)  # Where it stands is counted from the old one: by the new one that is anywhere.
        self.show(run, box(0, (200, 150, 360, 330), how=BOX_STAYS), box(1, (20, 20, 80, 70)), taken_ms=360)
        self.assertEqual(self.seen(run, settle=0), {10: 2})
        self.finished(run)

    def test_a_box_that_rests_is_put_there_anew_with_the_other_one_when_their_order_would_not_hold(self):
        """The head has turned by 8 or 12 degrees since the one that rests was put there, so its plane is tilted now: nearer on one
        side than it would stand if it were put there anew, and further away on the other."""
        scenes = (  # So many degrees; where the one that rests was put; whether it is the one behind; the other one; whether it may stay.
            (12, (59, 221, 216, 279), True, (-46, 268, 174, 523), True),    # Though the middle of the one in front is further away,
            (8, (450, 227, 504, 377), False, (264, 189, 542, 320), True),   # and here too.
            (12, (468, 229, 509, 364), True, (476, 66, 636, 343), False), (12, (8, 112, 56, 178), False, (7, 159, 122, 193), False),
            (12, (134, 227, 324, 277), True, (153, 140, 407, 255), False),  # On the left side alone its order would hold,
            (12, (134, 227, 324, 277), False, (153, 140, 407, 255), False),  # and here on the right side alone.
            (8, (176, 237, 270, 300), True, (180, 57, 426, 357), False),  # By a millimetre and a half, which is too little,
            (8, (178, 171, 243, 262), False, (288, 145, 571, 324), False))  # and here too.
        run = self.run_bridge(turn=24.0, tilted=False)
        self.at(200)
        for mark, (degrees, rect, behind, other, stays) in enumerate(scenes, 1):
            with self.subTest(scene=mark):
                first = (time.monotonic_ns() - self.start) // MS - 60
                self.show(run, box(0, rect, mark, how=BOX_ANOTHER), taken_ms=first)
                self.assertEqual(list(self.seen(run).values()), [mark])
                panel, = self.seen(run, settle=0)
                then = first + 1000 * degrees // 24
                self.at(then + 50)
                now = self.right_there(run, panel, self.start + then * MS)
                before = len(run.calls(IN_ROOM))
                both = [box(0, now, how=BOX_RESTS), box(1, other, 100 + mark, how=BOX_ANOTHER)]
                self.show(run, *(both if behind else both[::-1]), taken_ms=then)
                anew = [one.get("panel", FIRST) for one in run.calls(IN_ROOM)[before:]]
                self.assertEqual(panel in anew, not stays)
                seen = self.seen(run)
                self.assertEqual(sorted(seen.values()), [mark, 100 + mark])
                back, front = sorted(seen, key=seen.get, reverse=not behind)
                self.assert_in_front(run, front, back, now, other, self.start + then * MS)
        self.finished(run)

    def test_when_one_is_put_there_anew_for_the_order_those_it_covers_are_looked_at_again(self):
        rects = (304, 282, 399, 327), (221, 184, 323, 291), (260, -7, 549, 258)
        run = self.run_bridge(turn=24.0, tilted=False)
        self.at(200)
        self.show(run, box(0, rects[0], 1), box(1, rects[1], 2), taken_ms=120)
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        then = 120 + 1000 * 8 // 24
        self.at(then + 50)
        now, before = [self.right_there(run, panel, self.start + then * MS) for panel in (8, 10)], len(run.calls(IN_ROOM))
        both = [box(slot, rect, how=BOX_RESTS) for slot, rect in enumerate(now)]
        self.show(run, *both, taken_ms=then)
        self.assertEqual(len(run.calls(IN_ROOM)), before)  # As they stand their order holds.
        # A third one in front of the second: that has to be put there anew, and then it is not in front of the first one.
        self.show(run, *both, box(2, rects[2], 3), taken_ms=then)
        self.assertEqual({one.get("panel") for one in run.calls(IN_ROOM)[before:]} - {12}, {8, 10})  # It can be there by now.
        self.assertEqual(self.seen(run), {8: 1, 10: 2, 12: 3})
        for front, back, here, there in ((10, 8, now[1], now[0]), (12, 10, rects[2], now[1])):
            self.assert_in_front(run, front, back, here, there, self.start + then * MS)
        self.finished(run)

    def test_whatever_moves_or_rests_each_box_is_right_and_in_the_order_it_was_named_in(self):
        """Five things of a room, some at rest and some not, while the head turns by 30 degrees: where each box is seen, and which
        of two that cover a part of the same is nearer, at the corners of that part."""
        run = self.run_bridge(turn=20.0)
        self.at(200)
        first = self.start + 120 * MS  # Seen from there a thing is a rectangle ``ahead`` metres away.
        things = [((0, 60, 420, 470), 3.0), ((150, 150, 330, 330), 2.0), ((300, 200, 470, 300), 1.5), ((350, 250, 400, 290), 2.5), ((60, 380, 200, 480), 2.0)]
        pixel, kept = PANEL.panel_width_m / PANEL.distance_m / W, 0

        def seen(number, taken):
            """Where thing ``number`` is on the panel then, as a rectangle around it; the third moves to the right."""
            (left, top, right, bottom), ahead = things[number]
            moved, then, points = (taken - first) / 1e9 * 60 if number == 2 else 0, self.head(taken), []
            for x, y in ((left, top), (right, top), (left, bottom), (right, bottom)):
                there = ((x + moved - W / 2) * pixel * ahead, (H / 2 - y) * pixel * ahead, -ahead, 1)
                room = [sum(a * b for a, b in zip(row, there)) for row in self.head(first)]
                near = [sum(then[at][side] * (room[at] - then[at][3]) for at in range(3)) for side in range(3)]
                points.append((near[0] / -near[2] / pixel + W / 2, H / 2 - near[1] / -near[2] / pixel))
            xs, ys = zip(*points)
            return [min(xs), min(ys), max(xs), max(ys)]
        for number in range(40):
            time.sleep(0.02)
            taken = (time.monotonic_ns() - self.start) // MS - 60
            if taken > 1600:  # The head has turned by 30 degrees: soon the first of them is beside the panel.
                break
            at = self.start + taken * MS
            rects = [[min(max(side, -W + 1), 2 * W - 1) for side in seen(one, at)] for one in range(5)]
            before = len(run.calls(*PLACES))
            self.show(run, *(box(one, rects[one], one + 1 if not number else None, how=BOX_RESTS if number and one != 2 else BOX_PLACED, size=(50, 40))
                             for one in range(5)), taken_ms=taken)
            if not number:
                self.assertEqual(len(self.seen(run)), 5)
                continue
            kept += 5 - (len(run.calls(*PLACES)) - before)
            for one, rect in enumerate(rects):
                corners = self.looks_at(run, 8 + 2 * one, at)
                for corner, wanted in zip(corners, ((rect[0], rect[1]), (rect[2], rect[1]), (rect[0], rect[3]), (rect[2], rect[3]))):
                    self.assertLess(max(abs(a - b) for a, b in zip(corner, wanted)), RESTS_PX + 0.3, (number, one))
                for behind, other in enumerate(rects[:one]):
                    if all(rect[low] < other[low + 2] and other[low] < rect[low + 2] for low in (0, 1)):
                        self.assert_in_front(run, 8 + 2 * one, 8 + 2 * behind, rect, other, at)
        self.assertGreater(number, 5)
        self.assertGreater(kept, 3)  # And some stood where they were.
        self.finished(run)

    def test_without_a_place_of_the_headset_the_boxes_go_with_the_head(self):
        run = self.run_bridge(turn=None)
        self.show(run, box(0, (100, 100, 200, 180), 1))
        self.assertEqual(self.seen(run), {8: 1})
        told = self.now(run)[8]
        self.assertEqual(run.calls(IN_ROOM), [])
        pixel = PANEL.panel_width_m * FAR / PANEL.distance_m / W
        for axis, wanted in (("x", (150 - W / 2) * pixel + FAR / PANEL.distance_m * PANEL.x_m),
                             ("y", FAR / PANEL.distance_m * PANEL.y_m - (140 - H / 2) * pixel), ("z", -FAR)):
            self.assertAlmostEqual(told["place"][axis], wanted, places=4)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["placed_in_room"], block["placed_with_head"]), (0, 1))

    def test_a_runtime_that_never_says_that_a_picture_is_loaded_is_waited_for_less_and_less(self):
        run = self.run_bridge(loads="0")
        self.at(150)
        waits = []
        for mark in range(1, 9):
            self.show(run, box(0, (0, 0, 100, 80), mark))
            self.assertEqual(list(self.seen(run, settle=0.1).values()), [mark])
            copy = run.calls("SetOverlayRaw")[-1]
            up = next(one for one in run.calls(IN_ROOM) if one["start_ns"] > copy["end_ns"])
            waits.append((up["start_ns"] - copy["end_ns"]) / MS)
        self.assertTrue(all(60 <= wait < 85 for wait in waits[:5]), waits)
        self.assertTrue(all(25 <= wait < 50 for wait in waits[5:]), waits)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["loaded"], block["not_loaded_in_time"]), (0, 8))

    def test_pictures_that_come_while_one_is_waited_for_do_not_make_the_wait_longer(self):
        run = self.run_bridge(loads="8,400")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        self.seen(run)
        for mark in range(2, 14):
            self.show(run, box(0, (0, 0, 100, 80), mark))
            time.sleep(0.03)
        copy = [one for one in run.calls("SetOverlayRaw") if one["first"] == 2][0]
        up = next(one for one in run.calls(IN_ROOM) if one.get("panel", FIRST) == 7)
        self.assertTrue(250 * MS <= up["start_ns"] - copy["end_ns"] < 290 * MS, (up["start_ns"] - copy["end_ns"]) / MS)
        self.finished(run)

    def test_what_is_seen_is_not_seen_for_longer_than_it_may_be_while_the_next_one_loads(self):
        run = self.run_bridge(loads="8,500")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        self.seen(run)
        last = self.show(run, box(0, (1, 0, 101, 80)), life_ns=300 * MS) + DELAY + 300 * MS  # So long it may be seen.
        time.sleep(max(0, (last - 50 * MS - time.monotonic_ns()) / 1e9))
        self.show(run, box(0, (0, 0, 100, 80), 2))
        self.show(run, box(0, (2, 0, 102, 80)))  # Of the next picture: the one that is seen is no newer for it.
        time.sleep(0.12)
        gone = run.calls(WITH_HEAD)[-1]
        self.assertEqual((gone.get("panel"), in_view(gone)), (8, False))
        self.assertTrue(0 <= gone["start_ns"] - last < 30 * MS, (gone["start_ns"] - last) / MS)
        self.assertEqual(run.named("frame_expired")[-1:], [])
        self.finished(run)

    def test_a_picture_that_is_loaded_when_its_frames_deadline_has_passed_is_not_seen_at_all(self):
        # The five are loaded from six milliseconds before that deadline to fourteen after it, and the bridge looks at it every twenty.
        run = self.run_bridge(loads=",".join(map(str, range(114, 139, 5))), FAKE_VR_LOG_QUERIES="1")
        self.at(150)
        taken = self.show(run, *(box(slot, (100 * slot, 0, 100 * slot + 60, 40), slot + 1) for slot in range(5)), life_ns=150 * MS)
        deadline = taken + DELAY + 150 * MS
        self.assertEqual(run.wait("frame_expired")["outcome"], "hidden")
        late = [(one["start_ns"] - deadline) / MS for one in run.calls(IN_ROOM) if one["start_ns"] > deadline + 2 * MS]
        self.assertEqual(late, [])
        self.finished(run)

    def test_a_frame_of_boxes_that_is_handed_over_too_late_is_taken_down_and_asks_for_every_picture_again(self):
        run = self.run_bridge(FAKE_VR_SetOverlayRaw_DELAY_MS=",".join(["0"] * (CLEAR + 1) + ["300"]))
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        self.assertEqual(self.seen(run), {8: 1})
        run.send(frame(2, time.monotonic_ns(), box(0, (0, 0, 100, 80), 2), life_ns=200 * MS))  # Its copy takes 300 ms.
        line = run.wait("frame_refused")
        self.assertEqual((line["frame_id"], line["reason"]), (2, "expired_before_show"))
        line = run.wait("frame_expired")
        self.assertEqual((line["outcome"], line["hide_ok"], line["withdrawal_settled"]), ("expired_before_show", True, True))
        self.assertEqual(len(self.own(run, "HideOverlay")), CLEAR)
        run.send(frame(3, time.monotonic_ns(), box(0, (0, 0, 100, 80))))
        self.assertEqual(run.wait("frame_refused", 2)["reason"], "box_without_picture")
        run.send(frame(4, time.monotonic_ns(), box(0, (0, 0, 100, 80), 4)))
        run.wait("frame_presented", 2)
        self.assertEqual(list(self.seen(run).values()), [4])
        self.assertEqual(self.finished(run)["frames_expired_in_upload"], 1)

    def test_a_refused_frame_does_not_let_what_is_seen_stay_longer(self):
        run = self.run_bridge()
        self.at(150)
        taken = self.show(run, box(0, (0, 0, 100, 80), 1), life_ns=300 * MS)
        run.send(frame(2, time.monotonic_ns(), box(0, (0, 0, 100, 80)), box(1, (200, 0, 300, 80))))
        self.assertEqual(run.wait("frame_refused")["reason"], "box_without_picture")
        line = run.wait("frame_expired")
        self.assertEqual((line["frame_id"], line["deadline_ns"]), (1, taken + DELAY + 300 * MS))
        self.finished(run)

    def test_no_panel_is_shown_over_a_hide_that_is_not_answered(self):
        run = self.run_bridge(FAKE_VR_HIDE_LAG_MS="120")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1), life_ns=200 * MS)
        end = time.monotonic() + 3
        while len(self.own(run, "HideOverlay")) < CLEAR and time.monotonic() < end:
            time.sleep(0.002)
        run.send(frame(2, time.monotonic_ns(), box(0, (0, 0, 100, 80), 2)))  # Every box has its picture: it is taken.
        run.wait("frame_presented", 2)
        hidden, shown = self.own(run, "HideOverlay")[CLEAR - 1], self.own(run, "ShowOverlay")[CLEAR]
        self.assertGreaterEqual(shown["start_ns"] - hidden["end_ns"], 119 * MS)
        self.finished(run)

    # -- all of them -----------------------------------------------------------------------------------------------

    def test_all_ten_panels_are_shown_once_with_the_first_boxes_and_taken_down_at_a_deadline(self):
        run = self.run_bridge()
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        for _ in range(4):
            self.show(run, box(0, (0, 0, 100, 80)))
        self.assertEqual([one.get("panel", FIRST) for one in run.calls("ShowOverlay")], list(range(FIRST, FIRST + CLEAR)))
        self.show(run, box(0, (0, 0, 100, 80)), life_ns=150 * MS)
        line = run.wait("frame_expired")
        self.assertEqual((line["outcome"], line["hide_ok"], line["frame_id"]), ("hidden", True, self.number))
        self.assertEqual([one.get("panel", FIRST) for one in self.own(run, "HideOverlay")], list(range(FIRST, FIRST + CLEAR)))
        # Nothing stands there any more, so a place alone is refused; a picture is taken again, and all are shown.
        self.number += 1
        run.send(frame(self.number, time.monotonic_ns(), box(0, (0, 0, 100, 80))))
        line = run.wait("frame_refused")
        self.assertEqual((line["reason"], line["frame_id"]), ("box_without_picture", self.number))
        self.number += 1
        run.send(frame(self.number, time.monotonic_ns(), box(0, (0, 0, 100, 80), 2)))
        run.wait("frame_presented", self.number - 1)
        self.assertEqual(list(self.seen(run).values()), [2])
        self.assertEqual(len(run.calls("ShowOverlay")), 2 * CLEAR)
        report = self.finished(run)
        self.assertEqual((report["boxes_without_a_picture"], report["expired_frames"]), (1, 1))

    def test_a_runtime_that_is_slow_to_bring_the_panels_up_is_not_asked_again_with_every_frame(self):
        run = self.run_bridge(FAKE_VR_ORDERED_LAG_MS="150")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        for _ in range(8):
            time.sleep(0.03)
            self.show(run, box(0, (0, 0, 100, 80)))
        self.assertEqual(len(run.calls("ShowOverlay")), CLEAR)
        run.send(visibility_packet(1, False))  # After a hide it is asked at once, and again once.
        run.send(visibility_packet(2, True))
        self.show(run, box(0, (0, 0, 100, 80), 2))
        self.show(run, box(0, (0, 0, 100, 80)))
        run.wait("overlay_shown")
        self.assertEqual(len(run.calls("ShowOverlay")), 2 * CLEAR)
        self.finished(run)

    def test_a_frame_with_one_box_that_has_no_picture_changes_nothing(self):
        run = self.run_bridge()
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        self.seen(run)
        before = len(self.own(run))
        self.number += 1
        run.send(frame(self.number, time.monotonic_ns(), box(1, (0, 0, 100, 80)), box(2, (0, 0, 100, 80), 7)))
        run.wait("frame_refused")
        self.assertEqual(len(self.own(run)), before)
        self.finished(run)

    def test_after_a_refused_frame_none_is_taken_until_one_has_a_picture_for_every_box(self):
        run = self.run_bridge(loads="8,8,60")
        self.at(150)
        taken = self.show(run, box(0, (0, 0, 100, 80), 1), box(1, (200, 0, 300, 80), 2))
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        # Taken before the last one: refused, and with it the picture that its sender takes for handed over.
        for number, boxes, observed, reason in ((2, (box(0, (0, 0, 100, 80), 3), box(1, (200, 0, 300, 80))), taken + DELAY - MS, "stale"),
                                                (3, (box(0, (0, 0, 100, 80)), box(1, (200, 0, 300, 80))), None, "box_without_picture"),
                                                (4, (box(0, (0, 0, 100, 80)), box(1, (200, 0, 300, 80), 4)), None, "box_without_picture")):
            run.send(frame(number, observed or time.monotonic_ns(), *boxes))
            line = run.wait("frame_refused", number - 1)
            self.assertEqual((line["frame_id"], line["reason"]), (number, reason))
        self.assertEqual(self.seen(run), {8: 1, 10: 2})
        self.number = 4
        for boxes in ((box(0, (0, 0, 100, 80), 5), box(1, (200, 0, 300, 80), 6)), (box(0, (0, 0, 100, 80)), box(1, (200, 0, 300, 80)))):
            self.number += 1
            run.send(frame(self.number, time.monotonic_ns(), *boxes))
            run.wait("frame_presented", self.number - 3)
        self.assertEqual(self.seen(run, settle=0.12), {7: 5, 9: 6})
        # Nobody knows whose boxes the old ones were: what was refused may have said that a slot has another. So they go at once,
        # and not when the new pictures are loaded.
        first = next(one for one in run.calls("SetOverlayRaw") if one["first"] == 5)
        gone = [one for one in run.calls(WITH_HEAD) if one.get("panel") in (8, 10) and not in_view(one)][-2:]
        self.assertTrue(all(one["end_ns"] <= first["start_ns"] for one in gone), gone)
        self.assertEqual(self.finished(run)["boxes_without_a_picture"], 2)

    def test_a_frame_that_expired_on_its_way_takes_its_picture_with_it(self):
        run = self.run_bridge()
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        self.assertEqual(self.seen(run), {8: 1})
        run.send(frame(2, time.monotonic_ns() - 10 * MS, box(0, (0, 0, 100, 80), 2), life_ns=5 * MS))
        self.assertEqual(run.wait("frame_refused")["reason"], "expired_on_arrival")
        run.send(frame(3, time.monotonic_ns(), box(0, (0, 0, 100, 80))))  # Its sender takes the second picture for handed over.
        self.assertEqual(run.wait("frame_refused", 2)["reason"], "box_without_picture")
        self.finished(run)

    def test_a_frame_that_is_refused_for_want_of_a_picture_does_not_end_the_wait_for_a_hide(self):
        for lag, settled in ((150, True), (400, False)):  # Within the bound, and not: then the run ends, whatever came meanwhile.
            with self.subTest(lag=lag):
                run = self.run_bridge(FAKE_VR_HIDE_LAG_MS=str(lag))
                self.at(150)
                self.show(run, box(0, (0, 0, 100, 80), 1), life_ns=200 * MS)
                end = time.monotonic() + 3
                while not self.own(run, "HideOverlay") and time.monotonic() < end:
                    time.sleep(0.002)
                run.send(frame(2, time.monotonic_ns(), box(0, (0, 0, 100, 80))))
                run.wait("frame_refused")
                line = run.wait("frame_expired")
                self.assertEqual((line["withdrawal_settled"], line["settled_by"] == "next_frame"), (settled, False), line)
                if settled:
                    self.assertGreaterEqual(line["api_hidden_ns"] - line["hide_called_ns"], lag * MS)
                    self.finished(run)
                else:
                    code, report = run.finish(stop=False)
                    self.assertEqual((code, report["error"]), (1, "overlay_visible_after_hide"))

    def test_a_hide_is_answered_when_every_panel_has_answered_it(self):
        for panel in (8, 9, 16):  # The second, and two of those that only boxes have.
            with self.subTest(panel=panel):
                run = self.run_bridge(**{f"FAKE_VR_HIDE_LAG_MS_P{panel}": "120"})
                self.at(150)
                self.show(run, box(0, (0, 0, 100, 80), 1))
                self.seen(run)
                run.send(visibility_packet(1, False))
                asked = run.wait("hide_requested")["request_ns"]
                self.assertGreaterEqual(run.wait("overlay_hidden")["observed_ns"] - asked, 120 * MS)
                self.assertGreaterEqual(run.wait("visibility_api_reading")["api_turned_after_request_ms"], 120)
                run.send(visibility_packet(2, True))
                run.wait("show_returned")
                self.show(run, box(0, (0, 0, 100, 80), 2), life_ns=150 * MS)
                line = run.wait("frame_expired")
                self.assertGreaterEqual(min(line["api_hidden_ns"], line["hidden_event_ns"]) - line["hide_called_ns"], 120 * MS)
                self.finished(run)

    def test_a_panel_that_the_runtime_took_down_by_itself_is_shown_again(self):
        run = self.run_bridge(FAKE_VR_HIDES_ITSELF_MS_P12="400")  # It was read to be up before.
        self.at(150)
        self.show(run, box(2, (0, 0, 100, 80), 1))
        for _ in range(26):  # It is looked at five times a second.
            time.sleep(0.03)
            self.show(run, box(2, (0, 0, 100, 80)))
        shows = run.calls("ShowOverlay")
        self.assertEqual((len(shows), {one["visible"] for one in shows[CLEAR:]}), (2 * CLEAR, {True}))
        self.finished(run)

    def test_a_panel_of_which_nothing_is_awaited_is_listened_to_all_the_same(self):
        run = self.run_bridge(FAKE_VR_CLOSES_MS_P12="300")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        code, report = run.finish(stop=False)
        self.assertEqual((code, report["status"], report["cleanup_ok"]), (0, "stopped", True), report)
        shown, hidden = self.own(run, "ShowOverlay")[2], self.own(run, "HideOverlay")[0]
        self.assertTrue(300 * MS <= hidden["start_ns"] - shown["start_ns"] < 300 * MS + 260 * MS, (hidden["start_ns"] - shown["start_ns"]) / MS)
        self.assert_taken_away(run)

    def test_while_nothing_is_shown_the_panels_are_left_alone(self):
        run = self.run_bridge(FAKE_VR_LOG_QUERIES="1")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1), life_ns=150 * MS)
        run.wait("frame_expired")
        run.send(visibility_packet(1, False))  # This hide changes nothing, and its event never comes.
        run.wait("visibility_event_missing")
        time.sleep(0.05)
        before = len(run.calls("PollNextOverlayEvent", "IsOverlayVisible"))
        time.sleep(0.6)
        self.assertLess(len(run.calls("PollNextOverlayEvent", "IsOverlayVisible")) - before, 0.6 * 100)
        self.finished(run)

    def test_after_a_hide_that_was_asked_for_nothing_of_the_old_boxes_is_seen_again(self):
        run = self.run_bridge(loads="8,8,60")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1), box(1, (200, 0, 300, 80), 2))
        self.seen(run)
        run.send(visibility_packet(1, False))
        line = run.wait("overlay_hidden")  # One line, when all ten have said so.
        self.assertEqual(line["cycle"], 1)
        run.send(visibility_packet(2, True))  # Without a frame since: nothing of them comes up again with the panels.
        self.assertEqual(run.wait("overlay_shown")["cycle"], 2)
        first = [one["start_ns"] for one in run.calls("ShowOverlay")][CLEAR]
        self.assertEqual([one.get("panel", FIRST) for one in run.calls(WITH_HEAD)[CLEAR:] if one["end_ns"] < first], [8, 10])
        self.assertEqual(self.seen(run, settle=0), {})
        run.send(visibility_packet(3, False))
        run.wait("overlay_hidden", 2)
        self.show(run, box(0, (300, 300, 400, 380), 3))  # And with one.
        run.send(visibility_packet(4, True))
        run.wait("overlay_shown", 2)
        self.assertEqual(self.seen(run, settle=0.1), {7: 3})
        self.finished(run)

    def test_the_panels_are_not_asked_after_more_than_two_in_turn_are(self):
        asked = {}
        for way in ("copies-by-box", "copies-in-room"):
            run = self.run_bridge(SIGHTCIRCUIT_PICTURES=way, FAKE_VR_LOG_QUERIES="1")
            self.at(150)
            for number in range(1, 21):
                if way == "copies-by-box":
                    self.show(run, box(0, (number, 0, 100 + number, 80), number if number in (1, 11) else None))
                else:
                    run.send(bridge.tile(number, time.monotonic_ns(), LIFE, mark=number))
                    run.wait("frame_presented", number)
                time.sleep(0.03)
            calls = run.calls("PollNextOverlayEvent", "IsOverlayVisible")
            asked[way] = len([one for one in calls if one["start_ns"] > self.start + 300 * MS])
            self.assertEqual(run.finish()[0], 0)
        self.assertLess(asked["copies-by-box"], 1.6 * asked["copies-in-room"], asked)

    def test_a_signal_ends_the_run_in_order(self):
        import signal
        run = self.run_bridge(loads="8,200")
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        self.seen(run)
        self.show(run, box(0, (0, 0, 100, 80), 2))
        run.process.send_signal(signal.SIGTERM)
        self.assertEqual(self.finished(run, stop=False)["status"], "stopped")
        self.assertEqual([one["first"] for one in run.calls("SetOverlayRaw")[CLEAR:]], [1, 2])

    def test_a_picture_that_the_runtime_cannot_read_ends_the_run_with_all_taken_down(self):
        run = self.run_bridge(FAKE_VR_COPY_FAILS=str(CLEAR + 2))
        self.at(150)
        self.show(run, box(0, (0, 0, 100, 80), 1))
        run.send(frame(2, time.monotonic_ns(), box(0, (0, 0, 100, 80), 2)))
        code, report = run.finish(stop=False)
        self.assertEqual((code, report["error"], report["cleanup_ok"]), (1, "overlay_image_failed", True))
        self.assert_taken_away(run)

    def test_no_line_and_no_report_says_where_the_headset_was(self):
        def flat(value, name=""):
            if isinstance(value, dict):
                return [one for key, inner in value.items() for one in flat(inner, f"{name}.{key}")]
            if isinstance(value, list):
                return [one for index, inner in enumerate(value) for one in flat(inner, f"{name}[{index}]")]
            return [(name, value)]
        said, put = [], []
        for turn in (turns.TURNS, -37.0, 0.001):  # Two heads that are never at one place, and one that keeps still.
            run = self.run_bridge(turn=turn, tilted=False)
            self.at(150)
            self.show(run, box(0, (0, 0, 100, 80), 1), box(1, (300, 0, 400, 80), 2), box(2, (200, 200, 260, 240), 3))
            self.seen(run)
            before = len(run.calls(IN_ROOM))
            self.show(run, box(0, (9, 0, 109, 80)), box(1, (300, 0, 400, 80), how=BOX_STAYS), box(2, (200, 200, 260, 240), how=BOX_RESTS))
            put.append(len(run.calls(IN_ROOM)) - before)
            self.finished(run)
            said.append([flat(line) for line in run.lines])
        self.assertEqual(put, [2, 2, 1])  # The one that rests is put there anew where the head has turned, and no line says so.
        for other in said[1:]:
            self.assertEqual([[name for name, _ in line] for line in said[0]], [[name for name, _ in line] for line in other])
            differ = {name for one, two in zip(said[0], other) for (name, a), (_, b) in zip(one, two) if a != b}
            self.assertEqual({name for name in differ if not name.endswith(("_ns", "_ms"))}, set())

    def test_each_refused_packet_ends_the_run_with_all_taken_down(self):
        import struct
        from sightcircuit.hud.contract import BOX_PLACE_FORMAT, OBSERVED_BOXES_PREFIX_FORMAT
        now = time.monotonic_ns()

        def raw(*places, count=None, pixels=b"", kind=OPCODE_OBSERVED_BOXES):
            head = struct.pack(OBSERVED_BOXES_PREFIX_FORMAT, 1, now, now + LIFE, len(places) if count is None else count)
            return packet(kind, head + b"".join(struct.pack(BOX_PLACE_FORMAT, *place) for place in places) + pixels)
        good = (0, 0.0, 0.0, 10.0, 10.0, 1.0, 1.0, 0, 2, 2)
        nan = float("nan")
        refused = [(raw(), "invalid_boxes_frame"), (raw(count=6), "invalid_boxes_frame"), (raw(good), "invalid_boxes_frame"),
                   (raw(good, pixels=bytes(17)), "invalid_boxes_frame"), (raw(good, good, pixels=bytes(32)), "invalid_boxes_frame"),
                   (packet(OPCODE_OBSERVED_BOXES, bytes(27)), "invalid_packet_size"),
                   (observed_frame_packet(1, now, now + LIFE, W, H, bytes(W * H * 4)), "a_panel_each_requires_boxes")]
        for at, value in ((0, 5), (1, nan), (1, 9.5), (1, -W - 1.0), (3, 2.0 * W + 1), (4, float("inf")), (5, 0.0), (5, 1.01), (5, nan), (6, 0.0),
                          (6, nan), (7, BOX_RESTS), (7, BOX_STAYS), (7, BOX_ANOTHER + 1), (8, 0), (8, W + 1), (9, 0)):
            refused.append((raw(good[:at] + (value,) + good[at + 1:], pixels=bytes(16)), "invalid_boxes_frame"))
        refused.append((raw(good[:7] + (BOX_ANOTHER, 0, 0)), "invalid_boxes_frame"))  # Another box needs its picture.
        while refused:  # Eight bridges at a time: each takes a second to end in order.
            some, refused = refused[:8], refused[8:]
            runs = [self.run_bridge() for _ in some]
            for run, (data, _error) in zip(runs, some):
                run.send(data, may_be_refused=True)
            for run, (data, error) in zip(runs, some):
                with self.subTest(error=error, data=data[:80]):
                    code, report = run.finish(stop=False)
                    self.assertEqual((code, report["error"], report["cleanup_ok"]), (1, error, True), report)
                    self.assertEqual(run.calls("ShowOverlay"), [])


class Thing:
    """As much of a ``box_glide.Thing`` as ``BoxPanels`` looks at."""

    def __init__(self, name, seen_ns):
        self.name, self.seen_ns, self.stood, self.size, self.light = name, seen_ns, None, None, (1.0, 1.0)


@unittest.skipUnless(NUMPY, "Needs NumPy")
class BoxPanelsTests(unittest.TestCase):
    """When a box gets a new picture, and what is said of it otherwise."""
    CUP, TV = (100, 100, 180, 200), (300, 60, 460, 160)

    def setUp(self):
        self.panels, self.now, self.things = BoxPanels(PANEL, lambda boxes: boxes), 10 ** 10, {}

    def shown(self, *boxes, **changed):
        """What a ``Glide`` would say: ``(name, exact sides)`` each, a thing for each name."""
        for name, _sides in boxes:
            self.things.setdefault(name, Thing(name, self.now))
        things = tuple(self.things[name] for name, _sides in boxes)
        drawn = tuple(PanelBox(name, 1.0, tuple(box_glide.whole(*sides[at::2], 512)[end] for end in (0, 1) for at in (0, 1))) for name, sides in boxes)
        light = changed.get("light", (1.0, 1.0))
        return box_glide.Shown(drawn, things, self.now, (light,) * len(things), (changed.get("percent", 87),) * len(things),
                               tuple(tuple(map(float, sides)) for _name, sides in boxes), (changed.get("rests", False),) * len(things))

    def say(self, *boxes, after_ms=33, fresh=True, adrift=(), **changed):
        """What is handed on for these, by name; None for nothing."""
        self.now += after_ms * MS
        made = self.panels.boxes(self.shown(*boxes, **changed), [(self.things[name], light) for name, light in adrift], self.now, fresh)
        if made is None:
            return None
        said, what = made
        self.panels.handed_on(what)
        slots = {picture.slot: thing.name for thing, picture in what[0].items()}
        return {slots[box.slot]: box for box in said}

    def test_a_box_gets_a_picture_when_it_is_new_and_none_while_it_moves_fades_or_grows_a_little(self):
        first = self.say(("cup", self.CUP))["cup"]
        self.assertIsNotNone(first.image)
        for sides, light in (((110.25, 90.5, 190.25, 190.5), (1.0, 1.0)), ((110.25, 90.5, 196.25, 196.5), (1.0, 0.5)), (self.CUP, (1.0, 0.3))):
            box = self.say(("cup", sides), light=light)["cup"]
            self.assertEqual((box.image, box.slot, box.alpha, box.how), (None, first.slot, light[1], BOX_PLACED))
            picture = self.panels.up[self.things["cup"]]
            # The box within its picture is where the thing is, within a pixel; to the last bit while it is as large.
            off = box_panels.furthest(box_panels.drawn_out(sides, picture)(picture.rect), sides)
            self.assertLess(off, 1e-9 if sides[2] - sides[0] == 80 else 1 + 1e-9)
            self.assertEqual(box.rect, box_panels.drawn_out(sides, picture)(picture.place))
        self.assertEqual(self.panels.pictures, 1)

    def test_each_thing_that_looks_different_gets_a_new_picture(self):
        for what, second in (("another name", dict(boxes=(("bowl", self.CUP),))), ("unsure", dict(light=(0.0, 1.0), ends=0.0)),
                             ("half way to unsure", dict(light=(0.5, 1.0), ends=0.0)), ("larger", dict(boxes=(("cup", (100, 100, 191, 200)),))),
                             ("higher", dict(boxes=(("cup", (100, 100, 180, 213)),))), ("narrower", dict(boxes=(("cup", (100, 100, 169, 200)),))),
                             ("lower", dict(boxes=(("cup", (100, 100, 180, 187)),))), ("its name below", dict(stood="below")),
                             ("another reaches in", dict(boxes=(("cup", self.CUP), ("bowl", (150, 150, 210, 210)))))):
            with self.subTest(what):
                self.setUp()
                self.say(("cup", self.CUP))
                self.say(("cup", self.CUP), after_ms=5000)
                self.assertEqual(self.panels.pictures, 1)
                thing = self.things["cup"]
                thing.light, thing.stood = (second.get("ends", 1.0), 1.0), second.get("stood", thing.stood)
                if what == "another name":
                    thing.name = "bowl"
                    self.things["bowl"] = thing
                said = self.say(*second.get("boxes", (("cup", self.CUP),)), light=second.get("light", (1.0, 1.0)))
                self.assertIsNotNone(next(iter(said.values())).image, what)
                self.assertIn(self.panels.pictures, (2, 3) if "reaches" in what else (2,))
        for what, second in (("a little wider", dict(boxes=(("cup", (100, 100, 189, 200)),))), ("a little narrower", dict(boxes=(("cup", (100, 100, 171, 200)),))),
                             ("a third of the way to unsure", dict(light=(0.7, 1.0), ends=0.0))):
            with self.subTest(what):
                self.setUp()
                self.say(("cup", self.CUP))
                self.things["cup"].light = (second.get("ends", 1.0), 1.0)
                self.say(*second.get("boxes", (("cup", self.CUP),)), light=second.get("light", (1.0, 1.0)))
                self.assertEqual(self.panels.pictures, 1)

    def test_no_picture_is_outdated_as_soon_as_it_is_made(self):
        """A box is never drawn narrower than twelve pixels. One of ten and a half is then drawn by a seventh wider than it is, and
        measured against itself it got a new picture with every word: thirty a second."""
        for size in np.arange(4, 15, 0.25):
            for part in (0, 0.25, 0.5, 0.75):
                for sides in ((100 + part, 100.0, 100 + part + size, 180.0), (100.0, 100 + part, 180.0, 100 + part + size)):
                    self.setUp()
                    for _ in range(3):
                        self.say(("cup", sides))
                    self.assertEqual(self.panels.pictures, 1, sides)

    def test_the_name_of_a_narrow_box_that_trembles_stays_as_wide_and_where_it_is(self):
        """"BOTTLE 87%" is seven times as wide as a box of 16 pixels. Drawn out with it its ends would go by seven pixels for one."""
        narrow = (200.0, 150.0, 216.0, 240.0)
        self.say(("bottle", narrow))
        picture = self.panels.up[self.things["bottle"]]
        self.assertGreater(picture.place[2] - picture.place[0], 100)
        for left, right in ((0, 1), (-1, 0), (1, 0), (0, -1), (1, -1), (-1, 1), (1, 1), (0.25, -0.5)):
            box = self.say(("bottle", (200 + left, 150, 216 + right, 240)))["bottle"]
            self.assertAlmostEqual(box.rect[2] - box.rect[0], picture.place[2] - picture.place[0])
            self.assertAlmostEqual(box.rect[0] - picture.place[0], (left + right) / 2)  # Its middle is the box's.
        # What grows or shrinks by more is drawn out by the rest, and nothing jumps on the way there.
        for way in (1, -1):
            self.setUp()
            before = None
            for by in np.arange(0, 12, 0.25):
                wide = 100 + way * by
                box = self.say(("tv", (200.0, 150.0, 200 + wide, 240.0)))["tv"]
                picture = self.panels.up[self.things["tv"]]
                left, _, right, _ = box_panels.drawn_out((200.0, 150.0, 200 + wide, 240.0), picture)(picture.rect)
                off = way * min(by / 2, 1)
                self.assertAlmostEqual(left, 200 + off)
                self.assertAlmostEqual(right, 200 + wide - off)
                if before is not None:
                    self.assertLess(max(abs(a - b) for a, b in zip(box.rect, before)), 0.5)
                before = box.rect
            self.assertEqual(self.panels.pictures, 1)
            self.say(("tv", (200, 150, 300 + 12.25 * way, 240)))
            self.assertEqual(self.panels.pictures, 2)

    def test_a_number_alone_waits_for_two_seconds(self):
        self.say(("cup", self.CUP), percent=87)
        seen = []
        for _ in range(40):
            box = self.say(("cup", self.CUP), percent=80, after_ms=100)["cup"]
            seen.append(box.image is not None)
        self.assertEqual([at for at, new in enumerate(seen) if new], [19])

    def test_where_a_smaller_box_reaches_in_the_larger_ones_line_is_drawn_anew_only_when_that_place_has_moved(self):
        for moves, pictures in ((3, 2), (12, 2), (13, 3)):  # One for each box; and the larger one's second.
            self.setUp()
            self.say(("tv", self.TV), ("cup", (280, 100, 340, 150)))
            self.say(("tv", self.TV), ("cup", (280, 100 + moves, 340, 150 + moves)))
            self.assertEqual(self.panels.pictures, pictures, moves)
        # A smaller one that lies whole inside, clear of the line, is no affair of the larger one's.
        self.setUp()
        self.say(("tv", self.TV), ("cup", (340, 90, 400, 130)))
        self.say(("tv", self.TV), ("cup", (360, 90, 420, 130)))
        self.assertEqual(self.panels.pictures, 2)

    def test_boxes_that_go_along_together_get_no_new_picture_for_where_they_cross(self):
        self.say(("tv", self.TV), ("cup", (280, 100, 340, 150)))
        for by in (10, 20, 30, 40):
            self.say(("tv", tuple(side + by * (at % 2 == 0) for at, side in enumerate(self.TV))), ("cup", (280 + by, 100, 340 + by, 150)))
        self.assertEqual(self.panels.pictures, 2)

    def test_of_two_that_are_about_as_large_the_one_in_front_stays_there_until_it_is_clearly_larger(self):
        """A larger box lies behind a smaller one. The sizes of two that are about as large change places with every shake of the
        detector's, and with each change both lines would be drawn anew where they cross."""
        def order(*boxes):
            self.now += 33 * MS
            made, what = self.panels.boxes(self.shown(*boxes), [], self.now, True)
            self.panels.handed_on(what)
            return [next(thing.name for thing, picture in what[0].items() if picture.slot == one.slot) for one in made]
        cup, bowl = (100, 100, 200, 200), (150, 150, 248, 250)  # 10,000 and 9,800 pixels large.
        self.assertEqual(order(("cup", cup), ("bowl", bowl)), ["cup", "bowl"])
        for by in (-4, 3, -3, 4, 0):  # The cup's width: from 9,600 to 10,400.
            self.assertEqual(order(("cup", (100, 100, 200 + by, 200)), ("bowl", bowl)), ["cup", "bowl"], by)
        self.assertEqual(self.panels.pictures, 2)
        # More than a tenth smaller than it counted: now it is in front, and it stays there while it is not as much larger.
        for by, first in ((-10, "cup"), (-11, "bowl"), (-3, "bowl"), (-12, "bowl"), (-3, "bowl"), (0, "cup"), (-9, "cup")):
            self.assertEqual(order(("cup", (100, 100, 200 + by, 200)), ("bowl", bowl))[0], first, by)
        self.assertEqual([self.things[name].size for name in ("cup", "bowl")], [10000, 9800])

    def test_a_tiny_thing_has_its_box_as_large_as_it_is_drawn_and_keeps_its_picture(self):
        for left in (100.0, 101.25, 103.5):
            said = self.say(("cup", (left, 100.0, left + 6, 106.0)))["cup"]
            picture = self.panels.up[self.things["cup"]]
            self.assertEqual([round(said.rect[at + 2] - said.rect[at]) for at in (0, 1)], [picture.place[at + 2] - picture.place[at] for at in (0, 1)])
        self.assertEqual(self.panels.pictures, 1)

    def test_the_pictures_of_all_boxes_together_are_the_picture_of_the_large_panel(self):
        boxes = (PanelBox("tv", 0.9, self.TV), PanelBox("cup", 0.9, (280, 100, 340, 150)), PanelBox("chair", 0.9, (20, 300, 200, 500)))
        placed = box_neon.neon_layout(boxes, PANEL, (), (92, 87, 64))
        for shade, lights in ((box_neon.SHADES, (1.0, 1.0)), (0, (0.0, 1.0))):
            whole, pasted = box_neon.painted(placed, PANEL, (lights,) * 3), np.zeros((H, W, 4), dtype=np.uint8)
            self.assertGreater(len(placed), 2)
            for index in box_neon.back_to_front(placed):
                image, (x0, y0, x1, y1) = box_neon.painted_alone(placed, index, PANEL, shade)
                self.assertEqual(image.shape, (y1 - y0, x1 - x0, 4))
                spot, drawn = pasted[y0:y1, x0:x1], image[..., 3] > 0
                spot[drawn] = image[drawn]
                inner = tuple(pick(ends) for pick, ends in zip((min, min, max, max), zip(placed[index].rect, placed[index].plate)))
                self.assertEqual((x0, y0, x1, y1), (inner[0] - 1, inner[1] - 1, inner[2] + 1, inner[3] + 1))
                self.assertFalse(image[[0, -1]].any() or image[:, [0, -1]].any())  # A clear pixel around it.
            self.assertTrue(np.array_equal(pasted, whole))
        # As wide as the panel there is no room for it: then it is as wide as the panel, and no wider.
        placed = box_neon.neon_layout((PanelBox("tv", 0.9, (0, 40, 512, 400)),), PANEL, (), ())
        image, place = box_neon.painted_alone(placed, 0, PANEL, 0)
        self.assertEqual((image.shape[1], place[0], place[2], image.shape[0], place[3] - place[1]), (W, 0, W, image.shape[0], image.shape[0]))
        self.assertEqual(image.shape[0], placed[0].rect[3] - placed[0].plate[1] + 2)

    def test_nothing_is_said_between_results_while_nothing_changes_and_something_with_every_result(self):
        self.say(("cup", self.CUP))
        self.assertIsNone(self.say(("cup", self.CUP), fresh=False))
        self.assertIsNone(self.say(("cup", (100.3, 100, 180.3, 200)), fresh=False, light=(1.0, 0.99)))
        self.assertIsNotNone(self.say(("cup", (100.5, 100, 180.5, 200)), fresh=False))
        self.assertIsNotNone(self.say(("cup", (100.5, 100, 180.5, 200)), fresh=False, light=(1.0, 0.95)))
        self.assertIsNotNone(self.say(("cup", (100.5, 100, 180.5, 200)), light=(1.0, 0.95)))  # A result's own: it renews the deadline.
        self.assertEqual(self.say(fresh=False), {})  # And that all are gone is said at once.

    def test_a_box_whose_thing_rests_is_said_to_and_one_with_a_new_picture_is_put_there(self):
        self.assertEqual(self.say(("cup", self.CUP), rests=True)["cup"].how, BOX_ANOTHER)  # Its first.
        self.assertEqual(self.say(("cup", self.CUP), rests=True)["cup"].how, BOX_RESTS)
        self.assertEqual(self.say(("cup", self.CUP))["cup"].how, BOX_PLACED)
        box = self.say(("cup", self.CUP), rests=True, percent=60, after_ms=2100)["cup"]
        self.assertEqual((box.how, box.image is None), (BOX_PLACED, False))
        # Where it belongs is said all the same: whether it is right where it stands the bridge can tell.
        picture = self.panels.up[self.things["cup"]]
        there = (110.5, 90.5, 190.5, 190.5)
        self.assertEqual(self.say(("cup", there), rests=True)["cup"].rect, box_panels.drawn_out(there, picture)(picture.place))

    def test_each_box_keeps_its_slot_and_another_one_in_it_is_said_to_be_another(self):
        names = ["a", "b", "c", "d", "e"]
        rects = {name: (100 * at, 200, 100 * at + 60, 260) for at, name in enumerate(names)}
        said = self.say(*((name, rects[name]) for name in names))
        slots = {name: box.slot for name, box in said.items()}
        self.assertEqual((sorted(slots.values()), {box.how for box in said.values()}), (list(range(5)), {BOX_ANOTHER}))
        said = self.say(*((name, rects[name]) for name in "ebda"), ("f", rects["c"]))  # All five are in use: it takes the one that has just gone.
        self.assertEqual({name: box.slot for name, box in said.items()}, {"f": slots["c"], **{name: slots[name] for name in "abde"}})
        self.assertEqual({name: box.how for name, box in said.items()}, {"f": BOX_ANOTHER, **dict.fromkeys("abde", BOX_PLACED)})
        self.say(("b", rects["b"]))
        said = self.say(("b", rects["b"]), ("g", rects["a"]), ("h", rects["d"]))
        self.assertEqual((said["b"].slot, len({box.slot for box in said.values()})), (slots["b"], 3))

    def test_they_are_named_from_back_to_front_as_they_are_drawn(self):
        boxes = (("cup", (200, 200, 240, 240)), ("tv", (10, 10, 400, 400)), ("chair", (20, 300, 200, 500)))
        for some in (boxes, boxes[::-1]):
            self.setUp()
            made, _what = self.panels.boxes(self.shown(*some), [], self.now, True)
            areas = [(box.rect[2] - box.rect[0]) * (box.rect[3] - box.rect[1]) for box in made]
            self.assertEqual(areas, sorted(areas, reverse=True))

    def test_after_something_was_lost_every_box_has_a_picture_again_and_what_was_not_handed_on_is_not_remembered(self):
        self.say(("cup", self.CUP), ("tv", self.TV))
        self.assertEqual([box.image for box in self.say(("cup", self.CUP), ("tv", self.TV)).values()], [None, None])
        self.panels.forget()
        self.assertTrue(all(box.image is not None for box in self.say(("cup", self.CUP), ("tv", self.TV)).values()))
        for _ in range(2):  # Said and not handed on: said again.
            (_old, new), _what = self.panels.boxes(self.shown(("bowl", (10, 10, 60, 60)), ("tv", self.TV)), [], self.now, True)
            self.assertIsNotNone(new.image)

    def test_a_thing_adrift_stays_where_it_stands_with_its_picture_and_only_fades(self):
        before = self.say(("cup", self.CUP), ("tv", self.TV))
        said = self.say(("tv", self.TV), adrift=(("cup", (1.0, 0.6)),))
        self.assertEqual(said["cup"], before["cup"]._replace(image=None, how=BOX_STAYS, alpha=0.6, green=box_neon.greens(box_neon.SHADES, 0.6)))
        self.assertEqual(said["tv"].how, BOX_PLACED)
        # Found again elsewhere on the panel it is at rest. The head has turned: in the room it stands right where it stood, and
        # while nobody knows where the headset was it is left there, and does not go with the head.
        self.assertEqual(self.say(("tv", self.TV), ("cup", (130, 100, 210, 200)), rests=True)["cup"].how, BOX_RESTS)
        # It is named by its size, as all are: a cup before the table that is found again, and a table behind the cup.
        for waits, found in (("cup", "tv"), ("tv", "cup")):
            self.setUp()
            self.say(("cup", self.CUP), ("tv", self.TV))
            self.assertEqual(list(self.say((found, getattr(self, found.upper())), adrift=((waits, (1.0, 0.6)),))), ["tv", "cup"])
        # One that never had a picture cannot stay, and there is no room for a sixth.
        self.things["new"] = Thing("new", self.now)
        self.assertEqual(set(self.say(("tv", self.TV), adrift=(("new", (1.0, 1.0)), ("cup", (1.0, 0.6))))), {"tv", "cup"})
        others = [(str(at), (100 * at, 300, 100 * at + 60, 360)) for at in range(4)]
        self.assertEqual(set(self.say(("tv", self.TV), *others, adrift=(("cup", (1.0, 0.6)),))), {"tv", "0", "1", "2", "3"})
        self.assertEqual(set(self.say(("tv", self.TV), ("cup", self.CUP))), {"tv", "cup"})

    def test_a_new_thing_with_the_name_of_one_adrift_takes_its_box_over_and_there_are_never_two(self):
        cup, tv = self.say(("cup", self.CUP), ("tv", self.TV)).values()
        cup, tv = (cup, tv) if cup.slot == self.panels.up[self.things["cup"]].slot else (tv, cup)
        lost, self.things["cup"] = self.things["cup"], Thing("cup", self.now)  # After a turn nobody knows that it is the same one.
        elsewhere = (30, 300, 110, 400)
        made, what = self.panels.boxes(self.shown(("cup", elsewhere), ("tv", self.TV)), [(lost, (1.0, 0.7))], self.now, True)
        self.panels.handed_on(what)
        self.assertEqual({box.slot: (box.how, box.image) for box in made}, {cup.slot: (BOX_PLACED, None), tv.slot: (BOX_PLACED, None)})
        self.assertEqual(set(self.panels.up), {self.things["cup"], self.things["tv"]})
        # One of another name does not: it has a box of its own, and the one that waits stays.
        new = self.things["bowl"] = Thing("bowl", self.now)
        made, _what = self.panels.boxes(self.shown(("bowl", elsewhere), ("tv", self.TV)), [(self.things["cup"], (1.0, 0.7))], self.now, True)
        self.assertEqual({box.slot: (box.how, box.image is None) for box in made},
                         {cup.slot: (BOX_STAYS, True), tv.slot: (BOX_PLACED, True), _what[0][new].slot: (BOX_ANOTHER, False)})
        self.assertEqual(len(made), 3)
        # Not when it has a box already: then there are two of that name, and the other one waits.
        other = Thing("cup", self.now)
        other.size = self.things["tv"].size
        self.panels.up[other], self.panels.said[other] = self.panels.up[self.things["tv"]], self.panels.said[self.things["tv"]]
        made, _what = self.panels.boxes(self.shown(("cup", elsewhere)), [(other, (1.0, 0.7))], self.now, True)
        self.assertEqual([(box.slot, box.how) for box in made], [(tv.slot, BOX_STAYS), (cup.slot, BOX_PLACED)])

    def test_a_name_that_has_moved_beside_its_box_or_has_another_corner_is_drawn_anew(self):
        # Near the panel's right edge the name can go no further, and its box does.
        for before, after, pictures in ((430, 441, 1), (430, 443, 2), (420, 421, 1), (420, 425, 2)):
            self.setUp()
            self.say(("cup", (before, 100, before + 50, 200)))
            self.say(("cup", (after, 100, after + 50, 200)))
            self.assertEqual(self.panels.pictures, pictures, (before, after))

    def test_a_faint_cyan_box_has_as_much_less_green_as_it_is_drawn_with(self):
        for shade in (0, box_neon.SHADES):
            for alpha in (1.0, 0.6, 0.4, 0.2):
                line = box_neon.mixed(shade).light.line
                self.assertAlmostEqual(box_neon.greens(shade, alpha) * line[1], float(box_neon.bluer(line, round(255 * alpha))[1]), places=6)
        self.assertEqual(box_neon.greens(box_neon.SHADES, 1.0), 1.0)
        self.assertLess(box_neon.greens(box_neon.SHADES, 0.4), 0.75)

    def test_what_cannot_be_said_is_refused_before_it_is_sent(self):
        now = time.monotonic_ns()
        good = box(0, (0, 0, 10, 10), 1)
        self.assertEqual(len(observed_boxes_packet(1, now, now + LIFE, [good], PANEL)), 12 + 28 + 40 + 400)
        for boxes, error in (([], "slots"), ([good, good], "slots"), ([good._replace(slot=5)], "slots"), ([good._replace(slot=True)], "slots"),
                             ([good._replace(rect=(0, 0, 0.5, 10))], "place"), ([good._replace(rect=(0, 0, float("nan"), 10))], "place"),
                             ([good._replace(rect=(-W - 1, 0, 10, 10))], "place"), ([good._replace(rect=(0, 0, 10, 2 * H + 1))], "place"),
                             ([good._replace(alpha=0.0)], "place"), ([good._replace(alpha=1.1)], "place"), ([good._replace(green=0.0)], "place"),
                             ([good._replace(how=BOX_RESTS)], "place"), ([good._replace(how=BOX_STAYS)], "place"), ([good._replace(how=4)], "place"),
                             ([good._replace(how=True)], "place"), ([good._replace(how=BOX_ANOTHER, image=None)], "place"), ([good._replace(image=np.zeros((10, 10, 3), np.uint8))], "picture"),
                             ([good._replace(image=np.zeros((10, W + 1, 4), np.uint8))], "picture"),
                             ([good._replace(image=np.zeros((10, 10, 4), np.float32))], "picture")):
            with self.subTest(boxes=boxes), self.assertRaisesRegex(ValueError, f"observed_boxes_{error}"):
                observed_boxes_packet(1, now, now + LIFE, boxes, PANEL)
        with self.assertRaisesRegex(ValueError, "invalid_frame_expiry"):
            observed_boxes_packet(1, now, now + 2 * 10 ** 9, [good], PANEL)


@unittest.skipUnless(NUMPY, "Needs NumPy")
class SubmitBoxesTests(unittest.TestCase):
    """The client's side: a frame of boxes that waits to be written is never replaced."""

    def setUp(self):
        self.client, self.told = ObservedFrameClient(layout=PANEL), []
        self.client.listener = lambda event, **fields: self.told.append((event, fields.get("frame_id"), fields.get("reason")))
        running = mock.patch.object(ObservedFrameClient, "_running", return_value=True)
        running.start()
        self.addCleanup(running.stop)

    def submit(self, number, *marks, ago_ns=0):
        """A frame of boxes observed so long ago: one with a picture, or one for each of ``marks`` (None: without)."""
        observed = time.monotonic_ns() - ago_ns
        boxes = [box(slot, (0, 0, 10, 10), mark) for slot, mark in enumerate(marks or (number,))]
        return self.client.submit_boxes(number, observed, observed + LIFE, boxes, token="cup")

    def test_a_frame_of_boxes_waits_its_turn_and_a_whole_picture_takes_anothers_place(self):
        self.assertIs(self.submit(1), True)
        self.assertIsNone(self.submit(2))
        waits = self.client._pending_observed
        self.assertEqual((waits[1], waits[4], self.told, self.client.frames_submitted, self.client.frames_replaced), (1, "cup", [], 1, 0))
        now = time.monotonic_ns()
        self.assertEqual(waits[0][:12 + 28 + 40], observed_boxes_packet(1, waits[2], waits[3], [box(0, (0, 0, 10, 10), 1)], PANEL)[:80])
        self.assertIs(self.client.submit_observed(3, now, now + LIFE, W, H, bytes(W * H * 4)), True)
        self.assertEqual(self.told, [("frame_not_sent", 1, "replaced_before_send")])
        self.client._pending_observed = None  # Written.
        self.assertIs(self.submit(4), True)

    def test_after_one_that_expired_here_the_next_has_a_picture_for_every_box(self):
        """The bridge never hears of it. Without the pictures that it had, the next would show older ones at the new places; and
        between the writer's taking it and the word of the loss there is a moment in which the presenter's thread could hand one
        over. (Here the listener does so, in just that moment.)"""
        from tests.test_observed_frame_client import wait_for
        answers, written = [], []

        def told(event, **fields):
            self.told.append((event, fields.get("frame_id"), fields.get("reason")))
            if event == "frame_not_sent":
                answers.extend(self.submit(number, *marks) for number, *marks in ((2, None, None), (3, 5, None), (4, 5, 6)))
        self.client.listener, self.client.process = told, mock.Mock()
        self.assertIs(self.submit(1, 1, 2, ago_ns=2 * LIFE), True)
        with mock.patch.object(self.client, "_send", side_effect=written.append):
            writer = threading.Thread(target=self.client._write)
            writer.start()
            try:
                self.assertTrue(wait_for(lambda: ("frame_sent", 4, None) in self.told))
                self.assertIs(self.submit(5, None, None), True)  # And from then on as ever.
            finally:
                with self.client.condition:
                    self.client.stopping.set()
                    self.client.condition.notify()
                writer.join(5)
        self.assertEqual((answers, self.told[0], self.client.frames_expired_before_send), ([None, None, True], ("frame_not_sent", 1, "expired_before_send"), 1))
        self.assertEqual((self.client.error, writer.is_alive()), (None, False))

    def test_after_the_end_or_when_it_does_not_run_nothing_is_taken(self):
        self.client.final = True
        self.assertIs(self.submit(1), False)
        self.client.final = False
        self.client._running.return_value = False
        self.assertIs(self.submit(1), False)
        self.assertEqual(self.client.frames_submitted, 0)
        now = time.monotonic_ns()
        with self.assertRaisesRegex(ValueError, "observed_boxes_need_a_layout_of_boxes"):
            ObservedFrameClient().submit_boxes(1, now, now + LIFE, [box(0, (0, 0, 10, 10), 1)])

    def test_the_ready_line_says_whether_each_box_has_a_panel_of_its_own(self):
        ready = {"event": "ready", "observed_frames_supported": True, "frame_expiry_supported": True, "layout_id": PANEL.layout_id, "fixed_hud": True,
                 "pictures": "copied", "pictures_in_turn": True, "pictures_in_room": True}
        for said, by_box in (({}, False), ({"pictures_by_box": True}, True), ({"pictures_by_box": "yes"}, False)):
            client = ObservedFrameClient(layout=PANEL, validation_only=False)
            client._line({**ready, **said})
            self.assertEqual((client.in_room, client.by_box), (True, by_box))


if __name__ == "__main__":
    unittest.main()
