# Mirror acquisition and recognition reference

Use [the mirror guide](../guides/mirror-recognition.md) for device commands,
and [its own guide](../guides/box-check.md) for the check of the app's boxes.
This reference describes source validation, bounded acquisition, output
publication, report fields, and offline regression tests.

## Existing SteamVR mirror diagnostic

`python3 scripts/mirror_check.py` performs sysfs-only discovery. Opt-in capture
uses Python's standard library and the current V4L2 format; no PyAV, OpenCV, Qt,
OpenVR or system package installation is needed. It supports Linux x86_64 and
ARM64 single-plane V4L2 loopback mirrors named `SteamVR` that advertise `read()`.
Format support is intentionally explicit: GREY, NV12/NV21, YU12/YV12,
YUYV/UYVY/YVYU/VYUY and RGB3/BGR3. Other formats/capabilities are reported.

The worker opens the verified node with `O_RDONLY | O_NONBLOCK | O_NOFOLLOW`,
uses only `VIDIOC_QUERYCAP` and `VIDIOC_G_FMT`, and calls nonblocking `read()`.
The first read is not gated on `select()`/`poll()`: some v4l2loopback releases
register file-I/O capture inside that call, before readability can be signaled.
The driver can initialize capture internally; no explicit queue or stream-on
ioctl is sent by this tool. Read attempts and would-block/interrupted reads are
reported separately from complete images. A lazy-start backend regression check
exercises first-read registration followed by frame delivery without polling.
No `S_FMT`, buffer-queue setup or explicit stream-on operation is requested.
Raw buffers are bounded at 64 MiB and dimensions at 16 Mi pixels; samples skip
padding and chroma. The supervisor enforces the driver deadline and handles
Ctrl+C/SIGTERM; Linux parent-death signaling stops the worker if its launcher dies.

Since 2026-11-07 (work-order item B5) the worker runs under the
[supervision primitive](pipeline.md#the-supervision-primitive) instead of a
spawned `multiprocessing` worker. `sources.mirror.launch` names the command's
module-level worker function and starts an interpreter that imports and runs
it (`run_worker`): the worker enters with the parent-death guard, arms its
stop event, streams the capture's snapshots as `progress` events and ends
with a `result` event whose `exit_code` (0 for `captured` or `recognized`
with cleanup confirmed, else 1) is also its process exit code. The launcher's
report keeps the fields of the earlier supervisor (`worker_pid`,
`worker_exit_code`, `worker_forced_termination`, `worker_elapsed_ms`,
`cleanup_ok`, `exit_code`; `timed_out` with `worker_deadline`, `error` with
`worker_exited_without_result`, `worker_exit_failure` or
`worker_did_not_exit`, `cancelled` with `signal`), with progress delivered
before a deadline or a result-less exit kept under the final outcome, and
adds the primitive's (`worker_armed`, `worker_reaped`, `worker_tree_reaped`,
`report_reader_stopped`, `worker_termination_requested`,
`supervisor_elapsed_seconds`). Three meanings differ from the spawned worker
and are stated here: a stop now reaches the worker as SIGTERM to the handler
`stop_on_signals` installed, so a worker that never polls its stop event is
ended by SIGKILL inside the budgets below and reported forced, where the
spawned worker's stop event could be ignored for as long; a worker whose
result contradicts its exit code keeps its result content under `error` /
`worker_exit_failure`, as before, but `cleanup_ok` is false and the exit code
1 come from the launcher, not the result; and a worker that survives SIGKILL
is `error` / `worker_did_not_exit` with `worker_reaped` false. The cleanup
budgets are the earlier ones: half a second of cooperative stop after SIGTERM,
then one second each for SIGTERM and SIGKILL on the worker's group
(`WORKER_GRACE`); a cancellation first waits up to one second for a worker
that has not yet armed.

