"""What the acceptance sitting's card asks the Frame manager to read from each saved file, by named field.

Standard library only. Run it isolated, outside the checkout's import path:

    .venv-replay/bin/python -I PATH/TO/extract_sitting.py FILE [FILE ...]

FILE is any of: a camera_hud report (synthetic boxes L-D3, picture L-D2, targets B4, camera stage L-D4 and L-D5),
a camera run's report (camera_recognition: the camera half of L-D2 and B4), a staged one-run scope record, or the
alignment solver's saved output. Give a step's files together (L-D2 and B4: the display report and the camera
report; after B4 also the solver's output and the staged L-D4 or L-D5 record) and the cross-file checks at the end
are made.

It prints only counts, names (kinds, statuses, reasons, answers, labels, flags), timings, file sizes and SHA-256
digests. A text value is printed only if it is a single word of letters, digits and ``_.:+-`` (so never a path or
a sentence); anything else prints as ``<text withheld>``. Box coordinates, the region, the alignment's numbers and
every free-text field are never printed in this mode. A field the file does not have prints ``<absent>``; a field
that is there and empty prints ``null``. A comparison whose inputs were not given prints ``not checked`` with the
reason, never ``false``; a value missing on either side prints ``not checked`` naming the file that holds none. Given
two or more files, the last section starts with ``all N files given were read`` (false, naming each unreadable file
by its number, if any could not be read); a staged record with an alignment and no readable solver output gives three
``not checked`` lines. The script judges nothing: it reads and prints.

Two small modes read the B4 hand-over from the alignment solver's saved output (L-D4 and L-D5 stage from it):

    extract_sitting.py --given alignment SOLVE   prints given.alignment, exactly as saved
    extract_sitting.py --given region SOLVE      prints given.region, exactly as saved
    extract_sitting.py --same-region SOLVE REGION
                                                 prints one line: whether REGION equals given.region as numbers and
                                                 whether given.rotation is 90; exit 0 only if both hold

``--given`` prints nothing at all and exits 1 unless the solve's ``status`` is ``solved`` and its
``for_scope_record`` is true (exit 2 for an unreadable file or a wrong call). It writes nothing.
"""
import hashlib
import json
import os
import re
import sys

ABSENT = "<absent>"
WITHHELD = "<text withheld>"
WORD = re.compile(r"^[A-Za-z0-9_.:+\-]{0,80}$")


def get(data, path):
    """The value at a dotted path (list indexes as numbers), or ABSENT."""
    for part in path.split("."):
        if isinstance(data, dict) and part in data:
            data = data[part]
        elif isinstance(data, list) and part.isdigit() and int(part) < len(data):
            data = data[int(part)]
        else:
            return ABSENT
    return data


def text(value):
    """A value as printed: scalars as JSON, a list of numbers or words joined by commas, nothing else."""
    if value is ABSENT:
        return ABSENT
    if value is None or isinstance(value, bool):
        return json.dumps(value)
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return value if WORD.match(value) else WITHHELD
    if isinstance(value, list):
        if not value:
            return "[]"
        if all(isinstance(item, (int, float)) and not isinstance(item, bool) for item in value):
            return ",".join(repr(item) for item in value)
        if all(isinstance(item, str) and WORD.match(item) for item in value):
            return ",".join(value)
        return f"<{len(value)} items>"
    if isinstance(value, dict):
        return f"<{len(value)} fields>"
    return WITHHELD


def show(data, *paths, note=None):
    for path in paths:
        print(f"  {path} = {text(get(data, path))}")
    if note:
        print(f"    ({note})")


def line(name, value, note=None):
    print(f"  {name} = {text(value)}" + (f"    ({note})" if note else ""))


def ms_between(later_ns, earlier_ns):
    if type(later_ns) is int and type(earlier_ns) is int:
        return round((later_ns - earlier_ns) / 1e6, 3)
    return ABSENT


def heading(title):
    print(f" -- {title}")


# ---------------------------------------------------------------- the rule between steps (every camera_hud report)

