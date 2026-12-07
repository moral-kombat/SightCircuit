# Preparation sitting: what each block prints when all is well

From the cloud rehearsal of 2026-12-07 (03:12 to 03:40 UTC) of every block of the card as issued, on a copy of the checkout at main 779f0e7 (the issued commit; the earlier rehearsals of 2026-12-06 at ca02d42 are kept in expected-output-ca02d42.md), with
the fake-backend helper standing in for the camera and an offscreen window. Each item says what was seen in the cloud;
**[Frame]** marks what will differ on the headset, and **[not known]** what nothing has shown yet. Times are cloud
times on a 4-core x86_64 container, not Frame figures. No pixels anywhere: every report holds counts, labels, scores,
boxes, timings and format metadata.

`<COMMIT>` and `<COMMIT_SHORT>` below are `779f0e76767c9c8f356990fae70d338829fa856e` and `779f0e7`, as filled in the card.

## Every camera run: the journal's passthrough lines

`SINCE="…"; journalctl --no-pager -o short-iso --since "$SINCE" | grep -E '…'`
- Cloud (the time filled in): only "No journal files were found." on standard error, exit 1. With the letters left in:
  "Failed to parse timestamp: YYYY-MM-DD HH:MM:SS", exit 1.
- [Frame] nothing and exit 1 when no such line; otherwise the lines with their times. [not known] which lines come.

## Part 0

`ps -o pid=,lstart=,comm= -C vrserver,vrcompositor,CameraControl`
- Cloud: nothing printed, exit 1 (no SteamVR).
- [Frame] three lines: process id, start time and name of vrserver, vrcompositor and CameraControl. [not known]
  whether `ps -C` finds them under these names; if not, the reading as on 2026-12-06.

## Part A

A2. Three lines: `main`, the full commit, `clean`.
- [Frame] the commit is `357b45b67ee69d30ab491575d555455eddaaaf89`.

A3. Not rehearsable in the cloud (it writes to git). Read from git's behaviour and the history:
- On standard error from the fetch: `From https://github.com/moral-kombat/SightCircuit`, ` * branch main ->
  FETCH_HEAD`, and a line `357b45b..xxxxxxx  main -> origin/main` (the hash pair is GitHub's main at the time).
- From the fast-forward: `Updating 357b45b..<COMMIT_SHORT>`, `Fast-forward`, a list of some 40 or more changed files
  with `+`/`-` bars, a line `N files changed, …`, perhaps `create mode …` lines.
- Then the full `<COMMIT>` and `at the named commit, clean`. Only that last line decides.

A4, SDK helper (not rehearsable in the cloud; read from the build script), between two times (`HH:MM:SS`):
- `SDK verified: source_revision 536217eb…, agreement_version <date>; headers match the vendored copies.`
- `Built …/artifacts/camera-helper/sightcircuit-camera-helper (ignored artifacts/). Report: …/artifacts/camera-helper/build-report.json.`
- `Reminder (agreement section 2): … never commit, upload or share the linked binary or the Client Library.`
- `sdk helper exit 0`. [Frame] its duration is in no report: write down the times.

A4, the OpenVR copy (read only): one line `0924064316de3effbcd1acf1e309182a2deb1c05` (ran read-only on the original
checkout's cache; the rehearsal's git stand-in cannot answer it).

A4, the four other builds, one line each, in this order (cloud at 779f0e7: 8, 11, 8 and 1 s, 28 s in all), each
between a start and an end time:
```
21:44:52
Built the fake-backend camera helper in …/artifacts/camera-helper-fake. No camera was touched and the Client Library was not used.
fake helper exit 0
21:44:59
21:44:59
Building sightcircuit-overlay-bridge against OpenVR 0924064316de3effbcd1acf1e309182a2deb1c05.
Built: …/artifacts/overlay-bridge/sightcircuit-overlay-bridge
Validation check (no VR, nothing shown): artifacts/overlay-bridge/sightcircuit-overlay-bridge --validate-stdin < /dev/null
bridge exit 0
21:45:10
21:45:10
Building sightcircuit-presence-watcher against OpenVR 0924064316de3effbcd1acf1e309182a2deb1c05.
Built: …/artifacts/presence-watcher/sightcircuit-presence-watcher
Offline check: artifacts/presence-watcher/sightcircuit-presence-watcher --describe (no SteamVR call)
watcher exit 0
21:45:17
21:45:17
Built read-only reader and synthetic fixture in …/artifacts/shm-reader. No producer was started.
shm reader exit 0
21:45:19
```
(The "Validation check" and "Offline check" lines are only printed reminders; nothing runs them.) [Frame] the
builds' times are unmeasured.

A4, checksums: six lines `<sha256>  artifacts/…`, in the order camera-helper, camera-helper-fake, overlay-bridge,
presence-watcher, shm-reader, shm-fixture.
- [Frame] all values differ from the cloud's. In the cloud a rebuild in place gave the same checksums again (earlier
  rehearsal). At 779f0e7 the bridge's sources changed since 357b45b (row L28), so its checksum must differ from
  `f0d4ee72…d39f`; the helper's sources changed too (row L29) and it records the commit, so it differs from
  `d92eebc8…37c7`; the watcher's and shm reader's sources did not change and embed no commit, so the watcher is expected
  (not required) to stay `ebacd7e9…2222`.

