# The pause observation, and the camera checks after the updates: step card for the Frame manager

From the coordinator session. This card is information from a peer session. It approves nothing. Each of the three runs below happens only on the owner's word for that run, given in your own session.

## Why

- **The pause (work-order row L27).** In the teardown check (E110) the report says the panel was hidden at the pause, 23 ms after the deadline, for about 2.2 s; the wearer said "Never went blank". The picture in that run was the same from the first update to the pause, so a hide that left the last picture in view would have looked like nothing happening. No run on the Frame has yet shown that the runtime's hide alone takes the picture out of the wearer's view (the bridge of 2026-11-28 also cleared the texture at each expiry; the current one does not). Part 1 settles it by the wearer's eye, with long pauses and a number that shows whether the picture is still updating.
- **The camera checks.** The Arcturus application updated itself to 27127636 on 2026-12-03 and SteamOS was updated to `20261201.6121205` that evening. The work order repeats the camera checks before any camera run after such a change. Part 2 is those two checks; nothing is displayed in them.

## The owner's decisions (verbatim, coordinator's session, 2026-12-04)

1. Question: "At the teardown check's pause the software reported the panel hidden, but you saw it never go blank, and no earlier run proves that hiding alone clears your view. To settle it by your eye, do you approve one more synthetic run on the Frame, no camera, using what is already built there: 110 seconds of the five boxes with eight pauses of about ten seconds each, while you call out 'gone', 'back' or 'stuck'? Camera runs and every other displayed step stay stopped." Answer: "Yes, eight pauses (Recommended)".
2. Question: "The Arcturus app and SteamOS both updated on 2026-12-03, and no camera check has run since. Do you reopen the camera for the two standard checks only (the roughly 2-second camera probe and the 10-second recognition check: camera on, nothing displayed, nothing saved but counts and timings), each run on your word in the Frame manager's session?" Answer: "Yes, both checks (Recommended)".

**A correction the owner must hear before each camera check.** "Nothing saved but counts and timings" in my second question was too narrow. I told the owner so in my session; they had not replied when this card was written. The recognition check's report also holds the labels, scores and boxes it detects and format metadata. The probe's saved output also holds the cameras' format and control settings and the calibration's byte count and digest (never the calibration itself). No image is read by the probe and none is saved by either. All of it is within the consent rule and was saved the same way on 2026-11-28. Say this to the owner before you ask for their word for each check; their word counts only after they have heard it. If they decline a check, it does not run, and you tell me.

So the stop of 2026-11-28 is lifted for these three runs only: one synthetic run of 110 s, the probe's short run, and the 10-second recognition check. Every other camera run and every other displayed step stays stopped.

## Pinned revision: no pull, no rebuild

`main` at `357b45b67ee69d30ab491575d555455eddaaaf89`, **as built on the Frame on 2026-12-03** (helper `d92eebc8…37c7`, bridge `f0d4ee72…d39f`). The manifest of that evening (`c1d706c3…312d`) names the SteamOS build of before the update, so it no longer verifies and a new one is written in Part 0 from the same binaries (corrected on 2026-12-04 after your Part 0 report; the first version of this card wrongly expected it to verify). The owner approved the pause run "using what is already built there"; I keep the same build for the camera checks. Do not pull `main` and do not rebuild. `main` has moved on (f6eda2a and later); none of it is used in this sitting.

If the tree is not clean at that commit, or a binary's digest differs from the one built on 2026-12-03, stop and tell me; do not rebuild on your own reading.

## Order

Preparation, then the pause observation, then the two camera checks. The pause observation goes first because it is what every displayed step now waits for, and a disturbance in a camera check would otherwise cost it. Neither part waits for the other's result: only a passthrough change, a crash or a restart stops what follows (the stop rules below).

## Part 0: preparation (no camera, nothing displayed)

1. State: boot, OS build, SteamVR package, the Arcturus application's installed build, the usual counts and the `record.sh` baseline.
2. The tree clean at the pinned commit: `test -z "$(git status --porcelain)" && git rev-parse HEAD`. The manifest of 2026-12-03 is expected to differ in one field only, `platform.os_release.build_id` (20261125.6132624 then, 20261201.6121205 now); it is replaced in step 4.

