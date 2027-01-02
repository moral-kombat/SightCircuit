"""How the app's boxes come, go and move between results, which are sure and how strong each match is (work-order items
L36, L40, L48 and L50): the rules, on scripted sightings.

Times are written here and nothing sleeps. Cloud checks only: how it looks in the headset is the wearer's to say.
"""
import importlib.util
import math
import random
import unittest
from unittest import mock

from sightcircuit.hud import box_glide
from sightcircuit.hud.box_glide import (COASTS, HOLD_NS, RENEWS_NS, SEEN_LIGHT, SEEN_PX, TWINS, Glide, PictureShift, overlap,
                                         sprung)
from sightcircuit.hud.box_presenter import GLIDES_NS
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

    def __init__(self, threshold=0.5, sure_scores=None, soft=1.0, strength=False):
        self.glide, self.taken = Glide(CONFIG, threshold, sure_scores, soft, strength), START - EIGHTH

    def see(self, *boxes, shift=None, after=EIGHTH, late=LATE):
        """One result: ``(name, score, rectangle)`` each; returns the names shown once it has been told."""
        self.taken += after
        self.told = self.taken + late
        return self.glide.result([PanelBox(*box) for box in boxes], self.taken, self.told, shift)

    def know(self, *boxes):
        """The two results it takes to bring up what is recognized well; the names then shown."""
        self.see(*boxes)
        return self.see(*boxes)

    def rects(self, after=0):
        """Where every box is drawn so long after the last result was told, by name, exactly."""
        return {thing.name: self.glide.sides(thing, self.told + after) for thing in self.glide.things if thing.up_ns is not None}

    def names(self, after=0):
        return [box.label for box in self.glide.standing(self.told + after).boxes]

    def light(self, after=0):
        """Of the first box, so long after the last result was told: its colour, and how much of it is there."""
        return self.glide.standing(self.told + after).lights[0]

    def sure(self):
        """Whether the first box is sure of its name: the colour it has, or is about to have."""
        return self.glide.standing(self.told).things[0].sure is not None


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