A5. Five lines:
- one JSON line from the helper: `"backend":"sdk"` [Frame] (cloud: `fake`), `"build_commit":"<COMMIT>"`,
  `"build_dirty":false`, `"sdk_release"` naming source revision 536217eb… [Frame] (cloud: `null`),
  `"contract_digest":"947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b"` (unless `<CONTRACT_DIGEST>`
  says otherwise), `pixels_read`, `images_saved`, `controls_written`, `led_written` false;
- one JSON line from the watcher, `"event":"describe"`, `"tool":"sightcircuit-presence-watcher"`,
  `"camera_data_read":false`, `"starts_steamvr":false`, `"overlay_created":false`, seven signals; only its two clock
  fields change between runs;
- `query-gpu exit 0`, then the byte count and the SHA-256 followed by `  -` (cloud: `2931` and
  `e899d4fa567e69106636e7338eb7a2b1841f7a882a6e4eaf4cc3014acb696629  -`, the fake helper's). [Frame] `6297` and
  `bf0afb95…7183` if unchanged since 2026-11-28. The file stays in `~/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json`.
  At 779f0e7 the cloud printed exactly the bytes it printed at ca02d42 (2931, e899d4fa…), so L29's helper change (notice
  words, shader cache off) does not alter the record; no `mesa_shader_cache` was written by the query.

A6. Seven lines, each `HH:MM:SS tests.<module> exit 0: Ran N tests in X s OK` (with `nice -n 10 taskset -c 0,1`:
cloud total 281 s at 779f0e7, 247 s at ca02d42; the outputs go to `~/acceptance-sitting/offline-<COMMIT_SHORT>-tests.<module>.txt`):
- test_coredump 16 (8 s), test_camera_export 32 (39 s), test_presence_watcher_native 17 (14 s), test_scope_record 99,
  test_fixed_hud_runtime 35 (117 s), test_hud_box_panel 33 (6 s), test_camera_guide 133 (93 s).
- During test_camera_export a `mesa_shader_cache` directory (25 files: an index, a marker and 23 small compiled shaders) appeared in the rehearsal's
  home folder, most likely from the GPU strategy test program the test builds and runs under the real home
  (tests/fixtures/camera_gpu_strategy_fixture.cpp); not from the helper: none existed after A5's `--query-gpu`, and
  B2's `gpu_convert` run added nothing. On the Frame the same may happen in the Frame manager's home (Turnip).
- In the cloud test_scope_record printed `exit 1: Ran 99 tests … FAILED (errors=96)`: the rehearsal's git stand-in refuses
  the `git init` its tests need; this also shows that the block reports a module's own exit code (an earlier form,
  `echo "$(date +%T) … $?"`, would have printed 0).
- [Frame] `OK (skipped=4)` for test_camera_export as on 2026-12-06 is fine; test_scope_record could not be run as a
  real test in the cloud (it builds git repositories), so its result on the Frame is the first at this commit; on
  2026-12-06 the seven took 7 minutes on the Frame.

