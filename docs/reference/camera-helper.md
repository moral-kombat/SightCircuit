# Camera helper reference

The camera helper, `sightcircuit-camera-helper`, reads the Arcturus Vision Camera, an add-on for the headset with two
cameras, through the Arcturus camera SDK and hands the frames to Python. It is the only SightCircuit program that
links the SDK's Client Library. CI runs the same program with a fake camera, which needs no SDK.

This page is for whoever starts the helper from a program, reads its records or meets one of its refusals. To
build or change it, read [building and changing the camera helper](camera-helper-build.md).

| You want to | Read |
| --- | --- |
| Change the helper or its contract | [If you change the helper](camera-helper-build.md#if-you-change-the-helper) |
| Build it | [Build](camera-helper-build.md#build) |
| Look up an option, a record, a refusal or an exit code | [Modes, records and exit codes](#modes-records-and-exit-codes) |
| Understand `contract_digest_mismatch` | [Refusal by contract digest](camera-helper-build.md#refusal-by-contract-digest) |
| Find out why a run hung or ended early | [Stops and hung calls](#stops-and-hung-calls), [how an export ends](#how-an-export-ends) |
| Use it on the headset | The guides: [metadata probes](../guides/camera-probe.md), [recognition without a display](../guides/camera-recognize.md), [rebuild before a displayed run](../guides/camera-hud.md#the-operators-rebuild) |

## What the helper may touch

- **Files:** it writes no file except one empty lock file. It saves no image.
- **Pixels:** only `--export-frames` reads them. It writes them only to a pipe or a socket, meant for the
  process that started it. The other modes map no buffer. `--query-gpu` reaches no camera at all.
- **Camera settings:** it reads them and writes none. It never asks for exclusive control and never touches
  the red recording LED.
- **Calibration and auxiliary JSON:** it reports their sizes, and a SHA-256 of the calibration. It copies
  neither.
- **Gates:** it opens none. The HUD shows boxes or labels from camera frames only in a run that a
  [one-run record](one-run-record.md) lets through. The two probe modes read no pixel. By
  the owner's [decision](../poc-scope.md#approvals-and-sessions) they are outside the camera gate.
- **The SDK:** section 3 of the [SDK agreement](../../third_party/arcturus-camera-sdk/AV1CameraSDK-LICENSE.md)
  binds every run. This repository and its CI never redistribute, commit, cache, fetch or build the Client
  Library.

<a id="what-this-page-does-not-authorise"></a>

**This page authorises no step on the headset.** Every camera run needs the owner's approval. None is ever
started from a cloud session or by the [guarded agent](../agent-on-frame.md) on the headset.

Only the [Frame manager](../glossary.md#people-and-sessions) builds the real helper, on the headset, from the SDK
folder that Arcturus delivered. The reason: the guard of that agent does not treat files linked with the SDK as
private.

**Nothing here is a result from the headset unless the sentence says so.** The tests run in the cloud with the fake
camera. The real helper has run on the headset since November 2026. The present version, 4, was built and used there
since 24 December, in runs of at most 7 min 54 s ([E119](../evidence/e119.md) to [E121](../evidence/e121.md)). Its
longer runs have been checked in the cloud only.

## Modes, records and exit codes

| Mode | What it does |
| --- | --- |
| `--describe` | Prints the facts of the build. Connects nothing; needs no lock, confirmation or runtime directory |
| `--query-gpu` | Asks the Vulkan driver what the GPU path needs to know ([details](camera-helper-build.md#import-strategies-and-the-gpu-query)). No camera, lock, confirmation or runtime directory. Imports, maps and reads no buffer |
| `--hello [--timeout-ms T]` | Connects, does the handshake, reads the control state once and disconnects. The frame reader stays off |
| `--probe-frames N --max-seconds S [--interval-ms M] [--timeout-ms T]` | As `--hello`, then reads the metadata of up to N frame sets. Each set is released before the next pass. The control state is read again at the end |
| `--export-frames --max-seconds S --max-frames N [--fps F] [--cameras C] [--pixel-path P] [--timeout-ms T] [--parent-confirmed]` | Sends converted frames to the parent process as [packets](#the-export-mode) |

| Option | Allowed | Default |
| --- | --- | --- |
| `--probe-frames N` | 1 to 50 frame sets | Required |
| `--max-seconds S` | 1 to 10 in the probe, 1 to 1800 in the export | Required |
| `--interval-ms M` | 100 to 1000: one pass every M ms, in the probe | 200 |
| `--max-frames N` | 1 to 18000 frames (not sets), in the export | Required |
| `--fps F` | 1 to 10 a second, in the export | 5 |
| `--cameras C` | `0`, `1` or `0,1`, in the export | `0` |
| `--pixel-path P` | `auto`, `cpu_linear` or `gpu_convert`, in the export | `auto` |
| `--timeout-ms T` | 1 to 10000, for the connection and each command | 2000 |
| `--parent-confirmed` | Export only: the parent process gave the confirmation | Off |

A run has exactly one mode. An unknown option, a value out of range or an export option in another mode ends
the run with exit 64. `--help` prints the usage. The fake build also takes `--fake-scenario NAME`.

### How a run starts

The first check that fails names the refusal, so the order matters:

1. The graphics driver's shader cache is turned off. Standard output is kept for records or packets; what
   libraries print goes to standard error.
2. The helper asks for SIGTERM when its parent ends. A closed pipe does not kill it, and Ctrl-Z does not
   suspend it.
3. Core files are turned off, and that is checked.
4. The arguments are read. `--describe` and `--query-gpu` do their work and end here.
5. The export writes its `protection` record. If step 3 failed, every mode that connects ends
   `core_files_not_prevented`.
6. The export ends `stdout_not_a_pipe` unless standard output is a pipe or a socket.
7. The lock is taken, and then the confirmation is asked.
8. The stop signals are held back and the watchdog is set. Only now does the helper call the SDK.

### Lock and confirmation

**The lock** is `sightcircuit-camera-helper.lock` in `$XDG_RUNTIME_DIR`, never in `/tmp`. It lets one helper
run at a time. `XDG_RUNTIME_DIR` must be:

- an absolute path that does not end in `/`, `/.` or `/..`;
- an existing directory and not a link itself. Links in the earlier parts of the path are followed;
- owned by this user, with mode exactly 0700.

Otherwise the run is refused `runtime_dir_invalid`, or `runtime_dir_missing` when the variable is not set.

**The confirmation.** The helper prints a notice on the terminal and reads a typed `yes` from standard input,
which must be a terminal. No environment variable or piped answer stands in for it, and only one flag does.

**That flag is `--parent-confirmed`,** for the export only: the parent process has asked. The notice then goes
to standard error, and the packets say `confirmation: "parent"`.

### Stops and hung calls

- **Stop signals.** `SIGINT`, `SIGTERM`, `SIGHUP` and `SIGQUIT` are collected between SDK calls. The helper
  turns the reader off, reads the end control state, closes the session and exits 130.
- **Time limits.** Each SDK call has twice the connection timeout plus 50 ms, rounded up to whole seconds,
  plus one second. That is 6 s at the default. Opening the GPU path and each conversion have 10 s.
- **A hung call** ends the helper with exit 124 and a message that was built beforehand. In the metadata modes
  that is a `final` record with `reason: watchdog_expired` and `cleanup_ok: false`. In the export it is an
  `end` packet with reason `watchdog`, and no `final` record follows.

**Known limit:** the message does not say which call hung. To say so in the export would change the contract,
so it waits for a later change that needs a rebuild anyway.

### Bounded writes

A program that stops reading cannot keep the camera open. These rules are for the metadata modes; the export
has [its own](#how-an-export-ends).

- A record waits at most 1 s for room in the pipe, and in the probe never past `--max-seconds`. The `final`
  record waits up to 5 s. If nobody reads by then, there is none. Records go out in pieces of at most 4 KiB.
- A write that does not complete ends the run. The helper turns the camera's reader off, reads the control
  state once more if the probe had made at least one pass, and closes the session. Only the `final` record
  follows; a torn line is ended first.
- Such a run ends `helper_error` with `reason: protocol_stalled`, exit 1. A run that had already failed keeps
  its outcome, reason and exit code. In both cases `protocol_stalled` is `true`.
- A line is at most 8 KiB. A longer record is replaced by an `outcome` record with the message
  `record exceeded 8 KiB`.

### Records

Each record is one line of JSON on standard output; in the export, on standard error. The text is valid UTF-8:
control characters are escaped and bad bytes become U+FFFD. Every record has `report_kind`
`sightcircuit_camera_helper`, `schema_version` 1, `backend` (`fake` or `sdk`), `contract` `camera-helper/1`
and `event`.

| `event` | Content |
| --- | --- |
| `describe` | `build_commit`, `build_dirty` (both null when git could not name the commit; `build_commit_reason` is there then), `sdk_release` (source revision and agreement version; null in the fake), `compiler`, `contract_digest`, the claims (below) |
| `gpu_query` | `opened`, `error`, `gpu`, the claims |
| `protection` | The first line of an export: `core_limit_zero`, `not_dumpable` |
| `hello` | `protocol_version`, `camera_count`, `offline_cal_source`, `offline_cal_size`, `offline_cal_size_within_bound`, `offline_cal_sha256`, `core_limit_zero`, `not_dumpable` |
| `controls` | `phase` (`hello`, `start` or `end`) and `controls`, the control state |
| `frame_set` | The metadata of one frame set |
| `outcome` | A call that did not succeed: `call`, `outcome`, `retryable`, `pass`, `status_error`, `result`, `system_error`, `sdk_message`, `monotonic_ns`, and a `message` for permission denied and camera busy |
| `note` | On standard error, in the export and the query: a `message` from the helper or a library |
| `final` | The last record: how the run went |

**The control state:**

| Fields | What they hold |
| --- | --- |
| `supported_controls`, `current_controls`, `supported_sensor_bit_depths`, `supported_auto_white_balance_modes`, `supported_transfer_functions`, `supported_color_primaries`, `supported_ycbcr_encodings`, `supported_resolution_modes` | Bit masks, written as hex |
| `red_recording_led_enabled`, `sensor_bit_depth`, `auto_white_balance_mode`, `hdr_enabled`, `tone_mapping_enabled`, `transfer_function`, `color_primaries`, `ycbcr_encoding`, `resolution_mode`, `brightness_ev`, `auto_exposure_enabled`, `min_exposure_ms`, `max_exposure_ms`, `min_gain`, `max_gain`, `current_fps`, `current_fps_rounded` | The settings in force |
| `digest`, `digest_input` | A SHA-256 of the state, and the text it is taken from |

The latest exposure and gain are readings, not settings, and are not reported.

**A frame set:**

| Fields | Where |
| --- | --- |
| `pass`, `sequence`, `camera_count`, `pose_valid`, `front_from_head_valid`, `front_from_avcam0_valid`, `velocity_valid`, `cameras`, `host_clocks_before`, `host_clocks_after` | The set |
| `frame_id`, `exposure_timestamp_ns`, `timestamp_seconds`, `width`, `height`, `drm_format`, `pixel_format`, `drm_modifier`, `plane_count`, `planes`, `texture_bounds_valid`, `intrinsics_valid`, `camera_model`, `kb4_valid`, `first_camera_from_camera_valid`, `aux_json_size`, `transfer`, `primaries`, `ycbcr_encoding` | Each camera |
| `offset`, `stride`, `size` | Each plane |
| `monotonic_ns`, `boottime_ns`, `realtime_ns` | Each of the two clock readings |

It never holds exposure seconds, gain, sensor temperature, intrinsics, transforms, poses or auxiliary JSON.
Those are Camera Data, which the probe does not report.

**The `final` record:**

| Subject | Fields |
| --- | --- |
| How it ended | `mode`, `outcome` (null when no connection was tried), `reason`, `detail`, `exit_code`, `cleanup_ok`, `protocol_stalled`, `stop_signal` |
| Counts and bounds | `outcome_counts`, `passes`, `frame_sets`, `bounds`, `sequence_gaps` |
| Changes during the run | `format_changed`, `first_format_change`, `controls_changed_during_run`, `controls_changed_fields`, `controls_digest_start`, `controls_digest_end` |
| Times | `last_frame_set_monotonic_ns`, `first_retryable_after_last_frame_set_monotonic_ns`, `clock_offsets` |
| The reader | `reader_activated`, `reader_deactivated` (`true`, `session_closed`, `deactivation_failed` or `unknown`) |
| Export only | `exported`, `dropped`, `acquire_failures`, `release_failures`, `ready_written`, `pixel_path`, `pixel_path_facts`, `pixel_path_notes`, `cameras`, `confirmation`, `end_packet_written`, `stream_torn`, `consumer_stalled` |
| All modes | The claims; in the fake build also `fake_calls` |

- `mode` is `hello`, `probe_frames` or `export_frames`, and `none` after a wrong argument.
- After a wrong argument, or a hung call in a metadata mode, the record is short: how the run ended, and the
  claims. `outcome` is null then.
- `clock_offsets` holds the smallest and largest difference between each host clock and the frames' own times.
  Unusable times are counted in `invalid_timestamps` and take no part.
- A probe that got no frame set can still end `ok`. Look at `frame_sets` and `outcome_counts`.
- In an export, `bounds` still shows the probe's `interval_ms` (200) and `frame_timeout_ms` (50), which do not
  apply there. The two fields that end in `last_frame_set_monotonic_ns` stay null.

**The claims** say what the helper did not do:

| Field | Metadata modes and query | Export |
| --- | --- | --- |
| `pixels_read` | `false` | `true` |
| `images_saved`, `controls_written`, `exclusive_control_requested`, `led_written` | `false` | `false` |
| `camera_data_fields` | `[]` | `["frame_pixels_to_parent"]` |
| `persistence` | `stdout_only` | `stdout_pipe_to_parent_only` |

### Outcomes and exit codes

| Exit | Outcome | Meaning |
| --- | --- | --- |
| 0 | `ok`, `no_frame`, `not_ready`, `unavailable` | The run ended normally. The last three can be tried again: the camera service had no frame in time, or was not ready |
| 1 | `transport_lost`, `provider_unreachable`, `invalid_metadata`, `helper_error` | The connection was lost or never made, the service sent a count out of bounds, or something else failed |
| 2 | `permission_denied` | Camera access is refused. The record's `message` names what the owner can change: Developer camera access in Camera Switch, and closing Arcturus Vision Camera |
| 3 | `camera_busy` | Another program is connected or holds the cameras. The helper never takes over |
| 4 | `protocol_mismatch` | The camera service speaks another protocol version |
| 5 | none | Refused before any SDK call; see the next table |
| 64 | none | `invalid_arguments`; `detail` names the argument |
| 124 | none | `watchdog_expired`: a call hung |
| 130 | `cancelled` | A stop signal |

There are no other outcomes. In the export the exit code follows the [end reason](#how-an-export-ends). A
failed release of a frame set is always `transport_lost`, and nothing touches the session after it.

| Refusal, exit 5 | Why |
| --- | --- |
| `runtime_dir_missing`, `runtime_dir_invalid` | See [lock and confirmation](#lock-and-confirmation) |
| `helper_already_running` | Another helper holds the lock |
| `lock_open_failed`, `lock_failed` | The lock file could not be opened or locked |
| `confirmation_required` | Standard input is not a terminal |
| `confirmation_declined` | The answer was not `yes` |
| `core_files_not_prevented` | This process could leave a core file |
| `stdout_not_a_pipe` | Export only: standard output is a file or a terminal |
| `watchdog_unavailable` | The watchdog could not be set |

<a id="the-export-mode-s6"></a>

## The export mode

`--export-frames` writes only packets to standard output. That must be a pipe or a socket, so the helper puts
no pixels straight into a file or on a terminal. It cannot see who reads the other end. All records go to
standard error.

### Packets

A packet has three parts:

1. a prefix of 16 bytes, little-endian: the magic `SCCF`, then three 32-bit numbers: the version (4), the size
   of the header and the size of the payload;
2. the header: one JSON object in UTF-8, at most 16,384 bytes;
3. the payload, at most 33,554,432 bytes. Only a `frame` has one: BGR pixels.

`ready` comes first and once, then the frames, then `end`, last and once. Each header starts with `kind` and
has exactly the fields below, in this order.

| `ready` | Value |
| --- | --- |
| `protocol` | 4 |
| `backend` | `fake` or `sdk` |
| `pixel_path` | `cpu_linear`, `gpu_convert`, or `undecided` when the run ended before one was chosen. No frame follows then |
| `build` | Facts of the build and the run, below |
| `delivered_format` | `{"fourcc":"BGR3"}` |
| `cameras` | The selected camera numbers |
| `limits` | `fps`, `max_seconds`, `max_frames`, as requested |
| `confirmation` | `terminal` or `parent` |

| `frame` | Value |
| --- | --- |
| `sequence` | From 1, without gaps |
| `frame_set_sequence` | From 1, one for each exported set; the same on both cameras of a set |
| `frame_id` | The SDK's number |
| `camera_index` | 0 or 1. Camera 0 comes first in a set |
| `exposure_ns` | The SDK's exposure time |
| `monotonic_ns`, `realtime_ns` | The host's clocks when the set was acquired |
| `width`, `height` | At most 4,096 each |
| `fourcc` | `BGR3` |
| `stride_bytes` | `ceil(width/4)*12`: rows are padded to groups of four pixels |
| `buffer_bytes` | `stride_bytes*height`, the size of the payload |
| `derivation` | `cpu_converted` or `gpu_converted` |
| `acquisition_format` | `drm_fourcc`, `modifier` (hex), `plane_count`, `planes` (`offset`, `stride`, `size`), `pixel_format`, `encoding`, `transfer`, `primaries` |
| `dropped_since_last` | Frame sets released without export since the last exported set |

| `end` | Value |
| --- | --- |
| `reason` | See [how an export ends](#how-an-export-ends) |
| `counts` | `exported`, `dropped`, `acquire_failures`, `release_failures` |
| `elapsed_ns` | Time since the export began |
| `digests` | `controls_start`, `controls_end`, `offline_cal`, each only when it was read |
| `confirmation` | As in `ready` |

- `ready.build` holds the facts of `--describe`, `contract_digest` among them. It also holds
  `pixel_path_facts`, `camera_index_mapping`, `frame_timeout_ms`, `presence_gap_ns`, `monotonic_ns`,
  `realtime_ns`, `hello_camera_count` and `controls_digest_start`.
- `camera_index_mapping` is `assumed_avcam0_left`: camera 0 is taken as the left one until the SDK's
  transforms say otherwise.
- `pixel_format` is `nv12`, `nv12_ubwc`, `p010` or `p010_ubwc`; `encoding` is `bt601`, `bt709` or `bt2020`;
  `transfer` is `linear`, `srgb` or `hlg`; `primaries` is `bt709` or `bt2020`.

**When `ready` is written.** With a named pixel path, right after the connection. Under `auto`, after the
first frame set: that set chooses the path and is released without being exported.

**Every run that passed the confirmation writes `ready` and `end`,** also when the pixel path did not open or
the connection failed. Facts that were never read are then null. Only a refusal or an argument error writes no
packet.

**Pace.** The helper takes every frame set at camera rate, with a timeout of 100 ms, and releases each
promptly. It exports one set every 1/F seconds. The others are dropped and counted.

**Limits.** 1,800 seconds and 18,000 frames are the helper's own bounds. The commands have theirs:
`camera_recognize` and `camera_guide` at most 30 seconds and 300 frames, a displayed run at most what its
one-run record says.

### How an export ends

| `reason` | When | Exit |
| --- | --- | --- |
| `max_seconds` | The time is up, or the parent did not take a packet within 2 s (below) | 0 |
| `max_frames` | That many frames were sent | 0 |
| `stop_signal` | A stop signal came | 130 |
| `headset_removed` | Frames had come, then none for 2 s; the camera service's last answer was `no_frame` | 0 |
| `standby` | No frame set for 2 s; the last answer was `not_ready` or `unavailable`, or no set ever came | 0 |
| `sdk_error` | An SDK call failed, a selected camera is missing, or the parent is gone (`protocol_write_failed`) | The outcome's code, at least 1 |
| `pixel_path_error` | The pixel path did not open or could not convert a frame | 1 |
| `consumer_stalled` | The parent stopped reading, with small frames (below) | 1 |
| `watchdog` | A call hung | 124 |

`detail` in the `final` record says more. A 0 becomes a 1 when the cleanup failed. Every code becomes a 1 when
the closing packets were tried and did not go out.

**A parent that stops reading the packets cannot hold the camera.** The helper gives each packet at most 2 s,
and never more than the rest of the run's time. Then it turns the camera's reader off. The reason depends on
the size of the frames:

- With frames as large as the headset's it is `max_seconds`, even when the run's time is not up. A parent that
  reads too slowly gives the same.
- With small frames, such as the fake's, it is `consumer_stalled`.

The `end` packet is then tried for 1 s more, unless a packet was cut off in the middle. `stream_torn` and
`end_packet_written` in the `final` record say what reached the parent.

**Standard error has no such limit.** A parent must read it too. When its pipe is full, the helper waits there,
even with the camera's reader on and past the run's time, and SIGTERM does not end it. `run_export` reads both.

**Taking the headset off.** The SDK has no signal for it, so the helper infers it from missing frames. On the
headset that did not work: frames kept coming after it was taken off ([E100](../evidence/e100.md)). The
[presence watcher](../guides/camera-recognize.md#the-presence-stop---presence-watcher) ends such a run.

### Text from graphics libraries

Standard error must stay JSON lines, but graphics libraries write plain text there. So the helper catches that
text while the GPU path opens (window `gpu_convert_open`) and during `--query-gpu` (window `query_gpu`). Each
line becomes a `note` record with `source` `library_output`, `window`, `message` and `truncated`. It keeps at
most 32 lines for each window, each cut at 1,024 bytes. If there was more, one more note has `omitted_lines`,
`omitted_bytes` and `pipe_full`.

Text written at other times reaches standard error as it is. The Python side counts such lines in
`non_json_lines` and keeps none of them.

### What Python refuses

`run_export` in `sightcircuit/sources/camera_helper.py` launches the helper for every command that exports
frames. Its deadline is the run's time limit plus 10 seconds. Before it launches the export it checks, in this
order:

1. the helper's path: `helper_path_missing`, `helper_not_found`, `helper_inside_work_tree` (inside the
   checkout only `artifacts/` may hold a helper), `helper_not_executable`;
2. the limits and the cameras: `camera_limits_invalid`, `camera_limit_out_of_range:<name>`,
   `camera_selection_invalid`;
3. its own protection against core files: `core_files_not_prevented`;
4. the helper's file, under a manifest: `helper_digest_mismatch`;
5. the helper's [contract digest](camera-helper-build.md#refusal-by-contract-digest): `contract_digest_mismatch`.

The first failure ends the run: `refused` for the contract digest, `error` for the others.

`ExportReader` in `sightcircuit/camera/export_reader.py` then checks every packet. It refuses the first
violation by name and reads nothing more:

| About | Names |
| --- | --- |
| Framing | `truncated_prefix`, `bad_magic`, `unsupported_version`, `header_empty`, `header_too_large`, `payload_too_large`, `truncated_header`, `truncated_payload`, `read_failed` |
| Header | `header_not_utf8`, `header_not_json`, `duplicate_header_key`, `header_not_object`, `header_too_deep`, `missing_kind`, `unknown_kind`, `missing_field:<path>`, `unexpected_field:<path>`, `invalid_field:<path>` |
| Order | `ready_not_first`, `ready_twice`, `packet_after_end`, `stream_ended_without_ready`, `stream_ended_without_end`, `frame_after_undecided_ready` |
| Values | `ready_payload_not_empty`, `end_payload_not_empty`, `limits_differ_from_requested`, `stride_too_small`, `buffer_bytes_mismatch`, `payload_bytes_mismatch`, `sequence_not_consecutive`, `sequence_beyond_max_frames`, `camera_not_selected`, `derivation_mismatch`, `exported_count_mismatch`, `frame_set_sequence_not_consecutive`, `frame_set_camera_repeated` |
| Safety | `core_files_not_prevented`, `contract_digest_mismatch` |

The [recognition guide](../guides/camera-recognize.md#what-the-result-means) says what to do about each reason
in a report.

<a id="the-pipeline-source-l5"></a>

## The pipeline source

`CameraHelperSource` in `sightcircuit/sources/camera_helper.py` makes the left camera a frame source for
`Pipeline`, around `run_export`. The [camera HUD](camera-hud.md) uses it. It opens no gate, and `run_pipeline`
refuses it (`live_image_source_not_approved`).

Its `kind` is `arcturus_camera` and its `source_id` is `arcturus_camera_left`. It takes no other camera:

| Refusal | When |
| --- | --- |
| `camera_source_left_only` | It is built with a selection other than camera 0 |
| `camera_selection_not_honoured` | `ready` names other cameras. No frame was passed on |
| `camera_frame_not_left` | A frame of another camera arrives |

It has two halves, because the supervision takes the process's signals and so needs the main thread:

- `run(emit, stop)` belongs to the pipeline's capture thread. It returns when the export has finished or at
  the stop, and does not wait for the helper to go.
- `supervise()` runs on the main thread. It launches the helper, waits until it is gone and returns the
  report.
- `drive(pipeline, stop)` does both, and raises the run's error after both have finished. The pipeline must be
  latest-only and built on this source (`camera_source_pipeline_mismatch`). If it does not finish after the
  helper, `drive` raises `camera_source_pipeline_still_running`.

One half alone launches nothing: `camera_source_not_attached` when no pipeline attached within 5 s (13 s in
`camera_hud`), `camera_source_not_supervised` when nobody supervises. The source runs once and never retries; a
second call raises `camera_source_already_run`.

| How the helper's run ended | `status` |
| --- | --- |
| `max_frames`, `max_seconds` | `completed`; the last waiting frame is still processed |
| `stop_signal`, after the pipeline's own stop | `stopped` |
| `headset_removed`, `standby` | `presence_ended` |
| `sdk_error`, `pixel_path_error`, `watchdog`, `consumer_stalled` | `error`, with that reason |
| A refusal, the deadline, a failed launch, a non-zero exit | `error`, with `ExportReader`'s or `run_export`'s reason |
| A signal to the process | `cancelled` |

- A `stop_signal` that nobody here asked for comes with exit code 130 and is an `error` (`helper_exit_code`).
- Frames that arrive after the stop are counted (`frames_after_stop`) and not passed on.
- At a presence end the waiting frame is dropped and the sinks are cleared. No result still in flight is
  shown, even while the helper is alive.
- `presence_ended` in the report follows the end reason alone. It stays true when something fails afterwards.

**Treat a false `cleanup_ok` as a failed run, whatever the status.** After a presence end a non-zero exit
means that the helper's own cleanup failed. The report then has `cleanup_ok` and `helper_exit_ok` false, and
`helper_exit_code`.

A frame's `observed_ns` is the host's monotonic time when the frame was acquired. The exposure time is only
reported (`timings.exposure_minus_acquire_ms`) and never used to correct anything.

The report, `camera_helper_source`, holds counts, timings, limits, format metadata and the helper's path,
digest and arguments. It leaves out pixels, the helper's diagnostic lines and the digests of the `end` packet.

## No core files

No process that can hold camera frames, or that decodes a picture or a recording, may leave a core file. It
would be a copy of pixels, which the consent rule forbids saving.

Two settings prevent it. Each is set and then checked:

- the core size limit (`RLIMIT_CORE`) is 0;
- the process is marked as not dumpable (`PR_SET_DUMPABLE` 0). On the headset this one counts: core files go
  to a program there, and then the kernel ignores the limit ([E107](../evidence/e107.md)).

Starting a program resets the second setting. So these native programs set both for themselves and refuse
`core_files_not_prevented` when one fails: the camera helper, the overlay bridge, the presence watcher, the
shared-memory reader and the older camera probe.

- **The helper** refuses before it connects. In an export the Python side also waits up to 2 s for the
  `protection` record. It accepts no frame from a helper that has not said both
  (`helper_core_files_not_prevented`).
- **The live sources** set both right before they open: `ExportReader`, `run_export` and `mirror.capture`.
- **The commands** that can hold a frame, or decode a picture or a recording, call
  `sightcircuit.runtime.coredump.forbid_core_files()` first. `tests/test_coredump.py` fails for a new command
  that does not.

Reports say what holds, as `core_limit_zero` and `not_dumpable`. On Linux a live run or a validation with
either false is refused. On other systems it goes on.

These settings are the only protection: no handler can make an abort safe. `tests/test_coredump_abort.py`
shows that a protected process leaves no core file. CI runs it alone, before the suite.

<details>
<summary>Moved to a page of its own</summary>

- <a id="source-layout"></a>[Source layout](camera-helper-build.md#source-layout)
- <a id="import-strategies-and-the-gpu-query"></a>[Import strategies and the GPU query](camera-helper-build.md#import-strategies-and-the-gpu-query)
- <a id="build"></a>[Build](camera-helper-build.md#build)
- <a id="refusal-by-contract-digest"></a>[Refusal by contract digest](camera-helper-build.md#refusal-by-contract-digest)
- <a id="containment-rules-and-the-tests-that-pin-them"></a>[Containment rules and the tests that pin them](camera-helper-build.md#containment-rules-and-the-tests-that-pin-them)

</details>