def stop_rule(report):
    heading("A. the rule between steps (read before staging the next step)")
    show(report, "status", "reason", "error_type", "command.exit_code", "command.refusal", "command.remedy")
    if "complete" in report:
        show(report, "complete")
    record = report.get("scope_record")
    if record is None:
        line("scope_record", None, "the record was not consulted: it is unspent")
    else:
        show(report, "scope_record.status", "scope_record.consumed", "scope_record.refusal", "scope_record.step")
        if get(report, "command.refusal") == "scope_run_id_used" or get(report, "scope_record.refusal") == \
                "scope_run_id_used":
            print("    (scope_run_id_used: the record was already spent before this run; consumed false here does "
                  "not mean unspent)")
    show(report, "window.flow", "window.starting_state", "window.ended_by", "window.start_hold.released",
         "window.start_hold.timed_out", "window.panel_gone")
    show(report, "window.watch.seconds", "window.watch.state", "window.watch.answer", "window.watch.confirmed",
         "window.watch.started_after", "window.watch.seconds_counted")
    if get(report, "window.watch.state") == "run_not_started":
        print("    (run_not_started: the window found that nothing could have been shown; this attempt did not "
              "start)")
    answers = get(report, "window.final_answers")
    if isinstance(answers, dict):
        for name in answers:
            line(f"window.final_answers.{name}", answers[name])
        other = [f"{name}:{value}" for name, value in answers.items()
                 if value != "yes" and not name.startswith("box_on_bottle")]
        line("derived final_answers_other_than_yes", other if other else "none",
             "the questions only; the place answers box_on_bottle_* are listed above")
    else:
        line("window.final_answers", answers)


def scope_identity(report):
    heading("E. commit and manifest of this run (criterion SV7)")
    show(report, "scope_record.revision", "scope_record.manifest_sha256", "scope_record.run_id",
         "scope_record.approval")


# ---------------------------------------------------------------- cleanup and the paced retirement

def cleanup(report):
    heading("C. cleanup and the paced retirement (criterion SV7)")
    block = report.get("cleanup")
    if isinstance(block, dict):
        for name in block:
            line(f"cleanup.{name}", block[name])
    else:
        line("cleanup", block if block is not None else None)
    show(report, "bridge.started", "bridge.cleanup_confirmed", "bridge.forced_termination", "bridge.worker_exit_code",
         "bridge.error", "bridge.final_report.exit_code", "bridge.final_report.cleanup_ok",
         "bridge.final_report.cleanup_failure_reason", "bridge.final_report.overlay_retirement_attempted",
         "bridge.final_report.retirement_hide_confirmed", "bridge.final_report.hide_returned_ok",
         "bridge.final_report.clear_texture_returned_ok", "bridge.final_report.destroy_returned_ok",
         "bridge.final_report.runtime_shutdown_returned",
         "bridge.final_report.retirement_times.hide_confirmed_after_ms",
         "bridge.final_report.retirement_times.settle_after_hide_ms",
         "bridge.final_report.retirement_times.settle_after_clear_ms",
         "bridge.final_report.retirement_times.settle_after_destroy_ms",
         "bridge.final_report.retirement_times.settle_targets_ms")


# ---------------------------------------------------------------- the steps' own conditions

def updates(report):
    show(report, "updates.requested", "updates.acknowledged_presented", "updates.acknowledged_refused",
         "updates.unacknowledged", "updates.replaced", "updates.expired_before_send")


def stops(report, timings_only=False):
    show(report, "stops.requested", "stops.reached", "stops.expired", "stops.within_bound", "stops.keepalives_sent",
         "frame_expired.count")
    events = get(report, "stops.events")
    if not isinstance(events, list):
        line("stops.events", events)
        return
    for index, _ in enumerate(events):
        show(report, *(f"stops.events.{index}.{name}" for name in (
            "expired", "hide_called_within_poll", "hide_returned_within_allowance", "hide_ok",
            "settled_within_allowance", "api_visible_after_hide", "withdrawal_settled", "settled_by", "texture_cleared",
            "within_bound")))


