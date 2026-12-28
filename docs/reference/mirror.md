# Mirror acquisition and recognition reference

For developers who change or test the three mirror commands, and for anyone who reads their reports. The
steps for the headset are in the [mirror guide](../guides/mirror-recognition.md), and for the [check of
the app's boxes](#checking-the-apps-boxes) in [a guide of its own](../guides/box-check.md).

The SteamVR mirror is a virtual video device with the picture that SteamVR shows, our own panels included
([E18](../evidence/e018.md)). It is a diagnostic now, and a source of pictures for
[comparing detectors](detector-evaluation.md#detector-evaluation). The HUD uses the camera, not the
mirror.

**A mirror picture does not prove a live camera.** The reports say `physical_camera_identity: unverified`
and `camera_timestamps_available: false`.

| | `mirror_check.py` | `mirror_recognize.py` | `box_check.py` |
| --- | --- | --- | --- |
| Without `--capture` | Looks for the mirror and opens nothing | The same | The same |
| With `--capture` | Reads pictures | Reads pictures and recognises objects | Measures how well the app's boxes sit |
| Needs | Only Python | `.venv-replay` and the downloaded models | The same, and the app running |
| Pixel formats | All that are [listed below](#existing-steamvr-mirror-diagnostic) | RGB3 and BGR3 | RGB3 and BGR3 |
| `--seconds` | 1 to 10, default 10 | 1 to 10, default 10 | 1 to 60, default 30 |
| Pictures a second | At most 10 read | At most 10 read, 1 to 5 recognised (`--max-fps`, default 5) | At most 10 |
| Whole time limit | `--seconds` + 3 | `--seconds` + 15, to load the model | `--seconds` + 30, to load the model and for the sums |
| `--preview` | The last picture, grey, at most 640 pixels | The last result with its boxes, in colour, at most 640 pixels | Not available |
| `--still` | Not available | The same picture without boxes, in the mirror's own size | Not available |
| Good result | `captured` | `recognized` | `checked` |

None of them opens a window or a panel, or uses OpenVR.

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

All three commands use `launch` in `sightcircuit/sources/mirror.py`. It picks the device, reserves the output
files, runs the worker and publishes the files. The worker is a second Python process under the
[supervisor](pipeline.md#the-supervision-primitive).

A run can be stopped with Ctrl-C, SIGTERM, Ctrl-\\ or Ctrl-Z, or by closing the terminal. The worker then
has half a second to finish. After that its process group gets one second to end and is then killed. A
stop that comes before the worker is ready first waits up to one second for it.

| `status` | `reason` | Meaning | Exit code |
| --- | --- | --- | --- |
| `discovery_only` | None | It only looked | 0 |
| `captured`, `recognized`, `checked` | None | It worked, and the cleanup is confirmed | 0 |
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

## Checking the app's boxes

`scripts/box_check.py` measures how well the boxes of step `LIVE` sit on the things. The mirror was of no
use as the app's input, because it shows our own boxes too. For this check that is what is needed: the
room and our boxes in one picture, taken at the same moment, as the wearer sees them.

**It has not measured anything on the headset yet.** In session 4 it ran for 60 seconds beside the app
and got one picture ([E121](../evidence/e121.md)). Why is not known. [The guide](../guides/box-check.md)
has the steps, the meaning of the plain sentences, and the limits.

- It reads the mirror for at most 60 seconds, read-only, like the other two commands. It shows nothing
  and saves no picture, and no option would.
- Its worker steps back behind the app (`worker_nice`). Where the system shares the processor by session
  first, that does little.
- A slow look means fewer reads, never a queue of old pictures.
- `sightcircuit/gates.py` names bounded mirror recognition without a display as a confirmed use. The
  check is that, and it opens no gate.

### How it measures

`BoxCheck` (`sightcircuit/hud/box_check.py`) takes one picture after the other, at 960 × 540 pixels, half
the mirror's size. It keeps numbers only.

1. **It finds our boxes by their light:** thin straight lines in the app's cyan, or in magenta where one
   box runs through another, that meet as [a box's sides](box-panel.md#the-apps-look) do. The picture is
   turned level first, by up to 12 degrees. A box may go on above or below the picture. One that lacks a
   side the picture should show is not found.
2. **It paints them out,** filling lines and corners from what is beside them. Otherwise the recognizer
   takes our line for the thing's edge, and a box that is off looks nearly right. The names stay in; they
   made no difference.
3. **The recognizer looks for the things** in what is left, on the panel's area and a little beyond on
   either side. It is `yolox-nano` unless `--detector` names the other.
4. **It compares a box and a thing** that are of about the same size and near each other. Names play no
   part.
5. **It reads how far the room moved** since the picture before, from points that are not on our drawing.
   Under 4 degrees a second the head counts as still, from 12 on as turning.
6. **It works out the errors from all comparisons together:** a fixed distance, one that grows from the
   middle outward, and how late the boxes are. What lies far from the rest, such as a box compared with
   the wrong thing, loses its say.
7. **It says so when it cannot tell.** The search begins at several places. No number counts as known
   when another answer explains nearly as many boxes, as it can with alike things in a row. The same
   holds when most of what had a box moves by itself, like a person. One number alone is not known when
   its error is too large.

The picture's scale is 9.5 pixels per degree near the middle, and about 83 by 53 degrees in all. It is
worked out from the size of the marker tile in the mirror on the headset in November
([E89](../evidence/e089.md), [E90](../evidence/e090.md)).

### The report of a check

The numbers stand under `boxes`. Beside them are the fields of every mirror command, the reading itself
(`capture`), the time that one look took (`look_ms`), the recognizer (`detector`) and the alignment it
was given (`alignment_given`).

**What went in:**

| Field under `boxes` | Meaning |
| --- | --- |
| `pictures`, `pictures_unchanged`, `pictures_with_boxes` | Pictures looked at; those that were the same as the one before and only counted; those with a box of ours in them |
| `boxes` | Boxes seen, counted anew in every picture. One that lacks a side is not counted, nor is a white one |
| `clear_things`, `clear_things_with_a_box` | Things that the recognizer is sure of, away from the panel's edge, counted anew in every picture; those whose box was found. [White boxes](../guides/box-check.md#limits) are not found |
| `compared`, `compared_with_what_moves` | How often a box was compared with its thing; how often with one that moves by itself. The latter count nowhere below |
| `things`, `only_answer` | How many different things the sums are from; whether no other answer explains nearly as many boxes |

**What came out:**

| Field under `boxes` | Meaning |
| --- | --- |
| `still`, `turning` | How often a box was `on` its thing (the thing's middle is in the box), `touching` it or `off` it, and how far the two middles were apart (`apart_deg`). `turning` also has `behind_deg`: how far a box trails, without what it is off anyway. Speeds from 4 to 12 degrees a second are in neither. `apart_deg`, `behind_deg` and `tilt_deg` each have `p50`, the middle value, and `p90`, which nine of ten do not exceed |
| `fit` | [What is wrong with the boxes](#what-counts-as-known). Null when there were too few comparisons |
| `places` | How far off the boxes are in nine parts of the panel, three rows of three, without what comes from the head's turning. Each part has `sideways_deg`, `updown_deg` and `values`, how many sideways distances went in (those up or down are not counted), but no `error` and no `known` |
| `size` | How large the boxes are against their things: `wide` 1.05 is 5 % too wide |
| `alignment` | `used`, and `to_try`: [the five numbers](box-panel.md#the-alignment) that would put the boxes where the things were. `to_try` is null when one of the four numbers it needs is not known. All of it is null without `--alignment` or without `fit` |
| `line_colour_rgb`, `line_colour_drawn_rgb` | The colour of a sure box's line as the mirror shows it, and as we draw it. The check looks for this cyan, so it does not find [the white boxes](box-panel.md#sure-and-unsure-boxes) |
| `tilt_deg`, `pixels_per_degree` | How far the picture is turned against the panel; its scale near the middle |
| `comparisons`, `room` | The comparisons themselves, at most 1,200 spread over the time, and how far the room had moved at each picture. With them the sums can be done again without another look. A comparison holds the thing's number and never its name |
| `summary` | The plain sentences, also printed on stderr |

**`comparisons` and `room` are lists of lines, and each line holds only numbers.** Places are in pixels
of the picture, turned level:

| Line of | Its numbers, in this order |
| --- | --- |
| `comparisons` | Seconds since the first comparison. The thing's number; -1 is what moves by itself, and counts in none of the sums. The recognizer's score. The box, then the thing: left, top, right and bottom of each. The room's speed in pixels a second, right and down, or two dashes if it is not known |
| `room` | The number of the stretch. Seconds since the first picture. How far the room had moved in that stretch, right and down. A new stretch begins when the room could not be followed |

<a id="what-counts-as-known"></a>

**What counts as known.** Each number in `fit` has a `value`, an `error`, and `known`, which says whether
it can be relied on:

| Number | A positive value means | Known only with an error of at most |
| --- | --- | --- |
| `sideways_deg` | Too far right | 0.6 degrees |
| `updown_deg` | Too low | 0.6 degrees |
| `spread_sideways_percent`, `spread_updown_percent` | Too far out toward the edges | 3.5 % |
| `behind_ms` | Late when the head turns | 60 ms, and the delay is shorter than 600 ms |

A number is known only if it is also the only answer, and most of what had a box stood still. All but
`behind_ms` need three different things. The error counts how much a number changes when one thing is
left out, because the recognizer sees the same thing wrong in the same way every time.
`one_comparison_deg` says how uncertain a single comparison is. `values` says how many distances went
in, up to two from each comparison: one sideways, one up or down.

**The sideways number is one eye's.** The panel hangs 0.75 m ahead. Beside a thing 1 m away one eye sees
a box 0.6 degrees to one side, at 2 m 1.5 degrees, and beside a far thing 2.4 degrees. The other eye sees
it as much to the other side. (Worked out for eyes 63 mm apart, not measured.) Which eye the mirror shows
is not known. So `sideways_deg`, and `offset_x` in `to_try`, cannot be used as they are.

### What the cloud tests show

These are cloud results of 24 December 2026, not headset results. The pictures were made to look like the
mirror's: public photographs of rooms with the app's own drawing over them.

- **Boxes are found again.** Of random boxes drawn at known places, 93 to 98 of 100 are found, to 0.03
  degrees. A dark or pale picture makes no difference.
- **Painting out the lines matters.** In 240 photographs with boxes drawn off by a known amount, the
  recognizer gave back 51 % of it with our lines left in, and 93 % with them painted out. In the same
  pictures without our drawing it was 99 %.
- **How far the room moves** from picture to picture is read to 0.2 %, also in quick turns.

**The whole check,** with a made-up head that looks around for 20 seconds in each of nine rooms. The
app's gliding boxes, all of them cyan, were put wrong by a random amount (up to 2.6 degrees, and up to 8
% too far out or in), and were up to 470 ms late:

| It reads | In the middle one of the nine rooms | In the worst |
| --- | --- | --- |
| How far off the boxes are straight ahead | To 0.1 degrees | To 0.4 degrees |
| What grows toward the edges | To 0.7 % | To 4 % |
| How late the boxes are, in the eight rooms where the true delay could be told | To 18 ms | To 58 ms |

In one room one number was not known.

**With [cyan and white boxes](box-panel.md#sure-and-unsure-boxes),** in the same nine rooms, a quarter
fewer boxes are found, because the check looks for cyan. In the middle room and in the worst, it reads
straight ahead to 0.1 and 0.5 degrees, what grows toward the edges to 0.7 % and 6 %, and the delay to 18
ms and 54 ms. In two rooms one or two numbers were not known.

**Beside the real app,** with stand-ins for the camera and for SteamVR's stream, in three rooms. The
app's alignment was wrong by 3.8 degrees too low, 5 % too far out sideways and 10 % up and down. The
check read 3.3 to 3.7 degrees, 3 to 8 % and 8 to 10 %, from 104 to 114 pictures in 20 seconds each. In
one of the rooms it called the first and the last of these not known. The app kept its pace.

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
.venv-replay/bin/python -m unittest tests.test_box_check tests.test_box_check_command -v
```

- No test opens a real video device. They use stand-in devices and real child processes.
- One test compares our structures with the Linux headers. It skips without `g++` and those headers.
- `tests/test_frame_session_commands.py` checks every command line in `scripts/frame_session.sh` against
  the options that the called script really has. The session helper's own tests cannot see a removed
  option.
