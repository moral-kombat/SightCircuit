"""The thread that draws the app's boxes between results (work-order item L36), with everything around it scripted.

Real threads and the host's clock: a bound here is a generous one, and what must hold always is told apart from how soon
it happens. Nothing is displayed and nothing is sent anywhere.
"""
import importlib.util
import threading
import time
import unittest
from unittest import mock

from sightcircuit.hud.contract import BOX_PANEL_CONFIG as CONFIG
from sightcircuit.hud.contract import BOX_STAYS, PanelBox

NUMPY = bool(importlib.util.find_spec("numpy"))
CV2 = bool(NUMPY and importlib.util.find_spec("cv2"))
CUP, WAIT = (100, 100, 180, 200), 10.0


def moved(rect, right):
    return tuple(side + (right, 0)[index % 2] for index, side in enumerate(rect))


@unittest.skipUnless(NUMPY, "NumPy is required to draw")
class PresenterTests(unittest.TestCase):
    def setUp(self):
        self.done, self.changed, self.failures, self.milliseconds = [], threading.Condition(), [], []

    def note(self, *what):
        with self.changed:
            self.done.append((time.monotonic_ns(), *what))
            self.changed.notify_all()

    def until(self, asked, what):
        with self.changed:
            self.assertTrue(self.changed.wait_for(asked, WAIT), what)

    def presenter(self, pictures_per_second=30, start=True, **options):
        from sightcircuit.hud.box_presenter import BoxPresenter
        options.setdefault("send", lambda image, shown, token, first: self.note("sent", token, first, shown, image))
        options.setdefault("take_down", lambda: self.note("down"))
        options.setdefault("scale", (1.0, 1.0))
        presenter = BoxPresenter(CONFIG, 0.5, pictures_per_second=pictures_per_second, names=tuple,
                                 failed=lambda error: (self.failures.append(error), self.note("failed")),
                                 drawn=self.milliseconds.append, **options)
        self.addCleanup(presenter.stop)
        if start:
            presenter.start()
        return presenter

    def see(self, presenter, token, *rects, name="cup"):
        """One result whose picture was taken just now."""
        return presenter.result([PanelBox(name, 0.95, rect) for rect in rects], time.monotonic_ns(), None, token)

    def know(self, presenter, token, *rects):
        """Two results: what is found comes up with the second, whose picture is the first there is."""
        self.see(presenter, token, *rects)
        return self.see(presenter, token, *rects)

    def sent(self):
        return [entry[2:] for entry in list(self.done) if entry[1] == "sent"]

    def test_a_result_is_drawn_at_once_and_then_only_while_its_boxes_move(self):
        presenter = self.presenter(pictures_per_second=50)
        self.assertEqual(self.see(presenter, "still", CUP), ())
        for _ in range(4):
            self.assertEqual(self.see(presenter, "still", CUP), ("cup",))
        self.until(lambda: self.sent() and self.sent()[-1][1], "the first picture")
        time.sleep(0.4)
        self.assertEqual({(token, first) for token, first, _shown, _image in self.sent()}, {("still", True)})
        moments, picture = [], presenter.glide.picture
        presenter.glide.picture = lambda now_ns: moments.append(now_ns) or picture(now_ns)
        told = time.monotonic_ns()
        self.see(presenter, "moved", moved(CUP, 40))
        self.until(lambda: self.done[-1][2] == "moved", "the picture of the move")
        time.sleep(0.6)
        pictures = [entry for entry in self.done if entry[2] == "moved"]
        self.assertEqual([entry[3] for entry in pictures], [True] + [False] * (len(pictures) - 1))
        lefts = [entry[4].boxes[0].box_xyxy[0] for entry in pictures]
        self.assertGreaterEqual(len(pictures), 4)  # A result, and what lies between it and where it glides to,
        self.assertEqual((lefts, len(set(lefts))), (sorted(lefts), len(lefts)))  # each a step further,
        self.assertGreater(lefts[-1] - CUP[0], 25)
        # never of moments nearer to each other than allowed (when each is sent is also the machine's doing),
        self.assertGreaterEqual(len(moments), len(pictures))
        self.assertTrue(all(b - a >= 20_000_000 for a, b in zip(moments, moments[1:])), moments)
        self.assertLess(pictures[-1][0] - told, 500_000_000)  # and nothing once it has come to rest.
        self.assertEqual((len(self.milliseconds), self.failures), (len(self.sent()), []))
        self.assertTrue(presenter.stop() and presenter.stop())

    def test_boxes_that_glide_more_softly_are_drawn_for_longer(self):
        presenter = self.presenter(pictures_per_second=50, soft=4.0)
        for _ in range(4):
            self.see(presenter, "still", CUP)
        told = time.monotonic_ns()
        self.see(presenter, "moved", moved(CUP, 40))
        time.sleep(1.7)
        after = [(at - told) / 1e9 for at, what, token, *_rest in self.done if (what, token) == ("sent", "moved")]
        self.assertTrue(0.7 < after[-1] < 1.6, after)  # At their usual pace nothing is drawn after half a second.

    def test_boxes_that_glide_more_briskly_are_drawn_until_they_have_come_to_rest_too(self):
        # In a turn of the head, after whose last result none follows, a box goes on for as long as at the usual pace.
        presenter = self.presenter(pictures_per_second=50, soft=0.25, sure_scores=(0.6, 0.75))
        from sightcircuit.hud.box_glide import PictureShift
        with mock.patch.object(PictureShift, "since_last", return_value=(0.07, 0.0)):
            for look in range(6):
                presenter.result([PanelBox("cup", 0.95, moved(CUP, 36 * look))], time.monotonic_ns(), object(), look)
                time.sleep(0.125)
            time.sleep(0.6)
        _token, _first, shown, _image = self.sent()[-1]
        rest = presenter.glide.standing(time.monotonic_ns() + 10**10)
        # Up to 4 pixels by when the last picture happens to be drawn; 9 and more if the pictures stopped as they
        # did before, after 0.3 s (one that stopped after 0.4 s would leave 5 to 6 and is not noticed here).
        self.assertLessEqual(max(abs(a - b) for a, b in zip(shown.boxes[0].box_xyxy, rest.boxes[0].box_xyxy)), 6)

    def test_the_picture_is_the_apps_look_of_the_boxes_that_are_said_to_be_in_it(self):
        from sightcircuit.hud.box_neon import draw_neon_boxes
        self.know(self.presenter(), "one", CUP)
        self.until(self.sent, "a picture")
        (_token, _first, shown, image), *_ = self.sent()
        self.assertEqual([(box.label, box.box_xyxy) for box in shown.boxes], [("cup", CUP)])
        self.assertTrue((image == draw_neon_boxes(shown.boxes, CONFIG)).all())

    def test_a_name_has_the_strength_of_its_match_after_it_when_that_is_asked_for(self):
        from sightcircuit.hud import box_neon
        self.know(self.presenter(strength=True), "one", CUP)
        self.until(self.sent, "a picture")
        (_token, _first, shown, image), *_ = self.sent()
        self.assertEqual((shown.boxes[0].label, shown.strengths), ("cup", (95,)))
        placed = box_neon.neon_layout(shown.boxes, CONFIG, (), (95,))
        self.assertEqual(placed[0].text, "cup 95%")
        self.assertTrue((image == box_neon.painted(placed, CONFIG)).all())

    def test_each_name_has_its_own_number_and_a_new_number_or_name_makes_a_picture(self):
        from sightcircuit.hud import box_neon
        presenter, drawn, real = self.presenter(strength=True), [], box_neon.neon_layout
        tv, taken = (300, 60, 460, 160), time.monotonic_ns()

        def look(number, *found):
            """One result; its pictures were taken an eighth of a second apart, whenever this runs."""
            before = len(self.sent())
            presenter.result([PanelBox(name, score, rect) for name, score, rect in found],
                             taken + number * 125_000_000, None, number)
            time.sleep(0.05)
            return self.sent()[before:]
        with mock.patch.object(box_neon, "neon_layout", side_effect=lambda *a: drawn.append(real(*a)) or drawn[-1]):
            for number in range(1, 4):
                look(number, ("tv", 0.66, tv), ("cup", 0.92, CUP))
            self.until(self.sent, "a picture")
            self.assertEqual({box.text for box in drawn[-1]}, {"tv 66%", "cup 92%"})
            # Nothing moves, and the match gets weaker: the pictures are those of the new numbers, and of the age alone.
            numbers = [self.sent()[-1][2].strengths]
            for number in range(4, 20):
                for _token, _first, shown, _image in look(number, ("tv", 0.66, tv), ("cup", 0.52, CUP)):
                    numbers.append(shown.strengths)
            standing = presenter.glide.standing(time.monotonic_ns())
            self.assertEqual(numbers[-1], standing.strengths)
            self.assertGreaterEqual(len(set(numbers)), 3)
            # Another name for the cup: it is drawn with the result that brings it.
            for number in range(20, 36):
                pictures = look(number, ("tv", 0.66, tv), ("bowl", 0.9, CUP))
                if "bowl" in [box.label for box in presenter.glide.standing(time.monotonic_ns()).boxes]:
                    break
            self.assertEqual([sorted(box.label for box in shown.boxes) for _token, _first, shown, _image in pictures[:1]],
                             [["bowl", "tv"]])
        self.assertEqual(self.failures, [])

    def test_what_was_not_handed_on_is_drawn_again_though_nothing_has_changed(self):
        answers = [False, False, None]
        presenter = self.presenter(pictures_per_second=50, send=lambda image, shown, token, first: (
            self.note("sent", token, first, shown, image), answers.pop(0) if answers else None)[1])
        self.know(presenter, "one", CUP)
        self.until(lambda: len(self.sent()) >= 3, "the picture that was handed on")
        time.sleep(0.2)
        self.assertEqual([entry[:2] for entry in self.sent()], [("one", True), ("one", False), ("one", False)])
        self.assertEqual(len({entry[2].boxes for entry in self.sent()}), 1)  # The same boxes each time.

    def test_an_empty_panel_that_was_overtaken_is_still_taken_down(self):
        # Between the look that nothing is left and the taking down another result comes, which shows nothing either.
        presenter = self.presenter(start=False)
        self.know(presenter, "one", CUP)
        presenter.up, glide = True, presenter.glide
        now = time.monotonic_ns()
        glide.picture(now)
        glide.clear()
        empty, turn = glide.picture(now), presenter.turn
        self.assertEqual(empty.boxes, ())
        presenter.turn += 1
        presenter._present(empty, turn, "one", True)
        self.assertEqual((self.done, presenter.up), ([], True))
        again = glide.picture(now)
        self.assertIsNotNone(again)  # Asked again it says so again, though nothing has changed since.
        presenter._present(again, presenter.turn, "two", True)
        self.assertEqual(([entry[1] for entry in self.done], presenter.up), (["down"], False))

    def test_a_name_stays_on_its_side_of_the_box_from_picture_to_picture(self):
        from sightcircuit.hud import box_neon
        presenter, places, real = self.presenter(), [], box_neon.neon_layout
        with mock.patch.object(box_neon, "neon_layout", side_effect=lambda *a: places.append(real(*a)) or places[-1]):
            self.see(presenter, "first look", (200, 24, 300, 104))
            for top in (24, 6, 24, 48):  # At 6 there is no room above; once below, the name stays there.
                for _ in range(4):
                    self.see(presenter, top, (200, top, 300, top + 80))
                    time.sleep(0.12)
                self.until(lambda: self.sent() and self.sent()[-1][0] == top, "its picture")
                # A box may rest 2 pixels from its thing, and the picture that is up may be 2 more from the box (``SEEN_PX``).
                self.assertLessEqual(abs(self.sent()[-1][2].boxes[0].box_xyxy[1] - top), 4)
        self.assertEqual([place[0].placement for place in places],
                         sorted((place[0].placement for place in places), key=("above", "below").index))
        self.assertEqual((places[0][0].placement, places[-1][0].placement), ("above", "below"))

    def test_of_two_boxes_about_as_large_the_same_one_is_in_front_from_picture_to_picture(self):
        from sightcircuit.hud import box_neon
        from sightcircuit.hud.box_glide import Shown, Thing
        presenter, orders, real = self.presenter(start=False), [], box_neon.painted
        cup, now = PanelBox("cup", 0.95, CUP), time.monotonic_ns()
        things = Thing(cup, now), Thing(PanelBox("bowl", 0.95, CUP), now)
        with mock.patch.object(box_neon, "painted", side_effect=lambda placed, *rest: orders.append(
                [placed[index].text for index in box_neon.back_to_front(placed)]) or real(placed, *rest)):
            # The bowl is a little smaller than the cup, then a little larger; and at last by more than a tenth.
            for wide in (78, 83, 77, 84, 90):
                bowl = PanelBox("bowl", 0.95, (140, 150, 140 + wide, 250))
                presenter._present(Shown((cup, bowl), things, now, ((1.0, 1.0),) * 2, ()), presenter.turn, wide, True)
        self.assertEqual(orders, [["cup", "bowl"]] * 4 + [["bowl", "cup"]])

    def test_when_nothing_is_left_to_show_the_panel_is_taken_down_once(self):
        presenter = self.presenter()
        self.assertEqual(self.see(presenter, 0), ())  # Nothing was up: nothing is taken down.
        for token in range(1, 6):
            self.see(presenter, token, CUP)
        self.until(self.sent, "a picture")
        while self.see(presenter, "empty"):
            time.sleep(0.05)
        self.until(lambda: self.done[-1][1] == "down", "the panel to go")
        for _ in range(3):
            self.see(presenter, "still empty")
        time.sleep(0.1)
        self.assertEqual([entry[1] for entry in self.done].count("down"), 1)
        self.know(presenter, "again", CUP)
        self.until(lambda: self.done[-1][2:4] == ("again", True), "the next picture")

    def slowly(self, draws="painted"):
        """Drawing that waits to be let go: ``(drawing, go)`` events."""
        from sightcircuit.hud import box_neon
        drawing, go, real = threading.Event(), threading.Event(), getattr(box_neon, draws)

        def painted(*arguments):
            drawing.set()
            self.assertTrue(go.wait(WAIT))
            return real(*arguments)
        patched = mock.patch.object(box_neon, draws, side_effect=painted)
        patched.start()
        self.addCleanup(patched.stop)
        self.addCleanup(go.set)
        return drawing, go

    def test_a_picture_that_was_being_drawn_when_everything_was_cleared_is_never_sent(self):
        drawing, go = self.slowly()
        presenter = self.presenter()
        self.know(presenter, "old", CUP)
        self.assertTrue(drawing.wait(WAIT))
        presenter.clear()
        go.set()
        time.sleep(0.2)
        self.assertEqual(self.done, [])
        self.know(presenter, "new", CUP)
        self.until(self.sent, "the next result's picture")
        self.assertEqual({entry[0] for entry in self.sent()}, {"new"})

    def test_a_picture_overtaken_by_the_next_result_is_dropped_for_that_ones(self):
        drawing, go = self.slowly()
        presenter = self.presenter()
        self.know(presenter, "old", CUP)
        self.assertTrue(drawing.wait(WAIT))
        self.see(presenter, "new", CUP)
        go.set()
        self.until(self.sent, "a picture")
        self.assertEqual(self.sent()[0][:2], ("new", True))

    def test_a_clearing_waits_for_the_picture_that_is_being_sent_and_nothing_follows_it(self):
        sending, go = threading.Event(), threading.Event()
        self.addCleanup(go.set)

        def send(image, shown, token, first):
            sending.set()
            self.assertTrue(go.wait(WAIT))
            self.note("sent", token, first, shown, image)
        presenter = self.presenter(send=send)
        self.know(presenter, "old", CUP)
        self.assertTrue(sending.wait(WAIT))
        clearing = threading.Thread(target=presenter.clear)
        clearing.start()
        clearing.join(0.2)
        self.assertTrue(clearing.is_alive())  # Whoever cleared may take the panel down now: a picture would bring it back.
        go.set()
        clearing.join(WAIT)
        self.assertEqual((clearing.is_alive(), len(self.sent())), (False, 1))
        time.sleep(0.4)
        self.assertEqual([entry[1] for entry in self.done], ["sent", "down"])

    @unittest.skipUnless(CV2, "OpenCV is required to read a picture's movement")
    def test_the_boxes_go_with_the_cameras_picture_each_way_by_its_own_measure(self):
        # What is in the picture goes a tenth of it to the right and a twentieth up. On the panel, 512 by 512, the picture
        # is stretched by 1.5 across and 2 down (the wearer's alignment), and so is every movement in it.
        import cv2
        import numpy as np
        from sightcircuit.hud.box_glide import PictureShift
        noise = np.random.default_rng(7).integers(0, 256, (200, 200, 3), np.uint8)
        scene = cv2.GaussianBlur(cv2.resize(noise, (1200, 1200), interpolation=cv2.INTER_CUBIC), (0, 0), 3)
        before, after = (PictureShift.small(np.ascontiguousarray(scene[300 + y:800 + y, 300 - x:800 - x])) for x, y in ((0, 0), (50, 25)))
        presenter, taken = self.presenter(start=False, scale=(1.5, 2.0)), time.monotonic_ns()
        cup = [PanelBox("cup", 0.95, CUP)]
        for step, (boxes, small) in enumerate(((cup, before), (cup, before), ([], after))):
            presenter.result(boxes, taken + step * 125_000_000, small, step)
        (thing,) = presenter.glide.things
        for side, was, by in zip(thing.rect, CUP, (76.8, -51.2) * 2):
            self.assertAlmostEqual(side, was + by, delta=2.5)
        # Of the camera's picture nothing outlives a clearing (the headset taken off, the end) or the stop.
        self.assertIsNotNone(presenter.shift.last)
        presenter.clear()
        self.assertIsNone(presenter.shift.last)
        presenter.result(cup, time.monotonic_ns(), after, "again")
        presenter.stop()
        self.assertIsNone(presenter.shift.last)

    def test_after_the_stop_nothing_is_sent_and_a_failure_is_told_once_and_ends_it(self):
        drawing, go = self.slowly()
        presenter = self.presenter()
        self.know(presenter, "old", CUP)
        self.assertTrue(drawing.wait(WAIT))
        threading.Timer(0.1, go.set).start()
        self.assertTrue(presenter.stop())  # It waits for the drawing in hand,
        self.see(presenter, "late", CUP)
        self.assertEqual(self.done, [])  # which is not sent any more.

        def broken(*_arguments):
            raise RuntimeError("no_display_path")
        presenter = self.presenter(send=broken)
        self.know(presenter, "one", CUP)
        self.until(lambda: self.failures, "the failure")
        presenter.thread.join(WAIT)
        self.see(presenter, "two", CUP)
        self.assertEqual(([str(error) for error in self.failures], presenter.thread.is_alive()), (["no_display_path"], False))
        self.assertTrue(presenter.stop())
        self.assertTrue(self.presenter(start=False).stop())  # One that was never started has nothing to end.


