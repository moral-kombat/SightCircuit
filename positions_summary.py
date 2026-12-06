"""What the positions card asks the Frame manager to read from the run's saved report.

Standard library only. Run it isolated, outside the checkout's import path:

    .venv-replay/bin/python -I PATH/TO/positions_summary.py REPORT

REPORT is the report of one guided recognition run with the positions script (``camera_guide --script positions``,
report kind ``camera_recognition``). The script reads that one file and prints; it writes nothing and judges nothing.

It prints counts, labels, flags, timings, the region and rotation the run was given, and numbers taken from the
boxes the report already holds (centres and sizes as fractions of the camera frame as exported, and sizes in
pixels). A text value is printed only if it is a single word of letters, digits and ``_.:+-``; anything else prints
as ``<text withheld>``, so no sentence and nothing with a slash in it is printed. A field the file does not have
prints ``<absent>``. The report holds no pixels, and nothing here could add any. An error while reading is never
shown as a traceback (which would name this file's place): one line says the report is not as expected.

Frames are placed into the marks' intervals by each mark's actual time. That is the report's own rule for marks
made by the window, the only kind a positions run makes; the agreement line under each interval compares the two.

Exit code:
  0  the file is a positions run's report, every interval was placed and every count, label and total agrees with
     the report's own;
  3  the file is a positions run's report, but it has no marks (a run that never started has none), its marks and
     its summary's intervals do not fit together, or a count, a label or a total disagrees with the report's own;
     the output is still to be sent as it is;
  2  anything else: the file could not be read, is not a positions run's report, or is not built as expected.
"""
import hashlib
import json
import re
import statistics
import sys

ABSENT = "<absent>"
WITHHELD = "<text withheld>"
WORD = re.compile(r"[A-Za-z0-9_.:+\-]{0,80}")
EDGE_PIXELS = 1.5  # A box side this near the region's side, in the boxes' own pixels, counts as at that side.
NEAR_FRACTION = 0.01  # A second, wider count: a side within this fraction of the frame (or EDGE_PIXELS, if more).
SSD_INPUT = 300  # mobilenet-ssd stretches what it is given to 300 by 300, each axis by itself.
UPRIGHT = {"x0": "upright top", "y0": "upright right", "x1": "upright bottom", "y1": "upright left"}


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


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def numbers(value, size):
    """Whether ``value`` is a list of ``size`` numbers."""
    return isinstance(value, list) and len(value) == size and all(is_number(item) for item in value)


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
    """Lowest, median and highest of ``values``, or ``none``."""
    if not values:
        return "none"
    return f"min {min(values):.{digits}f} median {statistics.median(values):.{digits}f} max {max(values):.{digits}f}"


def frames_by_interval(report):
    """The frame records of each recorded mark's interval, by acquire time, and those before the first mark."""
    recorded = get(report, "marks.recorded")
    frames = get(report, "detections")
    if frames is ABSENT:
        frames = []
    if not isinstance(frames, list) or (recorded is not ABSENT and not isinstance(recorded, list)):
        raise ValueError("the frame records or the marks are not lists")
    if recorded is ABSENT or not recorded:
        return None, None
    starts = [mark.get("monotonic_ns") if isinstance(mark, dict) else None for mark in recorded]
    if any(not isinstance(start, int) or isinstance(start, bool) for start in starts):
        raise ValueError("a mark has no time")
    groups = [[] for _ in recorded]
    before = []
    for frame in frames:
        stamp = frame.get("observed_ns") if isinstance(frame, dict) else None
        if not isinstance(stamp, int) or isinstance(stamp, bool):
            raise ValueError("a frame record has no acquire time")
        place = None
        for index, start in enumerate(starts):
            if stamp >= start:
                place = index
        (before if place is None else groups[place]).append(frame)
    return groups, before


def target_of(frame):
    """The frame's target record when it holds a usable box: ``(target, (width, height))``, else None."""
    target = frame.get("target")
    space = frame.get("box_space_size")
    if isinstance(target, dict) and target.get("present") is True and numbers(target.get("box_xyxy"), 4) \
            and numbers(space, 2) and space[0] > 0 and space[1] > 0:
        return target, (space[0], space[1])
    return None


def sides_line(report, found):
    region = get(report, "view.region")
    if not numbers(region, 4) or not found:
        return
    at = {"x0": 0, "y0": 0, "x1": 0, "y1": 0}
    near = dict(at)
    for target, (width, height) in found:
        x0, y0, x1, y1 = target["box_xyxy"]
        gaps = {"x0": abs(x0 - region[0] * width), "y0": abs(y0 - region[1] * height),
                "x1": abs(x1 - region[2] * width), "y1": abs(y1 - region[3] * height)}
        sizes = {"x0": width, "y0": height, "x1": width, "y1": height}
        for side, gap in gaps.items():
            at[side] += gap <= EDGE_PIXELS
            near[side] += gap <= max(EDGE_PIXELS, NEAR_FRACTION * sizes[side])
    turned = get(report, "view.rotation") == 90
    names = {side: f"{side} ({UPRIGHT[side]})" if turned else side for side in at}
    print("   target boxes with a side at the region's side, of the frame as exported: "
          + ", ".join(f"{names[side]} {at[side]}" for side in ("x0", "y0", "x1", "y1")))
    print(f"   the same within {NEAR_FRACTION} of the frame of that side (these include those above): "
          + ", ".join(f"{names[side]} {near[side]}" for side in ("x0", "y0", "x1", "y1")))