The launcher is the shared `sightcircuit/sources/mirror.py` `launch`, which mirror
recognition and the [box check](#checking-the-apps-boxes) also use. An unsuitable `--preview` path stops it before the worker
starts. The worker writes the reserved grayscale PNG after capture has closed,
and the launcher links it into place only after a `captured` run with confirmed
cleanup. A clean run that produced no preview fails with `requested_output_missing`.
A destination created during the run is kept, and the run fails with
`preview_publish_failed`.

```bash
python3 -m unittest discover -s tests -p test_mirror_check.py -v
python3 -m unittest tests.test_mirror_launcher tests.test_report_characterization -v
```

With bare Python the second command covers the launcher and the
`mirror_check.py` characterization; its mirror-recognition and synthetic-run
characterization tests skip without NumPy/OpenCV and run under `.venv-replay`
in [bounded mirror recognition](#bounded-mirror-recognition).
Tests use controlled sysfs/device backends and real subprocesses. The ABI test
compiles a tiny Linux-header program when `g++` and UAPI headers are installed;
otherwise that check is explicitly skipped. With PyAV available, preview testing
also decodes the generated PNG. No test opens an actual camera. Read the
[device procedure](../guides/mirror-recognition.md#check-an-existing-steamvr-mirror) before opt-in
acquisition, and [status](../status.md#e8-mirror-diagnostic-cloud-checks) for actual
validation evidence.


## Bounded mirror recognition

`scripts/mirror_recognize.py` reuses the guarded capture loop and supervised
process deadline, and runs recognition through the latest-only
[shared pipeline](pipeline.md#python-package-and-pipeline). Its worker runs
`sightcircuit/runtime/live.py` `run_recognition` on `run_report`, the report
runner the synthetic run also uses, and `sources.mirror.launch` starts it and
publishes its outputs. Default execution performs metadata-only discovery. Opt-in
capture/inference needs the existing OpenCV/NumPy environment and checked model
fixtures, with no Qt, PyAV or OpenVR initialization. The recognizer accepts only
RGB3/BGR3, respects row padding and converts to owned BGR images of at most 960
pixels on the longer side. A capture thread retains one latest pending read;
slow inference replaces old input rather than accumulating a queue.

`--detector` picks a `DETECTORS` entry through `create_detector`; the default
stays `mobilenet-ssd`. The report records `detector_requested` and `detector`
(name, runtime and class count). Two optional outputs come from the last
processed result: `--preview`, the annotated image scaled to at most 640
pixels, and `--still`, the unannotated frame at its native mirror size, for
[evaluation sets](detector-evaluation.md#detector-evaluation). Each refuses an existing path, is
written to an owned temporary file after the source closes, and is hard-linked
into place only after a recognized run with confirmed cleanup
(`sightcircuit/runtime/output.py`). The two need paths that resolve to different
files, and publication is all or nothing: if a later hard link fails, outputs
this run already linked are withdrawn and the report gives
`<kind>_publish_failed`; Ctrl+C or SIGTERM during publication also withdraws
them, and the run is `cancelled`. The still is the native frame, not the
960-pixel detector input that the flag saved before `9b765ee` removed it:
`evaluate_detectors.py` applies the same conversion, so its baseline input
equals what the live detector saw, and its `native-size` audit variant keeps a
meaning. The report records `still_sha256` (of the PNG bytes written, checked
again before publication; a still reported without it is not published),
`still_detector`, `still_source`, `still_sequence`
(equal to `last_result.read_sequence`) and `still_width`/`still_height`.
`scripts/frame_session_manifest.py --still-report <report>` checks that the
image still matches and copies the digest, detector, source and sequence into
the manifest entry, which then passes `--require-input-digests`. The report
also carries `inference_p95_budget_ms`, the
[live budget constant](detection.md#poc-threshold-and-live-budget), and
`inference_p95_within_budget`, the run's `pipeline.inference_ms.p95` against
it (null until a frame has been timed); only a run on the Frame measures the
budget.

```bash
.venv-replay/bin/python -m unittest discover -s tests -p test_mirror_recognize.py -v
.venv-replay/bin/python -m unittest discover -s tests -p "test_frame_session*.py" -v
.venv-replay/bin/python -m unittest tests.test_report_characterization tests.test_mirror_launcher -v
```

Tests cover guards, channel order/padding, overload and exact source/result
association, old/empty input, model/read/close failures, cancellation and real
spawned-model/preview/still publication with the checked fixture. Image encoding is
checked to occur after source closure. Destinations created concurrently remain
untouched. A fixture mirror larger than 960 pixels and a fixture model drive
`--capture --still` end to end: the still equals the native frame of
`last_result`, the evaluator's conversion of it reproduces the live detector
input, and its manifest entry passes `--require-input-digests`.
`tests/test_frame_session_commands.py` parses every `scripts/*.py` command line
in `scripts/frame_session.sh` with that script's own parser and exact option
names, without running it; the session helper's own tests replace Python with a
fake, so they cannot see a removed flag. Dependency-specific tests skip without OpenCV/NumPy; the replay
CI job installs these and exercises the complete suite. Existing supervision
tests cover hard deadlines, abnormal worker exit and process reaping.

The final report carries at most 20 detections from the last processed input,
local observation/processing timing, captured/processed counts and replaced
pending inputs. One pending read, one in-flight inference and bounded result
storage limit memory; the kernel driver's own buffering is separate. The
supervisor budget includes 15 seconds beyond capture duration for model startup
and completion, then bounded cleanup. File output is opt-in and published only
after capture/inference finishes. Read [the device procedure](../guides/mirror-recognition.md#run-bounded-recognition-from-the-mirror)
before the first Frame trial; [status](../status.md#e16-bounded-mirror-recognition-cloud-checks)
records cloud-only validation and the model-quality limitation.

## Checking the app's boxes

`scripts/box_check.py` (work-order item L38) measures how well the boxes of
step `LIVE` sit on the things. What made the mirror useless as the app's input
is what is needed here: the room and our boxes in one picture, at the same
moment, as the wearer sees them. [The guide](../guides/box-check.md) has the
device procedure, how to read the numbers and the limits. Nothing of it has
run on the Frame.

Without flags it only discovers, like the other two mirror commands, and opens
nothing. `--capture` opts in: the same launcher and guarded read loop then read
the verified node, read-only, for 1 to 60 seconds and at most 10 times a
second. Its worker steps back behind the app (`worker_nice`; where the system
shares the processor by session first, that does little). A slow look means
fewer reads, never a queue of old pictures. For loading the recognizer and for
the sums at the end it has 30 seconds beyond the look; it needs a few. It shows
nothing and saves no picture; there is no option that would. It ends with
status `checked` and exit 0. It is the bounded mirror recognition without
display that `sightcircuit/gates.py` names as a confirmed use, and it opens no
gate.

### How it measures

`BoxCheck` (`sightcircuit/hud/box_check.py`) takes one picture after the
other, each at 960 × 540 pixels, half the mirror's size, and keeps numbers
only. The picture's scale, 9.5 pixels per degree near the middle and about 83
by 53 degrees in all, is worked out from the marker tile's size in the mirror
on the Frame in November ([E89](../evidence/e089.md),
[E90](../evidence/e090.md)).

1. **Our boxes are found by their light:** thin straight lines in the app's
   cyan, or magenta where one box runs through another
   ([the app's look](box-panel.md#the-apps-look)), that meet as a box's sides
   do, two corners whole and two cut off. The picture is turned level first; it
   may be turned by up to 12 degrees against the panel. A box may go on above
   or below the picture. One that lacks a side the picture should show is not
   found at all. Colour and cut are taken from the code that draws them (`box_neon`).
2. **They are painted out:** lines and cut corners are filled in from what is
   beside them. Otherwise the recognizer takes our line for the thing's edge,
   and a box that is off looks nearly right. The names stay in; they made no
   difference.
3. **The recognizer looks for the things** in what is left, where the panel is
   and a little beyond on either side. It is `yolox-nano` unless `--detector`
   names another; it need not be the app's.
4. **A box and a thing are compared** when they are of about the same size and
   near each other. Names play no part. Each is compared once in a picture.
5. **How far the room moves** from one picture to the next is read from points
   in it that are followed, none of them on our drawing, as the turn of the
   head that most of them agree on. Under 4 degrees a second the head counts as
   still, from 12 on as turning.
6. **The errors are worked out from all comparisons together** (`fitted`): a
   fixed distance, one that grows from the middle outward, and what the room
   moved in the time a box is behind it. What lies far from the rest, such as a
   box compared with the wrong thing, loses its say.
7. **It says so when it cannot tell.** A box that is far off lies beside the
   next thing where alike things stand in a row, and a late one while the head
   turns. So the search begins at several places, and when another answer
   explains nearly as many boxes, no number counts as known. Nor does one whose
   error is too large, a delay when the head hardly turned, or where boxes sit
   when fewer than three different things had one. Something that moves through
   the room by itself, such as a person the wearer looks after, is left out,
   and when that is most of what had a box, no number counts as known. In the
   errors counts how much each number changes when one of the things is left
   out, since the recognizer sees the same thing wrong in the same way every
   time.

### The report of a check

The numbers stand under `boxes`. Beside it are the fields of every mirror
command, the read loop's own report (`capture`), the time one look took
(`look_ms`), the recognizer (`detector`) and the alignment it was told
(`alignment_given`).

| Field under `boxes` | Meaning |
| --- | --- |
| `pictures`, `pictures_unchanged`, `pictures_with_boxes` | Pictures looked at; those that were the same as the one before and only counted; and those looked at with a box of ours in them |
| `compared`, `compared_with_what_moves` | How often a box was compared with its thing; and how often of these with one that moves by itself, which is left out of `still`, `turning`, `fit`, `places` and `size` |
| `things`, `only_answer` | How many different things the sums are from, without those seen only a few times; and whether no other answer explains nearly as many boxes |
| `boxes` | Boxes seen, counted anew in every picture. One that lacks a side is not among them, nor is a white one |
| `clear_things`, `clear_things_with_a_box` | Things the recognizer is sure of, not at the panel's edge, counted anew in every picture; and those of them that had a box (a white box is not counted) |
| `still`, `turning` | How many were `compared`, and of these `on` (the thing's middle is in the box), `touching` and `off`; `apart_deg`, how far the two middles are apart (`p50`, `p90`). `turning` also has `behind_deg`: how far a box trails its thing, without what it is off anyway. Speeds between 4 and 12 degrees a second are in neither |
| `fit` | What is wrong with the boxes, each as `value`, `error` and `known`, whether it can be relied on: the error is at most 0.6 degrees, 3.5 % or 60 ms, it is the only answer, most of what had a box stood still, and it comes from at least three different things (the delay from any, and it is shorter than 600 ms): `sideways_deg` (positive: too far right), `updown_deg` (too low), `spread_sideways_percent` and `spread_updown_percent` (too far out), `behind_ms`. With them `one_comparison_deg`, how uncertain one comparison is, and `values`, how many went in. Null when they are too few |
| `places` | Three rows of three parts of the panel, each with `values`, `sideways_deg` and `updown_deg`: where in the view the boxes are off, without what comes from the head's turning |
| `size` | How large the boxes are against their things, `wide` and `high`: 1.05 is 5 % too large |
| `line_colour_rgb`, `line_colour_drawn_rgb` | Our line's colour as the stream shows it, and as we drew it |
| `tilt_deg` | How far the picture is turned against the panel (`p50`, `p90`) |
| `pixels_per_degree` | Of the picture looked at, near its middle |
| `alignment` | `used`, and `to_try`, under which the boxes would lie where the things were ([the five numbers](box-panel.md#the-alignment)). `to_try` is null when one of the four numbers it needs is not known. All of it is null without `--alignment`, or when the comparisons are too few |
| `comparisons`, `room` | The comparisons themselves, at most 1,200 spread over the time, one line each: seconds, the thing's number (never its name), the recognizer's score, the box and the thing (left, top, right, bottom) and the room's speed (right, down), in pixels of the picture looked at; and how far the room had moved at each picture. With them the sums can be done anew without another look |
| `summary` | The plain sentences, which are also printed on stderr |

**The sideways number is one eye's.** The panel hangs 0.75 m ahead. Beside a
thing 1 m away one eye sees a box 0.6 degrees to one side, at 2 m 1.5, and
beside a far thing 2.4, and the other eye as much to the other side; at the
panel's own distance there is no difference. (Worked out for eyes 63 mm apart,
not measured.) Which eye the mirror shows is not known, so `sideways_deg`, and
`offset_x` in `to_try`, cannot be taken as they are.

### What the cloud tests show

Measured in the cloud on 2026-12-24, on pictures made to look like the
mirror's: public photographs of rooms with the app's own drawing over them.
They are not headset results.

- **Boxes found again.** Random boxes drawn at known places: 93 to 98 of 100
  are found, to 0.03 degrees. In a dark or pale picture it is the same.
- **Why the lines are painted out.** Boxes drawn off by a known amount in 240
  photographs: with our lines left in, the recognizer gave back 51 % of it;
  with them painted out 93 %; in the same pictures without our drawing 99 %.
- **The whole check.** A made-up head looks around for 20 seconds in each of
  nine rooms, with the app's own gliding boxes, all of them cyan, put wrong by
  a random amount (up to 2.6 degrees, up to 8 % too far out or in) and up to
  470 ms late. The check reads the distance straight ahead to 0.1 degrees in
  the middle one of the nine rooms and to 0.4 in the worst; what grows toward
  the edges to 0.7 % and 4 %; how late the boxes are to 18 ms and 58 ms, in the
  eight rooms where the true delay could be told. In one room one number was
  not known.
- **With cyan and white boxes** ([item L40](box-panel.md#sure-and-unsure-boxes)),
  in the same nine rooms: a quarter fewer boxes are found, since the check
  looks for cyan. Straight ahead is read to 0.1 and 0.5 degrees, what grows
  toward the edges to 0.7 % and 6 %, the delay to 18 ms and 54 ms, and in two
  rooms one or two numbers were not known.
- **How far the room moves** from picture to picture is read to 0.2 %, also in
  quick turns and with our names in the picture. (Read from the pictures as
  wholes, as the first version did, the names spoiled it.)
- **Beside the real app.** The app's whole path and the command ran side by
  side, each in its own processes, with stand-ins for the camera and for
  SteamVR's stream, in three rooms. The app's alignment was wrong by 3.8
  degrees too low, 5 % too far out sideways and 10 % up and down. The check
  read 3.3 to 3.7 degrees, 3 to 8 % and 8 to 10 %, from 104 to 114 pictures in
  20 seconds each; in one of the rooms it called the first and the last of
  these not known. The app kept its pace.

```bash
.venv-replay/bin/python -m unittest tests.test_box_check tests.test_box_check_command -v
```

`tests/test_box_check.py` covers finding, painting out, comparing and the
numbers; `tests/test_box_check_command.py` covers the command.