def speed_stops(report):
    heading("D. speed (criterion SV9): from each pause's deadline to the hide's return")
    events = get(report, "stops.events")
    if not isinstance(events, list) or not events:
        line("stops.events", events if events is not ABSENT else ABSENT)
        return
    for index, _ in enumerate(events):
        show(report, f"stops.events.{index}.hide_called_after_deadline_ms",
             f"stops.events.{index}.hide_returned_after_deadline_ms")
    print("    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's "
          "observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)")


def start_to_first_presented(report, what):
    started, first = get(report, "window.started_ns"), get(report, "window.first_presented_ns")
    line("derived start_to_first_presented_ms", ms_between(first, started),
         f"from the window's Start click to the window reading the first {what}")


def boxes_l_d3(report):
    heading("B. step L-D3 (rows L-D3 and G9)")
    updates(report)
    show(report, "config.tile_px", "end.elapsed_ms")
    stops(report)
    speed_stops(report)
    start_to_first_presented(report, "frame the bridge presented")


def stop_end(report):
    """The end by the window's Stop (the Stop run, or any synthetic boxes run the window's Stop ended; never a
    signal's end, which also sets end.stop_requested): where the end fell against the pauses, the centre box's last
    count, and the bridge's take-down and retirement after it. Host monotonic clock throughout. Printed, not judged."""
    heading("B5. the end by the window's Stop (read at the Stop run; at any other step only sent)")
    show(report, "window.ended_by", "end.stop_requested", "end.bridge_left_on_stop", "end.elapsed_ms",
         "updates.acknowledged_presented", "updates.last_frame_id")
    print("    (updates.last_frame_id: the last update sent; from the first update after the first pause on, the "
          "centre box showed it as its count, count NNNN)")
    first, ended = get(report, "window.first_presented_ns"), get(report, "end.ended_ns")
    line("derived end_after_first_presented_ms", ms_between(ended, first),
         "end.ended_ns is when the run's driver ended on the stop; the press itself is not recorded")
    events = get(report, "stops.events")
    where = ABSENT
    if type(ended) is int and isinstance(events, list):
        where = "before_the_first_pause"
        if get(report, "updates.acknowledged_presented") in (0, None):
            where = "nothing_presented"
        for event in events:
            if not isinstance(event, dict):
                continue
            began, seen = event.get("stop_began_ns"), event.get("last_observed_ns")
            finished = event.get("stop_ended_ns")
            if not (type(began) is int and type(seen) is int and (finished is None or type(finished) is int)):
                where = ABSENT
                break
            index = event.get("index")
            if ended < began:
                break
            if ended <= seen + 1_000_000_000:
                where = f"in_pause_{index}_before_its_hide"
            elif finished is None or ended <= finished:  # stop_ended_ns is null for a pause the end cut short
                where = f"in_pause_{index}_blank"
            else:
                where = f"after_pause_{index}"
    line("derived end_against_the_pauses", where,
         "after_pause_N: boxes with the count shown; in_pause_N_blank: the panel already hidden by the pause")
    show(report, "bridge.take_downs", "bridge.lines.hide_requested", "bridge.lines.overlay_hidden",
         "bridge.lines.frame_expired", "bridge.final_report.retirement_times.already_not_visible")
    times = get(report, "bridge.final_report.retirement_times")
    if isinstance(times, dict):
        for name in ("hide_called_ns", "hide_returned_ns", "clear_returned_ns", "destroy_returned_ns",
                     "shutdown_returned_ns"):
            line(f"derived end_to_retirement.{name[:-3]}_ms", ms_between(times.get(name), ended))
    else:
        line("bridge.final_report.retirement_times", times)


def paired_camera(report):
    show(report, "window.paired.camera_script", "window.paired.camera_report.saved",
         "window.paired.camera_report.status", "window.paired.camera_report.reason",
         "window.paired.camera_report.cleanup_ok", "window.paired.camera_report.helper_launched",
         "window.paired.camera_report.bytes", "window.paired.camera_report.sha256", "window.paired.ended_pair",
         "camera_opened")
    line("derived camera_start_to_reader_ready_ms",
         ms_between(get(report, "window.paired.camera_ready_ns"), get(report, "window.paired.camera_started_ns")))


