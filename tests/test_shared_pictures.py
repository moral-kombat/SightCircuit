"""The bridge's shared pictures (work-order item L42) on a pretend graphics driver and a pretend runtime.

``tests/fixtures/fake_gbm.cpp`` stands in for libgbm and its render node, ``tests/fixtures/fake_vrclient.cpp`` for the
runtime that takes the buffers. The bridge itself is the real binary in its real mode. What is shown here is which calls
it makes, with which bytes and in which order; not that a headset shows them, and nothing about the Frame's driver.
"""
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

from sightcircuit import observed_frames
from sightcircuit.commands import camera_hud
from sightcircuit.hud.contract import BOX_PANEL_CONFIG, HUD_CONFIG, RGBA_BYTES
from sightcircuit.overlay import DEFAULT_BRIDGE, observed_frame_packet
from tests import fake_vrclient, test_fixed_hud_runtime as strip
from tests.test_fixed_hud_runtime import MS, Run, tile

W, H = HUD_CONFIG.width_px, HUD_CONFIG.height_px
WRITE = 2  # gbm.h: GBM_BO_TRANSFER_WRITE.
AB24, LINEAR = int.from_bytes(b"AB24", "little"), 0
TRIAL = 6  # Pictures that are clear all over, named before anything is shown: each buffer twice.
BUFFER_CALLS = ("map", "unmap", "busy", "ImportDmabuf", "RefResource", "UnrefResource", "gbm_bo_create", "gbm_bo_destroy", "gbm_device_destroy")
CALLS = ("map", "unmap", "SetOverlayTexture", "SetOverlayRaw", "ShowOverlay", "HideOverlay", "ClearOverlayTexture",
         "DestroyOverlay", "UnrefResource", "gbm_bo_destroy", "gbm_device_destroy")


@unittest.skipUnless(DEFAULT_BRIDGE.is_file() and fake_vrclient.available(),
                     "Needs scripts/build_overlay_bridge.sh, its SDK checkout and g++")
class SharedPictureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, _ = fake_vrclient.runtime(cls.directory.name)
        cls.graphics = fake_vrclient.graphics(cls.directory.name)

    def run_bridge(self, **fake):
        return Run(self, **{**self.graphics, **fake})

    def send_marked(self, run, count, first=1, life_ns=950 * MS):
        for number in range(first, first + count):
            run.send(tile(number, time.monotonic_ns(), life_ns, mark=number))
            run.wait("frame_presented", number)

    def given(self, run):
        """The shared pictures of the run itself, without the clear ones of the trial."""
        named = run.calls("SetOverlayTexture")
        self.assertEqual([one["first"] for one in named[:TRIAL]], [0] * min(TRIAL, len(named)))
        return named[TRIAL:]

    def finished(self, run):
        code, report = run.finish()
        self.assertEqual((code, report["exit_code"], report["cleanup_ok"], report["hide_returned_ok"],
                          report["clear_texture_returned_ok"], report["destroy_returned_ok"]),
                         (0, 0, True, True, True, True), report)
        return report

    def test_three_buffers_are_made_once_and_written_in_turn_and_no_picture_is_copied(self):
        run = self.run_bridge()
        self.assertEqual(run.wait("ready")["pictures"], "shared")
        self.send_marked(run, 7)
        report = self.finished(run)
        imports = run.calls("ImportDmabuf")
        self.assertEqual([(one["type"], one["width"], one["height"], one["stride"], one["format"], one["modifier"],
                           one["planes"], one["offset"], one["ones"]) for one in imports],
                         [(2, W, H, W * RGBA_BYTES, AB24, LINEAR, 1, 0, [1, 1, 1, 1])] * 3)
        self.assertEqual([(one["format"], one["flags"]) for one in run.calls("gbm_bo_create")], [(AB24, 1 << 4 | 1 << 2)] * 3)
        self.assertEqual([(one["handle"], one["ok"]) for one in run.calls("RefResource")], [(101, True), (102, True), (103, True)])
        given = self.given(run)
        self.assertEqual([one["first"] for one in given], [1, 2, 3, 4, 5, 6, 7])  # Each picture's own bytes.
        self.assertEqual([one["handle"] for one in given], [101, 102, 103, 101, 102, 103, 101])
        self.assertEqual({one["color_space"] for one in given}, {1})  # Gamma, as the overlay's own setting says.
        self.assertEqual(run.calls("SetOverlayRaw"), [])
        block = report["pictures"]
        self.assertEqual((block["way"], block["shared_buffers"], block["not_shared_reason"], block["shared"],
                          block["copied"], block["unchanged_not_sent"], block["busy"]),
                         ("shared", 3, None, 7, 0, 0, 0))
        self.assertGreater(min(block["call_max_ms"], block["making_ms"]), 0)
        self.assertEqual((block["runtime_size_after_trial"], block["runtime_size_at_end"]), (f"{W}x{H}",) * 2)

    def test_the_order_of_a_run_and_everything_let_go_after_the_overlay_and_before_the_end(self):
        run = self.run_bridge()
        self.send_marked(run, 2)
        self.finished(run)
        self.assertEqual([one["call"] for one in run.calls(*CALLS)],
                         ["HideOverlay", *["map", "unmap", "SetOverlayTexture"] * TRIAL,
                          "map", "unmap", "SetOverlayTexture", "ShowOverlay",
                          "map", "unmap", "SetOverlayTexture",  # Up already: no show.
                          "HideOverlay", "ClearOverlayTexture", "DestroyOverlay",
                          *["UnrefResource", "gbm_bo_destroy"] * 3, "gbm_device_destroy"])
        self.assertEqual([one["ok"] for one in run.calls("UnrefResource")], [True] * 3)
        # Not before what the overlay's destruction has set off has settled.
        self.assertGreater(run.calls("UnrefResource")[0]["start_ns"] - run.calls("DestroyOverlay")[0]["end_ns"], 240 * MS)

    def test_a_picture_is_written_through_the_drivers_own_mapping_and_handed_back_before_it_is_named(self):
        """What reached the buffer past the driver left old pictures in the wearer's view (session 5, E122)."""
        run = self.run_bridge()
        self.send_marked(run, 4)
        self.finished(run)
        self.assertEqual({one["value"] for one in run.calls("map")}, {WRITE})
        self.assertEqual([one["first"] for one in run.calls("unmap")][TRIAL:], [1, 2, 3, 4])
        self.assertEqual([one["first"] for one in self.given(run)], [1, 2, 3, 4])

    def test_a_buffer_still_in_use_is_passed_over_for_the_next_one(self):
        run = self.run_bridge(FAKE_GBM_BUSY=str(TRIAL + 2))  # A look for each picture: the second one's first look.
        self.send_marked(run, 4)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["way"], block["shared"], block["busy"]), ("shared", 4, 1))
        self.assertEqual([(one["first"], one["handle"]) for one in self.given(run)], [(1, 101), (2, 103), (3, 101), (4, 102)])

    def test_when_no_buffer_gets_free_copies_take_over_and_the_one_shown_is_never_written(self):
        run = self.run_bridge(FAKE_GBM_BUSY=f"{TRIAL + 2}+")
        self.send_marked(run, 1)
        run.send(tile(2, time.monotonic_ns(), 950 * MS, mark=2))
        self.assertEqual(run.wait("pictures_copied")["reason"], "buffers_busy")
        run.wait("frame_presented", 2)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["way"], block["not_shared_reason"], block["shared"], block["copied"], block["busy"]),
                         ("copied", "buffers_busy", 1, 1, 2))
        looks = run.calls("busy")[-2:]
        self.assertLess(looks[1]["start_ns"] - looks[0]["start_ns"], 40 * MS)  # It waits 4 ms for each.
        self.assertEqual(len(run.calls("map")), TRIAL + 1)

    def test_a_panel_the_runtime_took_down_by_itself_is_shown_again_with_the_next_picture(self):
        run = self.run_bridge(FAKE_VR_HIDES_ITSELF_MS="100")
        self.send_marked(run, 1)
        time.sleep(0.2)
        self.send_marked(run, 1, first=2)
        shows = run.calls("ShowOverlay")
        self.assertEqual((len(shows), shows[-1]["visible"]), (2, True))
        self.finished(run)

    def test_the_bytes_arrive_whole_also_where_the_drivers_rows_are_longer(self):
        for layout in (HUD_CONFIG, BOX_PANEL_CONFIG):
            row = layout.width_px * RGBA_BYTES
            pixels = bytes((x * 7 + x // row * 13) % 251 for x in range(row * layout.height_px))
            for stride, mapped in ((row, row), (row + 256, row + 256), (row + 256, row), (row, row + 64)):
                with self.subTest(layout=layout.layout_id, stride=stride, mapped=mapped):
                    dump = f"{self.directory.name}/dump-{layout.width_px}-{stride}-{mapped}"
                    named = strip
                    if layout is BOX_PANEL_CONFIG:
                        from tests.test_box_panel_bridge import strip_suite as named
                        named.Run.count = max(named.Run.count, 1000)  # Its own numbering: another log than the strip's.
                    run = named.Run(self, **{**self.graphics, "FAKE_GBM_STRIDE": str(stride),
                                               "FAKE_GBM_MAP_STRIDE": str(mapped), "FAKE_VR_RAW_DUMP": dump})
                    now = time.monotonic_ns()
                    run.send(observed_frame_packet(1, now, now + 950 * MS, layout.width_px, layout.height_px, pixels))
                    run.wait("frame_presented")
                    self.finished(run)
                    self.assertEqual(run.calls("ImportDmabuf")[0]["stride"], stride)
                    with open(dump, "rb") as file:
                        self.assertTrue(file.read() == pixels)

    def test_a_picture_that_is_up_already_is_not_given_again_and_keeps_its_new_deadline(self):
        run = self.run_bridge()
        run.send(tile(1, time.monotonic_ns(), 400 * MS, mark=5))
        run.wait("frame_presented")
        second = time.monotonic_ns()
        run.send(tile(2, second, 700 * MS, mark=5))
        run.wait("frame_presented", 2)
        expired = run.wait("frame_expired")
        self.assertEqual((expired["frame_id"], expired["deadline_ns"], expired["outcome"]), (2, second + 700 * MS, "hidden"))
        self.assertEqual(len(self.given(run)), 1)
        # Withdrawn since: the same picture is given again, and shown.
        run.send(tile(3, time.monotonic_ns(), 950 * MS, mark=5))
        run.wait("frame_presented", 3)
        self.assertEqual(len(self.given(run)), 2)
        self.assertIs(run.calls("ShowOverlay")[-1]["visible"], True)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["shared"], block["unchanged_not_sent"]), (2, 1))

    def test_a_picture_is_unchanged_only_against_the_last_one_and_only_when_all_of_it_is(self):
        run = self.run_bridge()
        for number, (mark, last) in enumerate(((1, 0), (2, 0), (1, 0), (2, 0), (2, 0), (2, 9)), 1):
            run.send(tile(number, time.monotonic_ns(), 950 * MS, mark=mark)[:-1] + bytes([last]))
            run.wait("frame_presented", number)
        block = self.finished(run)["pictures"]
        self.assertEqual([one["first"] for one in self.given(run)], [1, 2, 1, 2, 2])
        self.assertEqual((block["shared"], block["unchanged_not_sent"]), (5, 1))

    def test_a_shared_picture_after_an_expired_one_is_shown_again(self):
        run = self.run_bridge()
        self.send_marked(run, 1)
        run.send(tile(2, time.monotonic_ns(), 200 * MS, mark=2))
        run.wait("frame_expired")
        shows = len(run.calls("ShowOverlay"))
        self.send_marked(run, 1, first=3)
        self.assertEqual(len(run.calls("ShowOverlay")), shows + 1)
        self.finished(run)

    def test_every_way_the_buffers_can_be_missing_leaves_a_run_with_copies_that_says_why(self):
        cases = {"runtime_lacks_the_interface": {"FAKE_VR_SHARED": None},
                 "libgbm_not_found": {"FAKE_GBM_ABSENT": "1"},
                 "no_render_node": {"FAKE_GBM_NODES": f"{self.directory.name}/config"},
                 "no_buffer_device": {"FAKE_GBM_FAIL": "gbm_create_device"},
                 "runtime_takes_no_linear_buffer": {"FAKE_VR_SHARED": "nolinear"},
                 "runtime_takes_no_linear_buffer ": {"FAKE_VR_SHARED": "nomodifiers"},  # It names no layout at all.
                 "buffer_not_made": {"FAKE_GBM_FAIL": "gbm_bo_create"},
                 "buffer_not_shared": {"FAKE_GBM_FAIL": "gbm_bo_get_fd"},
                 "buffer_too_small": {"FAKE_GBM_STRIDE": str(W * RGBA_BYTES - 4)},
                 "buffer_not_mapped": {"FAKE_GBM_FAIL": "gbm_bo_map"},
                 "buffer_not_mapped ": {"FAKE_GBM_MAP_STRIDE": str(W * RGBA_BYTES - 4)},
                 "buffers_busy": {"FAKE_GBM_BUSY": "3+"},
                 "runtime_did_not_import": {"FAKE_VR_ImportDmabuf_FAIL": "3"},
                 "runtime_did_not_keep": {"FAKE_VR_RefResource_FAIL": "2"},
                 "not_asked_for": {"SIGHTCIRCUIT_PICTURES": None},
                 "not_asked_for ": {"SIGHTCIRCUIT_PICTURES": "copies"},
                 "SetOverlayTexture:VROverlayError_RequestFailed": {"FAKE_VR_SetOverlayTexture_FAIL": "4"},
                 "image_failed": {"FAKE_VR_IMAGE_FAILS": "5"}}
        for reason, fake in cases.items():
            with self.subTest(reason=reason):
                settings = {**self.graphics, **fake}
                run = Run(self, **{name: value for name, value in settings.items() if value is not None})
                self.assertEqual(run.wait("ready")["pictures"], "copied")
                self.send_marked(run, 2)
                report = self.finished(run)
                self.assertEqual((report["pictures"]["way"], report["pictures"]["not_shared_reason"],
                                  report["pictures"]["copied"], report["pictures"]["shared"]), ("copied", reason.strip(), 2, 0))
                self.assertEqual([one["first"] for one in run.calls("SetOverlayRaw")], [1, 2])
                # What was made before the step that failed is let go again.
                made = len(run.calls("gbm_bo_create"))
                taken = [one for one in run.calls("ImportDmabuf") if one["ok"]]
                self.assertEqual((len(run.calls("gbm_bo_destroy")), len(run.calls("UnrefResource"))), (made, len(taken)))
                self.assertEqual(len(run.calls("map")), len(run.calls("unmap")))

    def test_unless_asked_for_nothing_is_made_or_named_and_every_picture_is_copied_and_shown(self):
        """The app's standard since session 5 (E122): all the calls are those of the runs before item L42."""
        run = self.run_bridge(SIGHTCIRCUIT_PICTURES="")
        for number, mark in enumerate((1, 1, 2), 1):  # Also one that is up already.
            run.send(tile(number, time.monotonic_ns(), 950 * MS, mark=mark))
            run.wait("frame_presented", number)
        block = self.finished(run)["pictures"]
        self.assertEqual((block["way"], block["not_shared_reason"], block["shared_buffers"], block["copied"],
                          block["unchanged_not_sent"], block["asked"]), ("copied", "not_asked_for", 0, 3, 0, None))
        self.assertEqual([one["call"] for one in run.calls(*CALLS, *BUFFER_CALLS)],
                         ["HideOverlay", *["SetOverlayRaw", "ShowOverlay"] * 3, "HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])

    def test_asked_to_every_shared_picture_is_named_and_shown_like_a_copy(self):
        for asked, named, shown in (("shared", 2, 1), ("shared-shown", 3, 3)):
            with self.subTest(asked):
                run = self.run_bridge(SIGHTCIRCUIT_PICTURES=asked)
                self.assertEqual(run.wait("ready")["pictures"], "shared")
                for number, mark in enumerate((1, 1, 2), 1):  # The second is up already.
                    run.send(tile(number, time.monotonic_ns(), 950 * MS, mark=mark))
                    run.wait("frame_presented", number)
                block = self.finished(run)["pictures"]
                self.assertEqual((block["way"], block["shared"], block["unchanged_not_sent"], block["asked"]),
                                 ("shared", named, 3 - named, asked))
                self.assertEqual((len(self.given(run)), len(run.calls("ShowOverlay"))), (named, shown))

    def test_a_runtime_that_does_not_say_which_layouts_it_takes_is_asked_by_the_import(self):
        run = self.run_bridge(FAKE_VR_SHARED="noanswer")
        self.assertEqual(run.wait("ready")["pictures"], "shared")
        self.assertEqual({one["modifier"] for one in run.calls("ImportDmabuf")}, {LINEAR})
        self.finished(run)

    def test_when_shared_pictures_stop_working_in_a_run_copies_take_over_at_once_and_a_line_says_so(self):
        for reason, fake, shared in (
                ("SetOverlayTexture:VROverlayError_RequestFailed", {"FAKE_VR_SetOverlayTexture_FAIL": str(TRIAL + 2)}, 1),
                ("buffer_not_mapped", {"FAKE_GBM_FAIL": "gbm_bo_map", "FAKE_GBM_MAPS": str(TRIAL + 1)}, 1),
                ("image_failed", {"FAKE_VR_IMAGE_FAILS": str(TRIAL + 2)}, 2)):
            with self.subTest(reason=reason):
                run = self.run_bridge(**fake)
                self.assertEqual(run.wait("ready")["pictures"], "shared")
                self.send_marked(run, 2)
                self.assertEqual(run.wait("pictures_copied")["reason"], reason)
                self.send_marked(run, 2, first=3)
                block = self.finished(run)["pictures"]
                self.assertEqual((block["way"], block["not_shared_reason"], block["shared"], block["copied"]),
                                 ("copied", reason, shared, 4 - shared))
                self.assertEqual([one["first"] for one in run.calls("SetOverlayRaw")], [1, 2, 3, 4][shared:])
                self.assertEqual(len(run.named("pictures_copied")), 1)
                self.assertEqual(len(run.calls("UnrefResource")), 3)  # Kept until the end: one may still be up.
                self.assertGreater(run.calls("UnrefResource")[0]["start_ns"], run.calls("DestroyOverlay")[0]["end_ns"])

    def test_a_runtime_that_says_of_every_shared_picture_that_it_cannot_read_it_gets_copies_too(self):
        for name, first, late_ms, way in (("in the trial", 1, 0, "copied"), ("in the run", TRIAL + 2, 60, "shared"),
                                          ("of the trial, but after it", 1, 150, "shared")):
            with self.subTest(name):
                run = self.run_bridge(FAKE_VR_IMAGES_FAIL_FROM=str(first), FAKE_VR_EVENT_DELAY_MS=str(late_ms))
                self.assertEqual(run.wait("ready")["pictures"], way)
                for number in range(1, 13):
                    run.send(tile(number, time.monotonic_ns(), 950 * MS, mark=number))
                    time.sleep(1 / 30)
                run.wait("frame_presented", 12)
                block = self.finished(run)["pictures"]
                self.assertEqual((block["way"], block["not_shared_reason"], block["shared"] + block["copied"]),
                                 ("copied", "image_failed", 12))
                self.assertEqual(len(run.named("pictures_copied")), int(way == "shared"))

    def test_a_copy_that_the_runtime_cannot_read_still_ends_the_run(self):
        run = self.run_bridge(FAKE_VR_IMAGE_FAILS=str(TRIAL + 1), FAKE_VR_SetOverlayRaw_FAIL="1")
        run.send(tile(1, time.monotonic_ns(), 950 * MS, mark=1))
        run.wait("pictures_copied")
        run.send(tile(2, time.monotonic_ns(), 950 * MS, mark=2))
        code, report = run.finish(stop=False)
        self.assertEqual((code, report["error"]), (1, "SetOverlayRaw:VROverlayError_RequestFailed"))
        for name, fake, wait in (("no picture was ever shared", {"SIGHTCIRCUIT_PICTURES": "copies", "FAKE_VR_COPY_FAILS": "1"}, 0),
                                 ("long after the last one was", {"FAKE_VR_IMAGE_FAILS": "3", "FAKE_VR_COPY_FAILS": "1"}, 2.1)):
            with self.subTest(name):
                run = self.run_bridge(**fake)
                time.sleep(wait)
                run.send(tile(1, time.monotonic_ns(), 950 * MS, mark=1))
                code, report = run.finish(stop=False)
                self.assertEqual((code, report["error"], report["cleanup_ok"]), (1, "overlay_image_failed", True))

    def test_a_stop_during_the_trial_ends_the_bridge_with_nothing_shown_and_everything_let_go(self):
        log = Path(self.directory.name) / "stopped.jsonl"
        with subprocess.Popen([str(DEFAULT_BRIDGE), "--fixed-hud"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              env={**os.environ, **self.runtime_env, **self.graphics, "FAKE_VR_LOG": str(log),
                                   "FAKE_VR_SetOverlayTexture_DELAY_MS": "0,400"}) as bridge:
            end = time.monotonic() + 8
            while time.monotonic() < end and not any(one["call"] == "SetOverlayTexture" for one in fake_vrclient.calls(log)):
                time.sleep(0.01)
            bridge.send_signal(signal.SIGTERM)
            lines = [json.loads(line) for line in bridge.communicate(timeout=8)[0].splitlines()]
        self.assertEqual((bridge.returncode, lines[-1]["status"], lines[-1]["cleanup_ok"], [line["event"] for line in lines]),
                         (0, "stopped", True, ["closed"]))
        calls = [one["call"] for one in fake_vrclient.calls(log)]
        self.assertEqual((calls.count("ShowOverlay"), calls.count("UnrefResource"), calls.count("gbm_bo_destroy")), (0, 3, 3))


def suite_on_shared_pictures():
    """The strip's whole fake-runtime suite, its source unchanged, with shared pictures under it (or, in
    tests/test_vulkan_pictures.py, with Vulkan images: ``case.graphics`` says which).

    Its bridge finds the pretend graphics driver, and what the suite says of ``SetOverlayRaw`` (delays, failures, the
    calls it reads back) is said of ``SetOverlayTexture``. Its reading of the whole call log leaves the buffers' own calls
    out, whose order ``SharedPictureTests`` has. Each tile gets a last byte of its own: one that is equal to
    the tile that is up would not be given again.
    """
    spec = importlib.util.spec_from_file_location("tests._fixed_hud_runtime_shared", strip.__file__)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    plain_run, plain_tile = module.Run, module.tile

    class SharedRun(plain_run):
        def __init__(self, case, **fake):
            told = {}
            for name, value in fake.items():  # What is said of a picture's number is said of the run's own pictures.
                if "SetOverlayRaw" in name:
                    name = name.replace("SetOverlayRaw", "SetOverlayTexture")
                    value = "0," * TRIAL + value if name.endswith("_DELAY_MS") else ",".join(
                        str(int(number) + TRIAL) for number in value.split(","))
                told[name] = value
            super().__init__(case, **case.graphics, **told)

        def calls(self, *names):
            wanted = [name.replace("SetOverlayRaw", "SetOverlayTexture") for name in names or module.DRAWING]
            return [{"width": W, "height": H, "depth": 4, **call, "call": call["call"].replace("Texture", "Raw")
                     if call["call"] == "SetOverlayTexture" else call["call"]} for call in super().calls(*wanted)]

    def own_tile(frame_id, *arguments, **options):
        return plain_tile(frame_id, *arguments, **options)[:-1] + bytes([frame_id % 251 + 1])

    def calls(log):
        calls, trial = [], TRIAL
        for call in fake_vrclient.calls(log):
            if call["call"] == "SetOverlayTexture" and trial:
                trial -= 1
            elif call["call"] not in BUFFER_CALLS and not call["call"].startswith(("vk", "load_vulkan")):  # Or the images'.
                calls.append(call)
        return calls

    module.Run, module.tile = SharedRun, own_tile
    module.fake_vrclient = types.SimpleNamespace(**{**vars(fake_vrclient), "calls": calls})
    return module


shared_suite = suite_on_shared_pictures()


class SharedRuntimeTests(shared_suite.FixedHudRuntimeTests):
    """Every test of that suite: the deadlines, the hides, the refusals and the retirement hold with shared pictures."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.graphics = fake_vrclient.graphics(cls.directory.name)


class CopiesBoundTests(unittest.TestCase):
    """The Python side: what the ready line says of the pictures, and the shorter bound of a run with copies."""

    def client(self, seconds, copied=100):
        client = object.__new__(observed_frames.ObservedFrameClient)
        client.condition = threading.Condition()
        client._validation_only, client._layout, client.line_counts = False, None, {}
        client.pictures, client._output_deadline = None, None if seconds is None else time.monotonic() + seconds
        client.copied_seconds = copied
        return client

    def left(self, seconds, copied=100, **said):
        client = self.client(seconds, copied)
        client._line({"event": "ready", "observed_frames_supported": True, "frame_expiry_supported": True,
                      "fixed_hud": True, **said})
        return client.pictures, client._output_deadline and round(client._output_deadline - time.monotonic())

    def test_only_pictures_that_do_not_go_as_copies_run_longer_than_a_hundred_seconds(self):
        self.assertEqual(self.left(1800, pictures="shared"), ("shared", 1800))
        self.assertEqual(self.left(1800, pictures="vulkan"), ("vulkan", 1800))
        self.assertEqual(self.left(1800, pictures="copied"), ("copied", 100))
        self.assertEqual(self.left(1800, pictures="another"), ("copied", 100))
        self.assertEqual(self.left(1800), ("copied", 100))  # A bridge that does not say.
        self.assertEqual(self.left(20, pictures="copied"), ("copied", 20))
        self.assertEqual(self.left(None, pictures="copied"), ("copied", None))
        self.assertEqual(self.left(130, copied=None, pictures="copied"), ("copied", 130))  # A synthetic step's client.

    def test_the_ready_line_says_whether_the_pictures_stand_in_the_room_and_they_are_copies_then(self):
        for said, in_room in (({}, False), ({"pictures_in_turn": True}, False), ({"pictures_in_room": False}, False),
                              ({"pictures_in_room": "yes"}, False), ({"pictures_in_turn": True, "pictures_in_room": True}, True)):
            client = self.client(1800)
            client._line({"event": "ready", "observed_frames_supported": True, "frame_expiry_supported": True,
                          "fixed_hud": True, "pictures": "copied", **said})
            self.assertEqual((client.in_room, client.pictures, round(client._output_deadline - time.monotonic())),
                             (in_room, "copied", 100), said)
        self.assertFalse(observed_frames.ObservedFrameClient().in_room)  # Before it has said so.

    def test_only_the_camera_runs_client_is_given_that_bound(self):
        made = []
        with mock.patch.object(camera_hud, "ObservedFrameClient", side_effect=lambda *_, **said: made.append(said) or 1 / 0):
            for run in (lambda: camera_hud.run_synthetic_rows(8, bridge="x", validation_only=True),
                        lambda: camera_hud.run_camera({"max_seconds": 8, "fps": 5, "max_frames": 40}, bridge="x", helper="x",
                                                      validation_only=True)):
                with self.assertRaises(ZeroDivisionError):
                    run()
        self.assertEqual([said.get("copied_seconds") for said in made], [None, 100])

    def test_a_run_whose_pictures_become_copies_has_a_hundred_seconds_left_from_then(self):
        for way in ("shared", "vulkan"):
            client = self.client(1800)
            client._line({"event": "ready", "observed_frames_supported": True, "frame_expiry_supported": True,
                          "fixed_hud": True, "pictures": way})
            client._line({"event": "pictures_copied", "reason": "image_failed", "validation_only": False})
            self.assertEqual((client.pictures, round(client._output_deadline - time.monotonic())), ("copied", 100))

    def test_the_writer_that_sleeps_until_its_bound_wakes_for_the_nearer_one(self):
        client = self.client(1800)
        client.stopping, client._pending_observed, client._want_hidden, client.hidden = threading.Event(), None, False, False
        client.keepalive_seconds, client.final, client.final_hide, client.output_bound_reached = 1000.0, False, None, False
        client.take_downs, client.visibility_requests, client._cycle, client.listener, sent = 0, 0, 0, None, []
        client._send = lambda data: sent.append(data)
        client.process = mock.Mock()
        writer = threading.Thread(target=client._write, daemon=True)
        writer.start()
        time.sleep(0.1)
        self.assertTrue(writer.is_alive() and not sent)
        client.copied_seconds = 0.2
        client._line({"event": "pictures_copied"})
        writer.join(timeout=5)
        self.assertFalse(writer.is_alive())
        self.assertEqual((client.output_bound_reached, len(sent)), (True, 2))  # The hide, then the stop.


if __name__ == "__main__":
    unittest.main()
