"""How the app's boxes come, go and move between results, and how solid they are (work-order items L36 and L39): the
rules, on scripted sightings.

Times are written here and nothing sleeps. Cloud checks only: how it looks in the headset is the wearer's to say.
"""
import importlib.util
import math
import random
import unittest

from sightcircuit.hud import box_glide
from sightcircuit.hud.box_glide import AHEAD_FOR, HOLD_NS, SEEN_PX, TWINS, Glide, PictureShift, overlap
from sightcircuit.hud.contract import BOX_PANEL_CONFIG as CONFIG
from sightcircuit.hud.contract import PanelBox, panel_box_valid

NUMPY_CV2 = bool(importlib.util.find_spec("numpy") and importlib.util.find_spec("cv2"))
MS = 1_000_000
EIGHTH = 125 * MS  # From one result to the next at 8 a second.
LATE = 100 * MS  # From a picture to its result.
START = 5_000 * 1000 * MS
CUP, TV = (100, 100, 180, 200), (300, 60, 460, 160)


def moved(rect, right, down=0):
    return tuple(side + (right, down)[index % 2] for index, side in enumerate(rect))


class Run:
    """A ``Glide`` told one result after another, an eighth of a second apart unless said otherwise."""

    def __init__(self, threshold=0.5, fade=None):
        self.glide, self.taken = Glide(CONFIG, threshold, fade), START - EIGHTH

    def see(self, *boxes, shift=None, after=EIGHTH):
        """One result: ``(name, score, rectangle)`` each; returns the names shown once it has been told."""
        self.taken += after
        self.told = self.taken + LATE
        return self.glide.result([PanelBox(*box) for box in boxes], self.taken, self.told, shift)

    def know(self, *boxes):
        """The two results it takes to bring up what is recognized well; the names then shown."""
        self.see(*boxes)
        return self.see(*boxes)

    def rects(self, after=0):
        """Where every box is drawn so long after the last result was told, by name, exactly."""
        now = self.told + after
        by, still = self.glide.carried(now), self.glide.unsettled(now, box_glide.SETTLES_ONE)
        return {thing.name: [side + by[index % 2] + thing.left[index] * still for index, side in enumerate(thing.rect)]
                for thing in self.glide.things if thing.up_ns is not None}

    def names(self, after=0):
        return [box.label for box in self.glide.standing(self.told + after).boxes]

    def light(self, after=0):
        """The first box's light so long after the last result was told: how solid it is, and how much of it is there."""
        return self.glide.standing(self.told + after).lights[0]