def picture_l_d2(report):
    heading("B. step L-D2 (rows L-D2 and G8), the display report")
    updates(report)
    show(report, "picture.seed_id", "picture.sha256", "picture.presented")
    line("derived picture_presented_span_ms",
         ms_between(get(report, "picture.last_presented_ns"), get(report, "picture.first_presented_ns")))
    paired_camera(report)
    show(report, *(f"window.paired.canary.{name}" for name in (
        "label", "frames", "frames_panel_only", "label_frames_panel_only", "frames_print", "label_frames_print",
        "frames_outside_picture", "no_label_while_panel_only", "print_detected")))
    start_to_first_presented(report, "frame the bridge presented (the picture)")


def targets_b4(report):
    heading("B. step B4 (its six pass conditions), the display report")
    print("    (1) complete, stops.within_bound, cleanup.bridge_ok")
    show(report, "complete", "stops.within_bound", "cleanup.bridge_ok")
    updates(report)
    stops(report)
    print("    (2) is read from the camera report (give it in the same call)")
    print("    (3) window.final_answers.held_in_each_box; (4) window.watch.state and .answer (section A)")
    print("    (5) the alignment as the window's solve read it; the staging values come from the solver's output")
    show(report, "window.paired.alignment.status", "window.paired.alignment.for_scope_record",
         "window.paired.alignment.refusals", "window.paired.alignment.caution", "window.paired.alignment.staging",
         "window.paired.alignment.rotation")
    paired_camera(report)
    speed_stops(report)
    start_to_first_presented(report, "frame the bridge presented (the first target)")


def label_intervals(report):
    """Rows L-D4 and G10's 'box gone when the bottle leaves view', read as the corrected camera HUD guide reads it:
    the target label's display intervals against the recorded out_of_view and in_view marks, all on the host
    monotonic clock. Printed, not judged."""
    target = get(report, "labels.target_label")
    run_start = get(report, "labels.run_start_ns")
    rows = get(report, "labels.rows")
    show(report, "labels.basis", "labels.target_label", "labels.spells_dropped", "labels.target_spells_dropped",
         "frame_expired.count", "frame_expired.recorded", "frames.written_past_deadline")
    print("    (frame_expired is also written up to about a second after a take-down, for a tile already down, "
          "during an upload when the shown tile's or the new frame's deadline passes before it returns, and when "
          "frames stop; its count neither shows nor rules out that the box went at a turn: sent, not judged)")
    if not isinstance(rows, list):
        line("labels.rows", rows)
        return
    for row in rows:
        if isinstance(row, dict):
            print(f"  labels.rows[{text(row.get('label'))}]: spells = {text(row.get('spells', ABSENT))}, "
                  f"display_seconds = {text(row.get('display_seconds', ABSENT))}, "
                  f"longest_gap_seconds = {text(row.get('longest_gap_seconds', ABSENT))}")
    row = next((r for r in rows if isinstance(r, dict) and r.get("label") == target), None)
    marks = get(report, "marks.recorded")
    if type(run_start) is not int or not isinstance(marks, list):
        line("derived turn_away_lines", ABSENT, "labels.run_start_ns or marks.recorded is missing")
        return
    spans = [(i.get("start_ms"), i.get("end_ms")) for i in (row or {}).get("intervals") or [] if isinstance(i, dict)]
    spans = [(s, e) for s, e in spans if isinstance(s, (int, float)) and isinstance(e, (int, float))]
    timeline = []
    for mark in marks:
        if isinstance(mark, dict) and type(mark.get("monotonic_ns")) is int:
            timeline.append((round((mark["monotonic_ns"] - run_start) / 1e6, 3), mark.get("label"),
                             mark.get("source", ABSENT)))
    print("  marks.recorded, ms from labels.run_start_ns: "
          + ", ".join(f"{text(label)} {at}" for at, label, _ in timeline))
    print(f"    (target {text(target)}: {len(spans)} display intervals; a mark whose source is cue is the time the "
          "screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)")
    for position, (at, label, source) in enumerate(timeline):
        if label != "out_of_view":
            continue
        back = next((t for t, name, _ in timeline[position + 1:] if name == "in_view"), None)
        running = next(((s, e) for s, e in spans if s <= at <= e), None)
        ended = (f"the interval running at the mark ends at {running[1]} ms, {round(running[1] - at, 3)} ms after "
                 "the mark") if running else "no interval of the target running at the mark"
        if back is None:
            later = "no later in_view mark: not counted"
        else:
            later = (f"intervals overlapping {round(at + 2000, 3)} ms to the next in_view mark at {back} ms: "
                     f"{sum(1 for s, e in spans if s < back and e > at + 2000)}")
        print(f"  derived {text(target)} out_of_view at {at} ms (source {text(source)}): {ended}; {later}")


