"""Synthetic counter rows on the fixed HUD (work-order item L9): the driver of device step L-D3, no camera.

``SyntheticRows`` sends the bridge one observed frame five times a second
through ``ObservedFrameClient``: a tile with one names-only row, ``count
NNNN``, drawn by ``hud.render.draw_tile``. Nothing is read from a camera, a
mirror or a file, and no detector runs. Between segments of updates the
schedule holds scheduled stops in which no frame and no hide request is sent,
so the bridge itself must take the tile down at the last frame's deadline,
one second after its observation, and say so with a ``frame_expired`` line.
The report pairs each stop with that line. A stop is not silent on the pipe:
the client's keepalive writes one show request about two seconds into it,
which the bridge, having nothing presented, answers ``no_image``; it brings
nothing back.

The expiry bound is two named parameters of the driver, with acceptance row
G9 as their source: ``hide_called_within_ms``, the runtime's hide is called
within one bridge poll of the deadline, and ``hide_returned_allowance_ms``,
the hide has returned within a stated allowance after the deadline (250 ms
by default, the value proposed to the owner; the row's own wording, "within
1,000 ms plus one poll of the last frame's observation", leaves the runtime's
call no time at all). Each stop reports both measured values and the verdict
of each, so the evidence stands whatever bound the owner decides.

Real output is gated exactly as the stage's: ``run`` asks the client's
``check_start`` first, which refuses ``--fixed-hud`` through the
``LIVE_HUD_OUTPUT`` gate unless a one-run scope record for the ``synthetic``
source verifies (``runtime/scope.py``), before the bridge is launched. On the
validation bridge nothing is displayed and nothing is asked.

The report (kind ``camera_hud_synthetic_rows``) holds counts and timings and
passes ``camera_stage.check_report`` with ``REPORT_BLOCKS`` below. Its times
are when the bridge's calls returned; what a headset displayed is not known
here, and the wearer's observation of the blank tile is the device report's.
"""
import threading
import time

from .. import gates
from ..observed_frames import BRIDGE_COUNTS, ObservedFrameClient
from ..overlay import BRIDGE_INPUT_POLL_NS, CLOSE_REPORT_FIELDS, rgba_from_bgr
from ..runtime.scope import STEPS
from .camera_stage import (HOST_CLOCK, MAX_REPORTED_EXPIRIES, _identifier, bridge_cleanup_ok, bridge_retired_itself, check_report,
                           report_value)
from .contract import (HUD_CONFIG, MAX_DISPLAY_AGE_MS, MAX_DISPLAY_AGE_NS, NO_DIRECTION, HudRow, config_digest,
                       row_label)
from .render import draw_tile

__all__ = ("MAX_SECONDS", "REPORT_BLOCKS", "REPORT_KIND", "UPDATE_HZ", "SyntheticRows", "counter_label", "schedule")

