"""The bridge's Vulkan pictures (``SIGHTCIRCUIT_PICTURES=vulkan``) on a pretend ``libvulkan`` and a pretend runtime.

``tests/fixtures/fake_overlay_vulkan.cpp`` stands in for ``libvulkan``: it runs what is submitted, late, and notes what the
Vulkan specification forbids. ``tests/fixtures/fake_vrclient.cpp`` stands in for the runtime, which copies each image it is
named through the bridge's own queue. The bridge itself is the real binary in its real mode. What is shown here is which
calls it makes, with which bytes and in which order; not that a headset shows them, and nothing about the Frame's driver.
``tests/test_vulkan_pictures_driver.py`` has the same on a real driver that draws in software.
"""
import random
import time
import unittest
import zlib

from sightcircuit.hud.contract import BOX_PANEL_CONFIG, HUD_CONFIG, RGBA_BYTES
from sightcircuit.overlay import DEFAULT_BRIDGE, observed_frame_packet
from tests import fake_vrclient, test_shared_pictures as shared
from tests.test_fixed_hud_runtime import MARGIN_NS, MS, POLL_NS, Run, tile

W, H = HUD_CONFIG.width_px, HUD_CONFIG.height_px
TRIAL = shared.TRIAL  # Pictures that are clear all over, named before anything is shown: each image twice.
R8G8B8A8_SRGB, OPTIMAL, USAGE = 43, 0, 1 | 2 | 4  # vulkan_core.h; to copy from, to copy into, to sample.
GAMMA = 1  # openvr.h: ColorSpace_Gamma.
UPLOAD_WAIT_NS, IDLE_WAIT_NS = 50 * MS, 1000 * MS  # tools/overlay_bridge_vulkan.cpp


class VulkanCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = shared.tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, _ = fake_vrclient.runtime(cls.directory.name)
        cls.graphics = fake_vrclient.vulkan(cls.directory.name)

    def run_bridge(self, **fake):
        settings = {**self.graphics, **fake}
        return Run(self, **{name: value for name, value in settings.items() if value is not None})

    def send_marked(self, run, count, first=1, life_ns=950 * MS):
        for number in range(first, first + count):
            run.send(tile(number, time.monotonic_ns(), life_ns, mark=number))
            run.wait("frame_presented", number)

    def given(self, run):
        """The images named in the run itself, without the clear ones of the trial."""
        named = run.calls("SetOverlayTexture")
        clear = zlib.crc32(bytes(W * H * RGBA_BYTES))
        self.assertEqual([one["crc"] for one in named[:TRIAL]], [clear] * min(TRIAL, len(named)))
        return named[TRIAL:]

    def finished(self, run, left=False):
        """The final report of a run that ended cleanly, with nothing left of what was made (or, ``left``, all of it)."""
        code, report = run.finish()
        self.assertEqual((code, report["exit_code"], report["cleanup_ok"], report["hide_returned_ok"],
                          report["clear_texture_returned_ok"], report["destroy_returned_ok"]),
                         (0, 0, True, True, True, True), report)
        self.assertEqual(run.calls("vk_wrong"), [])
        made = {name: sum(one["call"] == name for one in fake_vrclient.calls(run.log)) for name in ("vkDestroyDevice", "vkDestroyInstance")}
        if left:
            self.assertEqual(made, {"vkDestroyDevice": 0, "vkDestroyInstance": 0})
        self.assertEqual({one["alive"] for one in run.calls("vkDestroyDevice", "vkDestroyInstance")} - {0}, set())
        return report


@unittest.skipUnless(DEFAULT_BRIDGE.is_file() and fake_vrclient.available(),
                     "Needs scripts/build_overlay_bridge.sh, its SDK checkout and g++")