def first_box(report):
    """The window's Start to the first presented box: window.started_ns to the earliest display interval's start
    (labels.run_start_ns plus its start_ms); both on the host monotonic clock."""
    started, run_start, rows = get(report, "window.started_ns"), get(report, "labels.run_start_ns"), \
        get(report, "labels.rows")
    starts, target_starts = [], []
    if isinstance(rows, list):
        for row in rows:
            for interval in (row.get("intervals") or []) if isinstance(row, dict) else []:
                if isinstance(interval, dict) and isinstance(interval.get("start_ms"), (int, float)):
                    starts.append(interval["start_ms"])
                    if row.get("label") == get(report, "labels.target_label"):
                        target_starts.append(interval["start_ms"])
    for name, found in (("any_label", starts), ("target_label", target_starts)):
        if type(started) is int and type(run_start) is int and found:
            line(f"derived start_to_first_presented_box_ms.{name}",
                 round((run_start + min(found) * 1e6 - started) / 1e6, 3))
        else:
            line(f"derived start_to_first_presented_box_ms.{name}", ABSENT)
    print("    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns "
          "to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)")


def stage(report):
    step = get(report, "scope_record.step")
    heading(f"B. step {text(step)} (rows L-D4 / L-D5 and G10)")
    show(report, "target.label", "target.found", "target.named_fraction", "target.longest_gap_seconds",
         "target.window_start_seconds", "target.window_seconds", "target.void")
    places = get(report, "window.places")
    if isinstance(places, list):
        for place in places:
            if isinstance(place, dict):
                print(f"  window.places[{text(place.get('index'))}] {text(place.get('label'))}: asks = "
                      f"{text(place.get('asks', ABSENT))}, answer = {text(place.get('answer', ABSENT))}")
    label_intervals(report)
    heading("B2. the removal and the presence watch")
    show(report, "presence_watch.armed", "presence_watch.refusal", "presence_watch.ended_run",
         "presence_watch.run_end_reason", "presence_watch.ending_signal", "presence_watch.hide_written_after_signal_ms",
         "presence_watch.bridge_hide_after_signal_ms", "presence_watch.frames_received_after_signal",
         "presence_watch.lost", "presence_watch.lost_ended_run", "presence_watch.exit_code",
         "presence_watch.forced_kill", "presence_watch.cleanup_ok", "end.tile_already_down",
         "end.bridge_hide_after_end_ms")
    heading("B3. the reports of helper, supervisor, worker, watcher and bridge (row G10's clean shutdown; sent, "
            "not judged)")
    show(report, "status", "reason", "source.status", "source.reason", "source.end_reason", "source.presence_ended",
         "source.helper_exit_code", "source.helper_exit_ok", "source.cleanup_ok", "source.frames_after_stop",
         "source.export.status", "source.export.reason", "source.export.helper_exit_code",
         "source.export.cleanup_ok", "source.export.supervision.status", "source.export.supervision.exit_code",
         "source.export.supervision.cleanup_ok", "source.export.supervision.worker_exit_code",
         "source.export.supervision.worker_reaped", "source.export.supervision.worker_tree_reaped",
         "source.export.supervision.worker_forced_termination", "source.export.stream.end.reason",
         "pipeline.cancelled", "pipeline.sink_clear_ok", "pipeline.sink_close_ok", "pipeline.capture_thread_alive",
         "presence_watch.exit_code", "presence_watch.cleanup_ok", "bridge.worker_exit_code",
         "bridge.final_report.exit_code", "bridge.final_report.event")
    heading("D. speed (criterion SV9)")
    show(report, "timings.capture_to_display_age_ms.p50", "timings.capture_to_display_age_ms.p95",
         "timings.capture_to_display_age_ms.max", "timings.capture_to_display_age_ms.count",
         note="capture to display: camera frame observed to the bridge's present call returning; not the headset's "
              "display")
    show(report, "timings.inference_ms.p95", note="inference: the detector's call per processed frame")
    show(report, "timings.processing_ms.p95", note="processing: one frame's whole processing")
    show(report, "timings.input_age_ms.max", "timings.input_age_ms.count", "pipeline.stale_inputs_skipped",
         note="input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older "
              "are skipped and counted in stale_inputs_skipped")
    first_box(report)
    start_to_first_presented(report, "camera frame the stage took, whatever it held (not a box)")
    show(report, "window.start_up.basis", "window.start_up.bridge_ready_ms", "window.start_up.first_frame_ms",
         note="from the bridge's launch")


