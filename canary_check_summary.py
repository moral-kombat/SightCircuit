"""What the preparation card's camera check at the canary's monitor asks the Frame manager to read from its report.

Standard library only. Run it isolated, outside the checkout's import path:

    .venv-replay/bin/python -I PATH/TO/canary_check_summary.py REGION SCHEMA REPORT

REGION is the region the card's window block named (four fractions, for example 0.07,0.33,0.93,0.97), SCHEMA the
report schema the card names for the build. REPORT is the report of one guided recognition run with the canary
script (``camera_guide --script canary --target-label horse``, rotation 90, report kind ``camera_recognition``).
The script reads that one file and prints; it writes nothing and judges nothing beyond the two lines the card names.

It prints counts, labels, flags, timings and the region and rotation the run was given. No pixel is read: the report
holds none. A text value is printed only if it is a single word of letters, digits and ``_.:+-``; anything else prints
as ``<text withheld>``, so no sentence from the report and nothing with a slash in it is printed. A field the file
does not have prints ``<absent>``. An error while reading is never shown as a traceback (which would name this file's
place): one line says the report is not as expected.

The frames are split at the ``in_view`` mark by each frame's acquire time (``observed_ns``): a frame acquired at or
after the mark's time is "from the mark on", every other frame is "before the mark". That is the report's own rule for
marks made by the window, and the canary's own (``display_guide``: ``observed >= print_ns``). A frame "has a horse"
when its target record says present (the detector found ``horse`` at or above the run's threshold in the region).

Exit code:
  0  the file is the named run's report, it has the in_view mark, and every count agrees with the report's own;
  3  the file is the named run's report, but it has no in_view mark (a run that never started, or one whose second
     step was not reached, has none), or a count disagrees with the report's own; the output is still to be sent;
  2  anything else: the file could not be read, is not the run the card names, or is not built as expected.
"""
import hashlib
import json
import re
import statistics
import sys

ABSENT = "<absent>"
WITHHELD = "<text withheld>"
WORD = re.compile(r"[A-Za-z0-9_.:+\-]{0,80}")
SCRIPT, TARGET, ROTATION, MARK = "canary", "horse", 90, "in_view"
NEEDED = 5  # The card's second line: at least this many horse frames from the mark on.
MS = 1_000_000


def get(data, path):
    """The value at a dotted path, or ABSENT."""
    for part in path.split("."):
        if isinstance(data, dict) and part in data:
            data = data[part]
        else:
            return ABSENT
    return data


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def text(value):
    """A value as printed: scalars as JSON, a list of numbers or words joined by commas, nothing else."""
    if value is ABSENT:
        return ABSENT
    if value is None or isinstance(value, (bool, int, float)):
        return json.dumps(value)
    if isinstance(value, str):
        return value if WORD.fullmatch(value) else WITHHELD
    if isinstance(value, list) and all(isinstance(item, (int, float, str)) and not isinstance(item, bool)
                                       for item in value):
        return ",".join(text(item) for item in value) if value else "none"
    return WITHHELD


def show(data, *paths):
    for path in paths:
        print(f"{path}: {text(get(data, path))}")


def spread(values, digits=3):
    if not values:
        return "none"
    return f"min {min(values):.{digits}f} median {statistics.median(values):.{digits}f} max {max(values):.{digits}f}"


def yes(flag):
    return "yes" if flag else "no"


def parse_region(value):
    parts = value.split(",")
    if len(parts) != 4:
        raise ValueError
    return [float(part) for part in parts]


def not_started(report):
    """A window that ended before Start (a Cancel, a hold that ran out, a Ctrl-C): no view, no target, no frame."""
    return get(report, "guide.started_by_start_button") is False and report.get("frames_received") == 0


def named_run(report, region, schema):
    """The fields that differ from the run the card names, as ``(field, found)``; empty when it is that run.

    A report of a window that ended before Start has no view and no target label; only those absent fields are
    excused, and only then.
    """
    wrong = []
    excused = not_started(report)
    found = get(report, "view.region")
    if not (excused and found is ABSENT) and not (
            isinstance(found, list) and len(found) == 4 and all(is_number(item) for item in found)
            and all(abs(a - b) < 1e-6 for a, b in zip(found, region))):
        wrong.append(("view.region", found))
    for path, expected in (("guide.script", SCRIPT), ("view.rotation", ROTATION), ("target_label", TARGET),
                           ("schema_version", schema)):
        if get(report, path) != expected and not (excused and path != "guide.script" and path != "schema_version"
                                                  and get(report, path) is ABSENT):
            wrong.append((path, get(report, path)))
    return wrong


