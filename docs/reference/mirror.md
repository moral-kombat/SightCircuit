# Mirror acquisition and recognition reference

For developers who change or test the two mirror commands, and for anyone who reads their reports. The
steps for the headset are in the [mirror guide](../guides/mirror-recognition.md).

The SteamVR mirror is a virtual video device with the picture that SteamVR shows, our own panels included
([E18](../evidence/e018.md)). It is a diagnostic now, and a source of pictures for
[comparing detectors](detector-evaluation.md#detector-evaluation). The HUD uses the camera, not the
mirror.

**A mirror picture does not prove a live camera.** The reports say `physical_camera_identity: unverified`
and `camera_timestamps_available: false`.

| | `mirror_check.py` | `mirror_recognize.py` |
| --- | --- | --- |
| Without `--capture` | Looks for the mirror and opens nothing | The same |
| With `--capture` | Reads pictures | Reads pictures and recognises objects |
| Needs | Only Python | `.venv-replay` and the downloaded models |
| Pixel formats | All that are [listed below](#existing-steamvr-mirror-diagnostic) | RGB3 and BGR3 |
| `--seconds` | 1 to 10, default 10 | 1 to 10, default 10 |
| Pictures a second | At most 10 read | At most 10 read, 1 to 5 recognised (`--max-fps`, default 5) |
| Whole time limit | `--seconds` + 3 | `--seconds` + 15, to load the model |
| `--preview` | The last picture, grey, at most 640 pixels | The last result with its boxes, in colour, at most 640 pixels |
| `--still` | Not available | The same picture without boxes, in the mirror's own size |
| Good result | `captured` | `recognized` |

Neither opens a window or a panel, or uses OpenVR.

<a id="existing-steamvr-mirror-diagnostic"></a>

## How the mirror is found and read

**Finding the mirror.** The search reads only `/sys`. A device is a candidate if it is virtual and its
name is `SteamVR`. `discovery.status` is `candidates_found` or `unavailable`, and `discovery.candidates`
lists what was found. A device that has the name but is not virtual is listed under
`unverified_named_nodes` and is never opened.

If there are several candidates, choose one with `--device`. Any other path is refused
(`unverified_device`). There is no fallback to a physical camera.

**Reading it.** This works on Linux, on x86_64 and ARM64, with a v4l2loopback device that supports
`read()`.

- The device is opened for reading only, without blocking. The tool asks for its abilities and its format
  (`VIDIOC_QUERYCAP`, `VIDIOC_G_FMT`) and then calls `read()`. It never changes the format, sets up
  buffers or starts the stream.
- **Do not wait with `poll()` or `select()` before the first read.** Some v4l2loopback versions start
  only inside that first `read()`, so the wait would never end. An early version waited and got no
  picture ([E11](../evidence/e011.md)); without the wait, pictures came ([E12](../evidence/e012.md)).
- Formats: GREY, NV12, NV21, YU12, YV12, YUYV, UYVY, YVYU, VYUY, RGB3 and BGR3. Others and interlaced
  pictures are refused with `unsupported_format`; `observed_format` in the report says what the device
  offered.
- Limits: 64 MiB for a picture, 16 Mi pixels, 8,192 pixels a side.
- A device that changed since it was found is refused (`device_changed`). If the format changes during
  the run, the run ends (`format_changed`).
- The process must not be able to leave a core file, because it could contain a picture. If that cannot
  be ensured, nothing is read (`core_files_not_prevented`).

In the report, `frames_read` counts complete pictures. `read_attempts`, `would_block_reads`,
`interrupted_reads` and `short_reads` are counted apart from it. `grayscale_sample_changes` counts how
often the picture had changed. That does not prove a live camera either.

## Launch, time limits and report

Both commands use `launch` in `sightcircuit/sources/mirror.py`. It picks the device, reserves the output
files, runs the worker and publishes the files. The worker is a second Python process under the
[supervisor](pipeline.md#the-supervision-primitive).

A run can be stopped with Ctrl-C, SIGTERM, Ctrl-\\ or Ctrl-Z, or by closing the terminal. The worker then
has half a second to finish. After that its process group gets one second to end and is then killed. A
stop that comes before the worker is ready first waits up to one second for it.

| `status` | `reason` | Meaning | Exit code |
| --- | --- | --- | --- |
| `discovery_only` | None | It only looked | 0 |
| `captured`, `recognized` | None | It worked, and the cleanup is confirmed | 0 |
| `no_frames` | None | The device gave no picture | 1 |
| `stale_input` | `all_selected_observations_stale` | Every picture was too old | 1 |
| `stale_input` | `last_observed_input_too_old` | The last picture was too old when the run ended | 1 |
| `unavailable` | `mirror_unavailable` | There is no mirror | 1 |
| `timed_out` | `worker_deadline` | The whole time limit was used up | 1 |
| `cancelled` | `signal` | Stopped; `signal` has the number | 128 plus that number |
| `error` | `worker_exited_without_result` | The worker ended without a report | 1 |
| `error` | `worker_exit_failure` | Its report and its exit code did not agree | 1 |
| `error` | `worker_did_not_exit` | It survived the kill; `worker_reaped` is `false` | 1 |
| `error` | `ambiguous_device`, `unverified_device`, `device_changed` | Several mirrors, a path that is not one, or a device that changed | 1 |
| `error` | `unsupported_driver`, `unsupported_capabilities`, `unsupported_platform` | Not SteamVR's mirror driver, or not a computer this reader supports | 1 |
| `error` | `unsupported_format`, `invalid_format`, `format_changed` | The picture format is not one it reads, does not add up, or changed | 1 |
| `error` | `stream_ended` | The device stopped sending | 1 |
| `error` | Any other | See `error` | 1 |

Wrong options, such as `--preview` without `--capture`, give exit code 2. What the worker reported before
a time-out or a crash stays in the report. `worker_elapsed_ms` is how long the worker ran. The other
`worker_…` fields and `cleanup_ok` are [the supervisor's](pipeline.md#read-the-supervisors-report).

## Output files

Nothing is saved without `--preview` or `--still`.

- Each needs a new `.png` path in an existing folder. Otherwise the run stops before the worker starts
  (`invalid_preview_path`, `invalid_still_path`). The two must be different files.
- The worker writes a temporary file after the device is closed. The launcher puts it in place only after
  a good run with a confirmed cleanup. **An existing file is never replaced**, even if it appeared during
  the run.
- With two files, both are published or neither. If one cannot be put in place, the reason is
  `preview_publish_failed` or `still_publish_failed`. If you stop the run at that moment, both are
  removed and the run is `cancelled`.
- A good run without the picture that was asked for ends with `requested_output_missing`.

## Bounded mirror recognition

`mirror_recognize.py` reads the mirror in the same way and passes the pictures through the shared
[pipeline](pipeline.md#how-frames-move). One picture waits at most, and a newer one replaces it. Pictures
and results older than one second are dropped. The detector gets at most 960 pixels on the longer side.

`--detector` chooses the [detector](detection.md) (default `mobilenet-ssd`), and `--threshold` the lowest
score, 0 to 1 (default 0.5).

| Field | Meaning |
| --- | --- |
| `labels_seen` | Every name in the whole run |
| `last_result` | The last picture only: its names, at most 20 detections, sizes and times |
| `frames_processed`, `pending_frames_replaced` | Pictures recognised; pictures replaced by a newer one |
| `detector_requested`, `detector` | The detector that was asked for; the one that ran, with its runtime and number of classes |
| `capture` | The reading itself, with the counts [described above](#existing-steamvr-mirror-diagnostic), such as `frames_read` |
| `pipeline` | The engine's numbers, with the [latency statistics](pipeline.md#latency-statistics) |
| `inference_p95_budget_ms`, `inference_p95_within_budget` | The [200 ms budget](detection.md#poc-threshold-and-live-budget); whether this run's own p95 kept it, `null` before a picture was timed |
| `still_sha256` | The checksum of the still. It is checked again before the file is published |
| `still_detector`, `still_source`, `still_sequence`, `still_width`, `still_height` | Where the still came from. `still_sequence` equals `last_result.read_sequence` |

- **Only a run on the headset measures the budget.**
- The still has the mirror's own size. The evaluation scales it as the live run does, so a detector there
  sees what the live detector saw.
- `scripts/frame_session_manifest.py --still-report REPORT` checks that the still has not changed. It
  copies the checksum, detector, source and sequence into the manifest entry, which then passes
  `--require-input-digests`.

On the headset, a run processed 51 pictures in about 10 seconds, with a mean detector time of 42 ms and
normal passthrough ([E17](../evidence/e017.md)). In a later run the names and the box matched the objects
([E48](../evidence/e048.md)). No accuracy has been measured.

## Tests

```bash
python3 -m unittest discover -s tests -p test_mirror_check.py -v
python3 -m unittest tests.test_mirror_launcher tests.test_report_characterization -v
```

These need only Python. Tests that need NumPy or OpenCV skip here; run them with:

```bash
.venv-replay/bin/python -m unittest discover -s tests -p test_mirror_recognize.py -v
.venv-replay/bin/python -m unittest discover -s tests -p "test_frame_session*.py" -v
.venv-replay/bin/python -m unittest tests.test_report_characterization tests.test_mirror_launcher -v
```

- No test opens a real video device. They use stand-in devices and real child processes.
- One test compares our structures with the Linux headers. It skips without `g++` and those headers.
- `tests/test_frame_session_commands.py` checks every command line in `scripts/frame_session.sh` against
  the options that the called script really has. The session helper's own tests cannot see a removed
  option.
