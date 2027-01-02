"""The bridge's ``--fixed-hud`` mode executed for real, against a fake runtime (work-order item L7).

``tests/fixtures/fake_vrclient.cpp`` is a ``vrclient.so`` that the SDK's
loader finds through ``VR_PATHREG_OVERRIDE``. It displays nothing; it logs the
bridge's overlay calls with their ``CLOCK_MONOTONIC`` times and can delay or
fail them. These tests therefore run the real binary's real-output path: the
hide at a deadline, a slow upload, a slow or failing hide, the refusals with
their cleanup. They show what the bridge calls and when. They do not show
what a headset displays, and no time here is a Frame measurement.
"""
import json
import os
from pathlib import Path
import signal
import struct
import subprocess
from subprocess import run as run_process  # Not through ``subprocess``: the box panel's suite replaces that name.
import tempfile
import threading
import time
import unittest

from sightcircuit.hud.contract import (HUD_CONFIG, MAX_DISPLAY_AGE_NS, OBSERVATION_FUTURE_TOLERANCE_NS,
                                       OBSERVED_FRAME_PREFIX_FORMAT, OPCODE_EXPIRING_FRAME, OPCODE_FRAME,
                                       OPCODE_OBSERVED_FRAME, OPCODE_STOP, RGBA_BYTES)
from sightcircuit.overlay import (BRIDGE_INPUT_POLL_NS, DEFAULT_BRIDGE, PanelSettings, observed_frame_packet, packet,
                                  visibility_packet)
from tests import fake_vrclient

MS = 1_000_000
POLL_NS = BRIDGE_INPUT_POLL_NS
MARGIN_NS = 150 * MS  # this host's scheduling of the bridge process; never part of a claim about the bridge
WIDTH, HEIGHT = HUD_CONFIG.width_px, HUD_CONFIG.height_px
DRAWING = ("SetOverlayRaw", "ShowOverlay", "HideOverlay", "ClearOverlayTexture", "DestroyOverlay")


def tile(frame_id, observed_ns, life_ns, mark=0, *, width=WIDTH, height=HEIGHT):
    """An observed frame whose first byte is ``mark``, so the fake's log tells tiles apart."""
    return observed_frame_packet(frame_id, observed_ns, observed_ns + life_ns, width, height,
                                 bytes([mark]) + bytes(width * height * RGBA_BYTES - 1))