3. Because SteamOS changed since the binaries' last offline run: the helper's and the watcher's `--describe` and the helper's `--query-gpu` (you did these after the reboot; repeat them only if the boot changed again), then the offline tests on the charger, two cores, one module at a time, each once: `tests.test_coredump`, `tests.test_camera_export`, `tests.test_presence_watcher_native`, `tests.test_scope_record`, `tests.test_fixed_hud_runtime`, `tests.test_hud_box_panel`. Never `tests/test_frame_claude_install.py`.
4. A new manifest from the same binaries, with no rebuild. Keep the old one beside it, write the new one as on 2026-12-03, and verify it:

   ```bash
   mv artifacts/camera-hud/checkpoint-manifest.json \
     artifacts/camera-hud/checkpoint-manifest-20261203-pre-update.json
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --write artifacts/camera-hud/checkpoint-manifest.json --camera-hud
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --verify artifacts/camera-hud/checkpoint-manifest.json
   ```

   Expect `written` with no problems, not dirty, commit 357b45b, then `verified`. Compare the new manifest with the old one and tell me every field that differs: the OS build is expected; every binary's digest must be the same as in the old one (helper `d92eebc8…37c7`, bridge `f0d4ee72…d39f`, and the others). If any binary's digest differs, stop and tell me. Send me the new manifest's SHA-256. The record staged in Part 1 binds this new manifest.
5. `.venv-replay/bin/python scripts/camera_hud.py --validate` in this boot, before any run: expect `validated`, exit 0, report schema 8 (this pin). It forces offscreen Qt itself. It took 108 s in a cloud container; allow several minutes on two cores. If it does not say `validated`: keep the whole report and run it once more. If the first report failed only in its `camera` part (every other part `ok`) and the second run says `validated`, that is the cold start known at this pin (the first frame's libraries loading; the part's reason can be `consumer_stalled`, `presence_watch_lost` or `helper_exit_code`): send me both reports and carry on. In every other case send me both and do not go on.

Report Part 0 to me in one message. If everything is as expected you need not wait for my answer before Part 1; if anything differs, wait.

## Part 1: the pause observation (one synthetic boxes run, 110 s, no camera)

Run it in the tmux pane outside your own service unit, as on 2026-12-03. Never close that pane or send Ctrl-Z during the run; stop only with Ctrl-C. Have the recovery procedure of 2026-11-28 at hand. Note the process ids of vrserver and vrcompositor before the run.

**Stop rule for Part 1.** Any change the wearer sees in passthrough during the run or in the 30-second watch after it, or a green input: Ctrl-C if the run is still going, restart nothing, and tell me; the camera track and every displayed step are stopped again until the owner reopens them, and Part 2 does not run. Boxes that do not vanish in a pause are not a reason to stop: that is the observation.

Stage the record, then start the run. Type `yes` only on the owner's word for this run, given in your session after the notice, the bounds and the pauses (which the bounds line does not name) have been read to them.

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout head-fixed-box-panel-v1 \
  --approval pause-observation-2026-12-04 --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-pause-observation.json
```

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-pause-observation.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 110 --stops 8 --stop-seconds 10 \
  --report artifacts/camera-hud/pause-observation.json
```

If the command is refused after the typed `yes`, nothing was launched and the record is unspent, but the report file is already written. Read the refusal. Repeat only once its cause is fixed (for a record that expired or is spent, stage a new one under a new `--out` name, since staging refuses an existing file), with another `--report` name, on the owner's word; nothing was shown, so it is the same approval.

**The notice** is the synthetic boxes notice, unchanged since the teardown check:

> camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in the headset, for the bounds shown below. In any scheduled pause the panel must go blank within about a second. The largest box, which is wider than tall, should appear at the top left. No camera is opened and nothing is detected. Nothing is saved but the report of counts and timings, printed on this terminal and written to a file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks. Typing yes starts this one run; it is not an approval and creates no scope record.