REPORT_KIND = "camera_hud_synthetic_rows"
UPDATE_HZ = 5
STEP = "L-D3"  # The device step the rows and the synthetic boxes run under.
MAX_SECONDS = STEPS[STEP][1]  # That step's record bound (120 s).
STEP_REFUSAL = "synthetic_scope_not_for_this_step"  # A scope asking another step than the driver's, before any use.
MAX_STOPS = 8
# A stop must outlast the tile's deadline (one second after its observation) with room to read the bridge's line.
MIN_STOP_SECONDS, MAX_STOP_SECONDS = 2.0, 10.0
MIN_SEGMENT_UPDATES = UPDATE_HZ  # Every segment shows at least one second of updates.
POLL_MS = BRIDGE_INPUT_POLL_NS / 1e6
EXPIRY_BOUND_MS = MAX_DISPLAY_AGE_MS + POLL_MS  # G9 as written: 1,000 ms plus one poll after the observation.
# The driver's bound, as two parameters (acceptance row G9 is their source; the allowance is under review).
HIDE_CALLED_WITHIN_MS = POLL_MS  # The runtime's hide is called within one bridge poll of the deadline.
HIDE_RETURNED_ALLOWANCE_MS = 250.0  # The hide has returned this long after the deadline at the latest.
BOUND_SOURCE = "acceptance_row_G9"
LINE_WAIT_SECONDS = 0.5  # After a stop, how long to wait for the bridge's line before calling it missing.
STATUSES = ("not_run", "completed", "stopped", "error")
REPORT_BLOCKS = {
    "report_kind": None, "schema_version": None, "status": None, "reason": None, "error_type": None,
    **dict.fromkeys(gates.claims()),
    "validation_only": None, "bridge_mode": None, "images_saved": None, "pixels_in_report": None,
    "physical_display_observed": None, "camera_opened": None, "camera_derived": None, "complete": None,
    "fields_withheld": None,
    "config": ("hud_config_id", "hud_config_sha256", "tile_px", "update_hz", "seconds", "stops", "stop_seconds",
               "max_display_age_ms", "keepalive_seconds", "row"),
    "updates": ("requested", "submitted", "sent", "replaced", "expired_before_send", "acknowledged_presented",
                "acknowledged_refused", "refused_reasons", "unacknowledged", "bridge_received", "bridge_accepted",
                "first_frame_id", "last_frame_id"),
    "stops": ("requested", "reached", "expired", "within_bound", "bound_source", "hide_called_within_ms",
              "hide_returned_allowance_ms", "as_written_bound_ms", "bridge_poll_ms", "basis", "hide_times_reported",
              "keepalives_sent", "events"),
    "frame_expired": ("count", "recorded", "dropped", "events"),
    "end": ("run_start_ns", "ended_ns", "timebase", "elapsed_ms", "bridge_left_on_stop", "stop_requested"),
    "bridge": (*CLOSE_REPORT_FIELDS, "started", "mode", "frames_submitted", "frames_replaced", "frames_withdrawn",
               "frames_expired_before_send", "frames_retransmitted", "take_downs", "shows", "keepalives",
               "visibility_requests", "settings_sent", "frames_presented", "frames_refused", "error", "lines",
               "final_report", "visibility_latency"),
    "cleanup": ("bridge_ok", "ok"),
}


def counter_label(number):
    """The one row's text for update ``number``: ``count 0001``. A fixed word and a number, nothing else."""
    return row_label(f"count {number:04d}")


def schedule(seconds, stops, stop_seconds, *, max_seconds=MAX_SECONDS):
    """The run's plan: ``[("rows", updates), ("stop", seconds), ..., ("rows", updates)]``, ``stops`` stops in all.

    ``seconds`` is the whole run. The updates fill what the stops leave, at
    ``UPDATE_HZ``, split evenly over ``stops + 1`` segments (earlier ones
    take the remainder). Refuses (``ValueError``) a run over ``max_seconds``
    (``MAX_SECONDS``, the L-D3 bound, unless a driver for another step gives its own),
    more than ``MAX_STOPS`` stops, a stop outside ``MIN_STOP_SECONDS`` to
    ``MAX_STOP_SECONDS``, and a plan whose segments would hold less than one
    second of updates each.
    """
    if type(seconds) is not int or not 1 <= seconds <= max_seconds:
        raise ValueError("synthetic_rows_seconds_out_of_range")
    if type(stops) is not int or not 0 <= stops <= MAX_STOPS:
        raise ValueError("synthetic_rows_stops_out_of_range")
    if type(stop_seconds) not in (int, float) or not MIN_STOP_SECONDS <= stop_seconds <= MAX_STOP_SECONDS:
        raise ValueError("synthetic_rows_stop_seconds_out_of_range")
    updates = int(round((seconds - stops * stop_seconds) * UPDATE_HZ))
    each, extra = divmod(updates, stops + 1)
    if updates <= 0 or each < MIN_SEGMENT_UPDATES:
        raise ValueError("synthetic_rows_schedule_too_short")
    plan = []
    for segment in range(stops + 1):
        plan.append(("rows", each + (1 if segment < extra else 0)))
        if segment < stops:
            plan.append(("stop", float(stop_seconds)))
    return plan


