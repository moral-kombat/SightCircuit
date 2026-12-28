"""The bridge's Vulkan pictures on a real Vulkan driver that draws in software (lavapipe), with the pretend runtime.

The runtime of ``tests/fixtures/fake_vrclient.cpp`` copies each image it is named through the bridge's own queue, by the
driver, and logs the checksum of what it got. It shows that this driver runs what the bridge asks of it; the Frame's driver
is another one. In a module of its own because only CI's native job, of the two that run the suite, installs the driver.
"""
import random
import time
import unittest
import zlib

from sightcircuit.hud.contract import BOX_PANEL_CONFIG, HUD_CONFIG, RGBA_BYTES
from sightcircuit.overlay import DEFAULT_BRIDGE, observed_frame_packet
from tests import fake_vrclient, test_shared_pictures as shared
from tests.test_box_panel_bridge import strip_suite as panel
from tests.test_camera_export import software_vulkan_present
from tests.test_fixed_hud_runtime import MS, Run


@unittest.skipUnless(DEFAULT_BRIDGE.is_file() and fake_vrclient.available() and software_vulkan_present(),
                     "Needs scripts/build_overlay_bridge.sh, its SDK checkout, g++ and a software Vulkan driver (lavapipe)")
class SoftwareDriverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = shared.tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, _ = fake_vrclient.runtime(cls.directory.name)
        cls.graphics = {**fake_vrclient.vulkan(cls.directory.name), "FAKE_VK_REAL": "1"}

    def test_the_bytes_of_every_picture_reach_the_runtime_through_the_driver(self):
        panel.Run.count = max(panel.Run.count, 1000)  # Its own numbering: another log than the strip's.
        for layout, made, count in ((HUD_CONFIG, Run, 60), (BOX_PANEL_CONFIG, panel.Run, 30)):
            with self.subTest(layout=layout.layout_id):
                run, sent = made(self, **self.graphics), []
                self.assertEqual(run.wait("ready")["pictures"], "vulkan", run.lines)
                for number in range(1, count + 1):
                    pixels = random.Random(number).randbytes(layout.width_px * layout.height_px * RGBA_BYTES)
                    sent.append(zlib.crc32(pixels))
                    now = time.monotonic_ns()
                    run.send(observed_frame_packet(number, now, now + 950 * MS, layout.width_px, layout.height_px, pixels))
                    run.wait("frame_presented", number)
                code, report = run.finish()
                self.assertEqual((code, report["cleanup_ok"], report["pictures"]["way"], report["pictures"]["vulkan"]),
                                 (0, True, "vulkan", count), report)
                self.assertIn("llvmpipe", report["pictures"]["device"])
                self.assertEqual([one["crc"] for one in run.calls("SetOverlayTexture")[shared.TRIAL:]], sent)
                self.assertEqual((len(run.calls("ShowOverlay")), run.calls("SetOverlayRaw")), (count, []))


if __name__ == "__main__":
    unittest.main()