class SureTests(unittest.TestCase):
    """Which boxes are sure (work-order item L40), with the scores of ``SURE``: under the first unsure, from the second on
    sure; and how a box comes and goes."""
    SURE, SETTLED = (0.6, 0.75), 124 * MS

    def looks(self, *scores, run=None):
        """Whether the cup's box is sure after each of these scores, a look each; None while there is no box."""
        run = run or Run(sure_scores=self.SURE)
        shown = []
        for score in scores:
            run.see(("cup", score, CUP))
            shown.append(run.sure() if run.names() else None)
        return shown

    def test_a_box_is_sure_from_the_higher_score_on_and_unsure_under_the_lower_one(self):
        for score, sure in ((0.55, False), (0.65, False), (0.74, False), (0.75, True), (0.9, True), (1.0, True)):
            shown = self.looks(*[score] * 30)
            self.assertEqual({one for one in shown if one is not None}, {sure}, score)

    def test_between_the_two_scores_it_stays_what_it_was(self):
        self.assertEqual(self.looks(*[0.9] * 5, *[0.65] * 60)[-1], True)
        self.assertEqual(self.looks(*[0.55] * 12, *[0.7] * 60)[-1], False)
        shown = self.looks(*[0.9] * 5, *[0.5] * 60, *[0.7] * 60, *[0.9] * 60)
        self.assertEqual([one for one, before in zip(shown[2:], shown[1:]) if one != before], [False, True])

    def test_one_odd_look_changes_no_colour(self):
        self.assertEqual(set(self.looks(*[0.9] * 8, 0.35, *[0.9] * 8)[1:]), {True})
        self.assertEqual(set(self.looks(*[0.58] * 20, 0.99, *[0.58] * 8)[8:]), {False})

    def test_a_score_that_shakes_about_either_of_the_two_seldom_changes_the_colour(self):
        for middle in (0.6, 0.675, 0.75):
            rng, run = random.Random(5), Run(sure_scores=self.SURE)
            self.looks(*[middle] * 10, run=run)
            before = run.glide.turned
            shown = self.looks(*(middle + rng.uniform(-0.12, 0.12) for _ in range(480)), run=run)  # A minute.
            self.assertLessEqual(run.glide.turned - before, 2, middle)
            self.assertEqual(sum(a != b for a, b in zip(shown, shown[1:])), run.glide.turned - before)

    def test_without_the_two_scores_every_box_is_sure_and_there_at_once_whatever_happens(self):
        run = Run()
        for score in (0.9, 0.9, 0.5, 0.35, 0.95):
            run.see(("cup", score, CUP))
            for after in (0, 50 * MS, 300 * MS):
                self.assertEqual(self.lights_of(run, after), {(1.0, 1.0)} if run.names() else set())
        run.see()
        self.assertEqual((run.light(), run.glide.turned), ((1.0, 1.0), 0))

    @staticmethod
    def lights_of(run, after):
        return set(run.glide.standing(run.told + after).lights)

    def test_a_look_that_calls_it_something_else_speaks_against_the_name(self):
        run = Run(sure_scores=self.SURE)
        self.assertEqual(set(self.looks(*[0.9] * 10, run=run)[1:]), {True})
        for _ in range(20):
            run.see(("cup", 0.9, CUP))
            run.see(("bowl", 0.9, CUP))
        self.assertEqual((run.names(), run.sure()), (["cup"], False))

    def test_a_corrected_name_has_to_earn_it(self):
        run = Run(sure_scores=self.SURE)
        self.looks(*[0.95] * 10, run=run)
        sure = []
        for _ in range(30):
            run.see(("bowl", 0.95, CUP))
            sure.append((run.names(), run.sure()))
        first = next(look for look, (names, _sure) in enumerate(sure) if names == ["bowl"])
        self.assertEqual([one for names, one in sure[:first]], [True] * first)  # Until then it says cup, as before.
        self.assertFalse(sure[first][1])
        self.assertTrue(sure[-1][1])
        self.assertEqual(run.glide.turned, 2)

    def test_one_colour_goes_over_into_the_other_in_a_third_of_a_second_and_never_jumps(self):
        for before, after, was in ((0.95, 0.55, 1.0), (0.55, 0.95, 0.0)):
            run, colours = Run(sure_scores=self.SURE), []
            self.looks(*[before] * 12, run=run)
            self.assertAlmostEqual(run.light()[0], was)
            for _ in range(30):
                run.see(("cup", after, CUP))
                colours += [(run.glide.turned, run.light(at * MS)[0]) for at in range(0, 125, 5)]
            changed = [abs(colour - was) for turned, colour in colours if turned]  # 0 is the old colour, 1 the new.
            self.assertLess(changed[0], 0.01)  # The look that changes it finds it as it was.
            self.assertTrue(all(0 <= b - a < 0.06 for a, b in zip(changed, changed[1:])), changed)  # Steadily, over
            self.assertTrue(0.55 < changed[20] < 0.7 and changed[60] > 0.94, changed)  # 0.1 s, and 0.3 s.

    def test_a_new_box_has_its_own_colour_from_the_first(self):
        for score, colour in ((0.55, 0.0), (0.95, 1.0)):
            run = Run(sure_scores=self.SURE)
            while not run.see(("cup", score, CUP)):
                pass
            self.assertEqual([run.light(after * MS)[0] for after in (0, 50, 125)], [colour] * 3)

    def test_a_box_that_comes_up_again_begins_anew(self):
        run = Run(sure_scores=self.SURE)
        self.looks(*[0.9] * 6, run=run)
        while run.names():
            run.see()
        turned = run.glide.turned
        self.assertEqual({one for one in self.looks(*[0.65] * 6, run=run) if one is not None}, {False})
        self.assertEqual(run.glide.turned, turned)  # Nothing that was up changed its colour.

    def test_a_new_box_comes_on_and_one_that_is_lost_fades_before_it_goes(self):
        run = Run(sure_scores=self.SURE)
        run.know(("cup", 0.9, CUP))
        self.assertEqual(run.light(), (1.0, box_glide.COMES_ON))
        self.assertGreater(run.light(200 * MS)[1], 0.9)
        run.see(("cup", 0.9, CUP))
        there = []
        while run.see() and run.names():
            there.append(run.light(self.SETTLED)[1])
        self.assertEqual(len(there), 3)  # Missed once, twice and three times in a row.
        self.assertGreater(min(there[:2]), 0.95)
        self.assertTrue(0.4 < there[2] < 0.7, there)
        # Found again it comes back.
        run.see(("cup", 0.9, CUP))
        run.see(("cup", 0.9, CUP))
        self.assertGreater(run.light(300 * MS)[1], 0.95)

    def test_a_box_that_stays_up_does_not_dim_when_its_thing_is_missed_now_and_then(self):
        # Found, and then missed so many times in a row, at 8 looks a second and at 4.
        for after, missed in ((EIGHTH, 1), (EIGHTH, 2), (2 * EIGHTH, 1)):
            run, seen = Run(sure_scores=self.SURE), ("cup", 0.95, CUP)
            for _ in range(6):
                run.see(seen, after=after)
            least = 1.0
            for look in range(40):
                self.assertEqual(run.see(*([] if look % (missed + 1) else [seen]), after=after), ("cup",), (after, missed, look))
                least = min(least, *(run.light(later * MS)[1] for later in range(0, after // MS, 25)))
            self.assertGreater(least, 0.95, (after, missed))

    def test_a_box_that_waited_for_its_place_comes_on_like_any_other(self):
        six = [(f"thing{index}", 0.95, moved((10, 300, 90, 480), 100 * index)) for index in range(5)] + [("cup", 0.95, CUP)]
        run = Run(sure_scores=self.SURE)
        for _ in range(10):  # All six are known, and there are five boxes.
            run.see(*six)
        self.assertNotIn("cup", run.names())
        while "cup" not in run.names():
            run.see(*six[1:])
        shown = run.glide.standing(run.told)
        lights = dict(zip((box.label for box in shown.boxes), shown.lights))
        self.assertAlmostEqual(lights.pop("cup")[1], box_glide.COMES_ON)
        self.assertGreater(min(there for _sure, there in lights.values()), 0.999)  # The others stay as they were.
        self.assertGreater(min(there for _sure, there in run.glide.standing(run.told + 300 * MS).lights), 0.95)

    def test_what_is_shown_can_always_be_seen(self):
        rng = random.Random(8)
        for trial in range(30):
            run = Run(sure_scores=self.SURE)
            for _ in range(60):
                boxes = [(name, rng.uniform(0.3, 1), moved(rect, rng.randrange(20))) for name, rect in (("cup", CUP), ("tv", TV))
                         if rng.random() < 0.6]
                run.see(*boxes, after=rng.choice((50, 125, 200, 400)) * MS)
                for after in (0, 40 * MS, 500 * MS):
                    for sure, there in self.lights_of(run, after):
                        self.assertTrue(0 <= sure <= 1 and box_glide.GOES_AT <= there <= 1, (trial, sure, there))

    def test_a_picture_is_drawn_again_when_the_light_or_the_colour_has_changed(self):
        run = Run(sure_scores=self.SURE)
        run.know(("cup", 0.9, CUP))
        self.assertIsNotNone(run.glide.picture(run.told))
        self.assertIsNone(run.glide.picture(run.told + 1 * MS))
        light, drawn = run.light()[1], []
        for after in range(33, 1000, 33):
            drawn.append(run.glide.picture(run.told + after * MS) is not None)
            if drawn[-1]:
                self.assertGreater(run.light(after * MS)[1] - light, SEEN_LIGHT)
                light = run.light(after * MS)[1]
        self.assertGreaterEqual(sum(drawn), 3)  # It comes on,
        self.assertFalse(any(drawn[12:]), drawn)  # and then nothing changes any more.
        self.assertGreaterEqual(light, 1 - SEEN_LIGHT)  # What is left of it comes with the next picture.
        run.glide.things[0].light = 0.85, 1.0  # But for its colour.
        self.assertIsNotNone(run.glide.picture(run.told + 1000 * MS))

    def test_only_two_scores_in_order_are_taken(self):
        for scores in ((0.45, 0.85), [0, 1], (0.5, 0.95)):
            self.assertTrue(box_glide.sure_scores_valid(scores), scores)
        for scores in (None, 0.5, (0.5,), (0.5, 0.5), (0.9, 0.5), (-0.1, 0.5), (0.5, 1.1), (0.1, 0.5, 0.9), (True, 0.5),
                       ("0.4", "0.9"), (float("nan"), 0.5), (0.5, float("nan"))):
            self.assertFalse(box_glide.sure_scores_valid(scores), scores)


class StrengthTests(unittest.TestCase):
    """The number a box shows for the strength of its match (work-order item L48)."""
    SURE = (0.6, 0.75)

    def numbers(self, *scores, name="cup", run=None):
        """``(when its picture was taken, the number)`` of the cup's box after each of these scores, a look each."""
        run, shown = run or Run(sure_scores=self.SURE, strength=True), []
        for score in scores:
            run.see((name, score, CUP))
            standing = run.glide.standing(run.told)
            self.assertEqual(len(standing.strengths), len(standing.boxes))
            shown += [(run.taken, number) for number in standing.strengths]
        return shown

    def test_it_is_the_score_in_per_cent_from_the_first_picture_on_and_never_a_certainty(self):
        for score, number in ((0.55, 55), (0.704, 70), (0.87, 87), (0.994, 99), (1.0, 99)):
            self.assertEqual({shown for _, shown in self.numbers(*[score] * 20)}, {number}, score)

    def test_it_does_not_shake_with_the_detector(self):
        for middle in (0.55, 0.675, 0.87):
            rng = random.Random(9)
            shown = self.numbers(*(middle + rng.uniform(-0.1, 0.1) for _ in range(480)))  # A minute.
            changed = [(at, number, before) for (at, number), (_, before) in zip(shown[1:], shown) if number != before]
            self.assertLessEqual(len(changed), 8, middle)
            self.assertTrue(all(abs(number - 100 * middle) <= 10 for _, number in shown), middle)

    def test_a_number_stands_until_the_score_is_clearly_away_from_it_and_for_a_second_at_least(self):
        self.assertEqual({number for _, number in self.numbers(*[0.9] * 10, *[0.84] * 60)}, {90})
        shown = self.numbers(*[0.9] * 10, *[0.5] * 60)  # Whatever is between, it goes down in steps to what is found now.
        steps = [(at, number) for (at, number), (_, before) in zip(shown[1:], shown) if number != before]
        numbers = [number for _, number in steps]
        self.assertEqual(numbers, sorted(numbers, reverse=True))
        self.assertLessEqual(abs(numbers[-1] - 50), 6)
        self.assertLess(steps[-1][0] - shown[10][0], 3_000 * MS)
        # A new number stands for a second, but where the colour changes with it or it is far off.
        changes = [at for at, number in steps]
        sooner = [b for a, b in zip(changes, changes[1:]) if b - a < 1_000 * MS]
        self.assertLessEqual(len(sooner), 1)
        # Six from it is not away from it, seven is.
        for found, number in ((0.84, 90), (0.83, 83), (0.96, 90), (0.97, 97)):
            self.assertEqual(self.numbers(*[0.9] * 10, *[found] * 60)[-1][1], number, found)

    def test_each_box_has_the_number_of_its_own_thing(self):
        run, cat = Run(sure_scores=self.SURE, strength=True), (10, 300, 200, 480)
        for _ in range(4):
            run.see(("tv", 0.66, TV), ("cup", 0.92, CUP))
        for _ in range(4):
            run.see(("cat", 0.81, cat), ("cup", 0.92, CUP), ("tv", 0.66, TV))  # Found in another order than they came up in.
        shown = run.glide.standing(run.told)
        self.assertEqual(len(shown.boxes), 3)
        self.assertEqual({box.label: number for box, number in zip(shown.boxes, shown.strengths)}, {"tv": 66, "cup": 92, "cat": 81})

    def test_a_new_name_has_its_own_number_though_the_colour_stays_and_it_climbs_soon(self):
        run, seen = Run(sure_scores=self.SURE, strength=True), []
        self.numbers(*[0.58] * 10, run=run)  # Unsure, and so is what it turns out to be.
        for _ in range(16):
            run.see(("bowl", 0.58, CUP))
            (thing,), (number,) = run.glide.standing(run.told).things, run.glide.standing(run.told).strengths
            self.assertIsNone(thing.sure)
            seen.append((run.taken, thing.name, number, round(100 * thing.scores[thing.name])))
        named = [look for look in seen if look[1] == "bowl"]
        self.assertEqual([look[1] for look in seen], ["cup"] * (len(seen) - len(named)) + ["bowl"] * len(named))
        (since, _name, number, score), *rest = named
        self.assertEqual(number, score)  # Not what the cup had.
        self.assertLess(number, 30)
        # It does not stand for a second at a number that is plainly wrong by then.
        for taken, _name, number, score in rest:
            self.assertLess(abs(number - score), 20 if taken - since >= 3 * EIGHTH else 30)

    def test_a_new_name_and_a_new_colour_come_with_the_number_of_that_moment(self):
        run = Run(sure_scores=self.SURE, strength=True)
        self.numbers(*[0.95] * 10, run=run)
        seen = []
        for _ in range(40):
            run.see(("bowl", 0.9, CUP))
            (thing,), (number,) = run.glide.standing(run.told).things, run.glide.standing(run.told).strengths
            seen.append((thing.name, thing.sure is not None, number, round(100 * thing.scores[thing.name])))
        for (name, sure, number, score), (old_name, old_sure, *_rest) in zip(seen[1:], seen):
            if (name, sure) != (old_name, old_sure):
                self.assertEqual(number, score)
            self.assertLess(abs(number - score), 40)  # A new name's score climbs, and its number follows in steps.
        self.assertEqual([name for name, *_rest in seen[-1:]], ["bowl"])
        self.assertLessEqual(abs(seen[-1][2] - 90), 6)

    def test_a_box_whose_thing_was_gone_has_the_number_of_what_is_found_then(self):
        run = Run(sure_scores=self.SURE, strength=True)
        self.numbers(*[0.95] * 10, run=run)
        while run.glide.things:
            run.see()
        self.assertEqual({number for _, number in self.numbers(*[0.7] * 6, run=run)}, {70})

    def test_without_the_two_scores_there_is_a_number_too(self):
        self.assertEqual({number for _, number in self.numbers(*[0.8] * 6, run=Run(strength=True))}, {80})


class PictureTests(unittest.TestCase):
    """What is worth a picture (``Glide.picture``, work-order item L48)."""

    @mock.patch.object(box_glide, "RENEWS_NS", 10 ** 12)  # None is drawn for its age alone.
    def test_another_name_is_one_at_once_with_numbers_and_without(self):
        for strength in (False, True):
            run = Run(strength=strength)
            for _ in range(8):
                run.see(("cup", 0.9, CUP))
                run.glide.picture(run.told)
            while run.see(("bowl", 0.9, CUP)) == ("cup",):
                run.glide.picture(run.told)
            shown = run.glide.picture(run.told)
            self.assertIsNotNone(shown, strength)
            self.assertEqual([box.label for box in shown.boxes], ["bowl"])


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

    def test_a_box_whose_thing_stands_still_stands_still(self):
        # The owner on 2026-12-25 of the boxes in the headset: "they do flicker and seem a little bit jittery."
        generator, run, drawn = random.Random(42), Run(), []
        rect = (150, 150, 290, 330)
        run.see(("tv", 0.9, rect))
        for _ in range(8 * 60):
            run.see(("tv", 0.9, tuple(side + generator.gauss(0, 1 + 0.01 * size) for side, size in zip(rect, (140, 180) * 2))))
            drawn.append(tuple(map(round, run.rects(100 * MS)["tv"])))
        changes = sum(before != after for before, after in zip(drawn[16:], drawn[17:]))
        self.assertLess(changes, 0.1 * len(drawn))  # Before it rested so, its sides changed at more than half of the looks.
        for side, true in zip(zip(*drawn[16:]), rect):
            self.assertLess(max(abs(one - true) for one in side), 5)

    def test_a_box_goes_along_with_a_thing_that_creeps_and_never_stays_far_behind(self):
        for rect, most in ((CUP, 5), ((60, 60, 360, 360), 9)):  # Four pixels a second; a large box may stay behind by more.
            run, behind = Run(), []
            run.see(("cup", 0.9, rect))
            for look in range(8 * 20):
                run.see(("cup", 0.9, moved(rect, look * 0.5)))
                behind.append(rect[0] + look * 0.5 - run.rects(100 * MS)["cup"][0])
            self.assertLess(max(behind), most)
            self.assertGreater(min(behind), -1)

    def test_a_thing_that_has_clearly_moved_is_followed_from_the_first_look_on(self):
        for by, taken in ((6.2, 1.8), (8, 2.4)):  # More than one and a half times what the detector shakes by.
            run = Run()
            for _ in range(8):
                run.see(("cup", 0.9, CUP))
            run.see(("cup", 0.9, moved(CUP, by)))
            self.assertGreater(run.rects(10**12)["cup"][0], CUP[0] + taken)

    def test_a_box_that_has_been_corrected_rests_again_until_it_is_off_by_enough_once_more(self):
        run, stood = Run(), []
        for _ in range(8):
            run.see(("cup", 0.9, CUP))
        for _ in range(40):
            run.see(("cup", 0.9, moved(CUP, 4)))
            stood.append(run.rects(10**12)["cup"][0])
        self.assertEqual(stood[0], CUP[0])
        self.assertGreater(stood[1], CUP[0])
        self.assertEqual(stood[2], stood[1])  # What was corrected counts no more.
        self.assertEqual(stood[-10:], stood[-1:] * 10)
        self.assertLess(CUP[0] + 4 - stood[-1], 0.5 * (1.5 + 0.03 * 80))  # And so near it rests for good.

    def test_a_box_whose_thing_has_moved_away_by_itself_follows_within_two_results(self):
        run = Run()
        for _ in range(8):
            run.see(("cup", 0.9, CUP))
        for look in range(1, 3):
            run.see(("cup", 0.9, moved(CUP, 60, 30)))
        for side, there in zip(run.rects(EIGHTH)["cup"], moved(CUP, 60, 30)):
            self.assertAlmostEqual(side, there, delta=6)

    def test_nothing_jumps_when_a_result_comes_and_what_it_changed_is_glided_to(self):
        # What has clearly moved is followed quickly; a little way, taken once it was seen a few times, in about twice that
        # time.
        for by, taken, when, half, looks in ((40, 34, range(4, 7), 0.084, 1), (4, 1.2, range(9, 13), 0.185, 2)):
            run = Run()
            for _ in range(8):
                run.see(("cup", 0.9, CUP))
            before = run.rects(EIGHTH)["cup"]
            for _ in range(looks - 1):
                run.see(("cup", 0.9, moved(CUP, by)))
                self.assertEqual(run.rects(EIGHTH)["cup"], before)  # It rests until then.
            run.see(("cup", 0.9, moved(CUP, by)))
            path = [run.rects(after * MS)["cup"][0] for after in range(0, GLIDES_NS // MS + 1, 10)]
            self.assertAlmostEqual(path[0], before[0], places=6)
            steps = [b - a for a, b in zip(path, path[1:])]
            fastest = steps.index(max(steps))
            # It sets off gently and settles gently: never back, and never far at once.
            self.assertTrue(0 < steps[0] < 0.3 * steps[fastest] and fastest in when, (by, steps))
            self.assertEqual(steps, sorted(steps[:fastest]) + sorted(steps[fastest:], reverse=True))
            self.assertLess(steps[fastest], 0.08 * taken)
            there = run.rects(10**12)["cup"][0]
            self.assertAlmostEqual(there - path[0], taken, delta=0.01)
            self.assertAlmostEqual(run.rects(half * 1000 * MS)["cup"][0], path[0] + taken / 2, delta=0.01 * taken)
            self.assertLess(there - path[-1], 0.1)  # It rests when the presenter stops looking.

    def test_a_result_changes_neither_the_place_nor_the_speed_of_a_box_at_once(self):
        # In turns of the head that begin, end and go back, with a cup that is also moved by hand and changes its size: just
        # before a result and just after it the box is in the same place and as fast, to a thirtieth of a pixel a millisecond.
        generator, run, at, fastest = random.Random(40), Run(soft=1.5), 200.0, 0
        for look in range(300):
            turn = generator.choice((0, 0, 0, 25, 40, -30, -45)) if look > 3 else 0
            hand = generator.choice((0, 0, 0, 0, 15, -20))
            if not 60 < at + turn + hand < 380:
                turn, hand = -turn, -hand
            at += turn + hand
            before = [run.rects(EIGHTH + after)["cup"] for after in (-MS, 0)] if look > 3 else None
            run.see(("cup", 0.9, (at, 100, at + 80 + 10 * (look % 3), 200)), shift=(turn, 0) if look else None)
            if before:
                after = [run.rects(after)["cup"] for after in (0, MS)]
                for (was, there), (still_there, goes) in zip(zip(*before), zip(*after)):
                    self.assertAlmostEqual(there, still_there, places=6)
                    self.assertAlmostEqual(there - was, goes - still_there, delta=0.035)
                    fastest = max(fastest, abs(goes - still_there))
        self.assertGreater(fastest, 0.3)  # They did move.

    def test_half_of_a_correction_is_drawn_after_less_than_two_of_its_times_and_nine_tenths_after_four(self):
        self.assertAlmostEqual(sprung(1.0, 0.0, 1.7, 1.0)[0], 0.5, delta=0.01)
        self.assertAlmostEqual(sprung(1.0, 0.0, 3.9, 1.0)[0], 0.1, delta=0.01)
        for left, goes in ((10.0, 0.0), (-3.0, 2.0), (4.0, -9.0)):  # It is the same whether it is asked for once or twice.
            once, twice = sprung(left, goes, 1.2, 0.7), sprung(*sprung(left, goes, 0.5, 0.7), 0.7, 0.7)
            for a, b in zip(once, twice):
                self.assertAlmostEqual(a, b, places=9)
            (a, speed), (b, _speed) = sprung(left, goes, 1.2, 0.7), sprung(left, goes, 1.2 + 1e-6, 0.7)
            self.assertAlmostEqual((b - a) / 1e-6, speed, places=4)  # And the speed it says is the speed it has.

    def test_a_run_can_ask_for_boxes_that_glide_more_softly_or_less(self):
        ways = []
        for soft in (0.5, 1.0, 2.0):
            run = Run(soft=soft)
            for _ in range(20):
                run.see(("cup", 0.9, CUP), ("tv", 0.9, TV))
            run.see(("cup", 0.9, moved(CUP, 40)), ("tv", 0.9, TV))  # One is moved by hand,
            ways.append([run.rects(after * soft * MS)["cup"][0] for after in range(0, 700, 20)])
            for _ in range(20):
                run.see(("cup", 0.9, moved(CUP, 40)), ("tv", 0.9, TV))
            run.see(("cup", 0.9, moved(CUP, 42)), ("tv", 0.9, moved(TV, 2)), shift=(2, 0))  # and then the head sways.
            ways[-1] += [run.rects(after * soft * MS)["tv"][0] for after in range(0, 700, 20)]
        for a, b, c in zip(*ways):  # It is the same way, in half the time or in twice the time.
            self.assertAlmostEqual(a, b, places=6)
            self.assertAlmostEqual(b, c, places=6)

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
        # And then it waits, by as much ahead of the last result as the turn went on in ``COASTS``.
        self.assertAlmostEqual(places[-1], CUP[0] + 20 * 11 + 20 * COASTS / EIGHTH, delta=0.5)
        for turn in range(1, 6):  # A sway of 2 pixels a result.
            run.see(("cup", 0.9, moved(CUP, 220 + 2 * turn)), shift=(2, 0))
        self.assertEqual(run.glide.speed, (0.0, 0.0))

    def test_in_a_steady_turn_a_box_goes_at_nearly_the_turns_speed_all_the_time_and_not_far_behind_it(self):
        run, places, turn = Run(), [], 25
        for look in range(16):  # The picture goes to the left, 25 pixels a result.
            run.see(("tv", 0.9, moved((420, 100, 500, 200), -turn * look)), shift=(-turn, 0) if look else None)
            if look >= 8:
                places += [(run.told + after * MS, run.rects(after * MS)["tv"][0]) for after in range(0, 125, 5)]
        speeds = [(a - b) / (turn * (then - now) / EIGHTH) for (now, a), (then, b) in zip(places, places[1:])]
        self.assertTrue(0.65 < min(speeds) and max(speeds) < 1.25, (min(speeds), max(speeds)))
        behind = [(there - 420) / turn + (now - START) / EIGHTH for now, there in places]  # In results.
        self.assertTrue(0.8 < min(behind) and max(behind) < 1.2, (min(behind), max(behind)))  # A result's picture is 0.8 old.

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
            if shown is not None:  # A turn as sudden as these is drawn within a fifth of a second.
                self.assertEqual(run.names(200 * MS), ["cup"] if shown else [])
        small = (200, 5, 207, 9)  # Smaller than the smallest box is drawn, and all of it is there.
        run = Run()
        run.know(("bird", 0.9, small))
        self.assertEqual(run.glide.standing(run.told).boxes[0].box_xyxy, small)

    def test_a_picture_is_drawn_again_only_when_something_in_it_has_moved_enough_to_see(self):
        run = Run()
        for _ in range(10):
            run.see(("cup", 0.9, CUP))
        last, drawn = run.glide.picture(run.told).boxes[0].box_xyxy, 0
        self.assertTrue(all(run.glide.picture(run.told + after * MS) is None for after in range(1, 400, 7)))
        run.see(("cup", 0.9, moved(CUP, 40)))
        for after in range(400):
            shown = run.glide.picture(run.told + after * MS)
            at = run.glide.standing(run.told + after * MS).boxes[0].box_xyxy
            if shown is not None:
                self.assertEqual(shown.boxes[0].box_xyxy, at)
                self.assertGreater(max(abs(a - b) for a, b in zip(at, last)), SEEN_PX)
                last, drawn = at, drawn + 1
            self.assertLessEqual(max(abs(a - b) for a, b in zip(at, last)), SEEN_PX)  # What is up is never far off.
        self.assertGreater(drawn, 5)
        for _ in range(8):
            run.see()
        shown = run.glide.picture(run.told)
        self.assertEqual((shown.boxes, shown.seen_ns), ((), run.told))
        self.assertIsNone(run.glide.picture(run.told + 1))

    def test_a_result_that_changes_nothing_is_drawn_only_when_the_picture_has_stood_for_a_while(self):
        for every, late in ((125, 100), (125, 65), (125, 300), (200, 100), (290, 100), (310, 100), (450, 100)):  # Milliseconds.
            run, drawn = Run(), []
            for _ in range(40):
                run.see(("cup", 0.9, CUP), after=every * MS, late=late * MS)
                # Whoever draws also asks between the results: then nothing is drawn, however old the picture is.
                drawn += [run.told + after * MS for after in range(0, min(every, 400), 30)
                          if run.glide.picture(run.told + after * MS) is not None]
            self.assertTrue(all((at - run.told) % (every * MS) == 0 for at in drawn), every)
            apart = {b - a for a, b in zip(drawn[1:], drawn[2:])}  # The first two are the empty panel and the box that comes.
            self.assertEqual(apart, {max(1, math.ceil((RENEWS_NS - late * MS) / (every * MS))) * every * MS}, (every, late))
            self.assertLess(late * MS + max(apart), 900 * MS)  # It may stand until a second after its camera picture was taken.

    def test_a_picture_that_was_not_sent_is_drawn_again_with_the_next_result_or_moment(self):
        run = Run()
        run.know(("cup", 0.9, CUP))
        self.assertIsNotNone(run.glide.picture(run.told))
        self.assertIsNone(run.glide.picture(run.told + MS))
        run.glide.not_sent()
        self.assertIsNotNone(run.glide.picture(run.told + 2 * MS))
        self.assertIsNone(run.glide.picture(run.told + 3 * MS))

    def test_half_as_many_pictures_are_drawn_when_a_head_looks_around_as_when_every_pixel_and_every_result_counted(self):
        from unittest import mock

        def pictures():
            run, drawn, turned = Run(), 0, 0.0
            for look in range(80):  # Ten seconds: the head turns to and fro, never faster than 50 pixels a second.
                by = 6.0 * math.sin(look / 6)
                turned += by
                run.see(("cup", 0.9, tuple(round(side) for side in moved(CUP, 100 + turned))), shift=(by, 0.0))
                drawn += sum(run.glide.picture(run.told + at * MS) is not None for at in range(0, 125, 34))
            return drawn
        now = pictures()
        with mock.patch.multiple(box_glide, SEEN_PX=1.0, SEEN_LIGHT=0.04, RENEWS_NS=0):
            self.assertLess(now, 0.6 * pictures())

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


class RoomTests(unittest.TestCase):
    """On a panel that stands in the room, where the headset was when the picture was taken (item L50)."""

    def run_in_room(self, apart=False, **options):
        run = Run(**options)
        run.glide.in_room(apart)
        return run

    def test_a_box_rests_when_it_has_arrived(self):
        run = self.run_in_room()
        run.know(("cup", 0.9, CUP))
        run.see(("cup", 0.9, moved(CUP, 30)), shift=(0.0, 0.0))  # The cup was moved.
        rests = [run.glide.standing(run.told + after * MS).rests for after in (0, 50, 100, 1000)]
        self.assertEqual(rests, [(False,), (False,), (False,), (True,)])
        shown = run.glide.standing(run.told + 1000 * MS)
        self.assertEqual(shown.boxes[0].box_xyxy, tuple(round(side) for side in shown.sides[0]))

    def turning(self, run, by, looks=40, every=125):
        """The head turns steadily, the picture by ``by`` pixels a result: when a picture was drawn, in looks."""
        drawn = []
        for look in range(looks):
            run.see(("cup", 0.9, moved(CUP, by * look)), shift=(by, 0) if look else None, after=every * MS)
            drawn += [look for after in range(0, every, 30) if run.glide.picture(run.told + after * MS) is not None]
        return drawn

    def test_a_box_is_drawn_where_its_thing_was_in_the_picture_and_stays_there_however_the_head_turns(self):
        run = self.run_in_room()
        for look in range(8):
            run.see(("cup", 0.9, moved(CUP, -25 * look + 200)), ("tv", 0.9, moved(TV, -25 * look)) if look < 6 else ("cup", 0.1, CUP),
                    shift=(-25, 0) if look else None)
            for after in (0, 20, 60, 124, 400):
                rects = run.rects(after * MS)
                for name, there in (("cup", moved(CUP, 200 - 25 * look)), ("tv", moved(TV, -25 * look))):  # The missed one too.
                    if name in rects:
                        self.assertEqual([round(side, 6) for side in rects[name]], list(there), (look, after, name))
        self.assertEqual(sorted(run.rects()), ["cup", "tv"])

    def test_a_picture_that_is_up_is_as_right_after_a_turn_of_the_head_as_before_it(self):
        still = self.turning(self.run_in_room(), 0)
        self.assertEqual(self.turning(self.run_in_room(), 7), still)
        self.assertEqual(self.turning(self.run_in_room(), 1.5), still)
        self.assertEqual(still, [0, 1, *range(4, 40, 3)])  # The empty panel, the box that comes; then one result in three.
        self.assertGreater(len(self.turning(Run(), 7)), 4 * len(still))  # With the head each look needs several.

    def test_a_box_that_the_turn_has_brought_whole_onto_the_panel_is_drawn(self):
        run = self.run_in_room()
        for _ in range(8):
            run.see(("tv", 0.9, (420, 60, 512, 160)))  # The panel ends at 512, the thing at 560.
        self.assertIsNotNone(run.glide.picture(run.told))
        run.see(("tv", 0.9, (360, 60, 500, 160)), shift=(-60, 0))
        self.assertTrue(any([run.glide.picture(run.told + after * MS) for after in (0, 50, 100)]))  # It glides on to it.

    def test_when_the_cameras_picture_does_not_say_how_far_it_moved_the_things_found_again_do(self):
        for said in (None, (150, -140)):  # It cannot be read, or what it says is contradicted by what is found.
            run = self.run_in_room()
            for _ in range(8):
                run.see(("cup", 0.9, CUP), ("tv", 0.9, TV), shift=(0, 0))
            run.glide.picture(run.told)
            for turn in (1, 2, 3):  # The cup and then the TV are missed: they go along with what is found.
                by = -30 * turn, 4 * turn
                run.see(("cup", 0.9, moved(CUP, *by)) if turn == 1 else ("tv", 0.9, moved(TV, *by)), shift=said)
                for after in (0, 30, 200):
                    for name, there in (("cup", moved(CUP, *by)), ("tv", moved(TV, *by))):
                        for side, one in zip(run.rects(after * MS)[name], there):
                            self.assertAlmostEqual(side, one, places=6)
                if turn < 3:  # Then it has stood for a while.
                    self.assertIsNone(run.glide.picture(run.told), (said, turn))  # What is up stands right.

    def test_a_side_on_the_panels_edge_does_not_say_how_far_it_went(self):
        run = self.run_in_room()
        for _ in range(8):
            run.see(("cup", 0.9, (200, 300, 280, 400)), ("tv", 0.9, (10, 60, 170, 160)))
        run.see(("tv", 0.9, (0, 60, 130, 160)))  # It is out by 30 pixels of its 160, and the cup was missed.
        self.assertEqual([round(side, 6) for side in run.rects()["cup"]], [160, 300, 240, 400])

    def test_when_nothing_was_found_again_what_is_up_stays_and_each_thing_waits_until_it_is_found(self):
        run, still = self.run_in_room(sure_scores=(0.6, 0.75), strength=True), (0, 0)
        for look in range(10):  # Sure from 0.75 on, and then a little under it: it stays sure, and its number stands.
            run.see(("cup", 0.9 if look < 6 else 0.72, CUP), ("tv", 0.9, TV), shift=still)
        before = run.glide.standing(run.told)
        self.assertEqual([thing.sure for thing in before.things], ["cup", "tv"])
        self.assertIsNotNone(run.glide.picture(run.told))
        for _ in range(2):  # A quick glance: nothing is found, and nobody knows how far the head has turned.
            run.see()
            self.assertEqual(run.names(), [])
            self.assertTrue(all(run.glide.picture(run.told + after * MS) is None for after in (0, 40, 120)))
        run.see(("cup", 0.72, moved(CUP, 33)), shift=still)
        self.assertEqual(run.rects()["cup"], [float(side) for side in moved(CUP, 33)])  # At once where it was found.
        self.assertEqual(run.rects(100 * MS)["cup"], run.rects()["cup"])
        after = run.glide.standing(run.told)
        self.assertEqual([(box.label, thing.sure) for box, thing in zip(after.boxes, after.things)], [("cup", "cup")])
        self.assertEqual(after.strengths, before.strengths[:1])
        run.see(("cup", 0.72, moved(CUP, 33)), ("tv", 0.9, moved(TV, 200)), shift=still)  # Too far away to be the one before.
        self.assertEqual(run.names(), ["cup"])
        for _ in range(8):
            run.see()
        shown = run.glide.picture(run.told)  # Found no more: then the panel is taken down, and not before.
        self.assertEqual(shown.boxes, ())

    def test_where_each_box_has_a_panel_of_its_own_one_that_waits_fades_as_any_other_that_is_missed(self):
        """It is seen where it stands. Begun again with every result it would flicker: 1.0, 0.4, 0.8, 0.4."""
        def strengths(shift, of):
            run, found = self.run_in_room(apart=True, sure_scores=(0.6, 0.75)), []
            for _ in range(12):
                run.see(("cup", 0.9, CUP), shift=(0, 0))
            for _ in range(5):  # Missed; and nobody knows how far the head has turned, or it has not.
                run.see(shift=shift)
                found += [of(run.glide, run.told + after * MS) for after in (0, 33, 66, 99)]
            return found
        for apart in (False, True):  # Shown they are still. On one panel they go with the next picture; else each has its own.
            run = self.run_in_room(apart=apart)
            run.know(("cup", 0.9, CUP), ("tv", 0.9, TV))
            self.assertEqual((run.see(), run.names()), (("cup", "tv"), []))
            self.assertEqual(run.see(("tv", 0.9, TV), shift=(0, 0)), ("tv", "cup") if apart else ("tv",))
        waits = strengths(None, lambda glide, now: [light for _thing, light in glide.waiting(now)])
        missed = strengths((0, 0), lambda glide, now: list(glide.standing(now).lights))
        self.assertEqual(waits, missed)
        there = [round(light[0][1], 5) for light in waits if light]
        self.assertEqual((there[0], there), (1.0, sorted(there, reverse=True)))
        self.assertLess(there[-1], 0.9)

    def test_a_thing_found_again_as_a_new_one_goes_on_with_the_light_of_the_box_it_takes_over(self):
        elsewhere = moved(CUP, 250)
        for apart, name, looks, takes_over in ((True, "cup", 1, True), (True, "cup", 2, True), (True, "bowl", 1, False), (False, "cup", 1, False)):
            with self.subTest(apart=apart, name=name, looks=looks):
                run = self.run_in_room(apart=apart, sure_scores=(0.6, 0.75))
                for _ in range(12):
                    run.see(("cup", 0.9, CUP), shift=(0, 0))
                for _ in range(looks):  # It was not found for so long, or is at once.
                    run.see(*([(name, 0.9, elsewhere)] if looks == 1 else []))
                while name not in run.names():
                    (_old, waits), = run.glide.waiting(run.told + EIGHTH)  # As it is when the next result comes.
                    run.see((name, 0.9, elsewhere), shift=(0, 0))
                self.assertEqual(run.light(), waits if takes_over else (1.0, box_glide.COMES_ON))
                self.assertEqual((len(run.glide.things), waits[1] > 0.99), (2, looks == 1))
        # A second cup beside one that is up takes nothing over, and comes on as every new box does.
        run = self.run_in_room(apart=True, sure_scores=(0.6, 0.75))
        for look in range(14):
            run.see(("cup", 0.9, CUP), *([("cup", 0.9, elsewhere)] if look > 11 else []), shift=(0, 0))
        self.assertEqual([round(there, 3) for _sure, there in run.glide.standing(run.told).lights], [1.0, box_glide.COMES_ON])

    def test_then_something_else_where_a_thing_stood_does_not_get_its_name(self):
        run = self.run_in_room()
        for _ in range(8):
            run.see(("cup", 0.9, CUP), shift=(0, 0))
        run.see(("bottle", 0.9, CUP))  # The head has turned far, unread: a bottle is where the cup stood.
        self.assertEqual(run.names(), [])
        run.see(("bottle", 0.9, CUP), shift=(0, 0))
        self.assertEqual(run.names(), ["bottle"])

    def test_a_thing_that_waits_does_not_say_how_far_everything_has_moved(self):
        def waiting():
            run = self.run_in_room()
            for _ in range(8):
                run.see(("cup", 0.9, CUP), ("tv", 0.9, TV), shift=(0, 0))
            run.see()
            run.see(("tv", 0.9, TV), shift=(0, 0))  # The TV is found again, the cup is not.
            self.assertEqual(run.names(), ["tv"])
            return run
        cup = [float(side) for side in CUP]
        for found in ((("tv", 0.9, moved(TV, 40)), ("cup", 0.9, CUP)), (("cup", 0.9, CUP),)):  # It is now where it once stood.
            run = waiting()
            run.see(*found, shift=(40, 0))
            self.assertEqual(run.rects(), {"tv": [float(side) for side in moved(TV, 40)], "cup": cup}, found)
        run = waiting()
        run.see(("cup", 0.9, moved(CUP, 20)))  # Since it was last found the head has turned by nobody knows how much.
        self.assertEqual(run.names(), ["cup"])  # So nobody knows where the TV is now.

    def test_what_a_thing_does_by_itself_is_glided_to_as_ever(self):
        with_head, in_room, still = Run(), self.run_in_room(), (0, 0)
        for run in (with_head, in_room):
            for _ in range(8):
                run.see(("cup", 0.9, CUP), shift=still)
            run.see(("cup", 0.9, moved(CUP, 40)), shift=still)
        for after in range(0, 400, 20):
            self.assertEqual(with_head.rects(after * MS), in_room.rects(after * MS))
        # And while the head turns as well: as far short of its thing at every moment.
        with_head.see(("cup", 0.9, moved(CUP, 50)), shift=(0, 0))
        in_room.see(("cup", 0.9, moved(CUP, 50 - 60)), shift=(-60, 0))
        for after in range(0, 400, 20):
            for here, there in zip(moved(in_room.rects(after * MS)["cup"], 60), with_head.rects(after * MS)["cup"]):
                self.assertAlmostEqual(here, there, places=6)

    def test_it_stays_so_after_a_clearing(self):
        run = self.run_in_room()
        run.glide.clear()
        run.know(("cup", 0.9, CUP))
        run.see(("cup", 0.9, moved(CUP, 30)), shift=(30, 0))
        self.assertEqual([round(side, 6) for side in run.rects(100 * MS)["cup"]], list(moved(CUP, 30)))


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

    def test_a_picture_that_stands_still_does_not_move_however_often_it_is_looked_at(self):
        # OpenCV's phaseCorrelate works in the arrays it is given. When the kept copy went in itself, a still picture was read
        # as creeping, always the same way, and with it every box.
        shift, picture = PictureShift(), self.scene()[:500, :500]
        shift.since_last(shift.small(picture))
        for _ in range(4):
            small = shift.small(picture)
            before = small.copy()
            right, down = shift.since_last(small)
            self.assertLess(max(abs(right), abs(down)), 1e-5)
            self.assertTrue((small == before).all())

    def test_what_cannot_be_told_is_not_told(self):
        import numpy as np
        scene, black = self.scene()[:500, :500], np.zeros((500, 500, 3), np.uint8)
        self.assertEqual(self.told(scene, self.scene(seed=4)[:500, :500], scene), [None, None, None])  # Other pictures,
        self.assertEqual(self.told(black, black, scene, black), [None] * 4)  # nothing in the picture,
        wide = self.scene(side=1400)
        self.assertIsNone(self.told(wide[:500, :500], wide[:500, 250:750])[1])  # or further than is believed.

    def test_only_a_small_grey_copy_is_kept_and_a_number_of_each_before_it(self):
        shift = PictureShift()
        for _ in range(200):
            shift.since_last(shift.small(self.scene()))
        self.assertEqual(shift.last.size, 128 * 128)
        self.assertEqual((len(shift.kept), {type(one) for one in shift.kept}), (64, {int}))
        self.assertEqual({name: value for name, value in vars(shift).items() if name not in ("last", "window", "kept")},
                         {"again": 199, "most_again": 199, "in_a_row": 199})

    def test_it_counts_the_pictures_that_had_come_before(self):
        import numpy as np
        rng, scene = np.random.default_rng(1), self.scene()[:500, :500]

        def noisy():  # As a camera sees a room in which nothing moves: every picture differs by its noise.
            return np.clip(scene + rng.normal(0, 3, scene.shape), 0, 255).astype(np.uint8)
        one, two, three = noisy(), noisy(), noisy()
        for pictures, again, most in (((noisy() for _ in range(40)), 0, 0), ((one, one, one, two), 2, 2),
                                      ((one, two, three, one, two, three, one), 4, 4),  # Old ones in turn.
                                      ((one, two, one, three, two, two), 3, 2)):
            shift = PictureShift()
            for picture in pictures:
                shift.since_last(shift.small(picture))
            self.assertEqual((shift.again, shift.most_again), (again, most))


if __name__ == "__main__":
    unittest.main()