class SyntheticRows:
    """One bounded run of counter rows into the bridge's observed-frame path, with scheduled stops.

    ``client`` is an ``ObservedFrameClient``, not started. ``run(stop)``
    refuses real output first (``client.check_start``), then follows
    ``schedule(seconds, stops, stop_seconds)`` and returns ``report()``. An
    error of the run is the report's ``status`` and ``reason``, not an
    exception; only the gate's refusal is raised, before anything is
    launched. ``stop`` (an event) ends the run early; the client is always
    closed, which takes the tile down. A driver runs once.
    ``hide_called_within_ms`` and ``hide_returned_allowance_ms`` are the
    expiry bound (see the module's docstring): both are measured from the
    last frame's deadline and both verdicts are reported per stop.

    A bridge that left by itself and cleanly while ``stop`` was set (a
    terminal's Ctrl-C reaches the bridge too) is a stopped run with a clean
    bridge, not an error.
    """

    # The layout the driver draws for, its report's kind and the name of its picture: a subclass that draws
    # another picture on another fixed layout (``synthetic_boxes``) changes these and ``_tile``, nothing else.
    LAYOUT, KIND, PICTURE = HUD_CONFIG, REPORT_KIND, "names_only_counter"
    BLOCKS = REPORT_BLOCKS  # A subclass whose report has a block of its own (``synthetic_targets``) adds it here.
    STEP = STEP  # The step a real-output run's scope must ask for; a subclass for another step names its own.

    def __init__(self, client, *, seconds, stops=3, stop_seconds=3.0, config=HUD_CONFIG,
                 hide_called_within_ms=HIDE_CALLED_WITHIN_MS, hide_returned_allowance_ms=HIDE_RETURNED_ALLOWANCE_MS):
        if not isinstance(client, ObservedFrameClient):
            raise ValueError("synthetic_rows_requires_observed_frame_client")
        for bound in (hide_called_within_ms, hide_returned_allowance_ms):
            if type(bound) not in (int, float) or not 0 < bound <= MAX_DISPLAY_AGE_MS:
                raise ValueError("synthetic_rows_expiry_bound_invalid")
        self.hide_called_within_ms = float(hide_called_within_ms)
        self.hide_returned_allowance_ms = float(hide_returned_allowance_ms)
        if config != self.LAYOUT:
            raise ValueError("synthetic_rows_config_not_fixed")
        self.plan = self._plan(seconds, stops, stop_seconds)
        self.client, self.config = client, config
        self.seconds, self.stop_seconds = seconds, float(stop_seconds)
        self.stops = sum(1 for kind, _ in self.plan if kind == "stop")
        self.requested = sum(value for kind, value in self.plan if kind == "rows")
        self.status, self.reason, self.failure = "not_run", None, None
        self.submitted = 0
        self.first_frame_id = self.last_frame_id = None
        self.stop_records = []  # One per stop reached: the segment's last frame and when the stop began and ended.
        self.run_start_ns = self.ended_ns = None
        self._bridge_report = None
        self.bridge_left_on_stop = False
        self._ran = False

    def _plan(self, seconds, stops, stop_seconds):
        """The run's plan; ``schedule``'s, unless a subclass lays its segments out otherwise."""
        return schedule(seconds, stops, stop_seconds)

    def _blocks(self, withheld):
        """The report's blocks beyond ``REPORT_BLOCKS``: none here."""
        return {}

    def _tile(self, number):
        rows = (HudRow(counter_label(number), 1.0, NO_DIRECTION),)
        width, height, rgba = rgba_from_bgr(draw_tile(rows, self.config))
        if (width, height) != (self.config.width_px, self.config.height_px):
            raise ValueError("synthetic_rows_tile_size_mismatch")
        return width, height, rgba

    def _end_reason(self):
        """Why the client stopped taking frames, by name, or None: its own output bound (real output only), the
        bridge's error when the bridge gave an identifier, else that the bridge failed or ended."""
        client = self.client
        if getattr(client, "output_bound_reached", False) is True:
            return "output_bound_reached"
        if client.error:
            # The bridge's own word first: a transport error this side saw while the bridge was retiring (its
            # retirement is paced, item L23) must not hide why the bridge ended.
            native = getattr(client, "final_report", None) or {}
            return _identifier(native.get("error"), None) or _identifier(client.error, "overlay_bridge_failed")
        if client.done.is_set():
            return "overlay_bridge_ended"
        return None

    def _check_client(self):
        if self.client.error:
            raise RuntimeError(self.client.error)
        if self.client.done.is_set():
            raise RuntimeError("overlay_bridge_ended")

    def _drive(self, stop):
        client = self.client
        client.start()
        self.run_start_ns = time.monotonic_ns()
        due, number, last = time.monotonic(), 0, None
        for kind, value in self.plan:
            if kind == "stop":
                record = {"last_frame_id": last[0], "last_observed_ns": last[1], "began_ns": time.monotonic_ns()}
                self.stop_records.append(record)
                due += value
                while (remaining := due - time.monotonic()) > 0:
                    if stop.wait(min(remaining, 0.1)):
                        return
                    self._check_client()
                record["ended_ns"] = time.monotonic_ns()
                continue
            for _ in range(value):
                while (remaining := due - time.monotonic()) > 0:
                    if stop.wait(remaining):
                        return
                if stop.is_set():
                    return
                self._check_client()
                number += 1
                width, height, rgba = self._tile(number)
                observed_ns = time.monotonic_ns()
                if not client.submit_observed(number, observed_ns, observed_ns + MAX_DISPLAY_AGE_NS, width, height, rgba):
                    raise RuntimeError(self._end_reason() or "observed_frame_client_not_running")
                self.submitted += 1
                if self.first_frame_id is None:
                    self.first_frame_id = number
                self.last_frame_id, last = number, (number, observed_ns)
                due += 1 / UPDATE_HZ
        # The last update's own period, so it is written and answered before the end.
        while (remaining := due - time.monotonic()) > 0:
            if stop.wait(remaining):
                return

    def run(self, stop=None):
        """Run once; returns ``report()``. Real output is refused before the bridge is launched.

        Two refusals are raised, not reported, because no run happened:
        a scope for another step than the driver's (``STEP_REFUSAL``, before
        the record is read) and the output gate's (``client.check_start``).
        Both withdraw the client's scope first, so nothing can start under it
        later. ``camera_hud.run_synthetic_rows`` turns either into a refused
        report; a direct caller gets the name in the ``ValueError``.
        """
        if self._ran:
            raise ValueError("synthetic_rows_already_run")
        self._ran = True
        # The driver states its step: a scope that asks for another is refused here, before the record is read,
        # anything is permitted or the bridge is launched, whatever step the caller chose.
        run_scope = getattr(self.client, "scope", None)
        if run_scope is not None and getattr(run_scope, "step", None) != self.STEP:
            self.client.withdraw()
            raise ValueError(STEP_REFUSAL)
        try:
            self.client.check_start()
        except ValueError:
            self.client.withdraw()  # A refused run gives its scope back: nothing can start under it later.
            raise
        stop = threading.Event() if stop is None else stop
        try:
            self._drive(stop)
            self.status, self.reason = ("stopped", "stop_requested") if stop.is_set() else ("completed", "schedule")
        except Exception as error:
            self.failure = error
            # Whether the client had already failed or ended: the failure is then its consequence, not the driver's.
            self._client_down_at_failure = bool(self.client.error) or self.client.done.is_set()
            self.status = "error"
            self.reason = self._end_reason() or _identifier(str(error), "synthetic_rows_failed")
        finally:
            self.ended_ns = time.monotonic_ns()
            self.client.withdraw()  # A run that failed before the bridge started gives its scope back.
            self._bridge_report = self.client.close()  # Every line the bridge wrote has been read when this returns.
        # The stop's signal reached the bridge too: it retired by itself, whether this side's write then failed or
        # the bridge was still starting (no ready acknowledged or no frame sent, and the client saw it end without
        # an error). Never when the driving itself failed: that failure wins, and the stop is still reported.
        client = self.client
        driver_failed = (self.failure is not None and client.acknowledged
                         and not getattr(self, "_client_down_at_failure", False))
        still_starting = not client.acknowledged or client.frames_sent == 0
        self.stop_requested = stop.is_set()
        self.bridge_left_on_stop = (stop.is_set() and not driver_failed
                                    and bridge_retired_itself(self._bridge_report, client)
                                    and (bool(client.error) or (client.done.is_set() and still_starting)))
        if self.bridge_left_on_stop:  # The stop's own signal reached the bridge first: stopped, and it cleaned up.
            self.failure, self.status, self.reason = None, "stopped", "stop_requested"
        elif self.status != "error" and client.error:
            self.status, self.reason = "error", self._end_reason() or _identifier(client.error, "overlay_bridge_failed")
        return self.report()

    def _stops(self, validation_only):
        """Each stop paired with the bridge's ``frame_expired`` line for the frame that was up when it began.

        Two measured values per stop, both from the frame's deadline, and a
        verdict for each: when the runtime's hide was called (in validation,
        where there is no runtime, when the bridge noticed the expiry)
        against ``hide_called_within_ms``, and when the hide returned against
        ``hide_returned_allowance_ms`` (not measurable in validation). A stop
        is ``within_bound`` when every verdict it has is true and, in real
        output, the hide succeeded and the withdrawal settled: the runtime
        reported the tile not visible (its API reading or its hidden event,
        whichever came first) within the allowance after the deadline. The
        runtime's answer in the instant the hide returned is reported too
        (``api_visible_after_hide``) but not judged: on the Frame the hide
        takes effect asynchronously (``visibility_reading`` says which reading
        the verdict used). The same times from the observation are reported
        beside them, with the verdict of the acceptance row as it is written.
        """
        expired = {event.get("frame_id"): event for event in self.client.expiry_events}
        events, count_expired, all_within = [], 0, True
        for index, record in enumerate(self.stop_records, 1):
            event, observed = expired.get(record["last_frame_id"]), record["last_observed_ns"]
            deadline = None if event is None else event.get("deadline_ns")

            def after(name, origin, event=event):
                value = None if event is None else event.get(name)
                return None if type(value) is not int or type(origin) is not int else round((value - origin) / 1e6, 3)
            called = after("observed_ns" if validation_only else "hide_called_ns", deadline)
            returned = None if validation_only else after("hide_returned_ns", deadline)
            called_ok = None if called is None else called <= self.hide_called_within_ms
            returned_ok = None if returned is None else returned <= self.hide_returned_allowance_ms
            # The settled reading: the first of the API reading going false and the hidden event, after the deadline.
            settled_at = None
            if event is not None and event.get("withdrawal_settled") is True:
                times = [event.get(name) for name in ("api_hidden_ns", "hidden_event_ns")
                         if type(event.get(name)) is int]
                settled_at = min(times) if times else None
            settled = None if validation_only else (None if settled_at is None else
                                                    after("settled_at_ns", deadline,
                                                          event=dict(event, settled_at_ns=settled_at)))
            settled_ok = None if settled is None else settled <= self.hide_returned_allowance_ms
            within = (event is not None and called_ok is True and
                      (validation_only or (returned_ok is True and event.get("hide_ok") is True
                                           and settled_ok is True)))
            written = after("observed_ns" if validation_only else "hide_returned_ns", observed)
            count_expired += event is not None
            all_within = all_within and within
            events.append({
                "index": index, "last_frame_id": record["last_frame_id"], "last_observed_ns": observed,
                "stop_began_ns": record["began_ns"], "stop_ended_ns": record.get("ended_ns"),
                "expired": event is not None,
                "deadline_after_observation_ms": after("deadline_ns", observed),
                "noticed_after_deadline_ms": after("observed_ns", deadline),
                "hide_called_after_deadline_ms": after("hide_called_ns", deadline),
                "hide_returned_after_deadline_ms": after("hide_returned_ns", deadline),
                "hide_called_within_poll": called_ok, "hide_returned_within_allowance": returned_ok,
                "noticed_after_observation_ms": after("observed_ns", observed),
                "hide_called_after_observation_ms": after("hide_called_ns", observed),
                "hide_returned_after_observation_ms": after("hide_returned_ns", observed),
                "within_bound_as_written": None if written is None else written <= EXPIRY_BOUND_MS,
                "hide_ok": None if event is None else event.get("hide_ok"),
                "api_visible_after_hide": None if event is None else event.get("api_visible_after_hide"),
                "visibility_reading": None if validation_only else "settled",
                "withdrawal_settled": None if event is None else event.get("withdrawal_settled"),
                "settled_by": None if event is None else event.get("settled_by"),
                "api_hidden_after_hide_ms": None if event is None else event.get("api_hidden_after_hide_ms"),
                "hidden_event_after_hide_ms": None if event is None else event.get("hidden_event_after_hide_ms"),
                "settled_after_deadline_ms": settled, "settled_within_allowance": settled_ok,
                # Row G9's allowance counts from the deadline; the bridge's own settle bound from the hide's return.
                "settled_allowance_from": None if validation_only else "deadline",
                "texture_cleared": None if event is None else event.get("texture_cleared"),
                "within_bound": within})
        return {"requested": self.stops, "reached": len(events), "expired": count_expired,
                "within_bound": bool(events) and all_within if self.stops else True,
                "bound_source": BOUND_SOURCE, "hide_called_within_ms": self.hide_called_within_ms,
                "hide_returned_allowance_ms": self.hide_returned_allowance_ms,
                "as_written_bound_ms": EXPIRY_BOUND_MS, "bridge_poll_ms": POLL_MS,
                "basis": "bridge_noticed_expiry" if validation_only else "runtime_hide_called_and_returned",
                "hide_times_reported": not validation_only,
                "keepalives_sent": self.client.keepalives, "events": events}

    def report(self):
        """The run's report: counts and timings, checked against ``check_report`` with this module's blocks."""
        client, bridge, withheld = self.client, self._bridge_report, [0]
        native = (bridge or {}).get("native_report") or {}
        bridge_counts = {name: native.get(name) for name in BRIDGE_COUNTS}
        bridge_block = None
        if bridge is not None:
            bridge_block = {name: bridge.get(name) for name in (
                *CLOSE_REPORT_FIELDS, "started", "mode", "frames_submitted", "frames_replaced", "frames_withdrawn",
                "frames_expired_before_send", "frames_retransmitted", "take_downs", "shows", "keepalives",
                "visibility_requests", "settings_sent", "frames_presented", "frames_refused")}
            bridge_block["error"] = None if bridge.get("error") is None else _identifier(client.error, "overlay_bridge_failed")
            bridge_block["lines"] = report_value(dict(client.line_counts), withheld)
            bridge_block["final_report"] = report_value({**native, "bridge_error": native.get("error")}, withheld)
            bridge_block["visibility_latency"] = (report_value(client.visibility_latency(), withheld)
                                                  if hasattr(client, "visibility_latency") else None)
        bridge_ok = bridge is not None and (bridge_cleanup_ok(bridge, client) or self.bridge_left_on_stop)
        stops = self._stops(client.validation_only)
        stops["events"] = report_value(stops["events"], withheld)
        sent = client.frames_sent
        complete = (self.status == "completed" and bridge_ok and self.submitted == self.requested == client.presented_count
                    and client.frames_replaced == 0 and client.refused_count == 0 and stops["reached"] == self.stops
                    and stops["within_bound"])
        report = {
            "report_kind": self.KIND, "schema_version": 1, "status": self.status, "reason": self.reason,
            "error_type": _identifier(type(self.failure).__name__, None) if self.failure is not None else None,
            **gates.claims(), "validation_only": client.validation_only, "bridge_mode": client.bridge_mode(),
            "images_saved": False, "pixels_in_report": False, "physical_display_observed": False,
            "camera_opened": False, "camera_derived": False, "complete": complete,
            "config": {"hud_config_id": self.config.layout_id, "hud_config_sha256": config_digest(self.config),
                       "tile_px": [self.config.width_px, self.config.height_px], "update_hz": UPDATE_HZ,
                       "seconds": self.seconds, "stops": self.stops, "stop_seconds": self.stop_seconds,
                       "max_display_age_ms": MAX_DISPLAY_AGE_MS, "keepalive_seconds": client.keepalive_seconds,
                       "row": self.PICTURE},
            "updates": {"requested": self.requested, "submitted": self.submitted, "sent": sent,
                        "replaced": client.frames_replaced, "expired_before_send": client.frames_expired_before_send,
                        "acknowledged_presented": client.presented_count, "acknowledged_refused": client.refused_count,
                        "refused_reasons": dict(client.refused_reasons),
                        "unacknowledged": max(0, sent - client.presented_count - client.refused_count),
                        "bridge_received": bridge_counts["observed_frames_received"],
                        "bridge_accepted": bridge_counts["frames_received"],
                        "first_frame_id": self.first_frame_id, "last_frame_id": self.last_frame_id},
            "stops": stops,
            "frame_expired": {"count": client.expiry_event_count,
                              "recorded": min(len(client.expiry_events), MAX_REPORTED_EXPIRIES),
                              "dropped": client.expiry_event_count - min(len(client.expiry_events), MAX_REPORTED_EXPIRIES),
                              "events": report_value([dict(event) for event in
                                                      client.expiry_events[:MAX_REPORTED_EXPIRIES]], withheld)},
            "end": {"run_start_ns": self.run_start_ns, "ended_ns": self.ended_ns, "timebase": HOST_CLOCK,
                    "elapsed_ms": None if self.run_start_ns is None or self.ended_ns is None else
                    round((self.ended_ns - self.run_start_ns) / 1e6, 3),
                    "bridge_left_on_stop": self.bridge_left_on_stop,
                    "stop_requested": getattr(self, "stop_requested", False)},
            "bridge": bridge_block,
            "cleanup": {"bridge_ok": bridge_ok, "ok": bridge_ok},
        }
        report.update(self._blocks(withheld))
        report["fields_withheld"] = withheld[0]
        return check_report(report, self.BLOCKS)
