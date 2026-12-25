# Guide the wearer through a bounded camera recognition run (`camera_guide`)

<a id="what-it-is-and-is-not"></a>

`camera_guide` opens a window in the headset that leads the wearer through one
[`camera_recognize`](camera-recognize.md) run. The wearer works it with the controller's pointer. They need no
keyboard and no terminal, and count no seconds. This page is for the Frame manager, who starts the window and
tells the wearer beforehand what will come.

**What may be run now.** No camera run: they are all stopped. Only the owner's click at the start of a session
reopens them, and only for the runs its text names
([the rules of a session](../live-capture.md#the-running-program-2026-12-22)).
[Checking the window without a camera](#check-the-window-without-a-camera) may go on. This page approves
nothing, and neither does the window: the wearer's Start only starts a run that was approved before.

**This window shows no boxes.** It shows instructions, and after the run the result in words. Boxes in the
headset come from [`camera_hud --window`](camera-hud.md).

- The limits are those of `camera_recognize`: one camera, at most 30 seconds and 300 frames. Every gate stays
  closed.
- It needs no one-run record. Those are for displayed runs.
- It has run on the headset seven times: `removal` ([E100](../evidence/e100.md), [E106](../evidence/e106.md)),
  `scan` ([E103](../evidence/e103.md)), `positions` ([E105](../evidence/e105.md), [E114](../evidence/e114.md),
  [E115](../evidence/e115.md)) and `canary` (E115). The script `targets` has been checked in the cloud only.
- No picture is shown or saved. [Camera Data](camera-recognize.md#camera-data) says what a report may hold.

## Before you open the window

1. **The session's click names this run,** and the
   [rules for every camera run](../live-capture.md#the-running-program-2026-12-22) hold.
2. **The camera is free and its service is there.** The [probe guide](camera-probe.md#before-a-probe) lists what
   to check, and what only the owner may do.
3. **The helper is built from this checkout** ([how to build and check it](camera-probe.md#preparation)). One
   with another camera contract ends the run `refused`, `contract_digest_mismatch`. A `removal` run also needs
   the [presence watcher](camera-recognize.md#the-presence-stop---presence-watcher).
4. **You are in the headset's normal graphical session.** The window then appears on the headset's desktop.
5. **The report gets a new name.** `--report` takes a `.json` path that does not exist yet, in a folder you can
   write to.

## How the run is launched on the Frame

This is the plain form, here with the script `scan`:

```bash
.venv-replay/bin/python scripts/camera_guide.py --allow-camera-input \
  --helper /path/outside/the/checkout/sightcircuit-camera-helper \
  --script scan --report artifacts/camera/guide-scan-01.json
```

On the headset the helper is normally `artifacts/camera-helper/sightcircuit-camera-helper`. Use that path here
and in the commands below.

1. **Start the command.** The window opens. The camera is not used yet.
2. **The wearer puts the headset on,** finds the window on the desktop and goes through
   [its screens](#what-the-wearer-sees). The pointer is the wearer's: do not click for them.
3. **The wearer clicks Start.** That starts the run, and the run ends by itself.
4. **The wearer clicks Close.** The command then prints the report on your terminal and exits.

**To stop a run,** the wearer clicks Stop. Taking the headset off ends the run only if you gave it the [presence
watcher](#a-run-that-ends-when-the-headset-comes-off). If they cannot see or reach Stop, close the window or press
Ctrl-C in the terminal that started it. Ctrl-\\, Ctrl-Z, SIGTERM and a dropped connection do the same. Each way the
helper is ended and the report is saved.

After a close or a signal the window goes away without the watch after the run. Then ask the wearer yourself to watch
the view for 10 seconds, and note the answer.

**What you should see:** "The run finished on its bound." on the last screen, `"status": "recognized"` in the
report, and exit code 0. Every other end exits 1, also one that you wanted, such as Stop. Only a signal from the
terminal, such as Ctrl-C, gives `cancelled` and 128 plus the signal's number.

One launch is one run. The session's click must name the next run too. Then start the command again with a new
report name.

### A run that ends when the headset comes off

Give the presence watcher, as here with the script `removal`:

```bash
.venv-replay/bin/python scripts/camera_guide.py --allow-camera-input \
  --helper /path/outside/the/checkout/sightcircuit-camera-helper \
  --presence-watcher artifacts/presence-watcher/sightcircuit-presence-watcher \
  --script removal --report artifacts/camera/guide-removal-01.json
```

- **What you should see:** "The run ended when SteamVR reported the headset off (standby)." on the last screen,
  `"status": "presence_ended"` in the report, and exit code 1.
- **Without the watcher the run can go on to its limit.** The one time this was tried, frames still came 6 seconds
  after SteamVR had reported the headset off ([E100](../evidence/e100.md)).
- **On the headset, add a region and a turn.** As it stands, this command looks at the whole, unturned picture.
  The bottle was found in none of 150 frames that way (E100). The run that met the acceptance row for this stop
  (G7) added these options ([E106](../evidence/e106.md)):
  `--region 0.30,0.43,0.80,0.93 --rotation 90 --late-frame-limit-ms 7000 --removal-end-limit-ms 10000`.

<a id="a-region-of-view-and-the-detector"></a>

### The options

| Option | Meaning |
| --- | --- |
| `--allow-camera-input` | The opt-in. Required |
| `--helper PATH` | The camera helper. Required, never searched |
| `--report PATH` | The new `.json` file for the report. Required |
| `--script` | `removal`, `positions`, `scan`, `targets` or `canary`: see [the scripts](#the-scripts). Required |
| `--region X0,Y0,X1,Y1` | [Which part of the picture](camera-recognize.md#a-region-of-view) to look at, in fractions from its top left corner. Default: all of it |
| `--rotation` | How far to turn it clockwise: 0, the default, 90, 180 or 270 |
| `--presence-watcher PATH` | Ends the run when SteamVR reports the headset off |
| `--hold-start PATH` | Keeps Start off until you [release it](#running-a-companion-beside-the-window) |
| `--target-label` | What the wearer holds up, as a class of the detector. Default `bottle`. For `canary` give `horse` |
| `--detector` | `mobilenet-ssd`, the default, or `yolox-nano` |
| `--scan-detectors NAME,NAME` | For `scan` only: which detectors look at every frame. Default both |
| `--threshold` | The lowest score that counts, 0 to 1. Default 0.5 |
| `--seconds`, `--max-frames`, `--fps` | At most 30, 300 and 10. Default 30 seconds, 5 frames a second, and the number of frames that gives |
| `--camera` | `0` is the left camera, the default. `1` is the right |
| `--late-frame-limit-ms`, `--removal-end-limit-ms` | The two limits a `removal` run is compared with. Default 2000 and 3000 |
| `--windowed` | A window of 1280 by 800 instead of a maximized one |
| `--helper-arg ARG` | One more argument for the helper, for test builds |

**On the headset every script but `scan` needs a region and a turn.** `scan` refuses both options, because it
goes through its own.

An installed checkout also has the command as `sightcircuit-camera-guide`.

### Refusals before the window opens

Nothing is shown, launched or saved. A wrong or missing option gives a message on the terminal, exit code 2 and no
report. For anything else the exit code is 1, and the printed report has the status `error` and one of these reasons.
They are checked in this order:

| `reason` | What to do |
| --- | --- |
| `report_path_refused` | Give a new `.json` name in an existing folder you can write to; `mkdir -p artifacts/camera` makes the one used here. No file is ever overwritten |
| `hold_start_path_refused` | See [the place of the release file](#running-a-companion-beside-the-window) |
| `helper_not_found`, `helper_inside_work_tree`, `helper_not_executable` | Correct the path after `--helper`. Inside the checkout it must be under `artifacts/` |
| `presence_watcher_not_found`, `presence_watcher_inside_work_tree`, `presence_watcher_not_executable` | The same for the path after `--presence-watcher` |
| `no_display_session` | Start the command in the headset's graphical session |
| `window_dependencies_unavailable` | Run `bash scripts/setup_window.sh` |

### Running a companion beside the window

Some runs need another program beside them from before the first frame, for example one that reads temperatures.
The wearer sees only the window and may click Start too early. That happened once ([E103](../evidence/e103.md)).
`--hold-start` keeps Start off until you say go.

1. **Open the window with the hold.** It names a release file that does not exist yet:

   ```bash
   .venv-replay/bin/python scripts/camera_guide.py --allow-camera-input \
     --helper /path/outside/the/checkout/sightcircuit-camera-helper \
     --script scan --report artifacts/camera/guide-scan-02.json \
     --hold-start artifacts/camera/guide-scan-02.go
   ```

2. **The wearer goes on to the notice.** Start is off there. The screen says "Start is off until the Frame
   manager says go. Please wait".
3. **Start the companion,** and see that it is up.
4. **Release Start:**

   ```bash
   touch artifacts/camera/guide-scan-02.go
   ```

5. **The wearer clicks Start.** The screen says "The Frame manager has said go. You can start in 2 s", then "You
   can start now".

- **The release starts nothing.** Only the wearer's click does.
- **It cannot be taken back.** Removing the file does not hold Start again. To call the run off, close the
  window.
- It may come early, while the wearer is still on the first screens.
- Without a release the window ends 10 minutes after it opened, and nothing is launched.
- The window never opens or removes the file. Remove it afterwards, or use a new name for the next run.

**The place of the release file.** Nothing may be at the path yet, not even a broken link. The folder must exist
and be no link, and other users must not be able to write to it. Use the report's folder or a private one of
your own. Inside the checkout git must ignore the path, as it does `artifacts/`. The path has no `..` in it and
is not the report's own.

## What the wearer sees

The window shows one thing at a time, in large type. The screens come in this order:

| Screen | What it says | What the wearer can click |
| --- | --- | --- |
| Before we start | "What do you see in the headset right now?" | "Colour, stable" goes on. "Something else" ends here, and nothing is launched |
| What will happen | The steps of the script | Next |
| Please read | The helper's whole notice, the limits of the run, what the camera looks for, where the report goes, and what to hold in the hand | Start, after 5 seconds that the screen counts down. Cancel launches nothing |
| The run | One instruction at a time with a drawn picture, a progress bar, the number of the step and the time left | Stop. In a `removal` run also "I am taking it off now" |
| The run has ended | Only after that last click: "Did you take the headset off? If it is off, put it back on first" | "Yes, off and back on" or "No, I kept it on" |
| Watch the passthrough | "Look around. Is the view through the headset the same as before the run?", with a count of 10 seconds | "Something changed" at any time. "Passthrough unchanged" once the count is at 0 |
| Please confirm | Only after "Something changed": "You said the passthrough picture changed." | Confirm, or Go back |
| Result | The run in plain words, and where the report was saved. If it was not saved, the screen says so | Close, after 3 seconds |

**Start counts only under the whole notice.** It takes the place of the `yes` that the terminal commands ask
for. With text 1.4 times its usual size or more, the end of the notice can be cut off. No scroll bar shows it, and
Start works all the same.

**One sentence of the notice needs a warning.** It says that the export ends when the headset is removed. That
is true only with the presence watcher.

**The run begins with "Starting the camera reader. Please wait".** On the headset that took less than half a
second (E103, E115). If it stays for 10 seconds, the screen tells the wearer to click Stop and tell you.

**"That is all. The run ends by itself" is not the end yet.** The camera is still being read. The wearer points
at the window only to answer it or to press Stop.

**If the wearer confirms "Something changed", start nothing more.**
[Rule 4 of a session](../live-capture.md#the-running-program-2026-12-22) says what follows.

<a id="a-pointer-interface-that-cannot-be-worked-by-accident"></a>

**No button works by accident.** No key does anything. Every button is dead for 1.2 seconds after it appears,
and the next screen has its buttons in another place.

### When a run does not go as scripted

"Tell the Frame manager" on the screen means you. Keep the report and tell the coordinator.

| What happened | What the window says | In the report |
| --- | --- | --- |
| No frame was read: the camera's service is gone, the camera is busy, or access is off | "The camera reader ended early (sdk_error)." and "No camera frame was read." The window leaves out the watch. [The rules of a session](../live-capture.md#the-running-program-2026-12-22) ask for one after each run, so ask the wearer yourself to watch the view for 10 seconds | `helper_ended_early`, and `guide.watch` is `no_frame_read`. [The causes](camera-probe.md#reading-the-result) |
| SteamVR reported the headset off before the click to take it off | "The run ended early: SteamVR reported the headset off (standby) before the click to take it off." | `presence_ended`. This is no test of taking it off |
| The presence watcher did not start | "Not started: the headset-off watcher could not be armed, so the camera was not read. Tell the Frame manager." | `error`, `presence_watch_not_armed`. [What to do](camera-recognize.md#when-the-watcher-does-not-start) |
| The watcher failed during the run | "The run was ended because the headset-off watcher stopped answering. Tell the Frame manager." | [`presence_watch_lost`](camera-recognize.md#when-the-watcher-is-lost) |
| The first use of the picture conversion failed | "The run did not work: error (camera_path_prime_failed)." | `error`, `camera_path_prime_failed`. Nothing was launched |
| The helper was built from another camera contract | "The run did not work: refused (contract_digest_mismatch)." | `refused`. [Build it again](camera-probe.md#preparation) |
| The helper is not proven to have ended | "Please wait" with a count, the watch after the run, then "The run ended without a clean shutdown." or "The run was interrupted." | `cleanup_ok` is false. Look for a helper that is still running |
| Stop was clicked while the camera reader was starting | "The run was stopped." | `stopped`. With `stopped_before_launch` nothing was launched |
| Cancel, or the window was closed before Start | "Not started. Nothing was launched." | `error`, `confirmation_declined` |
| "Something else" on the first screen | "Not started, because the view was not colour and stable. Nothing was launched. Tell the Frame manager." | `error`, `starting_state_not_stable` |
| Start was held and never released | "Not started: the Frame manager did not say go in time. Nothing was launched. Tell the Frame manager." | `error`, `start_hold_not_released` |
| Too little time for the next step | "There is not enough time left for the next step. The run ends by itself" | `guide.out_of_time` is true, and `guide.steps_not_reached` lists the steps |
| The report says Stop, the wearer says they pressed nothing | "The run was stopped." | `guide.ended_by` is `stop_button`. See below |

- **A Stop that nobody pressed** has been seen once, and its cause is unknown ([E115](../evidence/e115.md)).
  Write down both answers. Another run needs the owner's word.
- **"Please wait"** lasts until the helper must have ended by its own limit. That is the run's seconds plus 10
  after Start, and 15 more with a presence watcher.
- If the run's own process failed, `reason` begins with `guide_worker_` or is `guide_window_ended_during_run`.
- For the other ends, see [what the result means](camera-recognize.md#what-the-result-means).

## The scripts

A run lasts 30 seconds unless you say otherwise. The time on the screen counts from Start. The steps count from
the moment the helper is ready. Only `removal` needs a click after Start.

| Script | What it is for | What the wearer does | Marks |
| --- | --- | --- | --- |
| `removal` | The stop when the headset comes off | Holds the bottle near, then far, clicks and takes the headset off | `near`, `far`, `remove` |
| `positions` | Where each direction lies in the picture, and which way up it is | Holds the bottle in the centre, left, right, up and down, 4 seconds each, then 3 seconds out of view | `centre`, `left`, `right`, `up`, `down`, `out_of_view` |
| `scan` | Which part of the picture and which turn find the bottle | Holds the bottle upright and still, straight ahead, about half a metre away | `near` |
| `targets` | The camera's half of the alignment step | Holds the bottle inside the box that the headset shows, and follows it | `in_view` |
| `canary` | The camera's half of the check with a known picture | Looks at the picture with the hands down for about 14 seconds, then shows the cameras its real copy for about 10 | `out_of_view`, `in_view` |

<a id="the-targets-the-box-panels-alignment-item-b4"></a>

**`targets` and `canary` belong to two displayed steps, and both steps are suspended.** `camera_hud` shows the
other half and runs both from one window. The steps are on their own page:
[the alignment targets](camera-hud-steps.md#the-alignment-targets-by-window-b4) and
[the canary](camera-hud-steps.md#the-canary-by-window-l-d2-row-g8). The canary's real copy stays out of the
cameras' view until the screen asks for it.

`canary` also runs alone, with nothing shown in the headset. That is
[the check at the canary's monitor](camera-hud-steps.md#the-check-at-the-canarys-monitor).

**`removal`, step by step:**

1. The wearer holds the bottle about half a metre away, and goes on holding it while they click Start.
2. `near`, 4 seconds: they keep it there.
3. `far`, 6 seconds: they move it to about a metre away, which takes about 2 seconds, and hold it.
4. `remove`: the button "I am taking it off now" appears 10 seconds after the helper was ready. They click it
   first, and then take the headset off. The screen says "You can take the headset off now".
5. With the presence watcher, the run ends when SteamVR reports the headset off. They put the headset back on
   and answer the window's questions.

The button goes away when less than 5 seconds are left, because the click could no longer be recorded.

**What a `removal` run shows.** The report gives the time from the click to SteamVR's signal, from there to the
helper's end, and the frames in between
([the `removal` fields](camera-recognize.md#times-marks-and-the-target-summary)). The window shows the numbers
and does not judge them. The acceptance row for this stop (G7) allowed 10 seconds from the click to the end of
the run, and after the signal 1.0 second and 5 frames.

On the headset the signal came 7.8 seconds after the click. The helper ended 19.6 ms later, with no frame in
between ([E106](../evidence/e106.md), which lists every limit). That run showed nothing in the headset. On 24
December 2026 taking the headset off also ended a run that shows boxes ([E119](../evidence/e119.md)).

### The scan: where in the image, and which way up

A scan looks at each frame through the next of 24 fixed views: six windows, each at four turns. In 150 frames
each view gets 6 or 7. A scan needs at least 10 seconds and 48 frames.

The windows are the whole picture (`whole`), its centre half (`centre_half`), and four corners, each 0.6 as wide
and as high as the picture: `upper_left`, `upper_right`, `lower_left` and `lower_right`.

Every detector named in `--scan-detectors` looks at every frame. `--detector` must be one of them and fills the
report's usual fields.

**To read the result,** use the `scan` block of the report. Each detector has its own block under `scan.detectors`,
with the fields named here.

1. Compare shares, never counts. The groups differ in size.
2. Read `by_axis` first: `0_180` against `90_270`. A bottle looks much the same upside down. So a scan gives the
   axis, and only a hint of which way up (`by_rotation`). To settle that takes a `positions` run with a region
   and one of the axis's two turns.
3. Then read `by_region` and `entries`. They say which window works best. A result that only one view carries is
   weak.
4. `best_entry` is a help for reading, not a verdict. A view needs at least 3 frames to be named there.

**What it settled on the headset.** The axis is `90_270`. The bottle was found in 29 of 150 frames by
`mobilenet-ssd` and in 26 by `yolox-nano` ([E103](../evidence/e103.md)). A `positions` run then showed that 90
degrees clockwise is upright and that nothing is mirrored ([E105](../evidence/e105.md)).

- `scan.schedule` lists the 24 views. Each frame record names its own in `view.index`.
- A scan has no coverage figure, because its frames are different views. `summary.coverage` is `null`, and
  `coverage_omitted` is `scan_pools_views`.
- A detector that fails is dropped, and the other goes on. `scan.detectors_failed` names it, and `failed` in that
  detector's block says why: `detector_raised` or `invalid_detection_result`. If it was the one in `--detector`,
  the later frame records say `run_detector_failed`. If all fail, the run ends `error`, `processing_failed`.

## The report

It is [`camera_recognize`'s report](camera-recognize.md#the-report) with one block more, `guide`, whose
`schema_version` is 3. It is saved when the Result screen appears. `confirmation` is `operator_window`, and the
marks have the source `window`.

A launch that started no run leaves a report too. Its `confirmation` is `null`, and it has no `capture` block.

| Field in `guide` | Meaning |
| --- | --- |
| `script`, `started_by_start_button` | Which script, and whether the wearer clicked Start |
| `start_click_monotonic_ns`, `reader_ready_monotonic_ns` | When Start was clicked, and when the helper was ready |
| `ended_by` | `helper`, `stop_button`, `window_closed`, `cancel_button`, `signal`, `not_started` or `start_hold_timeout` |
| `steps`, `steps_not_reached`, `out_of_time` | Each step with the time of its mark, the steps that were not reached, and whether time ran out |
| `watch` | Whether the watch after the run took place: `held`, `no_frame_read` or `run_not_started`. The last one is also there when a close or a signal ended a run |
| `observations.starting_state` | `colour_stable` or `something_else` |
| `observations.headset` | `removed_and_back`, `not_removed` or `not_asked` |
| `observations.passthrough_after` | `unchanged` or `changed` |
| `observations.watch_seconds_elapsed`, `observations.watch_completed` | How long the wearer had watched when they answered, and whether that was the full time |
| `removal_limits_ms` | The two limits a `removal` run was compared with |
| `start_hold` | Only with `--hold-start`: `released`, `timed_out`, and `release_to_start_click_ms`, the time from your release to the wearer's click |
| `worker_lines_dropped` | How many lines from the run's process the window did not accept |

An answer that was not given is `null`. The block holds no free text.

`start_hold` also has `requested`, `release_monotonic_ns`, `release_utc_ns`, `timeout_seconds`,
`poll_interval_ms` and `release_file_read`. The release time is when the window first saw the file, up to about
0.3 seconds after the `touch`.

## How nothing camera-derived reaches the run screen

The run is in a second process. While the camera is read, that process tells the window one thing: that the
helper is ready. Anything else is dropped and counted. What the screen shows comes from the script, the clock
and the wearer's click. The report reaches the window only after the helper has ended.

If the window dies, the run's process stops the helper. Neither process can leave a
[core file](../reference/camera-helper.md#no-core-files). The window never opens the overlay bridge and never
starts SteamVR.

`--worker` is that second process. Started by hand it ends `guide_worker_not_launched_by_window`, exit 1. This
protects against mistakes. It is no cryptographic protection.

<a id="cloud-checks"></a>

## Check the window without a camera

```bash
bash scripts/build_camera_helper.sh --fake
.venv-replay/bin/python scripts/camera_guide.py --validate
```

This clicks through the whole window without a display, against the helper's fake build. In the cloud it takes
less than a minute. On the headset the build needs the owner's word. The check accepts no option but `--helper`,
and refuses any helper that is not the fake (`validate_requires_fake_helper`).

Expect `"status": "validated"` and exit 0. `flows` and `start_hold_flows` list what was tried. If something
failed, the status is `validation_failed` and `flows_failed` names it. This tests the software. It is not a
result from the headset.