class ComingAndGoingTests(unittest.TestCase):
    def looks(self, score, threshold=0.5, after=EIGHTH):
        """How many results it takes to bring up a thing found with ``score`` in each; None if forty do not."""
        run = Run(threshold)
        return next((look for look in range(1, 41) if run.see(("cup", score, CUP), after=after)), None)

    def test_a_thing_is_shown_at_its_second_look_when_the_detector_is_sure_and_after_more_when_it_is_not(self):
        for score, looks in ((1.0, 2), (0.7, 2), (0.65, 2), (0.6, 3), (0.55, 5), (0.5, None), (0.4, None)):
            self.assertEqual(self.looks(score), looks, score)
        self.assertEqual([self.looks(score, 0.6) for score in (0.8, 0.7, 0.6)], [2, 3, None])  # A stricter run: 0.1 more,
        self.assertEqual([self.looks(1.0, threshold) for threshold in (0.0, 0.9, 1.0)], [2, 2, 2])  # but never never.
        # A slower detector's things take as many looks, not more; and none comes up at the first.
        for after in (200, 333, 400):
            self.assertEqual([self.looks(score, after=after * MS) for score in (0.9, 0.65, 0.6, 0.55, 0.5)],
                             [2, 2, 3, 5, None], after)
        self.assertEqual(self.looks(0.9, after=0), 2)

    def test_a_sighting_under_the_threshold_brings_nothing_up_and_renames_nothing_at_any_pace(self):
        for threshold in (0.3, 0.5, 0.9, 1.0):
            for paces in ((125,), (100,), (75, 175), (20,), (0,)):
                run = Run(threshold)
                for look in range(60):
                    self.assertEqual(run.see(("cup", threshold - 0.001, CUP), after=paces[look % len(paces)] * MS), ())
        run = Run()
        run.know(("cup", 0.9, CUP))
        shown = [run.see(("cat", 0.499, CUP), after=50 * MS) for _ in range(40)]
        self.assertEqual((shown[0], set(shown)), (("cup",), {("cup",), ()}))  # It holds no other name's box either.

    def test_a_name_found_once_now_and_then_is_never_shown_however_sure_the_detector_was(self):
        for score, every in ((0.7, 7), (0.99, 7), (0.99, 3)):
            run = Run()
            run.know(("cup", 0.9, CUP))
            for look in range(60):
                shown = run.see(("cup", 0.9, CUP), *([("cat", score, (350, 350, 450, 450))] if look % every == 1 else []))
                self.assertEqual(shown, ("cup",))

    def test_a_name_found_once_where_something_else_is_found_is_never_shown_either(self):
        cup, cat, weak, none = ("cup", 0.9, CUP), ("cat", 0.9, CUP), ("cup", 0.38, CUP), None
        for looks in ((cat, cup, cup, cup), (cup, cup, none, none, none, cat, cup, cup), (cup, cup, weak, weak, weak, weak, cat, weak, weak),
                      (cup, cup, weak, weak, weak, weak, weak, cat, none, none, none), (cat, none, cup, cup), (cup, cat, none, cup, cup)):
            run = Run()
            shown = {name for look in looks for name in run.see(*([look] if look else []))}
            self.assertEqual(shown, {"cup"}, looks)

    def test_every_name_shown_was_found_twice_in_a_short_time_the_last_time_at_the_threshold_or_above(self):
        generator, names, came = random.Random(119), ("cup", "cat", "tv"), 0
        for threshold in (0.4, 0.5, 0.7) * 20:
            run, up, now, seen = Run(threshold), (), 0, {name: [] for name in names}
            for look in range(120):
                name = generator.choices(names, (6, 3, 1))[0] if generator.random() < 0.8 else None
                score, after = generator.uniform(threshold - 0.25, 1.0), generator.choice((60, 125, 125, 180, 300))
                was, up = up, run.see(*([(name, score, CUP)] if name else []), after=after * MS)
                now += min(after, 125)  # Milliseconds in which belief fades: at most an eighth of a second a result.
                if name:
                    seen[name].append(now)
                self.assertLessEqual(len(up), 1)
                for new in set(up) - set(was):
                    came += 1
                    self.assertEqual((new, score >= threshold), (name, True))
                    self.assertGreaterEqual(sum(now - at < 600 for at in seen[new]), 2)
        self.assertGreater(came, 200)

    def test_what_is_shown_is_kept_by_weaker_sightings_and_through_a_few_misses_but_not_for_long(self):
        run = Run()
        run.know(("cup", 0.9, CUP))
        for _ in range(40):  # A score that would never have brought it up.
            self.assertEqual(run.see(("cup", 0.45, CUP)), ("cup",))
        for _ in range(4):
            run.see(("cup", 0.9, CUP))
        # Known well, it stays through three misses at 8 a second; the fourth ends it.
        self.assertEqual([bool(run.see()) for _ in range(5)], [True, True, True, False, False])

    def test_nothing_is_shown_longer_after_it_was_seen_than_the_hold(self):
        for every in (50 * MS, 125 * MS, 200 * MS, 450 * MS, 700 * MS):
            run = Run()
            for _ in range(6):
                run.see(("cup", 0.99, CUP), after=every)
            seen = run.taken
            for _ in range(30):
                if run.see(after=every):
                    self.assertLessEqual(run.taken - seen, HOLD_NS)
                    self.assertEqual(run.glide.standing(run.told).seen_ns, seen)  # What the deadline is counted from.
            self.assertEqual(run.glide.things, [])

    def test_what_is_shown_is_as_old_as_the_box_whose_thing_was_seen_longest_ago(self):
        run = Run()  # The presenter's deadline is counted from it: no box may stand on another's second.
        run.know(("cup", 0.9, CUP), ("tv", 0.9, TV))
        seen = run.taken
        for _ in range(2):
            run.see(("cup", 0.9, CUP))
            self.assertEqual((run.names(), run.glide.standing(run.told).seen_ns), (["cup", "tv"], seen))
        for _ in range(3):
            run.see(("cup", 0.9, CUP))
        self.assertEqual((run.names(), run.glide.standing(run.told).seen_ns), (["cup"], run.taken))

    def test_one_thing_has_one_box_and_one_name_whatever_it_is_called_in_a_single_result(self):
        run = Run()
        run.know(("sofa", 0.8, TV))
        for look in range(40):  # Mostly a sofa, now and then a chair, in the same place.
            name = "chair" if look % 5 == 4 else "sofa"
            self.assertEqual(run.see((name, 0.8, moved(TV, look % 3))), ("sofa",))
            self.assertEqual(len(run.glide.standing(run.told).boxes), 1)
        run.see(("sofa", 0.8, TV))
        names = [run.see(("chair", 0.8, TV)) for _ in range(6)]  # Now a chair for good: renamed once, and soon.
        self.assertEqual(names, [("sofa",)] * names.count(("sofa",)) + [("chair",)] * names.count(("chair",)))
        self.assertTrue(1 <= names.count(("sofa",)) <= 3, names)
        for every in (EIGHTH, 200 * MS):  # Called one and the other by turns it gets one of the names, and keeps it.
            run = Run()
            shown = [run.see((name, 0.9, TV), after=every) for name in ("sofa", "chair") * 20]
            self.assertEqual((set(shown[:4]), set(shown[4:])), ({()}, {("sofa",)}))

    def test_two_things_of_one_name_and_things_that_overlap_a_little_stay_apart(self):
        run, other, table = Run(), moved(CUP, 95), (60, 150, 400, 420)
        run.see(("cup", 0.9, CUP), ("cup", 0.8, other), ("dining table", 0.9, table))
        for look in range(20):
            run.see(("cup", 0.9, moved(CUP, look % 2)), ("cup", 0.8, moved(other, -(look % 2))), ("dining table", 0.9, table))
            boxes = run.glide.standing(run.told).boxes
            self.assertEqual(sorted(box.label for box in boxes), ["cup", "cup", "dining table"])
        lefts = sorted(box.box_xyxy[0] for box in boxes if box.label == "cup")
        self.assertTrue(98 <= lefts[0] <= 103 and 190 <= lefts[1] <= 197, lefts)

    def test_of_two_boxes_over_one_another_and_of_more_things_than_fit_those_that_are_up_stay(self):
        run = Run()
        for _ in range(3):
            run.see(("sofa", 0.6, TV))
        for _ in range(10):  # The same place under two names in one result: the sofa was there first.
            self.assertEqual(run.see(("sofa", 0.6, TV), ("chair", 0.95, moved(TV, 6))), ("sofa",))
        places = [(10 + 100 * index, 300, 90 + 100 * index, 400) for index in range(5)]
        run, first = Run(), [(f"thing{index}", 0.6, rect) for index, rect in enumerate(places)]
        for _ in range(3):
            run.see(*first)
        for _ in range(10):  # A sixth, better recognized, waits for a place.
            run.see(*first, ("cat", 0.99, (200, 60, 300, 160)))
            self.assertEqual(run.names(), [f"thing{index}" for index in range(CONFIG.max_boxes)])
        for _ in range(6):
            run.see(*first[1:], ("cat", 0.99, (200, 60, 300, 160)))
        self.assertEqual(run.names(), ["thing1", "thing2", "thing3", "thing4", "cat"])

    FIVE = [(f"thing{index}", 0.9, (10 + 100 * index, 300, 90 + 100 * index, 400)) for index in range(5)]
    SIXTH = ("cat", 0.99, (200, 60, 300, 160))

    def test_what_is_found_only_weakly_gives_way_to_what_is_found_well_and_then_nothing_changes_places(self):
        for score in (0.36, 0.49):
            run = Run()
            run.know(*self.FIVE)
            weak = [(name, score, rect) for name, _score, rect in self.FIVE]
            shown = [run.see(*weak, self.SIXTH) for _ in range(40)]  # They would all stay up, had there been room.
            self.assertTrue(all(len(names) == CONFIG.max_boxes for names in shown), shown)
            first = next(look for look, names in enumerate(shown) if "cat" in names)
            self.assertLess(first * EIGHTH, 1200 * MS)
            self.assertEqual(set(shown[first:]), {shown[first]})
            for _ in range(20):  # And found well again, what gave way waits: it does not take its box back.
                self.assertEqual(run.see(*self.FIVE, self.SIXTH), shown[first])
            for right in (6, 36):  # The same for two names in one place, the second nearly there or with six tenths in common.
                run = Run()
                run.know(("sofa", 0.9, TV))
                shown = [run.see(("sofa", score, TV), ("bed", 0.99, moved(TV, right))) for _ in range(40)]
                self.assertEqual((shown[0], set(shown), shown[-1]), (("sofa",), {("bed",), ("sofa",)}, ("bed",)))
                self.assertEqual(sum(a != b for a, b in zip(shown, shown[1:])), 1)

    def test_with_more_things_than_boxes_a_miss_now_and_then_costs_none_its_box(self):
        generator, run = random.Random(6), Run()
        run.know(*self.FIVE)
        for _ in range(480):  # A minute; each is missed in one result of ten, and then sometimes in the next too.
            run.see(*(thing for thing in (*self.FIVE, self.SIXTH) if generator.random() < 0.9))
            self.assertEqual(run.names(), [name for name, _score, _rect in self.FIVE])

    def test_of_things_found_now_over_and_now_under_the_threshold_the_boxes_seldom_change_hands(self):
        generator, run, shown = random.Random(8), Run(), []
        for _ in range(480):  # Six, five boxes, a minute; at each result two in five are under it.
            shown.append(run.see(*((name, min(0.99, max(0.3, generator.gauss(0.52, 0.1))), rect)
                                   for name, _score, rect in (*self.FIVE, self.SIXTH))))
        self.assertLessEqual(sum(set(a) != set(b) for a, b in zip(shown[10:], shown[11:])), 3)
        self.assertEqual({len(names) for names in shown[10:]}, {CONFIG.max_boxes})

    def test_two_names_for_one_thing_do_not_come_and_go_with_what_the_detector_shakes(self):
        generator, run, counts = random.Random(7), Run(), []
        for _ in range(480):  # They overlap by about seven tenths, a little more or less in every result.
            tv, laptop = (tuple(side + generator.randint(-6, 6) for side in rect) for rect in (TV, moved(TV, 28)))
            run.see(("tv", generator.uniform(0.6, 0.9), tv), ("laptop", generator.uniform(0.6, 0.9), laptop))
            counts += [len(run.names(after * MS)) for after in (0, 40, 80)]
        self.assertLessEqual(sum(a != b for a, b in zip(counts, counts[1:])), 2)
        self.assertEqual(set(counts[-300:]), {1})

    def test_two_things_that_each_have_a_box_keep_it_while_one_stands_half_before_the_other(self):
        generator, run = random.Random(9), Run()
        run.know(("cat", 0.9, TV), ("dog", 0.9, moved(TV, 120)))
        for right in (90, 70, 50, *[40] * 200):  # In the end they overlap by six tenths, a little more or less.
            cat, dog = (tuple(side + generator.randint(-5, 5) for side in rect) for rect in (TV, moved(TV, right)))
            run.see(("cat", 0.9, cat), ("dog", 0.9, dog))
            self.assertEqual([run.names(after * MS) for after in (0, 40, 80)], [["cat", "dog"]] * 3)

    def test_after_a_clearing_nothing_is_known(self):
        run = Run()
        self.assertEqual(run.know(("cup", 0.9, CUP), ("tv", 0.9, TV)), ("cup", "tv"))
        run.glide.clear()
        self.assertEqual((run.glide.standing(run.told).boxes, run.glide.things), ((), []))
        self.assertEqual(run.see(("tv", 0.9, TV), shift=(300, 0)), ())  # Its earlier sightings count no more.