def sizes_lines(report, frames, wide, tall):
    crop, resized = get(report, "view.crop_native_xyxy"), get(report, "view.resized_size")
    native = frames[0].get("native_size") if frames and isinstance(frames[0], dict) else None
    if not wide or not numbers(crop, 4) or not numbers(resized, 2) or not numbers(native, 2) \
            or crop[2] <= crop[0] or crop[3] <= crop[1]:
        return
    crop_x, crop_y = crop[2] - crop[0], crop[3] - crop[1]
    along_x = [value * native[0] for value in wide]
    along_y = [value * native[1] for value in tall]
    turned = get(report, "view.rotation") == 90
    name_x, name_y = (" (upright height)", " (upright width)") if turned else ("", "")
    print(f"   target box along x of the frame as exported{name_x}, camera pixels: {spread(along_x, 0)}")
    print(f"   target box along y of the frame as exported{name_y}, camera pixels: {spread(along_y, 0)}")
    print(f"   the same after the resize to at most {text(get(report, 'view.processing_side'))} "
          f"(times {resized[0] / crop_x:.3f}): x {spread([value * resized[0] / crop_x for value in along_x], 0)}; "
          f"y {spread([value * resized[1] / crop_y for value in along_y], 0)}")
    if get(report, "detector.name") == "mobilenet-ssd":
        print(f"   the same at the detector's {SSD_INPUT} by {SSD_INPUT} input (stretched on each axis): "
              f"x {spread([value * SSD_INPUT / crop_x for value in along_x], 0)}; "
              f"y {spread([value * SSD_INPUT / crop_y for value in along_y], 0)}")


def interval_lines(report, index, frames, summary, mark_label):
    """One interval's lines; whether its counts and its label agree with the report's own."""
    label = text(summary.get("label", ABSENT)) if isinstance(summary, dict) else ABSENT
    print(f"-- interval {index + 1}: {label}")
    if isinstance(summary, dict):
        for key in ("source", "boundary", "duration_ms", "frames", "target_frames", "windows", "windows_with_frames",
                    "windows_with_target", "remainder_ms"):
            print(f"   {key}: {text(summary.get(key, ABSENT))}")
    found = [item for item in (target_of(frame) for frame in frames) if item is not None]
    agree = isinstance(summary, dict) and summary.get("frames") == len(frames) \
        and summary.get("target_frames") == len(found) and summary.get("label") == mark_label
    print(f"   frames placed here by acquire time: {len(frames)}, with the target: {len(found)} "
          f"(the same as the report's own counts and label: {json.dumps(bool(agree))})")
    hits = "".join("1" if target_of(frame) is not None else "0" for frame in frames)
    print(f"   frames in order, 1 with the target: {hits or 'none'}")
    print("   frames with more than one target box: "
          f"{sum(1 for target, _ in found if is_number(target.get('count')) and target['count'] > 1)}")
    print("   target confidence: "
          f"{spread([target['confidence'] for target, _ in found if is_number(target.get('confidence'))])}")
    centres_x, centres_y, wide, tall = [], [], [], []
    for target, (width, height) in found:
        x0, y0, x1, y1 = target["box_xyxy"]
        centres_x.append((x0 + x1) / 2 / width)
        centres_y.append((y0 + y1) / 2 / height)
        wide.append((x1 - x0) / width)
        tall.append((y1 - y0) / height)
    print(f"   target box centre x, fraction of the frame as exported: {spread(centres_x)}")
    print(f"   target box centre y, fraction of the frame as exported: {spread(centres_y)}")
    if get(report, "view.rotation") == 90:
        print("   the same centre upright (turned 90 clockwise), fraction of the whole frame, across from the left: "
              f"{spread([1 - value for value in centres_y])}; down from the top: {spread(centres_x)}")
    print(f"   target box size along x, fraction of the frame: {spread(wide)}")
    print(f"   target box size along y, fraction of the frame: {spread(tall)}")
    turned = get(report, "view.rotation") == 90
    for index, side in enumerate(("x0", "y0", "x1", "y1")):
        places = [target["box_xyxy"][index] / (width if index % 2 == 0 else height)
                  for target, (width, height) in found]
        name = f"{side} ({UPRIGHT[side]})" if turned else side
        print(f"   target box side {name}, fraction of the frame as exported: {spread(places)}")
    sides_line(report, found)
    sizes_lines(report, frames, wide, tall)
    others = {}
    for frame in frames:
        seen = {}
        listed = frame.get("detections")
        for item in listed if isinstance(listed, list) else []:
            if not isinstance(item, dict):
                continue
            name, confidence = item.get("label"), item.get("confidence")
            if isinstance(name, str) and name != report.get("target_label") and is_number(confidence):
                seen[name] = max(seen.get(name, 0.0), confidence)
        for name, confidence in seen.items():
            count, best = others.get(name, (0, 0.0))
            others[name] = (count + 1, max(best, confidence))
    listed = ", ".join(f"{text(name)} in {count} frames (best {best:.2f})"
                       for name, (count, best) in sorted(others.items()))
    print(f"   other labels at or above the threshold: {listed or 'none'}")
    return bool(agree)