class Run:
    """One ``--fixed-hud`` bridge on the fake runtime: its lines as they arrive, and the fake's call log."""

    count = 0

    def __init__(self, case, **fake):
        self.case = case
        Run.count += 1
        # This source is loaded under other names too, each with a count of its own, and a case may use two of them.
        self.log = Path(case.directory.name) / f"calls-{__name__}-{Run.count}.jsonl"
        env = {**os.environ, **case.runtime_env, "FAKE_VR_LOG": str(self.log), **fake}
        # Unbuffered, as the product's client opens it (``sightcircuit.overlay``): a refused packet's bytes then
        # stay in no buffer, which ``close()`` would flush into the broken pipe and raise for (CPython 3.14).
        self.process = subprocess.Popen([str(DEFAULT_BRIDGE), "--fixed-hud"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env, bufsize=0)
        case.addCleanup(self.kill)
        self.lines, self.arrived = [], threading.Condition()
        self.received = []  # When each line was read here (this clock is the bridge's monotonic clock too).
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()
        ready = self.wait("ready")
        case.assertEqual((ready["fixed_hud"], ready["frame_expiry_supported"], ready["observed_frames_supported"],
                          ready["runtime_initialized"], ready["validation_only"]), (True, True, True, True, False))

    def read(self):
        for line in self.process.stdout:
            with self.arrived:
                self.received.append(time.monotonic_ns())
                self.lines.append(json.loads(line))
                self.arrived.notify_all()

    def line_received_ns(self, line):
        return next(at for candidate, at in zip(self.lines, self.received) if candidate is line)

    def kill(self):
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait(timeout=5)
        self.reader.join(timeout=5)
        for stream in (self.process.stdin, self.process.stdout):
            stream.close()

    def send(self, data, *, may_be_refused=False):
        try:
            view = memoryview(data)
            while view:  # an unbuffered pipe may take a part; the rest still meets a broken pipe, as buffered
                view = view[self.process.stdin.write(view):]
        except BrokenPipeError:
            if not may_be_refused:  # a packet refused on its header: the bridge is gone before the payload is
                raise

    def wait(self, event, count=1, timeout=8):
        """The ``count``-th line named ``event``; fails when the bridge ends or the time runs out first.

        A bridge that has exited is judged only once the reader has read all it wrote: the awaited line may be
        its last, written just before it exited and not yet appended. The lock is held from the search to the
        check, so a reader found ended there had appended every line before the search.
        """
        end = time.monotonic() + timeout
        with self.arrived:
            while True:
                found = [line for line in self.lines if line["event"] == event]
                if len(found) >= count:
                    return found[count - 1]
                if not self.reader.is_alive():
                    self.case.assertIsNone(self.process.poll(), self.lines[-1:])
                self.case.assertGreater(end - time.monotonic(), 0, f"no {event} #{count}: {self.lines}")
                self.arrived.wait(0.05)

    def finish(self, stop=True, timeout=8):
        """Stop (or just await) the bridge; returns ``(exit code, final report)``."""
        if stop and self.process.poll() is None:
            try:
                self.send(packet(OPCODE_STOP))
                self.process.stdin.close()
            except (BrokenPipeError, ValueError):
                pass
        code = self.process.wait(timeout=timeout)
        self.reader.join(timeout=5)
        return code, self.lines[-1]

    def calls(self, *names):
        return [call for call in fake_vrclient.calls(self.log) if call["call"] in (names or DRAWING)]

    def named(self, name):
        return [line for line in self.lines if line["event"] == name]


@unittest.skipUnless(DEFAULT_BRIDGE.is_file() and fake_vrclient.available(),
                     "Needs scripts/build_overlay_bridge.sh, its SDK checkout and g++")
class FixedHudRuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.runtime_env, _ = fake_vrclient.runtime(cls.directory.name)

    def assert_retired(self, run, report, *, code=0):
        """The overlay was hidden, cleared and destroyed, and nothing was shown or uploaded afterwards."""
        self.assertEqual((report["exit_code"], report["cleanup_ok"], report["hide_returned_ok"],
                          report["clear_texture_returned_ok"], report["destroy_returned_ok"]),
                         (code, True, True, True, True), report)
        self.assertEqual([call["call"] for call in run.calls()][-3:],
                         ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
        self.assertIs(run.calls()[-1]["visible"], False)

    def test_the_placement_is_applied_once_and_a_tile_is_hidden_at_its_deadline_with_silent_stdin(self):
        run = Run(self)
        start = time.monotonic_ns()
        run.send(tile(1, start, 250 * MS, mark=9))
        expired = run.wait("frame_expired")
        time.sleep(0.3)  # silence after the expiry: nothing more may be shown
        code, report = run.finish()
        self.assertEqual((code, report["status"], report["frames_received"], report["frames_submitted"],
                          report["observed_frames_received"], report["expired_frames"]), (0, "closed", 1, 1, 1, 1))
        # The deadline, the frame's own identity and observation, and the hide that took it down.
        self.assertEqual((expired["deadline_ns"], expired["frame_id"], expired["frame_observed_ns"],
                          expired["outcome"]), (start + 250 * MS, 1, start, "hidden"))
        self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"], expired["texture_cleared"],
                          expired["already_not_visible"]), (True, False, False, False))
        self.assertGreaterEqual(expired["observed_ns"], expired["deadline_ns"])
        self.assertLess(expired["observed_ns"] - expired["deadline_ns"], POLL_NS + MARGIN_NS)
        self.assertLessEqual(expired["observed_ns"], expired["hide_called_ns"])
        self.assertLessEqual(expired["hide_called_ns"], expired["hide_returned_ns"])
        # The fake's own record of the same calls: upload, show, then the hide at the deadline, and no texture call
        # until the retirement's own hide.
        drawing = run.calls()
        self.assertEqual([call["call"] for call in drawing[:5]],
                         ["HideOverlay", "SetOverlayRaw", "ShowOverlay", "HideOverlay", "HideOverlay"])
        upload, show, hide = drawing[1], drawing[2], drawing[3]
        self.assertEqual((upload["width"], upload["height"], upload["depth"], upload["first"]), (WIDTH, HEIGHT, 4, 9))
        self.assertLess(show["end_ns"], expired["deadline_ns"])
        self.assertGreaterEqual(hide["start_ns"], expired["deadline_ns"])
        self.assertEqual((hide["start_ns"] >= expired["hide_called_ns"], hide["end_ns"] <= expired["hide_returned_ns"],
                          hide["visible"]), (True, True, False))
        self.assertEqual(len(run.calls("ShowOverlay")), 1)
        self.assert_retired(run, report)
        # The placement: the contract's, set once at connect and never again.
        placement = fake_vrclient.calls(run.log)
        width = [call for call in placement if call["call"] == "SetOverlayWidthInMeters"]
        alpha = [call for call in placement if call["call"] == "SetOverlayAlpha"]
        transform = [call for call in placement if call["call"] == "SetOverlayTransformTrackedDeviceRelative"]
        self.assertEqual((len(width), len(alpha), len(transform)), (1, 1, 1))
        self.assertAlmostEqual(width[0]["value"], HUD_CONFIG.panel_width_m, places=5)
        self.assertAlmostEqual(alpha[0]["value"], HUD_CONFIG.opacity, places=5)
        for axis, value in (("x", HUD_CONFIG.x_m), ("y", HUD_CONFIG.y_m), ("z", -HUD_CONFIG.distance_m)):
            self.assertAlmostEqual(transform[0][axis], value, places=5, msg=axis)

    def test_a_half_sent_next_packet_cannot_hold_a_tile_past_its_deadline(self):
        for split in (5, 40):  # inside the header, inside the payload
            with self.subTest(split=split):
                run = Run(self)
                start = time.monotonic_ns()
                run.send(tile(1, start, 200 * MS))
                run.wait("frame_submitted")
                following = tile(2, time.monotonic_ns(), 400 * MS, mark=2)
                run.send(following[:split])
                expired = run.wait("frame_expired")
                self.assertEqual((expired["frame_id"], expired["outcome"], expired["hide_ok"]), (1, "hidden", True))
                self.assertLess(expired["hide_returned_ns"] - expired["deadline_ns"], POLL_NS + MARGIN_NS)
                run.send(following[split:])
                second = run.wait("frame_expired", 2)
                self.assertEqual((second["frame_id"], second["outcome"]), (2, "hidden"))
                code, report = run.finish()
                self.assertEqual((code, report["frames_received"], report["expired_frames"]), (0, 2, 2))
                self.assert_retired(run, report)

    def test_an_upload_that_returns_after_the_deadline_is_never_shown(self):
        # Nothing is up; the tile's upload takes 700 ms and its deadline is 250 ms away.
        run = Run(self, FAKE_VR_SetOverlayRaw_DELAY_MS="700")
        start = time.monotonic_ns()
        run.send(tile(1, start, 250 * MS, mark=1))
        expired = run.wait("frame_expired")
        code, report = run.finish()
        self.assertEqual((expired["frame_id"], expired["deadline_ns"], expired["outcome"], expired["hide_ok"],
                          expired["api_visible_after_hide"], expired["texture_cleared"]),
                         (1, start + 250 * MS, "expired_before_show", True, False, False))
        upload = run.calls("SetOverlayRaw")[0]
        self.assertGreater(upload["end_ns"], expired["deadline_ns"])
        self.assertGreaterEqual(expired["observed_ns"], upload["end_ns"])
        self.assertEqual(run.calls("ShowOverlay"), [])  # the late return initiated no show
        self.assertEqual((code, report["frames_expired_in_upload"], report["expired_frames"],
                          report["content_current"]), (0, 1, 1, False))
        self.assert_retired(run, report)

    def test_a_stalled_upload_records_the_old_tiles_expiry_and_does_not_show_its_late_successor(self):
        # Tile A is up with 300 ms to live; B arrives at 100 ms with 700 ms to live and its upload stalls 1.2 s.
        run = Run(self, FAKE_VR_SetOverlayRaw_DELAY_MS="0,1200")
        start = time.monotonic_ns()
        run.send(tile(1, start, 300 * MS, mark=1))
        run.wait("frame_submitted")
        time.sleep(0.1)
        second = time.monotonic_ns()
        run.send(tile(2, second, 700 * MS, mark=2))
        run.wait("frame_expired", 2)
        code, report = run.finish()
        first, late = run.named("frame_expired")
        stalled = run.calls("SetOverlayRaw")[1]
        # A's expiry is recorded under A's own deadline, with how late it was noticed: the upload's return.
        self.assertEqual((first["frame_id"], first["deadline_ns"], first["outcome"]), (1, start + 300 * MS, "replaced"))
        self.assertNotIn("hide_returned_ns", first)
        self.assertGreaterEqual(first["observed_ns"], stalled["end_ns"])
        self.assertGreater(first["observed_ns"] - first["deadline_ns"], 800 * MS)  # the stall, stated, not hidden
        # B's deadline passed during its own upload: it is withdrawn, never shown by a show call.
        self.assertEqual((late["frame_id"], late["deadline_ns"], late["outcome"], late["hide_ok"],
                          late["api_visible_after_hide"]), (2, second + 700 * MS, "expired_before_show", True, False))
        shows = run.calls("ShowOverlay")
        self.assertEqual(len(shows), 1)
        self.assertLess(shows[0]["end_ns"], stalled["start_ns"])
        hide = [call for call in run.calls("HideOverlay") if call["start_ns"] >= stalled["end_ns"]][0]
        self.assertLess(hide["end_ns"] - stalled["end_ns"], MARGIN_NS)  # taken down as soon as the call returned
        self.assertEqual((code, report["expired_frames"], report["frames_expired_in_upload"]), (0, 2, 1))
        self.assert_retired(run, report)

    def test_a_slow_hide_is_visible_in_the_record(self):
        # The second HideOverlay (the first is the connect's) takes 600 ms.
        run = Run(self, FAKE_VR_HideOverlay_DELAY_MS="0,600")
        start = time.monotonic_ns()
        run.send(tile(1, start, 200 * MS))
        expired = run.wait("frame_expired")
        code, report = run.finish()
        self.assertLess(expired["observed_ns"] - expired["deadline_ns"], POLL_NS + MARGIN_NS)
        self.assertGreaterEqual(expired["hide_returned_ns"] - expired["hide_called_ns"], 600 * MS)
        self.assertGreaterEqual(expired["hide_returned_ns"] - expired["deadline_ns"], 600 * MS)
        self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"]), (True, False))
        self.assert_retired(run, report)
        self.assertEqual(code, 0)

    def test_a_failing_hide_and_an_overlay_that_stays_visible_end_the_run_after_the_record(self):
        for fake, error in (({"FAKE_VR_HideOverlay_FAIL": "2"}, "HideOverlay:VROverlayError_RequestFailed"),
                            ({"FAKE_VR_STICKY_VISIBLE": "1"}, "overlay_visible_after_hide")):
            with self.subTest(error=error):
                run = Run(self, **fake)
                run.send(tile(1, time.monotonic_ns(), 200 * MS))
                expired = run.wait("frame_expired")
                code, report = run.finish(stop=False)
                self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"]),
                                 (error == "overlay_visible_after_hide", True))
                if expired["hide_ok"]:  # Never settled within the bound: judged only once the bound had passed.
                    self.assertEqual((expired["withdrawal_settled"], expired["settled_by"], expired["api_hidden_ns"],
                                      expired["hidden_event_ns"]), (False, None, None, None))
                    self.assertGreaterEqual(run.line_received_ns(expired) - expired["hide_returned_ns"], 250 * MS)
                if not expired["hide_ok"]:
                    self.assertEqual(expired["hide_error"], "VROverlayError_RequestFailed")
                self.assertEqual((code, report["status"], report["error"]), (1, "error", error))
                # Cleanup still runs every retirement call, and the overlay is destroyed.
                self.assertTrue(report["overlay_retirement_attempted"])
                self.assertEqual([call["call"] for call in run.calls()][-3:],
                                 ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
                self.assertTrue(report["destroy_returned_ok"])
                self.assertEqual(len(run.calls("ShowOverlay")), 1)

    def test_a_hide_that_takes_effect_later_is_settled_by_the_api_reading_or_by_the_hidden_event(self):
        # The Frame's runtime: HideOverlay returns OK and IsOverlayVisible answers true in that instant. The tile is
        # down once the API reading goes false or the hidden event comes, within 250 ms after the hide returned;
        # the line keeps the instant answer and says what settled it and when, each after the hide returned.
        for fake, settled_by in (({"FAKE_VR_HIDE_LAG_MS": "80"}, "api_reading"),
                                 ({"FAKE_VR_HIDE_LAG_MS": "80", "FAKE_VR_HIDE_EVENT_ONLY": "650"}, "hidden_event"),
                                 ({}, "api_reading")):
            with self.subTest(fake=fake):
                run = Run(self, **fake)
                run.send(tile(1, time.monotonic_ns(), 200 * MS))
                expired = run.wait("frame_expired")
                code, report = run.finish()
                lagging = "FAKE_VR_HIDE_LAG_MS" in fake
                self.assertEqual((expired["hide_ok"], expired["api_visible_after_hide"], expired["withdrawal_settled"],
                                  expired["settled_by"], expired["settle_bound_ms"]),
                                 (True, lagging, True, settled_by, 250.0))
                self.assertIsNotNone(expired["hidden_event_after_hide_ms"])  # Both are recorded, whichever settled.
                if settled_by == "hidden_event":
                    self.assertIsNone(expired["api_hidden_ns"])
                else:
                    self.assertLess(expired["api_hidden_after_hide_ms"], 250)
                if lagging:
                    self.assertGreaterEqual(expired["hidden_event_after_hide_ms"], 75)
                    self.assertLess(expired["hidden_event_after_hide_ms"], 250)
                self.assertEqual((code, report["expired_frames"]), (0, 1))
                self.assert_retired(run, report)

    def test_a_frame_arriving_while_a_hide_settles_ends_the_wait_and_is_shown_by_the_bound(self):
        # The hide takes effect 300 ms late; a new frame 50 ms after the expiry ends the withdrawal's wait (its line
        # says its pixels were replaced before anything settled), and is shown once that hide is answered or, as
        # here, the 250 ms bound has passed: never a show over a hide still unanswered within the bound.
        run = Run(self, FAKE_VR_HIDE_LAG_MS="300")
        run.send(tile(1, time.monotonic_ns(), 200 * MS, mark=1))
        run.wait("frame_submitted")
        time.sleep(0.25)
        sent = time.monotonic_ns()
        run.send(tile(2, sent, 600 * MS, mark=2))
        expired = run.wait("frame_expired")
        presented = run.wait("frame_presented", 2)
        code, report = run.finish()
        self.assertEqual((expired["frame_id"], expired["withdrawal_settled"], expired["settled_by"]),
                         (1, False, "next_frame"))
        self.assertEqual(presented["frame_id"], 2)
        self.assertLess(presented["presented_ns"] - sent, 250 * MS + MARGIN_NS)
        # Its show waited out the withdrawal's bound (less the 25 ms in which a frame still supersedes the wait).
        shows = [call for call in run.calls("ShowOverlay") if call["start_ns"] > expired["hide_returned_ns"]]
        self.assertGreaterEqual(shows[0]["start_ns"] - expired["hide_returned_ns"], 225 * MS)
        self.assertLess(run.line_received_ns(expired), run.line_received_ns(presented))  # The lines stay in order.
        # The retirement's own hide also takes effect 300 ms late, past the 250 ms bound: unconfirmed, so the
        # cleanup is not called clean (L23 native review, finding 2), though every step still ran, paced.
        self.assertEqual(code, 1)
        self.assert_paced(fake_vrclient.calls(run.log), report, confirmed=False)

    # The runtime models of a hide that a show follows before the hide has taken effect (the fake's knobs): the
    # show cancels the hide still due, with an event for every call (the fake's default), or events only on a
    # change (the header's literal reading), or hidden events only on a change; every hide answered in call order
    # before the show; the hidden event first and the reading 650 ms later; events 30 ms late, in order; every call
    # applied in order, nothing cancelled.
    OVERTAKE_MODELS = (("cancel", {}), ("cancel_events_on_change", {"FAKE_VR_EVENTS_ON_CHANGE_ONLY": "1"}),
                       ("cancel_hidden_on_change", {"FAKE_VR_HIDDEN_ON_CHANGE_ONLY": "1"}),
                       ("hides_answered_first", {"FAKE_VR_SHOW_FLUSHES_HIDES": "1"}),
                       ("hidden_event_first", {"FAKE_VR_HIDE_EVENT_ONLY": "650"}),
                       ("late_events", {"FAKE_VR_EVENT_DELAY_MS": "30"}))

    def assert_clean_and_confirmed(self, run, code, report):
        self.assertEqual((code, report["status"], report.get("cleanup_failure_reason"),
                          report["retirement_hide_confirmed"]), (0, "closed", None, True), report)
        self.assert_retired(run, report)
        self.assertIn(report["retirement_times"]["hide_confirmed_by"], ("api_reading", "hidden_event"))

    def test_a_show_right_after_a_take_down_never_leaves_the_retirements_hide_unconfirmed(self):
        # A take-down, then the next frame and a show request at once, while the take-down's hide is still to take
        # effect (10 ms late, as the Frame showed in E110): the show waits for that hide's answer, so no runtime
        # can drop the hide unanswered, and the retirement's own hide is confirmed by its own answer.
        for name, model in self.OVERTAKE_MODELS + (("ordered", {"FAKE_VR_ORDERED_LAG_MS": "10"}),):
            with self.subTest(model=name):
                lag = {} if "FAKE_VR_ORDERED_LAG_MS" in model else {"FAKE_VR_HIDE_LAG_MS": "10"}
                run = Run(self, **lag, **model)
                run.send(tile(1, time.monotonic_ns(), 900 * MS, mark=1))
                run.wait("frame_presented")
                run.send(visibility_packet(1, False))
                run.wait("hide_returned")
                run.send(tile(2, time.monotonic_ns(), 900 * MS, mark=2) + visibility_packet(2, True))
                shown = run.wait("show_returned")
                code, report = run.finish()
                self.assertEqual(shown["call"], "ShowOverlay")
                calls = run.calls("ShowOverlay", "HideOverlay")
                self.assertEqual([call["call"] for call in calls][-3:], ["HideOverlay", "ShowOverlay", "HideOverlay"])
                self.assert_clean_and_confirmed(run, code, report)

    def test_a_frame_right_after_an_expirys_hide_never_leaves_the_retirements_hide_unconfirmed(self):
        # A shown tile expires and its withdrawal's hide takes effect 60 ms late; the next frame arrives 25 ms after
        # the deadline, inside that lag: it waits for the hide's answer, which settles the withdrawal, and is then
        # shown, so the record of outstanding calls never keeps a hide that nothing will answer (no
        # overlay_visible_after_hide later, and the retirement confirmed).
        for name, model in self.OVERTAKE_MODELS:
            with self.subTest(model=name):
                run = Run(self, FAKE_VR_HIDE_LAG_MS="60", **model)
                start = time.monotonic_ns()
                run.send(tile(1, start, 200 * MS, mark=1))
                run.wait("frame_presented")
                time.sleep(max(0, start + 225 * MS - time.monotonic_ns()) / 1e9)
                run.send(tile(2, time.monotonic_ns(), 200 * MS, mark=2))
                expired = run.wait("frame_expired")
                run.wait("frame_presented", 2)
                time.sleep(0.5)  # the second tile expires, and nothing presents over its withdrawal: it must settle
                code, report = run.finish()
                self.assert_clean_and_confirmed(run, code, report)
                self.assertEqual((expired["frame_id"], expired["withdrawal_settled"]), (1, True))
                self.assertIn(expired["settled_by"], ("api_reading", "hidden_event"))
                self.assertEqual(run.named("frame_expired")[1]["withdrawal_settled"], True)

    def test_a_show_that_waited_for_a_hide_never_shows_a_tile_past_its_deadline(self):
        # A take-down, then a frame with 30 ms to live and a show request at once, while the take-down's hide takes
        # effect 60 ms late: the show waits for that hide, the deadline passes meanwhile, and the tile is withdrawn,
        # not shown: no ShowOverlay starts at or after the tile's deadline, and the run ends clean. (A show made
        # just before ShowOverlay, after the deadlines were judged, would show it about 30 ms late. The test guards the
        # wait's place before the deadlines are judged; the bridge before L28 fails it only on the main defect.)
        run = Run(self, FAKE_VR_HIDE_LAG_MS="60")
        run.send(tile(1, time.monotonic_ns(), 900 * MS, mark=1))
        run.wait("frame_presented")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        observed = time.monotonic_ns()
        run.send(tile(2, observed, 30 * MS, mark=2) + visibility_packet(2, True))
        self.assertEqual(run.wait("frame_presented", 2)["frame_id"], 2)  # Its pixels are up, on a hidden panel.
        run.wait("show_returned")
        time.sleep(0.3)
        code, report = run.finish()
        late_shows = [call for call in run.calls("ShowOverlay") if call["start_ns"] >= observed + 30 * MS]
        self.assertEqual(late_shows, [])
        self.assert_clean_and_confirmed(run, code, report)

    def test_a_hide_never_answered_still_ends_the_run_unclean_and_the_show_waits_only_the_bound(self):
        # The overlay never answers hidden: the show after the take-down waits the 250 ms bound, no longer, and is
        # made; the retirement's hide is still unconfirmed, the run ends unclean, every step still ran, paced.
        run = Run(self, FAKE_VR_STICKY_VISIBLE="1")
        run.send(tile(1, time.monotonic_ns(), 900 * MS, mark=1))
        run.wait("frame_presented")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        sent = time.monotonic_ns()
        run.send(visibility_packet(2, True))
        shown = run.wait("show_returned")
        code, report = run.finish()
        waited = shown["returned_ns"] - sent  # The wait comes before the request's lines.
        self.assertGreaterEqual(waited, 250 * MS)
        self.assertLess(waited, 250 * MS + MARGIN_NS)
        self.assertEqual((code, report["status"], report["cleanup_failure_reason"]),
                         (1, "cleanup_failure", "retirement_hide_unconfirmed"), report)
        self.assert_paced(fake_vrclient.calls(run.log), report, confirmed=False)

    def test_a_hide_waited_out_once_holds_no_later_show(self):
        # The overlay never answers hidden: the show after the take-down waits the bound once and is made. That hide
        # is marked waited out and not waited for again: the next two frames are shown at once, not each after
        # another 250 ms wait (on the first version of the wait, frame 2 was refused expired_on_arrival).
        run = Run(self, FAKE_VR_STICKY_VISIBLE="1")
        run.send(tile(1, time.monotonic_ns(), 900 * MS, mark=1))
        run.wait("frame_presented")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        run.send(visibility_packet(2, True))
        run.wait("show_returned")
        start = time.monotonic_ns()
        run.send(tile(2, start, 100 * MS, mark=2))
        second = run.wait("frame_presented", 2)
        time.sleep(max(0, start + 90 * MS - time.monotonic_ns()) / 1e9)
        sent = time.monotonic_ns()
        run.send(tile(3, sent, 900 * MS, mark=3))
        presented = run.wait("frame_presented", 3)
        run.finish()
        self.assertLess(second["presented_ns"] - start, MARGIN_NS)
        self.assertLess(presented["presented_ns"] - sent, MARGIN_NS)

    def test_after_a_hide_unanswered_past_the_bound_frames_are_shown_at_once_and_no_tile_outlives_its_deadline(self):
        # The take-down's hide takes effect 300 ms late and the show request after it waits the 250 ms bound and is
        # then made, so the runtime drops that hide and the record keeps it for good. No later packet waits for it
        # again: a frame sent 150 ms before the shown tile's deadline replaces it before that deadline, every later
        # frame is presented at once, and the run still ends unconfirmed, as before.
        run = Run(self, FAKE_VR_HIDE_LAG_MS="300")
        start = time.monotonic_ns()
        run.send(tile(1, start, 600 * MS, mark=1))
        run.wait("frame_presented")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        time.sleep(0.02)
        run.send(visibility_packet(2, True))
        self.assertEqual(run.wait("show_returned")["call"], "ShowOverlay")
        time.sleep(max(0, start + 450 * MS - time.monotonic_ns()) / 1e9)
        sent = []
        for frame_id in range(2, 6):
            sent.append(time.monotonic_ns())
            run.send(tile(frame_id, sent[-1], 900 * MS, mark=frame_id))
            time.sleep(0.06)
        presented = [run.wait("frame_presented", count) for count in range(2, 6)]
        code, report = run.finish()
        replacing = [call for call in run.calls("SetOverlayRaw", "HideOverlay") if call["start_ns"] > sent[0]][0]
        self.assertLess(replacing["start_ns"], start + 600 * MS)
        for at, line in zip(sent, presented):
            self.assertLess(line["presented_ns"] - at, MARGIN_NS)
        self.assertEqual((code, report["cleanup_failure_reason"]), (1, "retirement_hide_unconfirmed"), report)

    def test_a_signal_during_a_shows_wait_ends_the_run_with_no_show_after_it(self):
        # A take-down whose hide takes effect 200 ms late, then a show request: while the show waits, SIGTERM comes.
        # The run ends at once, as a signal does at any other time, and no ShowOverlay is called after it.
        run = Run(self, FAKE_VR_HIDE_LAG_MS="200")
        run.send(tile(1, time.monotonic_ns(), 900 * MS, mark=1))
        run.wait("frame_presented")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        run.send(visibility_packet(2, True))
        time.sleep(0.02)
        signalled = time.monotonic_ns()
        run.process.send_signal(signal.SIGTERM)
        code, report = run.finish(stop=False)
        self.assertEqual([call for call in run.calls("ShowOverlay") if call["start_ns"] > signalled], [])
        self.assertLess(report["retirement_times"]["hide_called_ns"] - signalled, POLL_NS + MARGIN_NS)

    def test_a_tile_whose_deadline_passes_while_a_show_waits_is_withdrawn_at_its_deadline(self):
        # A take-down whose hide takes effect 300 ms late, then a show request at once: while the show waits, the
        # hidden tile's deadline passes. Its withdrawal is called at the deadline, not when the wait ends, and the
        # show request then finds no picture: no ShowOverlay.
        run = Run(self, FAKE_VR_HIDE_LAG_MS="300")
        start = time.monotonic_ns()
        run.send(tile(1, start, 100 * MS, mark=1))
        run.wait("frame_presented")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        run.send(visibility_packet(2, True))
        expired = run.wait("frame_expired")
        shown = run.wait("show_returned")
        run.finish()
        self.assertLess(expired["observed_ns"] - expired["deadline_ns"], 50 * MS)
        self.assertEqual((shown["call"], shown.get("reason")), ("HideOverlay", "no_image"))
        self.assertEqual([c for c in run.calls("ShowOverlay") if c["start_ns"] > expired["deadline_ns"]], [])

    def test_a_frame_on_a_panel_set_hidden_is_uploaded_without_waiting_for_the_take_downs_hide(self):
        # A take-down whose hide takes effect 200 ms late, then the next frame and a show request at once: the
        # frame comes first, on a panel set hidden, so its upload does not wait for that hide; the show does.
        run = Run(self, FAKE_VR_HIDE_LAG_MS="200")
        run.send(tile(1, time.monotonic_ns(), 900 * MS, mark=1))
        run.wait("frame_presented")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        run.send(tile(2, time.monotonic_ns(), 900 * MS, mark=2) + visibility_packet(2, True))
        shown = run.wait("show_returned")
        run.finish()
        self.assertEqual(shown["call"], "ShowOverlay")
        self.assertLess(run.calls("SetOverlayRaw")[-1]["start_ns"] - run.calls("HideOverlay")[1]["end_ns"], 100 * MS)

    def test_a_stale_answer_after_a_later_hide_never_settles_it(self):
        # Every call takes effect 400 ms after it returns, in order: tile 2 waits for tile 1's hide only until 25 ms
        # before its bound, so tile 1's hide takes effect after tile 2's own hide was called. That answer belongs to
        # tile 1 and must not settle tile 2's withdrawal, whose own answer comes after its bound (L23, finding 1).
        run = Run(self, FAKE_VR_ORDERED_LAG_MS="400")
        run.send(tile(1, time.monotonic_ns(), 100 * MS, mark=1))
        time.sleep(0.12)
        run.send(tile(2, time.monotonic_ns(), 300 * MS, mark=2))
        second = run.wait("frame_expired", 2)
        code, report = run.finish()
        self.assertEqual((second["frame_id"], second["withdrawal_settled"], second["settled_by"],
                          second["api_hidden_after_hide_ms"], second["hidden_event_after_hide_ms"]),
                         (2, False, None, None, None), second)
        self.assertEqual((code, report["status"]), (1, "error"), report)

    def assert_paced(self, calls, report, confirmed=True):
        """The paced retirement: hide, its confirmation, 250 ms, clear, 250 ms, destroy, 250 ms, shutdown."""
        names = [call["call"] for call in calls]
        hide, clear, destroy = (calls[len(names) - 3], calls[len(names) - 2], calls[len(names) - 1])
        self.assertEqual([hide["call"], clear["call"], destroy["call"]],
                         ["HideOverlay", "ClearOverlayTexture", "DestroyOverlay"])
        times = report["retirement_times"]
        if confirmed:
            self.assertIn(times["hide_confirmed_by"], ("api_reading", "hidden_event", "already_not_visible"))
            self.assertIs(report["retirement_hide_confirmed"], True)
        else:  # The runtime never said hidden: the bound passed, the retirement went on, paced as ever, and the
            # report does not call the cleanup clean (L23 review: the Frame manager then asks the wearer).
            self.assertEqual((times["hide_confirmed_by"], times["hide_confirmed_after_ms"]), (None, None))
            self.assertGreaterEqual(times["settle_after_hide_ms"], 250 + 250)
            self.assertEqual((report["retirement_hide_confirmed"], report["cleanup_ok"],
                              report["cleanup_failure_reason"], report["exit_code"]),
                             (False, False, "retirement_hide_unconfirmed", 1))
        # Both readings are recorded, whichever confirmed, each with its time after the hide returned.
        for name in ("api_hidden_ns", "hidden_event_ns", "api_hidden_after_hide_ms", "hidden_event_after_hide_ms",
                     "already_not_visible", "hide_confirm_bound_ms"):
            self.assertIn(name, times)
        self.assertLessEqual(times["hide_called_ns"], hide["start_ns"])  # The bridge's times bracket the call.
        self.assertLessEqual(hide["end_ns"], times["hide_returned_ns"])
        self.assertGreaterEqual(clear["start_ns"] - hide["end_ns"], 250 * MS)
        self.assertGreaterEqual(destroy["start_ns"] - clear["end_ns"], 250 * MS)
        self.assertGreaterEqual(times["shutdown_called_ns"] - destroy["end_ns"], 250 * MS)
        self.assertGreaterEqual(times["shutdown_returned_ns"], times["shutdown_called_ns"])
        self.assertEqual(times["settle_targets_ms"], [250, 250, 250])
        self.assertGreaterEqual(times["settle_after_hide_ms"], 250)
        self.assertGreaterEqual(times["settle_after_clear_ms"], 250)
        self.assertGreaterEqual(times["settle_after_destroy_ms"], 250)
        # Nothing was uploaded or shown once the retirement began.
        self.assertFalse([call for call in calls if call["start_ns"] >= hide["start_ns"]
                          and call["call"] in ("SetOverlayRaw", "ShowOverlay")])

    def test_every_end_of_a_session_retires_the_overlay_paced(self):
        # The Frame's compositor crashed with SIGBUS about 100 ms after a close that hid, cleared, destroyed and
        # disconnected within 43 microseconds. Every end (stop packet, end of input, SIGTERM, SIGHUP, the fatal
        # expiry, and a second signal landing in a settle) now waits for the hide's confirmation and a settle
        # before each later step, and still exits well inside the client's wait.
        cases = (("stop", {}), ("eof", {}), ("sigterm", {}), ("sighup", {}), ("sigint", {}), ("sigquit", {}),
                 ("second_signal", {}),
                 ("fatal", {"FAKE_VR_STICKY_VISIBLE": "1"}), ("lagging_hide", {"FAKE_VR_HIDE_LAG_MS": "100"}))
        for end, fake in cases:
            with self.subTest(end=end):
                run = Run(self, **fake)
                run.send(tile(1, time.monotonic_ns(), 900 * MS if end != "fatal" else 200 * MS))
                run.wait("frame_submitted")
                started = time.monotonic()
                if end == "fatal":
                    run.wait("frame_expired")
                    code, report = run.finish(stop=False)
                elif end == "eof":
                    run.process.stdin.close()
                    code, report = run.finish(stop=False)
                elif end in ("sigterm", "sighup", "sigint", "sigquit", "second_signal"):
                    run.process.send_signal({"sighup": signal.SIGHUP, "sigint": signal.SIGINT,
                                             "sigquit": signal.SIGQUIT}.get(end, signal.SIGTERM))
                    if end == "second_signal":
                        time.sleep(0.4)  # Inside the settles: a further signal changes nothing.
                        run.process.send_signal(signal.SIGINT)
                    code, report = run.finish(stop=False)
                else:
                    code, report = run.finish()
                self.assertLess(time.monotonic() - started, 3.0)  # The client waits BRIDGE_EXIT_SECONDS (13 s).
                self.assertEqual(code, 1 if end == "fatal" else 0, report)
                self.assertTrue(report["destroy_returned_ok"])
                calls = fake_vrclient.calls(run.log)
                self.assert_paced(calls, report, confirmed=end != "fatal")
                if end == "lagging_hide":
                    self.assertGreaterEqual(report["retirement_times"]["hide_confirmed_after_ms"], 90)

    def test_a_stale_reading_or_event_never_confirms_a_hide(self):
        # FAKE_VR_ORDERED_LAG_MS: every hide and show takes effect 180 ms after it returns, in order, each with its
        # event, so a reading or an event can belong to an earlier call (L23 native review, finding 1).
        with self.subTest(case="show_then_stop"):
            # A show immediately before the stop: the instant false reading and the first events belong to the time
            # before the show; only the retirement hide's own effect confirms it.
            run = Run(self, FAKE_VR_ORDERED_LAG_MS="180")
            run.send(tile(1, time.monotonic_ns(), 900 * MS))
            run.wait("frame_submitted")
            code, report = run.finish()
            times = report["retirement_times"]
            self.assertEqual((code, times["already_not_visible"]), (0, False), report)
            self.assertIn(times["hide_confirmed_by"], ("api_reading", "hidden_event"))
            self.assertGreaterEqual(times["hide_confirmed_after_ms"], 130)
            for name in ("api_hidden_after_hide_ms", "hidden_event_after_hide_ms"):
                if times[name] is not None:
                    self.assertGreaterEqual(times[name], 130, name)
            self.assert_paced(fake_vrclient.calls(run.log), report)
        with self.subTest(case="frame_then_expiry"):
            # The tile expires before its show has taken effect: the withdrawal's instant false reading predates the
            # show and does not settle it.
            run = Run(self, FAKE_VR_ORDERED_LAG_MS="180")
            run.send(tile(1, time.monotonic_ns(), 60 * MS))
            expired = run.wait("frame_expired")
            code, report = run.finish()
            self.assertEqual((expired["api_visible_after_hide"], expired["already_not_visible"],
                              expired["withdrawal_settled"]), (False, False, True), expired)
            for name in ("api_hidden_after_hide_ms", "hidden_event_after_hide_ms"):
                if expired[name] is not None:
                    self.assertGreaterEqual(expired[name], 130, name)
            self.assertEqual(code, 0, report)
        with self.subTest(case="two_withdrawals"):
            # The second tile arrives while the first tile's hide is still to take effect (180 ms after it returns):
            # it is shown only after that hide's answer, which settles the first withdrawal, and that answer must
            # not settle the second, whose own hide takes effect 180 ms after it returns.
            run = Run(self, FAKE_VR_ORDERED_LAG_MS="180")
            run.send(tile(1, time.monotonic_ns(), 100 * MS, mark=1))
            time.sleep(0.12)  # Tile 1's hide was called; its effect and event are 180 ms away.
            run.send(tile(2, time.monotonic_ns(), 400 * MS, mark=2))
            first, second = run.wait("frame_expired"), run.wait("frame_expired", 2)
            code, report = run.finish()
            self.assertEqual((first["frame_id"], first["withdrawal_settled"]), (1, True), first)
            self.assertLess(run.line_received_ns(first), run.line_received_ns(run.wait("frame_presented", 2)))
            self.assertEqual((second["frame_id"], second["withdrawal_settled"]), (2, True), second)
            self.assertIn(second["settled_by"], ("api_reading", "hidden_event"))
            for name in ("api_hidden_after_hide_ms", "hidden_event_after_hide_ms"):
                if second[name] is not None:
                    self.assertGreaterEqual(second[name], 130, name)
            self.assertEqual(code, 0, report)

    def test_a_withdrawals_wait_asks_the_runtime_every_ten_milliseconds_not_every_two(self):
        # FAKE_VR_LOG_QUERIES logs each IsOverlayVisible call. While a withdrawal awaits its settling (the hide takes
        # effect 200 ms late here), the input loop polls every 10 ms (finding 6): about 20 readings, not 100.
        run = Run(self, FAKE_VR_HIDE_LAG_MS="200", FAKE_VR_LOG_QUERIES="1")
        run.send(tile(1, time.monotonic_ns(), 100 * MS))
        expired = run.wait("frame_expired")
        code, report = run.finish()
        self.assertEqual((code, expired["withdrawal_settled"]), (0, True), report)
        readings = [call["start_ns"] for call in run.calls("IsOverlayVisible")
                    if expired["hide_returned_ns"] < call["start_ns"] < expired["hide_returned_ns"] + 190 * MS]
        self.assertGreaterEqual(len(readings), 5)
        self.assertLessEqual(len(readings), 30)
        self.assertTrue(run.calls("PollNextOverlayEvent"))

    def test_a_reading_that_answers_no_call_changes_no_state(self):
        # Re-review A: readings lag events on the Frame. A reading that answers no call must not mark the overlay
        # visible or hidden, or a later show goes unrecorded, an expiry is taken as already hidden, or a hide that
        # did nothing is confirmed.
        with self.subTest(case="lagging_true_reading"):
            # The first withdrawal is answered by its event while the reading still says visible for 100 ms; the
            # next frame expires before its own show takes effect, and its withdrawal waits for its own answer.
            run = Run(self, FAKE_VR_ORDERED_LAG_MS="180", FAKE_VR_HIDE_EVENT_ONLY="100")
            run.send(tile(1, time.monotonic_ns(), 60 * MS, mark=1))
            first = run.wait("frame_expired")
            run.send(tile(2, time.monotonic_ns(), 60 * MS, mark=2))
            second = run.wait("frame_expired", 2)
            run.finish()
            self.assertEqual((first["frame_id"], second["frame_id"], second["already_not_visible"]), (1, 2, False))
            for name in ("api_hidden_after_hide_ms", "hidden_event_after_hide_ms"):
                if second[name] is not None:
                    self.assertGreaterEqual(second[name], 130, (name, second))
        with self.subTest(case="lagging_false_reading_expiry"):
            # A show's true reading lags its event by 400 ms: the stale false readings do not make the expiry at
            # 300 ms "already not visible"; its hide is answered by its own event.
            run = Run(self, FAKE_VR_SHOW_READING_LAG_MS="400")
            run.send(tile(1, time.monotonic_ns(), 300 * MS))
            expired = run.wait("frame_expired")
            code, report = run.finish()
            self.assertEqual((expired["already_not_visible"], expired["withdrawal_settled"], expired["settled_by"]),
                             (False, True, "hidden_event"), expired)
            self.assertEqual(code, 0, report)
        with self.subTest(case="lagging_false_reading_stop"):
            # The same lag, and a hide that does nothing: the stale false readings do not confirm the retirement.
            run = Run(self, FAKE_VR_SHOW_READING_LAG_MS="400", FAKE_VR_STICKY_VISIBLE="1")
            run.send(tile(1, time.monotonic_ns(), 900 * MS))
            run.wait("frame_submitted")
            code, report = run.finish()
            self.assertEqual((code, report["retirement_hide_confirmed"]), (1, False), report)

    def test_a_hidden_answer_confirms_the_hides_after_it_and_the_last_look_is_at_the_bound(self):
        # Re-review B, on a runtime that sends an event only when the state changes and whose reading turns false
        # 650 ms after the event.
        changes = {"FAKE_VR_EVENTS_ON_CHANGE_ONLY": "1", "FAKE_VR_HIDE_EVENT_ONLY": "650"}
        with self.subTest(case="take_down_then_stop"):
            # Every observed-frame run's normal end: the client's take-down, then the stop. The retirement's hide
            # changes nothing and gets no event; the take-down's hidden event confirms it too.
            run = Run(self, FAKE_VR_HIDE_LAG_MS="100", **changes)
            run.send(tile(1, time.monotonic_ns(), 900 * MS))
            run.wait("frame_submitted")
            run.send(visibility_packet(1, False))
            run.wait("hide_returned")
            code, report = run.finish()
            self.assertEqual((code, report["retirement_hide_confirmed"]), (0, True), report)
            self.assertIn(report["retirement_times"]["hide_confirmed_by"], ("hidden_event", "already_not_visible"))
        with self.subTest(case="e109_sequence"):
            # Take-down, expiry on the hidden panel (a no-op hide a reading answers, whose event never comes), a
            # show, then an expiry while visible: its hidden event is not absorbed by the no-op hide's.
            run = Run(self, FAKE_VR_HIDE_LAG_MS="100", **changes)
            run.send(tile(1, time.monotonic_ns(), 900 * MS, mark=1))
            run.wait("frame_submitted")
            run.send(visibility_packet(1, False))
            first = run.wait("frame_expired")
            run.send(tile(2, time.monotonic_ns(), 300 * MS, mark=2))
            run.send(visibility_packet(2, True))  # The show request: after a take-down a frame stays down until it.
            second = run.wait("frame_expired", 2)
            code, report = run.finish()
            self.assertEqual((first["frame_id"], second["frame_id"], second["withdrawal_settled"],
                              second["settled_by"]), (1, 2, True, "hidden_event"), second)
            self.assertEqual(code, 0, report)
        with self.subTest(case="event_at_245_ms"):
            # The retirement's hidden event comes 245 ms after its hide: the look at the bound still sees it.
            run = Run(self, FAKE_VR_HIDE_LAG_MS="245", **changes)
            run.send(tile(1, time.monotonic_ns(), 900 * MS))
            run.wait("frame_submitted")
            code, report = run.finish()
            self.assertEqual((code, report["retirement_hide_confirmed"],
                              report["retirement_times"]["hide_confirmed_by"]), (0, True, "hidden_event"), report)

    def test_an_unconfirmed_retirement_is_not_clean_and_the_client_says_so(self):
        # The overlay never answers hidden (FAKE_VR_STICKY_VISIBLE) and the run ends by a stop packet, not by the
        # fatal expiry: the retirement runs paced, but the report and the client's check call it unclean.
        from sightcircuit.overlay import bridge_closed_cleanly
        run = Run(self, FAKE_VR_STICKY_VISIBLE="1")
        run.send(tile(1, time.monotonic_ns(), 900 * MS))
        run.wait("frame_submitted")
        code, report = run.finish()
        self.assertEqual((code, report["status"], report["destroy_returned_ok"]), (1, "cleanup_failure", True), report)
        self.assert_paced(fake_vrclient.calls(run.log), report, confirmed=False)
        closed = {"worker_reaped": True, "worker_exit_code": code, "transport_threads_stopped": True,
                  "forced_termination": False, "error": None, "native_report": report}
        self.assertIs(bridge_closed_cleanly(closed), False)
        self.assertIs(bridge_closed_cleanly({**closed, "worker_exit_code": 0,
                                             "native_report": {**report, "cleanup_ok": True, "exit_code": 0}}), True)

    def test_a_signal_during_a_withdrawals_wait_gives_the_stop_packets_outcome(self):
        # The hide returned OK but the overlay stays visible; the end arrives inside the 250 ms bound. Its line is
        # still written and the run still ends on the visible panel, whichever way the end came (finding 3).
        for end in ("stop", "sigterm", "sigint"):
            with self.subTest(end=end):
                run = Run(self, FAKE_VR_STICKY_VISIBLE="1")
                sent = time.monotonic_ns()
                run.send(tile(1, sent, 150 * MS))
                run.wait("frame_submitted")
                time.sleep(max(0.0, (sent + 230 * MS - time.monotonic_ns()) / 1e9))  # In the wait, not past it.
                if end == "stop":
                    code, report = run.finish()
                else:
                    run.process.send_signal(signal.SIGTERM if end == "sigterm" else signal.SIGINT)
                    code, report = run.finish(stop=False)
                expired = run.named("frame_expired")
                self.assertEqual(len(expired), 1, run.lines)
                self.assertEqual((expired[0]["hide_ok"], expired[0]["withdrawal_settled"]), (True, False))
                self.assertEqual((code, report["status"], report["error"]), (1, "error", "overlay_visible_after_hide"))
                self.assertTrue(report["destroy_returned_ok"])

    def test_the_cleanup_alarm_covers_each_retirement_step_not_the_whole(self):
        # The clear and the destroy each take 2.5 s: more than the old five-second alarm in all, inside the
        # per-step alarm each. The retirement reaches the runtime's shutdown and exits cleanly, inside the client's
        # cooperative wait (BRIDGE_EXIT_SECONDS).
        from sightcircuit.overlay import BRIDGE_EXIT_SECONDS
        run = Run(self, FAKE_VR_ClearOverlayTexture_DELAY_MS="2500", FAKE_VR_DestroyOverlay_DELAY_MS="2500")
        run.send(tile(1, time.monotonic_ns(), 900 * MS))
        run.wait("frame_submitted")
        started = time.monotonic()
        code, report = run.finish(timeout=BRIDGE_EXIT_SECONDS)
        elapsed = time.monotonic() - started
        self.assertEqual((code, report["cleanup_ok"], report["runtime_shutdown_returned"]), (0, True, True), report)
        self.assertGreater(elapsed, 5.0)
        self.assertLess(elapsed, BRIDGE_EXIT_SECONDS)
        self.assert_paced(fake_vrclient.calls(run.log), report)

    def test_the_removed_modes_reach_no_runtime_call(self):
        # The test panel's paced retirement was checked here (L23) until the mode was removed (L24), and the replay
        # stream's real output (--stdin) and the marker's (--calibration-marker ... --allow-calibration-output) went
        # the same way: on the same fake runtime, with SteamVR running, every spelling of them is an unknown mode,
        # refused before any OpenVR call. The fake logs a connect (Init, the interface lookups, Cleanup) only when
        # asked, so it is asked here.
        env = {**os.environ, **self.runtime_env, "FAKE_VR_LOG": str(Path(self.directory.name) / "panel.jsonl"),
               "FAKE_VR_LOG_SYSTEM": "1"}
        for arguments in (("--test-panel", "--seconds", "1"), ("--test-panel",), ("--stdin",),
                          ("--stdin", "--connect-as", "overlay"), ("--stdin", "--connect-as", "background"),
                          ("--stdin", "--layout", "head-fixed-box-panel-v1"),
                          ("--calibration-marker", "--seconds", "3", "--allow-calibration-output"),
                          ("--calibration-marker", "--seconds", "20", "--allow-calibration-output", "--connect-as",
                           "background"), ("--calibration-marker", "--seconds", "3"),
                          ("--validate-calibration-marker", "--seconds", "3", "--allow-calibration-output")):
            with self.subTest(arguments=arguments):
                result = run_process([str(DEFAULT_BRIDGE), *arguments], capture_output=True, text=True, env=env,
                                     timeout=30)
                report = json.loads(result.stdout.splitlines()[-1])
                self.assertEqual((result.returncode, report["exit_code"], report["runtime_initialized"]),
                                 (64, 64, False), report)
                self.assertEqual(report["frames_submitted"], 0)
        self.assertEqual(fake_vrclient.calls(Path(env["FAKE_VR_LOG"])), [])

    def test_each_visibility_request_says_when_its_api_reading_turned_and_the_client_summarises_it(self):
        # The Frame's report kept only counts for the hidden and shown events (E108, E109): each request now has a
        # visibility_api_reading line, and the client pairs every request with its event and API reading.
        from sightcircuit.observed_frames import ObservedFrameClient
        run = Run(self, FAKE_VR_HIDE_LAG_MS="60")
        run.send(tile(1, time.monotonic_ns(), 900 * MS))
        run.wait("frame_submitted")
        run.send(visibility_packet(1, False))  # A take-down: the hide takes effect 60 ms later.
        hidden = run.wait("overlay_hidden")
        run.send(visibility_packet(2, True))
        shown = run.wait("overlay_shown")
        readings = [run.wait("visibility_api_reading", count) for count in (1, 2)]
        code, report = run.finish()
        self.assertEqual(code, 0)
        hide_reading, show_reading = readings
        self.assertEqual((hide_reading["hide"], hide_reading["outcome"], show_reading["hide"], show_reading["outcome"]),
                         (True, "turned", False, "turned"))
        self.assertGreaterEqual(hide_reading["api_turned_after_request_ms"], 55)
        self.assertLess(hide_reading["api_turned_after_request_ms"], 250)
        client = ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True)
        for line in run.lines:
            if line["event"] != "ready":  # This client was made for validation; the lines after ready are the same.
                client._line(line)
        latency = client.visibility_latency()
        self.assertEqual((latency["hide"]["requests"], latency["show"]["requests"], latency["bound_ms"]), (1, 1, 250.0))
        self.assertEqual(latency["hide"]["event_after_request_ms"]["count"], 1)
        self.assertEqual(latency["hide"]["api_after_request_ms"]["min"],
                         round(hide_reading["api_turned_after_request_ms"], 3))
        self.assertAlmostEqual(latency["hide"]["event_after_request_ms"]["max"],
                               (hidden["observed_ns"] - hide_reading["request_ns"]) / 1e6, places=2)
        self.assertGreaterEqual(shown["observed_ns"], show_reading["request_ns"])
        self.assertEqual((latency["hide"]["settled_by_next_request"], latency["hide"]["neither_within_bound"]), (0, 0))

    def test_input_ending_with_a_hides_event_pending_still_gives_its_api_reading_line(self):
        # The hide takes effect 400 ms late and the stop comes at once: the request's event is reported missing and
        # its API reading still gets its line, so the client's summary has the request in a bucket (item 12).
        from sightcircuit.observed_frames import ObservedFrameClient
        run = Run(self, FAKE_VR_HIDE_LAG_MS="400")
        run.send(tile(1, time.monotonic_ns(), 900 * MS))
        run.wait("frame_submitted")
        run.send(visibility_packet(1, False))
        run.wait("hide_returned")
        code, report = run.finish()
        self.assertEqual(code, 1, report)  # The retirement's hide is late too: unconfirmed, not clean.
        reading, = run.named("visibility_api_reading")
        self.assertEqual((reading["hide"], reading["outcome"]), (True, "run_ended"))
        self.assertEqual(len(run.named("visibility_event_missing")), 1)
        client = ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True)
        for line in run.lines:
            if line["event"] != "ready":
                client._line(line)
        hide = client.visibility_latency()["hide"]
        self.assertEqual((hide["requests"], hide["settled_by_next_request"], hide["neither_within_bound"],
                          hide["api_after_request_ms"]["count"]), (1, 0, 0, 0))

    def test_only_a_newer_observation_renews_a_deadline(self):
        # A producer whose send loop outlives its detector: the same picture and the same observation, with a
        # new identity every 150 ms and the longest deadline that observation allows. The tile goes when the
        # observation is one maximum display age old, whatever is still being sent.
        run = Run(self)
        start = time.monotonic_ns()
        for frame_id in range(1, 11):
            if run.process.poll() is not None:
                break
            run.send(tile(frame_id, start, MAX_DISPLAY_AGE_NS, mark=1))
            time.sleep(0.15)
        expired = run.wait("frame_expired")
        code, report = run.finish()
        self.assertEqual((expired["deadline_ns"], expired["frame_observed_ns"], expired["outcome"]),
                         (start + MAX_DISPLAY_AGE_NS, start, "hidden"))
        self.assertLess(expired["hide_returned_ns"] - expired["deadline_ns"], POLL_NS + MARGIN_NS)
        self.assertEqual((code, report["expired_frames"], report["observed_frames_received"]), (0, 1, 10))
        self.assertEqual(report["frames_received"] + report["stale_frames_dropped"], 10)
        self.assertGreaterEqual(report["stale_frames_dropped"], 2)  # the copies sent after the deadline
        shows = run.calls("ShowOverlay")
        self.assertLess(max(call["end_ns"] for call in shows), expired["deadline_ns"])
        self.assert_retired(run, report)
        # The same producer claiming a longer life for that observation, or re-dating an identity, is stopped.
        for build, error in (
                (lambda now: observed_packet_unchecked(2, now - 600 * MS, now + 600 * MS), "invalid_frame_expiry"),
                (lambda now: tile(1, now - 100 * MS, 900 * MS), "frame_identity_changed"),
                (lambda now: tile(2, now + OBSERVATION_FUTURE_TOLERANCE_NS + 300 * MS, 500 * MS),
                 "frame_observed_in_future")):
            with self.subTest(error=error):
                run = Run(self)
                first = time.monotonic_ns()
                run.send(tile(1, first, 900 * MS))
                run.wait("frame_submitted")
                run.send(build(time.monotonic_ns()), may_be_refused=True)
                code, report = run.finish(stop=False)
                self.assertEqual((code, report["error"], report["frames_received"]), (1, error, 1))
                self.assertEqual(len(run.calls("SetOverlayRaw")), 1)
                self.assert_retired(run, report, code=1)

    def test_a_retransmission_and_an_older_frame_change_nothing(self):
        run = Run(self)
        start = time.monotonic_ns()
        newest = tile(5, start, 400 * MS, mark=5)
        run.send(newest)
        run.wait("frame_submitted")
        run.send(newest + newest)                                      # the same frame, twice more
        run.send(tile(4, start, 900 * MS, mark=4))                     # a lower identity
        run.send(tile(6, start - 50 * MS, 900 * MS, mark=6))           # an earlier observation
        expired = run.wait("frame_expired")
        run.send(newest)                                               # and once more after its deadline
        code, report = run.finish()
        self.assertEqual((expired["frame_id"], expired["deadline_ns"]), (5, start + 400 * MS))
        self.assertEqual((code, report["frames_received"], report["frames_retransmitted"],
                          report["stale_frames_dropped"], report["expired_frames"]), (0, 1, 3, 2, 1))
        self.assertEqual([call["first"] for call in run.calls("SetOverlayRaw")], [5])
        self.assertEqual(len(run.calls("ShowOverlay")), 1)
        self.assert_retired(run, report)

    def test_end_of_input_and_sigterm_take_a_shown_tile_down(self):
        for ending in ("eof", "sigterm"):
            with self.subTest(ending=ending):
                run = Run(self)
                run.send(tile(1, time.monotonic_ns(), 900 * MS))
                run.wait("frame_submitted")
                self.assertTrue(run.calls("ShowOverlay")[0]["visible"])
                asked = time.monotonic_ns()
                if ending == "eof":
                    run.process.stdin.close()
                else:
                    run.process.send_signal(signal.SIGTERM)
                code, report = run.finish(stop=False)
                self.assertEqual((code, report["status"]), (0, "closed" if ending == "eof" else "stopped"))
                self.assertEqual(run.named("frame_expired"), [])  # taken down by cleanup, well before its deadline
                self.assert_retired(run, report)
                hide = run.calls("HideOverlay")[-1]
                self.assertLess(hide["end_ns"] - asked, POLL_NS + MARGIN_NS)

    def test_each_refused_packet_ends_the_run_with_the_overlay_retired(self):
        now = time.monotonic_ns()
        pixels = bytes(WIDTH * HEIGHT * RGBA_BYTES)
        refused = (
            (PanelSettings().encode(), "fixed_hud_refuses_settings"),
            (packet(OPCODE_FRAME, struct.pack("<II", WIDTH, HEIGHT) + pixels), "fixed_hud_requires_observed_frame"),
            (packet(OPCODE_EXPIRING_FRAME, struct.pack("<QII", now + 500 * MS, WIDTH, HEIGHT) + pixels),
             "fixed_hud_requires_observed_frame"),
            (tile(2, now, 500 * MS, width=HEIGHT, height=WIDTH), "fixed_hud_frame_size"),
            (tile(2, now, 500 * MS, width=WIDTH, height=HEIGHT - 1), "fixed_hud_frame_size"),
            (packet(6, bytes(8)), "invalid_packet_size"),
            (packet(8), "invalid_packet_header"), (packet(7), "boxes_need_a_panel_each"),
            (visibility_packet(1, True)[:-4] + bytes([2, 0, 0, 0]), "invalid_visibility"),
        )
        for data, error in refused:
            for shown in (False, True):
                with self.subTest(error=error, shown=shown):
                    run = Run(self)
                    if shown:
                        run.send(tile(1, time.monotonic_ns(), 900 * MS))
                        run.wait("frame_submitted")
                    run.send(data, may_be_refused=True)
                    code, report = run.finish(stop=False)
                    self.assertEqual((code, report["status"], report["error"]), (1, "error", error))
                    self.assertEqual((report["settings_received"], report["frames_received"]), (0, int(shown)))
                    self.assertEqual(len(run.calls("SetOverlayRaw")), int(shown))
                    self.assertEqual(len(run.calls("ShowOverlay")), int(shown))
                    self.assert_retired(run, report, code=1)

    def test_an_expired_arrival_is_refused_without_an_upload(self):
        run = Run(self)
        now = time.monotonic_ns()
        run.send(tile(1, now - 900 * MS, 500 * MS))
        run.send(visibility_packet(1, False))  # a later packet, so the refusal is known to have been processed
        run.wait("hide_returned")
        code, report = run.finish()
        self.assertEqual((code, report["frames_received"], report["stale_frames_dropped"], report["expired_frames"]),
                         (0, 0, 1, 0))
        self.assertEqual(run.calls("SetOverlayRaw", "ShowOverlay"), [])

    def test_show_requests_keep_an_empty_bridge_connected_and_silence_ends_it(self):
        # The stream's ten-second input timeout, with no settings heartbeat in this mode. Both bridges start
        # together: one hears nothing, the other a show request every three seconds while nothing is presented.
        silent, kept = Run(self), Run(self)
        started = time.monotonic()
        for cycle in range(1, 5):
            kept.send(visibility_packet(cycle, True))
            returned = kept.wait("show_returned", cycle)
            self.assertEqual((returned["ok"], returned["reason"], returned["call"]), (False, "no_image", "HideOverlay"))
            time.sleep(3)
        code, report = silent.finish(stop=False)
        self.assertEqual((code, report["status"], report["error"]), (1, "error", "stdin_timeout"))
        self.assertGreaterEqual(time.monotonic() - started, 9.5)
        self.assert_retired(silent, report, code=1)
        self.assert_paced(fake_vrclient.calls(silent.log), report)
        # Twelve seconds in, the kept bridge is still there, has shown and uploaded nothing, and still takes a tile.
        self.assertGreaterEqual(time.monotonic() - started, 11.5)
        self.assertIsNone(kept.process.poll())
        self.assertEqual(kept.calls("SetOverlayRaw", "ShowOverlay"), [])
        kept.send(tile(1, time.monotonic_ns(), 200 * MS))
        expired = kept.wait("frame_expired")
        self.assertEqual((expired["outcome"], expired["hide_ok"]), ("hidden", True))
        self.assertEqual(len(kept.calls("ShowOverlay")), 1)  # the keepalive left the tile free to show
        code, report = kept.finish()
        self.assertEqual((code, report["status"], report["visibility_requests_received"]), (0, "closed", 4))
        self.assert_retired(kept, report)
        # The four keepalives were answered no_image: counted on their own, in no latency bucket (review item 4).
        from sightcircuit.observed_frames import ObservedFrameClient
        client = ObservedFrameClient(DEFAULT_BRIDGE, validation_only=True)
        for line in kept.lines:
            if line["event"] != "ready":
                client._line(line)
        show = client.visibility_latency()["show"]
        self.assertEqual((show["requests"], show["answered_no_image"], show["neither_within_bound"],
                          show["settled_by_next_request"]), (4, 4, 0, 0))


def observed_packet_unchecked(frame_id, observed_ns, expires_ns):
    """An observed frame the Python encoder would refuse (its deadline outlives its observation's bound)."""
    return packet(OPCODE_OBSERVED_FRAME, struct.pack(OBSERVED_FRAME_PREFIX_FORMAT, frame_id, observed_ns, expires_ns,
                                                     WIDTH, HEIGHT) + bytes(WIDTH * HEIGHT * RGBA_BYTES))


if __name__ == "__main__":
    unittest.main()