@unittest.skipUnless(NUMPY, "NumPy is required to draw")
class APanelEachTests(PresenterTests):
    """The same thread where each box has a panel of its own (item L51): it hands on places, and pictures only where needed."""

    for name in [name for name in dir(PresenterTests) if name.startswith("test_")]:
        locals()[name] = None  # Those are about whole pictures.

    def each(self, answers=(), **options):
        """A presenter whose hand-overs are answered as ``answers`` say, and then with True."""
        answers = list(answers)

        def send(boxes, shown, token, first):
            answer = answers.pop(0) if answers else True
            self.note("sent", token, first, shown, boxes, answer)
            return answer
        presenter = self.presenter(start=False, send=send, **options)
        presenter.by_box()
        presenter.start()
        return presenter

    def boxes(self):
        """Of every hand-over: the result's token, whether it was the result's own, which boxes had a picture, and the answer."""
        return [(token, first, [box.image is not None for box in boxes], answer) for token, first, _shown, boxes, answer in self.sent()]

    def test_a_box_gets_its_picture_once_and_every_result_gives_it_its_place(self):
        presenter = self.each()
        self.assertEqual((presenter.glide.room, presenter.glide.apart), (True, True))
        for token in range(4):
            self.see(presenter, token, CUP)
            self.until(lambda: token == 0 or self.sent() and self.sent()[-1][0] == token, token)
        self.assertEqual(self.boxes(), [(1, True, [True], True), (2, True, [False], True), (3, True, [False], True)])
        self.assertEqual((len(self.milliseconds), presenter.panels.pictures), (1, 1))
        from sightcircuit.hud.box_glide import PictureShift
        with mock.patch.object(PictureShift, "since_last", return_value=(0.0, 0.0)):  # The cup has moved, and nothing else.
            presenter.result([PanelBox("cup", 0.95, moved(CUP, 40))], time.monotonic_ns(), object(), 4)
        self.until(lambda: len(self.sent()) > 6, "the glide")  # Places between the results, and no picture.
        lefts = [boxes[0].rect[0] for token, _first, _shown, boxes, _answer in self.sent() if token == 4]
        self.assertEqual((lefts, len(set(lefts))), (sorted(lefts), len(lefts)))
        self.assertTrue(any(left != round(left) for left in lefts))  # And not in whole pixels.
        self.assertEqual([entry[1:] for entry in self.boxes()[3:5]], [(True, [False], True), (False, [False], True)])
        self.assertEqual(self.failures, [])

    def test_what_could_not_be_handed_on_yet_is_handed_on_a_moment_later_as_the_results_own(self):
        presenter = self.each(answers=(None, None, True))
        with mock.patch.object(presenter.panels, "boxes", side_effect=presenter.panels.boxes) as made:
            self.know(presenter, "new", CUP)
            self.until(lambda: len(self.sent()) == 3, "the third try")
            tries = [call.args[2] for call in made.call_args_list][-3:]
        self.assertEqual(self.boxes(), [("new", True, [True], None), ("new", True, [True], None), ("new", True, [True], True)])
        self.assertTrue(all(b - a >= presenter.period_ns for a, b in zip(tries, tries[1:])), tries)  # Not at once, again and again.
        self.see(presenter, "next", CUP)
        self.until(lambda: self.sent()[-1][0] == "next", "the next result")
        self.assertEqual(self.boxes()[-1], ("next", True, [False], True))

    def test_when_something_was_lost_every_box_gets_a_picture_again(self):
        presenter = self.each()
        self.know(presenter, 1, CUP)
        self.until(self.sent, "the first")
        presenter.lost = True
        self.see(presenter, 2, CUP)
        self.until(lambda: len(self.sent()) == 2, "the second")
        self.see(presenter, 3, CUP)
        self.until(lambda: len(self.sent()) == 3, "the third")
        self.assertEqual([entry[2] for entry in self.boxes()], [[True], [True], [False]])

    def test_when_nothing_is_left_the_panels_are_taken_down_and_what_comes_back_has_a_picture(self):
        presenter = self.each()
        self.know(presenter, 1, CUP)
        self.until(self.sent, "the first")
        presenter.clear()
        self.until(lambda: self.done[-1][1] == "down", "the taking down")
        self.know(presenter, 2, CUP)
        self.until(lambda: self.sent()[-1][0] == 2, "what comes back")
        self.assertEqual([(entry[0], entry[2]) for entry in self.boxes()], [(1, [True]), (2, [True])])
        self.assertEqual([entry[1] for entry in self.done], ["sent", "down", "sent"])

    def test_a_thing_whose_place_is_not_known_any_more_stays_and_the_deadline_is_by_when_it_was_seen(self):
        presenter = self.each()
        self.know(presenter, 1, CUP)
        self.until(self.sent, "the first")
        seen_ns = presenter.glide.things[0].seen_ns
        self.see(presenter, 2, (300, 300, 380, 400), name="bowl")  # Nobody says how far the head has turned.
        self.until(lambda: len(self.sent()) == 2, "the second")
        _token, _first, shown, (box,), _answer = self.sent()[-1]
        cup = presenter.glide.things[0]
        self.assertEqual((box.how, box.image, shown.seen_ns, shown.boxes, shown.waiting), (BOX_STAYS, None, seen_ns, (), (cup,)))
        # Also beside one that was seen since: nothing of it is up for longer than what was seen longest ago may be.
        bowl = type(cup)(PanelBox("bowl", 0.95, (300, 300, 380, 400)), seen_ns + 300_000_000)
        later = type(shown)((PanelBox("bowl", 0.95, (300, 300, 380, 400)),), (bowl,), bowl.seen_ns, ((1.0, 1.0),), ())
        both = presenter._with_waiting(later, {cup: None, bowl: None})
        self.assertEqual((both.seen_ns, both.waiting), (cup.seen_ns, (cup,)))

    def test_what_was_being_drawn_when_everything_was_cleared_or_ended_is_never_sent(self):
        for ends in (False, True):
            with self.subTest(ends=ends):
                self.done.clear()
                drawing, go = self.slowly("painted_alone")
                presenter = self.each()
                self.know(presenter, "old", CUP)
                self.assertTrue(drawing.wait(WAIT))
                if ends:
                    stopped = threading.Thread(target=presenter.stop)
                    stopped.start()
                    with presenter.wake:  # It is this that a stop notifies.
                        self.assertTrue(presenter.wake.wait_for(lambda: presenter.ended, WAIT))
                else:
                    presenter.clear()
                go.set()
                time.sleep(0.2)
                self.assertEqual(self.done, [])
                if ends:
                    stopped.join(WAIT)
                    self.assertFalse(stopped.is_alive() or presenter.thread.is_alive())
                else:
                    self.know(presenter, "new", CUP)
                    self.until(self.sent, "the next result's")
                    self.assertEqual([(entry[0], entry[2]) for entry in self.boxes()], [("new", [True])])

    def test_what_was_overtaken_by_the_next_result_is_dropped_for_that_ones_and_its_picture_drawn_again(self):
        drawing, go = self.slowly("painted_alone")
        presenter = self.each()
        self.know(presenter, "old", CUP)
        self.assertTrue(drawing.wait(WAIT))
        self.see(presenter, "new", CUP)
        go.set()
        self.until(self.sent, "what follows")
        self.assertEqual(self.boxes()[0], ("new", True, [True], True))


if __name__ == "__main__":
    unittest.main()
