# Overlay bridge reference

The overlay bridge is the native program that draws in the headset. Python sends it pictures over a private pipe.
It shows them through SteamVR and takes each one down at its deadline.

This page is the bridge's exact contract: modes, packets, report lines, expiry, the end of a run and the names it fails
with. Read it before you change the bridge or its Python clients, or when a run's report names a bridge error. To run
anything, use the [camera HUD guide](../guides/camera-hud.md).

E108, E112 and the like are [evidence records](../evidence/README.md) of runs on the headset.

<a id="presentation-path"></a>

## Modes and who may start them

The program is `artifacts/overlay-bridge/sightcircuit-overlay-bridge`. It draws through OpenVR's `IVROverlay_028`.
[Build the overlay bridge](hud-development.md#build-the-overlay-bridge) has the command.

| Mode | What it does |
| --- | --- |
| `--fixed-hud` | The only mode that shows anything. It joins a SteamVR that is already running |
| `--validate-stdin` | Reads the same packets and shows nothing |
| `--validate-calibration-marker --seconds N` | Runs the calibration marker's timer and input for 1 to 20 seconds. Shows nothing |
| `--render-calibration-marker NEW_RGBA_FILE` | Writes the marker's picture to a new file |
| `--headset-view-record --allow-runtime-query` | Reads the headset view's settings for the [prediction cross-check](hud-observation.md#geometric-prediction). Changes nothing |
| `--help` | Prints the usage |

Only `--fixed-hud` and `--headset-view-record` call OpenVR. `--fixed-hud` and `--validate-stdin` take `--layout ID`
right after the mode; see [the two layouts](#the-two-layouts). `--fixed-hud` also takes `--connect-as` at the end of
the line; see [connecting](#connecting-output-and-the-watchdog).

| Exit code | Meaning |
| --- | --- |
| 0 | The run ended cleanly |
| 1 | An error, or a cleanup that failed or was not confirmed |
| 3 | No arguments; the report's `event` is `not_run` |
| 64 | Wrong arguments, refused before any OpenVR call |
| 124 | [The watchdog](#the-watchdog) stopped a step that hung. No cleanup ran |

Wrong arguments are refused with one of these names:

- `unknown_mode_or_arguments; --help shows usage`, also for a second `--layout` or one without a name, and for the
  removed modes `--stdin`, `--calibration-marker` and `--test-panel`
- `unknown_layout`
- `connect_as_requires_runtime_mode_and_overlay_or_background`
- `view_record_requires_explicit_opt_in`
- `validation_marker_requires_seconds`, `seconds_out_of_range`, or `stoi` when N is not a number
- `render_requires_one_new_output_path`

`--render-calibration-marker` never replaces a file. If the file exists or cannot be created, it ends with exit code 1 and
`render_output_open_failed`. A write that fails is `render_output_write_failed` or `render_output_close_failed`.

### Who may start real output

**Every start of `--fixed-hud` on the headset belongs to an approved step.** The bridge itself asks for no record:
started by hand with frames on its input, it would show them.
[Who may show the panel](box-panel.md#who-may-show-it) has the full rule.

From Python, only `camera_hud` starts `--fixed-hud`, and only after a [one-run record](one-run-record.md) has
verified. That opens no gate. Its client is [`ObservedFrameClient`](camera-hud.md#the-observed-frame-client).
`OverlayClient` starts `--validate-stdin` and nothing else, `MarkerClient` only `--validate-calibration-marker`.

Three older routes to the headset are refused by name before any process exists:

| Name | Refused route |
| --- | --- |
| `overlay_stream_real_output_retired` | Real output through `OverlayClient` |
| `hud_marker_calibration_output_retired` | Real output through `MarkerClient` |
| `replay_window_overlay_retired` | `replay_window --overlay` |

`OverlayClient` refuses two calls for real output as well, whatever the bridge reports, because the `LIVE_HUD_OUTPUT` gate
is closed: `submit_frame(expires_ns=...)` as `expiring_live_output_not_approved_or_supported`, and `freeze_settings` as
`fixed_live_hud_not_approved`.

`RouteGuardTests` in `tests/test_scope_record.py` fails when another file under `sightcircuit/` or `scripts/` opens a new
route. It guards against accidents only. It does not see a mode or path put together at run time, a launcher passed as a
value or loaded through `importlib`, or code outside those two folders.

<a id="connect-order-output-and-watchdog-package-k-2026-11-04"></a>

## Connecting, output and the watchdog

`--fixed-hud` joins a SteamVR that is already running. It never starts one on purpose. Other projects report that a
server started outside its launcher leaves the headset black or stuck on passthrough. That is their claim, not our
evidence.

1. The bridge connects as `VRApplication_Background`, which never starts a server.
2. It closes that probe and connects as `VRApplication_Overlay`. It tries at most three times, 250 ms and then 500 ms
   apart, and probes again before each retry.

| Error | Meaning |
| --- | --- |
| `vrserver_not_running:<symbol>` | The first probe found no server |
| `vrserver_lost_before_overlay_connect:<symbol>` | The server went away between two attempts |
| `overlay_connect_failed:<symbol>` | All three attempts failed |
| `IVROverlay_028_unavailable`, `IVRHeadsetView_001_unavailable` | The runtime does not offer this interface |
| `headset_not_connected` | SteamVR reports no headset |
| `<call>:<error>` | An OpenVR call failed, for example `SetOverlayRaw` or `SetOverlayTexture` |

`<symbol>` is OpenVR's `VRInitError` name. One small gap remains: a server that exits between the probe and step 2 can
still be started by that connection.

The final report's `connect` object holds `sequence`, `application_type`, `background_probes`,
`background_probe_result`, `vrserver_running`, `overlay_connect_attempted`, `overlay_connect_attempts`,
`overlay_connect_attempt_limit`, `overlay_connect_errors`, `connected` and `background_only_requested`. The validation
modes have no `connect` object. `--headset-view-record` stops after step 1.

In the recorded starts, SteamVR's server log holds one line marked as an error: "Old connection found for pid … Forcing
it to disconnect". It is step 1 followed by step 2, and no fault (E112, E116).

`--connect-as overlay` is the default. `--connect-as background` keeps the connection of step 1, and the report says
`sequence: background_only_opt_in`. **It has never been tried on the headset** and would need its own approved step.

### Output and start-up checks

During a run, every line the bridge writes is one JSON object with `report_kind: sightcircuit_overlay_bridge` and
`schema_version: 1`. The bridge keeps the real stdout for these lines and sends everything else to stderr. So OpenVR's own
output cannot break a report.

Before it connects, the bridge can end with exit code 1 and one of these names:

| Name | What could not be done |
| --- | --- |
| `stdout_isolation_failed` | Keep the output for the report lines |
| `core_files_not_prevented` | Rule out core files, which could hold pictures |
| `watchdog_unavailable`, `watchdog_arm_failed` | Set up the watchdog |
| `parent_death_signal_unavailable` | Ask to be told when the parent process dies |

### The watchdog

The watchdog is an alarm inside the bridge. Each phase has its own time:

| Phase | Time |
| --- | --- |
| `connect` | 6 s |
| `run` | 5 s for any one step of the loop |
| `cleanup` | 5 s, then 3 s for each step of the [retirement](#how-a-run-ends) |
| `report` | 5 s |

When the time is up, the bridge writes one last line and exits with 124 at once. **It does not hide the picture first.**
The line has `error: watchdog_expired:<phase>`, `watchdog_phase`, `watchdog_seconds`, `cleanup_ok: false` and
`cleanup_skipped_by_watchdog: true`. A line that was cut off is ended first, so the last line always parses.

The clients wait 8 s for the bridge's `ready` line, 2 s longer than its connect time. A bridge that gives up can then
name its reason before the client ends it. Both numbers come from `sightcircuit/hud/contract.py`
(`BRIDGE_CONNECT_BUDGET_SECONDS`, `BRIDGE_READY_WAIT_SECONDS`).

The watchdog does not replace the run supervisor (`sightcircuit/runtime/guard.py`) or the client's own bounded stop.
Its pattern is [adapted from another project](../../THIRD_PARTY.md#overlay-bridge-lifecycle).

<a id="transport-and-cloud-verification"></a>

## Packets

Every packet is little-endian: the four bytes `FJO1`, a uint32 opcode, a uint32 payload length, then the payload. Only
this project's own programs use the format. All times are absolute nanoseconds of the host's `CLOCK_MONOTONIC`. The
bridge, the camera helper and the Python programs compare them, so they must run in one
[time namespace](hud-session.md#timebase_id).

In the table, the streams are `--fixed-hud` and `--validate-stdin`. The marker is `--validate-calibration-marker`.

| Opcode | Packet | Payload | Taken by |
| --- | --- | --- | --- |
| 1 | Frame | uint32 width, height; RGBA bytes | `--validate-stdin` |
| 2 | Settings | float32 width, distance, x, y, opacity; uint32 visible | `--validate-stdin` |
| 3 | Stop | Empty | Both streams |
| 4 | Expiring frame | uint64 deadline; uint32 width, height; RGBA bytes | `--validate-stdin` |
| 5 | [Visibility request](#visibility-requests-and-the-keepalive) | uint32 cycle; uint32 visible | Both streams and the marker |
| 6 | [Observed frame](#the-observed-frame) | uint64 frame identity, observation time, deadline; uint32 width, height; RGBA bytes | Both streams. The only frame of `--fixed-hud`, but for the next row |
| 7 | Observed boxes | uint64 frame identity, observation time, deadline; uint32 how many boxes. For each: uint32 slot; float32 left, top, right, bottom, strength, green; uint32 how, width, height. Then the RGBA bytes of the boxes with a new picture | `--fixed-hud` with [a panel for each box](#copies-by-box-2027-01-02), which takes no other frame |

- A frame's sides are 1 to 512 pixels, four bytes a pixel.
- `visible` is 0 or 1.
- Settings ranges: width 0.25-1.5 m, distance 0.5-3 m, x and y -1 to 1 m, opacity 0.2-1.

Layouts and limits are defined once, in `sightcircuit/hud/contract.py`. The settings ranges are `PANEL_LIMITS` in
`sightcircuit/overlay.py`. The bridge takes both from a
[generated header](hud-development.md#generated-hud-contract-header). The two input timeouts below are the bridge's own.

**Bad input ends the run** with exit code 1. The opcode and the length are judged before the payload is read.

| Name | Cause |
| --- | --- |
| `invalid_packet_magic` | The packet does not start with `FJO1` |
| `invalid_packet_header` | Unknown opcode, or a payload longer than any packet may have |
| `invalid_packet_size` | The payload length does not fit the opcode |
| `invalid_rgba_frame` | A side is 0 or over 512, or the bytes do not match the sides |
| `invalid_boxes_frame` | No box or more than five, a slot twice or unknown, a number outside its range or not finite, a first picture that is missing or one that may not be there, or bytes that do not match |
| `boxes_need_a_panel_each`, `a_panel_each_requires_boxes` | A packet of opcode 7 without a panel for each box; one of opcode 6 with them |
| `expiring_frames_validation_only` | A packet of opcode 4 is too short to hold its own numbers |
| `panel_setting_out_of_range` | A setting is outside its range or not a finite number |
| `invalid_visibility` | `visible` is neither 0 nor 1 |
| `truncated_packet` | The input ended inside a packet |
| `stdin_timeout` | No complete header within 10 s, or no complete payload within 3 s |
| `stdin_read_failed`, `stdin_poll_failed` | The pipe could not be read |

The timeouts do not bound an OpenVR call; the watchdog does. SteamVR can also report that a picture failed. With copies
the run then ends as `overlay_image_failed`. With shared or Vulkan pictures it [goes on with
copies](#when-copies-take-over).

Four more names stand in the code as guards that no input can reach: `invalid_settings_size`, `invalid_frame_kind`,
`calibration_deadline_before_show` and `monotonic_clock_failed`.

The sender keeps at most one waiting picture, so a slow upload neither blocks the caller nor builds up a queue. A pipe
write that takes longer than 2 s fails as `overlay_write_timeout`.

### The validation stream

`--validate-stdin` runs the same parser without OpenVR. Its `ready` line says `validation_only: true` and
`runtime_initialized: false`, and its final report counts zero submitted frames. **It cannot show that anything renders.**

`OverlayClient` scales a picture down to at most 512 pixels a side. It repeats its settings every second, which keeps a
paused session alive.

The synthetic pipeline sends opcode 4, and first requires `frame_expiry_supported` on the `ready` line. The deadline may
be at most one second after arrival, or the run ends as `invalid_frame_expiry`. A frame that arrives expired is dropped.
Repeated settings cannot extend a deadline or bring an expired picture back; only a new frame can.

The bridge and the client both refuse opcode 4 for real output.

To build the bridge and run its tests, see [the build](hud-development.md#build-the-overlay-bridge) and
[the checks before a push](../development.md#run-the-development-checks).

<a id="fixed-hud-mode-work-order-item-l7-2026-11-16"></a>

## Real output: `--fixed-hud`

This is the one mode that shows anything. Each frame carries a deadline, and the bridge itself takes the picture down
when it passes.

| In this mode | Rule |
| --- | --- |
| Placement | Compiled in and applied once, when the bridge connects. No packet can move, resize or fade the picture. There are two exceptions: panels that [stand in the room](#copies-in-room-2027-01-01) are put in their places anew, and [boxes with a panel each](#copies-by-box-2027-01-02) too |
| Settings (opcode 2) | The run ends: `fixed_hud_refuses_settings` |
| Frames of opcodes 1 and 4 | The run ends: `fixed_hud_requires_observed_frame` |
| Observed frames (opcode 6) | Taken at the layout's exact size only |
| Observed boxes (opcode 7) | Taken, and opcode 6 refused, where [each box has a panel of its own](#copies-by-box-2027-01-02). The large panel's placement is compiled in then too |
| Visibility requests and stop | Taken |

The first line is `ready`. It has `frame_expiry_supported: true`, `observed_frames_supported: true` and `fixed_hud:
true`. The first two are also true for `--validate-stdin`. `layout_id` appears only when `--layout` was given. In real
output `pictures` is `shared`, `vulkan` or `copied` ([the ways](#shared-pictures-work-order-item-l42-2026-12-25)), and
`pictures_copied_reason` says why another way was asked for and could not be used. Every `ready` line also has
`validation_only`, `runtime_initialized` and `overlay_interface`. The first picture is announced once, with its `width`
and `height`: as `frame_submitted`, or as `frame_validated` in validation.

The final report's `fixed_hud` block says what the run was fixed to:

- the layout: `config_id`, `config_digest`, `width`, `height`
- the placement as applied: `panel_width_m`, `distance_m`, `x_m`, `y_m`, `opacity`
- the limits: `max_display_age_ns`, `observation_future_tolerance_ns`
- three refusals, always false: `settings_accepted`, `frames_without_deadline_accepted`,
  `frames_without_observation_accepted`

**On the headset** the box panel has run in this mode (E108, E109, E110, E112, E116 to E124). The longest displayed run
lasted 7 min 54 s (E121). None of it is accepted. No record shows a run with the edge strip.

<a id="fixed-layouts-work-order-item-b3-2026-11-24"></a>

### The two layouts

| Layout | Picture | Placement |
| --- | --- | --- |
| `fixed-edge-hud-v1`, the edge strip. Also used without `--layout` | 320 x 128 pixels | 0.32 m wide, 1.25 m ahead, x 0.55, y -0.35 |
| `head-fixed-box-panel-v1`, the [box panel](box-panel.md) | 512 x 512 pixels, 1,048,576 bytes: the largest frame a packet can carry | 0.9 m wide, 0.75 m ahead, centred |

The layout is chosen once, on the command line. Real output needs a one-run record that names the same layout. With
`--validate-stdin`, a layout only sets the size of the pictures; nothing is placed. The report then has a
`validation_layout` block (`config_id`, `config_digest`, `width`, `height`) and no `fixed_hud` block.

A frame of the wrong size ends the run before any upload:

| Name | When |
| --- | --- |
| `frame_for_other_layout` | The run named a layout and the frame has exactly the other layout's size |
| `fixed_hud_frame_size` | Any other wrong size, and every wrong size in a run without `--layout` |

Everything else is the same code for both layouts, which a test pins. A layout outside the settings ranges does not
compile.

**Pixels.** The bytes reach the overlay unchanged, as a copy or
[shared](#shared-pictures-work-order-item-l42-2026-12-25): R, G, B, A, the top row first. The overlay's own opacity is
1.0, so the picture's alpha is the only transparency. On the headset the box panel was the right way up, not mirrored,
and transparent where nothing was drawn (E108).

One panel is 6.4 times the strip's bytes. Handing it over takes about 1.6 ms on a cloud host; see
[the megabyte](box-panel.md#the-megabyte-measured-in-the-cloud).

<a id="the-observed-frame-opcode-6"></a>

### The observed frame

Each frame says which one it is (`frame_id`), when its source was observed (`observed_ns`), and until when it may be up
(`expires_ns`). So the bridge itself limits how long a picture stays. `frame_id` rises with each new frame. The bridge
judges each frame as it arrives:

| The frame | Result |
| --- | --- |
| Its deadline is more than 1 s after its observation, or not after it | **The run ends:** `invalid_frame_expiry` |
| Its observation is more than 10 ms ahead of the bridge's clock | **The run ends:** `frame_observed_in_future` |
| The frame already taken, with other times | **The run ends:** `frame_identity_changed` |
| The frame already taken, unchanged | Ignored as `retransmission`. Counted in `frames_retransmitted` |
| A lower identity or an earlier observation than the frame already taken | Refused as `stale`. Counted in `stale_frames_dropped` |
| Its deadline has passed | Refused as `expired_on_arrival`, never uploaded. Counted in `stale_frames_dropped` |
| Any other frame | Uploaded and presented |

"Already taken" means already presented. A frame refused on arrival changes nothing: the picture that is up keeps its own
deadline.
The limits are `MAX_DISPLAY_AGE_NS` and `OBSERVATION_FUTURE_TOLERANCE_NS`. The second was chosen without a measurement on
the headset.

The bridge answers each observed frame with one line:

| Line | Fields |
| --- | --- |
| `frame_presented` | `frame_id`, `frame_observed_ns`, `deadline_ns`, `presented_ns`, `visible` |
| `frame_refused` | `frame_id`, `frame_observed_ns`, `refused_ns`, `reason` |

Both also have `validation_only`.

- **`presented_ns` is when SteamVR's calls returned. It is never a display time.**
- `visible` is false when a hide request has taken the picture down and no show has followed.
- `reason` is one of the three names above, or `box_without_picture` ([a panel for each box](#copies-by-box-2027-01-02)),
  or `expired_before_show`: the deadline passed during the upload. Such a frame
  also gets a `frame_expired` line, once its hide is settled.

Only a new frame renews a deadline, and never beyond one second after its own observation. So a sender that outlives its
detector loses its picture within a second.

**The bridge cannot know whether `observed_ns` is true.** The sender must put in the source frame's own capture time.
`observed_frame_packet` in `sightcircuit/overlay.py` builds the packet and refuses what the bridge would refuse.
`ObservedFrameClient` is its only sender.

The validation bridge judges and answers in the same way. Frames of opcodes 1 and 4 get no answer line.

### Expiry

**At the deadline the bridge takes the picture down.** While it waits for input it looks at the deadline at least every
20 ms, also in the middle of a half-arrived packet. It then calls `HideOverlay` and asks `IsOverlayVisible` for the
result. Nothing is shown again without a fresh upload.

On the headset the hide was called about 10 to 15 ms after the deadline (E108, E110, E112, E116, E117), and in session 2
at most 21 ms after it ([E119](../evidence/e119.md)). There is one [known limit](#no-show-over-an-unanswered-hide).

The bridge does not clear the overlay's texture during a run. Only the [end of a run](#how-a-run-ends) does.

#### When a hide counts as done

On the headset a hide takes effect a moment after the call returns. The first reading still says visible, so the bridge
reports that reading and does not judge it.

A hide is settled when one of two answers comes within **250 ms of the hide's return** (`VISIBILITY_EVENT_BOUND_NS`):
`IsOverlayVisible` reads false, or SteamVR's hidden event (`VREvent_OverlayHidden`) arrives. The bridge looks every 10 ms
meanwhile and goes on reading input. On the headset both answers were there at its next look, about 10 ms after the hide
(E110, E112). That is an upper bound.

| What happens | Result |
| --- | --- |
| Neither answer comes in time | The line is written, then the run ends: `overlay_visible_after_hide` |
| `HideOverlay` returns an error | The run ends at once: `HideOverlay:<error>` |
| A stop packet or a signal comes first | The bridge still waits for the answers or the limit, writes the line and judges it as above |

Only an answer that belongs to a hide settles it. The bridge keeps its shows and hides in order until each is answered,
so an answer left over from an earlier call never settles a later hide. The comments in `tools/overlay_bridge.hpp` have
the details.

A hide called when the overlay was already confirmed hidden has `already_not_visible: true`. That is a state of its own,
not a confirmation. The run goes on.

#### No show over an unanswered hide

Before the bridge shows anything, it waits for the answer to every hide that is still open. It looks every 1 ms, for at
most 250 ms. If an expired picture's hide is open, the wait stops 25 ms before that hide's own limit.

The reason: OpenVR promises no event for a hide that a show overtakes. The bridge could then wait for that answer for
good, and the run would end unconfirmed although the panel had gone.

During the wait:

- A picture whose deadline passes is still taken down on time.
- A signal ends the wait at once, and nothing is shown after it.
- No input is read. A take-down, a stop or the final hide that arrives now is acted on when the wait ends: after about
  10 ms on the headset, and after at most 250 ms for each wait it is queued behind. On the fake runtime, several waits in
  a row came to about 0.8 s.
- SteamVR's own events, such as quitting or a failed picture, are also acted on when the wait ends.

Afterwards the deadlines are judged again. A frame that expired meanwhile is refused or withdrawn, never shown late.

A hide still unanswered at the limit is marked and not waited for again. Later frames then go on as usual, but no later
hide counts as answered. So a show after one waits the full 250 ms. A picture that expires with no new frame ends the run:
`overlay_visible_after_hide`. A run that reaches its end is [unconfirmed](#how-a-run-ends).

**Known limit.** The reverse case is not handled: a hide called over a show that is still unanswered. It matters only if
shows, too, take effect late on the headset, and no record says whether they do. The first show after such a hide waits
up to the 250 ms.

#### The `frame_expired` line

The bridge writes one such line for each picture whose deadline passes while it is up or being uploaded. After a hide, it
writes the line once both answers are in, the limit has passed or the next frame has taken over.

| Field | Meaning |
| --- | --- |
| `deadline_ns` | The deadline that passed |
| `observed_ns` | When the bridge noticed it. Here this is not the capture time |
| `frame_id`, `frame_observed_ns` | The frame, and when its source was observed |
| `validation_only`, `content_current` | Whether this was a validation run; always false |

Real output adds:

| Field | Meaning |
| --- | --- |
| `outcome` | `hidden`: taken down at its deadline. `replaced`: the next picture took its place during an upload. `expired_before_show`: its own upload ended too late |
| `hide_called_ns`, `hide_returned_ns` | The times around `HideOverlay` |
| `hide_ok`, `hide_error` | Whether the call worked, and its error if not |
| `api_visible_after_hide` | The first reading, not judged |
| `texture_cleared` | Always false |

A `replaced` picture had no hide of its own, so its line stops at `outcome`. A hide that worked adds:

| Field | Meaning |
| --- | --- |
| `api_hidden_ns`, `hidden_event_ns` | When each answer first said hidden, or null |
| `api_hidden_after_hide_ms`, `hidden_event_after_hide_ms` | The same, counted from the hide's return |
| `withdrawal_settled` | Whether one of the two answers came |
| `settled_by` | `api_reading`, `hidden_event`, `next_frame`, `already_not_visible` or null |
| `already_not_visible` | The overlay was already confirmed hidden |
| `settle_bound_ms`, `settle_bound_from` | 250, `hide_returned` |

`next_frame` means that a new frame took over while the hide was still unanswered. That new frame may itself have expired
during its upload.

The earliest moment the picture can be said to be down is the first of `api_hidden_ns` and `hidden_event_ns`. Judge a
requirement about the headset against that time, not against `observed_ns`.

**Two limits of 250 ms start at different moments.** The bridge counts from the hide's return. The rule for a stop in the
synthetic boxes run ([row G9](../live-capture.md#what-the-open-rows-ask)) counts from the frame's deadline
(`settled_after_deadline_ms`, `settled_allowance_from: deadline`). An answer 240 ms after the hide passes the bridge and
can still fail that rule.

<a id="a-late-upload-is-never-shown"></a>

#### A late upload is taken down at once

When the picture's call (`SetOverlayRaw` or `SetOverlayTexture`) returns, the bridge reads two deadlines again before it
shows anything: the new frame's, and that of the picture before it. A new frame that has expired meanwhile is withdrawn
and counted in `frames_expired_in_upload`. If the picture before it was up, the new pixels can be seen from the end of
the upload until that hide. That took about 0.08 ms on the fake runtime; it has not been measured on the headset.

### How a run ends

These end a run:

- a stop packet, or the end of the input
- ten seconds without a complete packet header (`stdin_timeout`)
- SIGINT, SIGTERM, SIGQUIT or SIGHUP, or the death of the parent process
- SteamVR quitting or closing the overlay
- an error

SIGTSTP, SIGTTIN and SIGTTOU are ignored, so Ctrl-Z never leaves the bridge stopped with a picture up.

Every end except a watchdog stop runs the same retirement. It takes about a second:

1. Hide the overlay at once.
2. Wait until SteamVR confirms the hide, at most 250 ms.
3. Wait 250 ms, then call `ClearOverlayTexture`.
4. Wait 250 ms, then call `DestroyOverlay`.
5. Wait 250 ms, then call `VR_Shutdown`.

The pace is on purpose. SteamVR's compositor crashed about 100 ms after an end that did all of this within 43
microseconds (E109). It has stayed up at every paced end recorded since (E110, E112, E116 to E124), except where it was
killed during the run itself (E121). OpenVR's header does not say how long the runtime may use a picture's buffer. So
the length of the waits is our own choice, not a measured need.

A second signal does not shorten the waits. Nothing is uploaded or shown once the retirement has begun
(`upload_after_retirement`, `show_or_hide_after_retirement`).

**A final hide that nothing confirmed is not a clean end.** The report then has `retirement_hide_confirmed: false`,
`cleanup_ok: false`, `cleanup_failure_reason: retirement_hide_unconfirmed` and status `cleanup_failure`, and the exit code
is 1. The run's own report has `cleanup.bridge_ok` false, and **the Frame manager asks the wearer whether the panel is
gone**. An error that ended the run keeps its own status and name.

The client waits 13 s for the bridge to exit after its stop (`BRIDGE_EXIT_SECONDS`). It then sends SIGTERM and waits 4 s
(`BRIDGE_TERMINATE_SECONDS`), then SIGKILL and waits 2 s. A forced end is reported and leaves the cleanup unconfirmed.
`bridge_closed_cleanly` in `sightcircuit/overlay.py` is the one check for a clean close.

#### The final report

The last line has `event` `closed` or `error`, the `mode`, the `exit_code` and, once a run has begun, a `status`. After a
refused argument, and in the watchdog's line, there is only the `error`.

| `status` | Meaning |
| --- | --- |
| `closed` | A stop packet, or the end of the input |
| `stopped` | A signal, or SteamVR quit or closed the overlay |
| `error` | `error` has the name |
| `cleanup_failure` | The run was fine, but its cleanup failed or was not confirmed |
| `validated`, `validated_marker`, `view_recorded`, `rendered` | The clean end of the other modes |

It also holds:

- counters: `frames_received`, `frames_submitted`, `settings_received`, `expiring_frames_received`,
  `observed_frames_received`, `expired_frames`, `stale_frames_dropped`, `frames_retransmitted`,
  `frames_expired_in_upload`, `visibility_requests_received`, `visibility_events_missing`,
  `boxes_without_a_picture` (frames refused as `box_without_picture`, [with a panel for each
  box](#copies-by-box-2027-01-02) only)
- each cleanup step: `overlay_retirement_attempted`, `hide_returned_ok`, `clear_texture_returned_ok`,
  `destroy_returned_ok`, `runtime_shutdown_returned`, `watchdog_armed_for_cleanup`
- `retirement_times`: when each step was called and returned, `hide_confirmed_by` (`api_reading`, `hidden_event`,
  `already_not_visible` or null), `hide_confirmed_after_ms`, both answers, and the waits taken
- the bridge's own last state: `content_current`, `presentation_visible`

**None of this says what the headset showed.** The report says so itself: `presentation_state_scope` names software state
only, and `physical_display_recovery_verified` is always false.

### Visibility requests and the keepalive

Opcode 5 asks the bridge to hide the picture or to show it again. Its number, `cycle`, comes back in every line about the
request, beside `validation_only`.

| Line | When | Fields |
| --- | --- | --- |
| `hide_requested`, `show_requested` | Before the call | `request_ns` |
| `hide_returned`, `show_returned` | After the call | `returned_ns`, `ok`, `call`, and `reason` when `ok` is false |
| `overlay_hidden`, `overlay_shown` | SteamVR's event arrived | `observed_ns` |
| `visibility_event_missing` | No event within 250 ms of the request, or the next request or the end came first | `waited_ns` |
| `visibility_api_reading` | `IsOverlayVisible` answered as asked, or the bridge stopped asking | `hide`, `request_ns`, `api_turned_ns`, `api_turned_after_request_ms`, `outcome` |

- `call` is the call made: `HideOverlay`, `ShowOverlay`, or `none` in validation.
- Each request ends in exactly one event line or one `visibility_event_missing`.
- An event is matched by its kind only. Two requests within one 20 ms poll can therefore be
  [mixed up](hud-fallback.md#bridge-events).
- `visibility_api_reading` comes once for each request, and never in validation. Its `outcome` is `turned`,
  `bound_passed`, `superseded` or `run_ended`.

**A show cannot bring back an expired picture.** With no picture, the bridge calls `HideOverlay` and answers `ok: false`,
`reason: no_image`. A failed OpenVR call is named in `reason` and ends the run. In validation a show gets `ok: true` only
while an observed frame is within its deadline.

On the headset both events arrive (E109, E112). A missing event is often harmless: after a keepalive, for a final hide
just before the end, or when a show was already waiting for that hide.

The run's report sums this up in `bridge.visibility_latency`. For hides and for shows it gives:

| Field | Meaning |
| --- | --- |
| `requests`, `records_kept` | All requests, and how many of them the figures cover: the run's first 4,096, hides and shows together |
| `event_after_request_ms`, `api_after_request_ms` | Count, minimum, median and maximum |
| `answered_no_image` | Shows with no picture. They are kept out of the figures |
| `settled_by_next_request`, `neither_within_bound` | Requests that got neither answer, and why |

For both together: `clock`, `bound_ms`, `max_records` and `records_dropped`, the requests the figures leave out.

**Keepalive.** Ten seconds without a packet end the bridge, and this mode takes no settings. A sender with nothing to show
must therefore repeat a visibility request, every few seconds:

- **No picture yet, or the last one expired:** send a show. The bridge answers `no_image`, shows nothing, and shows the
  next frame when it comes.
- **A picture is taken down and its deadline has not passed:** repeat the hide. A show would bring that picture back.

`ObservedFrameClient` repeats its last request after 2 s of silence, and at most 5 s can be set. Each keepalive can add
one to `visibility_events_missing`. That is expected: one good run had 33 (E112).

### Limits

- The bridge has one thread, and OpenVR's calls block it. While `SetOverlayRaw`, `SetOverlayTexture` or `HideOverlay`
  runs, nothing else happens. A picture can stay past its deadline for as long as the call takes.
- Only the watchdog bounds that, after 5 s, and it ends the bridge without cleanup. **Whether SteamVR then removes the
  overlay of a dead program is not established on the headset.** The same holds for SIGSTOP and SIGKILL.
- The records show an overrun (`observed_ns` and `hide_returned_ns` against `deadline_ns`). They do not prevent it. No
  real-time bound is claimed.

<a id="shared-pictures-work-order-item-l42-2026-12-25"></a>

## How the pictures reach SteamVR: copies, shared or Vulkan

**Copies are the standard.** Each picture goes to SteamVR with `SetOverlayRaw`, and `ShowOverlay` follows. Another way
is tried only when `SIGHTCIRCUIT_PICTURES` in the environment of the command asks for it:
[`copies-in-turn`](#copies-in-turn-2027-01-01), [`copies-in-room`](#copies-in-room-2027-01-01),
[`copies-by-box`](#copies-by-box-2027-01-02), `shared` or `shared-shown`, or [`vulkan`](#vulkan-pictures-2026-12-28).

**A camera run with copies ends after 100 seconds,** whatever longer limit it was given (`COPIED_PICTURES_SECONDS`). The
Python client counts from the `ready` line or, if copies take over later, from the `pictures_copied` line. The synthetic
steps keep their own limits. The reason is the crash of session 4: it came in a longer run with copies, and its cause is
not known ([E121](../evidence/e121.md)).

**Why there are other ways.** In sessions 4 and 6 the wearer saw the boxes flicker with copies, and in session 7 the
labels a little ([E124](../evidence/e124.md)). Public reports describe overlays that flicker when they are updated with
`SetOverlayRaw` ([openvr #772](https://github.com/ValveSoftware/openvr/issues/772), [d47
#1132](https://github.com/dseelinger/d47/issues/1132)). That the copies cause it on this headset has not been shown. Of
our runs, only some with copies had the kernel's display errors, about one error for every 4,150 copies. That the copies
cause these has not been shown either.

**What the headset showed: only copies work there.** SteamVR answered every call of the other ways without an error, and
the wearer saw old boxes stay in front of them each time:

| Run | How | Pictures handed over |
| --- | --- | --- |
| Session 5 ([E122](../evidence/e122.md)), 100 seconds | Shared, before item L44 | 1,222 |
| Session 6 ([E123](../evidence/e123.md)), 100 seconds | `shared`: written through the graphics driver, as [Frametop](https://github.com/Frametop/frametop/blob/main/screens/overlaypanel.h) does (read in excerpts only) | 1,312 |
| Session 6, 70 seconds | `shared-shown`: the same, and every picture shown anew | 1,246 |
| Session 7 ([E124](../evidence/e124.md)), 100 and 72 seconds | [`vulkan`](#vulkan-pictures-2026-12-28) | 1,490 and 806 |

With copies, minutes later, the boxes followed and cleared in sessions 5 and 6, and in session 7 the wearer called their
movement "really, really positive". Why old boxes stay with the other ways is not known. With them the camera helper is
also given fewer frame sets, 31 to 34 a second in place of 47 to 59. So it may be that the camera's pictures stand
still, and not SteamVR's pictures of the boxes. The records lean to SteamVR and do not decide it
([E124](../evidence/e124.md)). All three ways stay only as a request.

<a id="copies-in-turn-2027-01-01"></a>

### Copies on two panels in turn

`SIGHTCIRCUIT_PICTURES=copies-in-turn` (item L49) is for the flicker that the wearer saw with copies. A public report
says that a panel given copies disappears between them ([openvr
#772](https://github.com/ValveSoftware/openvr/issues/772)). Our reading of it: the panel is empty until SteamVR has loaded
the next one. **It has not run on the headset yet.**

1. The bridge makes two panels. Before anything is shown, both get a picture that is clear all over.
2. Both are shown at the same time. One is before the eyes and has the picture. The other, the spare one, stands as far
   behind the wearer's head and goes along with it.
3. Each new picture goes to the spare panel with `SetOverlayRaw`.
4. The bridge waits until SteamVR says that this picture is loaded (`VREvent_ImageLoaded`).
5. Then the panels change places: the new one comes before the eyes, and right after it the old one goes behind the head.
   For a moment both are in view.

- **The wait is bounded.** After 250 ms, or when the picture that is up reaches its deadline, the panels change places all
  the same. What is seen then, until the picture is loaded, is whatever SteamVR has in that panel. If SteamVR has never
  said that a picture is loaded, the wait is 60 ms. After five pictures in a row without its word the wait is 25 ms,
  until SteamVR says it again. So one word that never comes holds up one picture.
- **While it waits the bridge reads no input.** So a request to take the picture down can come later by that time, and by
  twice that time when one more picture is already on its way. A signal ends the wait at once, and nothing is shown after
  it.
- **Everything else is one panel's.** A take-down hides both. It counts as answered when SteamVR has answered for both. So
  do the end of a run and a refused call. The 100 seconds of a run with copies count too.
- **A picture costs one copy,** as with one panel. But one that is equal to the picture that is up, and is known to be
  loaded, is not copied again: it only gets its new deadline (`unchanged_not_sent`). With a new picture `ShowOverlay` is
  called only when a panel is not up.
- **Why behind the head.** In the first version (#223, #224) the spare panel stood in the same place as the other one, at
  0.4 % of its strength. A public report says that SteamVR on the Frame lets panels hide each other by how near they are,
  whatever order they are given ([SteamVR for Linux
  #1039](https://github.com/ValveSoftware/SteamVR-for-Linux/issues/1039)). Then a panel that is not to be seen could hide
  the one that is. Out of the view it cannot, whichever SteamVR draws first. Only for the moment of a change could a part
  of a box be missing. None of it has been seen on this headset.
- **Whether SteamVR loads a picture as quickly for a panel out of the view** is not known. The report's counts show when
  SteamVR said that it had (`loaded`, `load_mean_ms`, `not_loaded_in_time`). Whether the picture is there when the panel
  comes into the view, the wearer has to say.
- **Whether SteamVR calls a panel out of the view visible** is not known either. OpenVR's header says "visible to someone".
  If it does not, it never answers the show of the panel behind the head, nor the hide after it. Then a run can end with
  `overlay_visible_after_hide`, or its report can say `retirement_hide_unconfirmed`, although nothing is up. It is told by
  `api_visible_after_hide: false` beside `withdrawal_settled: false` in the `frame_expired` line. Copies to one panel do
  not have this: on the headset their hides were answered about 10 ms after the call ([E110](../evidence/e110.md),
  [E112](../evidence/e112.md)).

<a id="copies-in-room-2027-01-01"></a>

### Panels that stand in the room

`SIGHTCIRCUIT_PICTURES=copies-in-room` (item L50) is for boxes that stay on their things while the head turns. In every
other way the panel goes with the head: a box then stands where its thing was when the camera took the picture, and
comes after it. **It has not run on the headset.** It reads where the headset is and which way it points, which the
owner has [allowed](../poc-scope.md#the-heads-position-and-direction).

It is copies in turn with one step more:

1. The bridge asks SteamVR about every 5 ms where the headset is (`GetDeviceToAbsoluteTrackingPose`).
2. When a picture comes, the spare panel gets it behind the head, as above.
3. When it is loaded, the bridge looks up where the headset was when that camera frame was taken. It puts the panel in
   front of that place (`SetOverlayTransformAbsolute`), and the old one goes behind the head. A picture that is equal to the
   one that is up is not copied; the panel that shows it is moved.
4. That panel stays where it stands until the next picture. The head turns, and the box does not.

- **Nobody is told where the headset was.** The bridge keeps a little over a second of it in memory. It is in no line, no
  report and no file, and the Python side never has it. The report counts the pictures that were placed so
  (`placed_in_room`) and the others (`placed_with_head`).
- **If the place is not known, the picture goes with the head,** as in the other ways. That is so when there was no valid
  answer for a tenth of a second or longer around that moment, and for a moment after SteamVR set its origin anew. (A
  picture that is loading just then is placed by the old origin; the next one is not.)
- **The panel stands 2 m away, not 0.75 m,** and is larger by as much, so it looks the same size. That suits the things of
  a room: with one at 3 m both eyes see the box 0.6 degrees apart, and not 3.6, and a step to the side moves box and
  thing nearly alike. For things nearer than about 1.1 m it is worse than before: at 0.6 m it is 4.2 degrees, and not
  1.2. This is arithmetic, not an observation.
- **When the camera took a frame is a guess:** 30 ms before the helper was given it (`kCameraDelayMs`). A wrong guess
  shows while the head turns: at 60 degrees a second 20 ms make 1.2 degrees.
- **The boxes no longer run on with a turn of the head** ([how they move](box-panel.md#how-the-apps-boxes-move)): the
  panel does that for them. A picture that is up is still right after a turn, so it is not drawn again, and there are
  fewer pictures. How far everything has moved the app reads from the camera's picture or, when that cannot be read, from
  the things that it finds again. When it finds none again, as in a quick glance to the side, the picture that is up
  stays: it stands right. It goes when something new is to be shown, or when its things are given up after half a second.
- **What goes along with the wearer trails in a turn,** a cup in the hand for example: its box stands in the room until
  the next picture. With the head it is the other way round.

Worked out with a made-up room and a made-up head that looks around in it and turns about its neck, for the app's Snappy
at 8 looks a second. How far a box is from its thing, half of the time and nine tenths of the time, in degrees:

| The head | The panel goes with it | The panel stands in the room |
| --- | --- | --- |
| At rest (under 3 degrees a second) | 0.3 and 0.7 | 0.2 and 0.6 |
| Turns slowly | 0.9 and 1.2 | 0.4 and 0.8 |
| Turns quickly (over 30 degrees a second) | 6.9 and 10.5 | 0.4 and 1.2 |
| The same, with a guess that is 20 ms wrong | | 1.3 and 2.4 |
| Pictures a second | 12.5 | 8.2 |

<a id="copies-by-box-2027-01-02"></a>

### A panel for each box

`SIGHTCIRCUIT_PICTURES=copies-by-box` (item L51) is against the display driver's errors. They seem to go with the
number of copies, and the app ends its run at each. In every other way one panel holds all boxes: whenever one of them
moves or fades, a picture as large as the view is drawn and copied, a megabyte each time. But SteamVR can move a panel,
draw it out or make it fainter without a new picture. **It has not run on the headset.** It is for the app's box panel
alone.

1. Each of the five boxes there can be has two panels of its own. They stand in the room, as
   [above](#copies-in-room-2027-01-01), and it reads where the headset is for that. All ten are shown with the first box
   and hidden together. One that has nothing to show stands behind the wearer's head.
2. For each result, and up to 30 times a second while boxes glide, the app sends where every box is to be: a few numbers
   each, from back to front. The list is complete, so a box that is not in it is gone at once.
3. The bridge puts each box's panel there (`SetOverlayTransformAbsolute`), and tells SteamVR its width, its shape
   (`SetOverlayTexelAspect`) and its strength only when they have changed.
4. Only a box that would look different gets a new picture, as large as the box and its name. It goes to the panel of its
   two that is behind the head. The bridge goes on meanwhile: until SteamVR says that the picture is loaded, the old one
   stays where it stands. Then the two change places. The bounds are the same as above, and pictures that come while one
   is waited for do not make the wait longer.

A box gets a new picture when:

- it is new, or has another name;
- its number has changed and is two seconds old;
- it has become sure or unsure;
- its name moves to another side of it;
- another box reaches into it at another place than before, because its line is magenta there;
- its picture would have to be drawn out by more than a tenth, its letters too. Two pixels more or less are not drawn out
  at all: the picture is put where the middles agree. Otherwise a narrow box that trembles by one pixel would make its
  name, which can be seven times as wide, go to and fro by seven.

- **A box whose thing rests stays where it stands in the room** while that is right within two pixels, a quarter of a
  degree, at each of its corners, or while it is not known where the headset was. The app says that the thing rests and
  where its box belongs. The bridge alone knows where the headset was, so the bridge decides. Put in its place anew with
  every look, a box would tremble by as much as the looks differ.
- **No number in a report is worked out from where the headset was.** `placed_in_room` counts every box whose place was
  given while it was known where the headset was, whether it was put there anew or left standing: which of the two depends
  on the head's movement. How many pictures and places there were does differ with how much the camera's view changes, as in
  every way of sending pictures.
- **Where the camera's picture does not say how far the head has turned,** and nothing that was found again does, a box
  waits where it stands in the room until its thing is found again or given up. It fades as every other does that is
  missed. A new thing of the same name takes its box over and goes on with its strength.
- **Of two boxes that cover a part of the same, the one in front is nearer** at each corner of that part, by 1.5 % of the
  distance, and looks as large. A public report says that SteamVR on the Frame lets the nearer panel hide the other
  ([SteamVR for Linux #1039](https://github.com/ValveSoftware/SteamVR-for-Linux/issues/1039)); on the headset nobody has
  looked. If one of the two stays where it stands, a tenth of that is enough; if it is not that much, both get their
  places anew. A box that waits for its thing goes nearer or further away instead, and is as much smaller or larger: so it
  is seen as before. If that would have to be twice as far or half as near, or if it is not wholly before the wearer any
  more, it is taken out of view.
- **OpenVR's header says that panels are drawn by distance,** and not how that is measured. Measured by their middles, two
  boxes could be the other way round. Then the larger one's line runs over the smaller box, and not under it.
- **A name belongs to its box's picture.** Where it has no free place, or stays where it stood, the line or the name of a
  nearer box can run over it. On one panel all names lie over all lines. In made-up rooms that do not move that was so in
  3 scenes of 100, and in the photographs in 8 results of 100, over a tenth of the name at most.
- **A box that comes or goes** is less green while it is faint (`SetOverlayColor`), for the same reason as [its
  drawing](box-panel.md#the-apps-look).
- **A word that does not get through is made good.** If a frame is refused or comes too late, the next one has a picture
  for every box again. Until that one comes the bridge refuses every frame with a box that has none
  (`box_without_picture`), because a panel could show another name than the app believes. With that frame the old boxes
  go at once, and come again when their pictures are loaded. A box that only waited for its thing is dropped.
- **SteamVR's own windows lie behind the boxes,** by the same public report, wherever they stand. That would be so for
  every way of sending pictures. Nobody has looked at it on this headset.

For Snappy, in the same made-up room, and in 24 public photographs of rooms in which a view looks about:

| | One panel, with the head | One panel in the room | A panel for each box |
| --- | --- | --- | --- |
| Looking around: new pictures a second | 12.4 | 8.3 | 3.8 |
| The same in megabytes | 12.4 | 8.3 | 0.24 |
| At rest: pictures and megabytes a second | 4.2, 4.2 | 4.2, 4.2 | 1.6, 0.1 |
| In the photographs, where many boxes are large | | 9.2, 9.2 | 3.1, 1.0 |

Copies to one panel went to SteamVR 21 to 30 times a second in sessions 3 to 7. Whether the errors go with the number of
copies, with their size or with something else is not known.

### How shared pictures work

1. The bridge loads `libgbm.so.1`, a part of the graphics driver. It makes three linear buffers (`AB24`: R, G, B, A in
   memory) on the first render node in `/dev/dri` that opens.
2. It gives each buffer to SteamVR once (`IVRIPCResourceManagerClient::ImportDmabuf`) and asks SteamVR to keep it
   (`RefResource`). If SteamVR names the layouts it takes and linear is not among them, the bridge uses copies.
3. It writes a picture into the buffer that was written longest ago, through the driver's own mapping (`gbm_bo_map`),
   and names that buffer with `SetOverlayTexture`. It never writes into the buffer named last. It waits at most 4 ms for
   a buffer that is still in use, then takes the next one (`busy` counts these). A reader that leaves no mark on the
   buffer is not seen.
4. Before the `ready` line it names each buffer twice with an empty picture, while the panel is hidden, and waits 100 ms
   for SteamVR to object. Silence proves nothing: OpenVR's header names that event for copies and files only.
5. At the end it lets the buffers go after the overlay is destroyed and before it disconnects.

- A picture equal to the one that is up is not handed over again. Its frame counts as presented, with its own deadline.
- With `shared`, `ShowOverlay` is called only when the panel is not already up. With `shared-shown` every picture is
  named and shown, as copies are.
- Deadlines, hides, answers and the end of a run are the same for every way.

### When copies take over

The run goes on with copies if any step above fails, if no buffer is free (`buffers_busy`), or if SteamVR refuses a
shared picture or says that it could not read one (`VREvent_ImageFailed`). A `pictures_copied` line gives the reason. A
copy that is refused ends the run by name. So does one that SteamVR could not read, except in the first two seconds
after the change.

The final report has a `pictures` block:

| Field | Meaning |
| --- | --- |
| `asked`, `way` | The way asked for; the way in use at the end. Copies in turn are `copied` |
| `in_turn` | Whether copies went to two panels in turn. The `ready` line then has `pictures_in_turn` |
| `in_room`, `in_room_distance_m` | Whether the panels stood in the room, and how far from the headset. The `ready` line then has `pictures_in_room`. The size and distance in the `fixed_hud` block are then not what SteamVR was given |
| `placed_in_room`, `placed_with_head` | How many pictures got their place there, and how many went with the head. Equal ones count too. With a panel for each box: how many places |
| `by_box`, `boxes_placed` | Whether each box had a panel of its own, and how often one was given its place or its strength. The `ready` line then has `pictures_by_box` |
| `copied_px` | How many pixels all copies had together |
| `loaded`, `not_loaded_in_time` | With two panels: the copies that SteamVR said it had loaded, also later than it was waited for; and the pictures that were shown before it had said so |
| `load_mean_ms`, `load_max_ms` | How long it took until the bridge read that a copy was loaded |
| `not_shared_reason` | Why copies were used, also when Vulkan pictures were asked for. `not_asked_for` in a normal run |
| `shared`, `vulkan`, `copied`, `unchanged_not_sent` | How many pictures went each way; how many did not need to |
| `device` | With Vulkan pictures, the graphics driver's name |
| `busy` | How often a buffer was still in use |
| `call_mean_ms`, `call_max_ms`, `making_ms` | The time to hand one over; the time to make the buffers |
| `runtime_size_after_trial`, `runtime_size_at_end` | The size of the picture by SteamVR's word. Read only, judged by nothing. In session 5 it was 0x0 |

**The tests cannot show whether the wearer sees the right picture.** They use a pretend driver and a pretend SteamVR,
and check the calls and the bytes.

<a id="vulkan-pictures-2026-12-28"></a>

### Vulkan pictures

`SIGHTCIRCUIT_PICTURES=vulkan` makes each picture an ordinary Vulkan image of the bridge's own (item L46). **On the
headset old boxes stuck with it too,** in both runs of session 7, though every picture went this way and none was
refused ([E124](../evidence/e124.md)). The bridge keeps its image, and SteamVR's library in the bridge's process puts
its work on the bridge's queue ([Valve's page](https://github.com/ValveSoftware/openvr/wiki/Vulkan)). By common
description it copies the image there; neither OpenVR's header nor that page says so. On the headset its log named three
images of its own in each run.

With shared buffers nothing of ours waits for SteamVR's reading or tells it that a new picture is there. That this left
the old boxes in view was a guess. Session 7 speaks against it, because here SteamVR's library does that work itself.

Before anything is shown, the bridge:

1. asks SteamVR which Vulkan extensions it needs and which graphics device it uses;
2. loads `libvulkan.so.1`, and makes a device with exactly those extensions, one graphics queue, one upload buffer and
   three images. The driver's shader cache on the disk is off;
3. names each image twice with a clear picture, and waits 100 ms for SteamVR to object.

Then, for every picture, it uploads the bytes to the image named longest ago, waits for the upload, 50 ms at most, and
names the image with `SetOverlayTexture`. `ShowOverlay` follows. As with copies, every picture is given and shown, also
one that is up already.

- **Colours.** The images are `R8G8B8A8_SRGB`, named with `ColorSpace_Gamma`, the setting for copies too. Whether the
  colours equal those of the copies is still to be looked at on the headset.
- **If a step fails,** an upload takes too long, or SteamVR refuses an image or cannot read one, copies take over [as
  with shared pictures](#when-copies-take-over). From then on the 100 seconds of a run with copies count. A call that
  never returns is ended by the watchdog.
- **At the end** the overlay is destroyed and SteamVR is disconnected. Only then does the bridge wait for its queue, one
  second at most, and let everything go. If the queue does not come to rest, that is left to the end of the process.
- **The tests** use a pretend Vulkan library and a real driver that draws in software, always with a pretend SteamVR.
  How SteamVR's own library does it, and whether the wearer sees each picture, they do not show.

## Offline parts

These parts show nothing in the headset. The last two belong to the mirror route, which is a diagnostic now.

<a id="still-panel-for-l-d2-work-order-item-l7-2026-11-16"></a>

### Still panel

`sightcircuit/hud/still_panel.py` draws one public test picture at a layout's size and sends it to the validation bridge
five times a second. It rehearses the canary without a headset. The canary is the step that shows the wearer one opaque
public picture, to see whether the camera picks up what the headset shows.

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null   # the seed images, checksum-pinned
.venv-replay/bin/python -m sightcircuit.hud.still_panel --validate --seconds 120
```

That uses the edge strip's size. For the box panel:

```bash
.venv-replay/bin/python -m sightcircuit.hud.still_panel --layout head-fixed-box-panel-v1 --validate --seconds 120
```

- The only input is an image id of `evaluation/seed.json`, by default `darknet-horses`. The file is checked by
  SHA-256, and no pixels can be passed in. So this program cannot show anything from a camera.
- `--allow-device-output` is refused with exit code 2:
  `still_panel_real_output_retired_use_camera_hud_synthetic_picture`. So is `run_still_panel(validation_only=False)`.
- The report counts `updates_submitted`, `updates_acknowledged` and `updates_replaced`. `complete` is true only when all
  5 x seconds updates were acknowledged and the bridge closed cleanly. Only then is the exit code 0.
- The picture is opaque. On the box panel its bars are transparent, and it covers the middle of the view, about 62 degrees
  wide. That is why the wearer sits for this step.

In the headset this picture is shown only by `camera_hud --synthetic-picture`, under a one-run record:
[the canary's picture](../guides/camera-hud-steps.md#the-canary-by-window-l-d2-row-g8).

<a id="visibility-cycle-api-fallback-item-f2-2026-11-08"></a>

### Visibility cycle API (mirror route)

This is library code in `sightcircuit/overlay.py` for one hide and one show of the [fallback display](hud-fallback.md),
which was never built. Only `fallback_measure --validate` and tests use it. Its docstrings are the full reference.

- `OverlayClient.request_visibility` queues a request. `await_visibility` waits for its outcome, `visibility_outcome`
  reads it without waiting, and `cycle_lines` returns the bridge's lines.
- `OverlaySink.hide` and `OverlaySink.show` run one cycle on the sink's own client. Cycle numbers must rise, and each hide
  needs its show before the next hide.
- An outcome is `confirmed` only when SteamVR's event followed the request's own requested line and a returned line with
  `ok` true. **Without a confirmed hide the caller opens no window.**
- Otherwise `reason` says why: the returned line's reason, `visibility_event_missing`, `visibility_deadline`,
  `overlay_bridge_ended`, the client's error or `visibility_lines_out_of_order`.
- The deadline is 320 ms from queueing: 250 ms for the event, 20 ms for the input poll and 50 ms of margin. After a
  blocked write the bridge may confirm a hide that the sink has already given up. The sink's outcome counts.
- A write with a request goes out as frame, request, settings; any other as settings, frame. The settings change with the
  request, because the bridge treats each settings packet as a show or a hide.
- The newest 1,024 cycles are kept. `visibility_cycles_dropped` counts the others.

<a id="marker-mode-input-fallback-item-f3a-2026-11-08"></a>

### Marker mode input (mirror route)

`--validate-calibration-marker` reads visibility requests beside its timer, every 10 ms. They get the same lines as in the
stream. `MarkerClient.request_visibility` sends them.

- The marker's own timer ends the run. The end of the input ends only the reading.
- If the time is up before the marker is drawn, the run ends as `calibration_deadline_before_marker` or
  `calibration_submit_overran_deadline`, exit code 1.
- Any other packet ends the run: `marker_accepts_visibility_only`, exit code 1. Malformed input has the names listed under
  [packets](#packets).
- A request still open when the timer ends is reported missing.
- The marker report keeps two flags, `overlay_shown_event_seen` and `overlay_hidden_event_seen`.

## Source layout

The bridge is one program built from eight units and a shared header in `tools/`:

| File | Holds |
| --- | --- |
| `overlay_bridge.cpp` | The entry point: arguments, then connect, run, cleanup, report |
| `overlay_bridge_lifecycle.cpp` | Connecting, the watchdog's phases, the retirement |
| `overlay_bridge_boxes.cpp` | A panel for each box: where it stands, its next picture, and when its two panels change places |
| `overlay_bridge_pictures.cpp` | The buffers shared with SteamVR: making, handing over, writing, letting go |
| `overlay_bridge_rendering.cpp` | Settings and their limits, placement, upload, show and hide, the marker |
| `overlay_bridge_reporting.cpp` | Every JSON line and report field |
| `overlay_bridge_sensing.cpp` | The clock, reading packets, expiry, SteamVR's events, the view record |
| `overlay_bridge_vulkan.cpp` | The pictures as Vulkan images: the library, the device, the upload, letting go |
| `overlay_bridge.hpp` | The shared state and the declarations |
| `overlay_lifecycle.hpp`, `overlay_frame.hpp` | Helpers without OpenVR, tested on their own |

- Every shared value comes from the generated `hud_contract.hpp`. **Never type one by hand.**
- The list of units stands in three places that must agree: `scripts/build_openvr_tool.sh`, the CI job's `-Werror` check
  and `NATIVE_SOURCES` in `sightcircuit/runtime/manifest.py`. `tests/test_checkpoint_manifest.py` fails when they differ,
  or when no unit includes a pinned header.
- No pinned source may name `SetHeadsetView`: the bridge never changes the headset's view.

**Rebuilding on the headset** needs the owner's word. After it, write a new
[checkpoint manifest](hud-development.md#the-checkpoint-manifest), because the old one names the digest of the old
program (`bridge`). A cloud session never rebuilds or runs the headset's bridge.

## What is checked, and where

The tests run the real program against a stand-in for SteamVR's library, `tests/fixtures/fake_vrclient.cpp`. It shows
nothing. It logs the bridge's calls and can delay or fail them. **None of this is a headset measurement**; headset results
are in the evidence records named above.

| Test module | Covers |
| --- | --- |
| `tests/test_overlay_bridge.py` | Packets, modes, the OpenVR calls named, connect order, watchdog, marker input |
| `tests/test_hud_contract.py` | Packet layouts and limits, in Python and in the header |
| `tests/test_fixed_hud_runtime.py` | `--fixed-hud` with the edge strip: expiry, hides, ends, refusals, keepalive |
| `tests/test_box_panel_bridge.py` | The same suite on the box panel, and the panel's own cases |
| `tests/test_pictures_in_turn.py` | Copies on two panels in turn, and every test of `test_fixed_hud_runtime.py` again with them |
| `tests/test_box_panels.py` | A panel for each box: when one gets a new picture, its packet, and where its panels stand, in which order and for how long |
| `tests/test_shared_pictures.py` | Copies as the standard, and shared pictures with a pretend graphics driver |
| `tests/test_vulkan_pictures.py` | Vulkan pictures with a pretend Vulkan library |
| `tests/test_vulkan_pictures_driver.py` | Vulkan pictures with a real driver that draws in software |
| `tests/test_display_expiry.py` | The deadline on the validation bridge, and the Python gate |
| `tests/test_visibility_cycle.py`, `tests/test_still_panel.py` | The cycle API and the still panel |