def main(path):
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
    if get(report, "guide.script") != "positions":
        print("not a positions run's report")
        return 2
    print("== the file")
    print(f"size_bytes: {len(raw)}")
    print(f"sha256: {hashlib.sha256(raw).hexdigest()}")
    print("== the run")
    show(report, "report_kind", "schema_version", "status", "reason", "exit_code", "phase", "confirmation",
         "elapsed_seconds", "frames_received", "frames_processed", "seconds_requested", "max_frames_requested",
         "fps_requested", "cameras_requested", "pending_frames_replaced", "stale_inputs_skipped",
         "maximum_pending_frames", "cleanup_ok", "core_limit_zero", "not_dumpable", "pixels_in_report",
         "images_saved", "display_started", "overlay_requested", "helper_end.reason", "capture.helper_exit_code",
         "capture.contract_digest.source", "capture.contract_digest.checkout", "capture.contract_digest.helper",
         "capture.stream.ready.backend", "capture.stream.ready.pixel_path",
         "capture.stream.ready.build.build_commit", "capture.stream.ready.build.build_dirty",
         "presence_watch.requested", "presence_watch.armed")
    print("== the view and the detector")
    show(report, "view.mode", "view.region", "view.rotation", "view.crop_native_xyxy", "view.resized_size",
         "view.processing_side", "view.detector", "detector.name", "detector.runtime", "threshold", "target_label",
         "target.frames_with_target", "labels_seen")
    print("== timings, ms")
    for block in ("inference_ms", "processing_ms", "input_age_ms"):
        show(report, f"{block}.p50", f"{block}.p95", f"{block}.max")
    show(report, "inference_p95_within_budget", "maximum_input_observation_age_ms")
    print("== the window")
    show(report, "guide.script", "guide.schema_version", "guide.started_by_start_button", "guide.ended_by",
         "guide.out_of_time", "guide.watch", "guide.observations.starting_state",
         "guide.observations.headset", "guide.observations.passthrough_after",
         "guide.observations.watch_seconds_elapsed", "guide.observations.watch_completed",
         "guide.watch_seconds_required", "guide.start_hold.requested",
         "guide.start_hold.released", "guide.start_hold.release_to_start_click_ms", "guide.start_hold.timed_out")
    missed = get(report, "guide.steps_not_reached")
    if isinstance(missed, list):
        names = [text(item.get("label", ABSENT)) if isinstance(item, dict) else text(item) for item in missed]
        print(f"guide.steps_not_reached: {','.join(names) if names else 'none'}")
    else:
        print(f"guide.steps_not_reached: {text(missed)}")
    steps = get(report, "guide.steps")
    if isinstance(steps, list):
        for step in steps:
            if isinstance(step, dict):
                print(f"step {text(step.get('step', ABSENT))}: {text(step.get('label', ABSENT))}, reached "
                      f"{text(step.get('reached', ABSENT))}, mark {text(step.get('mark_index', ABSENT))}")
    print("== the marks' intervals")
    groups, before = frames_by_interval(report)
    summaries = get(report, "summary.intervals")
    placed = groups is not None and isinstance(summaries, list) and len(summaries) == len(groups)
    agreed = placed
    if not placed:
        print("no interval placed: the report has no marks (a run that never started has none), or its marks and "
              "its summary's intervals do not fit together")
    else:
        early = sum(1 for frame in before if target_of(frame) is not None)
        print(f"frames before the first mark: {len(before)}, with the target: {early}")
        labels = [mark.get("label") for mark in get(report, "marks.recorded")]
        for index, (frames, summary) in enumerate(zip(groups, summaries)):
            agreed = interval_lines(report, index, frames, summary, labels[index]) and agreed
        placed_frames = len(before) + sum(len(frames) for frames in groups)
        placed_targets = early + sum(1 for frames in groups for frame in frames if target_of(frame) is not None)
        totals = placed_frames == get(report, "frames_processed") \
            and placed_targets == get(report, "target.frames_with_target")
        print(f"all frames placed: {placed_frames}, with the target: {placed_targets} "
              f"(the same as the report's own totals: {json.dumps(bool(totals))})")
        agreed = agreed and totals
    print("== coverage, the report's own")
    show(report, "summary.coverage.windows", "summary.coverage.windows_with_target",
         "summary.coverage.windows_without_frames", "summary.coverage.fraction")
    print("== read")
    print(f"every interval placed and every count, label and total the same as the report's own: "
          f"{json.dumps(bool(agreed))}")
    return 0 if agreed else 3


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: positions_summary.py REPORT")
        raise SystemExit(2)
    try:
        code = main(sys.argv[1])
    except Exception as error:  # Never a traceback: it would print where this file is.
        print(f"stopped: the report is not built as expected ({type(error).__name__})")
        code = 2
    raise SystemExit(code)