A7. A JSON block, then `write exit 0`, then a second JSON block, then `verify exit 0`:
```
{
  "commit": "<COMMIT>",
  "dirty": false,
  "groups": [ "agent", "assets", "bridge", "camera_hud", "modules", "native_sources", "scripts" ],
  "manifest": "artifacts/camera-hud/checkpoint-manifest.json",
  "manifest_sha256": "<64 hex>",
  "problems": [],
  "scope": "Pins software identity only (…); not device, Frame, physical-display or qualification evidence",
  "status": "written"
}
write exit 0
{
  "commit": "<COMMIT>",
  "differences": [],
  "exit_code": 0,
  "groups": [ … the same seven … ],
  "manifest": "artifacts/camera-hud/checkpoint-manifest.json",
  "manifest_sha256": "<the same 64 hex>",
  "report_kind": "checkpoint_manifest_verification",
  "scope": "…",
  "status": "verified"
}
verify exit 0
```
(the groups print one per line). If the old manifest's new name is already taken: only `write exit 1`, then the
verify of the existing manifest. Afterwards `artifacts/camera-hud/` holds `checkpoint-manifest.json` and
`checkpoint-manifest-357b45b.json`.

A8. Six lines `Verified cached fixture: darknet-dog.jpg` (person, horses, giraffe, eagle, kite), a 24-line table
starting `mobilenet-ssd  present 7/9 …` and `yolox-nano  present 12/12 …`, then `fetch exit 0` (cloud 1.3 s). The
table is not needed.

A9. Three lines (cloud 108 s, load 1.7 to 1.2):
```
validate exit 0
  "status": "validated",
  "schema_version": 9,
```
(9 at 779f0e7, as at ca02d42). The file holds 13 parts, each `"ok": true`, and `"camera_opened": false` (checked by
key at 779f0e7; cloud 108 s). [Frame] 107 s on 2026-12-03.

## Part B

