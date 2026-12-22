"""Long runs through the camera HUD stage with simulated frames (work-order item L32, step LIVE).

A run of step LIVE may last 1800 seconds: 9000 frames at 5 a second, 18000 at
the contract's 10. These tests put that many results through the real
``CameraHudStage`` (its annotator, its sink, its ledger, its report) and the
real ``ObservedFrameClient``'s line handling, with the bridge scripted in the
client's place on a simulated clock: nothing is launched, no camera stand-in
runs and nothing sleeps. Twenty names appear and disappear so that every cap
on stored records overflows (display intervals, acknowledgements, visibility
records, expiry events), and each name's displayed time, number of spells and
longest gap in the report are compared with what the script itself put up.

What this shows is the bookkeeping of a long run. It is not a run on a
headset, on SteamVR or on the bridge binary, and no time here is a Frame
measurement.
"""
import importlib.util
import json
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

from sightcircuit import observed_frames
from sightcircuit.frame import Detection, DetectionResult
from sightcircuit.hud.contract import MAX_DISPLAY_AGE_NS
from sightcircuit.observed_frames import EXPIRY_EVENT_FIELDS, ObservedFrameClient
from sightcircuit.sources.camera_helper import CameraHelperSource
from tests import fake_camera_export

NUMPY_CV2 = bool(importlib.util.find_spec("numpy") and importlib.util.find_spec("cv2"))
RUNNABLE = sys.platform.startswith("linux") and NUMPY_CV2
MS = 1_000_000
SECOND = 1000 * MS
T0 = 5_000 * SECOND
# Twenty names, each a row label as the strip shows it.
NAMES = ("bottle", "cup", "chair", "book", "clock", "vase", "laptop", "mouse", "keyboard", "phone", "bowl", "banana",
         "apple", "fork", "knife", "spoon", "plant", "couch", "bed", "tv")
BOXES = ((1, 2, 30, 40), (34, 4, 62, 30), (24, 40, 40, 47))  # In a 64 x 48 frame, as the stage suite's.
UNIT_NS = 200 * MS  # The script's step: one frame at 5 a second, two at 10.
CYCLE_UNITS = 8
# From a frame's observation to its result at the sink; long enough that the last tile of a cycle expires at both rates.
RESULT_LATENCY_NS = 550 * MS
PRESENT_NS, SHOW_NS, HIDE_NS, EXPIRY_HIDE_NS = 5 * MS, 7 * MS, 3 * MS, 2 * MS  # The scripted bridge's answers.


def cycle_names(cycle, names=NAMES):
    """The four names of one cycle: A and B, the one shown beside A, and the third of the last tile."""
    return tuple(names[(cycle + offset) % len(names)] for offset in (0, 7, 4, 13))


