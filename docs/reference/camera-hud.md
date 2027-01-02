<a id="camera-hud-stage-client-and-report"></a>

# The camera HUD: from camera frame to box

This page explains the code that turns a camera frame into a box in the headset. Read it before you change that code.

To run anything, use the [guide](../guides/camera-hud.md). The program that draws is the [overlay bridge](overlay.md). How
boxes are chosen, drawn and lined up with the view is on the [box panel page](box-panel.md).

**Nothing on this page is an approval.** Every camera run and every displayed step needs the owner's click, or in the
app from its icon their press on Start, and all of them are [stopped now](../live-capture.md#current-work-order).

- **Reported from the headset:** [thirty-one displayed runs](../evidence/capability-notes.md#displayed-runs-so-far)
  of the box panel, with made-up boxes or camera boxes, the last twenty in the app. In the last fourteen the boxes
  [glided](#gliding-boxes-step-live). The last six were started in [the app from its
  icon](camera-hud-command.md#the-app-from-its-icon). The longest run lasted 7 min 54 s.
- **Checked in the cloud only:** the edge strip through this code, the pictures of steps L-D2 and B4, and the alignment
  solver.

| Part | File under `sightcircuit/` | What it does |
| --- | --- | --- |
| [The client](#the-observed-frame-client) | `observed_frames.py` | Sends the pictures to the overlay bridge |
| [The stage](#the-stage) | `hud/camera_stage.py` | Makes one run, from camera frame to box, and its report |
| [The presence watch](#the-presence-watch) | `camera/presence.py` | Ends the run when SteamVR says the headset is off |

Three more pages belong to this one:

- [The one-run record](one-run-record.md): lets one displayed run through, once (`runtime/scope.py`).
- [The command and its windows](camera-hud-command.md): options, order, exit codes, Start and Stop in the headset
  (`commands/camera_hud.py`, `hud/display_window.py`, `hud/app_window.py`).
- [The report](camera-hud-report.md): what each field of a run's report means.

## How a frame becomes a box

1. The camera helper exports frames of the left camera, and `CameraHelperSource` reads them.
2. The stage cuts out the region the detector is to see, scales it and turns it.
3. The detector finds objects. The stage drops broken boxes and maps the others back to the whole camera frame.
4. For the box panel, `camera_boxes` chooses the boxes and `draw_boxes` draws them. In step `LIVE` a [thread of its
   own](#gliding-boxes-step-live) draws them, in the app's look (`hud/box_neon.py`). The edge strip has `camera_rows`
   and `draw_tile` instead. The code calls the finished picture a tile.
5. The client sends the picture to the overlay bridge as one observed frame. The bridge shows it through OpenVR.

**Every picture has a deadline: one second after its camera frame was observed.** A newer frame can replace it before
that. If none comes, the bridge takes the box down at the deadline.

| Number in the observed frame | What it is |
| --- | --- |
| `frame_id` | The camera frame's sequence number. With gliding boxes [a number made from it](#gliding-boxes-step-live) |
| `observed_ns` | When the camera frame was observed. Never the time it was sent |
| `expires_ns` | `observed_ns` plus one second (`MAX_DISPLAY_AGE_NS`), or the end of the run's `seconds` if that comes first |

The stage works through a `Pipeline` that always takes the newest frame and skips one that is already a second old. The
stage is that pipeline's only sink.

## The observed-frame client

`ObservedFrameClient` is the only sender of observed frames (opcode 6, or 7 where [each box has a panel of its
own](overlay.md#copies-by-box-2027-01-02)). It builds on `OverlayClient`: bounded writes
to the pipe, a thread that reads the bridge's lines, and a [stop that gets firmer in
steps](overlay.md#how-a-run-ends).

`layout=` takes one of the contract's `FIXED_LAYOUTS`. The bridge is then started with `--layout <id>`, its ready line
must repeat that name, and only frames of exactly that size are taken. Without `layout=` the client is the edge
strip's, and the bridge gets no `--layout`.

### What it sends

| Packet | When |
| --- | --- |
| Observed frame | `submit_observed(frame_id, observed_ns, expires_ns, width, height, rgba)` |
| Observed boxes, in its place | `submit_boxes(frame_id, observed_ns, expires_ns, boxes)`, where each box has a panel of its own |
| Hide | `take_down()`. A frame still waiting is dropped |
| Show | Right after the first frame that follows a take-down. Until then the bridge keeps the picture hidden |
| Keepalive | After 2 s without a packet: the last hide or show once more. `keepalive_seconds` is at most 5 |
| Final hide | `end()`. No show follows it. A frame handed over at the same moment or later is dropped or refused |
| Hide, then stop | `close()`. The hide is left out when the picture is already down |

- **At most one frame waits.** A newer one replaces it. A frame whose deadline has passed when its turn comes is not
  written.
- **Boxes never replace boxes that wait,** because those may have a picture that no later frame has. `submit_boxes` then
  answers None, and the same is asked again a moment later. It also answers None after such a frame ran out before it was
  written, until one has a picture for every box.
- **Identities must rise.** A deadline may be at most one second after its observation.
- **The keepalive is a show until the first take-down, and a hide while the picture is down.** A show would bring back a
  hidden picture that is still within its deadline. Without a keepalive the bridge
  [ends after ten seconds](overlay.md#visibility-requests-and-the-keepalive).
- **It never sends settings, a frame without its observation time, or the same frame twice.**

**The final hide can come a little late.** It goes through the same pipe as the frames. So it waits for the frame being
written and for the uploads the bridge still has in hand. It also waits while the bridge
[holds back a show](overlay.md#no-show-over-an-unanswered-hide), up to 250 ms each time. The picture's own deadline stays
the outer limit. When the wearer pressed Stop in [E118](../evidence/e118.md), the hide was written 0.16 ms after the end.

### What it keeps, and how it closes

- It keeps the first 1,024 `frame_expired` lines, and the first 4,096 presented frames, refused frames and visibility
  requests each. The counts go on: a 30-minute run can have 18,000 results and, with gliding boxes, some 57,000
  pictures.
- A malformed answer from the bridge fails the client. So does any exception on its writer thread, also one raised by a
  listener.
- `close()` may be called from any thread and returns the same report each time.

`cleanup_confirmed` in that report is true only if:

- the bridge ended cleanly in the mode it was started in: a displaying bridge confirmed the hide and returned from clear
  and destroy, and a validation bridge never opened OpenVR;
- the bridge's own final report confirms the cleanup;
- with a layout, that report names the same layout, digest and size.

A client that was never started says true as well, because there is nothing to clean up.
[How a run ends](overlay.md#how-a-run-ends) has the bridge's side and the waiting times.

### Real output

Real output means that the bridge is started with `--fixed-hud` and something is shown.

- `check_start()` and `start()` each ask the [permission site](one-run-record.md#the-two-permission-sites), before
  anything is launched. It says yes only with a [one-run record](one-run-record.md) that verifies.
- The answer is stored nowhere. No argument, environment variable or line from the bridge changes it.
- Such a client starts once and cannot change its mode. It ends its own output after `max_output_seconds`.

### What it refuses

| When | Names |
| --- | --- |
| It is built | `observed_frame_client_mode_invalid`, `observed_frame_layout_unknown`, `observed_frame_keepalive_invalid`, `observed_frame_output_bound_invalid` |
| Real output is asked for | `fixed_hud_output_not_approved`; or `fixed_hud_layout_not_approved`, when the layout is not the one in the scope and its record |
| It is started again, or its mode is changed | `observed_frame_client_already_started`, `observed_frame_client_mode_is_fixed` |
| The bridge's ready line is wrong | `overlay_bridge_lacks_observed_frames`, `overlay_bridge_fixed_hud_mode_mismatch`, `overlay_bridge_layout_mismatch` |
| A frame is wrong | `observed_frame_not_layout_size`, `observed_frame_identity_not_rising`, `observed_frame_number_out_of_range`, `invalid_frame_expiry` |
| An answer is malformed | `overlay_frame_line_invalid` |
| It is asked for what it never sends | `observed_frame_client_refuses_settings`, `observed_frame_client_refuses_visibility_cycles`, `observed_frame_client_refuses_frames_without_observation` |

Once the client has ended or failed, `submit_observed` returns false. During a run that is an error: the client's own
name, else `observed_frame_client_not_running`.

The bridge judges every packet once more. A wrong packet ends the run. A late, old or repeated frame is only refused, and
the run goes on: `stale`, `expired_on_arrival`, `retransmission` or `expired_before_show`. See
[the observed frame](overlay.md#the-observed-frame-opcode-6). Where [each box has a panel of its
own](overlay.md#copies-by-box-2027-01-02), `submit_boxes` sends where the boxes are to be, and there is one reason more,
`box_without_picture`.

## The stage

`CameraHudStage` makes one run from a source, a detector and a client.

| Case | What the stage does |
| --- | --- |
| A newer result with something to show | Sends it, also when nothing has changed. Only a newer observation renews the deadline |
| A result with nothing to show | Takes the picture down at once and sends nothing. The next result with something to show brings it back. [Gliding boxes](#gliding-boxes-step-live) have a rule of their own |
| A result that is already one second old | Never sends it. The pipeline, the stage (`results.results_too_old`) and the client each check |
| The detector is slow or hangs | Nothing. The picture expires by itself |
| A detection with a broken box | Drops and counts it: `view.invalid_detections`, on the panel also `boxes.dropped.invalid` |
| More than 128 detections in one result | Ends the run: `hud_detection_budget_exceeded` |
| The helper reports `headset_removed` or `standby` | Stops the run at once, even while the helper is still alive |
| The bridge has ended or the client has failed | Ends the run within 20 ms, with `end.bridge_ended_first` true |
| The run ends, for any reason | A thread of its own hides the picture at once, without waiting for the detector. Then the bridge is closed |

- **What makes a box valid:** a list or tuple of four numbers with `0 <= x0 < x1 <= width` and `0 <= y0 < y1 <= height`,
  in the detector's own input. The stage checks this before mapping. Mapping clamps to the frame and would turn a broken
  box into a valid one.
- **The view cannot change after the stage is built.** `config`, `region`, `alignment`, `presence_watch` and `box_look`
  have no setters. So the view that was approved is the view that runs.

<a id="gliding-boxes-step-live"></a>

### Gliding boxes in step `LIVE`

With `pictures_per_second` above 0 (at most 60, and only with `box_look="neon"`) the pipeline's thread does not draw a
result. `submit` tells it to a `BoxPresenter`. That object's own thread draws what is to be seen at each moment, also
between two results, and hands it to the stage. [How the boxes move](box-panel.md#how-the-apps-boxes-move) has its
rules. To the client, the bridge and the report, each such picture is a frame like any other. What differs:

| | With gliding boxes |
| --- | --- |
| `frame_id` | The camera frame's sequence number × 64, plus the picture's number: 0 for the result's own, then 1, 2 and so on for those drawn before the next result. `identities.frame_identity` says `camera_frame_sequence_x64_plus_picture` |
| Deadline | The camera frame's, for every picture made from it, or earlier: no box is up for longer than a second after its own thing was last seen. A picture whose deadline has passed is not sent |
| Which detections are looked at | Those from 0.2 under the threshold, but not under 0.05 unless the threshold is lower. Up to 16 things a result are followed, and five are drawn |
| Which boxes are sure | `box_sure` holds two scores: a box is unsure and white under the first, sure and cyan from the second ([rules](box-panel.md#sure-and-unsure-boxes)). Null means that every box has one colour, as with `--one-colour`. Without gliding boxes it has to be null (`camera_hud_box_sure_invalid`) |
| How strong a match is | With `box_strength` each name has [that number](box-panel.md#the-strength-of-a-match) after it, in per cent. It is only drawn: the account of what was on display and the report know the names alone. Without gliding boxes it has to be false (`camera_hud_box_strength_invalid`) |
| How softly they glide | `glide` is how many times as long as built a box takes [to its new place](box-panel.md#how-the-apps-boxes-move): 0.25 to 4, and 1 unless given. Without gliding boxes it has to be 1 (`camera_hud_glide_invalid`) |
| Which pictures are made | Only those [in which something can be seen to have changed](box-panel.md#fewer-pictures), a result's own too. But while results come, no picture stays up for more than about half a second without a new one, or three quarters at 3 results a second |
| A result with nothing to show | Does not take the panel down by itself. What is up stays as long as its rules keep it. When nothing is left, the panel is taken down once |
| Order | One thread sends everything. A picture made for one result is dropped if the next result, a clearing or the end came before it was sent. A clearing (standby, a stall, the end) forgets every thing and takes the panel down |
| A failure while drawing | Ends the run by its name, as one on the pipeline's thread does |

[The report page](camera-hud-report.md#a-run-with-gliding-boxes) says which numbers count results and which count
pictures.

### Each frame is looked at when it arrives

The helper sends frames at the run's rate. The pipeline has a limit of its own, half as much again as that rate
(`PIPELINE_HEADROOM`). So it holds back a source that sends too much, and never a frame that is on time. This is so in
every camera step.

Before #207 the limit was the run's rate itself, and each frame waited for the pipeline's next turn. In session 2 most
of the time from a camera frame to its box went by before the frame was looked at: 107 of 193 ms at 8 frames a second,
and 154 of 230 ms at 5 (medians, [E119](../evidence/e119.md)). Some 20 ms of that is the frame's way to the pipeline,
judging by earlier camera checks on the headset.

With stand-ins in the cloud, at 8 frames a second and with a detector that takes 60 ms, the change cut the time from
frame to box from 125 to 65 ms. With gliding boxes that is the time to the result's own picture:

- A box that was up already still stands where it was. In the next fifth of a second it does half of the way to its
  new place, and nine tenths if its thing has clearly moved.
- A new thing gets its box with the second result that finds it, an eighth of a second later, if it is recognized
  well.

**On the headset** session 3 was the first run with the change. Half of the frames were looked at within 59 ms,
against 107 ms in session 2's run at the same rate. But looking and finding took longer, 104 instead of 78 ms, now
with the other recognizer. So the time from frame to box fell only from 193 to 179 ms (medians,
[E120](../evidence/e120.md)). In session 4, after #212, the recognizer's [calls were
shorter](detection.md#how-long-a-call-takes), and the time from frame to box was 111 and 140 ms
([E121](../evidence/e121.md)). In session 7, with the app started from its icon, it was 54 to 70 ms
([E124](../evidence/e124.md)).

### The order of a run

1. **First use.** `prime` sends a blank frame through conversion, selection and drawing. Nothing of it is shown, saved,
   sent or counted. For step `LIVE` it also draws every letter of [the app's look](box-panel.md#the-apps-look) once. That
   took 24 to 78 ms on a busy cloud container.
2. **Permission for output.** The conditions of both [permission sites](one-run-record.md#the-two-permission-sites)
   are checked. Then the one-run record is checked and spent.
3. **Permission to show camera frames.**
4. The presence watcher's file digest is compared with the manifest's.
5. The pinned camera helper is asked, with `--describe`, for the digest of its contract.
6. The presence watcher is started and armed.
7. The bridge is started, then the helper's export. Right before the export, the helper's file digest is compared with the
   manifest's (`helper_digest_mismatch`).

**Nothing reaches SteamVR or the camera before the record has verified. Nothing is shown without an armed presence
watch.**

Step 1 exists because the first use of NumPy and OpenCV can hold Python for seconds. Meanwhile nothing would read the
helper's stream or the presence watcher's heartbeats, and the run would end for that reason alone. The detector's own
first use is not covered; it only delays the first box. If step 1 fails, the later checks are not made, so what they
would have refused stays unseen.

With a validation client nothing is displayed, and neither permission site is asked. `run_pipeline`, the mirror's HUD mode
and `require_synthetic` never look at a record, and `run_pipeline` refuses the camera source.

### How a run ended

| `status` | `reason` | When |
| --- | --- | --- |
| `completed` | `output_bound`, `max_frames`, `seconds`, or the helper's end reason, else `helper_bound` | A limit was reached |
| `presence_ended` | `standby` or `headset_removed` | The presence watch or the helper reported the headset off. `presence_watch.ended_run` says which. Never retried |
| `presence_watch_lost` | The loss, for example `watcher_exited` | The presence watcher died or went silent |
| `stopped` | `stop_requested`, or `stopped_before_launch` | The caller stopped the run, or did so before anything was launched |
| `cancelled` | `signal` | A stop signal came, such as Ctrl-C |
| `error` | `camera_path_prime_failed` | Step 1 failed. Nothing was launched, and the record is unspent |
| `error` | `presence_watch_not_armed` | Nothing was launched, and the record is spent |
| `error` | `contract_digest_mismatch` | At a terminal: the helper was built from another contract. Nothing was launched, and the record is spent. A window [checks before it opens](camera-hud-command.md#what-is-checked-before-the-window-opens) |
| `error` | The bridge's or client's own name, else `overlay_bridge_failed` or `overlay_client_failed` | The bridge or the client failed |
| `error` | The source's reason, else `camera_source_failed`. Or the error's name, else `camera_hud_run_failed` | The helper, the detector or the stage failed |

The command adds two:

- `refused`: a permission site refused, and nothing was launched.
- `cancelled` with `stop_button`, `window_closed` or `camera_half_ended`: a stop in
  [the headset window](camera-hud-command.md#the-headset-window).

A stage that has not run says `not_run`.

**After a run that started, `cleanup.ok` false means that it failed, whatever the `status` says.**

When several causes meet, the first of these is reported: an error of the client, an error of the run's own work, the
helper's presence end, a signal, an error of the source, a limit, the presence watch, a stop.

### Using the stage from code

- `run(stop=None)` works once (`camera_hud_stage_already_run`) and only on the main thread.
- An error during the run is not raised. `status`, `reason` and `error_type` name it, and the exception stays on
  `stage.failure`. Only a refusal by a gate is raised.
- A stage that is put together wrongly is refused by the name of the wrong part:
  `camera_hud_requires_camera_helper_source`, `camera_hud_requires_observed_frame_client`,
  `camera_hud_config_not_fixed`, `camera_hud_layout_mismatch`, `camera_hud_region_invalid`,
  `camera_hud_alignment_invalid`, `camera_hud_presence_watch_invalid`, `camera_hud_box_look_invalid`,
  `camera_hud_pictures_per_second_invalid`, `camera_hud_box_sure_invalid`, `camera_hud_box_strength_invalid`,
  `camera_hud_glide_invalid`,
  `camera_hud_target_label_invalid`, `camera_hud_limits_invalid`, `hud_threshold_invalid`,
  `hud_camera_directions_invalid`, `hud_camera_orientation_invalid`.

<a id="two-layouts-and-a-region-of-view-items-b5-and-l17"></a>

## Two layouts and a region of view

The stage draws for one of two fixed layouts, which must be the client's. All the rest is the same code for both:
deadlines, the bridge's answers, the account of what was on display, and the end.

| | Edge strip | Box panel |
| --- | --- | --- |
| Layout | `fixed-edge-hud-v1` | `head-fixed-box-panel-v1` |
| Chooses with | `camera_rows` | `camera_boxes` and the run's `alignment` |
| Draws with | `draw_tile` | `draw_boxes`, or `hud/box_neon.py` in step `LIVE` |
| `box_look` | Has none | `plain`, or `neon` in step `LIVE` ([the app's look](box-panel.md#the-apps-look)) |
| Picture | 320 x 128 pixels, BGR, made RGBA when sent | 512 x 512 pixels, RGBA, sent as drawn, top row first |
| Bytes in one update | 163,840 | 1,048,576 |
| `alignment` | Refused | Required. The neutral one is a value like any other |
| `directions`, `orientation` | Used | Not used |
| Nothing to show means | No rows | No boxes |

**Region and rotation.** `region` (a `camera.region.Region`) names the part of the camera frame the detector sees, and
the clockwise rotation that part gets after it is cut out. Boxes are mapped back to the whole frame before they are
chosen. The panel always works this way. The strip does so only when it does not see the whole frame unturned.

**The left camera's picture arrives a quarter turn from upright.** Turned 90 degrees clockwise (`--rotation 90`) it is
upright, and it is not mirrored ([E105](../evidence/e105.md)). The code does not find this out by itself.

**Arrows on the strip** say where the object is in the whole, unturned frame. `ROTATION_ORIENTATION` holds the
`orientation` that makes them follow the turned picture. The stage does not apply it by itself.

| `--rotation` | `orientation` that matches |
| --- | --- |
| 0 | `identity` |
| 90 | `rotate_90_cw` |
| 180 | `rotate_180` |
| 270 | `rotate_90_ccw` |

**Names.** The panel draws plain names from `labels.canonical`, for example "tv" for `mobilenet-ssd`'s `tvmonitor`,
and in step `LIVE` in capitals. The strip, the choice of boxes and every report keep the detector's names.

<a id="the-presence-watch-on-the-displayed-path-items-b5-and-l17"></a>

## The presence watch

The presence watch ends a run when SteamVR reports that the headset is off. Its program is the presence watcher. The
[recognition guide](../guides/camera-recognize.md#the-presence-stop---presence-watcher) describes it, with its
signals, times and refusals. This section is about displayed runs.

**Every run that shows camera boxes or names holds it.** No option turns it off. On the headset it has ended a camera
run that showed nothing ([E106](../evidence/e106.md)) and one that showed boxes ([E119](../evidence/e119.md)).

- The stage takes only an unused `PresenceWatch` of exactly that class, with its default waits
  (`camera_hud_presence_watch_invalid`).
- The run's stop event must be the watch's own (`camera_hud_presence_stop_mismatch`). Otherwise the signal would end
  nothing.
- A watcher at any path but the pinned one is refused before the record is spent.
- The watcher is asked to outlast the run by 20 s. It takes at most 1,820 s. One built before step `LIVE` takes 120 s,
  so it must be built again for a run of more than 100 s.
- After the run has ended, a signal or a loss is recorded and ends nothing. The watcher always ends with the run. If that
  is not proven, `cleanup.ok` is false.

| What happens | `status`, `reason` | What ran |
| --- | --- | --- |
| The watcher cannot be armed, or is lost again before the launch | `error`, `presence_watch_not_armed`. `presence_watch.refusal` says why | No bridge and no helper. The record is spent |
| During the arming the run is stopped, or the headset comes off | `stopped`, `stopped_before_launch`; `cancelled`, `signal`; or `presence_ended`, `standby` | No bridge and no helper. The record is spent |
| The headset comes off during the run | `presence_ended`, `standby` | The picture is hidden at once. Bridge and helper are stopped |
| The watcher dies or falls silent | `presence_watch_lost` with the loss | The same |
| Any end while the helper is still starting | The run's own, but `cleanup.ok` is false. The exit code is 1, or 128 + n after a signal | Nothing was shown. The helper was ended before it was ready |

`presence_watch.refusal` is one of [the watcher's
refusals](../guides/camera-recognize.md#when-the-watcher-does-not-start), or the stage's own: `watch_not_unused`,
`watch_not_live`, `watch_start_failed`.

**In the report** the block `presence_watch` is always there; without a watch `requested` is false. Look at `armed`,
`refusal`, `ended_run`, `run_end_reason`, `lost` and `cleanup_ok` first. `hide_written_after_signal_ms` and
`bridge_hide_after_signal_ms` count from the watcher's reading of the signal (`signal_ns`), and are null unless the watch
ended the run. `PRESENCE_KEYS` in `hud/camera_stage.py` has all keys.

## Cloud checks

| To check | Run |
| --- | --- |
| The command, its refusals and exit codes | `tests/test_camera_hud_command.py` |
| The client | `tests/test_observed_frame_client.py` |
| The stage, on the strip and on the panel | `tests/test_camera_hud_stage.py`, `tests/test_camera_hud_stage_panel.py` |
| How the app's boxes move, which of them are sure, and the thread that draws them | `tests/test_box_glide.py`, `tests/test_box_presenter.py` |
| Thirty simulated minutes, without gliding boxes | `tests/test_camera_hud_long_run.py` |
| The record and its writer | `tests/test_scope_record.py` |
| The presence watch and its program | `tests/test_presence_watch.py`, `tests/test_presence_watcher_native.py` |
| The targets and the picture | `tests/test_synthetic_targets.py`, `tests/test_synthetic_picture.py` |
| The headset window, alone and with a camera run | `tests/test_display_window.py`, `tests/test_paired_window.py` |
| The app's window and its look | `tests/test_app_window.py`, `tests/test_app_look.py` |
| The app from its icon: the record, the launch screen, the icon's scripts | `tests/test_app_start.py`, `tests/test_app_launch.py`, `tests/test_app_icon.py` |
| What that app watches itself, with a pretend `journalctl` | `tests/test_run_guard.py` |

The tests of displayed runs use the real bridge with a stand-in for SteamVR's library, `tests/fixtures/fake_vrclient.cpp`.
**They say nothing about a headset.**

<details>
<summary>Moved to pages of their own</summary>

- <a id="the-one-run-scope-record"></a>[The one-run record](one-run-record.md)
- <a id="the-command-l9"></a>[The command](camera-hud-command.md)
- <a id="the-apps-window"></a>[The app's window](camera-hud-command.md#the-apps-window)
- <a id="the-app-from-its-icon"></a>[The app from its icon](camera-hud-command.md#the-app-from-its-icon)
- <a id="the-report"></a>[The report](camera-hud-report.md)
- <a id="timings-and-their-timebases"></a>[Timings and their timebases](camera-hud-report.md#timings-and-their-timebases)
- <a id="what-was-on-display"></a>[What was on display](camera-hud-report.md#what-was-on-display)
- <a id="what-the-report-cannot-hold"></a>[What the report cannot hold](camera-hud-report.md#what-the-report-cannot-hold)

</details>