class LightTests(unittest.TestCase):
    """How solid a box is (work-order item L39), with the scores of ``FADE`` for the faintest and the solid one."""
    FADE, SETTLED = (0.45, 0.85), 124 * MS

    def settled(self, *looks, fade=FADE):
        """The light after these scores of a cup, a look each, just before the next result would come."""
        run = Run(fade=fade)
        for score in looks:
            run.see(("cup", score, CUP))
        return run.light(self.SETTLED)

    def test_a_box_is_as_solid_as_its_score_is_high_and_solid_before_the_score_is_one(self):
        for score, solid in ((0.55, 0.25), (0.65, 0.5), (0.75, 0.75), (0.85, 1.0), (0.95, 1.0), (1.0, 1.0)):
            is_solid, there = self.settled(*[score] * 30)
            self.assertAlmostEqual(is_solid, solid, places=6, msg=score)
            self.assertAlmostEqual(there, 1.0, delta=1e-6)
        # A box that is kept by weaker sightings than bring one up is as faint as one gets, and still there.
        self.assertAlmostEqual(self.settled(*[0.9] * 5, *[0.44] * 60)[0], 0.0, places=6)

    def test_without_these_scores_every_box_is_solid_whatever_happens(self):
        run = Run()
        for score in (0.9, 0.9, 0.5, 0.35, 0.95):
            run.see(("cup", score, CUP))
            for after in (0, 50 * MS, 300 * MS):
                self.assertEqual(self.lights_of(run, after), {(1.0, 1.0)} if run.names() else set())
        run.see()
        self.assertEqual(run.light(), (1.0, 1.0))

    @staticmethod
    def lights_of(run, after):
        return set(run.glide.standing(run.told + after).lights)

    def test_a_score_that_shakes_makes_no_flicker(self):
        rng, run, drawn = random.Random(5), Run(fade=self.FADE), []
        for look in range(200):
            run.see(("cup", 0.7 + rng.uniform(-0.12, 0.12), CUP))
            if look > 20:
                drawn += [run.light(after * MS)[0] for after in range(0, 125, 25)]
        self.assertLess(max(drawn) - min(drawn), 0.45)  # The score itself goes over 0.6 of the range,
        self.assertLess(max(abs(b - a) for a, b in zip(drawn, drawn[1:])), 0.05)  # and no step of it is to be seen.
        self.assertAlmostEqual(sum(drawn) / len(drawn), (0.7 - 0.45) / 0.4, delta=0.03)

    def test_a_new_box_comes_on_and_one_that_is_lost_fades_before_it_goes_but_not_for_one_missed_look(self):
        run = Run(fade=self.FADE)
        run.know(("cup", 0.9, CUP))
        self.assertEqual(run.light(), (1.0, box_glide.COMES_ON))
        self.assertGreater(run.light(200 * MS)[1], 0.9)
        run.see(("cup", 0.9, CUP))
        run.see()
        self.assertGreater(run.light(self.SETTLED)[1], 0.95)
        there = []
        while run.see() and run.names():
            there.append(run.light(self.SETTLED)[1])
        self.assertEqual(len(there), 2)
        self.assertTrue(0.85 > there[0] > there[1] + 0.2 > 0.4, there)
        # Found again it comes back.
        run.see(("cup", 0.9, CUP))
        run.see(("cup", 0.9, CUP))
        self.assertGreater(run.light(300 * MS)[1], 0.95)

    def test_a_box_that_waited_for_its_place_comes_on_like_any_other(self):
        six = [(f"thing{index}", 0.95, moved((10, 300, 90, 480), 100 * index)) for index in range(5)] + [("cup", 0.95, CUP)]
        run = Run(fade=self.FADE)
        for _ in range(10):  # All six are known, and there are five boxes.
            run.see(*six)
        self.assertNotIn("cup", run.names())
        while "cup" not in run.names():
            run.see(*six[1:])
        shown = run.glide.standing(run.told)
        lights = dict(zip((box.label for box in shown.boxes), shown.lights))
        self.assertAlmostEqual(lights.pop("cup")[1], box_glide.COMES_ON)
        self.assertGreater(min(there for _solid, there in lights.values()), 0.999)  # The others stay as they were.
        self.assertGreater(min(there for _solid, there in run.glide.standing(run.told + 300 * MS).lights), 0.95)

    def test_what_is_shown_can_always_be_seen(self):
        rng = random.Random(8)
        for trial in range(30):
            run = Run(fade=self.FADE)
            for _ in range(60):
                boxes = [(name, rng.uniform(0.3, 1), moved(rect, rng.randrange(20))) for name, rect in (("cup", CUP), ("tv", TV))
                         if rng.random() < 0.6]
                run.see(*boxes, after=rng.choice((50, 125, 200, 400)) * MS)
                for after in (0, 40 * MS, 500 * MS):
                    for solid, there in self.lights_of(run, after):
                        self.assertTrue(0 <= solid <= 1 and box_glide.GOES_AT <= there <= 1, (trial, solid, there))

    def test_a_look_that_calls_it_something_else_speaks_against_the_name(self):
        run = Run(fade=self.FADE)
        run.know(("cup", 0.9, CUP))
        for _ in range(20):
            run.see(("cup", 0.9, CUP))
            run.see(("cup", 0.9, CUP))
            run.see(("bowl", 0.9, CUP))
        self.assertEqual(run.names(), ["cup"])
        self.assertLess(run.light(self.SETTLED)[0], 0.6)
        self.assertEqual(self.settled(*[0.9] * 60)[0], 1.0)

    def test_a_picture_is_drawn_again_when_the_light_has_changed_enough_to_see(self):
        run = Run(fade=self.FADE)
        run.know(("cup", 0.9, CUP))
        self.assertIsNotNone(run.glide.picture(run.told))
        self.assertIsNone(run.glide.picture(run.told + 1 * MS))
        drawn = [run.glide.picture(run.told + after * MS) is not None for after in range(33, 1000, 33)]
        self.assertTrue(all(drawn[:5]), drawn)  # It comes on,
        self.assertFalse(any(drawn[12:]), drawn)  # and then nothing changes any more.

    def test_only_two_scores_in_order_are_taken(self):
        for fade in ((0.45, 0.85), [0, 1], (0.5, 0.95)):
            self.assertTrue(box_glide.fade_valid(fade), fade)
        for fade in (None, 0.5, (0.5,), (0.5, 0.5), (0.9, 0.5), (-0.1, 0.5), (0.5, 1.1), (0.1, 0.5, 0.9), (True, 0.5),
                     ("0.4", "0.9"), (float("nan"), 0.5), (0.5, float("nan"))):
            self.assertFalse(box_glide.fade_valid(fade), fade)


