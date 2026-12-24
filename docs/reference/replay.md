# Replay implementation and reports

For developers who change the replay, and for anyone who reads a replay report. To replay a recording
step by step, use the [replay guide](../guides/replay.md).

| Command | What it does | Setup |
| --- | --- | --- |
| [`recording_check.py`](#recorded-mp4-inspection) | Reads an MP4 file's structure | None, only Python |
| [`replay_decode_check.py`](#file-decoding-environment) | Decodes a few frames | `scripts/setup_replay.sh` |
| [`replay_window.py`](#annotated-replay-window) | Plays the file with labels in a window | `scripts/setup_window.sh` |

None of them opens a camera or changes the recording. Without a path, each takes the newest
`*_stereo.mp4` in `~/Videos/ArcturusVisionCamera`.

## Recorded MP4 inspection

```bash
python3 scripts/recording_check.py /path/to/recording.mp4
```

It reads the file's headers and decodes nothing. Stop the recording first. The report lists each track
with its codec (`format`) and its size, which help to choose a decoder.

| `status` | Meaning | Exit code |
| --- | --- | --- |
| `ok` | The headers were read | 0 |
| `unsupported` | The headers were read, but the file has a structure that this tool does not follow; see `unsupported_reasons` | 1 |
| `error` | The file could not be read; see `error` | 1 |

- **Expect `unsupported` with `fragmented_mp4` for a headset recording** ([E4](../evidence/e004.md)).
  That is a limit of this tool and says nothing against the file. Go on to the decode check.
- `ok` proves neither that the file decodes nor that anything is recognized in it.

On the headset, `bash scripts/frame_replay_check.sh` does the same for the newest recording and lists the
device first (`scripts/device_check.py`). It only reads and does not start OpenVR.

The parser's tests need no packages:

```bash
python3 -m unittest discover -s tests -p test_recording_check.py -v
```

## File-decoding environment

```bash
bash scripts/setup_replay.sh
```

This creates `.venv-replay` with the video decoder alone, from the
[locked list](../development.md#hashed-locks-2026-11-07) `requirements-replay.lock`. It needs neither
`uv` nor the desktop packages.

- It takes Python 3.12 or 3.14 and refuses other versions. If `python3` is another one, set
  `SIGHTCIRCUIT_PYTHON=/path/to/python3.14` (or `python3.12`).
- If a `.venv-replay` is there that is broken or has another Python version, the script stops and changes
  nothing. Move the folder aside and run it again.

Then:

```bash
.venv-replay/bin/python scripts/replay_decode_check.py /path/to/recording.mp4
.venv-replay/bin/python scripts/run_tests_no_skips.py tests/test_replay_decode_check.py tests/test_recording_growth_check.py
```

The first command decodes a few frames to RGB and saves no picture. `--video-stream N` chooses the video
track (default 0), and `--frames N` how many frames, 1 to 10 (default 3). The decoder runs in a second
process that is [ended after 45 seconds](pipeline.md#the-supervision-primitive).

| `status` | Meaning | Exit code |
| --- | --- | --- |
| `decoded` | It worked | 0 |
| `dependency_missing` | The decoder is not installed; `next_step` names the setup command | 1 |
| `error`, `timed_out` and others | `error` says why, for example "File decode exceeded the 45-second limit" or "Decoder process exited with code N" | 1 |
| `cancelled` | It was stopped by a signal | 128 plus the signal's number |

The report also has [the supervisor's fields](pipeline.md#read-the-supervisors-report), such as
`cleanup_ok`.

The second command runs the tests that need this small environment and nothing more, as CI's `decoder`
job does. None of them may skip. They decode generated HEVC video with two tracks of different size. They
cover neither Arcturus calibration, metadata and dependent stereo views nor HDR color.

## Annotated replay window

```bash
bash scripts/setup_window.sh
.venv-replay/bin/python scripts/replay_window.py /path/to/recording.mp4
```

The setup starts with `setup_replay.sh`. Then it adds NumPy, OpenCV, ONNX Runtime and Qt to the same
`.venv-replay`, from `requirements-window.lock`, and downloads the checked models into
`.cache/sightcircuit/assets/`.

Decoding and detection run on a worker thread through the shared [pipeline](pipeline.md#how-frames-move).
The window shows the newest finished result and has Pause, Replay and Loop.

- **Without `--realtime`** every frame is processed in order, at most 10 a second. The replay does not
  keep the recording's speed.
- **With `--realtime`** it follows the recording's time and takes only the newest frame. If decoding is
  more than half a second behind, it jumps to the next keyframe. Each decoded frame is copied once, so
  that a waiting frame cannot change.
- **The worker accepts recordings only.** Any other source is refused with
  `replay_live_source_not_approved` before anything is shown. A camera display never goes through this
  worker.
- **The headset panel is retired.** `--overlay` is refused with `replay_window_overlay_retired`, exit
  code 2.

| Option | Meaning |
| --- | --- |
| `--video-stream N` | The video track, default 0. The number says nothing about left or right |
| `--detector NAME` | The [detector](detection.md): `mobilenet-ssd` (default) or `yolox-nano` |
| `--threshold N` | The lowest score that is shown, 0 to 1, default 0.5 |
| `--max-fps N` | At most this many frames a second, 1 to 60, default 10 |
| `--max-frames N` | Stop after this many processed frames; default no limit |
| `--realtime` | Follow the recording's time |
| `--decode-threads N` | Threads for decoding, 1 to 16, default 2. More decode faster but slow down detection |
| `--preview FILE` | Save the last view of the window as a new `.png` file |
| `--report FILE` | Save the report as a new file |
| `--validate-overlay` | Also send the results to the overlay bridge in validation mode. It shows nothing. Needs the built bridge: `bash scripts/build_overlay_bridge.sh` |

To check a few frames without a display:

```bash
mkdir -p artifacts/replay-window
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python scripts/replay_window.py \
  /path/to/recording.mp4 --max-frames 4 \
  --preview artifacts/replay-window/preview.png \
  --report artifacts/replay-window/report.json
```

The two output files must be new and must differ from each other and from the recording. So use other
names for the next check. Without these options nothing is saved, and the report is only printed.

- On ARM64, Qt needs glibc 2.39 or newer.
- Under X11 the command first checks Qt's libraries with `ldd` and names the missing ones. The
  [guide](../guides/replay.md#if-the-window-does-not-open) says how to install them.
- Scores are not probabilities. A rug was once shown as a sofa with a score of about 70%
  ([E15](../evidence/e015.md)).

Tests for all three commands, in the window environment:

```bash
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest tests.test_recording_check \
  tests.test_replay_decode_check tests.test_replay_window tests.test_replay_worker_sources -v
```

### Read the report

The command prints the report at the end. `status` is `finished` if `--max-frames` was reached and
`closed` if you closed the window. Both exit with code 0. `error` exits with 1.

| Field | Meaning |
| --- | --- |
| `frames_decoded`, `decode_fps` | Frames that were decoded, in all and per second |
| `frames_processed`, `processed_fps` | Frames the detector saw, in all and per second |
| `frames_presented` | Results the window showed |
| `frames_replaced` | Decoded, but a newer frame took their place before detection |
| `frames_dropped` | Decoded, but thrown away around a jump |
| `frames_skipped` | Not decoded, because a jump passed over them |
| `catch_ups` | The number of jumps |
| `media_seconds_played` | How much of the recording's time went by, jumps included |
| `realtime_ratio` | That time divided by the time on the clock. About 1.0 is real time |
| `media_frames_spanned` | All frames in the part that was played, whether processed or not |
| `processed_media_fraction` | `frames_processed` divided by those. 1.0 means every frame |
| `mean_processing_ms`, `max_input_age_ms` | Older names for values in `pipeline` |
| `mean_presentation_latency_ms`, `max_presentation_latency_ms` | From the decoded frame to the window |
| `max_schedule_lateness_ms` | With `--realtime`: the longest delay behind the recording's time |
| `labels_seen` | Every name in the whole run. It does not mean that a name was right |
| `pipeline` | The engine's own numbers, with the [latency statistics](pipeline.md#latency-statistics) |
| `statistics_final` | `false` if the worker was still running 5 seconds after the end |

- **Look at both ratios.** `realtime_ratio` can be 1.0 although most frames were skipped;
  `processed_media_fraction` shows that.
- A run that fails after it started still has these numbers. One that fails earlier, for example because
  of a wrong path or a missing display, does not.
- If the worker does not stop within 5 seconds, the run fails with "did not shut down". Its numbers may
  still have grown after the report.

CI replays a generated 2464 × 2464 clip in its optional
[pacing job](development-checks.md#continuous-integration). That measures CI's machine. On the headset, a
recording has been replayed with labels ([E47](../evidence/e047.md)). Decoding a recording of that size
ran at about 13 frames a second ([E51](../evidence/e051.md)), and a real-time replay processed 8.4 frames
a second ([E81](../evidence/e081.md)).
