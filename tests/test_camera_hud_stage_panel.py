"""The camera HUD stage on the box panel (work-order item B5): the strip's stage suite, run again with boxes.

``tests/test_camera_hud_stage.py`` is the stage's suite for the strip. Its
two classes are run here a second time with the stage built for
``head-fixed-box-panel-v1``: the same scripted detector, the same camera
stand-in, the validation bridge and the bridge's ``--fixed-hud`` mode on the
fake OpenVR runtime, every update the panel's 1,048,576 bytes. The
assertions are the strip's own, unedited: what is sent and when, the
deadline, the acknowledgements, the ledger, an empty result taking the tile
down, expiry, the end of a run, a dead bridge. That they hold is the
evidence that those are one code path for both layouts. Tests that are
about the strip's rows and arrows are replaced here by the panel's.

``GlidingStageTests`` and ``GlidingFixedHudStageTests`` run the stage as the
app does since work-order item L36: the boxes are drawn on a thread of their
own, also between one result and the next.

Nothing here is a device, a display or SteamVR, and no time is a Frame's.
"""
import math
import time
import unittest
from unittest import mock

from sightcircuit.hud.box_glide import HOLD_NS
from sightcircuit.hud.contract import BOX_PANEL_CONFIG
from tests import test_camera_hud_stage as strip

PANEL = BOX_PANEL_CONFIG
UPDATE_BYTES = PANEL.width_px * PANEL.height_px * 4


class PanelCase:
    """The strip's ``StageCase`` with the box panel: the layout, a neutral alignment, and the whole frame."""
    LAYOUT = PANEL

    @property
    def STAGE_OPTIONS(self):
        from sightcircuit.hud.boxes import Alignment
        return {"config": PANEL, "alignment": Alignment()}

    def expected_payload(self, result, mapping=None, alignment=None):
        """``(labels, rgba bytes)`` the stage must send for ``result``: the panel drawn from its boxes alone."""
        from sightcircuit.camera.region import Mapping
        from sightcircuit.hud.box_render import draw_boxes
        from sightcircuit.hud.boxes import Alignment, camera_boxes
        mapping = Mapping((64, 48), (0, 0, 64, 48), (64, 48), 0, (64, 48)) if mapping is None else mapping
        selection = camera_boxes(list(mapping.result(result).detections), mapping, PANEL, threshold=0.5,
                                 alignment=Alignment() if alignment is None else alignment)
        return tuple(dict.fromkeys(selection.labels)), draw_boxes(selection.boxes, PANEL).tobytes()

    def stage(self, *arguments, **options):
        from sightcircuit.camera.region import Mapping
        stage = super().stage(*arguments, **options)
        # For the tests that call the stage's hooks by hand, without a frame: the stand-in's 64 x 48 frame, whole.
        stage._mapping = Mapping((64, 48), (0, 0, 64, 48), (64, 48), 0, (64, 48))
        return stage


