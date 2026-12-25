# Pipeline and runtime reference

For developers: which module and command does what, how a frame moves through the program, what the
timing fields mean, and how a worker process is started and stopped.

Read the [architecture](../architecture.md) first for the overview, and [development](../development.md)
for setup and checks. What has worked on the headset is in the [status](../status.md).

## Python package and pipeline

- **`sightcircuit/`** holds the reusable code. The bodies of the active commands are in
  `sightcircuit/commands/`.
- **`scripts/`** holds the files you run: a thin wrapper for each active command, small checks, build and
  setup helpers, and the
  [paused capture-provider scripts](capture-provider.md#paused-capture-provider-track).
- **No active script imports another, and the library never imports `scripts/`.**
  `tests/test_scripts_boundary.py` checks both. The paused scripts are exempt.
- A script adds the checkout to Python's path itself. So the headset needs the libraries, but no
  installation of this package.

### Modules

The library's top level:

| Module | What it does |
| --- | --- |
| `frame.py` | `Frame`, the only frame type; `DetectionResult`, which every detector returns; `Processed`, which every output receives |
| `pipeline.py` | `Pipeline`, the shared engine, with its `FrameSource` and `Sink` interfaces and its statistics |
| `latest.py` | `LatestSlot`: one item waits at most, and a newer one replaces it |
| `gates.py` | The four gates, all closed: `LIVE_IMAGE_INPUT`, `LIVE_CAMERA_INPUT`, `HARDWARE_MAPPING`, `LIVE_HUD_OUTPUT`. Nothing in this module opens one |
| `context.py` | `CaptureContext`: during a live run the source, format and session must not change |
| `convert.py` | The one rule for native pixels, and the detector's input of at most 960 pixels |
| `detection.py`, `preprocess.py`, `labels.py` | The [detectors](detection.md), their input and their names |
| `evaluation.py` | The scoring for [detector evaluation](detector-evaluation.md) |
| `assets.py` | Downloads models and pictures and checks their checksums |
| `mask_fill_evaluation.py` | Compares [mask fills](hud-development.md#hud-mask-fill-evaluation) offline. The runtime never imports it |
| `overlay.py` | The client of the [overlay bridge](overlay.md), and `OverlaySink`. On its own, the sink starts only a validation bridge |
| `observed_frames.py` | `ObservedFrameClient`: sends the bridge the panel's picture for `camera_hud` |
| `errors.py`, `native_header.py` | Errors with a fixed reason name; the writer of the generated C++ headers |

`sources/`, where frames come from. An adapter passes on the identity that its source declares.

| Module | What it does |
| --- | --- |
| `replay.py` | Decodes a recorded file with PyAV |
| `recording.py` | Reads an MP4 file's structure without its pictures; finds the newest recording |
| `standin.py` | Makes the synthetic clip for [CI's pacing run](development-checks.md#continuous-integration) |
| `camera_helper.py` | Starts the [camera helper](camera-helper.md). `CameraHelperSource` is the left camera as a source, for `camera_hud` |
| `mirror_device.py`, `mirror.py` | The [SteamVR mirror](mirror.md): the device, the read loop, the source and the launcher |
| `session.py` | Read-only [session values](hud-session.md#session-tokens-for-the-mirror-source) for a mirror run |
| `polled.py` | Adapter for a source with `open`, `read` and `close` |

`camera/`, the camera's frames and the runs that show nothing:

| Module | What it does |
| --- | --- |
| `contract.py`, `native.py` | The [helper's frame stream](camera-helper.md) as data, and its C++ header |
| `export_reader.py`, `fake_export.py` | The strict reader of that stream; valid and broken test streams |
| `region.py` | Cuts out and turns a part of the picture; maps the boxes back |
| `confirmation.py` | The notice before a camera run, and the typed answer |
| `first_use.py` | Loads slow libraries before a run starts anything |
| `presence.py`, `presence_standin.py` | The [presence stop](../guides/camera-recognize.md#the-presence-stop---presence-watcher), and its stand-in for `camera_hud --validate` |
| `marks.py`, `recognition_report.py` | The operator's marks; the recognition report |
| `guide.py`, `guided_run.py` | The guided run behind `camera_guide` |

`hud/`, the display:

| Module | What it does |
| --- | --- |
| `contract.py`, `geometry.py`, `render.py` | Layouts, limits and messages; rules for rectangles; the drawing of the edge strip |
| `camera_stage.py` | `CameraHudStage`: the [camera HUD's](camera-hud.md) run and report |
| `camera.py` | Picks the names for the edge strip |
| `boxes.py`, `box_render.py`, `box_font.py`, `box_scenes.py` | The [box panel](box-panel.md): picks the boxes, draws them, and holds its test scenes |
| `box_neon.py` | Draws the boxes of step `LIVE` in [the app's look](box-panel.md#the-apps-look) |
| `box_glide.py`, `box_presenter.py` | [How the app's boxes move](box-panel.md#how-the-apps-boxes-move) and [which of them are sure](box-panel.md#sure-and-unsure-boxes): the rules, and the thread that draws them |
| `box_check.py` | Measures in the SteamVR mirror [how well the app's boxes sit](mirror.md#checking-the-apps-boxes) |
| `alignment_solver.py` | Works out the wearer's alignment from two reports |
| `synthetic_rows.py`, `synthetic_boxes.py`, `synthetic_targets.py`, `synthetic_picture.py` | The displayed runs of `camera_hud` that open no camera |
| `still_panel.py` | One public picture at the panel's place, in validation only |
| `display_guide.py`, `display_window.py` | The window for the displayed steps |
| `app_window.py`, `app_look.py`, `app_words.py` | The app's own window |
| `stage.py`, `mask.py`, `validation.py` | The [HUD with a mask](hud-runtime.md), for synthetic input only |
| `marker.py`, `observation.py`, `scene.py` | The calibration marker and [how it is found](hud-observation.md) in a mirror picture |
| `qualification.py`, `candidate.py` | [Mapping records](hud-candidates.md), checked offline |
| `native.py` | Writes `tools/hud_contract.hpp` |

`runtime/`, everything around a run:

| Module | What it does |
| --- | --- |
| `supervision.py`, `guard.py` | [Start, watch and end a worker](#the-supervision-primitive) |
| `live.py` | `run_report`, the bounded run behind the synthetic run and mirror recognition |
| `synthetic.py` | Generated input and test parts |
| `output.py` | Publishes output files, all or none, and never over an old file |
| `manifest.py` | The [checkpoint manifest](hud-development.md#checkpoint-artifact-manifest) |
| `scope.py` | The [one-run record](one-run-record.md) |
| `sensors.py` | The [sensor sidecar](#run-context-sensor-sidecar) |
| `headset.py` | SteamVR's processes, heat, battery and charger, for the app |
| `coredump.py` | Prevents core files, which could contain camera pictures |
| `window_worker.py` | What the window commands share |

`agent/` holds the [guarded agent's](../agent-on-frame.md) task table, runner, guard and settings. It
uses the standard library only.

### Commands

Run `scripts/<name>.py` from the checkout. An installed package also has them as `sightcircuit-<name>`,
with hyphens; see [commands and entry points](../development.md#commands-and-entry-points-2026-11-07).

| Command | What it does | More |
| --- | --- | --- |
| `camera_hud` | Shows names or boxes from the left camera. `--validate` checks the same path without a headset | [Guide](../guides/camera-hud.md) |
| `camera_recognize` | Recognizes objects in camera frames, shows nothing and writes a report | [Guide](../guides/camera-recognize.md) |
| `camera_guide` | The same, with a window that guides the wearer | [Guide](../guides/camera-guide.md) |
| `replay_window` | Shows a recording or a picture with labels, in a window | [Guide](../guides/replay.md) |
| `mirror_check` | Finds the SteamVR mirror; reads it for a few seconds if asked | [Guide](../guides/mirror-recognition.md) |
| `mirror_recognize` | Recognizes objects in the mirror, without display | [Guide](../guides/mirror-recognition.md) |
| `box_check` | Measures in the mirror how well the app's boxes sit on the things. Shows nothing | [Guide](../guides/box-check.md) |
| `evaluate_detectors` | Compares the detectors on labeled pictures | [Reference](detector-evaluation.md) |
| `frame_session_manifest` | Adds one picture to the private list for that comparison | [Guide](../guides/mirror-recognition.md#compare-detectors-on-frame-stills) |
| `annotate_boxes` | A window to draw the boxes on those pictures | [Guide](../guides/mirror-recognition.md#compare-detectors-on-frame-stills) |
| `live_pipeline` | Runs the pipeline on generated pictures | [Below](#offline-foundation-for-the-minimum-live-poc) |
| `hud_marker_check` | Runs the calibration marker in validation, with nothing shown | [Guide](../guides/hud-checkpoint.md) |
| `hud_marker_observer` | Examines one saved mirror picture (`--analyze-still`) | [HUD development](hud-development.md#observer-scene-precondition-statistics) |
| `hud_validation_report` | Checks a mapping record, or makes one from an observer report | [Records](hud-candidates.md) |
| `fallback_measure` | Runs hide and show cycles in validation (`--validate`) | [Guide](../guides/fallback-measurement.md) |
| `agent_enforcement_check` | Tries the agent guard on its list of cases, offline | [Guide](../guides/agent-enforcement-test.md) |
| `generate_status` | Writes the status page and the generated parts of the README, the architecture page and the evidence catalog | [Evidence](../evidence/README.md#maintaining-evidence) |

- **Being in this table is no approval.** Camera runs and displayed steps follow their guides.
- The headset output of `replay_window`, `hud_marker_check`, `hud_marker_observer` and `fallback_measure`
  is retired. They refuse its options by name.
- `scripts/hud_view_prediction.py` turns a saved view record into a
  [prediction](hud-observation.md#geometric-prediction). It never qualifies a
  mapping.

### How frames move

`Pipeline` connects a source, a detector and the outputs, which are called sinks. The replay window,
mirror recognition, the synthetic run and the camera HUD use it. `camera_recognize` and `camera_guide`
have a loop of their own, with the same waiting slot and the same timing code.

There are two ways to run it:

- **Every frame** (`latest_only=False`): replay without `--realtime`. Each frame is processed, in order.
- **Newest frame only** (`latest_only=True`): live input, and replay with `--realtime`. The source has
  its own thread. One frame waits at most and a newer one replaces it, so nothing queues up.

In both, `max_fps` limits how often processing starts: 5 per second by default, 10 in the replay window.

Live runs also set an age limit, `max_input_age_ms`. It is one second. Then:

1. `CaptureContext` checks each frame when it arrives, before and after detection, and before each sink.
   If its source, format or session differs from the declared one, the run ends.
2. Frame numbers must rise (`frame_sequence_regressed`, `invalid_frame_sequence`), and no frame may come
   from the future (`frame_observation_is_in_the_future`). Otherwise the run ends.
3. A frame or result that is too old is dropped and counted: `stale_inputs_skipped`,
   `stale_results_skipped`.
4. A result expires one second after its frame was observed. It never outlives the run's deadline or the
   calibration.

**When a shown result expires**, the engine calls `clear()` on the sinks. It does so while it waits for
the next frame. While the detector is working it cannot. Then the overlay bridge takes the picture down
by itself: each frame it gets in a live run carries an absolute end time. A slow detector, a settings
message or half a packet cannot extend it. See [expiry](overlay.md#expiry).

For someone who writes a source or a sink:

- A sink has `submit(processed)`. `open()`, `clear()` and `close()` are optional; `close()` must return
  `True`. `clear()` and `close()` are always called at the end, also after a failure.
- The engine keeps a copy of its own of a waiting frame, so a source may reuse its buffer.
- A result always keeps the frame it was made from.
- `Pipeline.discard_pending()` drops the waiting frame and every later one, and the run ends. A run that
  has stopped holds no frame.
- With a HUD mask, the engine counts the mask's checks as `hud_checks`. If the mask left a pixel in
  place, the run ends before the detector sees it (`hud_mask_zeroing_failed`).
- **The engine approves no source.** Each caller asks its own gate first.

The reports of the replay window, mirror recognition and the synthetic run have the engine's statistics as
`pipeline`, from `PipelineStats.report()`. Older field names stay beside it until the report's schema
version changes. A run that fails before its engine starts may have no such block. In a replay report,
`statistics_final: false` means that the worker had not stopped.

The camera HUD's `pipeline` block has no ages, no `processing_ms` and no `inference_ms`. They are under
[`timings`](camera-hud-report.md#timings-and-their-timebases), where `output_age_ms` ends later than here: when the
bridge has been sent the picture.

`tests/test_report_characterization.py` fixes the keys, types, statuses and exit codes in the reports of
the synthetic run, `mirror_check` and `mirror_recognize`. **It must keep passing unchanged.** A report
may gain a key. It must not lose or rename one.

### Latency statistics

The `pipeline` block times every frame that reaches presentation, even one that is then dropped as too
old. All times are in milliseconds.

| Field | From where to where |
| --- | --- |
| `input_age_ms` | From observation (`Frame.observed_ns`) to the start of processing |
| `processing_ms` | From there to a finished result: `prepare` + `detect` + `present` |
| `inference_ms` | The model's forward call alone, as the detector reports it |
| `output_age_ms` | From observation to just before the sinks |
| `stage_ms.prepare` | Making the detector's input; with a HUD mask, also the masking |
| `stage_ms.detect` | The whole detector call, with its own preparation and decoding |
| `stage_ms.present` | Checking the result and drawing it |
| `stage_ms.submit` | Handing the result to the sinks; only for results that reached all of them |

Each field has `count` (frames timed), `samples` (values behind the percentiles), `p50`, `p95` and `max`,
rounded to three decimals. The last three are null until a frame has been timed.

- **Percentiles** use `nearest_rank`: the value at rank ceil(p × n / 100) of the sorted values. So a
  percentile is always a measured value.
- Up to 4,096 frames (`TIMING_SAMPLE_CAPACITY`) they are exact. After that they come from an even random
  sample of 4,096 values. `count` and `max` always cover every frame.
- **An age starts when the source observed the frame**, not when the camera exposed it.
- A number from CI describes CI's machine, never the headset.

### Run-context sensor sidecar

`scripts/sample_run_context.py` writes down the machine's load, heat and power while something else runs,
one CSV row at a time. That helps to explain a run's latency. It does not measure latency and is no
evidence.

```bash
python3 scripts/sample_run_context.py --interval 5 --samples 720 --output NEW_CSV
```

- `--interval` is 0.5 to 60 seconds (default 5) and `--samples` 1 to 7,200 (default 720). `--output`
  creates a file that only you can read and never overwrites one. Without it the rows go to standard
  output. During a session put the file into `artifacts/`: with a new file elsewhere in the checkout the
  next displayed run is refused (`scope_manifest_not_verified`).
- It reads only `/proc` and `/sys`: no camera, no SteamVR process, no service.
- A row has the processor load, temperatures, throttling, clock limits, GPU frequency, power, battery and
  free memory. `utc` and `monotonic_ns` come from one clock reading, so the rows can be laid beside the
  `pipeline` times.
- A missing reading is an empty cell. Only the columns for processor clocks and power rails depend on the
  machine; all others are always there.
- Ctrl-C or SIGTERM ends it after the current row, with exit code 0. The summary goes to standard error.
  Exit code 64 means a value out of range, and 1 (`output_refused`) that the file could not be created.

**On the headset** it ran beside one app window of session 2, on SteamOS 0.5.12. Its columns for
temperature, throttling, battery and charger had values there ([E119](../evidence/e119.md)). About the
other columns no record says anything. The sensor paths come from [two other
projects](../../THIRD_PARTY.md#run-context-sensor-sampler). The sampler is never a task of the guarded
agent.

<a id="offline-foundation-for-the-minimum-live-poc"></a>

## Run the pipeline without a camera

`scripts/live_pipeline.py` runs the shared engine on generated pictures, with a real detector. So it
checks the pipeline, the supervisor and the overlay client together, without a headset. In the activated
[window environment](../development.md#choose-an-environment):

```bash
python -m unittest tests.test_recording_growth_check tests.test_live_pipeline tests.test_bounded_worker tests.test_overlay_cleanup tests.test_display_expiry -v
bash scripts/build_overlay_bridge.sh
python scripts/fetch_smoke_assets.py
python -m scripts.live_pipeline --synthetic-check --validate-overlay --seconds 3
```

The last command prints a report with `status: completed`, `cleanup_ok: true` and about 15
`frames_processed`. An earlier run is recorded in [E66](../evidence/e066.md).

| Option | Meaning |
| --- | --- |
| `--synthetic-check` | Do the run. Without it nothing happens: `not_run`, exit code 3. The last three options need it |
| `--seconds N` | 1 to 60, default 3 |
| `--validate-overlay` | Also send the results to the overlay bridge in validation mode, which starts no VR |
| `--synthetic-hud` | Use the [synthetic HUD mask](hud-development.md#synthetic-hud-validation-counts) and count its checks |
| `--detector NAME` | A [detector's](detection.md) name, `real` for the default one, or `fixture` for none |

Exit code 0 means `completed` with a proven cleanup, and 1 any failure. After Ctrl-C it is 130, after
SIGTERM 143.

**The only source it accepts is a synthetic one.** Anything else is refused with
`live_image_source_not_approved`. Never declare a real source as synthetic to get past this. The limit
stays until it is proved who owns a source's pictures, when they are complete and that our own display
cannot get into them, and until the owner has approved the concrete test.

### Watch a growing recording

`scripts/recording_growth_check.py` tests whether an MP4 file grows in complete parts while it is being
recorded. It reads the file's structure, never its pictures. Without a mode it does nothing.

| Option | Meaning |
| --- | --- |
| `--observe MP4` | Watch this file |
| `--watch-directory DIR` | Wait for one new `*_stereo.mp4` and watch it. Old clips are ignored. More than one new clip is refused (`multiple_new_recordings_require_explicit_selection`) |
| `--wait-for-new N` | How long to wait for it: 1 to 120 seconds, default 15 |
| `--seconds N` | How long to watch: 1 to 30 seconds, default 15 |

Exit code 0 is `fragment_growth_observed`, 2 is `no_new_recording` or `insufficient_fragment_growth`, 1
an error and 3 `not_run`.

A good result shows only that the file kept growing. It does not prove that the pictures in it are
complete, and it approves no live source. **No new recording test is planned.** The
[old procedure](../history/device-handoffs.md#proposed-recording-growth-test) is kept, but paused.

<a id="the-supervision-primitive"></a>

## How a worker is started and stopped

Several commands do their work in a second process, the worker, so that it can be ended in time even if
it hangs. The launcher starts it, ends it and checks its report. `sightcircuit/runtime/supervision.py`
does this for one child process. `sightcircuit/runtime/guard.py` adds a guardian on Linux: a process
between the two that ends the worker if the launcher itself is killed. It notices that through a pipe,
which closes when the launcher dies.

**For a new command, use `guard.supervise`.** The synthetic run, `hud_marker_check`, `fallback_measure`,
`recording_growth_check` and `replay_decode_check` do. The launcher of the three mirror commands and the
camera helper use `supervise_owned` directly, without a guardian. The agent runner takes only the signal
handling and the process group from it. The paused capture supervisor and `scripts/shm_capture_check.py`
have copies of their own.

In the launcher:

- Supervise from the main thread. The signal handlers are put back afterwards.
- If the worker starts helper programs, pass `descendants=True`. That needs Linux.
- Give a check function for the report. It gets the report and the worker's exit code, and it must compare
  the two: the supervisor does not. It must be a module-level function in `scripts/` or `sightcircuit/`,
  because the guardian imports it by name.
- A report is accepted only if it is complete, at most 256 KiB, and passes that check.

In the worker:

- Call `stop_on_signals()` once, early. It returns the stop event and tells the supervisor that the
  worker is ready ("armed").
- **Never call `Event.set()` in a signal handler.** It can [lock up the
  worker](development-checks.md#held-signal-flake-root-cause-2026-11-08). `stop_on_signals()` sets the
  event from another thread. A program that is not a supervised worker can also call
  `supervision.stop_on(event)`, which does the same.
- Ask `guard.cleanup_budget(default)` how long a cleanup step may take. Under the guard the answer is
  four seconds, or `default` if that is longer. Run alone, it is `default`.
- Send progress as lines `{"event": "progress", "report": {...}}`. The last line is
  `{"event": "result", "report": {...}}` or a plain JSON report. A line may have at most 256 KiB.
- `enter_worker()` asks Linux for a SIGTERM when the supervisor dies. The mirror's worker uses it.

A worker inherits three variables: `SIGHTCIRCUIT_ARMED_FD`, `SIGHTCIRCUIT_COOPERATIVE_GRACE` and
`SIGHTCIRCUIT_SUPERVISOR_PID`. These functions read them.

### Signals

**Ctrl-Z ends a supervised run. It does not pause it.**

| Who | Signals | What happens |
| --- | --- | --- |
| Supervisor (`RECORD_AND_POLL`) | Ctrl-C, Ctrl-Z, Ctrl-\\, SIGTERM, a closed terminal | Cleanup and report, even if the program was started with the signal ignored |
| Launcher, inside `sigterm_cancels()` | SIGTERM, Ctrl-\\ (SIGQUIT) | Raises `StopRequested`, as Ctrl-C raises `KeyboardInterrupt`. `cancelled()` records either one |
| Worker, after `stop_on_signals()` | SIGINT, SIGTERM | Sets the stop event |
| Agent runner (`RAISE_ON_SIGNAL`) | SIGINT, SIGTERM, SIGHUP | Raises an exception. An ignored signal stays ignored, so `nohup` works |

The supervisor only notes a signal and looks for it every 20 milliseconds. So none is lost while a
process starts, is cleaned up or writes its report.

### How a worker ends

| Step | Worker | Guardian |
| --- | --- | --- |
| Wait until it is ready; not after a time-out | 1 s | 1 s |
| Send SIGTERM, wait for its end and its report | 5 s | 10 s |
| Terminate the process group | 1 s | 1 s |
| Kill it | 1 s | 1 s |
| Read the rest of the report | 1 s | 1 s |

- The guardian also gets eight seconds more than the worker's whole limit, for its own start and end.
- The whole limit of the synthetic run is 15 seconds, plus `--seconds`, plus 5. For the growth check it
  is the wait, plus `--seconds`, plus 5.
- The mirror's worker has half a second to finish after SIGTERM, and the camera helper three seconds.

### Read the supervisor's report

| Field | Meaning |
| --- | --- |
| `status`, `exit_code`, `reason` | How the run ended |
| `cleanup_ok` | `true` only if a clean end was proved |
| `worker_pid`, `worker_exit_code` | The worker process |
| `worker_armed` | It had said that it was ready |
| `worker_reaped`, `worker_tree_reaped` | The worker, and its whole process group, are gone |
| `worker_termination_requested`, `worker_forced_termination` | It was told to stop; it ended by force |
| `report_reader_stopped` | Nothing holds its output any more |
| `supervisor_elapsed_seconds`, `worker_supervision_elapsed_seconds` | The whole time; the worker's part |
| `parent_death_containment` | `linux_lifeline_guardian`, or `unavailable_on_this_platform` |
| `guardian_…` | The same for the guardian: `pid`, `armed`, `reaped`, `exit_code`, `forced_termination`, `status`, `report_reader_stopped`, `reason` |

If the supervisor found nothing wrong, `status` and `exit_code` are the worker's own. They can still name a
failure of its work. Otherwise `status` is one of these. `cancelled` exits with 128 plus the signal's
number, all others with 1.

| Status | Meaning |
| --- | --- |
| `cancelled` | A signal ended it |
| `stopped` | The caller ended it |
| `timed_out` | Its time was up |
| `supervisor_lost` | The launcher died |
| `worker_exited_with_open_report_pipe` | The worker ended, but another process still held its output |
| `invalid_worker_report` | The report was not accepted |
| `guardian_failed` | The guardian ended without a usable report |
| `cleanup_failed` | The run was good, but a clean end was not proved |
| `error` | Anything else; see `reason` |

- **`worker_forced_termination: true` or `cleanup_ok: false` means that a clean end was not proved**,
  even if the process is gone. After a time-out it never is.
- `worker_reaped: true` says only that the process is gone. It does not prove that a source, a camera or
  a display was closed properly.

### What the supervisor cannot do

- If only the guardian is killed, the supervisor
  [ends the worker's group](../lifecycle-review.md#marker-stop-and-guardian-loss-2026-11-01) itself. The
  report stays `guardian_failed` with `cleanup_ok: false`.
- If the supervisor and the guardian are both killed, or a helper program leaves its process group,
  nothing guarantees the cleanup.
- A process that is stuck in the kernel cannot be killed. The report says so. No test produces one.
- The times above are settings, not guarantees.

These rules were tested in the cloud, with real processes that hang, are killed or lose their launcher
([E67](../evidence/e067.md), [E68](../evidence/e068.md)).