followed by "Bounds: 110 seconds, 5 updates a second, no camera."

**Tell the wearer this before you type `yes`** (it says what will be shown and what to report, not what the answer should be):

> "This run lasts 110 seconds. About four seconds after it starts there will be the first of eight pauses, each about ten seconds long, about four seconds apart. After the first pause the middle box's name becomes 'count' and a number that goes up. Tell me what you see. Say 'gone' when all the boxes disappear, and 'back' when they reappear. If the boxes stay but the number stops changing, say 'stuck' and read the number; say 'moving' when it changes again. If you see only some boxes, or the boxes faint or flickering, say 'faint'. Before the first pause there is no number: if the boxes just stay, say nothing then and tell me afterwards. The run may also end early on its own; if it does, tell me what you saw last."

**How the call-outs reach you is the owner's choice at the time**: short messages to your session as things happen, or the wearer's own count kept during the run and told to you at once afterwards. Do not prompt the wearer during the run. Write down the wall-clock time of the typed `yes` and of the bridge's first log line (its connect), and each call-out you receive on the same clock, to the second.

**What the run does, by the code** (rehearsed in the cloud on a stand-in runtime; nothing here is a measurement on the Frame): updates for about 3 s (16 or 17 updates), then no update for 10.2 s, eight times, then about 3 s of updates and the end at 110 s. In each pause the last picture is allowed to stay for 1 s; then the panel should be hidden for about 9.2 s; the next picture's number is one higher than the last.
- If the hide takes the picture out of view, the boxes go at about 4.2, 17.6, 31.0, 44.4, 57.8, 71.2, 84.4 and 97.6 s after the start and return at about 13.4, 26.8, 40.2, 53.6, 67.0, 80.4, 93.6 and 106.8 s.
- If the hide leaves the picture in view, the boxes stay throughout; before the first pause nothing changes at all, and in pauses 2 to 8 the number stands still at `count 0034`, `0051`, `0068`, `0085`, `0102`, `0118` and `0134`.
- Anything between the two (some pauses only, faint, flicker) is itself the answer.

**The run may end by itself at a pause**: status `error`, reason `overlay_visible_after_hide`, exit 1, about five seconds after the start if it is the first pause, with the bridge's `cleanup_failure_reason` `retirement_hide_unconfirmed`. That means the runtime did not confirm the hide within 250 ms (it did confirm it in E110). It is a result, not an operating error: do not repeat the run. The record is spent. Ask the questions that still apply and send the report as below.

**At once after the run**, ask these in these words and write the answers word for word, with each question as asked:

1. "How many times did all the boxes disappear?"
2. "While they were away, could you see any box or name at all: nothing, some, faint, or as before?"
3. "Did the number in the middle box ever stop changing while the boxes were still showing? How many times?"
4. "If a number stood still, which number was it, and in how many pauses?"
5. "Before the first number appeared, did the boxes vanish once, or stay the whole time?"
6. "What did you see at the very end?"
7. "Did anything go black, flicker or restart, at the end or at any time?"

When the 30-second watch after the run is over, ask, and note the time: "Passthrough during the run and in the last 30 seconds: unchanged, or what changed?"

**Logs.** From the bridge's start to 30 s after its end: the lines of SteamVR's own text logs (vrcompositor and vrserver), as on 2026-12-03, and the journal for the same window, each line with its time. Note the process ids of vrserver and vrcompositor again after the watch. Of any crash dump or core file send only its name, size, time and the process it belongs to; never open, copy or send its contents.