# ---------------------------------------------------------------- the camera half's own report

def camera_half(report):
    heading("A. the camera run beside the display (L-D2's or B4's camera report)")
    show(report, "status", "reason", "exit_code", "cleanup_ok", "frames_received", "frames_processed",
         "stale_inputs_skipped", "pending_frames_replaced", "helper_end.reason", "capture.helper_exit_code",
         "core_limit_zero", "not_dumpable", "target_label", "labels_seen")
    heading("B. B4 condition 2 reads: status recognized, cleanup_ok true, presence_watch armed true, refusal null, "
            "cleanup_ok true, lost null, and no state_known false")
    show(report, "presence_watch.armed", "presence_watch.refusal", "presence_watch.cleanup_ok", "presence_watch.lost",
         "presence_watch.lost_ended_run", "presence_watch.state_known", "presence_watch.ended_run",
         "presence_watch.exit_code", "presence_watch.forced_kill")
    show(report, "guide.script", "guide.ended_by", "guide.out_of_time", "guide.watch",
         "guide.observations.passthrough_after", "guide.observations.watch_seconds_elapsed",
         "guide.observations.watch_completed", "guide.watch_seconds_required")
    steps = get(report, "guide.steps_not_reached")
    line("guide.steps_not_reached (count)", len(steps) if isinstance(steps, list) else steps)
    heading("D. speed (criterion SV9): the camera run's inference and processing")
    show(report, "inference_ms.p50", "inference_ms.p95", "inference_ms.max", "inference_p95_budget_ms",
         "inference_p95_within_budget", "processing_ms.p95", "processing_ms.max", "input_age_ms.max")


# ---------------------------------------------------------------- the solver's output and staged records

def solution(report):
    heading("the alignment solver's output (B4 condition 5)")
    show(report, "status", "refusals", "for_scope_record", "not_for_scope_record", "caution", "rotation",
         "inputs.display.sha256", "inputs.display.bytes", "inputs.recognition.sha256", "inputs.recognition.bytes")
    show(report, "given.rotation", "command.exit_code")
    line("given.alignment present", get(report, "given.alignment") not in (ABSENT, None),
         "its numbers are read with --given, not printed here")
    line("given.region present", get(report, "given.region") not in (ABSENT, None))


def record(report):
    heading("a staged one-run scope record")
    show(report, "step", "source", "max_seconds", "presence_watch", "rotation", "hud_config_id",
         "revision", "manifest_sha256", "run_id", "approval", "created_utc", "deadline_utc")
    line("region present", report.get("region") is not None)
    line("alignment present", report.get("alignment") is not None)


# ---------------------------------------------------------------- cross-file checks

