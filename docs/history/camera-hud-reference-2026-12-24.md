# Camera HUD stage, client and report

> Historical snapshot, kept word for word when the documentation was simplified on December 24, 2026.
> It holds the full reasoning, quoted answers and earlier plans; it is not a current work list or an approval.
> Use the [maintained page](../reference/camera-hud.md) and [current work](../live-capture.md#current-work-order).

Work-order item L8 of the
[camera display work order](live-capture-2026-12-24.md#camera-display-work-order-adopted-2026-11-16):
the joint between the left-camera frame source
([L5](../reference/camera-helper.md#the-pipeline-source-l5)), the mask-free row selector
([L6](../reference/hud-runtime.md#row-selection)) and the bridge's observed-frame path
([L7](../reference/overlay.md#fixed-hud-mode-work-order-item-l7-2026-11-16)).

**Status: checked in the cloud; used on the Frame in attended sessions
([E109](../evidence/e109.md), [E118](../evidence/e118.md),
[E119](../evidence/e119.md), [E120](../evidence/e120.md), [E121](../evidence/e121.md),
[E122](../evidence/e122.md), [E123](../evidence/e123.md)), not accepted.** The [`camera_hud` command](#the-command-l9)
(L9) constructs the stage; it opens no gate, and real output is refused unless a
[one-run scope record](#the-one-run-scope-record) verifies (L10). Everything below
is checked against the camera stand-in, the validation bridge and, for the
real-output path, a fake OpenVR runtime that logs the bridge's calls. None of
that is a device result, and a time here is a Frame measurement only where it
names its evidence entry.

## The observed-frame client

`ObservedFrameClient` in `sightcircuit/observed_frames.py` is the only sender
of the observed frame (opcode `6`). It reuses `OverlayClient`'s transport (the
bounded pipe writes, the reader thread, the cooperative stop and its
escalation) and replaces what goes over it and which mode is started. It is a
module of its own so that `sightcircuit/overlay.py` stays as L7 pinned it:
`OverlayClient` starts the validation and replay streams and nothing else,
never names `--fixed-hud` and never sends opcode `6`.

| It sends | When |
| --- | --- |
| Observed frame | `submit_observed(frame_id, observed_ns, expires_ns, width, height, rgba)`: the caller's three numbers, unchanged. The identity must rise; the deadline may not exceed the observation plus one second (`observed_frame_packet` refuses it, as the bridge would). One frame waits at most: a newer one replaces it, and a frame whose deadline has passed when the writer reaches it is not sent |
| Hide request (opcode `5`, visible 0) | `take_down()`: the tile comes down now, and a frame still waiting is dropped |
| Show request (opcode `5`, visible 1) | Right after the first frame that follows a take-down, because the bridge keeps a hidden tile hidden until a show request |
| Keepalive | After `keepalive_seconds` (2 s by default, at most 5 s) without a packet: the last visibility request, repeated |
| Final hide | `end()`: as `take_down()`, and the client is latched: no frame is accepted and no show is written afterwards |
| Hide, then stop (opcode `3`) | `close()`, which calls `end()` first; the hide is skipped when the tile is already down |

It never sends a settings packet, a frame without a deadline or the
validation layout's expiring frame: `set_settings`, `freeze_settings`,
`submit_frame`, `submit_bgr` and `request_visibility` raise
`observed_frame_client_refuses_<what>`, and it never retransmits a frame.

**A named layout (item B3).** `ObservedFrameClient(layout=...)` takes one of
the bridge's [fixed layouts](../reference/overlay.md#fixed-layouts-work-order-item-b3-2026-11-24)
(`hud.contract.FIXED_LAYOUTS`, the contract's own objects and nothing else):
the bridge is launched with `--layout`, must repeat the name on its `ready`
line, and only frames of exactly that layout's size are queued. Without the
argument the client is the strip's, as described here, with the command line
it has always had. The stage and the command on this page pass no layout.
Real output with a layout is admitted only under a
[scope record](#the-one-run-scope-record) that names that layout
([who may show it](../reference/box-panel.md#who-may-show-it)).

**The keepalive repeats the request in force.** The
[overlay reference](../reference/overlay.md#expiry) describes the keepalive as a show
request, which with nothing presented is answered `no_image` and displays
nothing. That is what this client sends until the first take-down. While the
tile is taken down the keepalive is a hide instead: the bridge keeps a hidden
tile's pixels until its deadline, so a show inside that second would bring
back the tile that was just taken down. Either way the request repeats the
state the bridge is already in.

**The end is latched under the queue's lock.** `end()` sets the latch, drops
a waiting frame and asks for the hide in one step under the lock
`submit_observed` takes, so a submit racing the end is either dropped by the
end or refused after it. It cannot reset the take-down, and the writer sends
no show once the latch is set.

**The end-of-run hide is in-band.** It is a packet on the same pipe as the
frames. A frame the writer is already writing when the end comes is finished
first, and the bridge, one thread, uploads and may show that frame before it
reads the hide. The hide therefore trails the end by up to one frame's write
plus the uploads the bridge still has in hand; the bridge's own deadline
remains the bound on the tile. With no upload delay the fake runtime's hide
call started 0.4 ms after the end. With every upload stalled 600 ms it was
written 247 to 584 ms after the end and the bridge's hide returned 847 to
1,184 ms after it (two runs on this host, not a Frame measurement). The
report's `end` block carries both times so a device run measures them.
When the bridge is waiting, before a show, for an earlier hide's answer,
the end's hide is read only when that wait ends: up to the earlier hide's
lag, at most 250 ms for each wait it is queued behind
([overlay reference](../reference/overlay.md#expiry), row L28).

**It reads** the ready line (which must announce observed frames, and
`fixed_hud` exactly when real output was started), the first-frame line
(`frame_validated` or `frame_submitted`, kept with the time it was read),
every `frame_expired` line with its fields (the first 1,024; later ones are
counted), the visibility lines, the final report, and the bridge's answer to
each frame: `frame_presented` or `frame_refused`
([overlay reference](../reference/overlay.md#the-observed-frame-opcode-6)), kept by frame
identity (the first 4,096 of each; the counts go on past them, and a run of
step LIVE can have 18,000 results and, with gliding boxes, some 57,000
pictures) and handed to the listener in the
bridge's order. The visibility requests are kept the same way: the first
4,096 with what answered them, for `bridge.visibility_latency`, whose
`requests` counts every request while its other figures cover the
`records_kept` (`max_records` and `records_dropped` say how many that
leaves out; zero for a run within the cap). A malformed answer fails the client. Any exception on the
writer thread, a listener's included, fails the client too. `close()` is safe from
any thread, returns the same report every time, and confirms cleanup only for
a clean exit in the mode it started: a validation bridge that never
initialised a runtime, or a fixed-HUD bridge whose hide, texture clear and
destroy all returned.

**Real output is refused** unless a one-run scope record verifies. With
`validation_only=False` the client would start `--fixed-hud`. `check_start()`
and `start()` each call `require_real_output(client, layout)` before anything
is launched (`start()` directly, on the layout value it then launches with,
not through `check_start()`), and that passes the answer of
`fixed_hud_output_permitted(client, layout)` to the `LIVE_HUD_OUTPUT` gate's
one `require`. That function is the one place that decides. It answers `True`
only for a client whose `scope` is a `RunScope` that permits real output
([below](#the-one-run-scope-record)); a client without one, with any other
object in its place, or with a scope whose record does not verify is refused
as before. Nothing keeps the answer in the client: it asks every time, the
scope knows which client it granted, and at `start()` it checks the deadline
and the bridge's digest again. A real-output client starts once, its mode
cannot be changed after construction, and it ends real output itself at its
own bound (`max_output_seconds`). No argument, environment variable or bridge
line changes the answer, and the gate stays closed.

## The stage

`CameraHudStage` in `sightcircuit/hud/camera_stage.py` takes a
`CameraHelperSource`, a detector and an `ObservedFrameClient`, builds a
latest-only `Pipeline` with a one-second input age limit, and is that
pipeline's only sink. For each frame the pipeline processes:

1. the detector runs on the converted frame;
2. `camera_rows` selects the rows (`directions` and `orientation` are the
   stage's parameters; their defaults are not findings);
3. `draw_tile` draws the 320 × 128 tile from the rows alone;
4. one observed frame goes to the client with `observed_ns` the camera
   frame's own (never the send time), the camera frame's sequence as its
   identity, and `expires_ns = observed_ns + MAX_DISPLAY_AGE_NS`, or the run's
   own deadline (`seconds`) when that comes first.

| Rule | How the stage keeps it |
| --- | --- |
| A result whose observation is one maximum display age old is never sent | The pipeline skips it before any sink; `submit` checks again and counts `results_too_old`; the client's writer checks a third time before the write |
| Every newer result with rows is sent | Nothing is held back as unchanged. The bridge renews a deadline only for a newer observation, so the same rows from a newer frame are what keeps a label up. (The work-order row's "submit on change, refresh within 500 ms" predates L7's rule and would let a steady label lapse) |
| A result with no rows takes the tile down within one processing period | `take_down()` when the result arrives; no frame is sent for it. The next result with rows is sent and followed by the show request. The bridge's deadline for the last tile still runs, so unless a newer result with rows arrives first, a `frame_expired` line for the hidden tile (`already_not_visible` true) follows up to a second after that tile's frame ([E109](../evidence/e109.md)) |
| With nothing to show, the bridge stays connected | The client's keepalive, on its own writer thread, whatever the detector is doing |
| A slow or stopped detector lets the tile expire by itself | Nothing is sent, and the bridge clears the tile at its deadline and writes `frame_expired` |
| Any end of the run takes the tile down and closes the bridge | A watcher thread calls the client's `end()` the moment `stop` is set, without waiting for a detector call in flight: nothing is accepted afterwards and the hide is written, behind at most the frame already being written (the in-band limit above). The pipeline then clears and closes its sink, and `run` closes the client again in case the sinks were never opened |
| A presence end clears the tile at once | The source sets `stop` when it accepts the `headset_removed` or `standby` end packet, while the helper may still be alive; the watcher's hide follows within this process's scheduling, subject to the same in-band limit |
| A bridge that ends, or a client that fails, ends the run at once | The same watcher looks at the client every 20 ms and sets `stop` itself, so the camera helper is stopped whatever the detector is doing. A result that reaches `submit` inside those 20 ms meets the client's error on the pipeline's thread first and raises it, which ends the run the same way. `end.bridge_ended_first` records either, as long as the run had not already ended |
| A frame the client refuses is never silently lost | `submit` counts it as after the end when the run has ended, and raises otherwise (`observed_frame_client_not_running`) |

### Two layouts and a region of view (items B5 and L17)

The steps above are the strip's. The stage draws for one of the bridge's
[fixed layouts](../reference/overlay.md#fixed-layouts-work-order-item-b3-2026-11-24),
named by `config` (one of the contract's own `FIXED_LAYOUTS` objects; the
strip unless the box panel is named), and it must be the layout its client
names: a stage that would draw one layout through a client that sends
another is refused when it is built (`camera_hud_layout_mismatch`).

| | Strip (`fixed-edge-hud-v1`) | Box panel (`head-fixed-box-panel-v1`) |
| --- | --- | --- |
| Step 2 | `camera_rows` | [`camera_boxes`](../reference/box-panel.md#camera_boxes) with the run's `alignment` |
| Step 3 | `draw_tile`, 320 × 128 BGR, converted to RGBA when sent | [`draw_boxes`](../reference/box-panel.md#the-renderer), or in step `LIVE` [`draw_neon_boxes`](../reference/box-panel.md#the-apps-look) (`box_look`), 512 × 512 RGBA, sent as drawn, row 0 first |
| One update | 163,840 bytes | 1,048,576 bytes |
| `alignment` | refused: rows take none | required, an `Alignment`; the neutral one is a value like any other. The project's own five numbers, never the SDK's calibration |
| `directions`, `orientation` | the stage's parameters | not used |
| A result with nothing to show | no rows | no boxes: no detection, or every detection dropped by a rule of `camera_boxes` |

Everything in the table of rules above is the same code for both: the
deadline from the camera frame's observation, sending every newer result,
the acknowledgements and the ledger (fed from the rows' labels or from the
selection's), the watcher, the end, the latch and the bridge-death path.
`tests/test_camera_hud_stage_panel.py` runs the strip's stage suite with
the panel: of the 30 tests the strip had, 26 are run with nothing changed
for the panel, three through the harness's layout parameters (the frame
size the client takes and the payload expected for a result), and one, the
strip's names-only rows and orientations, does not apply to the panel and
is left out there by name. One assertion of that suite was restated for
both layouts when the megabyte made it fail: that every frame's write
returns before its deadline is not something the stage promises of a frame
handed over just before the run's own end (`frames.written_past_deadline`
counts exactly that), so the suite now asserts what is promised and forces
the case on every run.

**What the sites compare is read-only.** `config`, `region`, `alignment`
and `presence_watch` are properties without setters, and whether a frame is
prepared (`prepares`) is derived from the layout and the region on every
frame, so the sites cannot approve one view and the run use another.
`presence_watch` is whether the stage holds a watch, not a flag beside it
([the presence watch](#the-presence-watch-on-the-displayed-path-items-b5-and-l17),
below).

**A detection is judged in the detector's input, before its box is mapped.**
Taking a box back to the whole frame sorts, clamps and rounds it
(`Mapping.to_frame`), so `valid_detections` first drops every detection
whose box is not a list or tuple of four coordinates the layout's selector
takes with `0 <= x0 < x1 <= width` and `0 <= y0 < y1 <= height` of the image
the detector was given: a box outside the input, inverted, empty, with a
NaN or an infinity, of three numbers, `None` or text. They are counted
(`view.invalid_detections`, and on the panel in `boxes.dropped.invalid`) and
never raise, so a region or a rotation does not change which detections
count as valid, and a malformed box cannot end a run and waste its record.

**A rotation and the strip's arrows.** With a rotation the panel shows the
region as the detector saw it. The strip's arrows do not follow the
rotation: boxes are taken back to the unturned whole frame and the arrow is
worked out there, so it refers to the camera's delivered image unless
`orientation` is given as well. `ROTATION_ORIENTATION` is the pairing that
makes the arrows refer to the image as the detector saw it (90 with
`rotate_90_cw`, 270 with `rotate_90_ccw`, 180 with `rotate_180`); the stage
does not apply it, because both are the operator's arguments.

**The rule for nothing to show is one rule, kept, except with [gliding
boxes](#gliding-boxes-step-live).** A result with no rows, or
with no boxes, takes the tile down at once with a hide request and nothing is
sent for it; the next result with something to show is sent and followed by
the show request. An all-transparent panel is therefore never uploaded: an
empty view costs one small packet, not a megabyte, and the panel is down by
name and not merely see-through.

**The region of view** (`region`, a `camera.region.Region`; item L17). With a
region the detector is given that rectangle of the native frame, resized and
turned by its quarter turn (`region.prepare`, as in
[bounded recognition](../guides/camera-recognize.md#a-region-of-view)), and
its boxes are taken back to the whole frame (`Mapping.result`) before rows or
boxes are selected: `camera_rows` gets the mapped detections and the box
space's shape, so an arrow says where the object is in the whole frame, and
`camera_boxes` gets them with the frame's `Mapping`, so the panel shows the
region as the detector saw it. The region and the rotation are arguments,
not findings: nothing here knows which way up the camera image is (E103
found the left camera's image a quarter turn from upright and left open
which one). The strip with the whole frame, unturned, converts the frame as
it always did; any other region, and every panel run (its boxes need the
`Mapping`), is prepared by the stage itself.

**Per-frame time on the fake path: cloud figures, not Frame figures.** One
x86_64 cloud container (4 virtual cores, Python 3.12), the camera stand-in
producing 2464 × 2464 frames at 5 a second, a scripted detector that returns
five boxes and takes no time, the validation bridge; 50 frames a row,
milliseconds as p50 / p95. `prepare` is the pipeline's conversion step (the
crop, the resize to the processing size and the turn); the next five are the
stage's own steps (`steps_ms` in the report).

| Layout, view | `prepare` | `map` | `select` | `draw` | `pack` | `queue` | all processing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| strip, whole frame | 10.6 / 13.3 | 0 | 0.06 / 0.10 | 0.16 / 0.26 | 0.10 / 0.17 | 0.08 / 0.22 | 10.9 / 13.7 |
| strip, centre half turned 90 | 6.6 / 8.0 | 0.04 / 0.10 | 0.05 / 0.09 | 0.17 / 0.26 | 0.09 / 0.15 | 0.08 / 0.10 | 7.0 / 8.3 |
| panel, whole frame | 10.1 / 11.8 | 0.04 / 0.06 | 0.69 / 1.13 | 0.99 / 1.46 | 0.17 / 0.27 | 0.30 / 0.49 | 12.2 / 14.2 |
| panel, centre half turned 90 | 6.1 / 7.8 | 0.03 / 0.06 | 0.68 / 1.19 | 0.90 / 1.47 | 0.16 / 0.23 | 0.28 / 0.40 | 8.1 / 10.4 |

The panel's rows are the plain look's; step `LIVE` draws in the app's look,
which takes about a millisecond more, and on a thread of its own ([gliding
boxes](#gliding-boxes-step-live)).
On this host the panel costs about 2 ms a frame more than the strip (exact
rational mapping of five boxes, the megabyte drawn, one copy to bytes, one
copy into the packet), and a region costs less than the whole frame because
less is resized. The detector, not the stage, is the larger part of a real
frame's time. Unless the boxes glide, the stage adds no thread, no timer and no polling for the
panel: the steps run once per result on the pipeline's thread. What a
megabyte costs the Frame's CPU and its compositor is unknown, at 5 a second
and at the up to 30 a second of gliding boxes
([the megabyte, measured in the cloud](../reference/box-panel.md#the-megabyte-measured-in-the-cloud)).

<a id="gliding-boxes-step-live"></a>

**Gliding boxes (step `LIVE`, work-order item L36).** With
`pictures_per_second` above 0 (at most 60, only with `box_look="neon"`:
`camera_hud_pictures_per_second_invalid`) a result is not drawn on the
pipeline's thread. `submit` tells it to a `BoxPresenter`, whose thread draws
what is to be seen at each moment and hands it to the stage, also between two
results; [how the boxes move](../reference/box-panel.md#how-the-apps-boxes-move) is its
rule. For the client, the bridge, the ledger and the report each such picture
is a frame like any other. What is particular to it:

| | With gliding boxes |
| --- | --- |
| Identity | the camera frame's sequence × 64 plus the picture's number among that frame's, 0 for the result's own and from 1 for those between (`identities.frame_identity` `camera_frame_sequence_x64_plus_picture`). It rises with every picture, as the bridge asks |
| Observation and deadline | the camera frame's, for every picture of its result: one second after it, or earlier, so that no box is up for longer than a second after its own thing was last seen. A picture whose deadline has passed is not sent |
| What is looked at | detections from 0.2 under the threshold (`box_glide.DOUBT`), but not under 0.05 unless the threshold is (`LOOKS_FROM`: at 0 a detector may return every candidate it has), and up to 16 things a result where five are drawn: `boxes.boxes_selected` counts those, `boxes.boxes_sent` the boxes of each result's first picture. The run's threshold is in `config.threshold` as before; `boxes.threshold` is the lower one, so `boxes.detections` does not compare with a report from before item L36 |
| A result with no boxes | does not take the panel down by itself: what is up stays as long as [its rules](../reference/box-panel.md#how-the-apps-boxes-move) keep it, and the panel is taken down once, when nothing is left to show. Nor does a thing's first result bring it up: it counts under `results_without_rows` |
| Order | one thread sends everything; a picture made for one result is dropped when the next result, a clearing or the end came before it could go out. `clear` (standby, a stall, the end) forgets every thing and takes the panel down |
| Sure or unsure | with `box_sure`, two scores, [each box by its own](../reference/box-panel.md#sure-and-unsure-boxes), cyan or white; null, and all boxes in one colour, without gliding boxes (`camera_hud_box_sure_invalid`) and with `--one-colour` |
| How softly | with `glide`, so many times the times [as built](../reference/box-panel.md#how-the-apps-boxes-move) (0.25 to 4, 1 unless given; `camera_hud_glide_invalid`) |
| In the report | `config.pictures_per_second`, `config.glide` and `config.box_sure`; `boxes.boxes_sent_sure` and `boxes.colour_changes`; `frames.between`, how many of the `submitted` were drawn between two results; ages (`output_age_ms`, `capture_to_display_age_ms`) of the results' first pictures alone, since a later picture of the same frame is older by design; `steps_ms.draw`, `pack` and `queue` per picture; `processing_ms` ends at `boxes_selected`. A result whose own picture was overtaken by the next result, or came too late, is under `results_with_rows` and in neither `boxes.results_sent` nor `results_after_end` |
| A failure while drawing | ends the run by its name, as one on the pipeline's thread does |

**The pace.** The helper paces its frames at the run's rate, and each is to be
looked at when it arrives. Until work-order item L36 the pipeline held itself
to that same rate by a clock of its own, so each frame waited for the
pipeline's next turn, up to a whole period: in session 2, 154 ms of the 230
between a camera frame and its box at 5 a second had gone by before it was
looked at, and 107 of 193 at 8 (p50, [E119](../evidence/e119.md); by the camera
checks some 20 ms of that is the frame's way to the pipeline). The pipeline's cap is now half as much again as
the run's rate (`PIPELINE_HEADROOM`): it still holds a source that sends more
than it was asked for, and no longer a frame that is on time. On the stand-ins
in a cloud container, with a scripted detector that takes 60 ms, the wait went
from 61 to 1 ms and the time from frame to box from 125 to 65 ms (p50, 8 a
second). This holds for every step. On the Frame, in session 3, the wait went
from 107 to 59 ms and the time from frame to box from 193 to 179 (p50,
[E120](../evidence/e120.md)), with another recognizer, whose looking and
finding took 104 ms instead of 78. With
gliding boxes the cloud's 65 ms are to the result's own picture, in which a box that was
up already still stands where it was: it glides to its new place, most of the way
in the next fifth of a second where something has clearly moved
([how the boxes move](../reference/box-panel.md#how-the-apps-boxes-move)); and a thing that was not up yet has its box, when it is
recognized well, with the second result that finds it, an eighth of a second later.

`run(stop=None)` must be called on the main thread, because the source's
supervision primitive takes the process's signals. It calls
`client.check_start()` first, so a refused start launches neither the helper
nor the bridge. An error during the run is not raised: the report carries it
as `status` `error` with a `reason` code and the exception's type, the
exception itself stays on `stage.failure`, and the cleanup verdicts are
reported either way. A stage runs once. `threshold`, `max_fps`, `max_frames`
and `seconds` are checked and turned into plain `float` and `int` when the
stage is built, so a NumPy scalar cannot fail the report at the end of a run.

| `status` | `reason` | When |
| --- | --- | --- |
| `completed` | `max_frames`, `seconds`, or the helper's end reason | The pipeline's or the helper's own bound |
| `stopped` | `stop_requested` | The caller set `stop` |
| `stopped` | `stopped_before_launch` | The caller's stop came while the presence watch was arming; nothing was launched |
| `presence_ended` | `headset_removed` or `standby` | The helper's end packet said so, or the presence watch's ending signal did (`standby`; `presence_watch.ended_run` says which); never retried |
| `presence_watch_lost` | the loss's own reason, for example `watcher_exited` | The watcher died or went silent during the run: the tile is hidden and the run ends |
| `cancelled` | `signal` | The supervision primitive took a signal |
| `error` | `presence_watch_not_armed` | The run holds a watch and it could not be armed; nothing was launched |
| `error` | `camera_path_prime_failed` | The path's first-use payment (`prime`) failed, before the record was checked; nothing was launched and the record was not spent |
| `error` | the client's error when it is a bare code, else `overlay_bridge_failed` (the bridge left without a final report or was forced) or `overlay_client_failed`; otherwise the source's reason, the exception's text when it is a bare code, else `camera_hud_run_failed` | A bridge that failed, a failure on the client's threads, a helper error, a detector or sink exception |

A caller treats `cleanup.ok` false as a failed run whatever the status, as
the source's report already requires.

**The stage and the gates.** With a validation client the stage displays
nothing; with the real helper that is bounded recognition without display,
the class of use `camera_recognize` already is. Showing camera-derived labels
needs the client's real-output start, which is refused. `run_pipeline` still
refuses the camera source.

### The presence watch on the displayed path (items B5 and L17)

Every run that shows camera-derived boxes or names in the headset holds the
[presence
watch](../guides/camera-recognize.md#the-presence-stop---presence-watcher)
(owner decision of 2026-11-25). It is `camera.presence.PresenceWatch`, the
class the run without display uses, on the watcher the checkpoint manifest
pins. The watch is asked to outlast the run by 20 s, within the watcher's own
bound of 1820 s (120 s until work-order item L32: step LIVE's 1800 s and that
margin; a watcher built before then refuses a longer watch). By window the
pinned watcher is checked before the window opens, as the helper is: its file
digest against the manifest's pin, then its `--describe`, whose
`seconds_range` must reach the run's watch; a watcher built earlier is refused
there as a usage error (`presence_watcher_range_too_short`), nothing shown and
the record unspent. At the terminal there is no such check: the watch is armed
after the record's check, so a run whose watch that watcher cannot hold ends
`presence_watch_not_armed` with nothing launched and its record spent.
`CameraHudStage(watch=...)` takes one (anything else is
`camera_hud_presence_watch_invalid`), and `presence_watch` is true exactly
when the stage holds one. The run's stop event is the watch's own; a caller
that passes another is refused (`camera_hud_presence_stop_mismatch`), because
the watch's signal would then end nothing.

**The order.** In real output the record's check comes first and consumes
the record, as it always did. The stage then gives the watch the watcher's
digest from the manifest and arms it, and only then launches the bridge and
the helper. So nothing that reaches the runtime or the camera starts before
the record verifies, and nothing is displayed without an armed watch. The
consequence is stated, not hidden: a run whose watch cannot be armed has
spent its record. The camera site's preconditions, which consume nothing,
refuse a watch on any path but the pinned watcher's beforehand.

| What happens | `status`, `reason` | What ran |
| --- | --- | --- |
| The watcher cannot be launched, has another digest than the manifest's (`watcher_not_pinned`), does not say `ready` in time, reports an error or a headset already in standby, or is lost again before the launch | `error`, `presence_watch_not_armed`; the watcher's own word is in `presence_watch.refusal` | nothing: no bridge, no helper |
| The stage's watch is not one it may run with: used before the stage armed it (`watch_not_unused`), not armed with a running watcher after its start answered (`watch_not_live`), or its arming raised (`watch_start_failed`) | `error`, `presence_watch_not_armed`; the stage's word is in `presence_watch.refusal` and `armed` is false | nothing: no bridge, no helper |
| A stop or a signal while the watch is arming | `stopped`, `stopped_before_launch`, or `cancelled`, `signal` | nothing |
| The watcher's ending signal (SteamVR's standby event) during the run | `presence_ended`, `standby` | the tile is hidden at once; both children are stopped |
| The watcher dies, or is silent past its heartbeat bound, during the run | `presence_watch_lost`, the loss's reason | the same: a watch that is not there holds nothing up |
| The watcher's signal, a loss or a stop while the helper is still starting (the watch armed, no frame yet) | the run ends with `cleanup.ok: false` and exit code 1: the helper is ended by its supervision before it has started (`helper_exit`) and its cleanup is not confirmed | nothing was shown. The helper's cleanup rule is older than the watch and is not changed here |

The end is the one every other end takes: the stop event wakes the stage's
end thread, which latches the client and writes the in-band hide without
waiting for the detector. The stage adds no thread, timer or polling loop
for the watch, but the watch brings its own: every displayed camera run now
has the watch's reader thread, which waits on the watcher's pipe with a
50 ms timeout and checks the age of the last heartbeat on every pass. The
stage takes only a watch of the exact type, not yet started or closed and
with the default waits, and after arming it requires a running watcher and
a live reader. After the run's end a
signal or a loss is recorded and ends nothing, and the watcher is always
ended with the run (SIGTERM, a bounded wait, then SIGKILL).

**The report's `presence_watch` block** is always there (`requested: false`
for a stage without a watch): `requested`, `armed`, `refusal`, `protocol`,
`watcher_sha256`, `ended_run`, `run_end_reason`, `ending_signal`,
`signal_ns`, `signal_received_ns`, `hide_written_after_signal_ms`,
`bridge_hide_after_signal_ms`, `frames_received_after_signal`, `lost`,
`lost_ended_run`, `event_count`, `heartbeats`, `exit_code`, `forced_kill`,
`cleanup_ok` and `camera_data_read` (false: the watcher reads SteamVR's
events and the headset's activity level, nothing of the camera). The two
signal-to-hide times are measured from the watcher's own reading of the
signal (`signal_ns`, the same monotonic clock), not from when this side
noticed it, to the final hide's write and to the bridge's answer for it;
they are null unless the watch ended the run. `cleanup` keeps its four
keys; a watcher that is not proven gone makes `cleanup.ok` false and says
so in `presence_watch.cleanup_ok`.

## The one-run scope record

Work-order item L10: the diagnostic tier of
[decision D3](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), without the
mask, as the owner extended it on 2026-11-16 (decision 15) to one record per
displayed step. Library: `sightcircuit/runtime/scope.py`. It opens no gate:
`gates.claims()` reports every claim false before, during and after a run
under a record.

**What it is, and is not.** A record is a small JSON file that ties one run
to one approval. It is a procedural control against mistakes, not a
cryptographic one. Nothing is signed. Anyone who can run the writer on the
Frame can write a record, and anyone who can edit files there can forge one
or delete the ledger. The owner's approval, given in the Frame manager's
session or, in [the app from its icon](#the-app-from-its-icon), by their press
on Start, is the authority. The record makes the ordinary mistakes fail
closed: the wrong commit, a rebuilt binary, a second run, a run after the
sitting, the wrong source, a longer run, another program, and since schema
version 2 (work-order item B5, 2026-11-25) another layout, another region or
rotation of the camera image, another alignment, and a camera run without
the presence watch, for which no record is written or accepted.

**Schema version 2.** Version 1 (item L10) bound `fixed-edge-hud-v1` and its
digest as constants and compared them with nothing, because there was one
geometry. Version 2 changes two things and nothing else: `hud_config_id` and
`hud_config_sha256` may name either of the bridge's
[fixed layouts](../reference/box-panel.md#who-may-show-it) and are compared with what the
run is about to show, and four fields are new: `region`, `rotation`,
`alignment` and `presence_watch`. A record that states any other version is
refused as `scope_record_schema_unsupported`, whatever else it holds; it is
never read with the old meaning. The ledger, the run id, the deadline, the
steps and their bounds, the runner and the writer's place outside the
operator commands are unchanged.

| Field | Bound to |
| --- | --- |
| `step` | `L-D2` (the canary's picture), `L-D3`, `L-D4`, `L-D5`, `B4` (the panel's alignment targets) or `LIVE` (camera boxes until Stop, work-order item L32) |
| `source` | `synthetic` for L-D2, L-D3 and B4 (the camera is never opened), `arcturus_camera_left` for L-D4, L-D5 and LIVE; the step fixes it |
| `runner` | `camera_hud`, the only runner a record may name. The caller declares its own name, so this field keeps a record written for another runner from being accepted by a caller that names itself truthfully; it cannot identify the calling program |
| `hud_config_id`, `hud_config_sha256` | the layout the run may show: the id of one of the contract's fixed layouts (`fixed-edge-hud-v1`, `head-fixed-box-panel-v1`) and the digest of that layout's fields as this checkout computes it. The run's own layout must be the same, by id and by digest |
| `region`, `rotation` | the view the detector is given: four fractions of the native frame `[x0, y0, x1, y1]` and the clockwise quarter turn (0, 90, 180, 270), by the rules of the [region of view](../guides/camera-recognize.md#a-region-of-view). A camera step's record always states both (the whole frame, unturned, is `[0.0, 0.0, 1.0, 1.0]` and `0`); the synthetic step has no frame and states `null` for both |
| `alignment` | the wearer's [alignment](../reference/box-panel.md#the-alignment), its five numbers (`scale_x`, `scale_y`, `offset_x`, `offset_y`, `turn`), for a camera step on a layout that maps boxes to a panel; the neutral alignment is stated like any other. `null` for the strip, which takes none, and for the synthetic step. The numbers are the project's own format metadata, never the SDK's calibration |
| `presence_watch` | whether the run must hold the [presence watch](../guides/camera-recognize.md#the-presence-stop---presence-watcher): always `true` for a camera step, on either layout (owner decision of 2026-11-25: no record is written for a run that shows camera-derived output without it, and one that says `false` is refused, `scope_presence_watch_required`); always `false` for the synthetic step, which opens no camera. This narrowed which values a record may state and changed no field, so the schema version stays 2; no record had been written on any device |
| `revision` | the checkout's full commit |
| `manifest_sha256` | the SHA-256 of the [checkpoint manifest](../reference/hud-development.md#checkpoint-manifest-identity-and-verification) file, which must be of schema version 4 and carry the `camera_hud` group, and so pins the camera helper, the presence watcher, the bridge, the models, every module, the inference runtime's version and the camera HUD's scripts, and records each fixed layout's digest |
| `run_id` | 32 random hexadecimal characters; single-use through the ledger |
| `created_utc`, `deadline_utc` | absolute UTC times; the deadline is at most 240 minutes after creation, and the whole run must fit before it |
| `max_seconds` | the run's duration bound, at most the step's: 120 s for L-D3 and B4, 180 s for L-D2, 40 s for L-D4, 100 s for L-D5 (30 s and 90 s until the owner's decision of 2026-11-29; L-D5's 100 s needs camera export v3) and 1800 s for LIVE (work-order item L32, the owner's answer of 2026-12-22, "Yes, up to 30 minutes"; it needs camera export v4). A record written with a lower `max_seconds` bounds its run at that: a LIVE record of 600 serves runs of up to ten minutes and refuses a longer one (`scope_duration_over_record`) |
| `approval` | a reference to the owner's approval: an identifier of at most 64 characters, never free text. In a record that the app wrote at a press on Start it is `app-start-STAMP` |
| `statement` | the fixed sentence that the record is a procedural control, opens no gate and is not an approval |

**The writers.** `scope.write_record` creates a record, and two callers use it:
`scripts/stage_scope_record.py` and, since work-order item L45,
`runtime/app_start.py`, for step LIVE alone, when the wearer presses Start in
[the app from its icon](#the-app-from-its-icon). The staging tool is for
the Frame manager, when staging a step the owner approved. It lives in
`scripts/` as a standalone file and is deliberately not one of the active
operator commands: it has no body in `sightcircuit/commands/`, no console
entry point, and no command imports it, so nothing an operator starts a run
with can create a record, but for that press in the app. The checkpoint manifest pins it in the `camera_hud`
group. It reads the revision, the manifest digest and the layout's
digest from the checkout, requires the manifest to carry the `camera_hud`
group and to verify at that moment (so never a dirty tree or another build),
takes the source and the default duration from the step, and refuses an
unknown step, a free-text approval, a duration over the step's bound, a
validity outside 1 to 240 minutes, an existing path and a path that would
dirty the checkout. The staging tool itself also refuses a record that is
not valid for longer than the run it bounds
(`scope_validity_not_longer_than_run`, since the review of work-order item
L32): the whole run must end before the record's deadline, so
`--valid-minutes` times 60 must be more than `--max-seconds`, or more than
the step's bound when none is given (a LIVE record for its full 1800 s needs
more than 30 valid minutes). A value outside the writer's own ranges keeps
the writer's name for it. What the run may show is named, not defaulted:

| Option | For | Without it |
| --- | --- | --- |
| `--layout ID` | every step | refused: no record names a layout nobody chose |
| `--region X0,Y0,X1,Y1`, `--rotation DEGREES` | camera steps | the whole frame, unturned, stated in the record; the synthetic step refuses both |
| `--alignment SX,SY,OX,OY,TURN` | camera steps on a panel layout | refused there (the neutral alignment is `1,1,0,0,0`), and refused everywhere else when given |
| `--presence-watch required` | camera steps | refused for a camera step: it has no default, so the requirement is stated by whoever stages the step. `none` is refused for a camera step by name (`scope_presence_watch_required`); the synthetic step refuses `required` |

The example below is the strip's L-D3 record (`fixed-edge-hud-v1`), kept for
its shape; a run on the strip does not count for row G9 (the owner,
2026-12-02). The box panel's staging commands, the ones the displayed steps
use, are in the guide's [same steps on the box
panel](camera-hud-guide-2026-12-24.md#the-same-steps-on-the-box-panel).

```bash
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout fixed-edge-hud-v1 \
  --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-L-D3.json
```

Running it is a device-side staging action that follows an approval; it is
not run from a cloud session, and the block above is its shape, not an
instruction.

**The check.** A runner holds a `RunScope`: the record's path, the manifest's
path, its own name, the step it is running, the source it will read, its
duration, the layout it shows (one of the contract's own objects; the strip
unless another is named) and its view: region, rotation, alignment and
whether it holds the presence watch. Naming the paths permits nothing.
`permit(use, holder)` answers the literal `True` or `False`. The first call
verifies everything, in order, and stops at the first refusal, which
`refusal` names:

| Order | Check | Refusal |
| --- | --- | --- |
| 1 | The request: runner `camera_hud`, a known step and source that belong together, a positive finite duration, a layout that is one of the contract's objects (not a copy or a name), and a view that is well formed and belongs to that source and layout | `scope_runner_not_permitted`, `scope_source_not_permitted`, `scope_step_unknown`, `scope_step_source_mismatch`, `scope_duration_invalid`, `scope_geometry_mismatch`, `scope_region_invalid`, `scope_region_not_for_source`, `scope_alignment_invalid`, `scope_alignment_not_for_layout`, `scope_presence_watch_invalid`, `scope_presence_watch_required` (a camera step without the watch), `scope_presence_watch_not_for_source` |
| 2 | The record: present, at most 4,096 bytes, no key written twice, of schema version 2, exactly the fields above, a known step with that step's source, a fixed layout with this checkout's digest for it, the view stated as the writer states it for that source and layout, a duration within the step's bound | `scope_record_missing`, `scope_record_schema_unsupported`, `scope_record_invalid`, `scope_step_unknown`, `scope_source_not_permitted` (the mirror, both cameras, anything else), `scope_step_source_mismatch`, `scope_geometry_mismatch`, the view's refusals of row 1, `scope_duration_over_bound` |
| 3 | The request against the record, field by field: the same step and source; the same layout by id and digest; the same region, rotation, alignment and presence-watch requirement, compared exactly, number for number; a duration within the record's | `scope_step_mismatch`, `scope_source_mismatch`, `scope_layout_mismatch`, `scope_region_mismatch`, `scope_rotation_mismatch`, `scope_alignment_mismatch`, `scope_presence_watch_mismatch`, `scope_duration_over_record` |
| 4 | The clock: the record was not created more than 60 s in the future, the deadline has not passed, it is not more than 240 minutes ahead, and the run would end before it | `scope_record_from_the_future`, `scope_record_expired`, `scope_deadline_too_far`, `scope_run_would_pass_deadline` |
| 5 | The revision: the checkout's commit is the record's | `scope_revision_mismatch` |
| 6 | The manifest: the file's digest is the record's; it is of schema version 4; it carries the `camera_hud` group with a digest for the helper and for the presence watcher, for every step; the digest it recorded for the record's layout is the record's; and `verify_manifest` reports `verified` (clean tree, every pinned file, binary, model and package as recorded) | `scope_manifest_digest_mismatch`, `scope_manifest_schema_unsupported`, `scope_manifest_lacks_camera_group`, `scope_manifest_layout_mismatch`, `scope_manifest_not_verified` |
| 7 | The run id: unused, and marked used now by creating `artifacts/scope-ledger/<run_id>.json` exclusively | `scope_run_id_used`, `scope_ledger_unavailable` |

Only then is the scope granted, for its source's uses: real HUD output, and
for the left camera also camera input to the display. The run id is consumed
as the last step of the verification, inside the permission check, so before
the bridge or the helper is launched. An exception anywhere in it is a
refusal (`scope_verification_failed`).

**Which refusals spend the record.** Rows 1 to 6 consume nothing. A run that
differs from its record in any bound field (row 3), or whose record, clock,
revision or manifest does not verify, is refused with the run id unused, and
the same record still serves a run that asks for what it binds. The run id
is spent by row 7 alone, when everything else verified; from then on it
stays spent whatever happens: a start refused past the deadline, a bridge
rewritten between the check and the launch, a run that fails before or
after its bridge started. A run that is refused, or that fails before its
bridge started, gives its scope back (`ObservedFrameClient.withdraw` revokes
it), so that scope object starts nothing later; that is item L10's rule,
unchanged ([revoking](#the-one-run-scope-record), below). Once the bridge
has started `withdraw` does nothing: the scope stays `granted` for the rest
of that run, its client can start no second bridge, and no other client can
hold its use. A re-run after a spent record is a new approval and a new
record.

**Two names for one refusal, and which to read first.** A refused run
carries the site's name in `reason` and the scope's own in
`command.refusal`. Read `command.refusal` first: it says what the record
check found (`scope_layout_mismatch`, `scope_step_mismatch`,
`scope_record_expired`, ...), or `site_preconditions_failed` when a site
refused before the record was consulted. `reason` only says which site
refused and whether the layout differed: it is
`fixed_hud_layout_not_approved` whenever the layout about to be launched is
not the one the scope and the record it read bind, and that can be true
while the scope stopped at an earlier check. A record for another step that
also names another layout ends `reason: fixed_hud_layout_not_approved`,
`command.refusal: scope_step_mismatch`: both are true, and the step is what
to fix first.

**The two sites compare what runs with what was asked.** A scope is granted
for a request equal to its record; each permission site then requires the
request to be what actually runs, before the record is consulted. The output
site compares the layout the client is about to launch with the scope's and,
once the record is read, with the record's id and digest
([who may show it](../reference/box-panel.md#who-may-show-it)); it already compared the
duration and the bridge. Each site reads the client's scope once and
judges, asks and compares that one object. The camera site compares the
layout and the view with the stage's own (`stage_view_bound`): the scope's
layout must be the contract's object the stage draws for, and its region,
rotation, alignment and presence-watch requirement, stated as a record
states them, must equal the stage's region and turn, its alignment's five
numbers (or none) and whether it holds the watch. Any difference is refused
with the record unspent, so a record is never spent on a run that would not
do what it says. A stage that holds no watch is therefore served by no
camera record, since every camera record requires it. With row 1's rule a
record and a request can no longer disagree about the watch (each is
refused by its own name first), and `scope_presence_watch_mismatch` stays
in row 3 as the second line.

**What verification runs.** It hashes files and runs read-only queries: `git`
for the commit and the tree's state, and, where no package database is
readable (the Frame's case), the manifest's read-only `pacman -Q` for the
SteamVR package. It starts nothing else, and nothing that it starts writes.

**Holders, and asking again.** A use goes to the first holder that asks for
it (the client for real output, the stage for camera input) and to no other
object. Nothing keeps the answer outside the scope. When the holder asks
again, which the client does at `start()` right before it launches the
bridge, the scope answers `True` only if it has not been revoked, the run's
remaining seconds still end before the deadline, and the binary that use
launches still has the digest the manifest recorded. Nothing is consumed
again. So a start after the deadline, or with the bridge rewritten after the
check, is refused. What remains between that answer and the launch is the
launch itself. For the helper, `run_export` hashes the binary once more
right before its launch and ends the run `helper_digest_mismatch`, with
nothing launched, if it is not the manifest's.

**Revoking.** A run that is refused, or that fails before its bridge started,
revokes its scope (`ObservedFrameClient.withdraw`), so a grant can never
start anything later. The run id stays spent.

**The duration is bound to what runs.** The scope's seconds are not only a
declared number:

- A real-output client carries its own bound, `max_output_seconds`, which the
  output site requires to be present and no longer than the scope's seconds.
  The client enforces it: that long after `start()` is called its writer
  drops what waits, writes the hide and the stop packet and accepts nothing
  more, whatever its caller does. A real-output client with no bound is
  refused.
- The camera site requires the stage's own `seconds` (a stage with none is
  refused), the helper's `max_seconds`, and the helper's `max_frames` at its
  frame rate, all to lie within the scope's seconds.

**The ledger.** It lives in the checkout's ignored `artifacts/` directory,
so it does not dirty the tree and no environment variable moves it. This is
where the control is plainly procedural: a fresh clone has an empty ledger,
and removing the ledger directory makes a spent record usable again until
its deadline.

**The two call sites.** `fixed_hud_output_permitted` (above) is the output
site. Its preconditions, checked before anything is consumed
(`output_preconditions`): an `ObservedFrameClient` in real output, whose mode
is fixed at construction; a `RunScope` of that exact type; a bound of its
own within the scope's seconds; and the checkout's own
`artifacts/overlay-bridge/sightcircuit-overlay-bridge`, the file the manifest
hashes (`scope.pinned_binary`; a copy elsewhere is refused, a link to it is
it, and `~` expands as it does for the helper's path). It then asks every
callable in the client's `prerequisites`, and only then the scope.

`camera_display_input_permitted` in `sightcircuit/hud/camera_stage.py` is the
one check for camera input feeding the display path: `CameraHudStage.run`
hands its answer to the `LIVE_CAMERA_INPUT` gate's `require` whenever its
client is in real output, after the output check and before the helper or the
bridge is launched. Its preconditions
(`camera_display_input_preconditions`): a `CameraHelperSource` on the left
camera whose helper is the checkout's own
`artifacts/camera-helper/sightcircuit-camera-helper`, a scope asked for
`arcturus_camera_left`, and the bounds above. The stage registers those
preconditions as the client's prerequisite, so the output site checks them
before it consumes the record: a wrong helper path, an unbounded stage or the
synthetic step's record on a camera stage is refused with the record unspent
(by the output gate, since that is the site that would have consumed it). A
stage on the validation bridge displays nothing and asks neither site; that
run stays the bounded recognition without display. Both sites take only a
`RunScope` of that exact type and only its literal `True`. `run_pipeline`,
the mirror's HUD mode and `require_synthetic` are unchanged and never consult
a record.

Before any of that, `CameraHudStage.run` pays the path's first-use costs
(`prime`, since 2026-12-03): a blank frame of the camera export's format
(1280 by 960, `sightcircuit/camera/first_use.py`, shared with `camera_recognize`) goes through the
conversion or the region's preparation, then the selection and the drawing.
It is not every call a camera frame makes: the strip's packing (`cvtColor`)
is left out, as it uses nothing those calls have not loaded. Nothing is shown,
saved, sent or counted, no helper, bridge or watcher is running yet, and
neither the stage's own conversion nor its detector sees that frame; the time
it took is `timings.prime_ms`, a declared timing of one sample (none when the run ended in it). A prime that fails ends the run `error`,
`camera_path_prime_failed`, before the record is checked, with nothing
launched and the record not spent. The place is chosen for the record: a
failed payment spends none. The consequence (coordinator's decision of
2026-12-04): where the payment cannot run at all, a run that a later check
would refuse (the output site's preconditions, the record, the camera-input
gate, the helper's or the watcher's digest, the contract digest) ends
`camera_path_prime_failed` instead. No device or CI route reaches that: a real
detector imports OpenCV when it is built, so without OpenCV the run ends
`detector_unavailable` before the stage, and the stage's tests skip.
`camera_recognize` pays the same first use at another place: once every
check that launches nothing has passed (the helper's path, limits, cameras,
core files and pinned digest, and the watcher's own checks) and the helper's
describe has stated this checkout's contract digest, and before the watcher
or the export is launched; a run one of those checks refuses is refused by it
as before, with the first use not paid
([the recognition report](../guides/camera-recognize.md#the-report)).

Why: NumPy and OpenCV are imported inside the functions a camera frame
calls, and the validation's scripted detectors import nothing, so its first
pass met them in its first frame. On a freshly restarted host that frame took
6.9 s, and the run ended `consumer_stalled`. That loading their libraries held
the interpreter lock, so that nothing read the helper's stream or the
watcher's heartbeats, is inferred for that run (its report has no stacks); it
is shown with the lock held for a set time at OpenCV's first use: three
seconds or more end the run on the watch's heartbeat (`presence_watch_lost`),
on the helper's two-second rule (`consumer_stalled`), or with the helper's end
packet lost as well (`helper_exit_code`), which of the three depending on the
timing. In the validation, `prime` took about 75 ms on a warm host.

On a device route the cold import was already paid before anything was
launched, before this change too: both real detectors import OpenCV and NumPy
when they are built, and `run_camera` and `camera_recognize` build the
detector before the stage or the watch. There `prime` is the remaining first
use of the conversion or region and of the drawing: under 10 ms on an idle
container after the default detector was built (in ten fresh processes,
0.7 to 8.3 ms for the conversion or region and 0.1 to 1.8 ms for the drawing;
the review measured 3 to 11 ms; not measured on a Frame). In step `LIVE` every
letter of [the app's look](../reference/box-panel.md#the-apps-look) is drawn there too: 24
to 78 ms more in 22 fresh processes on a busy container. The wait between the operator's confirmation
and the camera's start grows by that time. The detector's first inference is
not primed: both runtimes release the interpreter lock during it (a thread
ticking every 5 ms waited at most 5 ms during OpenCV DNN's first 83 ms and
9 ms during ONNX Runtime's first 181 ms), so it delays the first result and
stops nothing. The helper's first conversion is native and stays in the
helper, bounded by its own watchdog.

`RunScope.report()` gives identifiers and format metadata only, for a
command's report: the requested and the recorded step and source, the run
id, the revision, the manifest digest, the deadline, the bound, the approval
reference, whether it was granted, revoked and consumed, and the refusal;
and, since the record's schema version 2, `requested_layout` (stated from
the start) with what the accepted record binds: `hud_config_id`,
`hud_config_sha256`, the region as `{x0, y0, x1, y1}`, the rotation, the
alignment's five numbers (a copy) and `presence_watch`.

**A stored report from before this change.** Reports that carry every gate
claim (`gates.claims()`) gained `production_camera_input_enabled`. The
mirror route's validators require each claim to be present and `False`, so
an observer or marker report stored before work-order item L10 no longer
validates (`hud/observation.py`, reached from `hud/candidate.py`). That is
left failing closed: an absent claim is not read as false. The mirror route
is parked, and a new observation would be a new report.

`tests/test_scope_record.py` builds a temporary checkout with a manifest per
case and refuses each of: no record, an expired one, a run that would pass
the deadline, a record from the future, a deadline too far ahead, a wrong
revision, a wrong manifest digest, a manifest without the camera group, a
rebuilt helper or bridge, a changed model, a dirty tree, a reused run id
(also in a race), an unwritable ledger, the mirror and every other source,
both cameras, another geometry, another runner, another step, a duration
over the bound, a stage or a helper bounded beyond the scope's seconds, a
client with no bound, a record for another step's source, a malformed record
and one with a repeated key, a start after the deadline or with a rewritten
bridge, a revoked scope, a truthy answer that is not `True` at both sites, a
valid record named only by environment variables, and the synthetic-path
bypass. It also runs a real-output client against the fake OpenVR runtime
with a caller that never stops, and sees the client end output at its bound.
The records that verify there are test fixture records.

## The report

`report()` returns kind `camera_hud_stage`, schema version 1. Three blocks
and three keys of `config` (`max_boxes`, `alignment`, `update_bytes`) were added with the box layout (items B5 and L17),
`config.box_look` with item L35, `config.pictures_per_second` and
`frames.between` with item L36, and `config.glide`, `config.box_sure`,
`boxes.boxes_sent_sure` and `boxes.colour_changes` with item L40; no key was removed but `config.box_fade`,
which only reports of #209 to #211 have. With gliding boxes
`boxes`, `steps_ms`, `frames`, `processing_ms` and the two display ages count
what [the table above](#gliding-boxes-step-live) says.

| Block | Holds |
| --- | --- |
| top level | `status`, `reason`, `error_type`, the three gate claims (all false), `validation_only`, `bridge_mode`, `images_saved`, `pixels_in_report` and `physical_display_observed` (all false), `fields_withheld` |
| `config` | the layout's id and digest, the tile size and `update_bytes` (its RGBA bytes: 163,840 or 1,048,576), `rows` (the strip) or `max_boxes` and `box_look` (the panel: `plain`, or `neon` in step `LIVE`), the threshold, `directions` and `orientation` (null on the panel), `alignment` (the five numbers; null on the strip), the bounds, the maximum display age, the keepalive interval and `pictures_per_second` (the most drawn while boxes glide, 0 when each result is drawn once; null on the strip), `glide` (how many times as long as built the boxes take to settle, 1 unless `--glide` says otherwise; null where they do not glide), and `box_sure` (`unsure_under` and `sure_from`; null where every box has one colour) |
| `view` | the region as `{x0, y0, x1, y1}` (a report holds no list of fractions), the rotation, `whole_frame`, `prepared` (whether frames went through `region.prepare`), the box space's name and size, where the region lay in the first frame (`crop_native_xyxy`, `resized_px`), `geometry_constant`, and `invalid_detections`: detections dropped before mapping because their box was not a valid box in the detector's input |
| `boxes` | the panel only (null on the strip): [`boxes_report`](../reference/box-panel.md#the-report-block) of every counted result, the metadata from the first and the counts summed (`detections`, `boxes_selected`, `boxes_dropped`, `dropped` per reason), with `results_counted`. `boxes_selected` is that block's `boxes_shown` under the name of what it counts here: boxes selected and drawn, whether or not the result was then sent (a result too old or after the end is drawn and not sent). `results_sent` and `boxes_sent` count the results the client accepted and the boxes in them, `boxes_sent_sure` how many of those boxes were sure, and `colour_changes` how often a box that was up went from sure to unsure or back (both null where every box has one colour). No label, score, box or pixel |
| `steps_ms` | this side's own work per result: `map`, `select`, `draw` for every result drawn, `pack` for every result packed and `queue` for every result the client accepted (a submit it refused is not timed), each with count, p50, p95 and max on this host's `perf_counter` |
| `identities` | the identity rule (`camera_frame_sequence`, or `camera_frame_sequence_x64_plus_picture` with gliding boxes), the first and last frame identity written, the last result index and the source id |
| `results` | results seen, with rows, without rows, too old, and after the end (on the panel "rows" reads "boxes": the keys are the strip's and are kept) |
| `frames` | `submitted` (handed to the client), `between` (of those, how many were drawn between two results: [gliding boxes](#gliding-boxes-step-live)), `sent` (written to the pipe), `not_sent` (replaced, withdrawn by a take-down or past its deadline before the write), `written_past_deadline` (the write returned at or after the frame's deadline by this side's clock: the writer looks at the deadline before it writes, and the bridge then judges the frame on arrival by its own clock, refusing it if the deadline has passed); the bridge's answers per frame: `acknowledged_presented`, `acknowledged_refused`, `refused_reasons`, `unacknowledged`; and the bridge's final counts: `bridge_received`, `bridge_accepted`, `retransmitted`, `refused` (stale or expired on arrival), `expired`, `expired_in_upload` |
| `deadlines` | the cap, the longest deadline after its observation, `within_cap` |
| `end` | `run_start_ns` (the bridge was ready), `ended_ns` (the watcher saw `stop`), `hide_written_ns` and `bridge_hide_returned_ns` for the final hide with each one's milliseconds after the end (the first is read once the write has returned: on a busy host the bridge can have hidden the tile a little before it), `tile_already_down`, `bridge_ended_first` |
| `timings` | below |
| `frame_expired` | the count, the first 32 events with the bridge's fields plus `noticed_after_deadline_ms` and, in real output, `hide_returned_after_deadline_ms`, and both maxima (`max_noticed_after_deadline_ms`, `max_hide_returned_after_deadline_ms`) taken over every `frame_expired` line of the run, however many (kept as running values since work-order item L32; before, over the first 1,024 lines only, which a 30-minute run can exceed) |
| `labels` | the run's start and end, `spells_dropped`, and per label: `display_seconds`, `longest_gap_seconds`, `spells` and `intervals` (`start_ms`, `end_ms` from the run's start) |
| `pipeline` | frame counts, stale skips, the stage timings and the sink cleanup flags |
| `source` | the source's report: status, counts, the helper's digest, the supervision block, the `ready` and `end` records as the source carries them, and `exposure_minus_acquire_ms` as a timing |
| `bridge` | the client's counts, the line counts, the first-frame line, the bridge's final report and `cleanup_confirmed` |
| `cleanup` | `source_ok`, `bridge_ok`, `sinks_ok`, `ok` |

`bridge_accepted` is the bridge's `frames_received`: frames it judged
presentable on arrival, counted before the upload. A frame that then expired
in the upload is in it, so it is not a count of frames presented;
`acknowledged_presented` is.

### Timings and their timebases

Each timing has `count`, `samples`, nearest-rank `p50` and `p95`, `max`, and
declares its `unit` (`ms`), `timebase`, `from` and `to`.

| Timing | From | To | Timebase |
| --- | --- | --- | --- |
| `input_age_ms` | the camera frame's `observed_ns` | processing started | `host_clock_monotonic` |
| `inference_ms` | the detector's own reported duration | | `detector_reported_duration` |
| `processing_ms` | processing started | tile drawn; with gliding boxes, boxes selected | `host_monotonic_duration` |
| `result_age_ms` | `observed_ns` | the result at the pipeline's output boundary | `host_clock_monotonic` |
| `output_age_ms` | `observed_ns` | the frame's packet fully written to the bridge's pipe | `host_clock_monotonic` |
| `capture_to_display_age_ms` | `observed_ns` | the bridge's `frame_presented` line: its upload and show-or-hide calls returned | `host_clock_monotonic` |

`host_clock_monotonic` is `time.monotonic_ns()`, the clock of
`Frame.observed_ns` and of every time the bridge reports.

`capture_to_display_age_ms` covers every frame the bridge acknowledged as
presented and none it refused (with gliding boxes, each result's first picture
only); `frames_without_acknowledgement` counts
written frames with no `frame_presented` line. It ends at the return of the
runtime's calls, not at the headset's display (`ends_at_headset_display`
false), and a frame presented while the tile was taken down is in it. A pipe
write can block behind a slow upload, so `output_age_ms` is not always the
smaller of the two.

### What was on display

The ledger books only what the bridge said. A spell starts at a
`frame_presented` line with `visible` true, or at the `show_returned` line
that brings a hidden tile up; it ends at the next `frame_presented`, a
`hide_returned` line, or a `frame_expired` line (at the time its hide
returned, in real output, which can be after the deadline). A `frame_expired`
line with outcome `replaced` has no hide: the tile's deadline passed inside
the next frame's upload, which the bridge cannot interrupt, and that frame's
pixels replaced it when the upload returned, the line's own time. The spell
ends there, and if the next line presents that frame, its spell starts at
that same time, so a label on both tiles stays one spell (before 2026-12-03
the next spell started at the `frame_presented` line, a fraction of a
millisecond later, splitting one spell in two). A frame the
bridge refused or never answered for is booked nowhere, however early its
packet was written. A tile still booked when the run closes ends at its
deadline. These are times the bridge's calls returned on the host clock, not
what a headset displayed.

`longest_gap_seconds` counts the time from the run's start to a label's first
spell and from its last to the run's end, as well as the time between spells.
At most 256 intervals are kept over all labels; `spells_dropped` counts the
rest. The cap is on the stored intervals only (since work-order item L32):
a row's `display_seconds`, `spells` and `longest_gap_seconds` are added up
from every interval booked, kept or not, so they stay exact for a run of
any length, and a label whose intervals were all dropped still has its row,
with an empty `intervals` list. A row whose `spells` is larger than the
number of its `intervals` had the difference dropped. Before L32 the three
figures were computed from the kept intervals and undercounted once the cap
was reached, which a 100-second run seldom did and a 30-minute run does
within minutes.

`named_in_window(report, label, window_seconds=, fraction=, max_gap_seconds=)`
evaluates "named at least X of a contiguous W-second window with no gap over
G" from a report's intervals: it returns `found`, the window's start, the
named fraction and the longest gap inside it, counting the stretch before the
first spell in the window and after the last. It refuses a report that
dropped intervals. `window_verdict` is the same rule on plain intervals.
Device step L-D5's "at least 90% of a contiguous 60 s window, no gap over
2 s" is `window_seconds=60, fraction=0.9, max_gap_seconds=2`.

On the fake runtime, with a steady label at 5 frames a second for 5 s: with
every upload stalled 1,100 ms the overlay was never visible and the ledger
books nothing (every frame answered `expired_before_show`); with 600 ms
stalls the ledger's total and each interval agree with the fake's visible
spans within 0.1 s and 5 ms.

### What the report cannot hold

`check_report` is the schema, and `report()` runs it on every report. It
enforces:

- the top-level fields are exactly those of `REPORT_BLOCKS`, and each block
  holds only the keys listed for it;
- below that: null, booleans, integers that fit 64 bits, finite floats;
  strings shaped like an identifier (letters, digits and `_.:-`, at most 72
  characters, no white space and no path separator apart from a trailing
  `/<digits>` version), or a sanitised row label under the key `label`;
  objects of at most 48 identifier keys; lists of at most 8 integers,
  booleans, identifiers or nulls (never floats) or of at most 256 objects;
  at most eight levels;
- the whole report, JSON-encoded, is at most 65,536 bytes (40,960 until
  work-order item L32). The cap is sized from the report's parts as measured
  on real runs with the bridge: about 13.2 kB of counts and metadata (the
  bridge's native report, the source's export block, the pipeline and boxes
  blocks among them), 32 expiry events of up to 700 bytes, 256 intervals of
  up to 52 bytes, and a row for every name shown, up to 135 bytes each (80
  names, a detector's whole class list): about 60 kB together. Nothing else
  in the report grows with the run's length. With twenty names a full
  report of a real 30-minute run was measured at about 49 kB in review; the
  cloud check's report with a real run's blocks is 47.5 kB, and its report
  with the scripted bridge alone, which lacks those blocks, 42.7 kB
  (`tests/test_camera_hud_long_run.py`). A report that would still pass the
  cap gives up stored intervals, as few as make it fit: the latest first,
  every other label's before any of the target's, each counted in
  `spells_dropped` or `target_spells_dropped`. It is still the run's own
  report, with every name's row and exact totals; before item L32 a report
  over the cap was replaced by an error.

So bytes, buffers, arrays, tuples, prose, paths and wide integers are refused
wherever they sit, and no arrangement of fields can carry a tile (163,840
bytes), a panel update (1,048,576 bytes) or a camera frame: the total is
two fifths of a tile and a sixteenth of a panel update.

It does not, and cannot, check that a number or an identifier-shaped string
means what its key says. A few kilobytes of data spelled as numbers inside
the embedded source or bridge report would pass the check. What keeps that
out is that the stage writes a fixed set of fields and that the embedded
reports are filtered, not this function.

The embedded source and bridge reports go through `report_value` first: keys
that hold prose, paths or argument vectors (`error`, `detail`, `path`,
`arguments`, `definition`, `scope`) are left out by name, and any other value
the schema would refuse becomes null and is counted in `fields_withheld`. An
exception's message is therefore never in the report; `status`, `reason` and
`error_type` are. The placement numbers in the bridge's `fixed_hud` block are
the HUD contract's constants.

## The command (L9)

`sightcircuit/commands/camera_hud.py` is the fifteenth command; the
[camera HUD guide](camera-hud-guide-2026-12-24.md) owns the operator procedure. It
is the only code that builds a `RunScope`, and it has eight modes.

**`--validate`** runs `run_camera` on the helper's fake backend with a
scripted detector and the validation bridge, once for the strip from the
whole frame and once for the box panel through a region turned a quarter
(`camera_panel` in its report), a third time with a watch that ends the run
(`presence_end`), then the synthetic rows, the synthetic boxes, the
alignment targets and the canary's picture on the validation bridge with one
stop each (`synthetic_rows`, `synthetic_boxes`, `synthetic_targets`,
`synthetic_picture`; the targets' part also needs every planned segment sent
and presented, in the cycle's order, else `synthetic_targets_failed`; the
picture's part needs the default seed picture, every update presented and a
positive span from the first presented to the last, else
`synthetic_picture_failed`, and the seed images fetched). The report's
schema version is 11 since the panel's `frames_between` (item L39; 10 since the LIVE window's part, item L32, 9 since each camera part's `prime_ms`, 8 since the end pass and each camera part's own counts, 7 since part 2's paired flows, 6 since
the window's flows, 5 since the picture's part, 4 since the targets', 3 since the watch's and the boxes' parts, 2
since the panel's). The presence watcher needs a running
SteamVR, which a validation has not, so the camera passes hold their watch
on a stand-in (`sightcircuit/camera/presence_standin.py`): the watcher's
protocol spoken by a process that asks nothing of anyone, with one scripted
standby signal for the pass the watch ends. That signal is asked for by the run
itself, when the detector is given the frame after the first it answered,
so the part does not depend on how fast the host starts the helper. The watch's own SIGTERM, at a run's end,
the stand-in takes from the stop relay as a worker does
([why](../reference/development-checks.md#the-validation-stand-ins-stop-handler-2026-12-25)). The strip's and the
panel's passes end on their own progress too: each ends once the stage has processed six of the stand-in's
frames (`completed`, `max_frames`) and the helper is asked to stop, the helper's own bound (100 frames, 20 s)
being only the backstop. Until 2026-12-03 the helper's six frames in 3 s were the end, and a first frame of about
two seconds left the pass with nothing sent (`camera_path_failed`): seen as one-off failures of a first run in
three cloud sessions; what stalled those first frames is not shown. Because those two passes no longer end as a
device run ends, one more strip pass does (`camera_end`): its helper is bounded at six frames (20 s only the
backstop, so a slow start cannot make it a deadline end), and the part is judged on that end, not on frames
shown: `completed` with `max_frames`, the helper's end packet `max_frames`, exit 0 with no signal, the export
`exported` with exactly six frames, its supervision saying the termination was neither requested nor forced,
the cleanup good and the watch armed, else `camera_end_failed`. The frames it sent are reported, not required:
on a slow start it may send none and still pass, by design, as it is judged on how it ended. Each camera part (`camera`, `camera_panel`, `camera_end`) also carries its
pass's `frames_processed`, `stale_inputs_skipped`, `stale_results_skipped`, `processing_ms_max` and `prime_ms`
(the `max` of the stage's `timings.prime_ms`), so a failed part says how far its pass got and where its time went. A pass that hangs now takes longer to be ended: the helper's launch deadline
follows its 20 s bound (30 s, against 13 s at the old 3 s bound) and the watcher stand-in's bound likewise (40 s
against 23 s), about 40 s per hung pass against 21 s before (measured in review). A device run still ends on the
helper's bound, and only the validation may name that frame count. No device mode can launch the stand-in, because a
device run launches only the watcher at the manifest's path with the
manifest's digest. Each camera pass must report its watch armed
(`presence_armed`); the pass the watch ends must end `presence_ended` with reason
`standby`, by the watch (`ended_run`), with everything cleaned up, else the
validation fails with `presence_path_failed`. The hide's times from the
signal are reported there and are not a pass criterion on a loaded runner. The
panel's pass is judged on its `boxes` block as well: the block must be
there, with a positive `results_sent` equal to the frames handed to the
client (`frames.submitted`; the run's last may be withdrawn unwritten, so
not the frames written) less those drawn between two results
(`frames_between`: its box stands still, but comes on), one box for each
(`boxes_sent`) and one selected for each counted result; otherwise
the validation fails with `camera_panel_path_failed`. Before asking the helper to export anything
it reads the helper's `--describe` record (no connect, no camera) and refuses
unless it says `backend: fake` with no SDK release. It needs no record and no
terminal.

**`--synthetic-rows`** runs `SyntheticRows`
(`sightcircuit/hud/synthetic_rows.py`), the driver of step L-D3. It sends one
observed frame five times a second, a tile whose single names-only row is
`count NNNN`, with `observed_ns` the time the tile was drawn and a deadline
one second later. `schedule(seconds, stops, stop_seconds)` splits the run
into `stops + 1` segments of updates with a stop between each (2 to 10 s
each, at most 8 stops, at most 120 s in all, at least one second of updates
per segment). In a stop no frame and no hide request is sent, so the bridge
takes the tile down at the last frame's deadline by itself; the client's
keepalive does write one show request per stop, which the bridge, with
nothing presented, answers `no_image`. The report
(`camera_hud_synthetic_rows`) pairs each stop with the bridge's
`frame_expired` line for the frame that was up. The bound is two named
parameters of the driver, with acceptance row G9 as their source, both
measured from the frame's deadline: `hide_called_within_ms` (one bridge
poll, 20 ms) and `hide_returned_allowance_ms` (250 ms, the owner's accepted
value of 2026-11-16, as row G9 states). Each stop reports both measured values and
the verdict of each (`hide_called_within_poll`,
`hide_returned_within_allowance`), the same times from the observation, and
`within_bound_as_written` for the row's first wording (1,000 ms plus one poll
from the observation), kept for comparison. On
the validation bridge there are no hide times; the time the bridge noticed
the expiry stands in for the hide's call and the second verdict is null. The camera is never opened and
`camera_derived` is false by construction: the row's text is built from the
counter alone.

**`--synthetic-boxes`** runs `SyntheticBoxes`
(`sightcircuit/hud/synthetic_boxes.py`): the rows' driver with another
picture on the box panel, and nothing else changed. The schedule, the
deadlines (each update observed when drawn, due one second later), the
expiry observed in each stop, the report's blocks and the end are the
rows'. It ends by itself at its bound and on a stop signal exactly as
`--synthetic-rows` does, and in both cases the client's close takes the
panel down. Every update draws
[`orientation_scene`](../reference/box-panel.md#row-direction-and-alpha): four corner boxes that differ in size
and a centre box, each named by where it is; after the first stop the
centre box's name is the update's counter (`count NNNN`), so a picture that
has stopped updating can be told from one that has not. Its report kind is
`camera_hud_synthetic_boxes` and `config.row` is
`orientation_scene_then_counter`. It runs under an L-D3 record that names
the panel; a record for the strip never runs it, nor the reverse
(`scope_layout_mismatch`, the record unspent). It opens no camera, loads no
detector and holds no presence watch: nothing it shows came from a camera.
Its informed start shows `SYNTHETIC_BOXES_NOTICE`.

**`--synthetic-targets`** (work-order item B4) runs the same driver with
`SyntheticTargets` (`sightcircuit/hud/synthetic_targets.py`): one plain
target box at a time on the panel, `centre`, `left`, `right`, `up`, `down`,
each for `--dwell-seconds` (4 by default, 3 to 10), only whole segments,
at least one whole cycle, and a stop of `--stop-seconds` after each whole
cycle that more segments follow; it takes no `--stops`, and a plan with no
stop is refused before the record is read (`synthetic_targets_need_a_stop`). Deadlines, expiry,
the end and the report are the boxes'; the report kind is
`camera_hud_synthetic_targets`, `config.row` is `alignment_targets`, and one
block is added, `segments`: per segment that was sent the target, its
`box_fraction` (`x0`, `y0`, `x1`, `y1` of the panel), the updates planned
and sent, how many the bridge presented, and the host monotonic nanoseconds
of the first and last (`first_presented_ns`, `last_presented_ns`: the
bridge's `presented_ns`, on the clock of `Frame.observed_ns`), at most 40
entries; `count` (segments sent), `planned`, and `anchor`, one monotonic
time with the wall-clock time read with it, timing metadata only.
It runs under a B4 record that names the panel: the scope is asked for step
B4, so an L-D3 record never runs it and a B4 record never runs
`--synthetic-rows` or `--synthetic-boxes`, which ask for L-D3
(`scope_step_mismatch`, the record unspent). Each driver also states its own
step (`SyntheticRows.STEP`, L-D3; `SyntheticTargets.STEP`, B4) and refuses
a scope that asks for another before anything is read, permitted or
launched (`synthetic_scope_not_for_this_step`), whoever builds it. It opens no camera, loads no
detector and holds no presence watch. Its informed start shows
`SYNTHETIC_TARGETS_NOTICE`.

**`--synthetic-picture`** (work-order item L21, owner decision of
2026-11-28) is step L-D2's canary: the same driver with `SyntheticPicture`
(`sightcircuit/hud/synthetic_picture.py`), whose every update is the public
seed picture letterboxed into the panel by `still_panel.seed_tile` (the
picture opaque, the bars transparent), a megabyte at 5 Hz, each observed
when it is sent and due one second later, so the bridge's own expiry takes
the picture down about a second after updates stop, however they stop. The
picture is always `darknet-horses` of `evaluation/seed.json` (the L-D2
record does not name a picture, so the mode takes no `--image-id`), verified
by its SHA-256 before it is decoded when the driver is made and, on the
command line, before anything is asked; a picture that changes between the
two ends the run by name with a report, nothing launched and the record
unspent. There is no path, source or device argument. `--stops` (default 0) and
`--stop-seconds` add scheduled pauses, as in the rows; none are required.
`--seconds` is at most 170: the L-D2 record's 180 less the command's 10 for
the bridge's start. The report kind is `camera_hud_synthetic_picture`,
`config.row` is `public_seed_picture`, and one block is added, `picture`:
the seed id and its SHA-256 (not the manifest's labels, whose entries may
nest alternatives a report cannot hold), `fit`, `picture_px` (the
picture's size in the panel), `tile_sha256`, the layout id and digest, the
number of updates the bridge presented and the host monotonic nanoseconds of
the first and the last (`first_presented_ns`, `last_presented_ns`) with an
`anchor` like the targets'; the `updates` block counts those acknowledged
and replaced. It runs under an L-D2 record that names the panel: the scope
is asked for step L-D2, so no other step's record runs it and an L-D2
record runs no other mode (`scope_step_mismatch`), and `SyntheticPicture.STEP`
is L-D2 (`synthetic_scope_not_for_this_step` for a scope asking another),
the record unspent either way. It opens no camera, loads no detector and
holds no presence watch. Its informed start shows `SYNTHETIC_PICTURE_NOTICE`,
and its bounds line names the picture and the scheduled pauses. Before the
notice the command builds the driver unstarted, which verifies the image and
builds the report once through its checks, so nothing a finished run's
report would refuse is displayed first. A run that ends because the
client's own output bound is over says `output_bound_reached`; one whose
bridge failed says the bridge's identifier or `overlay_bridge_failed`, or
`overlay_bridge_ended`. The pacing is the rows' and is not changed here:
each update is due one period after the last, so after a stall (a frozen
driver, a slow host) the driver sends the overdue updates back to back
until it has caught up or notices the bridge is gone; the writer replaces
any it had not taken (`updates.replaced`), and the picture was down by the
bridge's own expiry during the stall.
`--validate` runs it for 5 s with one stop as its `synthetic_picture` part,
which needs the fetched seed images. The still panel's own real output is
retired (`still_panel_real_output_retired_use_camera_hud_synthetic_picture`).

Every display notice ends its account of what is saved with the owner's
sentence of 2026-11-28, as reworded on 2026-11-30 ("Yes, add process id"):
"The approval record is marked as used (run id, step, time and process id;
no camera data)." The scope's ledger entry
(`artifacts/scope-ledger/<run id>.json`, written when the record verifies)
holds `run_id`, `step`, `consumed_utc` and `process_id`.

**`--window`** (work-order item L20) is not a mode but a front end
of six flows: `--synthetic-boxes`, `--synthetic-picture` and
`--synthetic-targets` (the last two with their camera run, part 2, below),
and `--camera --step L-D4`, `L-D5` or `LIVE` on the box panel (`display_guide.flow_for`; any other is refused by name,
`window_flow_unsupported`, before anything is asked). `main` checks the
arguments with `prepare`, the function the terminal path uses, then opens
the window (`sightcircuit/hud/display_window.py`, PySide6) instead of
asking for the typed yes. The window shows every notice the terminal would
print, each through `confirmation.window_notice`, which replaces only the
keyboard sentences (the Ctrl-C sentence by "Stop by pressing Stop ...", the
typed-yes sentence by "Pressing Start starts this one run ...", the export
notice's "Type yes to continue." by "Press Start to continue.") and refuses a
notice that no longer holds them once each. Pressing Start launches the
worker, `camera_hud --window-worker --window-worker-fd N`, which takes a token
on the inherited descriptor (`runtime/window_worker.py`, moved out of
`camera_guide` with the report and hold path checks), re-parses the same
command line less the window's own options (`worker_arguments`, with L-D5's
five places added as `--cue`s), runs `prepare` and then `execute`: the scope
built and verified, the record consumed, the driver run, exactly as after a
typed yes. Its only messages before the report are cue labels of the closed
vocabulary (`CueRelay` turns the mark session's `CUE label` lines into
them). Stop sets the worker's stop (`RecordedStop` and `relayed_stop` take
it beside the signals), and `window_ended` makes such a run `cancelled` with
reason `stop_button`, exit code 1; `command.confirmation` is
`operator_window`. The report gains a `window` block
(`display_guide.WINDOW_KEYS`) and is checked with it. `--hold-start PATH`
(checked as `camera_guide` checks it) and `--watch-seconds` (10 or 30) belong
to `--window`, which needs `--report` and takes no `--cue`, `--key-marks` or
`--mark-labels`. `--validate` runs the six flows offscreen
(`window_boxes`, `window_l_d4`, `window_l_d5`, `window_live`,
`window_canary`, `window_targets`; validation schema 11): each
window's worker runs on the validation bridge, the camera flows with the fake
helper and the presence stand-in, and a part passes when the run completed
from the window's Start with every answer and cue recorded and the watch
held.

**Part 2: a camera run beside the display.** `--synthetic-picture
--window` and `--synthetic-targets --window` take `--allow-camera-input`
and `--camera-report PATH` (and `--camera-seconds`, `--camera-region`,
`--camera-rotation`). The display half is part 1's worker on the terminal
path's own command line, the camera half's options and opt-in removed
(`worker_arguments`). The camera half is `CameraHalf` in
`commands/camera_hud.py`: `camera_guide`'s own worker (`camera_guide
--worker`), launched through `camera/guided_run.py` (the run side moved out
of `camera_guide`: `Config` and its `spec`, `run_limits`, `Worker`, the
deadlines, the unstarted and interrupted reports, so that no command imports
another), with the helper and watcher the manifest pins, held to the
manifest's own SHA-256 for each (read from `--manifest` before the window
opens, from bytes that must hash to the scope record's `manifest_sha256`;
not covered: a record and a manifest swapped together before the window and
both put back for Start, since the window trusts the record file it reads
then and the display worker tells it nothing of the record it consumed), handed through the worker to `camera_recognize.recognize`, which
refuses a file that differs at the launch. Before the window opens, with a record that would be granted, the
pinned helper is checked once as below ("The camera windows' helper check before the window"). At the launch,
the pinned helper's `--describe` runs after the
watcher's digest check and before the watcher's launch, and a helper of another contract digest is refused
(`contract_digest_mismatch`) before anything else is launched; the helper is rebuilt on the Frame first. Its report
is the recognition report (its frame, `new_report` and `write_report`, now
in `camera/recognition_report.py`) with `camera_guide`'s `guide` block,
written to `--camera-report`, whose name the report's Camera Data statement
gives. The display starts first; the camera half starts on the bridge's
first presented update; Stop ends both, the display first; either half
failing ends both; the pages after the run wait for both reports, and for a
camera half whose helper's end is not confirmed also for its bound. The
window's block (window schema 3) gains `paired`
(`display_guide.PAIRED_KEYS`): the camera script and class, the camera
report's SHA-256, size, status, reason and `cleanup_ok`, the camera start and
reader-ready times, which half ended the pair, and after a clean camera end
the canary's counts (from each frame's `labels`) or the solver's result in
numbers, with `camera_derived: true` and a `camera_data` name saying which
when it holds either. In a paired run the top-level `camera_opened` is true
when the camera half's helper was launched for the export
(`paired.camera_report.helper_launched`, from the camera report's
`capture.supervision.worker_pid`), or when the window cannot know (the
helper's ready was accepted, or the half was started and its end is
unconfirmed), and false when the half was refused or failed before that; the top-level `camera_derived` stays about
what the panel showed and is false by construction. The second notice page
is `confirmation.paired_window_notice`, derived from the approved notice
(approved by the owner on 2026-12-01: [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), the row "The paired page of the canary and the alignment targets by window").

Since the review of #133 the camera flows are timelines that carry their
rows (`display_guide.TIMELINES`: L-D4's three turns away and the removal,
L-D5's 60-second centre hold, four places, out of view for 5 s and back, and
the removal), every line a cue and a mark; answers belong to a place, start
unanswered and are offered only after the worker's one other message, a
content-free `display` event: for the synthetic boxes the bridge's first
presented frame (`on_first_presented`, `first_presented`), for a camera run
the first frame the stage took, whatever it held (`run_camera`'s
`on_first_frame`, `first_frame`), so the window never learns of a detection.
After an L-D4 or L-D5 run the window asks the row's wearer checks
(`display_guide.FLOW_QUESTIONS`), each about a part of the timeline only if
that part's cue was shown (otherwise recorded `not_asked`); once the
removal's cue was shown the watch waits for "Headset back on". The block's
`first_presented_ns` is when the display started: the boxes' first
presented frame, or a camera run's first frame taken, whatever it held.
An unresponsive worker gets SIGTERM, then SIGKILL to the worker alone,
never to its group, and is reaped (`RunWorker.kill`). The overlay bridge
shares the worker's group (it is launched without a session of its own) and
retires itself, paced, on the SIGTERM its parent's death sends it
(`PR_SET_PDEATHSIG`); the window waits up to 13 s (`overlay.BRIDGE_EXIT_SECONDS`, the
client's own wait for the bridge's paced retirement since #137) for the group to empty
before it asks about the panel. The camera helper has a process group of
its own and the presence watcher a session of its own; both end on their own
bounds. The panel question and the watch follow, and a report or cue that
arrives after that end is counted (`window.late_events`; the reader's own
end of stream is not) and changes no page. Closing the window on any page
after the run writes the report at once. The block's `start_up` holds a
camera run's `bridge_ready_ms` and `first_frame_ms` counted from the
bridge's launch (`basis: after_bridge_launch`), from the run's own report:
the stage's `bridge` block now records `launched_ns` (set just after the
output deadline, before the bridge starts) and `ready_ns` (its ready line
taken); it is null for the boxes. `--window --step L-D5` is refused
(`window_l_d5_waits_for_contract_100_s`) while the step's record allows less
than the 100 s its timeline is laid for (since item L25, camera export v3, it allows 100 s).

`--window --camera --step LIVE` on the box panel is the flow `camera_live`
(work-order item L32): the same pages before Start (the starting state, the
two notices in full, the bounds), then the run with Stop and nothing else:
it has no timeline, so the worker is given no cue, the window shows no place
and no question, and the pages after the run are the watch and the result.
The last notice page's three plan sentences name the run's own bound, from
the seconds the run was prepared with ("it ends by itself after 10
minutes"; `display_guide.plan`, `limit_words`). Its pages are the app's
([below](#the-apps-window)); a cue that reaches a window whose flow has no
timeline is ignored.
The run ends at Stop
(`cancelled`, `stop_button`, and exit code 1 as after Stop in every flow:
Stop is this step's planned end, and that code is not a failure), on a
presence end (`presence_ended`, exit 0) or on its bound (`completed`, exit
0); `--cue`, `--key-marks`, `--mark-labels` and
`--target-label` are refused with `--step LIVE`, by window and at the
terminal, so its report has no verdict (`target` is null) and no mark.

<a id="the-apps-window"></a>
**The app's window** (work-order item L33). `--window --camera --step LIVE`
opens `hud/app_window.py`: a view of the headset window, not a second one.
`display_window.create_window` takes `view=`, which returns a subclass of its
`Window` with its own widgets, places, style and words (`arrange`,
`new_button`, `style_sheet`, `show_running`, `show_stopping`, `tick_result`);
starting, stopping, the hold, the watch, the end and the report block stay in
`display_window`, in one copy for every flow, and the other five flows' pages
are what they were. The words are `hud/app_words.py`, which has no Qt in it:
`PROBLEMS` maps a cause's name, or its longest listed prefix, to what happened
and what to do, `cause_of` finds the name closest to the cause in the report
(the record's refusal, the camera source's reason, else the run's), and
`ending` makes the last page's sentences from the report alone. Whether boxes
may have been on it takes from the window block's `watch.state`, because a
report made in the place of a lost one knows of no launch. Nothing derived
from a camera frame reaches the window during a run: the names on the last
page come from the finished report.

The look is `hud/app_look.py` (work-order item L34): a neon instrument drawn
from shapes, with no font file and no picture. Headings and the clock are
tube letters of its own (`TUBES`: lines on a grid six high). The panel and
the buttons are dark glass with lit edges and the same two cut corners, the
dial is a ring of the same light, and Stop is solid red once it can be
pressed. The panel's light follows the page (`MOODS`: calm, heed, quiet), and
the page's words always say it too; red is Stop's alone. Texts have a
contrast of at least 7:1 on the brightest glass, the words of a button that
is not live yet 4.5:1 and its edge 3:1.

While the run is on (`PHASE_RUN`), the panel and the ground are bare
(`set_bare`, `paint_ground`), the dial stands in the middle over the page's
one line, and the strip holds warnings only, in large words
(`app_words.strip_items`, `warnings_only`). The strip's readings are the
app's own (below), during a run once every 15 seconds, for these warnings
alone and on a thread of their own (`headset.Reader`): one that hangs costs
the reading and never keeps Stop waiting.

Movement is driven by the window's own clock (`animate`): a page's parts
arrive within `ARRIVE_MS` (180 ms), a button that is not live yet fills in
proportion to its wait (and stays empty while it waits for the wearer or the
Frame manager instead of time), and the dial's ring follows the run's limit
and the watch's count. With nothing left to move, the animation's timer
stops; while the boxes are on, the page is painted once a second.

The strip and the panel keep their places from page to page, except that a
notice page's panel is taller. Every page's texts take the largest type, up
to the look's own sizes, at which all of them stand in the panel
(`fit_page`), whatever the font. A notice stands in two columns, cut after a
sentence (`app_words.halves`), unless one column would allow clearly larger
type (the two are kept while their type is at least 86 % of that). Stop is
the largest button and does not move from the run's first page to its last.
The buttons' places (`UPPER`, `LOWER`) are chosen so that a second press on
the same spot never undoes the first (Start stands lower than Stop will, so
that a second press on its middle meets nothing), and the question whether
the boxes are gone, which comes up where Stop was pressed, keeps its answers
dead until no press has come for two and a half times the usual guard.

The boxes' names are drawn as `labels.canonical` has them ("tv" for
`tvmonitor`), in `camera_stage.plain_names`, for the drawing only: the
selection, the display ledger and every report keep the detector's names, in
L-D4 and L-D5 as in LIVE. In LIVE alone the boxes are drawn in the window's look
([the app's look](../reference/box-panel.md#the-apps-look), item L35) and glide from one
result to the next ([how they move](../reference/box-panel.md#how-the-apps-boxes-move), item L36).

`--next-record PATH` (repeatable, at most nine, `MAX_NEXT_RECORDS`) belongs to
this window only. `AppRuns` in `commands/camera_hud.py` holds the records in
the order given and prepares each run from the same command line with only
the record's path changed (`with_record`), so that every record is checked
against what its run will show, by its own worker, after its own Start.
Nothing there writes or changes a record. `again` answers why no further run
can follow, by name: `no_further_approval`, a refusal of the headset's
readings (`runtime/headset.py`, `again_refusal`: `steamvr_restarted`,
`steamvr_not_read`, `headset_throttled`, `charger_off`), `report_place_taken`,
the refusal the next record would meet now (`RunScope.check`, which spends
nothing), or `next_run_not_prepared`. It is asked in whole before Start again
is offered and at its press, and for the readings alone every five seconds
between. The page adds its own: `report_not_saved`, `run_not_as_planned` and
`view_not_confirmed`. `ready` answers the same way for the run that is due,
on Home, on the page with Start and at its press: `steamvr_restarted` holds
every run's Start, the other readings a further run's.

Paths of records that are one file, more than nine, and a report name already
taken are usage errors before the window opens. The reports are `--report`'s
and beside it `-2`, `-3` and so on (`run_report_path`), each written and
printed when its run's last page opens; the exit code is the highest of them.

The readings are `runtime/headset.py`'s, from `/proc` and `/sys` and nothing
else: the process number and start time of `vrcompositor`, `vrserver` and
`XRService` (on the Frame that service's main thread is named
`XRServiceLoopTh`, which the app looks for too since item L36: until then it
found none, and `tracking_same` below was null in session 2,
[E119](../evidence/e119.md)), and the charger, the battery, the cooling
devices' state and the highest CPU temperature from the sensor sampler's own
table (`runtime/sensors.py`). They are taken every five seconds while a run's Home
or its page with Start is up, at the press of Start, every 15 seconds during
the run (for the strip's warnings alone, in no report), and when the run has
ended; `before` is the last one before the run. A page waits one second at
most for a reading and takes a later one for none. The report's window block
(window schema 4) has them as `headset`: `basis` (`proc_and_sys`),
`compositor_same`, `server_same` and `tracking_same` (null when not read),
and `before` and `after` with `charger_online`, `battery_pct`, `throttled`
and `cpu_temp_max`; no process number. It is null in the other flows'
reports. A tracking service that is not
the same process after a run is named in the last page's small print
(`tracking_restarted`); whether the view is normal is the wearer's to say.

**A desktop that goes away** (work-order item L42) counts as SIGHUP: when Qt
says that the connection to the display server its window is on has broken, the
window notes that signal itself, once. A run still going is stopped, nothing
is asked, and the report is written: with exit 129 if this is what ended the
run; a run that had ended already keeps its own code (1 where SteamVR had gone
first, as in E121). Before, such a window could
be neither seen nor closed and kept its report until a signal came
([E121](../evidence/e121.md)).

After a presence end the result page says "The run ended: the camera stopped
or the headset came off." (it said "when the headset came off, as planned"
until item L32, which was wrong for a run the helper ended because camera
frames stopped coming, `headset_removed`, and for any removal no cue asked
for). The watch then waits for "Headset back on"; its page says "The run
asked you to take the headset off" only when the timeline's `remove` cue was
shown, and otherwise "The camera stopped or the headset came off. If the
headset is off, put it back on." A signal on any page, the Result page included, writes the report and
leaves. A report directory that the group may write to is accepted for the
hold file (only others' write permission is refused). A run that got past Start always ends with a saved report
of its mode's schema holding the window block, the worker's own when it fits
(`command.confirmation` set to `operator_window`), else one of the window's
naming why (`window_worker_failed`, with the scope the run had built;
`window_worker_ended_without_report`; `window_worker_report_invalid`;
`window_worker_unresponsive` after Stop, SIGTERM and a second grace;
`window_worker_not_launched`). The window always saves its report. A signal
to the window (SIGQUIT and SIGTSTP included) writes the report as soon as the run's is in
and leaves without Close; a closed window or a signal is reported by its own
reason (`window_closed`, `signal`), with exit 128 plus the signal. That exit
holds for one signal. A second signal gives 143 only when it lands during the
take-down (Ctrl-Z twice, Ctrl-Z then Ctrl-C, Ctrl-Z then a hang-up): the window
then sends the display worker SIGTERM, which the worker takes as a stop and
ends by its own `cancelled` path, with the paced take-down, and the report is
the worker's own `cancelled` with exit 143; two that land before the take-down begins count
as one. A hang-up from a closed terminal can count as two (the shell sends
its jobs SIGHUP again), so it gives 129 or 143. Ctrl-Z on the
terminal that runs `--window` therefore ends the run as SIGTERM does (the panel
comes down, the report is written, exit 148) instead of suspending the window
while the display worker, in a session of its own, keeps the panel up (a
further Ctrl-Z after the report is written, while the command is leaving, can
still suspend the leaving process, since the window gives its handlers back
before it exits; nothing is shown or running by then, and `fg` lets it exit); the
camera half's worker (`camera_guide --worker`), which stays in the terminal's
process group so that a Ctrl-C or a hang-up to the group reaches it, takes
SIGHUP and SIGTSTP as the window's Stop: its handler only notes the signal, a
thread turns the note into the run's own stop request, and the run ends by
its own path with its own report and cleanup. Only a stop the signal caused
(the run's own `stopped` ending, before the helper's launch included) is then
marked `cancelled` with reason `signal` and 128 plus the signal; a failure or a
timeout keeps its status, reason, error and exit code, and a run that
completed stays completed, with the signal recorded beside it
(`signal_recorded`), as a failure wins over a signal everywhere else; a stop
the window asked for before the signal came stays `stopped`, with the signal
recorded beside it, and a signal taken before any stop was asked for is the
run's cancellation however soon the window's Stop follows it (the worker
decides it as the signal is taken). A signal that arrives while the worker is
still starting is held by the launch mask and taken only when its run
begins; if the window's Stop is in by then (the ordinary case for a Ctrl-Z
or a hang-up at the very start, since the window takes the same signal and
sends its Stop), the camera report is the window's stop with
`signal_recorded`. When that Stop is already in as the run begins, the run
launches nothing (no watcher, no `--describe`, no export: the worker checks
for a stop before the first launch) and ends `stopped_before_launch`; in
`camera_guide`'s own window, whose helper is not pinned by digest, the
helper's offline `--describe` runs first. The window's own report says
`signal` in each of these cases. The camera report carries the signal as its
reason (and `signal` field) when the run is the signal's cancellation, as
`signal_recorded` when the worker took it after a stop was already in, and not
at all when the camera worker had not yet been launched as the signal came,
since it never receives it: its report is then the window's stop (`stopped`,
`stopped_before_launch`). During the export the helper's supervision records
both itself, as before. The window
launches that worker with SIGHUP and SIGTSTP blocked (the mask survives exec),
so one that arrives before its handlers are in is held and delivered to them,
never acted on by default; the worker unblocks them when its run begins and
puts its launch mask back after it, and what it launches (the helper, the
watcher, a describe) starts with neither blocked nor ignored. A signal before
Start is `cancelled` with reason `signal` and exit 128 plus the signal, as at
the terminal's question, and the record is not spent. In the synthetic boxes'
window nothing has been launched by then. In a camera window (the canary, the
targets, L-D4, L-D5 and LIVE) whose record would be granted, the pinned helper's
`--describe` has already run once and ended before the window opened, and
the record has been read and checked, not spent (see below). An ending
between the camera helper's launch and its ready packet (Ctrl-Z, Ctrl-C, a
hang-up, SIGTERM or Stop) gives the camera report `cleanup_ok` false, with
`capture.supervision.worker_forced_termination` true, `worker_tree_reaped`
true and the stream refused `stream_ended_without_ready`:
the helper was ended by its supervision before it was ready, so its own clean
end was never stated, and its process tree was reaped. The display half comes
down paced as on any ending, and nothing is left running. When the run's cleanup is not confirmed,
the window asks whether the panel is gone and keeps the watch. The parser
takes no abbreviations (`allow_abbrev=False`), so the worker's command line
is the window's less its exact options.

What the worker's handshake establishes, and what it does not. The worker
reads nothing until a token arrives on an inherited pipe, written by its
parent with the parent's process id; it then accepts only lines carrying
that token. That keeps a worker started by hand, or by the wrong process,
from running by mistake. It is not an authentication: anyone who can run
`camera_hud --window-worker --window-worker-fd 3` from a shell with a pipe on
descriptor 3 carrying `{"token": <any 32 hex digits>, "window_pid": <the
shell's pid>}` gets a worker with no window, no notices and no Start. Such a
worker still needs a verifying one-run record, which it consumes before
anything is launched, exactly as the terminal path does, and its report then
says `confirmation: operator_window` although no window was shown. The
binding is procedural, like the scope record itself.

**`--solve-alignment DISPLAY_REPORT RECOGNITION_REPORT`** is offline and
launches nothing: `alignment_solver.solve` on a `--synthetic-targets` report
and the `camera_guide --script targets` report made beside it, with
`--rotation` (default 0) and an optional `--region`, and no other option but
`--accept-validation-reports` (tests and rehearsals only) and `--report`. Each file is read with `O_NOFOLLOW`, must be a regular file of at
most 1 MiB (display) or 16 MiB (recognition) and strict JSON (no NaN, no
duplicate key); a file that is not is refused by name
(`display_report_too_large`, `recognition_report_not_json`, ...). Its report
(`camera_hud_alignment_solution`) holds the join's constants, per target the
frames used, the median upright centre, the spread and the residual, the fit,
per axis the `checks` (the places' spacing and the middle targets' agreement, judged against `SPACING_BOUND`
and `MIDDLE_BOUND`, derived from the slack) and a `landing_estimate`, `for_scope_record` (false for a refusal
and for `rehearsal_solved`, the status of a solve of validation reports),
the footprint (upright, and as a raw region string with `inside_frame`), and
for the footprint clipped to the frame (`clipped`) and for `--region`
(`given`) the region string and the alignment string in the forms
`--region` and `--alignment` take, `inputs` (each file's SHA-256, size and
`validation_only`) and the two anchors' offset difference, with `status`
`solved` or `refused` and the `refusals` by name. Exit 0 when solved, 1 otherwise. The [guide](camera-hud-guide-2026-12-24.md#the-alignment-targets-step-b4-nothing-camera-derived-displayed)
has the constants and why.

**`--camera`** runs `run_camera`: `CameraHelperSource` on the left camera,
the chosen detector, `CameraHudStage` and an `ObservedFrameClient` in real
output carrying the run's `RunScope`. `--step` (L-D4, L-D5 or LIVE) is required
and must be the record's step; `--seconds` is at most the step's bound (40,
100 and 1800 s), a usage error otherwise, and the record's own `max_seconds`
bounds the run further. LIVE takes no `--cue`, `--key-marks`,
`--mark-labels` or `--target-label`. `--fps` is 5 unless given, and 8 in LIVE
(the owner's choice on the headset, [E119](../evidence/e119.md));
`--pictures-per-second` (0 to 60, 30 unless given), `--glide` (0.25 to 4, 1
unless given: how many times as long as built the boxes take to settle; only
with pictures between the results) and `--one-colour` are LIVE's on the box
panel alone. `--detector` is `yolox-nano` in LIVE unless given,
the owner's choice after session 3, and `mobilenet-ssd` in the other steps. `--directions` or `--names-only` and
`--orientation` are required and passed to the stage. `--layout` names the
fixed layout (the strip unless given); the box panel requires `--alignment`
(five numbers, no default) and refuses the strip's three options, and the
strip refuses `--alignment`. `--region` and `--rotation` are
`camera_recognize`'s, parsed by the same `parse_region`. All four are
checked by the parser, before the informed start and before any record is
read, and they are what the run's `RunScope` asks the record for, always
with the presence watch: the command has no option that names a watcher or
turns the watch off, and a device run launches the watcher the manifest
pins ([above](#the-presence-watch-on-the-displayed-path-items-b5-and-l17)).
A run the watch ends exits 0 like the helper's own presence end; a lost
watch and a watch that could not be armed exit 1. A panel run's informed start
shows `BOX_DISPLAY_NOTICE` in place of the strip's display notice. The client's own bound
on real output is the scope's seconds: the run's `--seconds`, which also
bound the stage and the helper; for the synthetic rows it is `--seconds`
plus a 10 s allowance for the bridge's start. The run is on the main
thread, the helper under the supervision primitive, and never routed through
`ReplayWorker` or the live runner.

**Signals.** In every device mode, from the typed `yes` until the report is
printed, SIGINT, SIGTERM, SIGHUP, SIGQUIT and SIGTSTP are recorded and never
raised (`guard.cancellation`). The run stops at the next 50 ms poll, its teardown
finishes, and the report is the run's own, `cancelled` with reason `signal`
and exit 128 plus the first signal, however many signals arrive and whenever
(during the record's verification, the bridge's start, the run or the
teardown). Ctrl-Z (SIGTSTP) therefore ends the run instead of suspending it,
and the bridge ignores it, so it is still there to take the tile down; a
closed terminal's SIGHUP reaches the command and the bridge, and both take it
like SIGTERM. SIGSTOP and SIGKILL cannot be caught: a stopped command leaves
the tile to the bridge's one-second expiry, and a stopped or killed bridge
leaves it to the runtime. The previous handlers are
restored afterwards and no thread or descriptor is left behind. A terminal's
Ctrl-C also reaches the bridge, which shares the foreground process group:
it retires its overlay and exits 0 by itself, and this side's next write
fails. A run that saw a signal and whose bridge reported a clean retirement
of its own is `cancelled` with `cleanup.bridge_ok` true
(`camera_stage.bridge_retired_itself`; `end.bridge_left_on_signal` or
`end.bridge_left_on_stop` says so) in two cases only: this side's write
failed because the bridge had gone, or the bridge ended without an error
while it was still starting (it never acknowledged its ready, or no frame
had been sent to it). A failure of the run's own driving (the detector, the
tile) always wins: the status is `error` with that failure's reason, and
the signal is still reported (`end.signal_recorded` in the stage's report,
`end.stop_requested` in the synthetic rows' report). Without a signal the same
bridge exit is still an error. That judgement is the stage's and the driver's; the client's
own `cleanup_confirmed` is unchanged. `cleanup.bridge_ok` says only that the
bridge's teardown is confirmed, never why the run ended: the client's
`cleanup_confirmed`, or a clean retirement of the bridge's own before this
side ever asked it to stop (`camera_stage.bridge_cleanup_ok`: the close
report's `stop_requested` false, the client's only error the pipe closing
under a write as the bridge went), so a bridge ended by SIGTERM from outside
that retired paced and reported its own cleanup is `bridge_ok` true in a run
that is still an error. A bridge asked to stop after a failure of the client's
own (its writer thread) stays `bridge_ok` false.

**Preconditions before the record.** The `--report` path (before the
question), the pinned helper and bridge, for a camera run the pinned
presence watcher (`presence_watcher_not_found` and the like), the helper's lock directory
(`XDG_RUNTIME_DIR`, by the helper's own rule), the detector and the target
label. The helper's supervision waits `ATTACH_SECONDS` (the bridge's ready
wait plus 5 s) for the pipeline to attach, because the pipeline starts the
bridge first; a bridge that takes six seconds no longer ends the run.

**The camera windows' helper check before the window.** In a window with a
camera half (the canary, the targets) or a camera run (L-D4, L-D5 and LIVE by
window), after every usage refusal and the detector check, the command asks
the scope the run will ask (the same step, source, seconds with the
allowance, layout, region, rotation, alignment and watch) whether its record
would be granted now (`RunScope.check`: every check `permit` makes before
the record is spent, the same code, then what the ledger would answer, found
by looking only: a spent run id is `scope_run_id_used`, and a ledger path
that is not a directory, or a ledger (or the directory it would be made in)
this process may not write to, is `scope_ledger_unavailable`. It writes,
creates and consumes nothing and is never a grant; `permit` verifies in full
again at Start, the ledger's write included). Only if it would
be is the pinned helper checked before the window opens (and, for a camera
run's window, the pinned watcher after it, below): its
file digest against the manifest's pin first, so that no other binary is
executed, then its `--describe` once, offline (no camera, no SteamVR call;
the same call the preparation makes by hand), against this checkout's
contract digest. Another digest is a usage error (`helper_digest_mismatch`,
`contract_digest_mismatch`), nothing shown and the record unspent. A signal
while the describe runs (SIGINT, SIGTERM, SIGQUIT, SIGHUP, SIGTSTP) ends the
describe's group and the command, `cancelled` with exit 128 plus the
signal, before the window. With a record that would not be granted, or
none, nothing is launched before the window and Start refuses by name, as
before this check existed. What only the write itself can show (a ledger
that refuses the entry: a full disk, a failing filesystem) is found at Start,
after the offline `--describe` of the pinned helper and, for a camera run's
window, of the pinned watcher. The terminal's `--camera` does not make this
check: its record is checked and spent first (#145), and a stale helper
there still spends it.

For a camera run's window (L-D4, L-D5, LIVE) the pinned presence watcher is
checked next, in the same way and with the same consequences
(`pinned_watcher_preflight`, since the review of work-order item L32): its
file digest against the manifest's pin (`presence_watcher_digest_mismatch`,
the file never executed), then its `--describe`, which makes no SteamVR or
SDK call, whose `seconds_range` must reach the watch the run will ask for,
the run's seconds and 20 (`presence_watcher_range_too_short`). A watcher
built before its range was raised takes 120 s at most, so a LIVE window for
more than 100 s is refused there with its record unspent; L-D4, L-D5 and a
LIVE run of up to 100 s pass with either watcher. The camera half of a
paired flow asks for 50 s at most and is left to its launch-time checks. At
the terminal an old watcher is found only when the watch is armed, after the
record's check: the run ends `presence_watch_not_armed` with nothing
launched and its record spent.

<a id="the-app-from-its-icon"></a>
**`--app`** (work-order item L45, on the owner's decision of 2026-12-27) is
the eighth mode and what the app's icon opens
([guide](camera-hud-guide-2026-12-24.md#the-app-from-its-icon)): a launch screen
(`hud/app_launch.py`, drawn by `hud/app_retro.py`) and behind it any number of
ordinary `--camera --step LIVE` runs on the box panel, one after the other.
Opening it writes no record and launches nothing. One app is open at a time in
a checkout, by the icon or by this command: it holds a lock on
`artifacts/camera-hud/app.lock` for as long as it is open.

```bash
.venv-replay/bin/python scripts/camera_hud.py --app \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --region 0.07,0.33,0.93,0.97 --rotation 90 \
  --alignment=1.093121,0.874402,0.012310,-0.031077,0
```

| Option | What it is |
| --- | --- |
| `--manifest PATH`, `--region`, `--rotation`, `--alignment` | required; the manifest and the view of every run |
| `--pictures copies`, `shared`, `shared-shown` or `vulkan` | the way asked of the bridge (`SIGHTCIRCUIT_PICTURES` of the run's worker; [shared](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25), [Vulkan](../reference/overlay.md#vulkan-pictures-2026-12-28)); copies unless given |
| `--longest SECONDS` | the longest time offered, 100 to 1800; at most, and unless given, 100 with copies and 1800 with any other way |
| `--runs DIR` | where the runs' records and reports are kept, made if missing; `artifacts/camera-hud/app` unless given |
| `--layout`, `--detector` | the box panel's layout and `yolox-nano` unless given; the strip is refused |

Any other option of a run is a usage error: the launch screen asks for the
seconds, `--one-colour` and `--glide` (0.5, 1 or 2), and the app sets the rest.
`--runs`, `--pictures` and `--longest` without `--app` are usage errors too.

*The press on Start* first asks the headset's readings (`AppLaunch.refusal`):
`steamvr_restarted` and `headset_throttled` refuse it, `steamvr_not_read` only
after a run, a missing charger never. Then, on a thread, `approved_run` checks
the run's own command line, writes its record (`app_start.record`), asks what
that record would be answered (`RunScope.check`, which spends nothing) and
checks the pinned helper and watcher as `--window` does. While that goes on the
page has Cancel, which leaves what was made unused. Only then does the
run's worker start, with Stop on the page; the worker verifies and spends the
record as it does a staged one. Whatever is in the way brings the launch screen back with a sentence
(`app_words.start_refused`), for `SAID_SECONDS` (10 s) or as long as the
refusal holds; a record already written then stays unspent and runs out. Start
is dead for `START_GUARD` (0.6 s) after its page appears, and a press while it
is dead starts that wait anew.

*The record* is like a staged one in every field: step `LIVE`, one run, the
chosen seconds as its `max_seconds`, the presence watch required, and valid
for the run's minutes, rounded up, and five more. Its `approval` is
`app-start-STAMP`, where `STAMP` is the press's time in UTC, as in
`20261227T190501Z`.

| File | What it holds |
| --- | --- |
| `artifacts/camera-hud/app/run-STAMP-record.json` | the run's one-run scope record |
| `artifacts/camera-hud/app/run-STAMP.json` | the run's report, the same as any `LIVE` run's by window; saved when the question after the run is answered. It is printed, on stderr, only if it could not be saved |
| `artifacts/camera-hud/app/app-TIME-PID.log` | what the app wrote to its terminal, had it one, so also a report that could not be saved: a log for each start by `scripts/start_app.sh`, named by its UTC time and that script's process number; the last two are kept, and any whose start still runs |
| `artifacts/camera-hud/app.lock` | empty; its lock says that the app is open |
| `artifacts/camera-hud/app-settings` | the icon's settings, `KEY=VALUE` lines that are read and never run (`scripts/install_app_icon.sh`) |

*The pages.* The two lines of `confirmation.LAUNCH_NOTICE` stand under Start
in place of the export and the box notice. A run that ended as planned
(`completed`, `presence_ended`, or `cancelled` by Stop), whose boxes came on
and are confirmed gone, is followed by one page; its answer is the watch's in
the report's `window` block, with `watch_seconds` 0. Its answers do not lie
where Stop was; their wait is the usual one, `AFTER_STOP` (2) times that after
the wearer's Stop, and begins anew at every press while they are dead. Its time
is the run's limit for a run that reached it, and it says so when copies ended
the run earlier (`app_words.kept_short`). Every other end keeps
`hud/app_window.py`'s pages and the watch, whose `watch_seconds` is 5 in these
runs (`APP_WATCH_SECONDS`, the owner's wish of 2026-12-28); `--watch-seconds`
still takes 10 or 30, and its default is still 10.

*What the app watches itself* (`runtime/run_guard.py`, work-order item L47),
from the run's start to its end, in these runs only:

- The kernel's journal, by a child `journalctl -k -f -n 0 -o cat` as the
  headset's own user, on a thread that starts, reads and ends it. It looks for
  a line with `dpu` and, after it, `vblank timeout`; nothing else of the
  journal is kept, shown or saved. The child is killed when the run is over or
  the line has come, and by the kernel when the app is gone, however it ended.
- `MemAvailable` of `/proc/meminfo`, every 5 seconds: a fall of more than
  10^9 bytes from its value at the run's start.

The first of them ends the run as Stop does. The report is then `cancelled`
with the reason `display_error` or `memory`, which `window.ended_by` has too,
and the page after it says why (`app_words.STOPPED_EARLY`). The `window` block
of these runs has one key more than the other windows', `run_guard`:

| Field | What it says |
| --- | --- |
| `display_watched` | whether the journal was followed to the run's end, or to the line; false with no `journalctl`, without the right to read the system's journal, or when it ended by itself |
| `memory_watched` | whether every reading of the memory was there |
| `noticed` | `display_error`, `memory`, or null when neither came |
| `after_seconds` | the seconds from the run's start to that, or null |
| `ended_run` | the same as `noticed` when it ended the run; null also when the run was at its own end already |

When the run had just come to its own end (its limit, or the headset off), the
worker's report says so and stands: `ended_by` is `run`, the ordinary page
follows, and one line on it names what was noticed (`app_words.NOTICED_LATE`).
A watch that cannot be held ends no run.

*The note about the last run* (`last_run_note`) comes from the newest start in
the runs' directory that left a report or a spent record: SteamVR's compositor
or server did not outlive the run (`compositor_same` or `server_same` false in
its report), or its record was spent (`scope.spent`) and there is no report.
A start that spent nothing (cancelled, refused, or ended by a signal before the
launch) is passed over, whether or not it left a report.

*The exit code* is the highest of its runs' (0, 1 or 128 and a signal's
number), so 1 after a Stop; 2 when the app could not open or go on, or for
wrong arguments; 3 when another one is open.

*The icon.* `scripts/install_app_icon.sh` writes the settings, the icon
(`icons/hicolor/scalable/apps/sightcircuit.svg`) and the menu entry
(`applications/sightcircuit.desktop`), the last two under `XDG_DATA_HOME`, else
`~/.local/share`; each carries the mark `X-SightCircuit=1`, and a file without
it is neither replaced nor removed. The entry runs `scripts/start_app.sh`,
which checks the settings and runs the command above. It stays beside the app
until that has ended, passes SIGTERM, SIGINT and SIGHUP on to it, and returns
its exit code; for 2 and 3, and for what is missing before the app can start,
it says one sentence in a dialog or a notification.

**The target label's intervals.** With `--target-label` the stage keeps that
label's display intervals in a budget of their own (128) and every other
label shares the rest (128), so other labels flickering cannot drop one of
the target's intervals and void its G10 verdict
(`labels.target_spells_dropped`).

In both device modes the order is: the parser's checks; the informed start on
the terminal (`sightcircuit/camera/confirmation.py`, shared with
`camera_recognize`); then the cheap preconditions (the pinned helper and
bridge exist, the detector loads, the target label is one of its classes),
checked before the record so a typo does not spend it; then the stage or the
driver, whose first act is the permission check. A gate's refusal ends
`refused` with nothing launched. The typed answer never creates a record and
never stands in for one.

The `--camera` report is the stage's report plus `command`, `scope_record`,
`marks`, `timebase` and `target`, checked by `check_report` with the
command's field table and a size limit of 86,016 bytes (the stage's 65,536
plus 20,480 for those blocks; still well under one tile). `target` is
`named_in_window` for `--target-label` with row G10's numbers (60 s, 90%,
2 s). A report that does not fit its schema, the stage's or the driver's own
included, is replaced by a short error report that says so
(`report_replaced: true`) and keeps the command's block, the scope's block
and the cleanup verdicts; it is never printed as it is.

## Cloud checks

`tests/test_camera_hud_command.py` covers the command: validate mode on the
helper's fake build, and its refusal of every helper that does not describe
itself as the fake; the parser's refusals; no terminal, a declined answer and
a typed `yes` without a record, each with nothing launched and no record
written; a record for the wrong source, the mirror, both cameras, another
runner, a longer run and an expired record; the cheap preconditions leaving
the record unspent; the synthetic-rows schedule; and, on `--fixed-hud`
against the fake runtime under a test fixture record (a temporary checkout
whose pinned bridge is a copy of the bridge built here and whose pinned
helper is the camera stand-in), the synthetic rows expiring at each stop and
returning after it, the camera mode end to end, a headset removal, and the
command line from the typed `yes` to the saved report, with the second
launch on the same record refused. Since the watch (items B5 and L17) the
fixture's pinned watcher is the watcher's stand-in of
`tests/fake_presence_watcher.py`, and the module also covers: the watch
ending a displayed run on both layouts through the command line, with the
hide in the fake runtime's own log; a lost watch; a watch that cannot be
armed, with the record spent and neither the bridge nor the helper
launched; the synthetic boxes under a panel record, expiring at each stop,
ended by a signal, and refused under a strip record; the picture itself
(the orientation scene, then the counter) on the validation bridge; and the
validation's five parts with each new part's failure by name.

`tests/test_observed_frame_client.py` (standard library, validation bridge):
the packets and their order, the take-down and the show, the end latch and a
submit racing it, the bridge's answer per frame, the keepalive past the
bridge's ten-second timeout with nothing shown, the frame that is replaced or
outlives its deadline before the write, each `frame_expired` field, a failure
on the writer thread, the refusals, and the gate.

`tests/test_camera_hud_stage.py` runs the stage on the camera stand-in. On
the validation bridge: every frame's observation and deadline, the per-frame
acknowledgements, empty rows, a slow detector, a presence end
(`headset_removed` and `standby`), the presence watch on the watcher's
stand-in (its signal ending the run with the hide timed from the signal, a
watch that is not armed in six ways with nothing launched, a stop and a
signal while arming, a watcher that dies or goes silent, a run that ends
on its own bound, and the stop that must be the watch's), a stop, an end set during a tile's colour
conversion, the pipeline's own bounds, a detector error, helper errors, a
bridge killed with the detector idle and with it busy for three seconds, a
failure on the client's writer thread, NumPy arguments, names-only rows and
each orientation, the gate refusal with nothing launched, the ledger, the
window verdict, and the report schema with its fan-out forms. On
`--fixed-hud` against the fake runtime (`tests/fixtures/fake_vrclient.cpp`),
with the two permission functions patched for the test: the runtime's hide and
show calls at the take-down and the show, the bridge's own hide at a
deadline, the hide at a presence end, the end racing a submit, the
end-of-run hide behind a stalled upload, keepalives on a live tile and after
its expiry, the ledger against the fake's visible spans with stalled
uploads, the retirement at every end, the placement applied exactly once,
and, from the fake's call log, that the overlay was never visible past the
deadline of the tile uploaded last (within one bridge poll and this host's
scheduling margin of 150 ms, which is not a claim about the bridge).

Step LIVE (work-order item L32) in the cloud. Its record:
staged with `--max-seconds 600`, a run of 601 s is refused
(`scope_duration_over_record`), 1800 s is accepted under the full record and
1801 s refused, by the writer and in a record edited by hand
(`tests/test_scope_record.py`). The watcher's bound, 1820 accepted and 1821
refused, in Python and in the native program against the fake OpenVR runtime
(`tests/test_presence_watch.py`, `tests/test_presence_watcher_native.py`).
The window's flow with a scripted worker: no cue and no question page, Stop,
the run's bound, and a presence end by either cause
(`tests/test_display_window.py`, on the app's window). The app's words, readings,
pages, Start again and `--next-record` (`tests/test_app_window.py`), and its
look, read from the pixels it draws (`tests/test_app_look.py`). The step on
the camera stand-in and the fake runtime under a LIVE fixture record, and the validation's `window_live`
part (`tests/test_camera_hud_command.py`). Thirty minutes of simulated
frames, 9,000 at 5 a second and 18,000 at 10, with twenty names and every
cap on stored records overflowing, through the real stage's annotator, sink,
ledger and report and the client's own line handling, with the bridge
scripted in the client's place on a simulated clock (each result drawn once;
not made with gliding boxes): the report is valid,
under the size cap, and each name's displayed time, spells and longest gap
equal what the script put up (`tests/test_camera_hud_long_run.py`). The
scripted bridge reports an expiry for a tile left up and for a tile taken
down that no frame followed, refuses some frames, and takes one late expiry
down much later than the rest, past the first 1,024 the client stores: the
report's two expiry maxima are that one's. The same module measures the
report's size on a report with a real run's source, pipeline and bridge
blocks, the box panel's block, twenty 20-character names and a 16-digit
clock (47.5 kB, its 256 intervals listed), and tests the size fallback with
the cap lowered: only as many intervals as needed are given up, the latest
first and the target's last. The watcher's pre-window check, with a stand-in
watcher of range 1 to 120, is in `tests/test_paired_window.py`, and the
scope's deadline rule at the check and at the grant in
`tests/test_scope_record.py`. In review, real-time LIVE runs of 10 and 30
minutes were made on the stand-ins. None of this is a bridge, a helper or a
headset over 30 minutes on a Frame: the longest LIVE run there lasted 7 min
54 s ([E121](../evidence/e121.md)).

The app from its icon (item L45): the record of a press on Start
(`tests/test_app_start.py`), the launch screen and the pages around a run
(`tests/test_app_launch.py`), what the app watches itself
(`tests/test_run_guard.py`, with a pretend `journalctl`), and the icon's two
scripts (`tests/test_app_icon.py`). All of it on stand-ins, nothing on a Frame.

The gliding boxes (item L36): the rules themselves on times and boxes made up
for each (`tests/test_box_glide.py`, all but the picture's movement without
NumPy); the presenter's thread with a scripted stage: what it draws and when, a
picture dropped for a newer result, the panel taken down when nothing is left,
a failure handed on (`tests/test_box_presenter.py`); and the stage on the
stand-ins: identities, deadlines, counts and ages, a stalled detector, a
standby, the end, and a failure while drawing, on the validation bridge and
on `--fixed-hud` against the fake runtime
(`tests/test_camera_hud_stage_panel.py`). The pace has a test of its own that
fails with the pipeline held to the run's rate
(`tests/test_camera_hud_stage.py`).

The validation ledger of the mirror route (`ValidationLedger`) is not reused
for the deadline check: it requires a mapping candidate and a capture
context, which the camera route does not have.
