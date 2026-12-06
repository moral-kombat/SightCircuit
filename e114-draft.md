# E114: Positions run on Frame through the larger region, the bottle found in the centre, left, up and down intervals and in the right interval only in its first three frames

[Status and compatibility anchor](../status.md#e114-positions-run-on-frame-through-the-larger-region-the-bottle-found-in-the-centre-left-up-and-down-intervals-and-in-the-right-interval-only-in-its-first-three-frames)

Device report, 2026-12-06 13:23 to 13:30 EST (the preparation 13:23 to 13:24,
the owner's five picks in by about 13:26:38, the first word 13:27:15, the
window 13:27:17 to 13:29:00.6, the owner's six answers afterwards in by about
13:30:11, the baseline 13:30:43), recorded by the coordinator from the Frame
project manager's record of the run and the positions summary script's whole
output (280 lines, SHA-256 beginning 7be5d35ba18bab83, relayed unchanged in two
parts), with its reports of the preparation and of the earlier steps that day,
and its corrections of those reports, sent after four independent checkers had
compared them with the raw files and the journal. Where those corrections
changed what an earlier report said, this record gives the corrected content.
Nothing in this record was verified from the cloud: what the software reported
is the summary's output as the Frame manager relayed it, what the owner said is
their answers as the Frame manager wrote them down, and the readings under
"Compared with E105" and after it are the coordinator's. It covers one guided
recognition run: the `positions` script of `camera_guide`, the left camera,
`mobilenet-ssd`, 5 frames a second, at most 30 seconds and 150 frames, nothing
displayed in the headset, through the region `0.07,0.33,0.93,0.97` turned 90,
at main 357b45b as built on the Frame on 2026-12-03, on the camera service that
the two camera checks of that day tested ([E113](e113.md), version id
`f8011c83…`). The run was made because that region is the one the acceptance
sitting's camera steps were drafted to use, and no run had looked through it.
It counts toward no acceptance row. By the Frame manager's record the run is
not to be repeated: the card has had its run.

**Approval.** Coordinator's session, 2026-12-06, by dialog (answered by 12:21
and 12:27 EST), as the scope row "A positions run through the larger region
(2026-12-06)" ([scope](../poc-scope.md#architecture-decisions-2026-11-07))
records it. Asked whether to add one 30-second recognition run through the
larger part, nothing shown in the headset, with the bottle held at the five
places the screen shows, after the two camera checks, the owner answered "Yes,
with the camera checks (Recommended)" (the other choices "Yes, in a later
sitting" and "No"); asked whether the window may be opened once more in the
same sitting if it ends before the camera is opened, "Yes, once (Recommended)"
(the other choice "No"). The step card's first issue (commit baa56b2) lapsed by
its own rule at 13:12:56, when the view went dark for a moment as the Arcturus
application was closed a second time; a second issue (commit d3f6987) was named
by the coordinator at 13:19 EST (the time of the coordinator's own message) and
was the one in force. In the Frame manager's session, before the first word, by
dialog: on heat, after the Frame manager gave the temperatures, "Go on now"
(the other choices "Cool first" and "Stop here for today"); the briefing, shown
in full beside the choice: "Read it; no screen in view"; the coordinator's two
readings (that the run may follow the checks that day and the dark moments do
not stand in its way, said to be the coordinator's reading; and that a second
try is only for an end with no camera opened): "Yes, that is right" to each;
with the changed camera service named (application build 27155510, version id
`f8011c83…`), Developer camera access: "Yes, it is on". The Frame manager's
report of the reading dated the dark moments "12:28 and 13:12"; by the Frame
manager's corrections they were at the two closings of the application, 12:26
and 13:12:56, and 12:28 is when the owner told of the first. The Frame manager
has one time for the five answers, about 13:26:38, and none for each answer. No
process of the application ran then or at the start (checked by script); the
last-played stamp was still 13:12:55. The two words: "Go: open the window" at
13:27:15, and "Ready, release Start" at 13:27:57, after the "Please read" page;
the notice and the page's six lines were shown beside that choice for
comparison, and the owner did not pick "The page shows something else".

## Preparation (13:23 to 13:24, no camera, nothing displayed)

The Frame manager verified the card's second issue (33,493 bytes, SHA-256
`c9bbdeee…22d1`; against the first issue only the paragraphs the
coordinator had named changed, and the summary script at that commit had the
same digest) and checked "When": both camera checks had ended as it lists,
and vrserver 2273 and vrcompositor 2394 were the processes of the probe's
"before" state.