def numbers(value):
    if isinstance(value, str):
        try:
            return [round(float(part), 6) for part in value.split(",")]
        except ValueError:
            return None
    if isinstance(value, list):
        return [round(float(part), 6) for part in value] if all(isinstance(p, (int, float)) for p in value) else None
    if isinstance(value, dict) and {"x0", "y0", "x1", "y1"} <= set(value):
        return [round(float(value[k]), 6) for k in ("x0", "y0", "x1", "y1")]
    if isinstance(value, dict) and {"scale_x", "scale_y", "offset_x", "offset_y"} <= set(value):
        return [round(float(value[k]), 6) for k in ("scale_x", "scale_y", "offset_x", "offset_y")] + \
            [round(float(value.get("turn", 0)), 6)]
    return None


def compared(name, value, reason=None, note=None):
    """A comparison's line: true or false when its inputs were given, else 'not checked' with the reason."""
    if reason is not None:
        print(f"  {name} = not checked    ({reason})")
    else:
        line(name, bool(value), note)


def cross(files, given_count, unreadable):
    print("== across the files given")
    compared(f"all {given_count} files given were read", not unreadable,
             note=None if not unreadable else "unreadable: " + ", ".join(f"file {n}" for n in unreadable))
    digests = {digest for _, _, digest, _ in files}
    kinds = {data.get("report_kind") for _, data, _, _ in files}
    for name, data, _, _ in files:
        if data.get("report_kind") not in ("camera_hud_synthetic_picture", "camera_hud_synthetic_targets"):
            continue
        paired = get(data, "window.paired.camera_report.sha256")
        label = f"camera report named by {name} is among the files given"
        if not isinstance(paired, str) or paired == ABSENT:
            compared(label, None, f"{name} names no camera report digest")
        elif "camera_recognition" not in kinds:
            compared(label, None, "no camera report was given in this call")
        else:
            compared(label, paired in digests, note="compared by SHA-256")
    solutions = [(n, d) for n, d, _, _ in files if d.get("report_kind") == "camera_hud_alignment_solution"]
    records = [(n, d) for n, d, _, _ in files if d.get("report_kind") == "one_run_scope_record"]
    for sname, sol in solutions:
        for role, kind in (("display", "camera_hud_synthetic_targets"), ("recognition", "camera_recognition")):
            want = get(sol, f"inputs.{role}.sha256")
            label = f"{sname} inputs.{role} is among the files given"
            if not isinstance(want, str) or want == ABSENT:
                compared(label, None, f"{sname} names no {role} digest")
            elif kind not in kinds:
                compared(label, None, f"no {'targets display report' if role == 'display' else 'camera report'} "
                                      "was given in this call")
            else:
                compared(label, want in digests, note="compared by SHA-256")
        given = get(sol, "given")
        for rname, rec in records:
            if rec.get("alignment") is None:
                continue  # a record without an alignment (L-D3, L-D2, B4) is not staged from a solve
            if not isinstance(given, dict):
                for what in ("alignment", "region", "rotation"):
                    compared(f"{rname} {what} equals {sname} given.{what}", None,
                             f"{sname} holds no given values (status {text(sol.get('status'))})")
                continue
            for what in ("alignment", "region", "rotation"):
                mine, theirs = rec.get(what), given.get(what)
                label = f"{rname} {what} equals {sname} given.{what}"
                if mine is None or theirs is None:
                    compared(label, None, f"{rname if mine is None else sname} holds no {what}")
                elif what == "rotation":
                    compared(label, mine == theirs)
                elif numbers(mine) is None or numbers(theirs) is None:
                    compared(label, None, f"{rname if numbers(mine) is None else sname} holds no {what} as numbers")
                else:
                    compared(label, numbers(mine) == numbers(theirs))
    if not solutions and ("camera_hud_synthetic_targets" in kinds
                          or any(rec.get("alignment") is not None for _, rec in records)):
        for role in ("display", "recognition"):
            compared(f"the solve's inputs.{role} is among the files given", None,
                     "no alignment solver output was given in this call")
    if not solutions:
        for rname, rec in records:
            if rec.get("alignment") is not None:
                for what in ("alignment", "region", "rotation"):
                    compared(f"{rname} {what} equals the solve's given.{what}", None,
                             "no alignment solver output was given in this call")
    named = []
    for name, data, _, _ in files:
        if data.get("report_kind") == "one_run_scope_record":
            pair = (data.get("revision"), data.get("manifest_sha256"))
        elif isinstance(data.get("scope_record"), dict):
            pair = (get(data, "scope_record.revision"), get(data, "scope_record.manifest_sha256"))
        else:
            continue
        if all(isinstance(value, str) and value != ABSENT for value in pair):
            named.append(pair)
    label = f"SV7 one commit and one manifest digest in all {len(named)} reports and records that name them"
    if len(named) < 2:
        compared(label, None, "fewer than two of the files given name a commit and a manifest digest")
    else:
        same = len(set(named)) == 1
        compared(label, same)
        if same:
            line("  commit", named[0][0])
            line("  manifest_sha256", named[0][1])
        else:
            line("  distinct commits", len({c for c, _ in named}))
            line("  distinct manifest digests", len({m for _, m in named}))