@unittest.skipUnless(strip.RUNNABLE, "Needs Linux, NumPy, OpenCV and scripts/build_overlay_bridge.sh")
class BoxPanelStageTests(PanelCase, strip.CameraHudStageTests):
    # The strip's rows, arrows and orientations: not the panel's. Its own drawing is tested below.
    test_names_only_rows_and_each_orientation_render = None
    # The strip's arrows and their orientation: the panel has neither, and applies the rotation itself.
    test_with_a_rotation_the_strips_arrows_stay_in_the_unturned_frame_unless_the_paired_orientation_is_given = None

    def test_boxes_are_drawn_where_the_mapping_puts_them_and_the_bytes_sent_are_the_renderers_alone(self):
        import numpy as np
        from sightcircuit.camera.region import FRAME_PIXELS
        from sightcircuit.hud import camera_stage
        from sightcircuit.hud.boxes import Alignment
        from sightcircuit.hud.contract import config_digest
        script = (("bottle", strip.LEFT), ("cup", strip.LOW))
        result = strip.DetectionResult(tuple(strip.Detection(label, 0.9, box) for label, box in script), 1.0)
        report = self.stage(strip.ScriptedDetector([script])).run()
        labels, expected = self.expected_payload(result)
        self.assertEqual((report["status"], report["reason"], labels), ("completed", "max_frames", ("bottle", "cup")))
        self.assertEqual(len(self.queued), 8)
        for item in self.queued:
            self.assertEqual((item["size"], len(item["rgba"]), item["token"]), ((512, 512), UPDATE_BYTES, labels))
            self.assertEqual(item["rgba"], expected)  # Drawn from the boxes alone: no pixel of a frame is in it.
        # Where the boxes are, by hand: a 64 x 48 frame on a 512 x 512 panel is 8 panel pixels a frame pixel
        # across and 10 2/3 down. LEFT is (1, 2, 30, 40) and LOW (24, 40, 40, 47), halves rounded up.
        image = np.frombuffer(expected, np.uint8).reshape(512, 512, 4)
        self.assertEqual(sorted(set(image[..., 3].ravel().tolist())), [0, 255])  # Binary alpha, as drawn.
        for (x0, y0, x1, y1) in ((8, 21, 240, 427), (192, 427, 320, 501)):
            self.assertTrue(image[y0 + 1, x0 + 1:x1 - 1, 3].all() and image[y0 + 1:y1 - 1, x0 + 1, 3].all())  # Outline.
        self.assertFalse(image[200:250, 60:180, 3].any())  # Inside the first box: transparent.
        self.assertEqual(report["config"], {
            "hud_config_id": "head-fixed-box-panel-v1", "hud_config_sha256": config_digest(PANEL), "tile_px": [512, 512],
            "rows": None, "max_boxes": 5, "box_look": "plain", "threshold": 0.5, "directions": None, "orientation": None,
            "alignment": {"scale_x": 1.0, "scale_y": 1.0, "offset_x": 0.0, "offset_y": 0.0, "turn": 0},
            "max_fps": 10.0, "max_frames": 0, "seconds": None, "max_display_age_ms": report["config"]["max_display_age_ms"],
            "keepalive_seconds": report["config"]["keepalive_seconds"], "update_bytes": 1_048_576,
            "pictures_per_second": 0, "glide": None, "box_sure": None, "box_strength": None})
        self.assertEqual((report["results"]["on_old_pictures"], report["results"]["old_in_a_row"]), (None, None))
        self.assertEqual(report["view"], {
            "region": {"x0": 0.0, "y0": 0.0, "x1": 1.0, "y1": 1.0}, "rotation": 0, "whole_frame": True, "prepared": True,
            "box_coordinate_space": FRAME_PIXELS, "source_space_px": [64, 48], "crop_native_xyxy": [0, 0, 64, 48],
            "resized_px": [64, 48], "geometry_constant": True, "invalid_detections": 0})
        # The boxes block: ``boxes_report`` of every counted result, summed, with what was sent beside what was
        # selected. Counts and format metadata only.
        boxes = report["boxes"]
        self.assertEqual((boxes["results_counted"], boxes["detections"], boxes["boxes_selected"], boxes["boxes_dropped"],
                          boxes["results_sent"], boxes["boxes_sent"]), (8, 16, 16, 0, 8, 16))
        self.assertEqual((boxes["boxes_sent_sure"], boxes["colour_changes"]), (None, None))  # Every box has one colour.
        self.assertEqual(tuple(boxes), camera_stage.BOXES_BLOCK)
        self.assertNotIn("boxes_shown", boxes)  # Named for what it counts: selected, and separately sent.
        # The one layout drawn as boxes is found by what it is, so no caller picks it by its place in the list.
        self.assertIs(camera_stage.box_layout(), PANEL)
        with mock.patch.object(camera_stage, "FIXED_LAYOUTS", (PANEL, strip.HUD_CONFIG, PANEL)), \
                self.assertRaisesRegex(ValueError, "camera_hud_box_layout_not_unique"):
            camera_stage.box_layout()
        self.assertEqual((boxes["layout_id"], boxes["panel_px"], boxes["max_boxes"], boxes["alignment_neutral"],
                          boxes["source_space_px"], boxes["region_crop_native_xyxy"], boxes["region_rotation"],
                          set(boxes["dropped"].values())),
                         ("head-fixed-box-panel-v1", [512, 512], 5, True, [64, 48], [0, 0, 64, 48], 0, {0}))
        self.assertEqual([(row["label"], row["spells"]) for row in report["labels"]["rows"]], [("bottle", 1), ("cup", 1)])
        # This side's steps, timed for every result drawn and, for pack and queue, every result sent.
        steps = report["steps_ms"]
        self.assertEqual([steps[name]["count"] for name in ("map", "select", "draw", "pack", "queue")], [8] * 5)
        self.assertEqual((steps["unit"], steps["clock"]), ("ms", "host_perf_counter"))
        self.assertEqual(report["frames"]["acknowledged_presented"], 8)
        self.assert_both_children_closed(report)
        self.assert_no_gate_opened(report)
        # The alignment is applied: other numbers put the same boxes elsewhere, and the report states them.
        aligned = Alignment(scale_x=0.5, scale_y=0.75, offset_x=0.1, offset_y=-0.05, turn=90)
        report = self.stage(strip.ScriptedDetector([script]), limits=self.TWO, scenario="end:max_frames",
                            alignment=aligned).run()
        _, turned = self.expected_payload(result, alignment=aligned)
        self.assertEqual([item["rgba"] == turned for item in self.queued], [True, True])
        self.assertNotEqual(turned, expected)
        self.assertEqual((report["config"]["alignment"], report["boxes"]["alignment"], report["boxes"]["alignment_neutral"]),
                         (aligned.report(), aligned.report(), False))

    def test_in_the_apps_look_the_same_boxes_are_sent_as_the_neon_renderer_draws_them_and_the_report_says_so(self):
        import numpy as np
        from sightcircuit.hud import box_neon, camera_stage
        from sightcircuit.hud.boxes import camera_boxes
        script = (("tvmonitor", strip.LEFT), ("cup", strip.LOW))
        box_neon.letter.cache_clear()
        stage = self.stage(strip.ScriptedDetector([script]), limits=self.TWO, scenario="end:max_frames", box_look="neon")
        report = stage.run()
        result = strip.DetectionResult(tuple(strip.Detection(label, 0.9, box) for label, box in script), 1.0)
        boxes = camera_boxes(list(stage._mapping.result(result).detections), stage._mapping, PANEL, threshold=0.5,
                             alignment=self.STAGE_OPTIONS["alignment"]).boxes
        expected = box_neon.draw_neon_boxes(camera_stage.plain_names(boxes), PANEL).tobytes()
        self.assertEqual([item["rgba"] == expected for item in self.queued], [True, True])
        self.assertTrue(np.isin(np.frombuffer(expected, np.uint8)[3::4], (0, 255)).all())
        self.assertEqual([(row["label"], row["spells"]) for row in report["labels"]["rows"]], [("cup", 1), ("tvmonitor", 1)])
        self.assertEqual((report["status"], report["config"]["box_look"]), ("completed", "neon"))
        # Every letter was drawn, not only those of the two names, so that no name's first box waits for its own;
        # the next test holds that it is done before anything is launched.
        self.assertEqual(box_neon.letter.cache_info().currsize, len(box_neon.LETTERS))
        for look in ("Neon", None, "", b"neon"):
            with self.assertRaisesRegex(ValueError, "camera_hud_box_look_invalid"):
                self.stage(strip.ScriptedDetector([script]), box_look=look)

    def test_letters_that_cannot_be_drawn_end_the_run_by_name_before_anything_is_launched(self):
        from sightcircuit.hud import box_neon
        with mock.patch.object(box_neon, "prepare", side_effect=RuntimeError("letters_broken")) as prepare:
            report = self.stage(box_look="neon").run()
        prepare.assert_called_once_with()
        self.assertEqual((report["status"], report["reason"]), ("error", "camera_path_prime_failed"))
        self.assert_nothing_was_launched(self.the_stage, report)

    def test_a_result_with_no_box_to_show_takes_the_panel_down_and_sends_nothing_as_no_rows_does(self):
        # The strip's rule, kept: a result with nothing to show takes the tile down at once with a hide request
        # and no frame is sent; an all-transparent megabyte is never uploaded. Whatever leaves a result without
        # a box counts: no detection, a score under the threshold, more than the cap. Each is counted under its reason.
        from sightcircuit.camera.region import Region
        inside = ("bottle", (26, 18, 38, 30))
        many = tuple((f"box{index}", (20 + index, 16 + index, 30 + index, 26 + index)) for index in range(7))

        class Scores(strip.ScriptedDetector):
            def detect(self, image, threshold):
                result = super().detect(image, threshold)
                call = len(self.called_ns)
                return result if call != 3 else strip.DetectionResult(
                    tuple(strip.Detection(item.label, 0.2, item.box_xyxy) for item in result.detections), 1.0)

        detector = Scores([(inside,), (), (inside,), (inside,), many, (inside,)])
        report = self.stage(detector, limits={"fps": 5, "max_seconds": 5, "max_frames": 6}).run()
        self.assertEqual((report["status"], [item["frame_id"] for item in self.queued]), ("completed", [1, 4, 5, 6]))
        self.assertEqual((report["results"]["results_with_rows"], report["results"]["results_without_rows"]), (4, 2))
        self.assertEqual([event for event, _ in self.packets],
                         ["frame_sent", "taken_down", "frame_sent", "shown", "frame_sent", "frame_sent", "taken_down"])
        self.assertTrue(all(len(item["rgba"]) == UPDATE_BYTES and any(item["rgba"]) for item in self.queued))
        boxes = report["boxes"]
        self.assertEqual((boxes["results_counted"], boxes["detections"], boxes["boxes_selected"], boxes["boxes_dropped"],
                          boxes["results_sent"], boxes["boxes_sent"]), (6, 11, 8, 3, 4, 8))
        self.assertEqual({name: count for name, count in boxes["dropped"].items() if count},
                         {"below_threshold": 1, "over_cap": 2})
        self.assertEqual(len(self.queued[2]["token"]), 5)  # The cap: five of the seven.
        self.assert_both_children_closed(report)
        # Through a region with no detection at all: the same rule, and the block still states the region.
        centre = Region(0.25, 0.25, 0.75, 0.75)
        report = self.stage(strip.ScriptedDetector([()]), limits=self.TWO, scenario="end:max_frames", region=centre).run()
        self.assertEqual((self.queued, report["results"]["results_without_rows"], report["boxes"]["detections"],
                          report["bridge"]["take_downs"], report["frames"]["sent"]), ([], 2, 0, 1, 0))  # One hide.
        self.assertEqual((report["boxes"]["results_counted"], report["boxes"]["region_crop_native_xyxy"]),
                         (2, [16, 12, 48, 36]))


