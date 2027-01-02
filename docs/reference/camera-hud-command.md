# The camera HUD command and its windows

`sightcircuit/commands/camera_hud.py` is the command. The [guide](../guides/camera-hud.md) has the steps for a run. This
page is for changing the code.

## The modes

Exactly one mode is given. Options are never abbreviated.

| Mode | Shows | Record |
| --- | --- | --- |
| `--validate` | Nothing. The whole path with stand-ins | None |
| `--solve-alignment DISPLAY_REPORT RECOGNITION_REPORT` | Nothing. It works from two saved reports | None |
| `--synthetic-rows` | Rows with a counter, on the strip | `L-D3`, strip |
| `--synthetic-boxes` | Five named boxes, on the panel | `L-D3`, panel |
| `--synthetic-targets` | One target box at a time, on the panel | `B4` |
| `--synthetic-picture` | A public picture, opaque, on the panel | `L-D2` |
| `--camera` | Names or boxes from the left camera | `L-D4`, `L-D5` or `LIVE` |
| `--app` | A launch screen, and one `LIVE` run for each press on Start | `LIVE`, written by the app |

`--window` is not a mode. It puts [the headset window](#the-headset-window) in front of a displayed run.

A mode that shows something needs `--allow-hud-output`, `--scope-record`, `--manifest` and `--seconds`. `--camera`
also needs `--allow-camera-input` and `--step`. **The two `--allow-…` options permit nothing by themselves.**
`--helper` belongs to `--validate` only: a displayed run takes the helper that the manifest pins.

## The order of a displayed run

1. **The options are checked.** `--report` must name a new `.json` file in an existing folder. No report is ever
   overwritten.
2. **The start is confirmed:** by a typed `yes` at a terminal, or by Start in the window. This is not an approval and
   makes no record, except in [the app from its icon](#the-app-from-its-icon). Refusals:
   `confirmation_requires_terminal`, `confirmation_unavailable`, `confirmation_declined`.
3. **The cheap checks** are made while the record is unspent. If one fails, the run ends with `status` `error` and a name
   from the table below.
4. **`prime`** runs, for `--camera`.
5. **The record is checked and spent.** Then the programs are started, in [the stage's
   order](camera-hud.md#the-order-of-a-run).

| Refusal in step 3 | Cause |
| --- | --- |
| `helper_…`, for example `helper_not_found` | The pinned camera helper is not usable |
| `overlay_bridge_missing` | The bridge is not built |
| `presence_watcher_…`, for example `presence_watcher_not_found` | The pinned presence watcher is not usable |
| `helper_runtime_dir_missing`, `helper_runtime_dir_invalid` | `XDG_RUNTIME_DIR` must be an absolute path without a slash at the end, to a real folder of this user with mode 0700 |
| `detector_unavailable`, `target_label_unknown` | The detector does not load, or has no such class |

A synthetic mode checks only the bridge, and for the picture also the picture.

- **Not every run leaves a report file.** One that was declined, or refused before its record was looked at, only
  prints its report, and the name stays free. The headset window always saves its report. `--validate` and
  `--solve-alignment` save theirs whenever you give `--report`.
- The command waits up to 13 s for the pipeline before it starts the helper, because the bridge is started first and may
  take 8 s.
- Every notice of a displayed run says that the record is marked as used, with run id, step, time and process id, and
  without camera data. **A changed notice needs the owner's approval.**

## Camera runs (`--camera`)

`--layout` is the edge strip unless the panel is named. The two take opposite options:

| Option | Edge strip | Box panel |
| --- | --- | --- |
| `--directions` or `--names-only` | One is required | Refused |
| `--orientation` | Required | Refused |
| `--alignment SX,SY,OX,OY,TURN` | Refused | Required. Neutral is `1,1,0,0,0` |

- Without `--region` and `--rotation` the detector sees the whole frame, unturned.
- `--fps` is 1 to 10, by default 5. In step `LIVE` the default is 8, which the owner chose on the headset
  ([E119](../evidence/e119.md)).
- `--pictures-per-second` is 0 to 60, by default 30: the most pictures drawn a second while [the boxes
  glide](box-panel.md#how-the-apps-boxes-move). Elsewhere it is refused (`--pictures-per-second belongs to --step LIVE
  on the box panel`).
- `--glide` is 0.25 to 4, by default 1: how many times as long as built a box takes to its new place. The more, the
  softer it glides and the further it trails. With `--pictures-per-second 0` only 1 is allowed.
- `--one-colour` draws every box in cyan, and so does `--pictures-per-second 0`. Otherwise a box is white when the
  recognizer is [not sure of its name](box-panel.md#sure-and-unsure-boxes).
- `--no-strength` writes the names alone. Otherwise each has the [strength of its
  match](box-panel.md#the-strength-of-a-match) after it, but not with `--pictures-per-second 0`. This option,
  `--one-colour` and `--glide` are refused in the same places as `--pictures-per-second`.
- `--detector` is `yolox-nano` by default in step `LIVE`, by [the owner's choice](../poc-scope.md#the-detector), and
  `mobilenet-ssd` in every other step.
- **The run asks its record for** the step, layout, region, rotation, alignment and presence watch. No option names a
  presence watcher or turns it off.
- The client ends its own output after `--seconds`; in the synthetic modes, after `--seconds` plus 10 s.
- **Step `LIVE`** takes no `--cue`, `--key-marks`, `--mark-labels` or `--target-label`. Its report has no mark, and
  `target` is null.

## The synthetic modes

One driver, `SyntheticRows`, serves all four. It sends five updates a second. Each counts as observed when it is drawn and
expires one second later. **No camera, no detector and no presence watch is used, and `camera_derived` is always false.**

A stop is a pause in which no frame and no hide is sent. So the bridge's own expiry has to take the picture down. The
client's keepalive in a stop is answered `no_image`.

| Mode | Stops | `--seconds` at most | `report_kind` | `config.row` |
| --- | --- | --- | --- | --- |
| `--synthetic-rows` | `--stops` 0 to 8, default 3 | 110 | `camera_hud_synthetic_rows` | `names_only_counter` |
| `--synthetic-boxes` | `--stops` 1 to 8, default 3 | 110 | `camera_hud_synthetic_boxes` | `orientation_scene_then_counter` |
| `--synthetic-targets` | One after each whole cycle that more targets follow. `--stops` is refused | 110 | `camera_hud_synthetic_targets` | `alignment_targets` |
| `--synthetic-picture` | `--stops` 0 to 8, default 0 | 170 | `camera_hud_synthetic_picture` | `public_seed_picture` |

- `--stop-seconds` is 2 to 10, by default 3. Each part between two stops has at least one second of updates.
  `schedule` and `targets_schedule` name what else they refuse.
- A driver takes only a scope for its own step (`synthetic_scope_not_for_this_step`).
- **Boxes** need a stop (`synthetic_boxes_need_a_stop`). After the first one, the name on the centre box counts up.
  Without that, a frozen picture would look live.
- **Targets** come in the order `centre`, `left`, `right`, `up`, `down`, each for `--dwell-seconds` (3 to 10, by
  default 4). A run needs a whole cycle, a stop and one more target (`synthetic_targets_need_one_cycle`,
  `synthetic_targets_need_a_stop`).
- **The picture** is always `darknet-horses`, checked by its checksum. If it is missing, the run is refused with
  `still_panel_seed_image_missing`; `--validate` says `seed_images_missing_run_evaluate_detectors_fetch`. Run
  `scripts/evaluate_detectors.py --fetch`.

**Did a stop take the picture down in time?** Each stop in the report says so. The times count from the frame's deadline:

| Field | True when |
| --- | --- |
| `hide_called_within_poll` | The hide was called within 20 ms, one look of the bridge |
| `hide_returned_within_allowance` | It returned within 250 ms |
| `settled_within_allowance` | SteamVR said within the same 250 ms that the picture was gone |
| `within_bound` | All three hold, and the hide worked (`hide_ok`) |

`api_visible_after_hide` and `within_bound_as_written` (1,020 ms from the observation) are reported and not judged. A
validation bridge has no hide times. There the moment it noticed the expiry counts as the call, and the second and third
field are null.

**`complete` is the verdict of a synthetic run.** It is true only if every update was presented, none was replaced or
refused, every stop was reached and within its bound, and the bridge cleaned up.

- After a stall the overdue updates follow back to back. Those that were not taken in time are counted in
  `updates.replaced`.
- An early end is `output_bound_reached`, the bridge's own error, `overlay_bridge_failed` or `overlay_bridge_ended`.
- The targets' `segments` say for each target its box, its updates, and when the first and the last were presented. The
  alignment solver reads them.
- The picture's `picture` block names the picture by its checksum, and says how often and when it was presented.
- `anchor`, in the targets' and the picture's reports, is one monotonic time and the wall clock read together. With it a
  camera report can be laid beside the display report.

## Checking without a headset (`--validate`)

This runs the whole path with the helper's fake build, a scripted detector, the validation bridge and a stand-in for the
presence watcher. It cannot open a camera: a helper that is not the fake one is refused
(`validate_requires_fake_helper`). It needs that build, the bridge, the fetched seed pictures and, for the window parts,
PySide6 (`window_needs_pyside6`).

The report is `camera_hud_validation`, schema 11. It has 14 parts, listed in `VALIDATION_PARTS`, each with `ok` and a
name for its failure. When you change it:

- `camera_end` is judged by how the run ended, not by the frames shown.
- `camera_panel` counts one box for each result sent. The pictures drawn between two results are counted apart, in
  `frames_between`. There are a few although the box stands still, because a new box comes on little by little.
- Times of hides and expiries are reported and never judged, because a CI machine can be slow.
- In the stand-in for the presence watcher, `supervision.stop_on` sets the stop event, as in a worker. Never let a
  signal handler set it ([why](development-checks.md#the-validation-stand-ins-stop-handler-2026-12-25)).
- A device run cannot use the validation's own frame limit (`camera_hud_pipeline_frames_validation_only`).

## Working out the alignment (`--solve-alignment`)

This takes the report of a `--synthetic-targets` run and the one of `camera_guide --script targets` made beside it. It
launches nothing. It takes only `--region`, `--rotation`, `--report` and, for tests and rehearsals,
`--accept-validation-reports`.

- Each file must be a regular file with strict JSON, at most 1 MiB for the display report and 16 MiB for the recognition
  report. Otherwise `command.refusal` is `display_report_…` or `recognition_report_…`, ending in `unreadable`,
  `not_a_file`, `too_large`, `not_json` or `not_an_object`.
- The report is `camera_hud_alignment_solution`. Its `status` is `solved`, `rehearsal_solved` or `refused`.
- **Only `solved` has `for_scope_record` true.** `rehearsal_solved` also exits 0, but its numbers are not for a record.

How the solver works, its limits and its refusals are on the
[box panel page](box-panel.md#finding-the-alignment-by-matching-item-b4).

## Signals and exit codes

| Exit code | When |
| --- | --- |
| 0 | `completed` or `presence_ended`, with `cleanup.ok` true. A synthetic run that is `complete`. `validated`, `solved`, `rehearsal_solved` |
| 1 | Everything else: a refusal, an error, a lost presence watch, a cleanup that is not confirmed, and **the window's Stop** |
| 2 | Wrong options, or a refusal before the headset window opens |
| 128 + n | `cancelled` by signal n: 130 Ctrl-C, 143 SIGTERM, 129 a hang-up, 148 Ctrl-Z |

**Exit 1 is not always a failure.** The window's Stop gives 1, with `cancelled` and `stop_button`. It is how a `LIVE`
run is meant to end. A Stop in the run's last second can come out as `completed`, with 0.

- From the typed `yes` until the report is printed, SIGINT, SIGTERM, SIGHUP, SIGQUIT and SIGTSTP are noted, not obeyed at
  once. The run stops within 50 ms, takes the picture down and writes its own report.
- **Ctrl-Z ends a run and does not suspend it.**
- A signal at the question itself also gives `cancelled`, `signal`, and no file is written.
- SIGSTOP and SIGKILL cannot be caught. If the command is stopped, the picture expires within a second. If the bridge is
  stopped or killed, only SteamVR can take the picture down.
- A Ctrl-C at a terminal also reaches the bridge, which then ends by itself. The run is `cancelled`, and
  `end.bridge_left_on_signal` is true, or `end.bridge_left_on_stop` in a synthetic run. Without a signal the same end
  is an error.
- If the run's own work fails as well, `status` is `error`. The signal is still noted in `end.signal_recorded`, or
  `end.stop_requested` in a synthetic run.

## The headset window

`--window` replaces the typed `yes` with a window in the headset. The wearer reads the notices, presses Start and
Stop, and answers questions there. **It adds no right and raises no limit.** The code is `hud/display_window.py`. The
texts, times and questions are in `hud/display_guide.py`.

It works for `--synthetic-boxes`, `--synthetic-picture`, `--synthetic-targets`, and `--camera` on the panel with step
`L-D4`, `L-D5` or `LIVE`. Any other run is `window_flow_unsupported`. `--report` is required. `--cue`, `--key-marks` and
`--mark-labels` are refused, because the window has cues of its own.

### Its pages

| Page | What the wearer sees | What comes next |
| --- | --- | --- |
| `state` | "What do you see in the headset right now?" | "Something else" ends the attempt: `starting_state_not_stable` |
| `notice` | Each notice, read to its end, then the plan and the limits | Start, or Cancel (`confirmation_declined`) |
| `run` | Stop, the cues, and a question about the place shown | The run's end |
| `interrupted` | A request to wait | The end of the camera run beside the display |
| `panel` | "Is it gone from the headset?" | Comes only if the cleanup is not confirmed |
| `questions` | The questions of this run. `LIVE` has none | Next |
| `watch` | The watch after the run | "Passthrough unchanged" after the count, "Something changed" at any time |
| `confirm` | "You said the passthrough picture changed" | Yes or no |
| `result` | The result in words | Close, after 3 seconds |

- Every button is dead for 1.2 s after its page appears. Start is live after 5 s, and after `--hold-start` is released.
- `--hold-start PATH` keeps Start off until somebody creates that file. The path must be new, not the report's, not a file
  git would list, and in a folder that others cannot write to. After 600 s the window gives up: `start_hold_not_released`.
- `--watch-seconds` is 10, the default, or 30. After a headset-off end, or a cue to take the headset off, the count waits
  for "Headset back on". Later the wearer can pause it with "Taking the headset off".
- The answers become live once the display has started. In a camera run that is the first camera frame, whatever it held.
  **So the window learns of no detection during a run.**
- A question about a place whose cue was never shown is recorded as `not_asked`.
- A notice is shown in full. Only its sentences about the keyboard are replaced.

### The run is a second process

The window starts `camera_hud --window-worker` with the same command line, less the window's own options. For `L-D4` and
`L-D5` it adds the step's cues. The record is spent in this worker, after Start.

- The worker waits for a token on an inherited pipe (`window_worker_not_launched_by_window`). That stops a start by
  mistake. It does not prove who started it: one started by hand still needs a valid record and spends it. The worker
  checks the options once more (`window_worker_arguments_invalid`).
- **Stop takes the display down first.** The report says `cancelled`, `stop_button`, and the exit code is 1.
- **A worker that does not end** gets SIGTERM 15 s after Stop, and SIGKILL 15 s later. The window itself stops a run
  40 s after it should have ended: `--seconds` from Start, plus 10 s for the programs' start, or 13 s for `--camera`. The
  bridge then ends by itself within 13 s, and the window asks whether the panel is gone.
- **After Start there is a saved report with a `window` block,** unless the command itself is killed or crashes. If the
  worker's own report cannot be used, the reason is `window_worker_failed`, `window_worker_ended_without_report`,
  `window_worker_report_invalid`, `window_worker_unresponsive` or `window_worker_not_launched`.

### What is checked before the window opens

The window asks whether the record would be granted (`RunScope.check`). If so, it checks the programs. A refusal is exit
code 2: no window opens, nothing is shown, and **the record is unspent**.

| Refusal | Meaning |
| --- | --- |
| `contract_digest_mismatch` | The helper was built from another contract. [Build it](camera-helper-build.md#build) again |
| `presence_watcher_range_too_short` | The presence watcher cannot run long enough. Build it again |
| `helper_digest_mismatch`, `presence_watcher_digest_mismatch` | The file was replaced just now, between the check of the manifest and this one |

- The presence watcher is checked for `L-D4`, `L-D5` and `LIVE`.
- If the record would be refused, no program is run. The window opens, and Start refuses by name. The windows with
  [a camera run beside them](#a-camera-run-beside-the-display) refuse some records earlier.
- **At a terminal there is no such check.** The first two faults are found there only after the record is spent.
- **Every new build makes the manifest and its records out of date.** A run then stops at check 6 with
  `scope_manifest_not_verified`, and the record stays unspent. So after the last build comes a new manifest, then a new
  record ([the order](../guides/camera-hud.md#the-operators-rebuild)).

### Signals to the window

- One signal ends the run. The report is written without waiting for Close, and the exit code is 128 plus the signal.
- If the connection to the desktop breaks, the window counts it once as SIGHUP. A run that is still going is stopped,
  and the report is written with exit code 129. If the run had already ended, its own code stays.
- A second signal while the display is coming down gives 143. A hang-up can count as one or two, so it gives 129 or
  143.
- Before Start the run is `cancelled`, `signal`, and the record is unspent.

### The `window` block

It has schema 4. The keys are `WINDOW_KEYS`, `WATCH_KEYS` and `PAIRED_KEYS` in `hud/display_guide.py`. What the names
do not say:

- `ended_by` is `run`, `stop_button`, `cancel_button`, `window_closed`, `signal`, `not_started`, `start_hold_timeout`,
  `worker_unresponsive` or `camera_half_ended`.
- `first_presented_ns` in a camera run is the first frame taken, whatever it held.
- `start_up` counts from the bridge's start. It is null in a synthetic run.
- `headset` belongs to the app's window and is null in the other runs.
- `late_events` counts what arrived after the run's end. It changed no page.

### A camera run beside the display

The picture (L-D2) and the targets (B4) run by window together with a camera run that shows nothing. It is the worker of
`camera_guide`, started through `camera/guided_run.py`.

- It needs `--allow-camera-input` and a file of its own, `--camera-report`. `--camera-seconds` is 1 to 30, by default 30.
  `--camera-region` and `--camera-rotation` set what its detector sees. The picture takes no `--stops` here.
- Helper and presence watcher must have the digests in the manifest that the record names. The window reads both files
  first. So it does not open for a record that is missing, broken or made for another manifest (exit code 2).
- It starts when the display has shown its first update. Stop ends both, the display first. If one fails, both end. This
  worker gets SIGTERM but never SIGKILL, because its helper ends at its own limit.
- `window.paired` names the camera report by SHA-256 and size. `ended_pair` says what ended the two: `neither`, `window`,
  `display_half`, `camera_half` or `camera_not_started`. After a clean end the block also holds the counts for the picture
  (`canary`) or the solver's numbers (`alignment`).
- `camera_opened` is true when the camera helper was started, or when the window cannot know. The report's own
  `camera_derived` stays false, because it is about what the panel showed. `window.paired.camera_derived` is true when
  that block holds counts or numbers from camera frames.
- If a signal ended the camera run, that run is `cancelled`, `signal`. If it had already failed, finished or been
  stopped, it keeps its status, with the signal in `signal_recorded`. A signal at the very start usually counts as the
  window's stop: `stopped`, `stopped_before_launch`.
- `cleanup_ok` false in the camera report, after an end while its helper was still starting, means that the helper never
  confirmed its end. Its processes were still removed (`worker_tree_reaped` true).
- A camera report that cannot be written goes to stderr, and the exit code is at least 1.

## The app's window

`--window --camera --step LIVE` opens the app's window. It ran on the headset for the first time in session 2
([E119](../evidence/e119.md)): its pages, Stop and "Start again" worked, and its readings of the charger and the heat
had values on that SteamOS (0.5.12). The wearer has said nothing yet about how it looks. In a build from before #202
`LIVE` has the plain headset window and plain boxes. The guide says [what the wearer
sees](../guides/camera-hud.md#the-apps-window) and when "Start again" is offered.

The app is a view of the same window (`create_window(view=...)`). Start, Stop, the end and the report have one copy, in
`display_window.py`.

- **While a run is on, Stop is the only button.** Nothing from a camera frame reaches the page. The names on the last page
  come from the finished report.
- **Its words are in `hud/app_words.py`.** `PROBLEMS` turns a refusal's name into what happened and what to do. A new
  refusal name needs a line there, or a prefix that covers it.
- **Its look is in `hud/app_look.py`.** Red is for Stop alone. `tests/test_app_look.py` checks the contrasts. The
  boxes of `LIVE` are drawn [in the same look](box-panel.md#the-apps-look) and
  [glide](box-panel.md#how-the-apps-boxes-move), at a terminal too. `look_of`, `pictures_of` and `sure_of` in the
  command decide this.
- **Further runs** take their records from `--next-record PATH`, up to nine times. Each is spent at its own Start. The
  second run's report has `-2` in its name, the third `-3`. The exit code is the highest of all runs.
- **"Start again" is held back by name:** `no_further_approval`, `report_place_taken`, `next_run_not_prepared`,
  `steamvr_restarted`, `steamvr_not_read`, `headset_throttled`, `charger_off`, `report_not_saved`, `run_not_as_planned`,
  `view_not_confirmed`, or the next record's own refusal. Before the first run only `steamvr_restarted` holds Start back.

**Readings of the headset** come from `/proc` and `/sys` alone: the processes `vrcompositor`, `vrserver` and the
tracking service, the charger, the battery, the cooling and the highest CPU temperature. The app reads every 5 s
before a run, at Start, every 15 s during it for warnings only, and afterwards. Each reading has a thread of its own,
so one that hangs never keeps Stop waiting.

`window.headset` has `before`, `after`, and `compositor_same`, `server_same` and `tracking_same`. Null means not read.
The tracking service is `XRService`, whose main thread is named `XRServiceLoopTh` on the headset. The app looks for
both names since #207, and in session 3 `tracking_same` was true for the first time ([E120](../evidence/e120.md)).
Before, it was always null there. The block holds no process number. A tracking service that restarted is named on the
last page (`tracking_restarted`). Whether the view is normal is for the wearer to say.

**Two safety rules for whoever changes the pages:**

- A second press on the same spot must never undo the first. So Start stands lower than Stop.
- "Are the boxes gone?" comes up where Stop was pressed. Its answers stay dead until nobody has pressed for 2.5 times the
  usual wait.

<a id="the-app-from-its-icon"></a>

## The app from its icon (`--app`)

The [guide](../guides/camera-hud.md#the-app-from-its-icon) says how to install it and what the wearer sees. The launch
screen is in `hud/app_launch.py`, drawn by `hud/app_retro.py`. The record is written in `runtime/app_start.py`.
It ran on the headset for the first time in session 7, in six runs ([E124](../evidence/e124.md)).

```bash
.venv-replay/bin/python scripts/camera_hud.py --app \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --region 0.07,0.33,0.93,0.97 --rotation 90 \
  --alignment=1.093121,0.874402,0.012310,-0.031077,0
```

| Option | Meaning |
| --- | --- |
| `--manifest`, `--region`, `--rotation`, `--alignment` | Required, the same for every run |
| `--pictures copies`, `copies-in-turn`, `copies-in-room`, `copies-by-box`, `shared`, `shared-shown` or `vulkan` | The way of the pictures ([in turn](overlay.md#copies-in-turn-2027-01-01), [in the room](overlay.md#copies-in-room-2027-01-01), [a panel for each box](overlay.md#copies-by-box-2027-01-02), [shared](overlay.md#shared-pictures-work-order-item-l42-2026-12-25), [Vulkan](overlay.md#vulkan-pictures-2026-12-28)), for the run's process. Copies unless given |
| `--longest SECONDS` | The longest time on offer, 100 to 1,800. Unless given, and at most: 100 with copies of any kind, and 1,800 with any other way |
| `--runs DIR` | Where records and reports go: `artifacts/camera-hud/app` unless given |
| `--layout`, `--detector` | The box panel and `yolox-nano` unless given. The strip is refused |

Any other option of a run is a usage error. So are `--runs`, `--pictures` and `--longest` without `--app`. Opening the
app writes no record and launches nothing.

**A press on Start** goes through these checks:

1. The headset's readings. `steamvr_restarted` and `headset_throttled` refuse, `steamvr_not_read` only after a run, a
   missing charger never. Then `display_rests`: until 120 seconds (`APP_RESTS_SECONDS`) after a display error that a
   run's `run_guard` noticed, whether that ended the run or not. The page asks for the rest as well (`AppLaunch.rests`)
   and keeps Start dark meanwhile. The rest is not written down, so an app that is opened anew knows nothing of it.
2. The run's own command line. Then the record is written, and `RunScope.check` says what it would be answered, which
   spends nothing. Then the pinned helper and watcher are checked. Cancel leaves what was made unused.
3. Only then does the run's process start. It verifies and spends the record as it does a staged one.

A refusal brings the launch screen back with a sentence (`app_words.start_refused`). A record that was already written
stays unspent and runs out.

**The record** is like a staged one: step `LIVE`, one run, the chosen seconds, the presence watch required, valid for
the run's minutes, rounded up, and five more. Its `approval` is `app-start-STAMP`, the time of the press in UTC.

| File in `artifacts/camera-hud/` | What it holds |
| --- | --- |
| `app/run-STAMP-record.json` | The run's record |
| `app/run-STAMP.json` | The run's report, saved when the question after the run is answered |
| `app/app-TIME-PID.log` | What the app printed, also a report that could not be saved. The last two are kept, and any whose start still runs |
| `app.lock` | Empty. Its lock says that the app is open |
| `app-settings` | The icon's settings, read and never run |

- **After a planned end** (`completed`, `presence_ended`, or `cancelled` by Stop), with the boxes confirmed gone, one
  page takes the place of the watch. Its answer is the watch's in the `window` block, with `watch_seconds` 0. After
  any other end the watch takes 5 seconds in these runs (`APP_WATCH_SECONDS`). `--watch-seconds` still takes 10 or 30.
- **A note about the last run** stands on the launch screen if SteamVR's compositor or server did not outlive it, or
  if its record was spent and there is no report.
- **The exit code** is the highest of the runs' own, so 1 after a Stop. It is 2 if the app could not open or go on, or
  for wrong arguments, and 3 if another one is open.
- **The icon** (`scripts/install_app_icon.sh`) goes under `XDG_DATA_HOME`, else `~/.local/share`. Its files carry the
  mark `X-SightCircuit=1`, and a file without it is neither replaced nor removed. `scripts/start_app.sh` checks the
  settings, runs the command, passes signals on to it and returns its exit code.

### What the app watches itself

Only in runs of the app from its icon, from the run's start to its end (`runtime/run_guard.py`):

- **The kernel's journal,** through a child `journalctl -k -f -n 0 -o cat`, run as the headset's own user. It looks
  for a line with `dpu` and, after it, `vblank timeout`. Nothing else of the journal is kept, shown or saved. The
  child ends with the run, with the first such line, or with the app.
- **`MemAvailable`** in `/proc/meminfo`, every 5 seconds: a fall of more than 10^9 bytes since the run's start.

The first of them ends the run as Stop does. The report is then `cancelled` with the reason `display_error` or
`memory`, also in `window.ended_by`. If the run was already at its own end, its result stands, and one line on the
page names what was noticed. A watch that cannot be held ends no run. On the headset the journal could be followed in
session 7, and two runs ended half a second after such a line ([E124](../evidence/e124.md)).

The `window` block of these runs has one more key, `run_guard`:

| Field | What it says |
| --- | --- |
| `display_watched` | Whether the journal was followed to the run's end, or to the line. False without `journalctl` or the right to read the journal, or if it ended by itself |
| `memory_watched` | Whether every reading of the memory was there |
| `noticed` | `display_error`, `memory`, or null |
| `after_seconds` | The seconds from the run's start to that, or null |
| `ended_run` | The same as `noticed` if that ended the run, else null |

## Known limits

These small faults are known and left for a later build. None of them holds back a step.

| What happens | What to do |
| --- | --- |
| At a terminal, `--camera` with a helper from another contract is refused only after the record is spent. Nothing is shown | Use the window, which checks first. At a terminal, [check the helper](../guides/camera-hud.md#the-operators-rebuild) before a record is staged |
| A run that was refused, or stopped by the cheap checks, has `cleanup.ok` false, although nothing was started | Read `status` and `reason` first. There is nothing to clean up |
| The plain window's last page and every exit code leave out a wearer's No and a reported change of the view | Read `window.final_answers` and `window.watch.answer` before the next step |
| If the helper dies but the bridge ends well, the window still asks whether the panel is gone | Let the wearer answer. `cleanup.bridge_ok` true says that the bridge took it down |
| Ctrl-Z or a hang-up at the very start of a run with a camera run beside it: the camera report calls it the window's stop | Read the display report. It says `signal` |
| A second Ctrl-Z after the report is written can suspend the command as it leaves | Type `fg`, and it ends. Nothing is shown any more |
| The alignment solver does not check that its camera file belongs to the display report | Compare the file's SHA-256 with `window.paired.camera_report.sha256` |
| Staging does not check that a record's alignment came from a solved B4 | Compare the numbers with the solution's before a record is staged |
| With a camera run beside it, the window takes that run's program digests from the record and manifest it reads before it opens. If both were swapped then, and put back before Start, nothing would notice | Touch neither file while a window is open |

The camera helper has one more, about [a hung call](camera-helper.md#stops-and-hung-calls). The bridge has its own, about
[an unanswered hide](overlay.md#no-show-over-an-unanswered-hide) and about [calls that block](overlay.md#limits).