def horse(frame):
    """Whether the frame's target record says present (horse at or above the threshold in the region)."""
    target = frame.get("target") if isinstance(frame, dict) else None
    return isinstance(target, dict) and target.get("present") is True


def confidence(frame):
    value = frame["target"].get("confidence")
    return value if is_number(value) else None


def others_line(frames, threshold, name):
    """The other labels at or above the threshold, each with the number of frames it was in and its best score."""
    seen = {}
    for frame in frames:
        best = {}
        listed = frame.get("detections")
        for item in listed if isinstance(listed, list) else []:
            if not isinstance(item, dict):
                continue
            label, score = item.get("label"), item.get("confidence")
            if isinstance(label, str) and label != TARGET and is_number(score) and score >= threshold:
                best[label] = max(best.get(label, 0.0), score)
        for label, score in best.items():
            count, top = seen.get(label, (0, 0.0))
            seen[label] = (count + 1, max(top, score))
    listed = ", ".join(f"{text(label)} in {count} frames (best {top:.2f})" for label, (count, top) in sorted(seen.items()))
    print(f"other labels at or above the threshold, {name}: {listed or 'none'}")


def main(region_text, schema_text, path):
    try:
        region, schema = parse_region(region_text), int(schema_text)
    except ValueError:
        print("usage: canary_check_summary.py REGION SCHEMA REPORT (REGION four fractions, SCHEMA a number)")
        return 2
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        print("the file could not be read")
        return 2
    try:
        report = json.loads(raw)
    except ValueError:
        print("the file could not be read as JSON")
        return 2
    if not isinstance(report, dict) or report.get("report_kind") != "camera_recognition":
        print("not a camera_recognition report")
        return 2
    wrong = named_run(report, region, schema)
    if wrong:
        print("not the run the card names: " + "; ".join(f"{field} is {text(found)}" for field, found in wrong))
        return 2
    print("== the file")
    print(f"size_bytes: {len(raw)}")
    print(f"sha256: {hashlib.sha256(raw).hexdigest()}")
    print("== the run")
    show(report, "report_kind", "schema_version", "status", "reason", "exit_code", "phase", "confirmation",
         "elapsed_seconds", "frames_received", "frames_processed", "seconds_requested", "max_frames_requested",
         "fps_requested", "cameras_requested", "pending_frames_replaced", "stale_inputs_skipped", "cleanup_ok",
         "core_limit_zero", "not_dumpable", "pixels_in_report", "images_saved", "display_started",
         "overlay_requested", "prime_ms", "helper_end.reason", "capture.helper_exit_code",
         "capture.contract_digest.helper", "capture.stream.ready.backend", "capture.stream.ready.pixel_path",
         "capture.stream.ready.build.build_commit", "capture.stream.ready.build.build_dirty",
         "presence_watch.requested")
    print("== the view and the detector")
    show(report, "view.region", "view.rotation", "view.crop_native_xyxy", "view.resized_size", "detector.name",
         "threshold", "target_label", "target.frames_with_target", "labels_seen")
    print("== timings, ms")
    for block in ("inference_ms", "processing_ms", "input_age_ms"):
        show(report, f"{block}.p50", f"{block}.p95", f"{block}.max")
    print("== the window")
    show(report, "guide.script", "guide.started_by_start_button", "guide.ended_by", "guide.out_of_time",
         "guide.watch", "guide.observations.starting_state", "guide.observations.passthrough_after",
         "guide.observations.watch_completed", "guide.start_hold.released",
         "guide.start_hold.release_to_start_click_ms", "guide.start_hold.timed_out")
    missed = get(report, "guide.steps_not_reached")
    if isinstance(missed, list):
        names = [text(item.get("label", ABSENT)) if isinstance(item, dict) else text(item) for item in missed]
        print(f"guide.steps_not_reached: {','.join(names) if names else 'none'}")
    else:
        print(f"guide.steps_not_reached: {text(missed)}")
    if not_started(report):
        print("== read")
        print("the window ended before Start: no frame was read and there is no mark")
        return 3
    start, ready = get(report, "guide.start_click_monotonic_ns"), get(report, "guide.reader_ready_monotonic_ns")
    if is_int(start) and is_int(ready):
        print(f"reader ready after the Start click, ms: {(ready - start) / MS:.1f}")

    frames = get(report, "detections")
    frames = [] if frames is ABSENT else frames
    recorded = get(report, "marks.recorded")
    recorded = [] if recorded is ABSENT else recorded
    if not isinstance(frames, list) or not isinstance(recorded, list):
        raise ValueError("the frame records or the marks are not lists")
    for frame in frames:
        if not isinstance(frame, dict) or not is_int(frame.get("observed_ns")):
            raise ValueError("a frame record has no acquire time")
    marks = [mark for mark in recorded if isinstance(mark, dict) and mark.get("label") == MARK
             and mark.get("source") == "window" and is_int(mark.get("monotonic_ns"))]
    threshold = report.get("threshold") if is_number(report.get("threshold")) else 0.5
    print("== the mark")
    agree = True
    if len(marks) != 1:
        mark_ns = None
        print(f"in_view mark: {'absent' if not marks else 'more than one'}")
        before, after = frames, []
    else:
        mark_ns = marks[0]["monotonic_ns"]
        print("in_view mark: present")
        if is_int(start):
            print(f"in_view mark after the Start click, ms: {(mark_ns - start) / MS:.1f}")
        if is_int(ready):
            print(f"in_view mark after the reader was ready, ms: {(mark_ns - ready) / MS:.1f}")
        before = [frame for frame in frames if frame["observed_ns"] < mark_ns]
        after = [frame for frame in frames if frame["observed_ns"] >= mark_ns]
    early = [frame for frame in before if horse(frame)]
    late = [frame for frame in after if horse(frame)]
    print("== the counts")
    print(f"frames before the mark: {len(before)}, with a horse: {len(early)}")
    print(f"frames from the mark on: {len(after)}, with a horse: {len(late)}")
    if late:
        first = late[0]
        position = frames.index(first) + 1
        print(f"first frame from the mark on with a horse: frame {position} of the run, "
              f"frame {after.index(first) + 1} from the mark, {(first['observed_ns'] - mark_ns) / MS:.1f} ms "
              "after the mark")
    else:
        print("first frame from the mark on with a horse: none")
    if early:
        first = early[0]
        print(f"first frame before the mark with a horse: frame {frames.index(first) + 1} of the run")
    print("frames in order, 1 with a horse, a bar at the mark: "
          + ("".join("1" if horse(frame) else "0" for frame in before) + ("|" if mark_ns is not None else "")
             + "".join("1" if horse(frame) else "0" for frame in after) or "none"))
    print(f"horse confidence, all frames with a horse: {spread([c for c in map(confidence, early + late) if c is not None])}")
    print(f"horse confidence, before the mark: {spread([c for c in map(confidence, early) if c is not None])}")
    print(f"horse confidence, from the mark on: {spread([c for c in map(confidence, late) if c is not None])}")
    others_line(before, threshold, "before the mark")
    others_line(after, threshold, "from the mark on")
    print("== agreement with the report's own counts")
    totals = len(frames) == report.get("frames_processed") \
        and len(early) + len(late) == get(report, "target.frames_with_target")
    print(f"all frames: {len(frames)}, with a horse: {len(early) + len(late)} "
          f"(the same as the report's own totals: {json.dumps(bool(totals))})")
    agree = agree and totals
    intervals = get(report, "summary.intervals")
    if mark_ns is not None:
        own = [item for item in intervals if isinstance(item, dict)] if isinstance(intervals, list) else []
        index = {mark.get("index") for mark in marks}
        mine = [item for item in own if item.get("mark_index") in index and item.get("label") == MARK]
        same = len(mine) == 1 and mine[0].get("frames") == len(after) and mine[0].get("target_frames") == len(late)
        print(f"the report's own in_view interval: frames {text(mine[0].get('frames', ABSENT)) if mine else ABSENT}, "
              f"with a horse {text(mine[0].get('target_frames', ABSENT)) if mine else ABSENT} "
              f"(the same as from the mark on: {json.dumps(bool(same))})")
        agree = agree and same
    print("== read")
    print(f"no horse before the mark: {yes(not early)}")
    print(f"at least five horse frames from the mark on: {yes(len(late) >= NEEDED)}")
    print(f"the mark present and every count the same as the report's own: {json.dumps(bool(agree and mark_ns is not None))}")
    return 0 if agree and mark_ns is not None else 3


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("usage: canary_check_summary.py REGION SCHEMA REPORT")
        raise SystemExit(2)
    try:
        code = main(*sys.argv[1:])
    except Exception as error:  # Never a traceback: it would print where this file is.
        print(f"stopped: the report is not built as expected ({type(error).__name__})")
        code = 2
    raise SystemExit(code)