def unit_names(unit, names=NAMES):
    """What the scripted detector finds in one 200 ms unit: names (a tile), ``()`` (nothing: the tile is taken down)
    or None (no result at all: the tile is left to expire)."""
    a, b, beside, third = cycle_names(unit // CYCLE_UNITS, names)
    return ((a, b), (a, b), (), (a, beside), (), (a, b, third), None, None)[unit % CYCLE_UNITS]


class Clock:
    """The simulated host clock: ``monotonic_ns`` is the script's, everything else the real module's."""

    def __init__(self):
        self.now = T0

    def module(self):
        return types.SimpleNamespace(monotonic_ns=lambda: self.now, monotonic=time.monotonic,
                                     perf_counter=time.perf_counter, sleep=time.sleep)


class ScriptedBridge(ObservedFrameClient):
    """The observed-frame client with a bridge scripted in its place; nothing is launched.

    Each call the stage makes is answered at once with the lines a bridge writes for it, handed to the client's own
    line handler (``_line``), so the client's counts and caps and the stage's listener see what they would see from
    a bridge: a frame is presented ``PRESENT_NS`` after the call (and shown ``SHOW_NS`` after it when the tile was
    taken down), a take-down's hide returns after ``HIDE_NS``, and a tile whose deadline has passed is reported
    expired, its hide returned ``EXPIRY_HIDE_NS`` after the deadline, before anything later is answered.
    """

    def __init__(self, clock):
        super().__init__(validation_only=True)
        self.clock, self.deadline, self.tile = clock, None, None
        self.requests = {"hide": 0, "show": 0}

    def _running(self):
        return not self.final

    def _expire(self):
        if self.deadline is None or self.clock.now < self.deadline:
            return
        frame_id, observed_ns = self.tile
        deadline, self.deadline = self.deadline, None
        hidden = deadline + EXPIRY_HIDE_NS
        values = {"deadline_ns": deadline, "observed_ns": deadline + MS, "validation_only": True,
                  "content_current": False, "frame_id": frame_id, "frame_observed_ns": observed_ns,
                  "outcome": "hidden", "hide_called_ns": deadline + MS, "hide_returned_ns": hidden, "hide_ok": True,
                  "hide_error": "VROverlayError_None", "api_visible_after_hide": False, "texture_cleared": True,
                  "api_hidden_ns": hidden, "hidden_event_ns": hidden, "api_hidden_after_hide_ms": 0.0,
                  "hidden_event_after_hide_ms": 0.0, "withdrawal_settled": True, "settled_by": "event",
                  "settle_bound_ms": 250, "settle_bound_from": "hide_called"}
        assert set(values) == set(EXPIRY_EVENT_FIELDS)
        self._line({"event": "frame_expired", **values})

    def _request(self, kind, at):
        self.requests[kind] += 1
        self.visibility_requests += 1
        self._line({"event": f"{kind}_requested", "request_ns": at - MS})
        self._line({"event": "overlay_hidden" if kind == "hide" else "overlay_shown", "observed_ns": at})
        self._line({"event": f"{kind}_returned", "ok": True, "returned_ns": at})

    def submit_observed(self, frame_id, observed_ns, expires_ns, width, height, rgba, *, token=None):
        self._expire()
        now = self.clock.now
        self.frames_submitted += 1
        self.frames_sent += 1
        self._notify("frame_sent", frame_id=frame_id, observed_ns=observed_ns, expires_ns=expires_ns,
                     sent_ns=now + MS, hidden=self.hidden, token=token)
        self._line({"event": "frame_presented", "frame_id": frame_id, "presented_ns": now + PRESENT_NS,
                    "visible": not self.hidden})
        if self.hidden:  # The show that follows the frame brings the tile back.
            self.hidden = False
            self.shows += 1
            self._request("show", now + SHOW_NS)
        self.deadline, self.tile = expires_ns, (frame_id, observed_ns)
        return True

    def take_down(self):
        self._expire()
        if not self.hidden:
            self.hidden = True
            self.take_downs += 1
            self._request("hide", self.clock.now + HIDE_NS)
        self.deadline = None
        return True

    def close(self):
        self._expire()  # A bridge reports an expiry at its deadline, not at the next frame.
        self.final = True
        return {"cleanup_confirmed": True, "started": True, "native_report": None, "error": None}


def truth(units, frames_per_unit, names=NAMES):
    """What the script put up, from the script alone: per name every interval the bridge's lines said its tile was
    up, as ``(start_ns, end_ns)``. Nothing here reads the stage, its ledger or the client."""
    frame_ns = UNIT_NS // frames_per_unit
    intervals = {name: [] for name in names}
    for cycle in range(units // CYCLE_UNITS):
        base = T0 + cycle * CYCLE_UNITS * UNIT_NS
        a, b, beside, third = cycle_names(cycle, names)
        # Units 0 and 1: A and B, presented visible (the tile before it had expired), until unit 2's hide.
        first = (base + PRESENT_NS, base + 2 * UNIT_NS + HIDE_NS)
        # Unit 3: A and its neighbour, shown after the take-down, until unit 4's hide.
        second = (base + 3 * UNIT_NS + SHOW_NS, base + 4 * UNIT_NS + HIDE_NS)
        # Unit 5: three names, shown, then no result: up until the hide after the last frame's deadline.
        last_call = base + 5 * UNIT_NS + (frames_per_unit - 1) * frame_ns
        third_tile = (base + 5 * UNIT_NS + SHOW_NS,
                      last_call - RESULT_LATENCY_NS + MAX_DISPLAY_AGE_NS + EXPIRY_HIDE_NS)
        for name, spans in ((a, (first, second, third_tile)), (b, (first, third_tile)), (beside, (second,)),
                            (third, (third_tile,))):
            intervals[name].extend(spans)
    return intervals


@unittest.skipUnless(RUNNABLE, "Needs Linux, NumPy and OpenCV")
class LongRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.binary = fake_camera_export.install(cls.directory.name)  # Named by the source; never launched here.

    def simulate(self, fps, seconds=1800, names=NAMES):
        """One simulated run of ``seconds`` at ``fps`` over ``names``: ``(report, stage, client, frames, counts)``."""
        import numpy as np
        from sightcircuit.hud import camera_stage
        clock = Clock()
        frames_per_unit = fps // 5
        frames, units = seconds * fps, seconds * 5
        self.assertEqual((frames, units % CYCLE_UNITS, frames_per_unit * 5), (units * frames_per_unit, 0, fps))
        limits = {"fps": fps, "max_seconds": seconds, "max_frames": frames}
        source = CameraHelperSource(self.binary, limits, confirmed=True)
        client = ScriptedBridge(clock)
        stage = camera_stage.CameraHudStage(source, object(), client, max_fps=fps, seconds=seconds)
        bgr = np.zeros((48, 64, 3), np.uint8)
        counts = {"results": 0, "with_names": 0, "empty": 0}
        patch = mock.patch.object(camera_stage, "time", clock.module())
        patch.start()
        self.addCleanup(patch.stop)
        stage.run_start_ns = clock.now  # What ``open`` records once the bridge is ready.
        frame_ns = UNIT_NS // frames_per_unit
        for index in range(frames):
            found = unit_names(index // frames_per_unit, names)
            if found is None:  # No result for this frame: the detector was busy, the pipeline skipped it.
                continue
            clock.now = T0 + index * frame_ns
            result = DetectionResult(tuple(Detection(name, 0.9, box) for name, box in zip(found, BOXES)), 1.0)
            image = stage._tile(bgr, result)  # The pipeline's annotator, then its sink.
            stage.submit(types.SimpleNamespace(
                result=result, image=image, index=index + 1, expires_ns=None,
                frame=types.SimpleNamespace(sequence=index + 1, observed_ns=clock.now - RESULT_LATENCY_NS)))
            counts["results"] += 1
            counts["with_names" if found else "empty"] += 1
        clock.now = T0 + seconds * SECOND  # The run's bound.
        stage.ended_ns = clock.now
        stage.status, stage.reason = "completed", "max_seconds"
        stage.close()
        return stage.report(), stage, client, frames, counts

    def check(self, fps):
        from sightcircuit.hud import camera_stage
        started = time.monotonic()
        report, stage, client, frames, counts = self.simulate(fps)
        self.assertLess(time.monotonic() - started, 120)
        units = 1800 * 5
        cycles = units // CYCLE_UNITS
        frames_per_unit = fps // 5
        self.assertEqual(frames, {5: 9000, 10: 18000}[fps])
        # The report is the stage's own, checked by its schema, and under the byte cap with every budget filled.
        self.assertIs(camera_stage.check_report(report), report)
        size = len(json.dumps(report).encode())
        self.assertLessEqual(size, camera_stage.MAX_REPORT_BYTES)
        self.assertEqual(camera_stage.MAX_REPORT_BYTES, 49152)
        self.assertEqual((report["status"], report["config"]["seconds"], report["config"]["max_fps"]),
                         ("completed", 1800, fps))
        # Every result was counted, each frame with names was sent and acknowledged, and nothing was withheld.
        self.assertEqual(counts["results"], frames * 6 // 8)
        self.assertEqual((report["results"]["results"], report["results"]["results_with_rows"],
                          report["results"]["results_without_rows"], report["results"]["results_too_old"]),
                         (counts["results"], counts["with_names"], counts["empty"], 0))
        self.assertEqual((report["frames"]["submitted"], report["frames"]["sent"],
                          report["frames"]["acknowledged_presented"], report["frames"]["unacknowledged"]),
                         (counts["with_names"],) * 3 + (0,))
        self.assertEqual((report["identities"]["first_frame_id"], report["fields_withheld"]), (1, 0))
        self.assertEqual(stage._queued, {})  # Every frame was answered: nothing is held for a run of any length.
        # The per-name totals equal what the script put up, though only MAX_SPELLS intervals were kept.
        expected = truth(units, frames_per_unit)
        rows = {row["label"]: row for row in report["labels"]["rows"]}
        self.assertEqual(sorted(rows), sorted(NAMES))
        run_start, run_end = report["labels"]["run_start_ns"], report["labels"]["run_end_ns"]
        self.assertEqual((run_start, run_end), (T0, T0 + 1800 * SECOND))
        total_spells = 0
        for name in NAMES:
            spans = expected[name]
            edges = [run_start, *(edge for span in spans for edge in span), run_end]
            gaps = [edges[index + 1] - edges[index] for index in range(0, len(edges), 2)]
            with self.subTest(name=name):
                self.assertTrue(all(later[0] > earlier[1] for earlier, later in zip(spans, spans[1:])))
                self.assertEqual(rows[name]["display_seconds"], round(sum(end - start for start, end in spans) / 1e9, 3))
                self.assertEqual(rows[name]["spells"], len(spans))
                self.assertEqual(rows[name]["longest_gap_seconds"], round(max(gaps) / 1e9, 3))
                kept = rows[name]["intervals"]
                self.assertEqual(kept, [{"start_ms": round((start - run_start) / 1e6, 3),
                                         "end_ms": round((end - run_start) / 1e6, 3)}
                                        for start, end in spans[:len(kept)]])  # The first ones, unchanged.
            total_spells += len(spans)
        self.assertEqual(total_spells, cycles * 7)
        kept = sum(len(row["intervals"]) for row in rows.values())
        self.assertEqual((kept, report["labels"]["spells_dropped"]),
                         (camera_stage.MAX_SPELLS, total_spells - camera_stage.MAX_SPELLS))
        self.assertGreater(sum(row["display_seconds"] for row in rows.values()), 1800)  # About 2.4 names up at a time.
        # The caps on the client's stored records overflowed too, and every count went on past them.
        self.assertEqual((client.presented_count, len(client.presented)),
                         (counts["with_names"], observed_frames.MAX_ACKNOWLEDGEMENTS))
        expiry = report["frame_expired"]
        self.assertEqual((expiry["count"], expiry["recorded"], expiry["dropped"], len(client.expiry_events)),
                         (cycles, camera_stage.MAX_REPORTED_EXPIRIES, cycles - camera_stage.MAX_REPORTED_EXPIRIES,
                          observed_frames.MAX_EXPIRY_EVENTS))
        latency = report["bridge"]["visibility_latency"]
        self.assertEqual((latency["hide"]["requests"], latency["show"]["requests"]), (2 * cycles, 2 * cycles))
        self.assertEqual(client.requests, {"hide": 2 * cycles, "show": 2 * cycles})
        self.assertEqual((latency["max_records"], latency["hide"]["records_kept"] + latency["show"]["records_kept"],
                          latency["records_dropped"]),
                         (observed_frames.MAX_VISIBILITY_RECORDS, observed_frames.MAX_VISIBILITY_RECORDS,
                          4 * cycles - observed_frames.MAX_VISIBILITY_RECORDS))
        # The latency figures cover the kept records only, and say so by their own counts; each was answered 1 ms
        # after its request, and no answer to a later request was booked to a kept one.
        for kind in ("hide", "show"):
            figures = latency[kind]["event_after_request_ms"]
            self.assertEqual((figures["count"], figures["min"], figures["max"]),
                             (latency[kind]["records_kept"], 1.0, 1.0))
            self.assertEqual((latency[kind]["settled_by_next_request"], latency[kind]["neither_within_bound"]), (0, 0))
        return size

    def test_thirty_minutes_at_five_frames_a_second_is_9000_frames_with_exact_totals(self):
        self.check(5)

    def test_thirty_minutes_at_ten_frames_a_second_is_18000_frames_with_exact_totals(self):
        self.check(10)

    def test_a_run_that_names_every_class_still_has_its_report_with_exact_totals(self):
        """Eighty names (a detector's whole class list) beside every other budget full is more than the size cap
        holds: the stored intervals are given up, all of them, and counted; the report is the run's own, valid and
        under the cap, with every name's row and its exact totals. Before item L32 such a report was replaced by an
        error."""
        from sightcircuit.detection import DETECTORS, class_names
        from sightcircuit.hud import camera_stage
        from sightcircuit.hud.contract import row_label
        most = max(DETECTORS, key=lambda name: len(class_names(name)))  # The detector that names the most classes.
        names = tuple(sorted({row_label(name) for name in class_names(most)}))
        self.assertEqual((most, len(names)), ("yolox-nano", 80))
        report, _, _, _, counts = self.simulate(10, names=names)
        self.assertIs(camera_stage.check_report(report), report)
        self.assertLessEqual(len(json.dumps(report).encode()), camera_stage.MAX_REPORT_BYTES)
        self.assertEqual((report["status"], report["results"]["results"]), ("completed", counts["results"]))
        expected = truth(1800 * 5, 2, names)
        rows = {row["label"]: row for row in report["labels"]["rows"]}
        self.assertEqual(sorted(rows), sorted(names))
        for name in names:
            spans = expected[name]
            with self.subTest(name=name):
                self.assertEqual((rows[name]["display_seconds"], rows[name]["spells"], rows[name]["intervals"]),
                                 (round(sum(end - start for start, end in spans) / 1e9, 3), len(spans), []))
        total = sum(len(spans) for spans in expected.values())
        self.assertEqual((report["labels"]["spells_dropped"], total), (total, 1125 * 7))  # Every interval, counted.
        with self.assertRaisesRegex(ValueError, "camera_hud_window_intervals_incomplete"):  # No verdict from it.
            camera_stage.named_in_window(report, names[0], window_seconds=60, fraction=0.9, max_gap_seconds=2)

    def test_a_short_run_reports_as_before_with_nothing_dropped(self):
        """The same script for 16 seconds: no cap is reached, and the kept intervals are all of them."""
        report, _, client, frames, _ = self.simulate(5, seconds=16)
        rows = {row["label"]: row for row in report["labels"]["rows"]}
        expected = {name: spans for name, spans in truth(80, 1).items() if spans}
        self.assertEqual((frames, sorted(rows), report["labels"]["spells_dropped"]), (80, sorted(expected), 0))
        for name, spans in expected.items():
            self.assertEqual((rows[name]["spells"], len(rows[name]["intervals"])), (len(spans), len(spans)))
        latency = report["bridge"]["visibility_latency"]
        self.assertEqual((latency["records_dropped"], latency["hide"]["requests"], latency["hide"]["records_kept"]),
                         (0, 20, 20))


class LedgerTotalsTests(unittest.TestCase):
    """``DisplayLedger``'s totals by themselves; standard library only."""

    def test_a_names_totals_cover_every_interval_and_a_name_with_none_kept_still_has_its_row(self):
        from sightcircuit.hud.camera_stage import MAX_SPELLS, DisplayLedger
        ledger = DisplayLedger()
        for index in range(MAX_SPELLS + 40):  # "cup" takes the whole budget and 40 more.
            ledger.presented(("cup",), index * 100, index * 100 + 1000, True)
            ledger.expired(index * 100 + 60)
        late = (MAX_SPELLS + 40) * 100
        ledger.presented(("vase",), late, late + 1000, True)  # Never kept: the budget is spent.
        ledger.presented(("vase",), late + 50, late + 1050, True)  # Replaced in place: the same spell goes on.
        ledger.hidden(late + 80)
        ledger.shown(late + 90)
        ledger.finish(late + 200)
        rows = {row["label"]: row for row in ledger.rows(0, late + 1000)}
        self.assertEqual((rows["cup"]["spells"], len(rows["cup"]["intervals"]), rows["cup"]["display_seconds"]),
                         (MAX_SPELLS + 40, MAX_SPELLS, round((MAX_SPELLS + 40) * 60 / 1e9, 3)))
        self.assertEqual((rows["vase"]["spells"], rows["vase"]["intervals"], rows["vase"]["display_seconds"]),
                         (2, [], round((80 + 110) / 1e9, 3)))
        # An interval that extends a dropped one is not a second drop: 40 of cup's and vase's two.
        self.assertEqual((ledger.count, ledger.dropped), (MAX_SPELLS, 42))
        # The longest gap is from every interval too: vase's is the lead-in, cup's the tail after its last one.
        self.assertEqual(rows["vase"]["longest_gap_seconds"], round(late / 1e9, 3))
        self.assertEqual(rows["cup"]["longest_gap_seconds"], round((late + 1000 - (late - 40)) / 1e9, 3))

    def test_every_class_a_detector_names_can_have_its_row(self):
        """Every class of each detector with a row of its own, and the interval budget full: the rows are a list the
        report's schema takes (at most ``MAX_RECORD_LIST`` records)."""
        from sightcircuit.detection import DETECTORS, class_names
        from sightcircuit.hud.camera_stage import MAX_RECORD_LIST, MAX_SPELLS, DisplayLedger
        from sightcircuit.hud.contract import row_label
        names = sorted({row_label(name) for detector in DETECTORS for name in class_names(detector)})
        self.assertTrue(80 <= len(names) <= MAX_RECORD_LIST)
        ledger = DisplayLedger()
        second = SECOND
        for index in range(18000):
            name = names[index % len(names)]
            ledger.presented((name,), T0 + index * second // 10, T0 + index * second // 10 + second, True)
            ledger.hidden(T0 + index * second // 10 + 50 * MS)
        ledger.finish(T0 + 1800 * second)
        rows = ledger.rows(T0, T0 + 1800 * second)
        self.assertEqual((len(rows), sum(len(row["intervals"]) for row in rows), ledger.dropped),
                         (len(names), MAX_SPELLS, 18000 - MAX_SPELLS))
        # The rows alone, of the stage's 49,152 bytes; a report that is too large with them gives up its intervals
        # (``LongRunTests.test_a_run_that_names_every_class_still_has_its_report_with_exact_totals``).
        self.assertLess(len(json.dumps(rows).encode()), 30_000)


class VisibilityRecordCapTests(unittest.TestCase):
    """The client's visibility records past their cap; standard library only, nothing launched."""

    def test_an_answer_to_a_request_past_the_cap_is_never_booked_to_a_kept_request(self):
        client = ObservedFrameClient()
        cap = observed_frames.MAX_VISIBILITY_RECORDS
        for index in range(cap):  # Every kept request but the last is answered by its event 2 ms later.
            kind = ("hide", "show")[index % 2]
            client._line({"event": f"{kind}_requested", "request_ns": index * 10 * MS})
            if index < cap - 1:
                client._line({"event": "overlay_hidden" if kind == "hide" else "overlay_shown",
                              "observed_ns": index * 10 * MS + 2 * MS})
        last_kept = client.visibility_records[-1]
        self.assertEqual((len(client.visibility_records), last_kept["kind"], last_kept["event_ns"]), (cap, "show", None))
        # Past the cap: a show request and the event that answers it, 9 ms later. Before item L32 the request was
        # not held at all, and its event was booked to the kept show still waiting, as that one's latency.
        late = cap * 10 * MS
        client._line({"event": "show_requested", "request_ns": late})
        client._line({"event": "overlay_shown", "observed_ns": late + 9 * MS})
        client._line({"event": "visibility_api_reading", "request_ns": late, "outcome": "turned",
                      "api_turned_ns": late + 9 * MS})
        self.assertEqual((len(client.visibility_records), last_kept["event_ns"], last_kept["api_ns"]), (cap, None, None))
        self.assertEqual(client.visibility_requests_seen, {"hide": cap // 2, "show": cap // 2 + 1})
        latency = client.visibility_latency()
        self.assertEqual((latency["max_records"], latency["records_dropped"]), (cap, 1))
        show = latency["show"]
        self.assertEqual((show["requests"], show["records_kept"], show["event_after_request_ms"]["count"],
                          show["event_after_request_ms"]["max"]), (cap // 2 + 1, cap // 2, cap // 2 - 1, 2.0))
        # A show that could show nothing, past the cap, marks its own request and no kept one.
        client._line({"event": "show_requested", "request_ns": late + 20 * MS})
        client._line({"event": "show_returned", "ok": True, "reason": "no_image", "returned_ns": late + 21 * MS})
        self.assertEqual((last_kept["no_image"], client.visibility_latency()["show"]["answered_no_image"]), (False, 0))
        # Only the latest few past the cap are held, so the client's memory does not grow with the run.
        for index in range(1000):
            client._line({"event": "hide_requested", "request_ns": late + (index + 10) * 10 * MS})
        self.assertEqual((len(client._visibility_unkept), len(client.visibility_records)),
                         (observed_frames.VISIBILITY_OPEN_RECORDS, cap))
        self.assertEqual(client.visibility_latency()["records_dropped"], 1002)


if __name__ == "__main__":
    unittest.main()
