# Recognize objects on frames the camera helper exports

This guide is for the Frame manager, the agent session on the headset. `camera_recognize` looks for objects in
the pictures of the Arcturus camera, for at most 30 seconds. It runs in a terminal and prints a report of
labels, boxes and times. It shows nothing in the headset and saves no picture.

**What may be run now.** No camera run: they are all stopped. Only the owner's click at the start of a session
reopens them, and only for the runs its text names
([the rules of a session](../live-capture.md#the-running-program-2026-12-22)). This page is a procedure, not an
approval.

[`--validate`](#validate-the-reader-without-any-helper) and building the programs open no camera and are not stopped.
But each build on the headset needs the owner's word.

| You want to | Section |
| --- | --- |
| Check that the camera path works | [The 10-second camera check](#the-10-second-camera-check) |
| Know what a status or a refusal means | [What the result means](#what-the-result-means) |
| End a run when the headset comes off | [The presence stop](#the-presence-stop---presence-watcher) |
| Look at a part of the picture, or turn it | [A region of view](#a-region-of-view) |
| Measure a run with marks, cues and one target | [Times, marks and the target summary](#times-marks-and-the-target-summary) |

To lead the wearer through a run with a window, use [`camera_guide`](camera-guide.md). To show boxes in the
headset, use [`camera_hud`](camera-hud.md).

<a id="gate-statement"></a>

Every gate stays closed, and each report says so. The owner has classified bounded recognition without a display
as a use outside the live-input gate ([scope](../poc-scope.md#approvals-and-sessions)). The command needs no
one-run record; those are for displayed runs. It last ran on the headset on 24 December 2026
([E119](../evidence/e119.md)).

## Before a run

- **The session's click names the run.** The
  [rules for every camera run](../live-capture.md#the-running-program-2026-12-22) hold.
- **The camera is free and its service is there.** The [probe guide](camera-probe.md#before-a-probe) lists what to
  check, and what only the owner may do.
- **The helper is built from this checkout** ([how to build and check it](camera-probe.md#preparation)). One with
  another camera contract is refused, `contract_digest_mismatch`, before it reads a frame. An older helper with the
  same contract is not noticed.
- **`.venv-replay` is set up**, with the detector's model: `bash scripts/setup_window.sh`.
- **The report gets a new name.** `--report` takes a `.json` path that does not exist yet, in a folder that does
  (`mkdir -p artifacts/camera` makes the one used here). Every attempt writes the file, also one that was declined
  or stopped. So the next attempt needs a new name.

**The report's name is checked only after the run.** With a bad name the camera has been used all the same. The
report is then printed but not saved, `report_error` says why, and the exit code is 1.

<a id="what-the-command-does"></a>

## Run it

This is the general form. It looks at the whole picture of both cameras. On the headset the helper is
`artifacts/camera-helper/sightcircuit-camera-helper`, and one camera, a region and a turn are added, as in the
[camera check](#the-10-second-camera-check).

```bash
.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper /path/outside/the/checkout/sightcircuit-camera-helper \
  --seconds 10 --max-frames 50 --fps 5 --cameras 0,1 \
  --report artifacts/camera/run-01.json
```

1. **Read the notice to the wearer.** The command prints the helper's notice, then a line with the bounds, such
   as `Bounds: 50 frames, 10 seconds, 5 frames a second, cameras 0,1.`
2. **Type `yes`**, exactly. Anything else ends the command, and nothing has been launched. The answer must be
   typed at a terminal. No option and no piped text replaces it.
3. **Wait.** The command loads the detector, asks the helper which contract it was built from, and starts it. It
   prints nothing during the run unless you asked for cues or marks.
4. **The run ends by itself**, at its number of frames or its seconds. The report is printed on the terminal.
5. **The wearer goes on watching** the view for 10 seconds. If it changes in the run or in this time, start
   nothing more ([what counts as a change](camera-hud.md#the-passthrough-watch)).

**To stop a run,** press Ctrl-C or send SIGTERM. The helper turns its frame reader off and ends. The exit code is
128 plus the number of the signal: 130 for Ctrl-C.

**The wearer has no Stop button in this run.** Stop it when they ask, and at any change of the view.

**One sentence of the notice needs a warning.** It says that the export ends when the headset is removed. On the
headset that is true only with the [presence watcher](#the-presence-stop---presence-watcher). Without it the
frames can keep coming.

| Option | Meaning |
| --- | --- |
| `--allow-camera-input` | The opt-in. Without it nothing is launched |
| `--helper PATH` | The camera helper. Never searched. Inside the checkout only under `artifacts/` |
| `--seconds N` | 1 to 30. Required |
| `--max-frames N` | 1 to 300. Required |
| `--fps N` | Frames a second, 1 to 10. Default 5 |
| `--cameras` | `0` is the left camera, `1` the right. **The default is both, `0,1`.** Every run on the headset has used `0` |
| `--region`, `--rotation` | [Which part of the picture](#a-region-of-view) to look at, and how far to turn it |
| `--detector` | `mobilenet-ssd`, the default, or `yolox-nano` |
| `--threshold` | The lowest score that counts, 0 to 1. Default 0.5 |
| `--target-label`, `--cue`, `--key-marks`, `--mark-labels` | [Measuring a run](#times-marks-and-the-target-summary) |
| `--presence-watcher PATH` | [The presence stop](#the-presence-stop---presence-watcher) |
| `--report PATH` | The new `.json` file for the report |
| `--helper-arg ARG` | One more argument for the helper, for test builds. Write it with an equals sign: `--helper-arg=--fake-scenario` |

Which camera is the left one is the helper's statement; Python does not check it. The command keeps only the newest
frame, shrinks it to at most 960 pixels, and drops one that is older than a second. An installed checkout also has
the command as `sightcircuit-camera-recognize`.

### The 10-second camera check

This is the one camera check that the current plan still uses. After an update of SteamOS, SteamVR, Mesa or the
Arcturus application it comes before any other camera run or displayed step, together with [three checks of the
build](camera-hud.md#after-an-update). A session also begins with it when the session's click names it. It opens
the camera, so it needs the owner's click like every run.

1. The wearer holds a bottle up in the middle of the view. It is up before the `yes` is typed and stays up until
   the run has ended.
2. Start the check. It looks at the middle of the wearer's view, through the left camera:

   ```bash
   mkdir -p artifacts/camera
   .venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
     --helper artifacts/camera-helper/sightcircuit-camera-helper \
     --seconds 10 --max-frames 50 --fps 5 --cameras 0 \
     --region 0.19,0.33,0.83,0.97 --rotation 90 --target-label bottle \
     --report artifacts/camera/first-light-check.json
   ```

   The file `first-light-check.json` exists after the first use. Move the old one away, or give another name.
3. The wearer watches the view for 10 seconds more.

**What you should see:** `"status": "recognized"`, exit 0, `"cleanup_ok": true` and `"frames_processed": 50`. The
reason in `helper_end` is `max_frames`.

`target.frames_with_target` says in how many frames the bottle was found. On the headset it was 44 to 50 of 50
when the bottle was up from the start ([E107](../evidence/e107.md), [E115](../evidence/e115.md),
[E117](../evidence/e117.md), [E118](../evidence/e118.md)). It was 16 when the bottle was raised after the start
([E113](../evidence/e113.md)). In the last check, on 24 December, it was 33. The record does not say why, and the
runs went ahead ([E119](../evidence/e119.md)). **No page sets a number that must be reached.**

**If it looks different:**

- Few frames with the bottle: ask the wearer whether it was up from the start. Another check is a new camera run
  and needs the owner's word.
- `helper_ended_early` with `sdk_error`: the camera service is missing, access is off, or another program has the
  camera. The helper's `final` line under `capture.diagnostics` says which: `provider_unreachable`,
  `permission_denied` or `camera_busy`. The [probe guide](camera-probe.md#reading-the-result) says what to do.
- Anything else: see the next table.

### What the result means

Only `recognized` exits 0. A cancelled run exits 128 plus the signal's number. Every other end exits 1. A wrong or
missing option is different: the command prints a message before the notice, exits 2 and writes no report.

"Report it" means: keep the report and tell the coordinator. The 10-second watch follows every run, whatever the
result.

| `status` | Meaning | What to do |
| --- | --- | --- |
| `recognized` | At least one frame was looked at, and the run ended at its limit | Nothing |
| `no_frames` | No frame was looked at: `all_exported_frames_stale` or `no_frame_processed` | Report it |
| `refused` | `contract_digest_mismatch`: the helper was built from another camera contract. Any other reason names a rule that the helper's stream broke | [Build the helper again](camera-probe.md#preparation). For another reason, report it |
| `helper_ended_early` | The helper stopped by itself: `sdk_error`, `headset_removed`, `standby`, `pixel_path_error`, `watchdog` or `consumer_stalled` | For `sdk_error` see the check above. Otherwise report it |
| `presence_ended` | SteamVR said that the headset is off. In a test of the headset-off stop this is the end you want | Nothing |
| `presence_watch_lost` | The presence watcher failed during the run, so the run was stopped | See [the lost watcher](#when-the-watcher-is-lost) |
| `cancelled` | Ctrl-C or another signal | Nothing |
| `stopped` | The Stop of a window: `stop_requested` or `stopped_before_launch` | Nothing |
| `timed_out` | The helper was still running 10 seconds after its limit and was ended (`helper_deadline`) | Report it |
| `error` | See the reasons below | See below |
| `cleanup_failed` | Frames were looked at, but something did not end cleanly | Look for a helper that is still running. Report it |

The reasons of `error`:

| `reason` | Meaning |
| --- | --- |
| `confirmation_requires_terminal`, `confirmation_unavailable`, `confirmation_declined` | No `yes` was typed at a terminal. Nothing was launched |
| `helper_not_found`, `helper_inside_work_tree`, `helper_not_executable` | The path after `--helper` is wrong. Nothing was launched |
| `detector_unavailable` | The model could not be loaded. Run `bash scripts/setup_window.sh` |
| `camera_path_prime_failed` | The first use of the picture conversion failed. Nothing was launched. Report it |
| `presence_watch_not_armed` | [The watcher did not start](#when-the-watcher-does-not-start). The camera was not read |
| `core_files_not_prevented`, `helper_core_files_not_prevented` | This process or the helper could have left a [core file](../reference/camera-helper.md#no-core-files). No frame was accepted. Report it |
| `helper_exit_code`, `helper_streams_still_open`, `stream_incomplete` | The helper ended badly. Report it |
| `processing_failed`, `processor_did_not_finish`, `frame_handler_failed` | The detector's side failed. Report it |

## The presence stop (`--presence-watcher`)

This section is the home of the headset-off stop, for every command that uses it.

On the headset the camera frames kept coming after the headset was taken off ([E100](../evidence/e100.md)). The
helper's own stop waits for two seconds without a frame, so it did not act. SteamVR does notice, and goes to
standby. A small program, the presence watcher, listens for that signal, and the run ends when it comes.

This command also runs without the watcher. A displayed camera run always has it.

- **Seen on the headset:** SteamVR's signal came 5 seconds after the headset fell idle
  ([E101](../evidence/e101.md)). In the acceptance run for this stop (row G7) it came 7.8 seconds after the wearer's
  click. The helper ended 19.6 ms later, with no frame in between ([E106](../evidence/e106.md)).
- **It has also ended a run that shows boxes:** on 24 December the order to hide the picture was written 0.61 ms
  after the signal ([E119](../evidence/e119.md)). Two days before, the headset was only lifted for a moment, and
  no signal came ([E118](../evidence/e118.md)).
- **Not known:** whether a headset that is worn but kept very still also goes to standby. That would end a run too
  ([E106](../evidence/e106.md)).

Build the watcher and name it:

```bash
bash scripts/build_presence_watcher.sh
.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --presence-watcher artifacts/presence-watcher/sightcircuit-presence-watcher \
  --seconds 30 --max-frames 150 --fps 5 --cameras 0 --report artifacts/camera/run-01.json
```

The build prints `Built: …/artifacts/presence-watcher/sightcircuit-presence-watcher`, and then one line about the
offline check. The first build in a checkout downloads the pinned OpenVR sources. A warning in the watcher's own code
fails the build.
`--presence-watcher` follows the same path rules as `--helper`.

**This example looks at the whole, unturned picture.** On the headset add `--region` and `--rotation 90`, as the
[camera check](#the-10-second-camera-check) does.

### What happens in a run

1. After the `yes` and before the helper, the command starts the watcher and waits for its `ready` line, at most
   12 seconds. The watcher's own time limit is the run's seconds plus 20.
2. When SteamVR goes to standby, the helper is told to stop at once. The report says `presence_ended`, reason
   `standby`, exit 1. In `camera_hud` the same end exits 0.
3. A signal that comes before the helper has started launches nothing: `helper_launched` is false.
4. A signal after the helper's own end, or after another stop, is recorded and changes nothing.
5. After the signal no more marks are taken. Later ones are counted in `marks_refused_after_end`.

A region, a turn or a scan changes nothing about this.

Only `enter_standby_event` ends a run. The other signals are recorded with their times, because each can come while
the headset is still worn: `leave_standby_event`, `proximity_off`, `proximity_on`, `user_interaction_ended`,
`user_interaction_started` and `hmd_activity_changed`.

In the report's `presence_watch` block, look at `requested` and `armed` first. **If both are false, the run had no
such stop.** The others are `refusal`, `ended_run` with `ending_signal`, `lost`, `signal_to_helper_end_ms` and
`frames_received_after_signal`. `events` holds the first and the last 32 signals, and `signal_counts` counts all.

### When the watcher does not start

**A run that names the watcher does not read the camera without it.** It ends `error`,
`presence_watch_not_armed`, and launches no helper. `presence_watch.refusal` says why:

| Refusal | Cause | What to do |
| --- | --- | --- |
| `watcher_not_found`, `watcher_inside_work_tree`, `watcher_not_executable` | The path is wrong, or the watcher is not built | Build it. Inside the checkout it must be under `artifacts/` |
| `watcher_error:vrserver_not_running` | SteamVR is not running | Don't start it yourself. Tell the coordinator |
| `headset_in_standby_at_start` | The headset is off or asleep | The wearer puts it on first |
| `watcher_error:usage` | The watcher refused its arguments, for example because it is too old for the time limit | Build it again |
| `error_line_refused`, `ready_camera_data_read_refused` and others like them | A line from the watcher broke a rule | Build it again. If that does not help, report it |
| `watcher_error:vr_init_failed` | SteamVR refused the connection | Report it, with `init_error_code` and `init_error_name` |
| `watcher_not_ready_in_time`, `watcher_exited` | No `ready` line came within 12 seconds, or the watcher ended first | Report it |
| `watcher_error:headset_not_connected`, `watcher_error:ivrsystem_unavailable`, `watcher_error:parent_death_signal_unavailable`, `watcher_launch_failed`, `watcher_start_off_main_thread`, `watcher_lost_before_launch:…` | The watcher could not work, or did not stay up | Report it |
| `watcher_not_pinned` | Only in displayed runs (`camera_hud`): the file is not the one in the manifest | See [what a refusal means](camera-hud.md#what-a-refusal-means) |

The field can also hold a refusal of the run itself, from the moment before the watcher starts. The run's `reason`
is then that word: `camera_path_prime_failed`, or in a displayed run `contract_digest_mismatch`.

### When the watcher is lost

The run stops at once if the watcher exits, is silent for 3 seconds or writes a line that is not accepted, or if
SteamVR quits. The status is `presence_watch_lost`. The reason says what happened: `watcher_exited`,
`heartbeat_missed`, `watcher_ended:runtime_quit`, `line_not_json`, `presence_event_age_invalid`, `reader_failed`
or another like them. Report it.

A watcher that had to be killed makes the report's `cleanup_ok` false.

<a id="the-watcher-alone-the-first-device-step-for-this-item"></a>

### The watcher alone

Use this to check a new build of the watcher. It reads no camera. `--describe` makes no call to SteamVR, so it may
be run at any time. **`--watch` connects to SteamVR and needs the owner's word.**

```bash
bash scripts/build_presence_watcher.sh
artifacts/presence-watcher/sightcircuit-presence-watcher --describe
artifacts/presence-watcher/sightcircuit-presence-watcher --watch --seconds 60 \
  > artifacts/presence-watch-01.jsonl; echo "exit $?"
```

SteamVR is running and the headset is on. The wearer keeps it on for about 20 seconds, takes it off for about 20
seconds and puts it back on. The watcher ends by itself after 60 seconds with exit 0. This has been done on the
headset, with two removals ([E101](../evidence/e101.md)).

- The file holds one JSON line for each record: `ready` first, then `presence` for each signal and a `heartbeat`
  every 500 ms, and `end` last.
- If it fails, `error` comes instead of `ready`, and the exit code is 1. A wrong argument exits 64.
- `--seconds` takes 1 to 1820. A watcher built before step `LIVE` existed takes 120 at most.

The watcher joins a running SteamVR in the background and never starts it. It shows nothing, changes no setting and
reads no camera data. It ends when its parent ends, at its time limit, on SIGTERM, or when SteamVR quits.

## Times, marks and the target summary

These options measure a run: when something happened, and in which frames one object was found.

**A mark** is a label and a time. The labels are a closed list: `remove`, `reseat`, `near`, `far`, `left`,
`centre`, `right`, `up`, `down`, `out_of_view` and `in_view`. Any other label is refused before the run starts.

| Option | What it does | Limits |
| --- | --- | --- |
| `--cue SECONDS:LABEL` | Prints `CUE <label>` with a bell, that many seconds after the first frame, and records the mark | Rising times within `--seconds`, at most 32 |
| `--key-marks` | Each Enter during the run records `mark` and prints `MARK <label>`. Typed text is ignored | At most 64 marks in all |
| `--mark-labels LABEL,LABEL` | The same, but the first presses get these labels in turn | As above |

- **A cue's time is when it was shown,** not when the wearer acted. For the moment the headset is really off, press
  Enter yourself with `--mark-labels remove`.
- The bell is the terminal's. Check beforehand that the wearer can hear or see it.
- Cues that the run did not reach are listed in `cues_not_reached`. Presses over the limit are counted in
  `marks_dropped`.

**A target** is one class of the detector, given with `--target-label`, for example `bottle`. It needs one camera:
`--cameras 0` or `--cameras 1`. Each frame record then says whether the object was found, and in which of nine
cells the middle of its box lies. The lines between the cells are at 0.4 and 0.6 of each side.

Left, right, up and down are sides of the exported picture, not of the wearer's view. The two differ by a quarter
turn on the headset ([E105](../evidence/e105.md)).

These two commands show the options. They are examples, not approved steps. Each run needs a report name of its own.

```bash
.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --seconds 30 --max-frames 150 --fps 5 --cameras 0 --target-label bottle \
  --cue 3:near --cue 11:far --cue 20:remove --mark-labels remove \
  --report artifacts/camera/run-01.json

.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --seconds 30 --max-frames 150 --fps 5 --cameras 0 --target-label bottle \
  --cue 2:centre --cue 7:left --cue 12:right --cue 17:up --cue 22:down \
  --cue 27:out_of_view --report artifacts/camera/run-02.json
```

**Both look at the whole, unturned picture.** On the headset the bottle was never found that way
([E99](../evidence/e099.md), [E100](../evidence/e100.md)). There, add `--region` and `--rotation 90`
([a region of view](#a-region-of-view)).

The report's `summary` holds counts only:

| Field | Meaning |
| --- | --- |
| `windows` | For each second of the run: the frames, and those with the target |
| `intervals` | From each mark to the next: the frames, those with the target, and the cells |
| `coverage` | The share of whole seconds with the target, while it should be in view. A second without a frame counts against it |
| `removal` | For each `remove` mark: how soon the frames, the signal and the helper ended after it |

For `coverage` the target should be in view from a mark `in_view`, `near`, `far` or a position until `out_of_view`,
`remove` or the end of the run.

The fields of a `removal` entry:

| Field | Meaning |
| --- | --- |
| `run_ended_by`, `run_end_reason` | `presence_watch` or `helper`, and why |
| `frames_acquired_over_limit` | Frames taken more than 2,000 ms after the mark (`late_frame_limit_ms`) |
| `helper_end_within_limit` | Whether the helper ended within 3,000 ms of the mark (`end_limit_ms`) |
| `helper_end_is_presence_stop` | True if the signal ended the run, or the helper's own `headset_removed` or `standby` did |
| `mark_after_presence_signal` | True if the mark came after the signal. The entry is then not a removal |
| `presence_watch_armed`, `presence_signal`, `presence_signal_after_mark_ms` | Whether the watcher was ready, the signal, and how long after the mark it came |
| `helper_end_after_mark_ms`, `helper_end_after_presence_signal_ms`, `helper_end_after_last_frame_ms` | When the helper ended, counted from the mark, the signal and the last frame |
| `helper_end_reason` | The helper's own reason. After the signal it is `stop_signal` |
| `frames_processed_after_mark`, `last_frame_acquire_after_mark_ms`, `frames_received_after_presence_signal` | The frames that still came |

**On the headset the 3,000 ms are not met.** SteamVR's signal alone came 7.0 and 7.8 seconds after the wearer's click
to take it off ([E100](../evidence/e100.md), [E106](../evidence/e106.md)). This command cannot change the two limits.
The [guide window](camera-guide.md) can.

**Times.** All times come from the host's monotonic clock. Every `utc_ns` is worked out from one reading of the
day's clock at the start (`timebase.anchor`). `timebase.wall_clock_step_ns` says how far that clock moved during the
run.

### A region of view

The camera's frame is 2464 pixels square and very wide. Shrunk to 960 pixels as a whole, a thing held in the hand
becomes too small to find. So the detector can be given a part of it:

- `--region X0,Y0,X1,Y1`: look only at this rectangle. The numbers are fractions of the frame, from its top left
  corner. Each side is at least 0.05. The part is cut from the full-size frame and then shrunk to at most 960
  pixels, never enlarged.
- `--rotation 0|90|180|270`: turn what the detector sees, in degrees clockwise.

A bad value is refused before the confirmation. `camera_guide` and `camera_hud` take the same two options.

**What is known from the headset:**

- Turned by 90 the picture is upright, and it is not mirrored ([E105](../evidence/e105.md)).
- `0.19,0.33,0.83,0.97` is the middle of the wearer's view. The camera check uses it, and so did every run with
  camera boxes so far ([E109](../evidence/e109.md), [E118](../evidence/e118.md), [E119](../evidence/e119.md),
  [E120](../evidence/e120.md), [E121](../evidence/e121.md), [E122](../evidence/e122.md)).
- `0.07,0.33,0.93,0.97` is wider. Only guided runs that showed nothing have used it
  ([E114](../evidence/e114.md), [E115](../evidence/e115.md)).

An alignment of the boxes belongs to the region it was judged in. Which region the next session uses is not
settled here: the coordinator's page for that session names it. The
[scan](camera-guide.md#the-scan-where-in-the-image-and-which-way-up) tries several regions and turns in one run.

**Boxes in the report always refer to the whole frame,** scaled to at most 960 pixels. In each frame record
`box_coordinate_space` says so: `whole_frame_processing_pixels` with a region or a turn, `detector_input_pixels`
without. `detector_input_size` is the size of what the detector really saw. With a region or a turn the report also has
a `view` block, which names both.

### Validate the reader without any helper

```bash
python3 scripts/camera_recognize.py --validate
```

This feeds the reader good streams and every known bad one, and checks each refusal. It needs no helper, no model,
no camera and no `.venv-replay`, and takes no run option. Expect `"status": "validated"` and exit 0. If a check
fails, the status is `validation_failed`.

## The report

The report is JSON on the terminal, and in a file only with `--report`. `report_kind` is `camera_recognition` and
`schema_version` is 5.

| Fields | What they say |
| --- | --- |
| `status`, `reason`, `exit_code`, `cleanup_ok` | [How the run ended](#what-the-result-means) |
| `seconds_requested`, `max_frames_requested`, `fps_requested`, `cameras_requested`, `detector`, `threshold` | What was asked for |
| `confirmation` | `operator_terminal` after the typed `yes`, `operator_window` from the guide window, `null` if it was refused |
| `frames_received`, `frames_processed` | Frames that arrived, and frames that were looked at |
| `stale_inputs_skipped`, `pending_frames_replaced` | Frames older than 1,000 ms, and frames that a newer one replaced |
| `labels_seen`, `detections`, `last_result` | Every label that was found, one record for each frame that was looked at, and the last record |
| `inference_ms`, `processing_ms`, `input_age_ms` | Times: count, p50, p95 and maximum |
| `inference_p95_budget_ms`, `inference_p95_within_budget` | The limit of 200 ms for the p95, and whether this run kept it |
| `prime_ms` | How long the first use of the picture conversion took, before anything was launched |
| `helper_launched` | False if the watcher or that first use kept the helper from being launched |
| `timebase`, `run_started`, `first_frame`, `helper_end`, `export_returned` | The clocks, and the main moments of the run |
| `marks`, `target_label`, `target`, `summary` | [Marks and the target](#times-marks-and-the-target-summary) |
| `view`, `scan` | [The region](#a-region-of-view), and the guide window's [scan](camera-guide.md#the-scan-where-in-the-image-and-which-way-up) |
| `presence_watch` | [The presence stop](#what-happens-in-a-run) |
| `capture` | The helper: path, digest, `contract_digest`, the stream and its end, its messages (`diagnostics`) and exit code |
| `camera_data` | The statement on Camera Data, and where the report was saved |
| `core_limit_zero`, `not_dumpable` | True: this process can leave no core file |
| `gate_statement`, `production_live_input_enabled`, `production_camera_input_enabled`, `mapping_qualified`, `production_hud_enabled` | The gates. The four claims are always false |
| `images_saved`, `pixels_in_report`, `display_started`, `overlay_requested` | Always false |

A frame record in `detections` holds `sequence`, `camera_index`, `observed_ns` and `observed_utc_ns` for the moment
the helper took the frame, `labels`, `detection_count` and up to 20 boxes with `label`, `confidence` and `box_xyxy`.
With a target it also holds `target`.

A time measured in the cloud is not a time on the headset.

## Camera Data

Under the camera SDK's agreement, detections, labels, scores and boxes are Camera Data, and so is every frame record
in a report. The owner allows them to be saved on the headset and published, but never a picture or calibration data
([the full rule](../poc-scope.md#what-may-be-shown)). The command saves only the file that you name with `--report`,
and it never holds pixels.

<details>
<summary>Earlier sections</summary>

- <a id="the-wire-protocol-camera-export-v4"></a>[The wire protocol, camera export v4](../reference/camera-helper.md#the-export-mode-s6)
- <a id="cloud-checks"></a>[Cloud checks](../development.md#run-the-development-checks)

</details>