class MovingTests(unittest.TestCase):
    def test_a_box_that_only_shakes_in_the_detectors_eyes_hardly_moves(self):
        generator, run, drawn = random.Random(36), Run(), []
        run.see(("tv", 0.9, TV))
        for _ in range(200):
            run.see(("tv", 0.9, tuple(side + generator.choice((-4, -2, 0, 2, 4)) for side in TV)))
            drawn.append(run.rects(100 * MS)["tv"])
        steps = [max(abs(b - a) for a, b in zip(before, after)) for before, after in zip(drawn[20:], drawn[21:])]
        self.assertLess(sorted(steps)[len(steps) // 2], 2)  # Sides found up to 8 pixels apart, one result to the next.
        self.assertLess(max(steps), 4)
        for side, true in zip(zip(*drawn[20:]), TV):
            self.assertAlmostEqual(sum(side) / len(side), true, delta=1)  # And it stands where the thing is.

    def test_a_box_whose_thing_has_moved_away_by_itself_follows_within_two_results(self):
        run = Run()
        for _ in range(8):
            run.see(("cup", 0.9, CUP))
        for look in range(1, 3):
            run.see(("cup", 0.9, moved(CUP, 60, 30)))
        for side, there in zip(run.rects(EIGHTH)["cup"], moved(CUP, 60, 30)):
            self.assertAlmostEqual(side, there, delta=6)

    def test_nothing_jumps_when_a_result_comes_and_what_it_changed_is_glided_to(self):
        run = Run()
        for _ in range(8):
            run.see(("cup", 0.9, CUP))
        before = run.rects(EIGHTH)["cup"]
        run.see(("cup", 0.9, moved(CUP, 40)))
        path = [run.rects(after * MS)["cup"][0] for after in range(0, 301, 10)]
        self.assertAlmostEqual(path[0], before[0], places=6)
        self.assertTrue(all(0 <= b - a < 6 for a, b in zip(path, path[1:])), path)  # Steadily, never back,
        self.assertGreater(path[-1] - path[0], 25)
        self.assertLess(path[-1] - path[-10], 2)  # and at rest long before the presenter stops looking.

    def test_a_turn_of_the_head_carries_every_box_those_the_detector_missed_too(self):
        run = Run()
        for _ in range(6):
            run.see(("cup", 0.9, CUP), ("tv", 0.9, TV))
        for turn in (1, 2):  # The picture moves 40 pixels to the left with each result; the TV is not found.
            run.see(("cup", 0.9, moved(CUP, -40 * turn)), shift=(-40, 0))
        self.assertAlmostEqual(run.glide.things[0].rect[0], CUP[0] - 80, delta=0.01)
        for after in (0, 20, 60, 125):  # Together, at every moment.
            rects = run.rects(after * MS)
            self.assertAlmostEqual(rects["tv"][0] - rects["cup"][0], TV[0] - CUP[0], delta=0.01)

    def test_boxes_go_on_with_a_steady_turn_for_a_while_and_not_with_a_sway(self):
        run = Run()
        for turn in range(12):
            run.see(("cup", 0.9, moved(CUP, 20 * turn)), shift=(20, 0) if turn else None)
        places = [run.rects(after * MS)["cup"][0] for after in range(0, 1000, 5)]
        self.assertTrue(all(b >= a - 1e-9 for a, b in zip(places, places[1:])))
        there = CUP[0] + 20 * 11 + 20 * box_glide.AHEAD * AHEAD_FOR / EIGHTH
        self.assertAlmostEqual(places[-1], there, delta=0.5)  # And then it waits, half a result ahead.
        for turn in range(1, 6):  # A sway of 2 pixels a result.
            run.see(("cup", 0.9, moved(CUP, 220 + 2 * turn)), shift=(2, 0))
        self.assertEqual(run.glide.speed, (0.0, 0.0))

    def test_a_movement_of_the_picture_that_the_boxes_contradict_is_not_believed(self):
        run = Run()
        for _ in range(6):
            run.see(("cup", 0.9, CUP), ("tv", 0.9, TV))
        run.see(("cup", 0.9, CUP), ("tv", 0.9, TV), shift=(150, -140))
        self.assertEqual((run.glide.speed, run.names()), ((0.0, 0.0), ["cup", "tv"]))
        for side, there in zip(run.rects(EIGHTH)["tv"], TV):
            self.assertAlmostEqual(side, there, delta=0.01)
        run.see(("cup", 0.9, moved(CUP, 90)), shift=(90, 0))  # One found box is enough to bear a true one out.
        self.assertAlmostEqual(run.glide.things[1].rect[0], TV[0] + 90, delta=0.01)
        run.see(shift=(-90, 0))  # With nothing found nothing speaks against it.
        self.assertAlmostEqual(run.glide.things[1].rect[0], TV[0], delta=0.01)

    def test_a_thing_that_goes_on_beyond_the_panels_edge_keeps_its_side_there(self):
        run = Run()
        for turn in range(10):  # It moves out to the left, 25 pixels a result; what is found is cut at the edge.
            x0, x1 = 100 - 25 * turn, 260 - 25 * turn
            run.see(("tv", 0.9, (max(0, x0), 100, x1, 200)), shift=(-25, 0) if turn else None)
            if x0 < -20:  # It is shown for as long as the detector sees a piece of it.
                (box,) = run.glide.standing(run.told).boxes
                self.assertEqual(box.box_xyxy[0], 0)
                self.assertAlmostEqual(run.glide.things[0].rect[2], x1, delta=1)

    def test_a_box_that_has_left_the_panel_is_not_drawn_and_comes_back_with_the_head(self):
        run = Run()
        for _ in range(6):
            run.see(("cup", 0.9, CUP))
        cut, still = (0, 100, 30, 200), (0, 0)  # 30 pixels of its 80 are left, then nothing, then the 30 again.
        for shift, found, shown in (((-150, 0), [cut], None), (still, [cut], True), ((-60, 0), [], None), (still, [], False),
                                    ((60, 0), [cut], None), (still, [cut], True)):
            run.see(*(("cup", 0.9, rect) for rect in found), shift=shift)
            if shown is not None:
                self.assertEqual(run.names(EIGHTH - 1), ["cup"] if shown else [])
        small = (200, 5, 207, 9)  # Smaller than the smallest box is drawn, and all of it is there.
        run = Run()
        run.know(("bird", 0.9, small))
        self.assertEqual(run.glide.standing(run.told).boxes[0].box_xyxy, small)

    def test_a_picture_is_drawn_again_only_when_something_in_it_has_moved_enough_to_see(self):
        run = Run()
        for _ in range(10):
            run.see(("cup", 0.9, CUP))
        self.assertIsNotNone(run.glide.picture(run.told))  # Every result is drawn: it renews the picture's deadline.
        self.assertTrue(all(run.glide.picture(run.told + after * MS) is None for after in range(1, 400, 7)))
        run.see(("cup", 0.9, moved(CUP, 40)))
        last, drawn = run.glide.picture(run.told).boxes[0].box_xyxy, 0
        for after in range(1, 400):
            shown = run.glide.picture(run.told + after * MS)
            if shown is not None:
                rect = shown.boxes[0].box_xyxy
                self.assertGreater(max(abs(a - b) for a, b in zip(rect, last)), SEEN_PX)
                last, drawn = rect, drawn + 1
        self.assertGreater(drawn, 8)
        for _ in range(8):
            run.see()
        shown = run.glide.picture(run.told)
        self.assertEqual((shown.boxes, shown.seen_ns), ((), run.told))
        self.assertIsNone(run.glide.picture(run.told + 1))

    def test_whatever_is_found_what_is_shown_can_be_drawn_and_is_the_same_every_time(self):
        def play(seed):
            generator, record = random.Random(seed), []
            run = Run(generator.choice((0.0, 0.3, 0.5, 0.9, 1.0)))
            for _ in range(60):
                boxes = []
                for _ in range(generator.randint(0, 9)):
                    x0, y0 = generator.randint(0, 511), generator.randint(0, 511)
                    boxes.append((generator.choice(("cup", "tv", "dog")), generator.random(),
                                  (x0, y0, generator.randint(x0 + 1, 512), generator.randint(y0 + 1, 512))))
                shift = generator.choice((None, (generator.uniform(-180, 180), generator.uniform(-180, 180))))
                shown = run.see(*boxes, shift=shift, after=generator.choice((0, 10, 125, 200, 900)) * MS)
                self.assertEqual(shown, tuple(dict.fromkeys(run.names())))
                for after in (0, 7, 33, 125, 400):
                    now = run.told + after * MS
                    standing = run.glide.standing(now)
                    self.assertLessEqual(len(standing.boxes), CONFIG.max_boxes)
                    self.assertTrue(all(panel_box_valid(box, CONFIG) for box in standing.boxes), standing)
                    self.assertEqual(len(standing.boxes), len(standing.things))
                    rects = [box.box_xyxy for box in standing.boxes]
                    self.assertTrue(all(overlap(a, b) <= TWINS for index, a in enumerate(rects) for b in rects[:index]))
                    self.assertTrue(run.taken - HOLD_NS <= standing.seen_ns <= now)
                    record.append(standing.boxes)
            return record
        for seed in range(25):
            self.assertEqual(play(seed), play(seed))

    def test_times_that_stand_still_or_run_late_do_no_harm(self):
        run = Run()
        run.see(("cup", 0.9, CUP))
        run.see(("cup", 0.9, CUP), shift=(5, 0), after=0)
        self.assertEqual((run.names(), run.glide.speed), (["cup"], (0.0, 0.0)))
        self.assertEqual(run.glide.standing(run.told - 10**12).boxes, run.glide.standing(run.told).boxes)
        self.assertTrue(all(math.isfinite(side) for side in run.rects(10**15)["cup"]))


@unittest.skipUnless(NUMPY_CV2, "NumPy and OpenCV are required for pictures")
class PictureShiftTests(unittest.TestCase):
    """How far one picture moved against another, on pictures made here."""

    def scene(self, seed=3, side=900):
        import cv2
        import numpy as np
        noise = np.random.default_rng(seed).integers(0, 256, (side // 6, side // 6, 3), np.uint8)
        return cv2.GaussianBlur(cv2.resize(noise, (side, side), interpolation=cv2.INTER_CUBIC), (0, 0), 3)

    def told(self, *pictures):
        shift, found = PictureShift(), []
        for picture in pictures:
            small = shift.small(picture)
            self.assertEqual((small.shape, str(small.dtype)), ((128, 128), "float32"))
            found.append(shift.since_last(small))
        return found

    def test_a_picture_that_moved_says_how_far_and_which_way(self):
        scene = self.scene()
        first = scene[200:700, 200:700]
        for right, down in ((0, 0), (40, 0), (-35, 60), (150, -120)):  # What is in the picture moves by so much.
            before, found = self.told(first, scene[200 - down:700 - down, 200 - right:700 - right])
            self.assertIsNone(before)  # The first has nothing to be compared with.
            self.assertAlmostEqual(found[0] * 500, right, delta=2)
            self.assertAlmostEqual(found[1] * 500, down, delta=2)

    def test_the_movement_is_told_in_the_panels_directions_whichever_way_the_camera_hangs(self):
        # The Frame's camera hangs a quarter turned and the app looks at a part of its picture. When everything in the
        # camera's picture moves, the boxes are moved as the mapping moves the points they were made from.
        import numpy as np
        from sightcircuit.camera import region
        from sightcircuit.frame import Frame
        from sightcircuit.hud.boxes import Alignment, panel_point
        scene, alignment, (right, down) = self.scene(side=1500), Alignment(1.05, 1.1, 0, 0.055, 0), (70, -45)
        for rotation in region.ROTATIONS:
            pictures = []
            for x, y in ((0, 0), (right, down)):
                pixels = np.ascontiguousarray(scene[300 - y:1200 - y, 300 - x:1200 - x])
                image, mapping = region.prepare(Frame.owned_bgr(pixels, 1, 1, "test"),
                                                region.Region(0.19, 0.33, 0.83, 0.97, rotation=rotation))
                pictures.append(image)
            moved = [part * size * scale for part, size, scale in zip(
                self.told(*pictures)[1], (CONFIG.width_px, CONFIG.height_px), (alignment.scale_x, alignment.scale_y))]
            by = mapping.space[0] / 900
            was, now = (panel_point(x * by, y * by, mapping, CONFIG, alignment) for x, y in ((450, 550), (450 + right, 550 + down)))
            with self.subTest(rotation=rotation):
                self.assertAlmostEqual(moved[0], float(now[0] - was[0]), delta=2.5)
                self.assertAlmostEqual(moved[1], float(now[1] - was[1]), delta=2.5)

    def test_what_cannot_be_told_is_not_told(self):
        import numpy as np
        scene, black = self.scene()[:500, :500], np.zeros((500, 500, 3), np.uint8)
        self.assertEqual(self.told(scene, self.scene(seed=4)[:500, :500], scene), [None, None, None])  # Other pictures,
        self.assertEqual(self.told(black, black, scene, black), [None] * 4)  # nothing in the picture,
        wide = self.scene(side=1400)
        self.assertIsNone(self.told(wide[:500, :500], wide[:500, 250:750])[1])  # or further than is believed.

    def test_only_a_small_grey_copy_is_kept(self):
        shift = PictureShift()
        shift.since_last(shift.small(self.scene()))
        self.assertEqual(sorted(name for name, value in vars(shift).items() if value is not None), ["last"])
        self.assertEqual(shift.last.size, 128 * 128)


if __name__ == "__main__":
    unittest.main()