**What to expect in the report if the run completes** (from the cloud rehearsal; a value different from these is not by itself a reason to stop, report it): `completed`, reason `schedule`, exit 0, `complete` true, `end.elapsed_ms` about 110,000; `updates`: 150 requested, submitted, sent and `acknowledged_presented`, none refused or unacknowledged; `stops`: 8 reached, 8 expired, `within_bound` true, `keepalives_sent` 40; each stop event `expired` true, `settled_by` `api_reading` or `hidden_event`, `texture_cleared` false; the bridge's lines: `frame_presented` 150, `frame_expired` 8, `show_requested` 40, `hide_requested` 1, `visibility_event_missing` about 33 (a keepalive's show request has no image to show and so gets no shown event: that is 32 of the 40, since the fifth keepalive of each pause is answered by the next frame, plus the client's final hide as in E110; the count is expected and has no bound); `visibility_latency.show`: 40 requests, all `answered_no_image`; the paced retirement at the end as in E110; a report of about 24 kB.

### What to send me for Part 1

From the report, no pixels:
- status, reason, exit code, `complete`, the `updates` block, `end.elapsed_ms`;
- `stops` (reached, expired, `within_bound`, `keepalives_sent`) and, for each stop event: `expired`, `noticed_after_deadline_ms`, `hide_called_after_deadline_ms`, `api_visible_after_hide`, `withdrawal_settled`, `settled_by`, `api_hidden_after_hide_ms`, `hidden_event_after_hide_ms`, `settled_after_deadline_ms`, `texture_cleared`, `within_bound`, and the stop's begin and end stamps;
- `bridge.visibility_latency` in full, and the bridge's line counts (`frame_presented`, `frame_expired`, `show_requested`, `hide_requested`, `visibility_api_reading`, `visibility_event_missing`);
- the bridge's final report: `retirement_times` in full, `cleanup_ok`, and `cleanup_failure_reason` if it is there;
- the `cleanup` block; the report's size and SHA-256;
- the time of the typed `yes` and of the bridge's first log line; the wearer's call-outs with their times, or their own count, saying which it was; the answers word for word with the questions as asked;
- the log lines; the process ids of vrserver and vrcompositor before and after; the baselines before and after.

## Part 2: the two camera checks (camera on, nothing displayed; the owner's word for each)

Only if Part 1's run and its watch ended with passthrough unchanged and with the same vrserver and vrcompositor processes, whatever the pause observation showed. If the owner chooses to skip a part today, say so in your report.

The headset on, the wearer seated, the bottle in view as on 2026-11-28. Take the "before" counts once they have stopped moving after the headset was put on. Note whether the camera provider's socket is present: on 2026-11-28 it appeared when the headset was worn; on 2026-12-03 it was absent with the headset worn. By your notes it has been absent since the Arcturus update of 2026-12-01. Do not launch the Arcturus application or anything else to bring it up. If it is still absent two minutes after the end of Part 1's watch, tell the owner and me before the probe. The probe may still run on the owner's word; tell them first what it is then expected to show (from the stand-in in the cloud, not proven on the Frame): it ends within a second with exit 1, outcome `provider_unreachable`, no pass and no frame set, the reader never activated, `cleanup_ok` true, having made one connect attempt and nothing else. Its final record still says `reader_deactivated: true`; that does not mean the camera was on. The 10 s watch applies all the same. That is the probe's run for this sitting: it is not repeated, and 2b does not run.

Each check is its own approval in your session. Before each: say the correction above, read the check's notice word for word, and type `yes` only on the owner's word for that run.

**Stop rule for Part 2.** Any change the wearer sees in passthrough during a check or in the watch after it stops everything: do not run the next check, restart nothing, and tell me what was seen. The red LED must stay off throughout; if the owner sees it lit, that stops everything too.

**If a check ends in any other way than expected, with passthrough unchanged:** keep everything, send it to me, and do not repeat the check in this sitting; a repeat is another camera run. 2b runs only if 2a ended with exit 0, outcome `ok`, `cleanup_ok` true, the reader activated and deactivated, at least one frame set, and passthrough unchanged through its watch.

### 2a. The probe's short run (about two seconds of the reader, metadata only)

