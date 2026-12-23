"""Long runs through the camera HUD stage with simulated frames (work-order item L32, step LIVE).

A run of step LIVE may last 1800 seconds: 9000 frames at 5 a second, 18000 at
the contract's 10. These tests put that many results through the real
``CameraHudStage`` (its annotator, its sink, its ledger, its report) and the
real ``ObservedFrameClient``'s line handling, with the bridge scripted in the
client's place on a simulated clock: nothing is launched, no camera stand-in
runs and nothing sleeps. Twenty names appear and disappear so that the caps on
stored records overflow: the display intervals, the visibility records and
the expiry events at both rates, and the stored answers to frames at 10 a
second (at 5 a second the 3,825 presented frames stay under that cap of 4,096;
``AcknowledgementCapTests`` takes it past the cap by itself). Each name's
displayed time, number of spells and longest gap in the report are compared
with what the script itself put up.
The scripted bridge answers as the real one does where that matters to the
bookkeeping: a tile left up expires at its deadline, a tile taken down that
no frame follows is reported expired too, a frame can be refused, and one
expiry late in the run is taken down much later than the others.

``RealisticReportTests`` measures the report's size on a report that has
what a real run's has: the source's, the pipeline's and the bridge's blocks
of one real run of the stage on the camera stand-in and the validation
bridge, the box panel's block, twenty 20-character names and a 16-digit
clock.

What this shows is the bookkeeping of a long run. It is not a run on a
headset, on SteamVR or on the bridge binary, and no time here is a Frame
measurement.
"""
import copy
import importlib.util
import json
import signal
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
from sightcircuit.overlay import DEFAULT_BRIDGE
from sightcircuit.runtime.supervision import RECORD_AND_POLL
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
EXPIRY_NOTICE_NS = 1 * MS  # How long after a deadline the scripted bridge notices it.
# One expiry late in a long run, past the first 1,024 the client stores, is noticed and taken down much later than
# every other: the maxima in the report must be these, from every line, not from the stored ones.
LATE_CYCLE, LATE_NOTICE_NS, LATE_HIDE_NS = 1100, 30 * MS, 40 * MS
REFUSED_EVERY = 10  # In every tenth cycle (cycles 4, 14, ...) the bridge refuses the second unit's frames as stale.


def cycle_names(cycle, names=NAMES):
    """The four names of one cycle: A and B, the one shown beside A, and the third of the last tile."""
    return tuple(names[(cycle + offset) % len(names)] for offset in (0, 7, 4, 13))


def unit_names(unit, names=NAMES):
    """What the scripted detector finds in one 200 ms unit: names (a tile), ``()`` (nothing: the tile is taken down)
    or None (no result at all). An even cycle ends with a tile of three names left up to expire; an odd cycle ends
    on its second take-down with nothing after it, so the tile that was taken down expires unseen."""
    cycle = unit // CYCLE_UNITS
    a, b, beside, third = cycle_names(cycle, names)
    last = (a, b, third) if cycle % 2 == 0 else None
    return ((a, b), (a, b), (), (a, beside), (), last, None, None)[unit % CYCLE_UNITS]