class VulkanPictureTests(VulkanCase):
    def test_hundreds_of_pictures_are_named_in_order_with_their_own_bytes_and_each_is_shown(self):
        run = self.run_bridge()
        self.assertEqual(run.wait("ready")["pictures"], "vulkan")
        self.assertNotIn("pictures_copied_reason", run.wait("ready"))
        sent, noise = [], random.Random(5)
        for number in range(1, 301):
            pixels = noise.randbytes(W * H * RGBA_BYTES)
            sent.append(zlib.crc32(pixels))
            now = time.monotonic_ns()
            run.send(observed_frame_packet(number, now, now + 950 * MS, W, H, pixels))
        run.wait("frame_presented", 300, timeout=30)
        report = self.finished(run)
        given = self.given(run)
        self.assertEqual([one["crc"] for one in given], sent)
        images = [one["image"] for one in run.calls("SetOverlayTexture")]
        self.assertEqual((len(set(images[:3])), images), (3, images[:3] * (len(images) // 3)))  # Three, in turn.
        self.assertEqual({(one["width"], one["height"], one["format"], one["samples"], one["color_space"], one["family"]) for one in given},
                         {(W, H, R8G8B8A8_SRGB, 1, GAMMA, 1)})
        self.assertEqual((len(run.calls("ShowOverlay")), run.calls("SetOverlayRaw")), (300, []))
        block = report["pictures"]
        self.assertEqual((block["asked"], block["way"], block["vulkan"], block["shared"], block["copied"], block["unchanged_not_sent"],
                          block["not_shared_reason"], block["shared_buffers"], block["device"]),
                         ("vulkan", "vulkan", 300, 0, 0, 0, None, 0, "pretend driver"))
        self.assertGreater(min(block["call_max_ms"], block["call_mean_ms"], block["making_ms"]), 0)
        self.assertEqual((block["runtime_size_after_trial"], block["runtime_size_at_end"]), (f"{W}x{H}",) * 2)

    def test_the_box_panels_pictures_arrive_whole(self):
        from tests.test_box_panel_bridge import strip_suite
        strip_suite.Run.count = max(strip_suite.Run.count, 2000)  # Its own numbering: another log than the strip's.
        layout = BOX_PANEL_CONFIG
        run = strip_suite.Run(self, **self.graphics)
        sent = []
        for number in range(1, 9):
            pixels = random.Random(number).randbytes(layout.width_px * layout.height_px * RGBA_BYTES)
            sent.append(zlib.crc32(pixels))
            now = time.monotonic_ns()
            run.send(observed_frame_packet(number, now, now + 950 * MS, layout.width_px, layout.height_px, pixels))
            run.wait("frame_presented", number)
        self.finished(run)
        self.assertEqual([one["crc"] for one in run.calls("SetOverlayTexture")[TRIAL:]], sent)

    def test_all_that_the_overlay_is_told_is_what_it_is_told_with_copies(self):
        """Every picture given, also one that is up already, and every one shown."""
        told = {}
        for way in ("vulkan", "copies"):
            run = self.run_bridge(SIGHTCIRCUIT_PICTURES=way)
            for number, mark in enumerate((1, 1, 2), 1):
                run.send(tile(number, time.monotonic_ns(), 950 * MS, mark=mark))
                run.wait("frame_presented", number)
            run.send(tile(4, time.monotonic_ns(), 150 * MS, mark=2))
            run.wait("frame_expired")
            run.send(tile(5, time.monotonic_ns(), 950 * MS, mark=2))
            run.wait("frame_presented", 5)
            self.finished(run)
            calls = run.calls("SetOverlayTexture", *shared.strip.DRAWING)
            if way == "vulkan":
                self.assertEqual([one["call"] for one in calls[:TRIAL + 1]], ["HideOverlay", *["SetOverlayTexture"] * TRIAL])
                del calls[1:TRIAL + 1]
            told[way] = [(one["call"].replace("Texture", "Raw") if one["call"] == "SetOverlayTexture" else one["call"],
                          one["visible"], one.get("first")) for one in calls]
        self.assertEqual(told["vulkan"], told["copies"])
        self.assertEqual([name for name, *_ in told["copies"]].count("ShowOverlay"), 5)

    def test_what_is_made_is_what_the_runtime_asks_for(self):
        run = self.run_bridge()
        self.finished(run)
        (instance,), (device,) = run.calls("vkCreateInstance"), run.calls("vkCreateDevice")
        self.assertEqual(instance["extensions"], "VK_KHR_get_physical_device_properties2 VK_KHR_external_memory_capabilities")
        self.assertEqual((device["extensions"], device["family"]), ("VK_KHR_external_memory VK_KHR_external_memory_fd", 1))
        self.assertEqual([(one["format"], one["usage"], one["tiling"], one["width"], one["height"]) for one in run.calls("vkCreateImage")],
                         [(R8G8B8A8_SRGB, USAGE, OPTIMAL, W, H)] * 3)
        self.assertEqual(instance["no_shader_cache"], "true")

    def test_an_image_is_named_only_once_its_upload_has_ended_and_all_goes_after_the_runtime_is_shut_down(self):
        run = self.run_bridge(FAKE_VR_LOG_SYSTEM="1")
        self.send_marked(run, 2)
        self.finished(run)
        calls = run.calls("vkQueueSubmit", "vkWaitForFences", "SetOverlayTexture", "ShowOverlay", "DestroyOverlay", "Cleanup",
                          "vkDestroyDevice", "vkDestroyInstance")
        upload = ["vkQueueSubmit", "vkWaitForFences", "SetOverlayTexture"]
        first = next(at for at, one in enumerate(calls) if one["call"] == "vkQueueSubmit")
        self.assertEqual([one["call"] for one in calls[first:]],
                         [*upload * TRIAL, *[*upload, "ShowOverlay"] * 2, "DestroyOverlay", "Cleanup",
                          "vkQueueSubmit", "vkWaitForFences", "vkDestroyDevice", "vkDestroyInstance"])
        self.assertEqual({(one["signaled"], one["timeout_ns"]) for one in run.calls("vkWaitForFences")},
                         {(1, UPLOAD_WAIT_NS), (1, IDLE_WAIT_NS)})
        self.assertEqual([one["upload"] for one in run.calls("vkQueueSubmit")], [1] * (TRIAL + 2) + [0])

    def test_every_step_that_can_fail_before_the_start_leaves_a_run_with_copies_that_says_why(self):
        lost = {"FAKE_VK_RESULT": "-4"}  # VK_ERROR_DEVICE_LOST
        cases = [("runtime_lacks_the_interface", {"FAKE_VR_VULKAN": None}), ("libvulkan_not_found", {"FAKE_VK_ABSENT": "1"}),
                 ("libvulkan_incomplete", {"FAKE_VK_FAIL": "vkCreateInstance:missing"}),
                 ("libvulkan_incomplete", {"FAKE_VK_FAIL": "vkQueueSubmit:missing"}),
                 ("libvulkan_incomplete", {"FAKE_VK_FAIL": "vkDestroyInstance:missing"}),
                 ("runtime_names_no_device", {"FAKE_VR_VULKAN": "nodevice"}), ("no_graphics_queue", {"FAKE_VK_QUEUES": "compute"}),
                 ("upload_timed_out", {"FAKE_VK_STUCK": "3"}),
                 ("vkQueueSubmit:VkResult=-4", {"FAKE_VK_FAIL": "vkQueueSubmit:2", **lost}),
                 ("vkWaitForFences:VkResult=-4", {"FAKE_VK_FAIL": "vkWaitForFences:6", **lost}),
                 ("SetOverlayTexture:VROverlayError_RequestFailed", {"FAKE_VR_SetOverlayTexture_FAIL": "4"}),
                 ("image_failed", {"FAKE_VR_IMAGE_FAILS": "5"})]
        cases += [(f"{name.partition(':')[0]}:VkResult=-3", {"FAKE_VK_FAIL": name}) for name in (
            "vkCreateInstance", "vkCreateDevice", "vkCreateBuffer", "vkAllocateMemory", "vkBindBufferMemory", "vkMapMemory",
            "vkCreateCommandPool", "vkCreateFence", "vkCreateFence:2", "vkCreateImage", "vkCreateImage:3", "vkAllocateMemory:2",
            "vkBindImageMemory:2", "vkAllocateCommandBuffers:3", "vkBeginCommandBuffer", "vkEndCommandBuffer:2", "vkResetFences")]
        for reason, fake in cases:
            with self.subTest(reason=reason, fake=fake):
                run = self.run_bridge(**fake)
                ready = run.wait("ready")
                self.assertEqual((ready["pictures"], ready["pictures_copied_reason"]), ("copied", reason))
                self.send_marked(run, 2)
                report = self.finished(run, left=reason == "upload_timed_out")
                block = report["pictures"]
                self.assertEqual((block["asked"], block["way"], block["not_shared_reason"], block["copied"], block["vulkan"]),
                                 ("vulkan", "copied", reason, 2, 0))
                self.assertEqual([one["first"] for one in run.calls("SetOverlayRaw")], [1, 2])
                self.assertEqual((len(run.calls("ShowOverlay")), run.named("pictures_copied")), (2, []))
                # What was made goes again, and only at the end.
                never = (reason in ("libvulkan_not_found", "runtime_lacks_the_interface", "upload_timed_out")
                         or fake.get("FAKE_VK_FAIL", "").startswith(("vkCreateInstance", "vkDestroyInstance")))
                self.assertEqual(len(run.calls("vkDestroyInstance")), 0 if never else 1)
                if not never:
                    self.assertGreater(run.calls("vkDestroyInstance")[0]["start_ns"], run.calls("DestroyOverlay")[0]["end_ns"])

    def test_what_fails_in_a_run_makes_way_for_copies_at_once_and_a_line_says_so(self):
        lost = {"FAKE_VK_RESULT": "-4"}
        for reason, fake, named in (
                ("SetOverlayTexture:VROverlayError_RequestFailed", {"FAKE_VR_SetOverlayTexture_FAIL": str(TRIAL + 2)}, 1),
                ("vkQueueSubmit:VkResult=-4", {"FAKE_VK_FAIL": f"vkQueueSubmit:{TRIAL + 2}", **lost}, 1),
                ("vkWaitForFences:VkResult=-4", {"FAKE_VK_FAIL": f"vkWaitForFences:{TRIAL + 2}", **lost}, 1),
                ("vkResetFences:VkResult=-1", {"FAKE_VK_FAIL": f"vkResetFences:{TRIAL + 2}", "FAKE_VK_RESULT": "-1"}, 1),
                ("upload_timed_out", {"FAKE_VK_STUCK": str(TRIAL + 2)}, 1),
                ("image_failed", {"FAKE_VR_IMAGE_FAILS": str(TRIAL + 2)}, 2)):
            with self.subTest(reason=reason):
                run = self.run_bridge(**fake)
                self.assertEqual(run.wait("ready")["pictures"], "vulkan")
                self.send_marked(run, 2)
                self.assertEqual(run.wait("pictures_copied")["reason"], reason)
                self.send_marked(run, 2, first=3)
                block = self.finished(run, left=reason == "upload_timed_out")["pictures"]
                self.assertEqual((block["asked"], block["way"], block["not_shared_reason"], block["vulkan"], block["copied"]),
                                 ("vulkan", "copied", reason, named, 4 - named))
                self.assertEqual([one["first"] for one in self.given(run)][:named], [1, 2][:named])
                self.assertEqual([one["first"] for one in run.calls("SetOverlayRaw")], [1, 2, 3, 4][named:])
                self.assertEqual((len(run.calls("ShowOverlay")), len(run.named("pictures_copied"))), (4, 1))

    def test_an_upload_that_never_ends_holds_up_no_deadline_and_no_end(self):
        run = self.run_bridge(FAKE_VK_STUCK=str(TRIAL + 2))
        self.send_marked(run, 1)
        run.send(tile(2, time.monotonic_ns(), 200 * MS, mark=2))
        expired = run.wait("frame_expired")
        self.assertEqual((expired["frame_id"], expired["outcome"], expired["hide_ok"]), (2, "hidden", True))
        self.assertLess(expired["hide_returned_ns"] - expired["deadline_ns"], POLL_NS + MARGIN_NS)
        began = time.monotonic_ns()
        block = self.finished(run, left=True)["pictures"]
        self.assertLess(time.monotonic_ns() - began, 4 * IDLE_WAIT_NS)  # The paced retirement, and one wait.
        self.assertLess(block["call_max_ms"], (UPLOAD_WAIT_NS + MARGIN_NS) / MS)
        self.assertGreaterEqual(block["call_max_ms"], UPLOAD_WAIT_NS / MS)
        waits = [one for one in run.calls("vkWaitForFences") if not one["signaled"]]
        self.assertEqual([one["timeout_ns"] for one in waits], [UPLOAD_WAIT_NS, IDLE_WAIT_NS])

    def test_a_deadline_that_passes_during_such_an_upload_shows_nothing_and_takes_the_old_picture_down(self):
        run = self.run_bridge(FAKE_VK_STUCK=str(TRIAL + 2))
        self.send_marked(run, 1)
        now = time.monotonic_ns()
        run.send(tile(2, now, 25 * MS, mark=2))
        expired = run.wait("frame_expired")
        self.assertLess(expired["hide_returned_ns"] - (now + 25 * MS), UPLOAD_WAIT_NS + POLL_NS + MARGIN_NS)
        self.assertEqual((len(run.calls("ShowOverlay")), run.calls("HideOverlay")[-1]["visible"]), (1, False))
        self.finished(run, left=True)

    def test_unless_asked_for_nothing_of_vulkan_is_touched(self):
        for asked in (None, "", "copies", "shared", "shared-shown", "Vulkan"):
            with self.subTest(asked=asked):
                run = self.run_bridge(SIGHTCIRCUIT_PICTURES=asked)
                self.assertEqual(run.wait("ready")["pictures"], "copied")
                self.send_marked(run, 1)
                self.finished(run)
                self.assertEqual([one for one in fake_vrclient.calls(run.log) if one["call"].startswith(("vk", "load_vulkan"))], [])


vulkan_suite = shared.suite_on_shared_pictures()


class VulkanRuntimeTests(vulkan_suite.FixedHudRuntimeTests):
    """Every test of the strip's suite: the deadlines, the hides, the refusals and the retirement hold with Vulkan images."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.graphics = fake_vrclient.vulkan(cls.directory.name)


if __name__ == "__main__":
    unittest.main()
