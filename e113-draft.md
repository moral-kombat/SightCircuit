# E113: Camera checks on Frame after the camera service restarted, the probe read ten frame sets in the format of 2026-11-28 and the 10-second check processed 50 of 50 frames

[Status and compatibility anchor](../status.md#e113-camera-checks-on-frame-after-the-camera-service-restarted-the-probe-read-ten-frame-sets-in-the-format-of-2026-11-28-and-the-10-second-check-processed-50-of-50-frames)

Device report, 2026-12-06 12:57 to 13:24 EST (the preparation 12:57 to 13:05,
the probe 13:17:58 to 13:18:01, the recognition check 13:21:04 to 13:21:14, the
owner's last answer about 13:22:05, the state after them 13:23:27 to 13:23:51),
recorded by the coordinator from the Frame project manager's reports of that
day: the preparation, the two openings of the Arcturus application, the two
checks, and the state right after them. The Frame manager checked the
published entry against its records on 2026-12-06; its corrections are marked
"corrected after publication". Nothing in this record was verified from
the cloud: what the software reported is the runs' saved output and logs as the
Frame manager relayed them, what the owner said is their answers as the Frame
manager wrote them down, and the readings under "Compared with 2026-11-28" and
after it are the coordinator's. It covers the two camera checks the owner
reopened on 2026-12-04, each run once with the camera on and nothing displayed,
at main 357b45b as built on the Frame on 2026-12-03: the camera probe's short
run
([Phase B](../guides/camera-probe.md#phase-b-the-reader-active-for-at-most-10-seconds-metadata-only),
`--probe-frames 10 --max-seconds 10`) and the
[10-second recognition check](../guides/camera-recognize.md#the-10-second-camera-check).
They came after the Arcturus application had been opened twice that day and the
camera service had restarted from the application's own bundle, recorded
separately as [E111](e111.md), an entry added in the same change; the Frame
manager held the checks until the coordinator had answered its records of the
two openings. It counts toward no acceptance row. By the checks' report, neither
check is to be repeated.

**Approval.** Coordinator's session, as the
[scope rows](../poc-scope.md#architecture-decisions-2026-11-07) record them.
"The camera checks after the updates of 2026-12-03 (2026-12-04)": asked whether
to reopen the camera for the two standard checks only, the owner answered "Yes,
both checks (Recommended)"; the coordinator afterwards corrected the phrase
"nothing saved but counts and timings" to the owner, in two messages, to which
the owner had not replied when the row was written: the check's report also
holds labels, scores, boxes and format metadata and the probe's output the
format, the control settings and the calibration's byte count and digest, never
the calibration itself. "The camera provider and the camera checks after a
re-install (2026-12-06)": asked how to bring the camera link back, "I re-install
it (Recommended)"; asked whether the two checks may follow in the same sitting,
"Yes, even after a crash (Recommended)"; whether that answer also covered the
provider's return without a re-install was left for the owner to confirm in the
Frame manager's session. The row's conditions for the checks: the application
closed, at least five minutes passed since, the session up and the owner seeing
passthrough as normal; each check only on the owner's word at the time. By the
reports they held: no process of the application at either start, the probe's
block started 13:17:58 against the second opening's close at 13:12:56, the same
vrserver and vrcompositor, and passthrough "Colour and steady" at 13:17:00.
Frame manager's session: at 12:57 the owner confirmed that the two camera checks
may follow in this sitting ("Yes, confirmed"), the confirmation the row left
to that session (the question's own wording is not in the reports); after the
coordinator's answer on the second opening, at 13:17:00, again ("Yes,
confirmed"), with passthrough "Colour and steady". The word for each run: "Go:
run the probe" and "Go: run the check". By the report, the correction with the
fuller list, the changed camera service and each check's notice were shown in
the dialog beside each go.

## What was tested

| Item | Reading |
| --- | --- |
| Application | Arcturus build 27155510 (feedback branch, Steam's automatic updates on, setting 0) |
| Camera service | version id `f8011c83…`, process 238694, running from the application's bundle since 12:25:10 (stopped 12:25:09.119, started 12:25:10.083; before, version id `b70c3ebb…`, process 3390, from its install folder, which no longer exists). The second opening (13:12:48 to 13:12:56) did not restart it: the same process and version id, the lease of 12:25:11.6 still held |
| Developer camera access | on, by the owner's word by dialog: "Yes, it is on" at 13:13:15, with the headset "On: colour and steady"; the report gives this one answer for both checks and no later one before the recognition check |
| Application process | none at either start, checked by the start script |
| SteamVR | vrserver 2273 and vrcompositor 2394 before, between and after the checks; boot `ca8b1f76`, no reboot |
| Platform | SteamOS 20261201.6121205; SteamVR package `r26931722+6968e2a5-1`; Mesa `27.0.0_devel+git4e819fca-2` (reading of 13:23:27 to 13:23:51) |
| Checkout | main `357b45b67ee69d30ab491575d555455eddaaaf89`, the tree clean; the helper as built on 2026-12-03 |

## Preparation (12:57 to 13:05, no camera, nothing displayed)

| Step | Result |
| --- | --- |
| Helper `--describe` | exit 0, byte-identical to the one of 2026-12-03 (`build_commit` 357b45b…, `build_dirty` false, contract digest `947f2ce1…083b`, SDK source revision 536217eb…) |
| Watcher `--describe` | exit 0, the same as the record of 2026-11-28 apart from its two clock fields |
| Helper `--query-gpu` | exit 0, 6,297 bytes, SHA-256 `bf0afb9596184e896024aa7afdfd4a8c1999adb85073e124e449894f5d997183`, byte-identical to the record of 2026-11-28. Its library notes on standard error were 2,198 bytes (1,894 bytes then); the Frame manager has not compared those lines |
| Offline modules, 12:58:18 to 13:05:16 | on the charger (94 to 96 %), two cores, one module at a time, each once: `test_coredump` 16 OK; `test_camera_export` 31 OK (4 skipped); `test_presence_watcher_native` 17 OK; `test_scope_record` 98 OK; `test_fixed_hud_runtime` 25 OK; `test_hud_box_panel` 33 OK; `test_camera_guide` 132 OK, 145 s, with `QT_QPA_PLATFORM=offscreen` set for the command |
| Tree and manifest | the tree clean at `357b45b67ee69d30ab491575d555455eddaaaf89`; `checkpoint_manifest.py --verify`: verified, differences `[]`, `62ca127f…` |
| State during it | socket present, listener CameraControl 238694; no lease line since the grant of 12:25:11.6; vrserver 2273 and vrcompositor 2394 unchanged; hottest CPU zone 52 to 68 °C |

The seventh module, `test_camera_guide`, was step 6 of the positions card,
run for that card and not for these checks.

## The probe's short run (13:17:58 to 13:18:01)

| Item | Result |
| --- | --- |
| "Before", 13:13:32 | taken 36 s after the second opening's close, before the Frame manager knew of it: `record.sh` changed only in the application's last-played stamp (12:26:05 to 13:12:55); counts stable over 15 s and the same as at 12:35 (IPE 5, colour 1/1, ownership 1, the rest 0); battery 97 %, charger online; load 2.53 1.61 1.63; hottest CPU zone 78 °C |
| "Before", 13:17:18 | `record.sh` unchanged; counts stable over 15 s (IPE 5, colour 1/1, ownership 1, the rest 0); battery 97 %, charger online; load 4.36 3.14 2.27; hottest CPU zone 88 °C; socket present, listener CameraControl 238694 |
| Times | the block started 13:17:58, not before the five minutes from the 13:12:56 close; the terminal's notice equal to the card's text; just before yes load 4.88 3.42 2.40, hottest 91 °C; `yes` typed 13:17:59.295 to 13:17:59.303; "Saved" seen 13:18:01 |
| Run directory | `phase-b-hKVvMO`; `started.txt` 18:17:58.871Z, `ended.txt` 18:18:01.106Z (UTC); exit code 0 |
| Saved output | `probe.ndjson` 21,920 bytes, SHA-256 `906201d5f19871f1195a090fb77ffeaa7ff30215df20472c64b2318ee39a7eec`; records: `hello` 1, `controls` 2, `frame_set` 10, `final` 1 |
| Final record | outcome `ok`, `exit_code` 0, `cleanup_ok` true, passes 10, `frame_sets` 10, `format_changed` false, `reader_activated` true, `reader_deactivated` true, `controls_changed_during_run` false, `pixels_read` false, `images_saved` false, `controls_written` false, `led_written` false; `outcome_counts` ok 15, every other outcome 0 |
| Hello | `protocol_version` 1, `camera_count` 2, `core_limit_zero` true, `not_dumpable` true |
| Calibration | source `eeprom`, 4,181 bytes, SHA-256 `8d009df970da5744ee56ac2ff9ed0f84f0fe0346b23ffc6ee1836ac643b88f8b`; no content read |
| Format signature | one distinct signature over the 10 frame sets: 2 cameras, each `nv12_ubwc`, 2464 x 2464, `drm_format` 0x3231564e, modifier `0x0500000000000001`, 2 planes (offset 0, size 6,348,800, stride 2,560; offset 6,348,800, size 3,215,360, stride 2,560), lens model `kb_polar_spline`, bt709 / srgb / bt601; intrinsics, kb4, texture bounds, first-camera-from-camera, pose, velocity, front-from-head and front-from-avcam0 all valid; `aux_json_size` 0 |
| Sequences | 40619, 40630, 40642, 40654, 40666, 40678, 40690, 40702, 40714, 40726: steps 11, then 12 eight times. The final record's `sequence_gaps`: count 9, the first from 40619 to 40630 at pass 2 |
| Controls | digest `273bb3fdcc2205ad9c5ebdaf17d4db69d9e8e168a0102b516a06465fbeb67f22` at start and end; `red_recording_led_enabled` 0 at start and end; every control field equal to that of 2026-11-28, by the report |
| Socket | present before and after, the same listener |
| "After", 13:18:09 | load 4.80 3.46 2.42; hottest CPU zone 92 °C |
| Owner, by dialog about 13:18:43 | passthrough during the probe and the 10 s after: "Unchanged"; red light: "Couldn't see it (wearing)" |

## The 10-second recognition check (13:21:04 to 13:21:14)

The card's command: `camera_recognize.py --allow-camera-input` with the
helper, `--seconds 10 --max-frames 50 --fps 5 --cameras 0 --region
0.19,0.33,0.83,0.97 --rotation 90 --target-label bottle --report
artifacts/camera/post-update-check-20261204.json`, behind a check that the
report name did not exist yet (the name carries the card's date).

| Item | Result |
| --- | --- |
| "Before", 13:20:07 | `record.sh` unchanged; the same counts, stable; battery 97 %; load 5.30 4.18 2.82; hottest CPU zone 95 °C; socket present |
| Notice and bounds | the terminal's export notice equal to the pinned source's text, ending "…for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step. Type yes to continue."; "Bounds: 50 frames, 10 seconds, 5 frames a second, cameras 0." |
| Times | started 13:21:04; just before yes load 6.58 4.63 3.05, hottest 88 °C; `yes` typed 13:21:04.609 to 13:21:04.617; exit marker 13:21:14 |
| Report | `artifacts/camera/post-update-check-20261204.json`, 91,280 bytes, SHA-256 `c7c52a2a142a36f8461768c843251b6baca0760a8d2030c0b475dfe1b16bbafa`, schema 4 |
| End | status `recognized`, no reason, `exit_code` 0; `frames_received` 50, `frames_processed` 50; elapsed 9.951 s |
| Helper | `helper_end.reason` `max_frames`; `capture.helper_exit_code` 0; `capture.status` `exported`, `frames_read` 50 |
| Counters | `pending_frames_replaced` 0, `stale_inputs_skipped` 0, `maximum_pending_frames` 1 |
| Safety flags | `cleanup_ok` true, `core_limit_zero` true, `not_dumpable` true; `images_saved` false, `pixels_in_report` false, `display_started` false, `overlay_requested` false |
| Detector and region | `mobilenet-ssd` (opencv-dnn, 20 classes), threshold 0.5; region 0.19,0.33,0.83,0.97, rotation 90, crop 468,813,2045,2390, resized 960 x 960 |
| The bottle | found in 16 of 50 frames, the last 16 (frames 35 to 50); none in frames 1 to 34. Per second: 0 of 6, 0 of 5, 0 of 5, 0 of 5, 0 of 5, 0 of 5, 2 of 5, 5 of 5, 5 of 5, 4 of 4. The owner, asked when they had it up: "Raised it after choosing Go". Confidence 0.940 to 0.99984, no frame scoring 1 (median 0.995 of the 16 values; the earlier report had 0.996 and 1.000, which the Frame manager corrected after its checkers compared its reports with the raw files). Boxes in the 960 x 960 space: x0 263 to 431, y0 531 to 654, x1 587 to 792, y1 655 to 746; width 297 to 374, height 85 to 156 |
| Labels seen in the run | bottle, cat, person, tvmonitor |
| Timings, ms | `inference_ms` p50 38.1, p95 51.7, max 84.2; `processing_ms` p50 47.3, p95 61.3, max 96.7; `input_age_ms` p50 18.6, p95 25.0, max 25.7 |
| Pixel path | `capture.stream.ready`: `pixel_path` `gpu_convert`, protocol 3, backend `sdk`. `pixel_path_facts`: path `gpu_convert`, device Turnip Adreno (TM) 750, `api_version` 1.4.363, `driver_version` 109457507, import `drm_format_modifier`, `import_strategy` `ycbcr_sampler` (as on 2026-11-28 by the report; the full block is in the report). `build_commit` 357b45b…, `build_dirty` false |
| Contract digest | `capture.contract_digest`: checkout and helper both `947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b`, source `describe` |
| "After", 13:21:19 | load 6.20 4.64 3.08; hottest CPU zone 97 °C; socket present, the same listener |
| Owner, by dialog about 13:22:05 | passthrough during the check and the 10 s after: "Unchanged"; red light: "Couldn't see it (wearing)" |

By the checks' report (received 13:22), no crash, no core file, nothing of
the Frame manager's left running and the tree clean after both checks; by
the Frame manager's corrections, that statement was confirmed by readings
logged just after the message, 13:23:46 to 13:23:51, not before. By the
report of 13:24, at 13:23:27 to 13:23:51: boot `ca8b1f76`; SteamOS
20261201.6121205; SteamVR package `r26931722+6968e2a5-1`; Mesa
`27.0.0_devel+git4e819fca-2`; the camera service still process 238694,
version id `f8011c83…`; no process of the application, the last-played
stamp 13:12:55 with no opening since; the socket present with CameraControl
238694 listening; the counts the same and stable over 15 s; battery 97 %,
charger online; load 4.98 4.81 3.37; hottest CPU zone 92 °C; the tree clean
at 357b45b and the manifest verified (differences `[]`, `62ca127f…`).

## LEDs and heat

The journal has no LED request line from the camera service for either
check. By the report, on 2026-11-28 the old service logged "Requested white
LED state (ok)" at each start; this build logs none, so there are no
white-light times from a log, and the owner could not see the lights while
wearing. The service's only line at each check is at the client's end:
"[StereoCalib] Stereo applied; front alignment waiting: host has supplied no
tracking-camera frames" at 13:18:01.104 and 13:21:14.715.

The Frame ran hot with the headset worn: the hottest CPU zone 88 to 97 °C
through both checks, and three fan-at-maximum warnings in the journal since
13:00.

## Journal lines around the camera runs

From the Frame manager's corrections, which say its usual counts do not
include these kinds of journal line and that it had left them out. Lines per
minute that day, as the Frame manager gives them, in four columns: kernel
"qcom-camss acb8000.isp" lines, such as "Active estimator 4, Large drop
detected. Running switch now" (camss); XRService "ISP to kernel offset has
changed … It is possible some frame times were incorrect" (ISP offset); "We
will drop" or "Large drop detected" (drop); and "not in-sync". The rows from
13:12 to 13:29 are all those the message gives for that span; minutes it does
not list are not given.

| Minute | camss | ISP offset | drop | not in-sync | What was happening (by the Frame manager) |
| --- | --- | --- | --- | --- | --- |
| 13:12 | 0 | 0 | 0 | 1 | headset on 13:12:21; application 13:12:48 to 13:12:56 |
| 13:13 | 15 | 2 | 7 | 4 | nothing of ours |
| 13:14 | 9 | 0 | 3 | 2 | nothing of ours |
| 13:17 | 0 | 0 | 0 | 1 | probe starts 13:17:59 |
| 13:18 | 27 | 8 | 21 | 4 | probe ended 13:18:01; the burst is 13:18:26 to 13:18:34 |
| 13:21 | 50 | 14 | 35 | 8 | recognition check 13:21:04 to 13:21:14 |
| 13:23 | 16 | 4 | 11 | 2 | nothing of ours (the Frame manager's preparation look-ups) |
| 13:24 | 10 | 0 | 6 | 2 | nothing of ours |
| 13:27 | 0 | 0 | 0 | 0 | window open, camera off |
| 13:28 | 46 | 7 | 24 | 4 | positions run 13:28:01 to 13:28:31 (the kernel lines 13:28:05.8 to 13:28:20.8) |
| 13:29 | 35 | 16 | 28 | 6 | window closed 13:29:00; standby 13:29:16 |

For comparison, the message gives three earlier ranges of that day with the
headset on, the old idle service and nothing of the Frame manager's running,
in the same column order: 01:35 to 01:47: 7, 2, 5, 2; 11:49 to 11:53: 2, 1,
4, 6; 11:56 to 12:04: 0, 0, 3, 3. By the Frame manager, these lines also come
without a client of its own running, but they are densest in the minutes of
the three camera runs and just after.

Three further lines, by the same message: "Large shown VIO jump" at
13:21:08.9; during the recognition check XRService switched the front
cameras' gain and re-synchronised the upper cameras; and the fan controller's
over-limit warnings, which the message says peaked at 97.1 °C during the
positions run. The owner reported passthrough unchanged and tracking normal
each time. The Frame manager: "I draw nothing from this." Nor does this
record.

## Compared with 2026-11-28

Only where [E107](e107.md) (checks 1a and 1b of that evening) gives the
figure, or, for figures E107 does not give, the probes of 2026-11-24 in
[E102](e102.md), whose format signature E107 found identical to that of
2026-11-28; E102's calibration and controls figures are compared as
figures of 2026-11-24 only. Figures said to be the same as on 2026-11-28
beyond these are the Frame manager's statements and are marked "by the
report".

- **Format signature:** equal in every field E107 and E102 give, the sequence
  step apart (below). E107: one signature, both cameras `nv12_ubwc` 2464 x
  2464, identical to 2026-11-24; E102 gives that signature's modifier
  `0x0500000000000001`, two planes, strides 2560, plane sizes 6,348,800 and
  3,215,360, `kb_polar_spline`, every validity flag true, the same as today's.
- **Hello:** E107 records `core_limit_zero` and `not_dumpable` true, as today;
  the report says today's hello is identical to that of 2026-11-28 in every
  field.
- **Calibration:** E107 does not give the digest; the report says it is the
  same as on 2026-11-28. Today's 4,181 bytes and `8d009df9…8f8b` equal the
  figures E102 gives for 2026-11-24 (equal there to E100's).
- **Controls:** E107 gives only that the digest was equal at start and end;
  the report says every control field is equal to that of 2026-11-28.
  Today's digest `273bb3fd…7f22` is the one E102 gives for 2026-11-24.
- **Sequence step:** E107: 12. Today: 11, then 12 eight times (by the report,
  on 2026-11-28 12 nine times).
- **Clock offsets:** by the Frame manager's corrections (left out of its
  earlier report), the probe's final record's `clock_offsets` differ from
  2026-11-28: host monotonic clock minus the frames' exposure timestamps
  about -5.94 s today against about -0.51 s then. Its checker notes that it
  grows roughly with uptime (about 25 parts per million). Every other
  compared field is as the Frame manager reported. This is the Frame
  manager's statement; neither E107 nor E102 is compared for it here.
- **Probe output:** `probe.ndjson` 21,856 bytes then, 21,920 bytes today.
- **Export notice:** by the report, on 2026-11-28 at abd0ef2 its watch
  sentence read "for 30 seconds afterwards"; today it ends "for at least 10
  seconds afterwards, 30 seconds on the first run of a displayed step", the
  sentence the owner approved on 2026-11-30
  ([scope](../poc-scope.md#architecture-decisions-2026-11-07), "The watch
  sentence of the helper's notices (2026-11-30)").
- **Load and heat at the starts:** E107: a load of 3.4 to 4.0 and the
  hottest CPU zone 79 to 84 °C "at the starts", given after check 1b (it
  does not say which of the load figures). Today, the first load figure 4.36
  (13:17:18) and 4.88 (just before yes) at the probe, 5.30 (13:20:07) and
  6.58 (just before yes) at the check; the hottest zone 88 and 91 °C at the
  probe, 95 and 88 °C at the check.
- **Timings at the 10-second check:** then inference p50 54.8, p95 70.1, max
  99.2 ms, processing p95 86.3 ms, input age p95 42.8 ms; today inference p50
  38.1, p95 51.7, max 84.2 ms, processing p95 61.3 ms, input age p95 25.0 ms.
  The same bounds, region, rotation and camera; E107 does not name the
  detector. The bottle was in 46 of 50 frames then and 16 of 50 today, and
  the load and heat differ, so no cause is read from the difference.

## What this record shows

As reported, and once each:

- With the camera service restarted from the application's bundle (version
  id `f8011c83…`, Arcturus build 27155510), the helper built on 2026-12-03
  connected in both checks. The probe read ten frame sets of metadata whose
  format signature the report gives as equal to that of 2026-11-28, and
  ended `ok`, exit 0, `cleanup_ok` true, the reader activated and
  deactivated, no control or LED written, no pixel read and no image saved.
  The recognition check exported 50 frames through the GPU path
  (`gpu_convert`), processed 50 of 50 and ended `recognized`, exit 0,
  `cleanup_ok` true, no image saved and no pixel in the report, nothing
  displayed. Passthrough was unchanged in both by the owner's word and the
  SteamVR processes were the same.
- The bottle was found in the last 16 frames (35 to 50), with confidence
  0.940 to 0.99984 (median 0.995), and in none of frames 1 to 34. When the
  owner raised it was not timed, so no detection rate follows from these
  counts.

## What it does not show

- A detection rate for a 10-second hold: the card asked for the bottle in
  view as on 2026-11-28, but it was raised after Go, so 16 of 50 is not
  comparable with the 46 of 50 of 2026-11-28.
- Anything through a larger region; anything displayed.
- That a later update of the application leaves the provider up.
- The white camera LED's times: no log line and no eye saw them. The red LED
  was not seen either; the controls record `red_recording_led_enabled` 0 and
  the probe's final record has `led_written` false. The check's report
  embeds the helper's own records under `capture.diagnostics.lines`: its
  final record (mode `export_frames`) has `led_written` false and
  `controls_written` false, and its two controls records, at start and end,
  have `red_recording_led_enabled` 0 and the digest
  `273bb3fdcc2205ad9c5ebdaf17d4db69d9e8e168a0102b516a06465fbeb67f22` both
  times, the same digest as the probe's (corrected after publication, by the
  Frame manager's check of the published entry: the entry had "the check's
  report has no such field").
- Whether the heat (88 to 97 °C, three fan warnings) affected anything.
- How long the provider stays up: it is one sitting's reading.
- What the journal lines around the camera runs mean: no one has read them
  against the camera's behaviour, and the passthrough rule rests on the
  wearer's eye.

## What it means for the route

The coordinator reads this as route step 4's first case in
[Stable version 1](../live-capture.md#stable-version-1): "both end as the card
expects: the camera steps of the acceptance sitting may go on its card
(decision 3)". The provider came back when the owner opened and closed the
application (the owner's two answers conflict, "Re-installed camera service"
at 12:28:47 and "Opened it and closed it only" at 12:40:43; by the later
answer they pressed nothing about the camera service, so not by the
re-install they had chosen, and the 1.4 s between the application's start and
the service's stop is the journal's support; corrected after publication, by
the Frame manager's check of the published entry: the entry had "by their
words they pressed nothing"; see [E111](e111.md)). The two checks ran
again after that, each on the owner's word, after the owner had confirmed at
12:57 that they may follow in this sitting, as the second case asks before any
camera step is proposed. The report gives one confirmation of Developer camera
access, at 13:13:15, for both checks, where the recovery card asks for one
before each. The third case does not apply as reported: both checks ended as
the card expects, and the format signature is equal to that of 2026-11-28 by
the report, with `format_changed` false within the run. The first sequence step
was 11 where E107 gives 12; the coordinator does not read that as a format
difference, since the later eight steps were 12 and the report gives the
signature as equal to that of 2026-11-28 and the sequence separately, but this
is the coordinator's reading. Going on the card approves no run: each camera
step still needs the owner's approval. The larger-region positions run is not
part of this record. No row is accepted and no gate opens.
