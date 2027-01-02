# The report of a camera HUD run

Which report to read after a run, and what may leave the headset, is in the [guide](../guides/camera-hud.md#the-report).

A camera run writes one report of the kind `camera_hud_stage`, schema 1. `REPORT_BLOCKS` in `hud/camera_stage.py` lists
its exact fields. This page explains what the names do not say. The synthetic runs have
[reports of their own](camera-hud-command.md#the-synthetic-modes).

**Read these first:** `status` and `reason` ([how a run ended](camera-hud.md#how-a-run-ended)), `command.refusal` if
the run was refused, and `cleanup.ok`.

| Block | What to know |
| --- | --- |
| Top level | Always false: the four gate claims `production_live_input_enabled`, `production_camera_input_enabled`, `mapping_qualified` and `production_hud_enabled`, and also `images_saved`, `pixels_in_report` and `physical_display_observed` |
| `config` | The layout, its digest and the run's limits. Null on the panel: `rows`, `directions`, `orientation`. Null on the strip: `max_boxes`, `alignment`, `box_look`, `pictures_per_second`. `glide` and `box_strength` are null wherever the boxes do not glide, `box_sure` wherever every box has one colour |
| `view` | Region, rotation, and where the region lay in the first frame. `geometry_constant` false: a later frame gave another place |
| `boxes` | Panel only. `boxes_selected` were drawn, sent or not; [with gliding boxes](#a-run-with-gliding-boxes) they were only followed. `boxes_sent` and `results_sent` were taken by the client |
| `results` | Results with and without something to show, too old, and after the end. The names say "rows" on the panel too |
| `frames`, `end` | [Below](#counts-of-frames-and-the-end) |
| `timings`, `steps_ms` | [Below](#timings-and-their-timebases). `steps_ms` is this side's own work: `map`, `select`, `draw`, `pack`, `queue` |
| `frame_expired` | The count, the first 32 events, and the largest delays over all of them |
| `labels` | [What was on display](#what-was-on-display) |
| `source` | The helper's report: status, counts, digest, exit code and how it was supervised. `pace` says [how the camera went on](#whether-the-cameras-pictures-went-on) |
| `bridge` | The client's counts, the bridge's own final report, `launched_ns`, `ready_ns` and [`visibility_latency`](overlay.md#visibility-requests-and-the-keepalive) |
| `presence_watch` | [The presence watch](camera-hud.md#the-presence-watch) |
| `cleanup` | `ok` needs `source_ok`, `bridge_ok` and the presence watcher's end. `sinks_ok` does not count. `bridge_ok` never says why a run ended |

`identities`, `deadlines` and `pipeline` mean what they say.

**Which build wrote a `camera_hud_stage` report:** one without `config.box_strength` comes from a build from before item
L48, and its boxes show no numbers. One with `config.box_fade` comes from #209 to #211, where an unsure
box was fainter and not white. One with neither that nor `config.box_sure` comes from a build from before #209, and
all its boxes look equally sure. One without `config.pictures_per_second` comes from a build from before #207, and its
boxes do not glide. One without `config.box_look` comes from before #204. Such a build draws plain boxes, and before
#202 also the detector's own names.

The command adds `command`, `scope_record`, `marks`, `timebase` and `target`:

- `command.confirmation` is `operator_terminal` after a typed `yes`, `operator_window` after Start in the window, and null
  if nobody confirmed.
- `command.remedy` can be `rebuild_camera_helper`, after `contract_digest_mismatch` or `unsupported_version`: see
  [Build](camera-helper-build.md#build).
- `command.core_limit_zero` and `command.not_dumpable` say that no crash dump could be written.
- `scope_record` shows what was asked and what the record said (`SCOPE_KEYS` in `commands/camera_hud.py`). Its `status` is
  `not_consulted`, `granted`, `refused` or `revoked`.
- `marks` and `timebase` are explained in
  [camera recognition](../guides/camera-recognize.md#times-marks-and-the-target-summary).
- `target` answers the rule of row G10 for `--target-label`: named in 90% of some 60 seconds, with no gap over 2 seconds.
  `void` says why there is no answer.
- A run from the headset window also has a [`window` block](camera-hud-command.md#the-window-block): who ended the
  run, the wearer's answers and the watch.

## Counts of frames, and the end

`frames` counts in the order a frame passes:

| Field | Counts |
| --- | --- |
| `submitted` | Handed to the client |
| `between` | Of those, drawn between two results: only [with gliding boxes](#a-run-with-gliding-boxes) |
| `repeated` | Of those, byte for byte the same as the one before. With copies they cost as much as any other |
| `box_pictures` | With [a panel for each box](overlay.md#copies-by-box-2027-01-02): how many boxes got a new picture. Otherwise 0. `submitted` then counts how often all boxes were given their places |
| `sent` | Written to the pipe |
| `not_sent` | Replaced, withdrawn or expired before the write |
| `written_past_deadline` | The write ended at or after the frame's deadline, by this side's clock |
| `acknowledged_presented` | **The frames the bridge presented** |
| `acknowledged_refused` | The frames it refused. `refused_reasons` says why |
| `unacknowledged` | Sent, but never answered |
| `bridge_received`, `retransmitted`, `refused`, `expired`, `expired_in_upload` | The bridge's own totals |
| `bridge_accepted` | Good when they arrived, counted before the upload. This is not the number presented |

In `end`:

- `run_start_ns` is when the bridge was ready, and `ended_ns` when the stage saw the stop.
- `hide_written_ns` and `bridge_hide_returned_ns` are the final hide. Each stands there again in milliseconds after the
  end. The first is read once the write has returned. So on a busy machine the bridge can have hidden the panel a little
  before it.
- `tile_already_down` true means that the picture was down already and needed no final hide.
- `bridge_left_on_signal` and `signal_recorded` belong to [signals](camera-hud-command.md#signals-and-exit-codes).

## A run with gliding boxes

Step `LIVE` draws [many pictures from one result](camera-hud.md#gliding-boxes-step-live). So some fields count
pictures, and others count results:

| Field | With gliding boxes |
| --- | --- |
| `config.pictures_per_second` | The most that are drawn a second. 0 means that each result is drawn once |
| `config.glide` | How many times as long as built the boxes take [to their new places](box-panel.md#how-the-apps-boxes-move): 1 unless `--glide` was given |
| `config.box_sure` | `unsure_under` and `sure_from`: the two scores that tell [unsure boxes from sure ones](box-panel.md#sure-and-unsure-boxes). Null means that every box has one colour, and then the next two are null too |
| `config.box_strength` | Whether each name had the [strength of its match](box-panel.md#the-strength-of-a-match) after it. The numbers themselves are not in the report |
| `boxes.boxes_sent_sure` | How many of the `boxes_sent` were sure |
| `boxes.colour_changes` | How often a box that was up went from sure to unsure or back |
| `config.threshold`, `boxes.threshold` | The run's threshold, and the lower one from which detections are looked at |
| `boxes.detections`, `boxes.boxes_selected` | Counted from the lower threshold, with up to 16 things a result. They do not compare with a report from before #207 |
| `boxes.boxes_sent`, `boxes.results_sent` | Only results with a picture of their own, drawn as they came. Since item L48 a result that [changes nothing to be seen](box-panel.md#fewer-pictures) has none, so these are fewer than in earlier reports. With [a panel for each box](overlay.md#copies-by-box-2027-01-02) every result with boxes gives them their places and counts, and boxes that wait for their thing count as the others |
| `results.results_with_rows`, `results.results_without_rows` | Whether a box is up after the result, whatever that result found. A new thing has no box yet, and one that was missed can keep its box. They do not compare with a report from before #207 |
| A result whose own picture came too late, or was overtaken by the next result | Is counted in `results.results_with_rows`, but in neither `boxes.results_sent` nor `results.results_after_end` |
| `frames` | Every picture |
| `output_age_ms`, `capture_to_display_age_ms` | Each result's own picture only, where it has one. A later one of the same camera frame is older by design |
| `processing_ms` | Ends when the boxes are selected, before they are drawn |
| `steps_ms`: `draw`, `pack`, `queue` | One value for each picture |

### Whether the camera's pictures went on

With every way of handing over the box pictures but copies, old boxes stood still in the wearer's view
([E122](../evidence/e122.md) to [E124](../evidence/e124.md)). No report of those sessions can say whether SteamVR showed
old pictures of the boxes, or whether the camera's own pictures stood still. Reports of builds with item L48 can:

| Field | What it says |
| --- | --- |
| `results.on_old_pictures` | The results whose camera picture had come before: its grey copy of 128 × 128 pixels was, to the last bit, one of the 64 before it. Two pictures that a camera takes nearly always differ a little, so a count near 0 is normal. Null where no such copy is made: without gliding boxes, or with a turned alignment |
| `results.old_in_a_row` | The most of them in a row |
| `results.picture_moves` | How far the pictures moved from one result to the next, in panel pixels: `read`, in how many results that could be told; `still`, in how many of them it was less than half a pixel; `p50_px` and `p95_px` |
| `source.pace.sets` | The frame sets that the helper was given between the first frame it sent and the last |
| `source.pace.frame_ids` | How far the camera service's own frame numbers went on meanwhile. More than `sets`: the service made pictures that the helper was not given |
| `source.pace.exposure_seconds` | How far the pictures' exposure times went on meanwhile, in seconds |

## Timings and their timebases

Each timing has `count`, `samples`, `p50`, `p95`, `max`, `unit` (`ms`), `timebase`, `from` and `to`. The percentiles are
nearest-rank.

| Timing | From | To |
| --- | --- | --- |
| `input_age_ms` | The frame was observed | Processing started |
| `inference_ms` | The detector was called | It returned, by its own report |
| `processing_ms` | Processing started | The picture was drawn, or with gliding boxes the boxes were selected |
| `result_age_ms` | The frame was observed | The result left the pipeline |
| `output_age_ms` | The frame was observed | The packet was fully written to the bridge |
| `capture_to_display_age_ms` | The frame was observed | The bridge's calls to present it returned |
| `prime_ms` | `prime` started | It returned. One sample |

- Ages use `host_clock_monotonic`, which is `time.monotonic_ns()`: the clock of `Frame.observed_ns` and of all times from
  the bridge.
- **`capture_to_display_age_ms` does not end when the eye sees the picture** (`ends_at_headset_display` false). It
  includes frames presented while the picture was hidden. `frames_without_acknowledgement` counts the written frames
  that were never presented, refused ones included.
- `output_age_ms` can be the larger of the two, because a write can wait behind a slow upload.

**On the headset** the time from capture to present was:

| Runs | p50 | p95 |
| --- | --- | --- |
| 28 November 2026 ([E109](../evidence/e109.md)) | 159 ms | 179 ms |
| 22 December, four runs ([E118](../evidence/e118.md)) | 197 to 255 ms | 244 to 282 ms |
| 24 December, six runs ([E119](../evidence/e119.md)) | 193 to 248 ms | 229 to 307 ms |
| 24 December, session 3 ([E120](../evidence/e120.md)) | 179 ms | 252 ms |
| 25 December, session 4, 100 seconds ([E121](../evidence/e121.md)) | 111 ms | 151 ms |
| 25 December, session 4, free use ([E121](../evidence/e121.md)) | 140 ms | 204 ms |
| 26 December, session 5, shared pictures ([E122](../evidence/e122.md)) | 110 ms | 148 ms |
| 26 December, session 5, copies ([E122](../evidence/e122.md)) | 136 ms | 202 ms |
| 28 December, session 6, shared pictures, two runs ([E123](../evidence/e123.md)) | 105 ms | 149 and 150 ms |
| 28 December, session 6, copies ([E123](../evidence/e123.md)) | 138 ms | 204 ms |
| 1 January 2027, session 7, Vulkan pictures, two runs ([E124](../evidence/e124.md)) | 54 and 55 ms | 61 and 62 ms |
| 1 January 2027, session 7, copies, four runs ([E124](../evidence/e124.md)) | 60 to 70 ms | 69 to 82 ms |

Those since session 3 have gliding boxes, so they count each result's first picture. All the others were made before
#207, with a pipeline that [let each frame wait](camera-hud.md#each-frame-is-looked-at-when-it-arrives). In session 7
the app was started from its icon, and [each call of the recognizer was
shorter](detection.md#how-long-a-call-takes).

## What was on display

`labels.rows` has one row for each name shown. It is built only from the bridge's lines and their times. **It says
when the bridge's calls returned, not what the wearer saw.**

- **A spell starts** when a frame with that name is presented visibly, or when a show brings a hidden picture up.
- **It ends** at the next frame presented without the name, at a hide, or at an expiry.
- If a deadline passes while the next picture is being uploaded (`replaced`), the old spell ends and the new one starts at
  the same moment. A name on both pictures stays one spell.
- A frame that was refused or never answered counts nowhere.
- A picture still up when the run closes ends at the close or at its deadline, whichever comes first.

Each row has `display_seconds`, `longest_gap_seconds`, `spells` and `intervals`. An interval has `start_ms` and `end_ms`,
counted from `labels.run_start_ns`. The longest gap includes the time before the first spell and after the last.

At most 256 intervals are kept, and `spells_dropped` counts the rest. The other three figures always cover every spell.
With `--target-label` that name has 128 intervals of its own and all other names share 128, so they cannot crowd it out
(`target_spells_dropped`).

`named_in_window(report, label, window_seconds=, fraction=, max_gap_seconds=)` answers whether a name was up for a given
share of some window, without a longer gap. Row G10 asks with 60, 0.9 and 2. It gives no answer when an interval of that
name, or of a name that shares its limit, was dropped (`camera_hud_window_intervals_incomplete`), or when the run has no
start and end (`camera_hud_window_run_not_bounded`).

### Did the box go when the wearer turned away?

**Do not use `frame_expired` for this.** Its count neither shows nor rules out that the box went:

- A result with other boxes replaces the picture. No expiry follows.
- A result with none hides the picture at once. The old deadline still runs. So a `frame_expired` line can come up to a
  second later, with `already_not_visible` true. [E109](../evidence/e109.md) has six, 650 to 670 ms after a take-down.
- An expiry also comes when a deadline passes during an upload, or when frames stop arriving.

Use the target's `intervals` and the marks instead:

1. Find each `out_of_view` mark in `marks.recorded`. With `source` `cue` it is the moment the screen told the wearer to
   turn away, so the time below includes the wearer's own movement. With `key` it is a press of Enter at the terminal.
2. Its time in the run is (`monotonic_ns` − `labels.run_start_ns`) / 1,000,000 milliseconds.
3. Add 2,000 ms for step L-D4, or 1,000 ms for step L-D5. The span to look at runs from there to the next `in_view` mark.
4. If no interval of the target touches that span, the bridge took the box down in time after the cue. This holds only if
   the bottle left the view at the cue or later.

An interval that ends later does not by itself show that the box was late. The wearer's answer decides then. This reading
describes a run; it does not judge an acceptance row.

## A clean end when the headset comes off

These are the values when the presence watch ends a displayed run and everything closes well. **They come from runs on
the fake runtime.** One displayed run has ended this way on the headset, with `presence_ended`, `standby` and the
clean-up complete ([E119](../evidence/e119.md)). The hide was written 0.61 ms after the signal, no camera frame came
after it, and the bridge closed. The other values in the table were not passed on.

| Program and block | Values |
| --- | --- |
| The run | `status` `presence_ended`, `reason` `standby`. `cleanup`: `ok`, `source_ok`, `bridge_ok` and `sinks_ok` true |
| Helper: `source` | `status` `stopped`, `reason` `stop_requested`, `end_reason` `stop_signal`, `presence_ended` false, `helper_exit_code` 130, `helper_exit_ok` null, `cleanup_ok` true |
| Its supervisor: `source.export.supervision` | `status` `stopped`, `exit_code` 1; `cleanup_ok`, `worker_reaped` and `worker_tree_reaped` true; `worker_forced_termination` false |
| Its worker: `source.export` | `supervision.worker_exit_code` 130, `helper_exit_code` 130 |
| Presence watcher: `presence_watch` | `armed` and `ended_run` true, `run_end_reason` `standby`, `lost` null, `exit_code` 0, `forced_kill` false, `cleanup_ok` true |
| Bridge: `bridge` | `worker_reaped` true, `worker_exit_code` 0, `forced_termination` false, `transport_threads_stopped` and `cleanup_confirmed` true |
| Bridge, real output: `bridge.final_report` | `status` `closed`, `exit_code` 0, `cleanup_ok` and `retirement_hide_confirmed` true |

Three of these look like faults and are none:

- **The helper's `presence_ended` is false.** SteamVR's signal ended the run, and the helper was only told to stop.
  Its exit code for a stop is 130.
- **The supervisor's `exit_code` is 1.** It uses 128 plus a number only for a signal it received itself.
- **`helper_exit_ok` is null.** It is judged only after a presence end that the helper reported.

If the helper's own presence end comes first, `source.status` is `presence_ended`, `source.presence_ended` is true, and
`source.helper_exit_ok` is true when the helper exited 0. In a run from the headset window, `window.ended_by` is `run`. A
validation bridge reports `validated`, with `retirement_hide_confirmed` null.

## What the report cannot hold

`check_report` checks every report before it is written (`camera_hud_report_field_invalid:<path>`). A report may hold:

- exactly the fields of `REPORT_BLOCKS`;
- null, booleans, 64-bit whole numbers and finite decimals;
- identifiers of up to 72 characters, without spaces or paths. Only the key `label` may hold a name with spaces;
- at most 48 keys in an object, 8 levels, and lists of 8 plain values (no decimals) or 256 objects;
- 65,536 bytes in all. That is less than one picture, so no picture fits.

A larger report gives up stored intervals and counts them: the latest first, and the target's last. If a report still
breaks a rule, the command writes a short one instead. Its `status` is `error`, its `reason` names the rule,
`report_replaced` is true and `command.refusal` is `report_invalid`. It keeps the command, the record and the cleanup. The
command's whole report is at most 86,016 bytes.

Texts from the helper and the bridge are left out by key: `error`, `detail`, `path`, `arguments`, `definition`, `scope`,
`observed_ns_clock`. Any other value that breaks a rule becomes null and is counted in `fields_withheld`. No message of an
exception is ever in a report.

**The check cannot know whether a number means what its key says.** What keeps camera pictures out is the fixed set of
fields and this filter. Names and their intervals still count as [Camera
Data](../guides/camera-recognize.md#camera-data).