Before B1: two lines, the full commit of the build in place and `<sha256>  artifacts/camera-helper/sightcircuit-camera-helper`
(cloud: 779f0e7… and the stand-in's checksum). [Frame] the helper checksum A4 reported (on 357b45b `d92eebc8…37c7`).

B1, the probe (cloud 2 s from paste to prompt):
```
sightcircuit-camera-helper --probe-frames: activates this client's frame reader … Metadata only; no images are read; this helper writes no file except one empty lock file; anything you redirect … Watch passthrough during the run and for at least 10 seconds afterwards.
Type yes to continue: yes
Saved …/artifacts/camera-probe/phase-b-XXXXXX
```
The first line is the card's quoted notice, byte for byte (one long line; at 779f0e7 it says "writes no file except one
empty lock file", a helper built before says "writes no file"). After it the runtime directory held only
`sightcircuit-camera-helper.lock` (empty). The run directory holds build-report.json,
describe.json, ended.txt, exit-code.txt (`0`), probe.ndjson, revision.txt, started.txt. probe.ndjson: 1 hello, 2
controls (start, end), 10 frame_set, 1 final record with `outcome ok`, `exit_code 0`, `cleanup_ok true`, `passes 10`,
`frame_sets 10`, `format_changed false`, reader activated and deactivated true, `pixels_read`, `images_saved`,
`controls_written`, `led_written` false; hello `core_limit_zero` and `not_dumpable` true.
- [Frame] the format signature (2 cameras, nv12_ubwc, 2464 x 2464, the plane layout), the controls `digest`
  (273bb3fd…7f22), `red_recording_led_enabled` 0 and the calibration (4,181 B, 8d009df9…8f8b) as on 2026-12-06; the
  cloud's are the fake's.

B2, the 10-second check (cloud 10.5 s from `yes` to prompt):
```
sightcircuit-camera-helper --export-frames: activates this client's frame reader … Type yes to continue.
Bounds: 50 frames, 10 seconds, 5 frames a second, cameras 0.
Type yes to continue: yes
{
  "report_kind": "camera_recognition",
  "schema_version": 5,
  "mode": "recognize",
  "status": "recognized",
  …   (about 3,450 lines)
}
check exit 0
```
In the report: `status recognized`, no `reason`, `exit_code 0`, `frames_received` and `frames_processed` 50,
`helper_end.reason max_frames`, `capture.helper_exit_code 0`, `cleanup_ok`, `core_limit_zero`, `not_dumpable` true,
`images_saved`, `pixels_in_report`, `display_started`, `overlay_requested` false, `prime_ms` a number (1.0 ms in the
cloud), the wait for the first frame `first_frame.monotonic_ns - run_started.monotonic_ns` (cloud: 257 ms on
`cpu_linear`, 318 ms in a second run on `gpu_convert` with the shader cache off; no shader cache file was written by
that run), `capture.contract_digest` checkout and helper both 947f2ce1…083b, `capture.stream.ready.build.build_commit`
`<COMMIT>` and `capture.stream.ready.build.build_dirty` false (these two are inside `capture.stream.ready.build`, not
at the top). With the name already taken: only `check exit 1`, at once.
- [Frame] `capture.stream.ready.backend sdk` and `pixel_path gpu_convert` (cloud: `fake`, `cpu_linear`); the bottle
  frames and labels are the camera's (cloud: from the synthetic scene). [not known] the first-frame wait on the Frame
  with the shader cache off (the cost the owner was told this sitting shows).

## Part C

Preparation:
- tree: the full commit of the build in place, `clean`
- digest: `positions_summary.py: OK`, `check exit 0`
- names: `names free`
- environment: `DISPLAY=<the display> XDG_RUNTIME_DIR=<the user's runtime directory> QT_QPA_PLATFORM=unset`, then
  `700 <user name>` [Frame values as on 2026-12-06]
- helper: one line `<sha256>  artifacts/camera-helper/sightcircuit-camera-helper`, equal to A4's

While the window is open, `pgrep -c -f -- '--export-frames'` (779f0e7, sampled every 1 s, release at 15 s): `0` from
the window's opening to the Start click, `1` from about 1 s after the release (when the driver clicked Start) to the
run's end, `0` again in the watch and after. [Frame] with the SDK helper: not run; the helper is launched with
`--export-frames` in its arguments (read, sightcircuit/sources/camera_helper.py:75, :179).

The window (cloud: release 15 s after the window opened; Start possible 1.25 s after the release):
1. "Before we start" / "What do you see in the headset right now?" with Colour, stable / Something else (both off
   for about 1.2 s).
2. "What will happen": "This run takes about 30 seconds. No click is needed after Start." / "The screen shows where to
   hold the bottle: centre, left, right, up, down, each for about 4 seconds." / "Then it asks you to take the bottle
   out of view." with Next (on after about 1.2 s).
3. "Please read": the export notice (B2's without "Type yes to continue."), "At most 30 seconds and 150 frames, 5
   frames a second, the left camera.", "Looking for: bottle. Guide: positions.", "The report will be saved to:
   artifacts/camera/full-height-positions-01.json", "Clicking Start starts this one run. It is a start, not an
   approval: the run was approved before this window was opened.", "Have the bottle in your hand when you click
   Start.", "Start is off until the Frame manager says go. Please wait"; Start off, Cancel on after about 1.2 s.
4. After the release: "The Frame manager has said go. You can start in 2 s", "… in 1 s", "… You can start now";
   Start on.
5. The run, "Step N of 6" and "Time left: 30 s" counting down: "Starting the camera reader. Please wait" (0.38 s in the
   cloud) / "Hold the bottle in the centre of your view" / "to your left" / "to your right" / "up high" / "down low"
   (4.05 s each) / "Take the bottle out of view" (3 s) / "That is all. The run ends by itself" (about 6.7 s). Stop on
   from about 1.2 s into the run. Run end about 30.2 s after Start.
6. The watch: "Watch the passthrough" / "Look around. Is the view through the headset the same as before the run?" /
   a count from 10 / "Keep watching. "Passthrough unchanged" can be chosen when the count reaches 0"; "Something
   changed" on after about 1.2 s; at 0 "The watch is over. Choose one".
7. "Result": "The run finished on its bound." / "150 frames were looked at." / "bottle seen in N of 20 seconds while it
   was held in view." / five lines "centre: bottle in N of 20 frames; in the image: down N." (left, right, up, down) /
   "Image sides are the camera image's as exported, which may not be yours." / "Detection time, 95th percentile: N
   ms." / "Report saved to: artifacts/camera/full-height-positions-01.json" / "You can close in 3 s"; Close on after
   3 s.
8. The run terminal: the report (about 9,700 lines), then `window exit 0`. Cloud total 60 s from the window block to
   the prompt.

The summary (280 lines; the head and tail):
```
== the file
size_bytes: …
sha256: …
== the run
report_kind: camera_recognition
schema_version: 5
status: recognized
reason: <absent>
exit_code: 0
…
frames_processed: 150
…
helper_end.reason: max_frames
capture.helper_exit_code: 0
…
capture.stream.ready.backend: sdk                       [Frame; cloud: fake]
capture.stream.ready.pixel_path: gpu_convert            [Frame; cloud: cpu_linear]
capture.stream.ready.build.build_commit: <COMMIT>
capture.stream.ready.build.build_dirty: false
presence_watch.requested: false
== the view and the detector
view.region: 0.0,0.33,1.0,0.97
view.rotation: 90
view.crop_native_xyxy: 0,813,2464,2390                  [Frame; cloud: 0,11,62,31]
view.resized_size: 960,614                              [Frame; cloud: 62,20]
…
guide.script: positions
guide.ended_by: helper
guide.watch: held
guide.observations.passthrough_after: unchanged
guide.steps_not_reached: none
step 1: centre, reached true, mark 1   … step 6: out_of_view, reached true, mark 6
== the marks' intervals
frames before the first mark: 1, with the target: 0
-- interval 1: centre
   frames placed here by acquire time: 20, with the target: N (the same as the report's own counts and label: true)
   …   (left, right, up, down about 20 frames each; out_of_view about 48)
all frames placed: 150, with the target: N (the same as the report's own totals: true)
…
== read
every interval placed and every count, label and total the same as the report's own: true
summary exit 0
```
Then the removal prints nothing.

How other ends look (cloud):
- Stop pressed (also after the starting screen's 'If this does not change, click Stop and tell the Frame manager'):
  the watch still runs; result "The run was stopped." and "Steps not reached: …"; `window exit 1`;
  summary `status: stopped`, `reason: stop_requested`, `guide.ended_by: stop_button`, steps not reached listed,
  **summary exit 0** (read, but not complete by the rule).
- Ctrl-C during the run: the window is gone at once; `window exit 130`; summary `status: cancelled`, `reason: signal`,
  `guide.ended_by: signal`, `passthrough_after: null`, summary exit 0.
- Cancel on "Please read": result "Not started. Nothing was launched."; `window exit 1`; summary `status: error`,
  `reason: confirmation_declined`, `guide.ended_by: cancel_button`, "no interval placed: …", summary exit 3.
- Ctrl-C before the release: `window exit 1`; `guide.ended_by: signal`; summary exit 3.
- The hold ran out (10 minutes): result "Not started: the Frame manager did not say go in time. Nothing was launched.
  Tell the Frame manager."; `guide.ended_by: start_hold_timeout`; summary exit 3.
- "Something else" on the first page: `guide.ended_by: not_started`, `reason: starting_state_not_stable`; summary
  exit 3.
- Refusal before any window: about 215 lines at once, among them `"status": "error"`, a `"reason"` (for example
  `report_path_refused`) and an `"error"` line; `window exit 1`.

The rule line, from the interval lines (examples from the cloud's cases; complete also needs F at least 19 in centre,
up and down):
- "Region by the rule: full height (complete; centre 17 of 20, up 13 of 20, down 16 of 21)"
- "Region by the rule: drafted (centre 8 of 20)"; the 779f0e7 rehearsal's own run: centre 8 of 21, up 7 of 21, down 8 of
  20 (fake scene), complete, so drafted
- "Region by the rule: drafted (not complete: ended by stop_button)"

## Part D

Preparation: tree and `clean`; `canary_check_summary.py: OK`, `check exit 0`; `names free`; the environment and the
helper line as in Part C. The summary command is typed with `<REGION_D>` from the coordinator's answer and SCHEMA 5
(779f0e7): `… canary_check_summary.py 0.00,0.33,1.00,0.97 5 artifacts/camera/monitor-canary-01.json` (rehearsed through
the full-height region; through the drafted region at ca02d42).

The window (cloud: release 15 s after opening):
1. As Part C's first page.
2. "What will happen": "This run takes about 30 seconds. No click is needed after Start." / "The headset shows a
   picture of horses. First keep your hands down and look at it, about 14 seconds." / "When the screen says so, show
   the cameras the real copy of the picture, straight ahead of you, for about 10 seconds. Keep the headset on." (the
   card's wearer words say what these mean here; at 357b45b the old "hold the printed copy" words stand).
3. "Please read": the same notice and bounds line as Part C, "Looking for: horse. Guide: canary.", "The report will be
   saved to: artifacts/camera/monitor-canary-01.json", the start sentence, "Keep the real copy of the picture out of the
   cameras' view when you click Start.", "Start is off until the Frame manager says go. Please wait".
4. After the release, the same count to "You can start now".
5. The run, "Step 1 of 2": "Starting the camera reader. Please wait" (0.45 s in the cloud), then "Keep your hands down
   and look straight ahead at the picture. Do not show the real copy yet" (the out_of_view mark, 0.49 s after Start);
   "Step 2 of 2" at 14.5 s: "Now show the cameras the real copy of the picture, straight ahead of you, and keep it
   there" (the in_view mark); at 24.6 s "That is all. The run ends by itself"; run end about 30 s after Start.
   - [not known] how long the reader takes to be ready on the Frame; if it is late, "There is not enough time left
     for the next step. The run ends by itself" may appear (not seen in the cloud).
6. The watch as in Part C.
7. "Result": "The run finished on its bound." / "150 frames were looked at." / "horse seen in N of 15 seconds while it
   was held in view." / "in_view: horse in N of 79 frames." / "Detection time, 95th percentile: N ms." / "Report saved
   to: artifacts/camera/monitor-canary-01.json"; Close after 3 s.
8. The run terminal: the report (about 8,900 lines through full height), `window exit 0`. Cloud total 60 s.

The summary (92 lines). The parts that decide:
```
status: recognized
reason: <absent>
exit_code: 0
…
helper_end.reason: max_frames
…
view.region: 0.07,0.33,0.93,0.97                (or 0.0,0.33,1.0,0.97)
view.rotation: 90
view.crop_native_xyxy: 172,813,2292,2390        [Frame; full height 0,813,2464,2390; cloud 4,11,58,31]
view.resized_size: 960,714                      [Frame; full height 960,614; cloud 54,20]
target_label: horse
…
guide.script: canary
guide.ended_by: helper
guide.watch: held
guide.observations.passthrough_after: unchanged
guide.steps_not_reached: none
reader ready after the Start click, ms: …       (cloud 450 at 779f0e7)
== the mark
in_view mark: present
in_view mark after the Start click, ms: …       (cloud 14,537 through full height at 779f0e7)
== the counts
frames before the mark: 71, with a horse: 0     (about 70)
frames from the mark on: 79, with a horse: N    (about 75 to 80)
first frame from the mark on with a horse: frame … of the run, frame … from the mark, … ms after the mark   (or "none")
…
other labels at or above the threshold, before the mark: …   [Frame: tvmonitor likely]
== agreement with the report's own counts
all frames: 150, with a horse: N (the same as the report's own totals: true)
the report's own in_view interval: frames 79, with a horse N (the same as from the mark on: true)
== read
no horse before the mark: yes
at least five horse frames from the mark on: yes
the mark present and every count the same as the report's own: true
summary exit 0
```
What the last lines read in each case (cloud):
- shown at the cue: "yes", "yes", true; exit 0 (the check passes);
- shown early: "no horse before the mark: no" (and a line "first frame before the mark with a horse: frame N of the
  run"); exit 0;
- never shown, or fewer than five frames: "yes", "no", true; exit 0 (the repeat's condition);
- the window ended before Start (Cancel, Ctrl-C): "the window ended before Start: no frame was read and there is no
  mark"; exit 3; `window exit 1`;
- stopped before the second cue: "in_view mark: absent", "…every count the same as the report's own: false"; exit 3;
- a report of another script (a positions report given by mistake): "not the run the card names: guide.script is
  positions; target_label is bottle"; exit 2;
- wrong region or schema on the command line: "not the run the card names: view.region is …" (or
  `schema_version is …`); exit 2. A region typed `0.00,0.33,1.00,0.97` matches a report's `0.0,0.33,1.0,0.97`.

Then the removal prints nothing.

[not known] whether the headset's camera names the monitor's picture `horse` at 0.50 m from a desk monitor of up to
24 inches, or at the repeat's nearer distance (0.8 × W, about 0.36 m on a 24-inch screen, untried with the headset's
camera), and how the monitor lighting up looks to the wearer and the camera; nothing about the monitor has run anywhere.

The issued card's own run in the cloud (2026-12-07 03:37, full-height region, release at 15 s): `window exit 0` after
8,931 lines; summary 92 lines, 71 / 0 before the mark, 79 / 0 from it, "yes", "no", true, `summary exit 0`; doctored
copies (horses from the 1st frame after the mark: "yes", "yes"; 8 frames before it: "no", "yes"), all exit 0; the
drafted region typed on this report: exit 2 "not the run the card names: view.region is 0.0,0.33,1.0,0.97". The removal
printed nothing. The summary script is unchanged (SHA-256 a86adefb…8693).