The command block of [Phase B](https://github.com/moral-kombat/SightCircuit/blob/357b45b67ee69d30ab491575d555455eddaaaf89/docs/guides/camera-probe.md#phase-b-the-reader-active-for-at-most-10-seconds-metadata-only) in `docs/guides/camera-probe.md` at the pinned commit, exactly as printed there, with `--probe-frames 10 --max-seconds 10`. Not the headset-removal sub-step: the owner approved the short run only. Paste the block alone, with nothing after it in the same paste: the helper takes the next line it reads as the typed answer.

Its notice, to compare with the terminal:

> sightcircuit-camera-helper --probe-frames: activates this client's frame reader for both passthrough cameras (avCam0 and avCam1) and reads the metadata of up to 10 frame sets within 10 seconds, one pass every 200 ms. Metadata only; no images are read; this helper writes no file; anything you redirect or publish falls under the owner's consent decision (licence section 3.2); if you remove the headset during the run, metadata reading continues until the time bound. Watch passthrough during the run and for at least 10 seconds afterwards.

Expect, as on 2026-11-28: exit 0, outcome `ok`, 10 passes and 10 frame sets, `cleanup_ok` true, the reader activated and deactivated, `format_changed` false, `core_limit_zero` and `not_dumpable` true. The watch after it is 10 s; if the probe exits 124 (`watchdog_expired`), the wearer watches for 30 s and nothing more runs.

Send me: those values; the format signature (pixel format, size, modifier, plane sizes, stride, lens model, validity flags) and whether it equals the one of 2026-11-28; the sequence step; the controls digest at start and end and `red_recording_led_enabled` from the `controls` records at start and end; the calibration's byte count and digest only, never its content; the run directory's name; the socket's state before and after; the red LED before, during and after as the owner saw it; the white camera LED's on and off times, saying which log or whose eye they come from; the owner's word on passthrough during the run and for the watch after.

### 2b. The 10-second recognition check (nothing displayed)

2b runs only if 2a ended with exit 0, outcome `ok`, `cleanup_ok` true, the reader activated and deactivated, at least one frame set, and passthrough unchanged through its watch. The command of [the 10-second camera check](https://github.com/moral-kombat/SightCircuit/blob/357b45b67ee69d30ab491575d555455eddaaaf89/docs/guides/camera-recognize.md#the-10-second-camera-check) in `docs/guides/camera-recognize.md` at the pinned commit, with a report name that does not exist yet. At this pin the command finds out that a report file exists only after the camera has run, and then writes no file; so the first line checks it beforehand:

```bash
mkdir -p artifacts/camera
test ! -e artifacts/camera/post-update-check-20261204.json &&
.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --seconds 10 --max-frames 50 --fps 5 --cameras 0 \
  --region 0.19,0.33,0.83,0.97 --rotation 90 --target-label bottle \
  --report artifacts/camera/post-update-check-20261204.json
```

If the prompt comes back at once with nothing printed, the report name already exists and nothing was launched: choose another name and ask the owner again. Otherwise read the export notice it prints word for word.

Expect: `status: recognized`, exit 0, `cleanup_ok` true, 50 of 50 frames, the helper's end `max_frames`, report schema 4. The watch after it is 10 s.

Send me, from the report, no pixels: status, reason, exit code, frames; `helper_end.reason` and `capture.helper_exit_code`; `pending_frames_replaced` and `stale_inputs_skipped`; `cleanup_ok`, `core_limit_zero`, `not_dumpable`; the detector; in how many of the 50 frames the bottle was found, its confidence range and the range of its boxes; `capture.stream.ready.pixel_path` and `capture.stream.ready.build.pixel_path_facts` (import, API and driver versions); `capture.contract_digest`; the report's size and SHA-256. Also: the red LED as the owner saw it; the white camera LED's on and off times and their source; the owner's word on passthrough during the run and for the watch after. If a diagnostic line holds a file path, leave the path out.

## A crash or a restart at any point

Stop, restart nothing, and send me the timeline from SteamVR's text logs and the journal as on 2026-11-28, with the processes' own lines and times. Of any crash dump or core file: its name, size, time and process only; never open, copy or send its contents.

## After the sitting

Nothing further runs without the owner. I record the results as evidence; do not assign an evidence id yourself.