| Step | Result |
| --- | --- |
| 1. State, 13:23:27 to 13:23:51 | boot `ca8b1f76`; SteamOS 20261201.6121205; SteamVR package `r26931722+6968e2a5-1`; Mesa `27.0.0_devel+git4e819fca-2`; application build 27155510; camera service process 238694 (started 12:25:09), version id `f8011c83…`; no process of the application; last-played stamp 13:12:55, no opening since; socket present, listener CameraControl 238694; `record.sh` unchanged; counts stable over 15 s: IPE 5, colour 1/1, ownership 1, the rest 0; vrserver 2273, vrcompositor 2394; battery 97 %, charger online; load 4.98 4.81 3.37; hottest CPU zone 92 °C |
| 2. Tree and manifest | the tree clean at `357b45b67ee69d30ab491575d555455eddaaaf89`; `artifacts/camera-hud/checkpoint-manifest.json` verified, differences `[]`, `62ca127f…` |
| 3. The summary script | `positions_summary.py: OK`, `check exit 0` against the card's digest `cfc9e732…bc47` |
| 4. The names | `names free` (the first and a second attempt's report and release names) |
| 5. The run terminal's environment | the display, the runtime directory and the Qt platform as the card expects |
| 6. `tests.test_camera_guide` | run earlier, within the offline modules of 12:58 to 13:05 with the camera checks' preparation, under the card's first issue: 132 tests, `OK`, 145 s, with `QT_QPA_PLATFORM=offscreen` set for the command; not repeated |

## The run (13:27:17 to 13:29:00.6)

The card's window block, typed in the run terminal at 13:27:17.41 from a
script file, token-identical to the card: `camera_guide.py
--allow-camera-input --helper artifacts/camera-helper/sightcircuit-camera-helper
--script positions --target-label bottle --region 0.07,0.33,0.93,0.97
--rotation 90 --report artifacts/camera/wide-region-positions-01.json
--hold-start artifacts/camera/wide-region-positions-01.go`. The window
"SightCircuit camera guide" was on the desktop by 13:27:23, with no helper
running and no report yet. The release (`touch` of the `.go` file) was
typed 13:27:59.410 to 13:27:59.413; the window noticed it at 13:27:59.628,
and the wearer's Start click came at 13:28:01.496, 1,868 ms after the window
noticed the release, by the summary, and 2.08 s after the touch. The report
file was written at 13:28:43.43; `window exit 0` was seen at 13:29:00.6 (a
half-second poll), then `summary exit 0`. The release file was removed and
the report kept:
`artifacts/camera/wide-region-positions-01.json`, 228,772 bytes, SHA-256
`7eebea1eed5dc6b1c5ebe971f4b777f5102b61d98690c383084d5dc424622377`.

| Item | Result (the summary's lines) |
| --- | --- |
| End | `report_kind` `camera_recognition`, schema 4, `status` `recognized`, `reason` absent, `exit_code` 0, `phase` `closed`, `confirmation` `operator_window`; `elapsed_seconds` 29.962; `helper_end.reason` `max_frames`, `capture.helper_exit_code` 0 |
| Frames | `frames_received` 150, `frames_processed` 150, of `seconds_requested` 30, `max_frames_requested` 150, `fps_requested` 5, `cameras_requested` 0; `pending_frames_replaced` 0, `stale_inputs_skipped` 0, `maximum_pending_frames` 1 |
| Safety flags | `cleanup_ok` true, `core_limit_zero` true, `not_dumpable` true; `pixels_in_report` false, `images_saved` false, `display_started` false, `overlay_requested` false |
| Helper | `capture.contract_digest`: source `describe`, checkout and helper both `947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b`; `capture.stream.ready`: backend `sdk`, `pixel_path` `gpu_convert`, `build_commit` `357b45b67ee69d30ab491575d555455eddaaaf89`, `build_dirty` false |
| Presence watch | `presence_watch.requested` false, `armed` false |
| View | `view.mode` `region`, `view.region` 0.07,0.33,0.93,0.97, `view.rotation` 90, `view.crop_native_xyxy` 172,813,2292,2390, `view.resized_size` 960,714, `view.processing_side` 960 |
| Detector | `mobilenet-ssd`, runtime `opencv-dnn`, threshold 0.5, target label `bottle`; `target.frames_with_target` 75; `labels_seen` bottle, car, cat, dog, person, tvmonitor |
| Timings, ms | `inference_ms` p50 36.652, p95 41.314, max 77.01; `processing_ms` p50 46.117, p95 51.688, max 86.711; `input_age_ms` p50 16.927, p95 22.319, max 34.429; `inference_p95_within_budget` true; `maximum_input_observation_age_ms` 1000 |
| The window | `guide.script` `positions`, `guide.schema_version` 3; `started_by_start_button` true; `ended_by` `helper`; `out_of_time` false; `guide.watch` `held` |
| Observations | `starting_state` `colour_stable`; `headset` `not_asked`; `passthrough_after` `unchanged`; `watch_seconds_elapsed` 11.687, `watch_completed` true, of `watch_seconds_required` 10 |
| Start hold | `requested` true, `released` true, `release_to_start_click_ms` 1868.311, `timed_out` false |
| Steps | `steps_not_reached` none; centre, left, right, up, down and out_of_view reached, marks 1 to 6 |
| Placing | 1 frame before the first mark, without the bottle; "all frames placed: 150, with the target: 75 (the same as the report's own totals: true)"; the last line "every interval placed and every count, label and total the same as the report's own: true" |
| Coverage, the report's own | `summary.coverage.windows` 20, `windows_with_target` 16, `windows_without_frames` 0, `fraction` 0.8 |

| State | Reading |
| --- | --- |
| At the first word (read 13:27:17) | load 4.12 4.55 3.57; hottest CPU zone 90 °C |
| At the release (13:27:59) | load 4.65 4.63 3.64; hottest 96 °C; battery 97 %, charger online |
| After the questions (13:30:11) | load 2.29 3.82 3.48; hottest 82 °C, 100 s after the camera run ended; read with the headset off (standby from 13:29:16) |
| Baseline, 13:30:43 | `record.sh` unchanged; the same counts, stable over 15 s; boot, builds, version id, socket and listener unchanged; vrserver 2273 and vrcompositor 2394 unchanged; no process of the application; no core file this boot; nothing of the Frame manager's running; the tree clean; battery 97 %; hottest 79 °C. The headset went to standby at 13:29:16 |
| The camera service's journal in the window's time | one line, 13:28:31.626: "[StereoCalib] Stereo applied; front alignment waiting: host has supplied no tracking-camera frames", as at both checks of E113; no LED request line |

## Journal lines around the run

From the Frame manager's corrections, which say it had left these out. At
the standby of 13:29:16 the camera service logged "Passthrough cameras
paused" and one warning carrying 25 suppressed repeats over the previous
1,015 s, which, by the Frame manager, reaches back over the whole run.

The same message gives lines per minute that day of four kinds its usual
counts do not include; its rows from 13:12 to 13:29, with what the columns
are and the earlier comparisons, are in
[E113's section "Journal lines around the camera runs"](e113.md#journal-lines-around-the-camera-runs).
In short: kernel "qcom-camss acb8000.isp" lines (camss); XRService "ISP to
kernel offset has changed … It is possible some frame times were incorrect"
(ISP offset); "We will drop" or "Large drop detected" (drop); and "not
in-sync". The three rows of this run's minutes:

| Minute | camss | ISP offset | drop | not in-sync | What was happening (the Frame manager's words) |
| --- | --- | --- | --- | --- | --- |
| 13:27 | 0 | 0 | 0 | 0 | window open, camera off |
| 13:28 | 46 | 7 | 24 | 4 | positions run 13:28:01 to 13:28:31 (the kernel lines 13:28:05.8 to 13:28:20.8) |
| 13:29 | 35 | 16 | 28 | 6 | window closed 13:29:00; standby 13:29:16 |

By the same message, the fan controller's over-limit warnings peaked at
97.1 °C during this run. The owner reported passthrough unchanged and
tracking normal. The Frame manager: "I draw nothing from this." Nor does
this record.

## The six intervals

The summary places each frame by its acquire time into the interval of the
last mark made before it; the marks are the window's, made as it moved to
each place, so an interval's first frames can be taken while the bottle is
still at the place before or on its way (the card's reading; the record
does not say where it was). Each of the five places has about four seconds
and four one-second windows; out_of_view runs from its mark to the end of
the run. "Frames in order" is the summary's string, one character per
frame, 1 where the bottle was found. Centres and sizes are
fractions of the whole camera frame as exported; "upright" is that frame
turned 90 degrees clockwise, across from the left (one minus the exported y)
and down from the top (the exported x); the box's length along the exported
x is its upright height and along the exported y its upright width. "At the
region's side" counts boxes with a side within 1.5 of the boxes' own pixels
of the region's side; "within 0.01" counts those within 0.01 of the frame of
it, and includes the former. The detector's input is the box's size after
the crop is stretched to 300 by 300, each axis by itself. Every interval's
count and label equalled the report's own ("true" on each).

| Interval | Frames | With the bottle | Frames in order | Windows with the bottle | Confidence, min / median / max | Centre upright, medians: across; down | Size, medians: along x (upright height); along y (upright width) | At the region's side; within 0.01 | At the detector's input, medians: x; y (px) | Other labels at or above 0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| centre (4,000.056 ms) | 20 | 18 | `01110111111111111111` | 4 of 4 | 0.503 / 0.883 / 0.986 | 0.353; 0.381 | 0.345; 0.081 | none; none | 120; 38 | person in 19 frames (best 1.00), tvmonitor in 1 (0.68) |
| left (4,049.602 ms) | 20 | 16 | `11111000011111111111` | 4 of 4 | 0.647 / 0.897 / 0.981 | 0.081; 0.536 | 0.347; 0.082 | none; 7 at y1 (upright left) | 121; 39 | person in 5 (0.98) |
| right (4,000.099 ms) | 20 | 3 | `11100000000000000000` | 1 of 4 | 0.865 / 0.924 / 0.926 | 0.078; 0.534 | 0.346; 0.076 | none; 2 at y1 (upright left) | 121; 36 | car in 2 (0.53), person in 1 (0.52), tvmonitor in 2 (0.66) |
| up (4,000.665 ms) | 20 | 15 | `00000111111111111111` | 3 of 4 | 0.867 / 0.979 / 0.997 | 0.292; 0.247 | 0.312; 0.080 | 1 at x0 (upright top); 2 at x0 (upright top) | 109; 38 | dog in 1 (0.58), person in 17 (0.99) |
| down (4,049.878 ms) | 20 | 18 | `11100111111111111111` | 4 of 4 | 0.587 / 0.960 / 0.992 | 0.333; 0.803 | 0.252; 0.099 | 6 at x1 (upright bottom); 13 at x1 (upright bottom) | 88; 46 | person in 4 (0.98), tvmonitor in 6 (0.82) |
| out_of_view (9,653.092 ms) | 49 | 5 | `1111100000000000000000000000000000000000000000000` | 1 of 9 | 0.662 / 0.982 / 0.985 | 0.327; 0.803 | 0.247; 0.093 | 1 at x1 (upright bottom); 5 at x1 (upright bottom) | 86; 43 | car in 1 (0.52), cat in 2 (0.99), dog in 1 (0.51), person in 9 (0.81), tvmonitor in 12 (0.99) |

No frame had more than one bottle box. The ranges behind those medians:

| Interval | Centre upright across, min to max | Centre upright down, min to max | Along x, fraction of the frame, min to max (median in camera pixels) | Along y, fraction of the frame, min to max (median in camera pixels) |
| --- | --- | --- | --- | --- |
| centre | 0.303 to 0.361 | 0.317 to 0.460 | 0.293 to 0.393 (850) | 0.076 to 0.095 (199) |
| left | 0.072 to 0.347 | 0.372 to 0.546 | 0.320 to 0.383 (855) | 0.073 to 0.094 (203) |
| right | 0.078 to 0.082 | 0.531 to 0.535 | 0.310 to 0.350 (852) | 0.075 to 0.091 (187) |
| up | 0.286 to 0.316 | 0.218 to 0.284 | 0.265 to 0.321 (770) | 0.074 to 0.089 (198) |
| down | 0.284 to 0.365 | 0.243 to 0.807 | 0.229 to 0.334 (620) | 0.074 to 0.123 (244) |
| out_of_view | 0.320 to 0.335 | 0.794 to 0.805 | 0.240 to 0.266 (608) | 0.091 to 0.127 (228) |

By the coordinator's arithmetic from the region, it spans 0.03 to 0.67 of
the upright frame across from the left (its exported y1 and y0 sides) and
0.07 to 0.93 down from the top (its exported x0 and x1 sides).

What the strings show, place by place, as reported. The summary gives
medians and ranges per interval, not each frame's box, so which frame lay
where is not in the record beyond what follows.

- **Centre:** the bottle in 18 of 20 frames, all but frames 1 and 5; boxes
  at no side of the region.
- **Left:** found in frames 1 to 5, in none of frames 6 to 9, and in every
  frame from 10 to the interval's end (11 frames). The interval's boxes run
  from 0.347 across, by the centre place's (median 0.353), to 0.072, with
  the median at 0.081; 7 boxes lie within 0.01 of the region's upright left
  side, none at it.
- **Right:** found in frames 1 to 3 only, with box centres 0.078 to 0.082
  across and 0.531 to 0.535 down, where the left place's boxes were (median
  0.081 across, 0.536 down); 2 of the 3 lie within 0.01 of the region's
  upright left side. In the following seventeen frames there is no bottle
  box.
- **Up:** none in frames 1 to 5, then the bottle in every frame from 6 to
  the end (15 frames); one box at the region's upright top side, two within
  0.01 of it.
- **Down:** found in frames 1 to 3, in none of frames 4 and 5, and in every
  frame from 6 to the end (15 frames). The interval's highest box centre,
  0.243 down from the top, is by the up place's (median 0.247); the median is
  0.803. Six boxes lie at the region's upright bottom side and 13 within 0.01
  of it, and the boxes are shorter than at the other places (median 0.252 of
  the frame along the upright height, against 0.312 to 0.347; 88 pixels at the
  detector's input, against 109 to 121); out_of_view's five boxes, 0.247 and
  86 pixels.
- **Out of view:** found in frames 1 to 5, with centres 0.794 to 0.805 down
  from the top, the down place's, one at the region's upright bottom side
  and all five within 0.01 of it; then no bottle in the 44 frames to the end
  of the run.

## The owner's answers afterwards (in by about 13:30:11)

By dialog in the Frame manager's session, in the card's words; the labels
the owner picked, with a free answer possible. The Frame manager has one
time for the six answers, about 13:30:11, not each answer's time; the
choices offered are given only where shown.

- "During the run and the ten seconds after it, did the passthrough stay as
  it was (no freeze, black, grey, green, colour change or judder)?": "Yes,
  it stayed as it was".
- "During the run and the watch, did tracking stay normal?": "Yes, tracking
  stayed normal".
- "Did you see the white service light on the headset?": "I could not see
  it".
- "About how far from your face was the bottle?": "About an arm's length"
  (the choices "About half a metre", "A little more than half a metre",
  "About an arm's length", "Less than half a metre").
- "Did you hold it the same way at each place?": "Mostly, with small
  differences" (the choices "Yes, the same way each time", that one, and
  "No, it varied"); no detail typed.
- "Did you press Stop, or wait until the run ended by itself?": "Waited
  until it ended by itself".

The Frame manager reported nothing in the run that departed from the card,
and two notes on how it did things: the briefing, the notice and the page's
lines were shown to the owner in the dialog beside each choice, since the
owner had not been reading the chat text; and the "after" load and heat
were read 70 s after the window closed, once the questions were answered:
by its corrections, with the headset off (standby from 13:29:16), and the
82 °C reading 100 s after the camera run ended.

## Compared with E105

[E105](e105.md) is the positions run of 2026-11-28 through
`0.25,0.25,0.75,0.75` turned 90. Only figures E105 gives.

| Place | E105: frames with the bottle | E105: windows | E114: frames with the bottle | E114: windows |
| --- | --- | --- | --- | --- |
| centre | 14 of 20 | 4 of 4 | 18 of 20 | 4 of 4 |
| left | 1 of 20 | 1 of 4 | 16 of 20 | 4 of 4 |
| right | 14 of 20 | 4 of 4 | 3 of 20 | 1 of 4 |
| up | 7 of 20 | 2 of 4 | 15 of 20 | 3 of 4 |
| down | 1 of 20 | 1 of 4 | 18 of 20 | 4 of 4 |
| out of view | 0 of 23 | 0 of 4 | 5 of 49 | 1 of 9 |
| five places, windows | 12 of 20 (0.6) | | 16 of 20 (0.8, the report's coverage) | |

- **The centre hold:** E105's median box centre upright (0.32, 0.55) across
  and down, the box 0.35 by 0.09; here (0.353, 0.381), 0.345 by 0.081
  (medians, over all 18 frames with the bottle; E105's over its 14 steady
  frames). E105's right hold, its 12 steady frames: (0.63, 0.48) upright.
- **The region:** E105's spans 0.25 to 0.75 of the upright frame both across
  and down; this one 0.03 to 0.67 across and 0.07 to 0.93 down (the
  coordinator's arithmetic from both regions), so it reaches further to the
  upright left, top and bottom and less far to the upright right.
- **What else differs:** the build (4aad81a then, 357b45b now) and the
  platform (SteamOS 0.5.10 and boot `90650a6e` then; SteamOS
  20261201.6121205 and boot `ca8b1f76` now, on the camera service
  `f8011c83…`); the end (Stop after the last step, 124 frames, 24.757 s,
  exit 1 then; ended by itself, 150 frames, 29.962 s, exit 0 now); the watch
  (30 s, 41.8 s then; 10 s, 11.687 s now); release to Start 15.2 s then,
  1,868 ms now (counted from when the window noticed the release); beside
  the run an observe-only presence watcher then,
  nothing now; the no-screen briefing not given then, given now; the
  distance not recorded then, "About an arm's length" by the owner now; the
  bottle a brown glass soda bottle then, while this record does not name the
  bottle used (the card asked for the brown glass bottle of 2026-11-28); and
  the day. Timings then: inference p50 33.8, p95 35.6, max 64.7 ms,
  processing p95 43.5 ms, input age p95 23.0 ms. Labels then `bottle`,
  `cat`, `pottedplant`.

## What this record shows

As reported, once:

- Through `0.07,0.33,0.93,0.97` turned 90 the detector found the bottle in 18
  of the centre interval's 20 frames; in the left interval in every frame from
  frame 10 to its end (11 frames, after 5 at its start and 4 without); in the
  up interval in every frame from frame 6 (15 frames); and in the down
  interval in every frame from frame 6 (15 frames, after 3 at its start and 2
  without). These are counts of one run, not rates.
- In the right interval (from the window's right mark) it found the bottle in
  its first three frames only, their boxes where the left interval's boxes
  were, and in none of the seventeen after.
- At the left place boxes lie within 0.01 of the region's upright left side
  (7 boxes); at the up place 1 box lies at its upright top side and 2 within
  0.01 of it; at the down place boxes lie at the region's upright bottom side
  (6, and 13 within 0.01), and the box there is shorter than at the other
  places (88 pixels long at the detector's input, median).
- In the out_of_view interval, from the window's mark to the end, no bottle
  was found in the last 44 frames; its first 5 frames had boxes at the down
  place's position.
- The timings: inference p95 41.314 ms and processing p95 51.688 ms, input
  age at most 34.429 ms.
- The run ended by itself at its frame bound, with nothing displayed, no
  image saved and no pixel in the report; passthrough was unchanged by the
  owner's answer and the window's observation (`passthrough_after`
  `unchanged`), and tracking normal by the owner's answer; vrserver 2273 and
  vrcompositor 2394 and the boot were the same before and after.

## What it does not show

- Where the bottle was in the right interval's seventeen frames without it:
  outside the region, or inside it and not found; nor, for its first three,
  whether it had yet left the left place. The record cannot tell; the report
  keeps no detection below the threshold.
- Which frame's box lay where, beyond the interval's medians and ranges: the
  summary gives no per-frame positions.
- How the five places relate to the panel's drawn targets of the alignment
  step and the 60-second run: the positions script's places are dots in a
  desktop window, not targets on the panel.
- A rate for a 60-second hold, or anything of row G10's 90 %.
- Anything displayed.
- Anything about another distance than the owner's "About an arm's length",
  or another bottle.
- Whether the bottle was at the distance the briefing asked for (as far as
  in the 10-second check, "about half a metre, or a little more"): the
  owner's answer was "About an arm's length", and the record has no measured
  distance.
- What the journal lines around the run mean (the kernel, ISP offset, drop
  and not-in-sync lines, the warning with 25 suppressed repeats, the fan
  controller's warnings): the Frame manager draws nothing from them, and
  neither does this record.

## What it means for the route

Which region and which of B4's solutions the camera steps use is decision 12
of [Stable version 1](../live-capture.md#stable-version-1), the owner's; asked
on 2026-12-06 by dialog in the coordinator's session (answered by 12:27 EST),
the owner chose "Decide after larger-part run (Recommended)" (the other
choices "(1) The written procedure" and "(2) The panel's footprint"). The
coordinator proposes the sitting's region to the owner on this record, as the
scope row says. This record gives that proposal three facts: in the right
interval the bottle was found only in its first three frames, with boxes where
the left interval's were, and where it was in the seventeen frames after
(outside the region, or inside it and not found) is not known; boxes lay at or
within 0.01 of the region's upright left side in the left and right intervals,
its upright top in the up interval, and its upright bottom in the down and
out_of_view intervals; and in the down interval the box was shorter at the
detector's input than in the other places' intervals. No region is proposed
here, and decision 12 stays the owner's, to be asked again with this result.
No row is accepted and no gate opens.