def refuses(unit):
    """Whether the scripted bridge refuses the frames of this unit: the second unit of every tenth cycle."""
    return unit % CYCLE_UNITS == 1 and (unit // CYCLE_UNITS) % REFUSED_EVERY == 4


class Clock:
    """The simulated host clock: ``monotonic_ns`` is the script's, everything else the real module's."""

    def __init__(self, start=T0):
        self.start = self.now = start

    def module(self):
        return types.SimpleNamespace(monotonic_ns=lambda: self.now, monotonic=time.monotonic,
                                     perf_counter=time.perf_counter, sleep=time.sleep)


class ScriptedBridge(ObservedFrameClient):
    """The observed-frame client with a bridge scripted in its place; nothing is launched.

    Each call the stage makes is answered at once with the lines a bridge writes for it, handed to the client's own
    line handler (``_line``), so the client's counts and caps and the stage's listener see what they would see from
    a bridge: a frame is presented ``PRESENT_NS`` after the call (and shown ``SHOW_NS`` after it when the tile was
    taken down), a take-down's hide returns after ``HIDE_NS``, and a tile whose deadline has passed is reported
    expired, its hide returned ``EXPIRY_HIDE_NS`` after the deadline, before anything later is answered. As the
    real bridge does, it reports that expiry for a tile that was taken down and that no frame followed, too.
    ``refuse(frame_id)`` says which frames it answers ``frame_refused`` (stale) instead; ``late(deadline_ns)`` gives
    one expiry's own, larger, lateness; ``answers`` false makes it answer no frame at all.
    """

    def __init__(self, clock, *, layout=None, refuse=None, late=None, close_report=None, answers=True):
        super().__init__(validation_only=True, **({} if layout is None else {"layout": layout}))
        self.clock, self.deadline, self.tile = clock, None, None
        self.requests = {"hide": 0, "show": 0}
        self.refuse, self.late, self.close_report, self.answers = refuse, late, close_report, answers
        self.refused_ids, self.expiries, self.sent_ids = [], [], []

    def _running(self):
        return not self.final

    def _expire(self):
        if self.deadline is None or self.clock.now < self.deadline:
            return
        frame_id, observed_ns = self.tile
        deadline, self.deadline = self.deadline, None
        noticed_after, hidden_after = (None if self.late is None else self.late(deadline)) or (EXPIRY_NOTICE_NS,
                                                                                               EXPIRY_HIDE_NS)
        noticed, hidden = deadline + noticed_after, deadline + hidden_after
        values = {"deadline_ns": deadline, "observed_ns": noticed, "validation_only": True,
                  "content_current": False, "frame_id": frame_id, "frame_observed_ns": observed_ns,
                  "outcome": "hidden", "hide_called_ns": noticed, "hide_returned_ns": hidden, "hide_ok": True,
                  "hide_error": "VROverlayError_None", "api_visible_after_hide": False, "texture_cleared": True,
                  "api_hidden_ns": hidden, "hidden_event_ns": hidden, "api_hidden_after_hide_ms": 0.0,
                  "hidden_event_after_hide_ms": 0.0, "withdrawal_settled": True, "settled_by": "event",
                  "settle_bound_ms": 250, "settle_bound_from": "hide_returned"}
        assert set(values) == set(EXPIRY_EVENT_FIELDS)
        self.expiries.append((deadline, noticed_after, hidden_after, self.hidden))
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
        self.sent_ids.append(frame_id)
        self._notify("frame_sent", frame_id=frame_id, observed_ns=observed_ns, expires_ns=expires_ns,
                     sent_ns=now + MS, hidden=self.hidden, token=token)
        if not self.answers:  # A bridge that says nothing of any frame: no line, and nothing is up.
            return True
        if self.refuse is not None and self.refuse(frame_id):  # Refused: the tile before it stays as it was.
            self.refused_ids.append(frame_id)
            self._line({"event": "frame_refused", "frame_id": frame_id, "reason": "stale"})
            return True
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
        return True  # The tile's deadline stands: the bridge reports its expiry although it is down already.

    def close(self):
        self._expire()  # A bridge reports an expiry at its deadline, not at the next frame.
        self.final = True
        if self.close_report is not None:  # A real run's close report, at its real size.
            return copy.deepcopy(self.close_report)
        return {"cleanup_confirmed": True, "started": True, "native_report": None, "error": None}


def late_expiry(start, frames_per_unit):
    """``late(deadline_ns)`` for the scripted bridge: the lateness of the one late expiry, that of the tile left up
    at the end of cycle ``LATE_CYCLE``; None for every other."""
    last_call = (start + (LATE_CYCLE * CYCLE_UNITS + 5) * UNIT_NS + (frames_per_unit - 1) * UNIT_NS // frames_per_unit)
    deadline = last_call - RESULT_LATENCY_NS + MAX_DISPLAY_AGE_NS
    return lambda at: (LATE_NOTICE_NS, LATE_HIDE_NS) if at == deadline else None


def truth(units, frames_per_unit, names=NAMES, start=T0):
    """What the script put up, from the script alone: per name every interval the bridge's lines said its tile was
    up, as ``(start_ns, end_ns)``. Nothing here reads the stage, its ledger or the client."""
    frame_ns = UNIT_NS // frames_per_unit
    intervals = {name: [] for name in names}
    for cycle in range(units // CYCLE_UNITS):
        base = start + cycle * CYCLE_UNITS * UNIT_NS
        a, b, beside, third = cycle_names(cycle, names)
        # Units 0 and 1: A and B until unit 2's hide. After an even cycle its last tile had expired and the frame
        # is presented visible; after an odd one the tile is still taken down, and the show after the frame brings
        # it up. (A refused frame in unit 1 changes nothing: unit 0's tile stays up until the hide.)
        first = (base + (SHOW_NS if cycle % 2 == 0 and cycle > 0 else PRESENT_NS), base + 2 * UNIT_NS + HIDE_NS)
        # Unit 3: A and its neighbour, shown after the take-down, until unit 4's hide.
        second = (base + 3 * UNIT_NS + SHOW_NS, base + 4 * UNIT_NS + HIDE_NS)
        spans = [(a, (first, second)), (b, (first,)), (beside, (second,))]
        if cycle % 2 == 0:
            # Unit 5: three names, shown, then no result: up until the hide after the last frame's deadline.
            last_call = base + 5 * UNIT_NS + (frames_per_unit - 1) * frame_ns
            hide_after = LATE_HIDE_NS if cycle == LATE_CYCLE else EXPIRY_HIDE_NS
            third_tile = (base + 5 * UNIT_NS + SHOW_NS, last_call - RESULT_LATENCY_NS + MAX_DISPLAY_AGE_NS + hide_after)
            spans = [(a, (first, second, third_tile)), (b, (first, third_tile)), (beside, (second,)),
                     (third, (third_tile,))]
        for name, own in spans:
            intervals[name].extend(own)
    return intervals


class SimulatedRun:
    """What the simulated-run tests share: one run of the script through a real stage with the scripted bridge."""

    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.directory.cleanup)
        cls.binary = fake_camera_export.install(cls.directory.name)  # Named by the source; launched only where said.

    def simulate(self, fps, seconds=1800, names=NAMES, *, start=T0, panel=False, target_label=None, real=None,
                 answers=True):
        """One simulated run of ``seconds`` at ``fps`` over ``names``: ``(report, stage, client, frames, counts)``.

        ``panel`` draws for the box panel instead of the strip; ``real`` is a real run's stage, whose source,
        pipeline and bridge reports this run then carries at their real size (``RealisticReportTests``)."""
        import numpy as np
        from sightcircuit.camera.region import Mapping
        from sightcircuit.hud import camera_stage
        from sightcircuit.hud.boxes import Alignment
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG
        clock = Clock(start)
        frames_per_unit = fps // 5
        frames, units = seconds * fps, seconds * 5
        self.assertEqual((frames, units % CYCLE_UNITS, frames_per_unit * 5), (units * frames_per_unit, 0, fps))
        limits = {"fps": fps, "max_seconds": seconds, "max_frames": frames}
        source = CameraHelperSource(self.binary, limits, confirmed=True)
        client = ScriptedBridge(clock, layout=BOX_PANEL_CONFIG if panel else None, answers=answers,
                                refuse=lambda frame_id: refuses((frame_id - 1) // frames_per_unit),
                                late=late_expiry(start, frames_per_unit),
                                close_report=None if real is None else real._bridge_report)
        options = {"config": BOX_PANEL_CONFIG, "alignment": Alignment()} if panel else {}
        stage = camera_stage.CameraHudStage(source, object(), client, max_fps=fps, seconds=seconds,
                                            target_label=target_label, **options)
        if real is not None:  # The blocks a real run's report has and a scripted one lacks, at their real size.
            source_report = real.source.report()
            source.report = lambda: copy.deepcopy(source_report)
            stage.pipeline = real.pipeline
        bgr = np.zeros((48, 64, 3), np.uint8)
        counts = {"results": 0, "with_names": 0, "empty": 0, "refused": 0}
        patch = mock.patch.object(camera_stage, "time", clock.module())
        patch.start()
        self.addCleanup(patch.stop)
        stage.run_start_ns = clock.now  # What ``open`` records once the bridge is ready.
        frame_ns = UNIT_NS // frames_per_unit
        for index in range(frames):
            unit = index // frames_per_unit
            found = unit_names(unit, names)
            if found is None:  # No result for this frame: the detector was busy, the pipeline skipped it.
                continue
            clock.now = start + index * frame_ns
            result = DetectionResult(tuple(Detection(name, 0.9, box) for name, box in zip(found, BOXES)), 1.0)
            if panel:  # What ``_convert`` leaves for the annotator: the stand-in's 64 x 48 frame, whole.
                stage._mapping = Mapping((64, 48), (0, 0, 64, 48), (64, 48), 0, (64, 48))
            image = stage._tile(bgr, result)  # The pipeline's annotator, then its sink.
            stage.submit(types.SimpleNamespace(
                result=result, image=image, index=index + 1, expires_ns=None,
                frame=types.SimpleNamespace(sequence=index + 1, observed_ns=clock.now - RESULT_LATENCY_NS)))
            counts["results"] += 1
            counts["with_names" if found else "empty"] += 1
            counts["refused"] += bool(found) and refuses(unit)
        clock.now = start + seconds * SECOND  # The run's bound.
        stage.ended_ns = clock.now
        stage.status, stage.reason = "completed", "max_seconds"
        stage.close()
        return stage.report(), stage, client, frames, counts

    def assert_totals(self, report, expected, names, *, listed=True):
        """Each name's row against the script's own intervals; returns the number of spells in all."""
        rows = {row["label"]: row for row in report["labels"]["rows"]}
        self.assertEqual(sorted(rows), sorted(name for name in names if expected[name]))
        run_start, run_end = report["labels"]["run_start_ns"], report["labels"]["run_end_ns"]
        total = 0
        for name in rows:
            spans = expected[name]
            edges = [run_start, *(edge for span in spans for edge in span), run_end]
            gaps = [edges[index + 1] - edges[index] for index in range(0, len(edges), 2)]
            with self.subTest(name=name):
                self.assertTrue(all(later[0] > earlier[1] for earlier, later in zip(spans, spans[1:])))
                self.assertEqual(rows[name]["display_seconds"], round(sum(end - start for start, end in spans) / 1e9, 3))
                self.assertEqual(rows[name]["spells"], len(spans))
                self.assertEqual(rows[name]["longest_gap_seconds"], round(max(gaps) / 1e9, 3))
                kept = rows[name]["intervals"]
                if listed:  # The first ones, unchanged.
                    self.assertEqual(kept, [{"start_ms": round((start - run_start) / 1e6, 3),
                                             "end_ms": round((end - run_start) / 1e6, 3)}
                                            for start, end in spans[:len(kept)]])
            total += len(spans)
        return total


@unittest.skipUnless(RUNNABLE, "Needs Linux, NumPy and OpenCV")
class LongRunTests(SimulatedRun, unittest.TestCase):
    def check(self, fps):
        from sightcircuit.hud import camera_stage
        started = time.monotonic()
        report, stage, client, frames, counts = self.simulate(fps)
        self.assertLess(time.monotonic() - started, 120)
        units = 1800 * 5
        cycles = units // CYCLE_UNITS
        even, odd = (cycles + 1) // 2, cycles // 2
        frames_per_unit = fps // 5
        refused_cycles = len([cycle for cycle in range(cycles) if cycle % REFUSED_EVERY == 4])
        self.assertEqual((frames, cycles, even, odd, refused_cycles), ({5: 9000, 10: 18000}[fps], 1125, 563, 562, 113))
        # The report is the stage's own, checked by its schema, and under the byte cap with every budget filled.
        self.assertIs(camera_stage.check_report(report), report)
        self.assertLessEqual(len(json.dumps(report).encode()), camera_stage.MAX_REPORT_BYTES)
        self.assertEqual(camera_stage.MAX_REPORT_BYTES, 65536)
        self.assertEqual((report["status"], report["config"]["seconds"], report["config"]["max_fps"]),
                         ("completed", 1800, fps))
        # Every result was counted; each frame with names was sent, and answered presented or refused.
        self.assertEqual(counts, {"results": (even * 6 + odd * 5) * frames_per_unit,
                                  "with_names": (even * 4 + odd * 3) * frames_per_unit,
                                  "empty": cycles * 2 * frames_per_unit, "refused": refused_cycles * frames_per_unit})
        self.assertEqual((report["results"]["results"], report["results"]["results_with_rows"],
                          report["results"]["results_without_rows"], report["results"]["results_too_old"]),
                         (counts["results"], counts["with_names"], counts["empty"], 0))
        presented = counts["with_names"] - counts["refused"]
        self.assertEqual((report["frames"]["submitted"], report["frames"]["sent"],
                          report["frames"]["acknowledged_presented"], report["frames"]["acknowledged_refused"],
                          report["frames"]["refused_reasons"]["stale"], report["frames"]["unacknowledged"]),
                         (counts["with_names"], counts["with_names"], presented, counts["refused"],
                          counts["refused"], 0))
        self.assertEqual(len(client.refused_ids), counts["refused"])
        self.assertEqual((report["identities"]["first_frame_id"], report["fields_withheld"]), (1, 0))
        self.assertEqual(stage._queued, {})  # Every frame was answered: nothing is held for a run of any length.
        # The per-name totals equal what the script put up, though only MAX_SPELLS intervals were kept.
        self.assertEqual((report["labels"]["run_start_ns"], report["labels"]["run_end_ns"]), (T0, T0 + 1800 * SECOND))
        total_spells = self.assert_totals(report, truth(units, frames_per_unit), NAMES)
        self.assertEqual(total_spells, even * 7 + odd * 4)
        rows = report["labels"]["rows"]
        self.assertEqual((sum(len(row["intervals"]) for row in rows), report["labels"]["spells_dropped"]),
                         (camera_stage.MAX_SPELLS, total_spells - camera_stage.MAX_SPELLS))
        self.assertGreater(sum(row["display_seconds"] for row in rows), 1800)  # More than one name up at a time.
        # The caps on the client's stored records overflowed too, and every count went on past them.
        # The script's own numbers: at 5 a second 3,938 frames with names less 113 refused, which stays under the
        # 4,096 stored answers; at 10 a second twice that, and the stored answers stop at their cap while the count
        # goes on. (``AcknowledgementCapTests`` takes both kinds of answer past the cap by themselves.)
        self.assertEqual((presented, client.presented_count, len(client.presented)),
                         {5: (3825, 3825, 3825), 10: (7650, 7650, observed_frames.MAX_ACKNOWLEDGEMENTS)}[fps])
        # One expiry a cycle (the tile left up, or the tile taken down that no frame followed), and one more where
        # the bridge refused the frames that would have renewed a taken-down tile.
        expiries = cycles + refused_cycles
        expiry = report["frame_expired"]
        self.assertEqual((expiry["count"], expiry["recorded"], expiry["dropped"], len(client.expiry_events)),
                         (expiries, camera_stage.MAX_REPORTED_EXPIRIES, expiries - camera_stage.MAX_REPORTED_EXPIRIES,
                          observed_frames.MAX_EXPIRY_EVENTS))
        self.assertEqual(sum(1 for _, _, _, taken_down in client.expiries if taken_down), odd + refused_cycles)
        # How late the latest expiry was noticed and hidden: from every line. The late one came after the first
        # 1,024 the client stores, and every stored or reported one was 1 ms and 2 ms late.
        late = [index for index, (_, noticed, _, _) in enumerate(client.expiries) if noticed == LATE_NOTICE_NS]
        self.assertEqual(len(late), 1)
        self.assertGreater(late[0], observed_frames.MAX_EXPIRY_EVENTS)
        self.assertEqual((expiry["max_noticed_after_deadline_ms"], expiry["max_hide_returned_after_deadline_ms"]),
                         (LATE_NOTICE_NS / 1e6, LATE_HIDE_NS / 1e6))
        self.assertEqual({(event["noticed_after_deadline_ms"], event["hide_returned_after_deadline_ms"])
                          for event in expiry["events"]}, {(1.0, 2.0)})
        self.assertEqual(max(event["observed_ns"] - event["deadline_ns"] for event in client.expiry_events),
                         EXPIRY_NOTICE_NS)
        # Two hides a cycle; a show for each tile that follows a take-down.
        latency = report["bridge"]["visibility_latency"]
        shows = even * 2 + odd + (even - 1)
        self.assertEqual(client.requests, {"hide": 2 * cycles, "show": shows})
        self.assertEqual((latency["hide"]["requests"], latency["show"]["requests"]), (2 * cycles, shows))
        self.assertEqual((latency["max_records"], latency["hide"]["records_kept"] + latency["show"]["records_kept"],
                          latency["records_dropped"]),
                         (observed_frames.MAX_VISIBILITY_RECORDS, observed_frames.MAX_VISIBILITY_RECORDS,
                          2 * cycles + shows - observed_frames.MAX_VISIBILITY_RECORDS))
        # The latency figures cover the kept records only, and say so by their own counts; each was answered 1 ms
        # after its request, and no answer to a later request was booked to a kept one.
        for kind in ("hide", "show"):
            figures = latency[kind]["event_after_request_ms"]
            self.assertEqual((figures["count"], figures["min"], figures["max"]),
                             (latency[kind]["records_kept"], 1.0, 1.0))
            self.assertEqual((latency[kind]["settled_by_next_request"], latency[kind]["neither_within_bound"]), (0, 0))

    def test_thirty_minutes_at_five_frames_a_second_is_9000_frames_with_exact_totals(self):
        self.check(5)

    def test_thirty_minutes_at_ten_frames_a_second_is_18000_frames_with_exact_totals(self):
        self.check(10)

    def test_a_run_that_names_every_class_has_every_row_and_its_intervals_under_the_cap(self):
        """Eighty names (a detector's whole class list) beside every other budget full: every name has its row with
        exact totals, the 256 intervals are listed, and the report is under the cap."""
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
        total = self.assert_totals(report, truth(1800 * 5, 2, names), names)
        self.assertEqual((sum(len(row["intervals"]) for row in report["labels"]["rows"]),
                          report["labels"]["spells_dropped"]), (camera_stage.MAX_SPELLS, total - camera_stage.MAX_SPELLS))

    def test_a_report_over_the_cap_gives_up_only_the_intervals_it_must_the_latest_first_and_the_targets_last(self):
        """The fallback, with the cap lowered to make it act: a report that is too large is still the run's own. It
        gives up stored intervals, as few as make it fit, the latest first, and none of the target's while another
        label still has one; each one given up is counted, and every row keeps its exact totals."""
        from sightcircuit.hud import camera_stage
        names, target = NAMES[:5], NAMES[0]  # Five names for 24 seconds: nothing is dropped by the budgets.
        report, stage, _, _, _ = self.simulate(5, seconds=24, names=names, target_label=target)
        expected = truth(24 * 5, 1, names)
        whole = copy.deepcopy(report)
        size = len(json.dumps(whole).encode())
        listed = {row["label"]: row["intervals"] for row in whole["labels"]["rows"]}
        others = sum(len(spans) for name, spans in listed.items() if name != target)
        self.assertEqual((whole["labels"]["spells_dropped"], whole["labels"]["target_spells_dropped"]), (0, 0))
        self.assertGreater(min(len(listed[target]), others), 10)
        # A little too large: a few of the other labels' latest intervals go, and none of the target's.
        with mock.patch.object(camera_stage, "MAX_REPORT_BYTES", size - 300):
            trimmed = stage.report()
            self.assertLessEqual(len(json.dumps(trimmed).encode()), size - 300)
        rows = {row["label"]: row["intervals"] for row in trimmed["labels"]["rows"]}
        gone = sum(len(listed[name]) - len(rows[name]) for name in rows)
        self.assertEqual((rows[target], trimmed["labels"]["spells_dropped"],
                          trimmed["labels"]["target_spells_dropped"]), (listed[target], gone, 0))
        self.assertGreater(gone, 0)
        for name in rows:  # What is left of each row is its first intervals; what went is its latest.
            self.assertEqual(rows[name], listed[name][:len(rows[name])])
        kept_last = max(interval["start_ms"] for name in rows if name != target for interval in rows[name])
        given_first = min(interval["start_ms"] for name in rows if name != target
                          for interval in listed[name][len(rows[name]):])
        # The latest of all the other labels' intervals, not one row's (two names of one tile start together).
        self.assertGreaterEqual(given_first, kept_last)
        self.assert_totals(trimmed, expected, names)
        self.assertEqual(camera_stage.named_in_window(trimmed, target, window_seconds=1, fraction=0.1,
                                                      max_gap_seconds=5)["found"], True)  # Its verdict still stands.
        # The count given up is the smallest that fits: with the last one given up put back (the earliest of
        # them, which the order gives up last), the report is over the cap again.
        self.assertGreater(self.size_with_one_put_back(trimmed, listed, [name for name in rows if name != target]),
                           size - 300)
        with mock.patch.object(camera_stage, "MAX_REPORT_BYTES", size - 300):
            again = stage.report()
        self.assertEqual(again, trimmed)  # And the same report every time it is asked for.
        # So much too large that every other label's intervals are gone: only then the target's, its latest first.
        without_others = copy.deepcopy(whole)
        for row in without_others["labels"]["rows"]:
            if row["label"] != target:
                row["intervals"] = []
        bare = len(json.dumps(without_others).encode())
        with mock.patch.object(camera_stage, "MAX_REPORT_BYTES", bare - 200):
            cut = stage.report()
            self.assertLessEqual(len(json.dumps(cut).encode()), bare - 200)
        rows = {row["label"]: row["intervals"] for row in cut["labels"]["rows"]}
        lost = len(listed[target]) - len(rows[target])
        self.assertEqual([name for name in rows if name != target and rows[name]], [])
        self.assertGreater(lost, 0)
        self.assertGreater(self.size_with_one_put_back(cut, listed, [target]), bare - 200)  # No more than needed.
        self.assertEqual((rows[target], cut["labels"]["spells_dropped"], cut["labels"]["target_spells_dropped"]),
                         (listed[target][:-lost], others, lost))
        self.assert_totals(cut, expected, names)
        with self.assertRaisesRegex(ValueError, "camera_hud_window_intervals_incomplete"):  # Void, by the count.
            camera_stage.named_in_window(cut, target, window_seconds=1, fraction=0.1, max_gap_seconds=5)
        # A report that cannot fit even with no interval listed is refused as before: nothing else is given up.
        with mock.patch.object(camera_stage, "MAX_REPORT_BYTES", 2000), \
                self.assertRaisesRegex(ValueError, "camera_hud_report_field_invalid:report_size"):
            stage.report()
        self.assertEqual(stage.report(), whole)  # And at its real cap the report is whole again.

    def size_with_one_put_back(self, report, listed, names):
        """The size of ``report`` with the interval put back that the fallback gave up last among ``names``: the
        earliest of those given up (the fallback's order is the latest first; of two that start together, the one
        in the later row goes last). ``listed`` is every row's intervals before anything was given up."""
        again = copy.deepcopy(report)
        rows = {row["label"]: row for row in again["labels"]["rows"]}
        position = {row["label"]: index for index, row in enumerate(again["labels"]["rows"])}
        given_up = [(listed[name][len(rows[name]["intervals"])]["start_ms"], -position[name], name)
                    for name in names if len(rows[name]["intervals"]) < len(listed[name])]
        _, _, name = min(given_up)
        rows[name]["intervals"].append(listed[name][len(rows[name]["intervals"])])
        target = again["labels"]["target_label"]
        again["labels"]["target_spells_dropped" if name == target else "spells_dropped"] -= 1
        return len(json.dumps(again).encode())

    def test_frames_the_bridge_never_answers_are_held_only_up_to_the_cap(self):
        """A bridge that writes no line for any frame: the stage holds at most ``MAX_ACKNOWLEDGEMENTS`` frames
        waiting for their answers, the oldest given up first, and reports the rest as unacknowledged."""
        report, stage, client, _, counts = self.simulate(10, seconds=1600, answers=False)
        sent = counts["with_names"]
        self.assertGreater(sent, observed_frames.MAX_ACKNOWLEDGEMENTS + 1000)
        self.assertEqual(len(stage._queued), observed_frames.MAX_ACKNOWLEDGEMENTS)
        # The oldest were given up first: what is held is exactly the latest 4,096 frames sent, in their order.
        self.assertEqual(list(stage._queued), client.sent_ids[-observed_frames.MAX_ACKNOWLEDGEMENTS:])
        self.assertEqual((len(client.sent_ids), min(stage._queued), max(stage._queued)),
                         (sent, client.sent_ids[-observed_frames.MAX_ACKNOWLEDGEMENTS],
                          report["identities"]["last_frame_id"]))
        self.assertEqual((report["frames"]["sent"], report["frames"]["acknowledged_presented"],
                          report["frames"]["unacknowledged"], report["labels"]["rows"]), (sent, 0, sent, []))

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
        expiry = report["frame_expired"]
        self.assertEqual((expiry["count"], expiry["max_noticed_after_deadline_ms"],
                          expiry["max_hide_returned_after_deadline_ms"]), (11, 1.0, 2.0))  # Ten cycles, one refusal.


@unittest.skipUnless(RUNNABLE and DEFAULT_BRIDGE.is_file(),
                     "Needs Linux, NumPy, OpenCV and scripts/build_overlay_bridge.sh")
class RealisticReportTests(SimulatedRun, unittest.TestCase):
    """The report's size, measured on a report that has what a real run's has (review of item L32, A4).

    One real run of the stage on the box panel, with the camera stand-in, the pipeline and the validation bridge,
    gives the source's export block, the pipeline's block and the bridge's close report with its native report.
    A simulated five minutes on the panel then carries those blocks as they are, beside its own full budgets
    (256 intervals, 32 expiry events at the size the bridge writes them), twenty 20-character names and a clock of
    16 digits, as on a machine that has been up for weeks."""
    LONG_NAMES = tuple(f"object name {index:02d} abcde" for index in range(20))
    CLOCK = 2_000_000_000_000_000  # 16 digits of nanoseconds: about 23 days of uptime.

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from sightcircuit.hud import camera_stage
        from sightcircuit.hud.boxes import Alignment
        from sightcircuit.hud.contract import BOX_PANEL_CONFIG
        from tests.test_camera_hud_stage import ScriptedDetector
        for number in RECORD_AND_POLL.numbers:
            cls.addClassCleanup(signal.signal, number, signal.getsignal(number))
        source = CameraHelperSource(cls.binary, {"fps": 5, "max_seconds": 5, "max_frames": 8}, confirmed=True)
        cls.real = camera_stage.CameraHudStage(source, ScriptedDetector(), ObservedFrameClient(layout=BOX_PANEL_CONFIG),
                                               max_fps=10, config=BOX_PANEL_CONFIG, alignment=Alignment())
        cls.real_report = cls.real.run()

    def test_a_full_report_of_a_real_runs_shape_lists_its_256_intervals_under_the_cap(self):
        from sightcircuit.hud import camera_stage
        real = self.real_report
        self.assertEqual((real["status"], real["cleanup"]["ok"]), ("completed", True))
        self.assertEqual({len(name) for name in self.LONG_NAMES}, {20})
        report, _, _, _, _ = self.simulate(5, seconds=320, names=self.LONG_NAMES, start=self.CLOCK, panel=True,
                                           real=self.real)
        self.assertIs(camera_stage.check_report(report), report)
        size = len(json.dumps(report).encode())
        # The blocks of the real run are there, at the size the real run wrote them.
        for name in ("source", "pipeline"):
            self.assertEqual(len(json.dumps(report[name])), len(json.dumps(real[name])), name)
        self.assertEqual(report["bridge"]["final_report"], real["bridge"]["final_report"])
        self.assertGreater(len(json.dumps(report["bridge"]["final_report"])), 1000)
        self.assertGreater(len(json.dumps(report["source"])), 1500)
        self.assertEqual((report["boxes"]["layout_id"], report["config"]["max_boxes"]),
                         (real["boxes"]["layout_id"], real["config"]["max_boxes"]))
        # Every budget is full: 256 intervals listed, 32 expiry events of the size the bridge writes, twenty names.
        rows = report["labels"]["rows"]
        expiry = report["frame_expired"]
        self.assertEqual((len(rows), sum(len(row["intervals"]) for row in rows), expiry["recorded"]),
                         (20, camera_stage.MAX_SPELLS, camera_stage.MAX_REPORTED_EXPIRIES))
        self.assertGreater(report["labels"]["spells_dropped"], 0)
        self.assertTrue(600 <= len(json.dumps(expiry["events"])) / 32 <= 760)  # 660 to 700 B on the real bridge.
        self.assertGreaterEqual(len(str(report["end"]["run_start_ns"])), 16)
        self.assert_totals(report, truth(320 * 5, 1, self.LONG_NAMES, start=self.CLOCK), self.LONG_NAMES)
        # About 47.5 kB here (the validation bridge's native report is shorter than the fixed HUD's; measured on real
        # 30-minute runs in review, about 49 kB): at the edge of the cap this item first chose (49,152) and well
        # under the one sized from the parts.
        self.assertGreater(size, 46_000)
        self.assertLess(size, camera_stage.MAX_REPORT_BYTES - 8_000)
        self.assertEqual(camera_stage.MAX_REPORT_BYTES, 65536)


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
        # The rows alone, of the stage's 65,536 bytes; a report that is too large gives up intervals, as few as it
        # must (``LongRunTests.test_a_report_over_the_cap_gives_up_only_the_intervals_it_must...``).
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


class AcknowledgementCapTests(unittest.TestCase):
    """The client's stored answers past their cap: the counts go on. Standard library only, nothing launched."""

    def test_presented_and_refused_lines_are_counted_past_the_stored_4096(self):
        client = ObservedFrameClient()
        cap, lines = observed_frames.MAX_ACKNOWLEDGEMENTS, observed_frames.MAX_ACKNOWLEDGEMENTS + 904
        reasons = observed_frames.REFUSAL_REASONS
        for frame_id in range(1, lines + 1):
            client._line({"event": "frame_refused", "frame_id": frame_id, "reason": reasons[frame_id % len(reasons)]})
            client._line({"event": "frame_presented", "frame_id": lines + frame_id, "presented_ns": frame_id,
                          "visible": True})
        self.assertEqual((client.refused_count, len(client.refused), sum(client.refused_reasons.values())),
                         (lines, cap, lines))
        self.assertEqual(set(client.refused_reasons.values()), {lines // len(reasons)})
        self.assertEqual((client.presented_count, len(client.presented)), (lines, cap))
        self.assertEqual((min(client.refused), max(client.refused)), (1, cap))  # The first ones are the ones kept.


if __name__ == "__main__":
    unittest.main()