# ---------------------------------------------------------------- the B4 hand-over (--given, --same-region)

def load_solve(path):
    try:
        with open(path, "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) and data.get("report_kind") == "camera_hud_alignment_solution" else None


def solved(data):
    return data.get("status") == "solved" and data.get("for_scope_record") is True and isinstance(
        data.get("given"), dict)


def handover(args):
    if len(args) == 3 and args[0] == "--given" and args[1] in ("alignment", "region"):
        data = load_solve(args[2])
        if data is None:
            return 2
        value = data["given"].get(args[1]) if solved(data) else None
        if not isinstance(value, str) or not value:
            return 1
        print(value)
        return 0
    if len(args) == 3 and args[0] == "--same-region":
        data = load_solve(args[1])
        if data is None:
            return 2
        if not solved(data):
            print("REGION equals given.region = not checked    (the solve is not solved for a scope record)")
            return 1
        given = data["given"]
        same = numbers(args[2]) is not None and numbers(args[2]) == numbers(given.get("region"))
        turn = given.get("rotation") == 90
        print(f"REGION equals given.region = {json.dumps(same)}; given.rotation is 90 = {json.dumps(turn)}")
        return 0 if same and turn else 1
    return 2


# ---------------------------------------------------------------- main

def main(paths):
    if not paths:
        print(__doc__)
        return 2
    if paths[0] in ("--given", "--same-region"):
        return handover(paths)
    files, unreadable = [], []
    for number, path in enumerate(paths, 1):
        name = os.path.basename(path)
        print(f"== file {number}: {text(name)}")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
            data = json.loads(raw.decode("utf-8"))
        except (OSError, ValueError, UnicodeDecodeError) as error:
            print(f"  unreadable = {type(error).__name__}")
            unreadable.append(number)
            continue
        if not isinstance(data, dict):
            print("  unreadable = not_a_json_object")
            unreadable.append(number)
            continue
        digest = hashlib.sha256(raw).hexdigest()
        line("bytes", len(raw))
        line("sha256", digest)
        files.append((text(name), data, digest, len(raw)))
        kind = data.get("report_kind")
        line("report_kind", kind if kind is not None else ABSENT)
        if kind == "camera_recognition":
            camera_half(data)
        elif kind == "camera_hud_alignment_solution":
            solution(data)
        elif kind == "one_run_scope_record":
            record(data)
        elif isinstance(kind, str) and kind.startswith("camera_hud"):
            stop_rule(data)
            if kind == "camera_hud_synthetic_boxes":
                boxes_l_d3(data)
                if get(data, "reason") == "stop_button" or get(data, "window.ended_by") == "stop_button":
                    stop_end(data)
            elif kind == "camera_hud_synthetic_picture":
                picture_l_d2(data)
            elif kind == "camera_hud_synthetic_targets":
                targets_b4(data)
            elif kind == "camera_hud_stage":
                stage(data)
            cleanup(data)
            scope_identity(data)
        else:
            print("  (not a kind this script reads)")
    if len(paths) > 1:
        cross(files, len(paths), unreadable)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