class Moving(strip.ScriptedDetector):
    """A bottle that goes a little to the right with every call, and for some calls a cup beside it."""
    def __init__(self, cup_in=(), score=0.9, step=2, **options):
        super().__init__(**options)
        self.cup_in, self.score, self.step = cup_in, score, step

    def detect(self, image, threshold):
        super().detect(image, threshold)
        call = len(self.called_ns)
        found = [strip.Detection("bottle", 0.9, (self.step * call, 6, self.step * call + 16, 40))]
        if call in self.cup_in:
            found.append(strip.Detection("cup", self.score, (50, 30, 62, 46)))
        return strip.DetectionResult(tuple(item for item in found if item.confidence >= threshold), 1.0)


class GlidingCase(PanelCase):
    """The panel in the app's look, its boxes gliding: up to 30 pictures a second while something moves."""
    @property
    def STAGE_OPTIONS(self):
        return {**super().STAGE_OPTIONS, "box_look": "neon", "pictures_per_second": 30}

    # A run of eight results, and not of eight of the camera's pictures, of which a busy machine may skip some.
    EIGHT = {"limits": {"fps": 5, "max_seconds": 20, "max_frames": 100}, "max_frames": 8}

    def setUp(self):
        super().setUp()
        # The stand-in camera's pictures have nothing to do with the scripted things: no movement is read from them.
        from sightcircuit.hud.box_glide import PictureShift
        self.still = mock.patch.object(PictureShift, "since_last", return_value=None)
        self.still.start()
        self.addCleanup(self.still.stop)

    def results(self):
        """The pictures handed over, by the camera frame they show: ``{sequence: [each picture's number]}``."""
        found = {}
        for item in self.queued:
            sequence, number = divmod(item["frame_id"], 64)
            found.setdefault(sequence, []).append(number)
        return found

    def own(self):
        """How many results had a picture of their own, drawn as they came. The others changed nothing that could be seen,
        and a picture was up that had not stood for long (item L48)."""
        return sum(0 in numbers for numbers in self.results().values())

    def sent(self):
        """The identities of the pictures that went to the bridge: all that were handed over, but for the few that on a
        busy machine still waited to be written when the next came and took their place, or when the panel went."""
        lost = self.named("frame_not_sent")
        self.assertLessEqual({fields["reason"] for fields in lost}, {"replaced_before_send", "taken_down_before_send"})
        self.assertLess(len(lost), 5)
        return [item["frame_id"] for item in self.queued if item["frame_id"] not in {fields["frame_id"] for fields in lost}]

    def stands(self, sequence, last):
        """Whether what was last seen in the camera frame ``last`` is still up with the result of ``sequence``, by the time
        between the two pictures (the frames of a busy machine's stand-in camera come late)."""
        observed = {frame.sequence: frame.observed_ns for frame in self.frames}
        return observed[sequence] - observed[last] <= HOLD_NS

    def assert_glided_deadlines_within_the_cap(self):
        observed = {frame.sequence: frame.observed_ns for frame in self.frames}
        ids = [item["frame_id"] for item in self.queued]
        self.assertEqual(ids, sorted(set(ids)))
        for item in self.queued:
            self.assertEqual(item["observed_ns"], observed[item["frame_id"] // 64])
            self.assertLess(item["at_ns"], item["expires_ns"])
            self.assertLessEqual(item["expires_ns"] - item["observed_ns"], strip.MAX_DISPLAY_AGE_NS)
        for numbers in self.results().values():
            self.assertEqual(numbers, list(range(numbers[0], numbers[0] + len(numbers))))


@unittest.skipUnless(strip.RUNNABLE, "Needs Linux, NumPy, OpenCV and scripts/build_overlay_bridge.sh")
class GlidingStageTests(GlidingCase, strip.StageCase):
    # How a run ends with a bridge that dies is one code path, and these two are the strip's own tests of it.
    test_a_bridge_that_dies_ends_the_run_as_an_error_and_the_helper_is_stopped = (
        strip.CameraHudStageTests.test_a_bridge_that_dies_ends_the_run_as_an_error_and_the_helper_is_stopped)
    test_a_bridge_that_dies_stops_the_helper_at_once_even_while_the_detector_is_busy = (
        strip.CameraHudStageTests.test_a_bridge_that_dies_stops_the_helper_at_once_even_while_the_detector_is_busy)

    def test_while_a_thing_moves_pictures_are_drawn_between_the_results_and_the_report_tells_them_apart(self):
        from sightcircuit.hud.camera_stage import CameraHudStage
        handed, send = [], CameraHudStage._send_glided

        def noted(stage, *picture):
            handed.append(picture[-1])
            return send(stage, *picture)
        with mock.patch.object(CameraHudStage, "_send_glided", noted):
            report = self.stage(Moving()).run()
        self.assertEqual((report["status"], report["reason"]), ("completed", "max_frames"))
        results = self.results()
        # A box comes up with the second result that finds its thing: the first of the eight shows nothing.
        self.assertEqual((sorted(results), results[2][0]), (list(range(2, 9)), 0))
        own, between = self.own(), sum(len(numbers) for numbers in results.values()) - self.own()
        self.assertTrue(2 <= own <= 7, results)
        self.assertGreater(between, 12)  # A box that moves 16 panel pixels a result takes a few steps for each.
        self.assert_glided_deadlines_within_the_cap()
        self.assertEqual({item["token"] for item in self.queued}, {("bottle",)})
        # What the report counts: every picture, how many of them lay between results, and each result once.
        sent = self.sent()
        self.assertEqual((report["frames"]["submitted"], report["frames"]["between"], report["frames"]["acknowledged_presented"],
                          report["frames"]["unacknowledged"]), (own + between, between, len(sent), 0))
        self.assertEqual(report["frames"]["repeated"], 0)  # None is drawn that looks as the one before.
        self.assertEqual([report["results"][name] for name in ("results", "results_with_rows", "results_without_rows")], [8, 7, 1])
        self.assertEqual((report["boxes"]["results_counted"], report["boxes"]["results_sent"], report["boxes"]["boxes_sent"]), (8, own, own))
        # The ages are the results' own: a picture between two of them shows an older observation on purpose.
        for name in ("output_age_ms", "capture_to_display_age_ms"):
            self.assertEqual(report["timings"][name]["count"], sum(frame_id % 64 == 0 for frame_id in sent), name)
        self.assertEqual(report["timings"]["capture_to_display_age_ms"]["frames_without_acknowledgement"], 0)
        self.assertEqual(report["timings"]["processing_ms"]["to"], "boxes_selected")
        # Every picture the presenter hands over is sent. On a busy machine the next result can come while one is still
        # being drawn, one for each result at most: that one is not handed over (its own tests hold it to that).
        steps = {name: report["steps_ms"][name]["count"] for name in ("select", "draw", "pack")}
        self.assertEqual((steps["select"], steps["pack"], len(handed)), (8, own + between, own + between))
        self.assertTrue(0 <= steps["draw"] - len(handed) <= 8, steps)
        self.assertEqual((report["config"]["pictures_per_second"], report["config"]["glide"], report["config"]["threshold"],
                          report["boxes"]["threshold"]), (30, 1.0, 0.5, 0.3))
        self.assertEqual((report["identities"]["frame_identity"], report["identities"]["first_frame_id"]),
                         ("camera_frame_sequence_x64_plus_picture", 2 * 64))
        self.assertEqual([(row["label"], row["spells"]) for row in report["labels"]["rows"]], [("bottle", 1)])
        self.assert_both_children_closed(report)
        self.assert_no_gate_opened(report)

    def test_a_still_things_picture_is_sent_again_only_to_renew_it_and_the_report_counts_that(self):
        report = self.stage(Moving(step=0)).run()
        self.assertEqual((report["status"], report["results"]["results_with_rows"]), ("completed", 7))
        pictures = [item["rgba"] for item in self.queued]
        again = sum(one == before for before, one in zip(pictures, pictures[1:]))
        # Eight results in a second and a half: the first picture, and one about every half second after it.
        self.assertEqual((again, report["frames"]["submitted"]), (len(pictures) - 1, len(pictures)))
        self.assertTrue(1 <= again <= 6, again)  # Three on a machine that keeps the pace.
        self.assertEqual((report["frames"]["repeated"], report["frames"]["between"]), (again, 0))

    def test_every_picture_is_what_its_boxes_look_like_and_nothing_of_the_cameras(self):
        # With the movement read from the camera's pictures, as on the headset: two numbers are all that comes of them.
        from sightcircuit.hud import box_neon
        from sightcircuit.hud.camera_stage import CameraHudStage, plain_names
        self.still.stop()
        send = CameraHudStage._send_glided

        def noted(stage, image, shown, result, first):
            self.assertEqual(len(shown.strengths), len(shown.boxes) if stage.box_strength else 0)
            again = box_neon.neon_layout(plain_names(shown.boxes), PANEL, [thing.stood for thing in shown.things], shown.strengths)
            texts.update(box.text for box in again)
            made.append((image.tobytes(), box_neon.painted(again, PANEL, shown.lights).tobytes()))
            lights.update(shown.lights)
            return send(stage, image, shown, result, first)
        for scores, colours, strength in ((None, {1.0}, False), ((0.6, 0.75), {1.0}, True),
                                          ((0.92, 0.99), {0.0}, False)):  # The bottle's is 0.9.
            with self.subTest(scores=scores):
                made, lights, texts = [], set(), set()
                with mock.patch.object(CameraHudStage, "_send_glided", noted):
                    report = self.stage(Moving(), box_sure=scores, box_strength=strength).run()
                self.assertEqual((report["status"], report["config"]["box_sure"], report["config"]["box_strength"]),
                                 ("completed", scores and dict(zip(("unsure_under", "sure_from"), scores)), strength))
                self.assertEqual({sure for sure, _there in lights}, colours)
                self.assertEqual(texts, {"bottle 90%" if strength else "bottle"})
                # The report and the bridge's lines know the name alone.
                self.assertEqual([row["label"] for row in report["labels"]["rows"]], ["bottle"])
                self.check_made(made)
                sent = report["boxes"]["boxes_sent"]
                self.assertEqual((report["boxes"]["boxes_sent_sure"], report["boxes"]["colour_changes"]),
                                 (None, None) if scores is None else (sent if 1.0 in colours else 0, 0))

    def test_the_report_says_how_many_boxes_were_sure_and_how_often_one_changed_its_colour(self):
        class Fading(Moving):
            """The bottle is found well at first, and then less and less well."""
            def detect(self, image, threshold):
                result = super().detect(image, threshold)
                score = 0.9 if len(self.called_ns) < 5 else 0.32
                return strip.DetectionResult(tuple(strip.Detection(item.label, score, item.box_xyxy) if item.label == "bottle"
                                                   else item for item in result.detections), 1.0)
        report = self.stage(Fading(cup_in=range(1, 9), score=0.7), box_sure=(0.6, 0.75),
                            limits={"fps": 5, "max_seconds": 6, "max_frames": 8}).run()
        boxes = report["boxes"]
        self.assertEqual((report["status"], [row["label"] for row in report["labels"]["rows"]]), ("completed", ["bottle", "cup"]))
        own = self.own()
        self.assertEqual((boxes["results_sent"], boxes["boxes_sent"], boxes["colour_changes"]), (own, 2 * own, 1))  # The bottle's one,
        self.assertTrue(0 < boxes["boxes_sent_sure"] < own, boxes)  # which was sure until then; the cup never was.

    def check_made(self, made):
        self.assertGreater(len(made), 8)
        self.assertTrue(all(drawn == boxes_alone for drawn, boxes_alone in made))
        self.assertEqual(len(self.queued), len(made))  # What differs is not printed: a megabyte a picture.
        self.assertTrue(all(item["rgba"] == drawn for item, (drawn, _) in zip(self.queued, made)))

    def test_with_a_turned_panel_the_cameras_movement_is_not_read(self):
        from sightcircuit.hud.box_glide import PictureShift
        from sightcircuit.hud.boxes import Alignment
        with mock.patch.object(PictureShift, "small", side_effect=AssertionError("read")):  # Until eight results, whatever
            report = self.stage(Moving(), alignment=Alignment(turn=90), **self.EIGHT).run()  # a busy machine skips of the camera's.
        self.assertEqual((report["status"], report["results"]["results_with_rows"]), ("completed", 7))
        self.assertIsNone(report["results"]["on_old_pictures"])  # Nothing was compared: no count, and not a nought.

    def test_the_report_says_whether_the_cameras_pictures_went_on_and_how_far_they_moved(self):
        import numpy as np
        from sightcircuit.hud.box_glide import PictureShift
        from sightcircuit.hud.camera_stage import CameraHudStage
        self.still.stop()
        small = [np.full((128, 128), shade, np.float32) for shade in (10, 20, 20, 10, 30, 40, 40, 40)]
        real, moved = PictureShift.since_last, iter((None, (0.0, 0.0), (0.0005, 0.0), (0.03, 0.04), None, (0.0, -0.002), (0.0, 0.0), None))

        def scripted(shift, picture):  # It counts as it does; how far the picture moved is written here.
            real(shift, picture)
            return next(moved)
        with mock.patch.object(CameraHudStage, "_grey", side_effect=small), mock.patch.object(PictureShift, "since_last", scripted):
            stage = self.stage(Moving(), **self.EIGHT)
            with mock.patch.object(stage, "prime", return_value=0.0):
                report = stage.run()
        self.assertEqual((report["status"], report["results"]["results"]), ("completed", 8))
        self.assertEqual((report["results"]["on_old_pictures"], report["results"]["old_in_a_row"]), (4, 2))
        # In panel pixels: 0, 0.256, 25.6, 1.024 and 0.
        self.assertEqual(report["results"]["picture_moves"], {"read": 5, "still": 3, "p50_px": 0.3, "p95_px": 25.6})

    def test_a_picture_with_a_box_that_was_missed_stands_no_longer_than_that_boxs_own_second(self):
        self.stage(Moving(cup_in=(3, 4))).run()
        observed = {frame.sequence: frame.observed_ns for frame in self.frames}
        seen = {}
        for item in self.queued:
            seen.setdefault(item["frame_id"] // 64, set()).add((item["token"], item["expires_ns"] - strip.MAX_DISPLAY_AGE_NS))
        # The cup comes up with the fourth result; the fifth and the sixth miss it, the seventh takes it away (five a second).
        self.assertEqual({sequence: seen[sequence] for sequence in (4, 5, 6, 7)},
                         {sequence: {(("bottle", "cup"), observed[4]) if self.stands(sequence, 4) else (("bottle",), observed[sequence])}
                          for sequence in (4, 5, 6, 7)})
        self.assertEqual(seen[8], {(("bottle",), observed[8])})

    def test_a_clearing_forgets_every_thing_which_then_has_to_be_found_twice_again(self):
        report = self.stage(Moving(on_call={4: lambda: self.the_stage.clear()})).run()
        self.assertEqual((report["status"], sorted(self.results())), ("completed", [2, 3, 5, 6, 7, 8]))
        self.assertEqual(len(self.named("taken_down")), 2)  # By the clearing, and at the run's end.

    def test_pictures_are_numbered_within_their_own_camera_frame(self):
        from sightcircuit.hud.box_glide import Shown
        stage, sent, now = self.stage(), [], strip.time.monotonic_ns()
        with mock.patch.object(stage, "_send", side_effect=lambda frame_id, *_rest: sent.append(divmod(frame_id, 64)) or True):
            # The second result's own picture showed nothing and was not sent, nor was the fourth's.
            for sequence, first in ((1, True), (1, False), (1, False), (2, False), (2, False), (3, True), (4, False)):
                stage._send_glided(None, Shown((), (), now, (), ()), (sequence, now, now + 10**9), first)
        self.assertEqual(sent, [(1, 0), (1, 1), (1, 2), (2, 1), (2, 2), (3, 0), (4, 1)])

    def test_weaker_sightings_are_looked_at_but_never_everything_a_detector_has(self):
        for threshold, looks_from in ((0.5, 0.3), (0.3, 0.1), (0.2, 0.05), (0.05, 0.05), (0.02, 0.02), (0.0, 0.0)):
            self.assertAlmostEqual(self.stage(threshold=threshold).looks_from, looks_from)
            self.assertEqual(self.stage(threshold=threshold, pictures_per_second=0).looks_from, threshold)

    def test_a_name_found_once_is_never_shown_and_what_was_found_is_still_counted(self):
        report = self.stage(Moving(cup_in=(4,), score=0.99)).run()
        self.assertEqual({item["token"] for item in self.queued}, {("bottle",)})
        self.assertEqual((report["boxes"]["detections"], report["boxes"]["boxes_selected"], report["boxes"]["boxes_sent"]),
                         (9, 9, self.own()))
        report = self.stage(Moving(cup_in=(4, 5, 6, 7, 8), score=0.7)).run()  # Found again, it comes up.
        # The cup's second sighting is the fifth call's: from that result's own picture on.
        self.assertEqual([item["token"] for item in self.queued],
                         [("bottle",) if item["frame_id"] < 5 * 64 else ("bottle", "cup") for item in self.queued])
        self.assertIn(0, self.results()[5])
        self.assertEqual([(row["label"], row["spells"]) for row in report["labels"]["rows"]], [("bottle", 1), ("cup", 1)])

    def test_a_thing_that_is_gone_stays_for_a_moment_and_then_the_panel_is_taken_down_once(self):
        detector = strip.ScriptedDetector([strip.BOTTLE] * 4 + [()] * 6 + [strip.BOTTLE])
        report = self.stage(detector, limits={"fps": 5, "max_seconds": 6, "max_frames": 12}).run()
        self.assertEqual(report["status"], "completed")
        down = self.named("taken_down")
        self.assertEqual(len(down), 2)  # Once in the run, and at its end.
        # The last sighting is the fourth frame's; the results of the next two keep it, the one after them does not.
        kept = [sequence for sequence in (5, 6, 7) if self.stands(sequence, 4)]
        gone = 5 + len(kept)
        self.assertIn(kept, ([5, 6], [5], []))
        self.assertGreater(down[0]["sent_ns"], detector.returned_ns[gone - 2])
        self.assertLess(down[0]["sent_ns"] - detector.returned_ns[gone - 1], strip.MARGIN_NS)
        self.assertEqual((report["results"]["results_with_rows"], report["results"]["results_without_rows"]),
                         (4 + len(kept), 8 - len(kept)))
        # Not every result has a picture, when nothing in it has changed; but none stands for long without the next one.
        shown = sorted(self.results())
        self.assertLessEqual(set(shown), {2, 3, 4, *kept, 12})
        self.assertEqual((shown[0], shown[-1]), (2, 12))
        observed = {frame.sequence: frame.observed_ns for frame in self.frames}
        for before, after in zip(shown[:-1], [*shown[1:-1], gone]):
            self.assertLess(observed[after] - observed[before], 800_000_000)
        for item in self.queued:  # And no picture may stand longer than a second after its box was last seen.
            seen = min(item["frame_id"] // 64, 4) if item["frame_id"] < 7 * 64 else item["frame_id"] // 64
            self.assertEqual(item["expires_ns"], {frame.sequence: frame.observed_ns for frame in self.frames}[seen] +
                             strip.MAX_DISPLAY_AGE_NS)
        self.assertEqual(len(self.named("shown")), 1)
        self.assert_glided_deadlines_within_the_cap()
        self.assert_both_children_closed(report)

    def test_a_stop_takes_the_panel_down_at_once_and_no_picture_follows(self):
        stop, set_ns, timers = strip.threading.Event(), [], []

        def request():
            set_ns.append(strip.time.monotonic_ns())
            stop.set()

        def fourth_call():  # 30 ms into the fourth call: the boxes of the third result are still gliding.
            timers.append(strip.threading.Timer(0.03, request))
            timers[-1].start()
        detector = Moving(delays={4: 1.2}, on_call={4: fourth_call})
        stage = self.stage(detector, limits={"fps": 5, "max_seconds": 20, "max_frames": 100})
        self.addCleanup(lambda: [timer.cancel() for timer in timers])
        report = stage.run(stop)
        self.assertEqual((report["status"], report["reason"]), ("stopped", "stop_requested"))
        down, = self.named("taken_down")
        self.assertGreaterEqual(down["sent_ns"], set_ns[0])
        self.assertLess(down["sent_ns"] - set_ns[0], strip.MARGIN_NS)
        self.assertTrue(all(fields["sent_ns"] <= down["sent_ns"] for fields in self.named("frame_sent")))
        self.assertEqual((sorted(self.results()), self.named("shown")), ([2, 3], []))
        self.assertFalse(stage._presenter.thread.is_alive())
        self.assert_glided_deadlines_within_the_cap()
        self.assert_both_children_closed(report)

    def test_a_headset_that_comes_off_takes_the_panel_down_at_once_and_no_picture_follows(self):
        # As on the headset, by the presence watch: its signal 30 ms into the detector's fourth call, which takes 0.8 s,
        # with the boxes of the third result up and still moving.
        marker = strip.Path(self.directory.name) / f"fourth-call-{strip.time.monotonic_ns()}"
        stage = self.stage(Moving(delays={4: 0.8}, on_call={4: marker.touch}), limits={"fps": 5, "max_seconds": 20, "max_frames": 100},
                           watch=self.watch(f"from={marker},30:enter_standby_event"))
        report = stage.run()
        watch, (down,) = report["presence_watch"], self.named("taken_down")
        self.assertEqual((report["status"], report["reason"], watch["ended_run"]), ("presence_ended", "standby", True))
        self.assertTrue(0 < down["sent_ns"] - watch["signal_ns"] < strip.MARGIN_NS, (down, watch))
        self.assertLess(down["sent_ns"], self.detector.returned_ns[3])  # The detector was still busy.
        self.assertTrue(all(fields["sent_ns"] <= down["sent_ns"] for fields in self.named("frame_sent")))
        self.assertEqual((sorted(self.results()), self.named("shown")), ([2, 3], []))
        self.assertFalse(stage._presenter.thread.is_alive())
        self.assert_glided_deadlines_within_the_cap()
        self.assert_both_children_closed(report)

    def test_boxes_that_cannot_be_drawn_end_the_run_at_once_as_an_error_with_everything_closed(self):
        # The drawing fails between two results, while the detector is in its fourth call, which takes two seconds: the
        # run does not wait for it. (Boxes glide slowly here, so that one still does when that call begins.)
        from sightcircuit.hud import box_glide, box_neon, box_presenter
        real, failed = box_neon.painted, []

        def fails_later(*arguments):
            if len(self.detector.called_ns) == 4:
                failed.append(strip.time.monotonic_ns())
                raise RuntimeError("the drawing failed on purpose")
            return real(*arguments)
        stage = self.stage(Moving(delays={4: 2.0}), limits={"fps": 5, "max_seconds": 20, "max_frames": 100})
        with mock.patch.object(box_neon, "painted", side_effect=fails_later), \
                mock.patch.multiple(box_glide, SETTLES=1e9, SETTLES_SHAKE=1e9), \
                mock.patch.object(box_presenter, "GLIDES_NS", 5 * 10**9):
            report = stage.run()
        self.assertEqual((report["status"], report["reason"], report["error_type"], len(failed)),
                         ("error", "camera_hud_run_failed", "RuntimeError", 1))
        self.assertNotIn("on purpose", strip.json.dumps(report))
        (down,) = self.named("taken_down")
        self.assertTrue(0 < down["sent_ns"] - failed[0] < strip.MARGIN_NS, (down, failed))
        self.assertLess(down["sent_ns"], self.detector.returned_ns[3])
        self.assertEqual(report["source"]["status"], "stopped")
        self.assertFalse(stage._presenter.thread.is_alive())
        self.assert_both_children_closed(report)

    def test_while_the_detector_is_slow_the_panel_expires_by_itself_and_a_late_result_brings_nothing_back(self):
        report = self.stage(strip.ScriptedDetector(delays={3: 1.5})).run()
        self.assertEqual((report["status"], report["pipeline"]["stale_results_skipped"]), ("completed", 1))
        second = [item for item in self.queued if item["frame_id"] < 3 * 64]
        event = next(line for line in self.bridge_lines if line["event"] == "frame_expired")
        self.assertEqual((event["frame_id"], event["deadline_ns"]), (second[-1]["frame_id"], second[-1]["expires_ns"]))
        self.assertNotIn(3, self.results())
        self.assert_glided_deadlines_within_the_cap()
        self.assert_both_children_closed(report)

    def test_how_many_pictures_a_second_is_a_whole_number_up_to_sixty_and_only_for_the_apps_look(self):
        for number in (-1, 61, 30.0, True, "30", None):
            with self.assertRaisesRegex(ValueError, "camera_hud_pictures_per_second_invalid"):
                self.stage(pictures_per_second=number)
        with self.assertRaisesRegex(ValueError, "camera_hud_pictures_per_second_invalid"):
            self.stage(box_look="plain")
        self.assertEqual([self.stage(pictures_per_second=number).pictures_per_second for number in (0, 1, 60)], [0, 1, 60])

    def test_how_softly_boxes_glide_is_a_number_near_one_and_only_for_boxes_that_do(self):
        for times, options in ((0.2, {}), (4.5, {}), (0, {}), (True, {}), ("2", {}), (float("nan"), {}), (None, {}),
                               (2.0, {"pictures_per_second": 0})):
            with self.subTest(times=times), self.assertRaisesRegex(ValueError, "camera_hud_glide_invalid"):
                self.stage(glide=times, **options)
        for times in (0.25, 1, 1.5, 4):
            stage = self.stage(glide=times)
            self.assertEqual((stage.glide, stage._presenter.glide.soft), (times, times))
        self.assertIsNone(self.stage(pictures_per_second=0)._presenter)

    def test_only_a_gliding_box_is_sure_or_unsure_and_by_two_scores(self):
        for scores, options in (((0.9, 0.5), {}), ((0.5,), {}), (True, {}), ((0.6, 0.75), {"pictures_per_second": 0}),
                                ((0.6, 0.75), {"box_look": "plain", "pictures_per_second": 0})):
            with self.subTest(scores=scores, options=options), self.assertRaisesRegex(ValueError, "camera_hud_box_sure_invalid"):
                self.stage(box_sure=scores, **options)
        self.assertEqual([self.stage(box_sure=scores).box_sure for scores in (None, (0.6, 0.75), [0, 1])],
                         [None, (0.6, 0.75), (0, 1)])

    def test_only_a_gliding_box_says_how_strong_its_match_is(self):
        for asked, options in ((None, {}), (1, {}), ("yes", {}), (True, {"pictures_per_second": 0}),
                               (True, {"box_look": "plain", "pictures_per_second": 0})):
            with self.subTest(asked=asked, options=options), \
                    self.assertRaisesRegex(ValueError, "camera_hud_box_strength_invalid"):
                self.stage(box_strength=asked, **options)
        self.assertEqual([self.stage(box_strength=asked)._presenter.glide.strength for asked in (True, False)], [True, False])
        self.assertFalse(self.stage().box_strength)


    def test_what_did_not_get_to_the_boxes_own_panels_is_told_to_the_one_that_draws_them(self):
        stage = self.stage()
        for event, fields, lost in (("bridge_line", {"line": {"event": "frame_presented", "frame_id": 64, "presented_ns": 1, "visible": True}}, False),
                                    ("bridge_line", {"line": {"event": "frame_refused", "frame_id": 64, "reason": "stale"}}, True),
                                    ("bridge_line", {"line": {"event": "frame_expired", "outcome": "hidden", "hide_returned_ns": 2}}, True),
                                    ("frame_not_sent", {"frame_id": 64, "reason": "taken_down_before_send"}, True)):
            with self.subTest(event=event, fields=fields):
                stage._presenter.lost = False
                stage._on_packet(event, **fields)
                self.assertIs(stage._presenter.lost, lost)

    def test_what_was_lost_before_every_box_got_a_picture_again_is_no_new_loss(self):
        """The bridge tells of a deadline that has passed when the panels are hidden for certain. A frame with a picture for every
        box can be up by then: if they were all drawn anew for that word, the boxes that have just come back would go again."""
        from sightcircuit.hud.box_glide import Shown, Thing
        from sightcircuit.hud.contract import PanelBox
        stage = self.stage()
        stage._presenter.by_box()
        cup, now = PanelBox("cup", 0.9, (10, 10, 60, 60)), time.monotonic_ns()
        shown = Shown((cup,), (Thing(cup, now),), now, ((1.0, 1.0),), ())

        def hand_over(*pictures, answer=True):
            from sightcircuit.hud.box_panels import BoxOnPanel
            handed = [BoxOnPanel(slot, (10.0, 10.0, 60.0, 60.0), 1.0, 1.0, 0, "a picture" if one else None) for slot, one in enumerate(pictures)]
            with mock.patch.object(stage.client, "submit_boxes", return_value=answer) as submit:
                stage._send_glided(handed, shown, (3, now, now + 900 * strip.MS), False)
            return submit.call_args.args[0]

        def lost(event, frame_id, **more):
            stage._presenter.lost = False
            if event == "frame_not_sent":
                stage._on_packet(event, frame_id=frame_id, reason="taken_down_before_send")
            else:
                stage._on_packet("bridge_line", line={"event": event, "frame_id": frame_id, **more})
            return stage._presenter.lost
        first, places, whole, half, after = (hand_over(*pictures) for pictures in ((True, True), (False, False), (True, True), (True, False), (False, False)))
        self.assertEqual(sorted({first, places, whole, half, after}), [first, places, whole, half, after])
        for frame_id, is_lost in ((first, False), (places, False), (whole, True), (half, True), (after, True), (None, True)):
            with self.subTest(frame_id=frame_id):
                self.assertIs(lost("frame_expired", frame_id, outcome="hidden", hide_returned_ns=2), is_lost)
                if frame_id is not None:
                    self.assertIs(lost("frame_refused", frame_id, reason="box_without_picture"), is_lost)
                    self.assertIs(lost("frame_not_sent", frame_id), is_lost)
        for answer in (None, False):  # One that was not taken makes nothing good.
            if answer is False:
                stage._ended.set()
            hand_over(True, True, answer=answer)
            self.assertIs(lost("frame_refused", after, reason="stale"), True)

    def test_boxes_that_wait_are_booked_too_and_a_frame_that_cannot_be_written_yet_is_no_end(self):
        from sightcircuit.hud.box_glide import Shown, Thing
        from sightcircuit.hud.box_panels import BoxOnPanel
        from sightcircuit.hud.contract import PanelBox
        stage = self.stage()
        stage._presenter.by_box()
        cup, tv, other = (PanelBox(name, 0.9, (10, 10, 60, 60)) for name in ("cup", "tv", "cup"))
        now = time.monotonic_ns()
        found, *waiting = (Thing(one, now) for one in (cup, tv, other))
        waiting[0].sure = "tv"  # The others are not sure.
        shown = Shown((cup,), (found,), now, ((1.0, 1.0),), (), waiting=tuple(waiting))
        handed = [BoxOnPanel(slot, (10.0, 10.0, 60.0, 60.0), 1.0, 1.0, 0, None) for slot in range(3)]
        with mock.patch.object(stage.client, "submit_boxes", side_effect=(None, True, False)) as submit:
            answers = []
            for sequence in (3, 3, 4):
                if sequence == 4:
                    stage._ended.set()
                answers.append(stage._send_glided(handed, shown, (sequence, now, now + 900 * strip.MS), True))
                answers.append(stage.counts["results_after_end"])
        self.assertEqual(answers, [None, 0, True, 0, False, 1])  # Only the last one came after the end.
        self.assertEqual([call.kwargs["token"] for call in submit.call_args_list], [("cup", "tv")] * 3)
        self.assertEqual((stage.counts["frames_queued"], stage._results_sent, stage._boxes_sent, stage._boxes_sent_sure), (1, 1, 3, 1))


@unittest.skipUnless(strip.RUNNABLE and strip.fake_vrclient.available(), "Needs the bridge, its SDK checkout and g++")
class BoxPanelFixedHudStageTests(PanelCase, strip.FixedHudStageTests):
    pass


@unittest.skipUnless(strip.RUNNABLE and strip.fake_vrclient.available(), "Needs the bridge, its SDK checkout and g++")
class GlidingFixedHudStageTests(GlidingCase, strip.FixedHudStageTests):
    # These five count a result's one picture, expect a box with the first result that finds its thing, or expect it to go
    # with the first that does not. What each is about is tested for gliding boxes in ``GlidingStageTests`` and here; the
    # last one's, on this display path, in ``tests/test_camera_hud_command.py`` (the presence watch and step LIVE).
    test_rows_are_shown_empty_rows_hide_the_tile_and_the_next_rows_show_it_again = None
    test_a_slow_detector_leaves_the_bridge_to_hide_the_tile_at_its_deadline = None
    test_an_end_racing_a_submit_uploads_and_shows_nothing_after_the_final_hide = None
    test_keepalives_on_a_live_tile_and_after_its_expiry_neither_extend_nor_revive_it = None
    test_a_presence_end_hides_the_tile_at_once_and_retires_the_overlay = None

    def test_a_slow_detector_leaves_the_bridge_to_hide_the_panel_a_second_after_the_last_camera_frame(self):
        # The third call takes 1.8 s. The boxes of the second result glide on for a moment, and every picture of theirs
        # has that result's deadline: neither they nor the keepalives, one every 0.1 s, keep the panel up for longer.
        detector = Moving(delays={3: 1.8})
        report = self.stage(detector, client=self.client(keepalive_seconds=0.1),
                            limits={"fps": 5, "max_seconds": 6, "max_frames": 15}).run()
        self.assertEqual(report["status"], "completed")
        self.assertGreaterEqual(report["bridge"]["keepalives"], 5)
        second = [item for item in self.queued if item["frame_id"] // 64 == 2]
        self.assertGreater(len(second), 2)
        self.assertEqual({item["expires_ns"] for item in second}, {self.frames[1].observed_ns + strip.MAX_DISPLAY_AGE_NS})
        event = report["frame_expired"]["events"][0]
        self.assertEqual((event["frame_id"], event["deadline_ns"], event["outcome"], event["hide_ok"],
                          event["api_visible_after_hide"]),
                         (second[-1]["frame_id"], second[0]["expires_ns"], "hidden", True, False))
        self.assertLess(event["hide_returned_ns"], detector.returned_ns[2])  # By itself: the detector was still busy.
        following = min(item["at_ns"] for item in self.queued if item["frame_id"] > second[-1]["frame_id"])
        self.assertEqual([call["call"] for call in self.calls("SetOverlayRaw", "ShowOverlay")
                          if event["hide_returned_ns"] < call["start_ns"] < following], [])
        self.assertAlmostEqual(self.visible_spans()[0][1], event["hide_returned_ns"], delta=5 * strip.MS)
        self.assert_nothing_shown_past_its_deadline(report)
        self.assert_retired(report)
        self.assert_both_children_closed(report)

    def test_an_end_while_the_boxes_glide_uploads_and_shows_nothing_after_the_final_hide(self):
        # The end comes while the third picture is being packed. Of a bottle at rest that is a result's own, as the second
        # was: the first result's that finds what is up 0.4 seconds old (5 results a second here). Of one that moves it is a
        # picture drawn after the second result, which is no result lost.
        for detector, second, after_end in ((None, (3 * 64, 4 * 64, 5 * 64), 1), (Moving(), (129,), 0)):
            with self.subTest(moves=detector is not None):
                report, calls = self.run_with_the_end_during_the_third_conversion(detector)
                self.assertEqual((report["status"], len(calls), report["results"]["results_after_end"]),
                                 ("stopped", 3, after_end))
                sent = [fields["frame_id"] for fields in self.named("frame_sent")]
                self.assertEqual((len(sent), sent[0]), (2, 128))
                self.assertIn(sent[1], second)
                end = report["end"]
                hide = next(call for call in self.calls("HideOverlay") if call["start_ns"] >= end["ended_ns"])
                self.assertLess(hide["start_ns"] - end["ended_ns"], strip.MARGIN_NS)
                self.assertEqual([call["call"] for call in self.calls("SetOverlayRaw", "ShowOverlay")
                                  if call["start_ns"] > hide["start_ns"]], [])
                self.assertEqual(len(self.calls("SetOverlayRaw")), 2)
                self.assert_nothing_shown_past_its_deadline(report)
                self.assert_retired(report)
                self.assert_both_children_closed(report)

    def test_every_picture_is_uploaded_and_the_panel_stays_up_from_the_first_to_the_end(self):
        report = self.stage(Moving()).run()
        self.assertEqual((report["status"], report["reason"]), ("completed", "max_frames"))
        uploads, sent = self.calls("SetOverlayRaw"), self.sent()
        self.assertEqual((len(uploads), report["frames"]["acknowledged_presented"]), (len(sent), len(sent)))
        self.assertGreater(report["frames"]["between"], 14)
        self.assertEqual({(call["width"], call["height"]) for call in uploads}, {(512, 512)})
        (since, until), = self.visible_spans()  # One span: nothing hid it between one picture and the next.
        self.assertTrue(all(since <= call["start_ns"] < until for call in uploads[1:]))
        self.assert_glided_deadlines_within_the_cap()
        self.assert_nothing_shown_past_its_deadline(report)
        self.assert_retired(report)
        self.assert_both_children_closed(report)
        self.assertFalse(self.the_stage._presenter.glide.room)

    def test_on_panels_in_the_room_each_picture_stands_where_the_headset_was_when_its_camera_frame_was_taken(self):
        from sightcircuit.hud.box_glide import PictureShift
        seen = mock.patch.object(PictureShift, "since_last", return_value=(0.0, 0.0))  # The camera's own picture stands still.
        seen.start()
        self.addCleanup(seen.stop)
        start, turns = time.monotonic_ns(), 20  # Degrees a second to the left.
        stage = self.stage(Moving(), client=self.client(
            SIGHTCIRCUIT_PICTURES="copies-in-room", FAKE_VR_LOADS_MS="1", FAKE_VR_HEAD=f"{start},{1000 * turns}"))
        presenter, begun = stage._presenter, []
        with mock.patch.object(presenter, "start", side_effect=lambda go=presenter.start: begun.append(presenter.glide.room) or go()):
            report = stage.run()
        self.assertEqual((report["status"], report["reason"]), ("completed", "max_frames"))
        self.assertEqual(begun, [True])  # Before anything is drawn the boxes are told to leave the head's turns to the panels.
        native, sent, placed = report["bridge"]["final_report"], self.sent(), self.calls("SetOverlayTransformAbsolute")
        block = native["pictures"]
        self.assertEqual((native["exit_code"], native["cleanup_ok"], block["in_room"], block["in_turn"]), (0, True, True, True))
        self.assertEqual((len(placed), block["placed_in_room"], block["placed_with_head"]), (len(sent), len(sent), 0))
        self.assertGreater(len(sent), 20)
        observed = {frame.sequence: frame.observed_ns for frame in self.frames}
        for frame_id, one in zip(sent, placed):  # The cameras took it 30 ms before it was observed (``kCameraDelayMs``).
            turned = math.degrees(math.atan2(one["matrix"][2], one["matrix"][0]))
            self.assertAlmostEqual(turned, turns * (observed[frame_id // 64] - 30 * strip.MS - start) / 1e9, delta=0.2)
        self.assert_glided_deadlines_within_the_cap()
        self.assert_both_children_closed(report)

    def test_with_a_panel_for_each_box_a_box_that_moves_gets_places_and_not_pictures(self):
        # The head turns by 20 degrees a second, and both things go along with it; or it rests, and so does the cup.
        for turns, still in ((20, {}), (0, {"FAKE_VR_HEAD_STANDS": "1"})):
            with self.subTest(turns=turns):
                self.a_panel_for_each_box(turns, still)

    def a_panel_for_each_box(self, turns, still):
        from sightcircuit.hud.box_glide import PictureShift
        seen = mock.patch.object(PictureShift, "since_last", return_value=(0.0, 0.0))
        seen.start()
        self.addCleanup(seen.stop)
        start = time.monotonic_ns()
        report = self.stage(Moving(cup_in=range(3, 99)), client=self.client(
            SIGHTCIRCUIT_PICTURES="copies-by-box", FAKE_VR_LOADS_MS="1", FAKE_VR_HEAD=f"{start},{1000 * turns}", **still)).run()
        self.assertEqual((report["status"], report["reason"]), ("completed", "max_frames"))
        native, frames, sent = report["bridge"]["final_report"], report["frames"], [item["frame_id"] for item in self.named("frame_sent")]
        block = native["pictures"]
        self.assertEqual((native["exit_code"], native["cleanup_ok"], block["asked"], block["by_box"], block["in_room"]),
                         (0, True, "copies-by-box", True, True))
        # On a busy machine one can still wait to be written when the panels go at the end.
        lost = [fields["reason"] for fields in self.named("frame_not_sent")]
        self.assertLessEqual(set(lost), {"taken_down_before_send"})
        self.assertEqual((frames["acknowledged_presented"], frames["acknowledged_refused"], frames["not_sent"]), (len(sent), 0, len(lost)))
        self.assertGreater(len(sent), 20)
        # The bottle moves all the time, and the cup comes: one small picture for each, and a place for every box of a frame.
        self.assertEqual(block["copied"], frames["box_pictures"])
        self.assertTrue(2 <= block["copied"] <= 4, block)
        self.assertLess(block["copied_px"], 512 * 512)
        self.assertGreater(block["boxes_placed"], len(sent))
        # The bottle is put where it has got to. So is the cup, when it goes along with the head; else it stays where it stands.
        placed = self.calls("SetOverlayTransformAbsolute")
        bottle, cup = ([one for one in placed if one.get("panel", 7) in panels] for panels in ((7, 8), (9, 10)))
        self.assertGreater(len(bottle), 20)
        said = [line for line in self.bridge_lines if line["event"] == "frame_presented"]
        before, after = ({line["frame_id"] // 64 for line in said if (line["presented_ns"] > cup[0]["start_ns"]) == later} for later in (False, True))
        results = len(after - {max(before)})
        self.assertGreater(results, 1)
        self.assertEqual(len(cup), 1 + results if turns else 1)  # With every result's camera frame, or once.
        self.assertEqual(block["placed_with_head"], 0)
        observed = {frame.sequence: frame.observed_ns for frame in self.frames}
        for one in placed:  # By its camera frame, 30 ms before that was observed (``kCameraDelayMs``): of the line that follows, or,
            # with a new picture, which is put there when it is loaded, of the one before.
            before = [line["frame_id"] for line in said if line["presented_ns"] < one["start_ns"]][-1:]
            after = [line["frame_id"] for line in said if line["presented_ns"] >= one["end_ns"]][:1]
            turned = math.degrees(math.atan2(one["matrix"][2], one["matrix"][0]))
            off = [abs(turned - turns * (observed[frame_id // 64] - 30 * strip.MS - start) / 1e9) for frame_id in before + after]
            self.assertLess(min(off), 0.2)
        for fields in self.named("frame_sent"):  # As ``assert_glided_deadlines_within_the_cap`` has it for whole pictures.
            self.assertEqual(fields["observed_ns"], observed[fields["frame_id"] // 64])
            self.assertLess(fields["sent_ns"], fields["expires_ns"])
            self.assertLessEqual(fields["expires_ns"] - fields["observed_ns"], strip.MAX_DISPLAY_AGE_NS)
        self.assert_both_children_closed(report)


if __name__ == "__main__":
    unittest.main()
