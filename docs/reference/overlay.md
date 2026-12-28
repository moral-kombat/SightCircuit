# Overlay bridge reference

Use the [replay panel guide](../vr-overlay.md) to build, launch and stop a panel.
This reference describes the native bridge and its transport; cloud validation
is separate from [device evidence](../status.md). The [current plan](../live-capture.md)
owns remaining device work.

## Presentation path

The native runtime owner uses `IVROverlay_028`. Python sends tightly packed
RGBA images resized to at most 512 × 512 over a bounded pipe; replay defaults
to a cap of 10 processed fps. In real output the bridge writes them into
buffers it shares with the runtime ([below](#shared-pictures-work-order-item-l42-2026-12-25)),
or hands over a copy of each where that cannot be done. A named
`SetOverlayTexture` or `SetOverlayRaw` error is runtime evidence, not proof of
general Frame compatibility.

## Connect order, output and watchdog (package K, 2026-11-04)

`--fixed-hud` is the bridge's one runtime mode and the one mode that shows anything; it joins an already
running SteamVR only. The replay stream's real output (`--stdin`), the marker's
(`--calibration-marker --seconds N --allow-calibration-output`) and the test panel are removed from the binary
(the third and second parts of L24): each, in every spelling, is an unknown mode, exit 64 before any OpenVR call,
and `--allow-calibration-output` is no longer an argument of any mode. Since 2026-11-29 only `--fixed-hud` is launched
from Python, by `camera_hud` under a one-run scope record: the stream client's real output
(`overlay_stream_real_output_retired`), the marker client's (`hud_marker_calibration_output_retired`) and
`replay_window --overlay` (`replay_window_overlay_retired`) are retired and refused by name before any process
exists, and the bridge's own test panel is removed (`--test-panel` is an unknown mode, exit 64, since the
second part of L24, after L23; owner decision, work-order item L24,
[scope](../poc-scope.md#architecture-decisions-2026-11-07)). The route guard in `tests/test_scope_record.py` (`route_violations`, held to its own mutations by `RouteGuardTests`) reads every Python file under `sightcircuit/` and `scripts/` and every shell script under `scripts/`. It fails when a Python file outside its lists spells a real-output mode (a str or bytes literal, a `+` of literals, or an f-string's literal text) or names the bridge (`DEFAULT_BRIDGE`, `BRIDGE`, `PINNED_BRIDGE`, `FIXED_HUD_MODE`, `VALIDATION_MODE`, `USE_BINARIES`, `PINNED_BINARIES`, or the binary's path); when, in a file that names the bridge or a mode, the number of direct calls changes of `subprocess`'s launchers, `os.exec*`, `os.spawn*`, `os.posix_spawn*`, `os.system`, `os.popen`, `asyncio`'s subprocesses, `pty.spawn` or the repository's own launchers (`supervise`, `supervise_owned`, `_supervise_owned`, `run_task`); when a class derives from the stream client or its subclasses outside `ObservedFrameClient` and `MarkerClient`; and when a shell line spells a mode, its stem or `--overlay`, builds a `--` option from a variable, or names the binary beyond the build's two lines. It does not catch a mode or path assembled at run time from non-literal pieces, or a client's `.binary` read, in a file that names neither; a launcher passed as a value, wrapped in `functools.partial` or loaded through `importlib`; a launcher or bridge name it does not list; or code outside those folders. (The read-only `--headset-view-record` mode
stops after the Background probe; see
[the prediction cross-check](../hud-qualification.md#geometric-prediction-cross-check-2026-11-04).)

1. `VR_Init` as `VRApplication_Background`. A Background client never starts a
   vrserver. If it fails, the bridge exits with one JSON report whose `error` is
   `vrserver_not_running:<VRInitError symbol>` and never attempts the Overlay
   connect.
2. Otherwise the probe is shut down and the bridge connects as
   `VRApplication_Overlay`, up to three attempts 250 ms and 500 ms apart. Each
   retry re-probes first; a server that went away ends the run as
   `vrserver_lost_before_overlay_connect:<symbol>`. A server that exits in the
   short window between a probe and the Overlay `VR_Init` can still be started
   by that call: the window is narrowed, not closed.

The final report's `connect` object records the probes, the probe result, the
Overlay attempts and their errors.

**Background-only opt-in (owner decision, 2026-11-04).** frame-passthrough-pip's
source says a Background client gets the full `IVROverlay`. If that holds on
Frame, step 2 is unnecessary. To test it, a runtime mode may end with
`--connect-as background`: the bridge then keeps the Background client as its
connection and never connects as Overlay (`connect.sequence` is
`background_only_opt_in`, `application_type` `VRApplication_Background`).
`--connect-as overlay` is the default and is refused, like `background`, by
the validation-only and view-record modes. The device check was to be a person-run
`--test-panel --seconds 10 --connect-as background` with the owner wearing the
headset, then the HUD, `SetOverlayRaw` and overlay-event checks listed below;
it never ran, and the test panel is removed from the bridge (L24). Until a Frame result exists the
Python clients keep the default. The validation-only modes make no OpenVR
call and carry no `connect` object.

The bridge keeps a duplicate of the real stdout for the JSON protocol and points
fd 1 at stderr before anything can load the SDK, so SDK output cannot corrupt a
report. A SIGALRM watchdog (6 s for the connect, 5 s for any one loop step,
re-armed per step, and for cleanup 3 s re-armed for each step of the paced
retirement) writes one prepared JSON error. The
connect budget is `kBridgeConnectBudgetSeconds` from the generated contract
header, and the Python clients' 8 s ready wait is derived from the same value
(`BRIDGE_READY_WAIT_SECONDS`), so the two move together
([pre-attempt review](hud-observation.md#pre-attempt-review-of-the-stops-before-a-marker-2026-11-07)). The watchdog
(`watchdog_expired:<phase>`, exit code 124, `cleanup_ok: false`) and calls
`_exit` without running cleanup. It sits beside `sightcircuit/runtime/guard.py`
and the Python client's bounded termination; it does not replace them. A torn
protocol line is terminated before the watchdog line, so the last line always
parses. The handler pattern is adapted from frame-testbench (MIT; see
[THIRD_PARTY](../../THIRD_PARTY.md#overlay-bridge-lifecycle)).

The connect order follows the idea in coah80/framecorder
[`src/openvr.rs` L11-L21](https://github.com/coah80/framecorder/blob/130840c871d3fa740fcf494f96ba046b29d76cf4/src/openvr.rs#L11-L21)
and Sippbox/frame-passthrough-pip
[`src/app/main.cpp` L94-L110](https://github.com/Sippbox/frame-passthrough-pip/blob/babae0b9d8f1a0955207bcca3d91c4db6e2474b2/src/app/main.cpp#L94-L110);
no code was copied. Upstream reports that a SteamVR server started outside its
launcher leaves the Frame black or stuck on passthrough. That is a third-party
claim, not SightCircuit evidence.

Cloud checks cover the no-server refusal in every mode (with and without
`--connect-as background`), the validation modes and scripted fakes of the
connect order, isolation and watchdog (`tests/test_overlay_bridge.py`);
[E84](../evidence/e084.md) records the later review and cloud/CI checks.
[E81](../evidence/e081.md) submitted 400 replay-panel frames on Frame without a
freeze, but used the old connect order and does not qualify the changed
lifecycle or HUD-size output. Still unverified on Frame: the HUD,
`SetOverlayRaw` and overlay events under the new connect order, and a
`SetOverlayRaw` soak past 300 calls at HUD size. Those device follow-ups need
their recorded approval (see [G6 risks](../live-capture.md#risks)).

## Transport and cloud verification

The binary protocol uses little-endian `FJO1`, a uint32 opcode, a uint32 payload
length, and a bounded payload. It is private to these two project components.
The opcodes, layouts and frame-side limit below are defined once in
`sightcircuit/hud/contract.py`, and the settings ranges in
`sightcircuit/overlay.py` (`PANEL_LIMITS`); the bridge reads both from the
generated [`tools/hud_contract.hpp`](../development.md#generated-hud-contract-header).
The ten- and three-second input timeouts are the bridge's own.

| Opcode | Payload |
| --- | --- |
| `1`: frame | uint32 width, uint32 height, tightly packed RGBA bytes; each side 1–512 |
| `2`: settings | five float32 values: width, distance, x, y, opacity; then uint32 visibility (0 or 1) |
| `3`: quit | Empty |
| `4`: expiring frame (validation-only) | uint64 absolute `CLOCK_MONOTONIC` nanosecond expiry, uint32 width/height, RGBA bytes |
| `5`: visibility request (fallback item F1, 2026-11-08) | uint32 cycle, uint32 visible (0 or 1); the stream modes and, since F3a, the [marker modes](#marker-mode-input-fallback-item-f3a-2026-11-08) answer with the timestamped lines `hide_requested`/`show_requested`, `hide_returned`/`show_returned`, `overlay_hidden`/`overlay_shown` and `visibility_event_missing`, each carrying `cycle` and `validation_only`, as [the fallback reference](hud-fallback.md#bridge-events) specifies; the return line names the call made and a request without its runtime event within `VISIBILITY_EVENT_BOUND_NS` (250 ms, a cloud default, unmeasured on the Frame), or superseded or ended first, gets one `visibility_event_missing` line. Encoded by `sightcircuit.overlay.visibility_packet`, sent and answered through the [visibility cycle API](#visibility-cycle-api-fallback-item-f2-2026-11-08) (F2) |
| `6`: observed frame ([`--fixed-hud`](#fixed-hud-mode-work-order-item-l7-2026-11-16) and `--validate-stdin` only; work-order item L7, 2026-11-16) | uint64 frame identity, uint64 `CLOCK_MONOTONIC` nanosecond observation time, uint64 absolute expiry, uint32 width/height, RGBA bytes; the bridge refuses an expiry later than the observation plus 1 s, an observation in the future, and an identity or observation older than the one already taken |

Settings ranges match the UI: width 0.25–1.5 m, distance 0.5–3 m, offsets −1–1 m,
opacity 0.2–1. Input rejects nonfinite values and malformed lengths. The sender
retains one pending image; a blocked native upload does not block the Qt thread
or build an unbounded frame queue. Settings heartbeat every second keeps paused
sessions alive. Input idles out after ten seconds, and partial packet reads time
out after three seconds; synchronous OpenVR calls are separate from these bounds.

`--validate-stdin` runs the same parser without initializing OpenVR. Reports
explicitly mark `validation_only: true`, `runtime_initialized: false` and zero
submitted frames. The offscreen integration test uses that mode to exercise the
Qt controls and real anonymous-pipe transport. It cannot validate rendering.

The synthetic pipeline uses opcode 4 and requires the bridge's
`frame_expiry_supported` handshake. Expiry is derived from source observation
time, capped at one second; already-expired arrivals are dropped. The native
loop checks it during every input wait (20 ms polling, subject to scheduling),
including partial-header/payload waits. Heartbeats change settings only; they
cannot extend the deadline or revive expired content. A fresh frame replaces
the previous expiry. `frame_expired` events and final presentation fields report
software state; `presentation_state_scope` explicitly disclaims headset evidence.
Expiry is separate from the three/ten-second transport timeouts.

Both Python and the bridge reject opcode 4 for real output. The one
real-output mode with expiry, [`--fixed-hud`](#fixed-hud-mode-work-order-item-l7-2026-11-16),
takes opcode 6 instead; its client refuses to start it
([camera HUD reference](camera-hud.md#the-observed-frame-client)). Existing replay opcode
1 and paused-replay behavior remain available under their existing
authorization. A stalled native process, blocked API call or stuck kernel I/O
can prevent timely expiry, and no real-time bound or headset hide result is
claimed.

```bash
bash scripts/build_overlay_bridge.sh
.venv-replay/bin/python -m unittest discover -s tests -v
```

With window dependencies and model fixtures installed, this covers valid and
malformed packets, named missing-runtime failure, signal/EOF cleanup, read
timeouts, channel order, resizing, Qt forwarding and the existing replay tests.

## Fixed-HUD mode (work-order item L7, 2026-11-16)

`sightcircuit-overlay-bridge --fixed-hud` is the one real-output mode in which
a frame carries a deadline and the bridge clears the tile itself when the
deadline passes. It exists for the
[camera display work order](../live-capture.md#camera-display-work-order-adopted-2026-11-16);
it is checked against a fake runtime in tests, has shown boxes on the Frame in
attended sessions since 2026-11-28 ([E108](../evidence/e108.md) to
[E123](../evidence/e123.md)), nothing of it accepted, and no gate changes.

| Rule | In `--fixed-hud` |
| --- | --- |
| Arguments | none, apart from `--layout ID` ([fixed layouts](#fixed-layouts-work-order-item-b3-2026-11-24)) and the trailing `--connect-as` every runtime mode takes; anything else is exit 64 before any connect |
| Geometry | without `--layout`, the `fixed-edge-hud-v1` placement and opacity (`kHud*` in the generated header), applied once at connect by `hud_settings()`; the final report's `fixed_hud` object records it with the configuration digest |
| Settings packet (opcode `2`) | refused: `fixed_hud_refuses_settings`, exit 1, the usual cleanup. Nothing on the pipe can move, resize or fade the tile |
| Frame without a deadline (opcode `1`), expiring frame of the validation layout (opcode `4`) | refused: `fixed_hud_requires_observed_frame` |
| Observed frame (opcode `6`) | accepted at exactly the layout's size, 320 × 128 without `--layout` (`fixed_hud_frame_size` otherwise) |
| Visibility request (opcode `5`) and stop (opcode `3`) | as in the stream modes; a show request cannot bring back an expired tile, because a show with no image presented is a `HideOverlay` call (`no_image`) |
| `ready` line | `frame_expiry_supported: true`, `observed_frames_supported: true` and `fixed_hud: true`; `layout_id` only when `--layout` was given; `pictures`, `shared`, `vulkan` or `copied` ([shared pictures](#shared-pictures-work-order-item-l42-2026-12-25), [Vulkan pictures](#vulkan-pictures-2026-12-28)); `pictures_copied_reason` when another way than copies was asked for and could not be used |

`frame_expiry_supported` and `observed_frames_supported` are true in
`--validate-stdin` and `--fixed-hud`, the two stream modes left, and the validation marker still takes the
visibility request alone. (The replay stream's real output, `--stdin`, which refused every frame with a deadline,
and the test panel, which read no input, are removed since L24; `observed_frames_fixed_hud_or_validation_only`,
the refusal only `--stdin` gave, is gone with it.)

### Fixed layouts (work-order item B3, 2026-11-24)

The mode has two fixed geometries, both from the generated contract header:
the strip and the [box panel](box-panel.md#the-bridge-and-the-panel-item-b3).
The layout is chosen on the command line, once, and nothing on the pipe can
change it. **Cloud-checked only**, on the fake runtime; the Frame's bridge
predates it. A caller in this repository starts real output with a layout
only under a one-run scope record that names that layout
([who may show it](box-panel.md#who-may-show-it)). The camera HUD stage
draws for either layout and `camera_hud --layout` names one
([two layouts](camera-hud.md#two-layouts-and-a-region-of-view-items-b5-and-l17)).

| Launch | Layout | Frame taken | Placement |
| --- | --- | --- | --- |
| `--fixed-hud` | `fixed-edge-hud-v1`, as before layouts existed: the same lines, report and error names, byte for byte | 320 × 128 | 0.32 m wide, 1.25 m ahead, `x` 0.55, `y` −0.35, opacity 1.0 |
| `--fixed-hud --layout fixed-edge-hud-v1` | the same, named | 320 × 128 | the same |
| `--fixed-hud --layout head-fixed-box-panel-v1` | the box panel | 512 × 512 (1,048,576 bytes, the largest frame a packet carries) | 0.9 m wide, 0.75 m ahead, centred, opacity 1.0 |
| `--validate-stdin --layout ID` | the layout's size rule, without a runtime | the layout's | none: validation places nothing |

`--layout` comes right after the mode, before a trailing `--connect-as`. An
unknown name is `unknown_layout`; `--layout` after any other mode, twice, or
without a name is the usual argument error. All are exit 64 before any
connect.

What a named layout changes, and it is all it changes:

- **The size rule.** A frame of another size ends the run before any upload:
  `frame_for_other_layout` when it is exactly another layout's size (its
  sender drew for the wrong one), `fixed_hud_frame_size` otherwise. A run
  without `--layout` keeps the one name it has always given,
  `fixed_hud_frame_size`.
- **The placement**, applied once at connect (`layout_settings`), within the
  panel limits every settings packet is held to (a `static_assert` in
  `overlay_frame.hpp`).
- **The lines that name it.** The `ready` line carries `layout_id`; the final
  report's `fixed_hud` block has the same fourteen keys for both layouts
  (`config_id`, `config_digest`, `width`, `height`, the placement as applied,
  the display-age and tolerance limits and the three refusals), with the
  layout's values. A validation run reports `validation_layout` (`config_id`,
  `config_digest`, `width`, `height`) and no `fixed_hud` block.

Everything else is the same code and does not read the layout: the packet
rule, the observed frame and its deadline, expiry with its hide, the
per-frame `frame_presented` and `frame_refused` lines, the visibility
requests, cleanup and the watchdogs. The layout is one process-wide value
(`pinned_layout` in `overlay_frame.hpp`) written while the arguments are
read and consulted by `check_frame_size`, the entry point and the report;
the sensing and lifecycle units do not mention it, which a test pins.

**Pixels and alpha.** A frame's bytes go to the overlay as they arrived,
four bytes a pixel, row 0 first, R, G, B, A. The bridge neither converts nor
flips them and makes no OpenVR call for the panel alone; with the overlay's
opacity at 1.0 the image's own alpha is the only transparency. What the
Frame's compositor does with that alpha, and which way up it shows row 0, is
[unproven](box-panel.md#row-direction-and-alpha).

**The megabyte.** One panel is 6.4 times the strip's bytes. On a cloud host
the deadline is still acted on within one poll (0 to 20 ms after it, for
either layout) while a panel is arriving,
and writing and handing one over takes about 1.6 ms; the pipe is left at its
default size. The figures, the machine and what they do not show are in the
[box panel reference](box-panel.md#the-megabyte-measured-in-the-cloud).

### The observed frame (opcode 6)

The mode's only frame says which frame it is and when its source was observed,
so that the bridge, not only the producer, bounds how long a picture may stay
up. `observed_ns` is the capture time on the host's `CLOCK_MONOTONIC` (the
clock of `Frame.observed_ns` and of every time the bridge reports);
`frame_id` increases with each new frame. The bridge judges each one when it
arrives (`FrameDeadline::judge` in `tools/overlay_frame.hpp`):

| Arrival | Result |
| --- | --- |
| `expires_ns` later than `observed_ns + MAX_DISPLAY_AGE_NS` (1 s), or not after `observed_ns` | the run ends: `invalid_frame_expiry` |
| `observed_ns` more than `OBSERVATION_FUTURE_TOLERANCE_NS` (10 ms, a cloud choice) ahead of the bridge's clock | the run ends: `frame_observed_in_future` |
| the identity already taken, with the same observation and deadline | a retransmission: ignored, counted in `frames_retransmitted`, nothing uploaded; before the deadline or after it |
| the identity already taken, with another observation or deadline | the run ends: `frame_identity_changed` |
| a lower identity, or an earlier observation, than the frame already taken | stale: refused, counted in `stale_frames_dropped` |
| its deadline already passed | expired on arrival: refused, counted in `stale_frames_dropped`, never uploaded; the tile presented keeps its own deadline |
| otherwise | uploaded and presented |

The bridge answers every observed frame with one line (work-order item L8):

- `frame_presented` once its pixels are presented: `frame_id`,
  `frame_observed_ns`, `deadline_ns`, `presented_ns` and `visible`. In real
  output `presented_ns` is read after the picture's call (`SetOverlayTexture`
  or `SetOverlayRaw`) and the show-or-hide call, if one was needed, have returned; it is the return of the runtime's calls, never a
  display time. `visible` is false when the tile was taken down by a hide
  request and waits for a show.
- `frame_refused` otherwise: `frame_id`, `frame_observed_ns`, `refused_ns`
  and `reason`, one of `stale`, `expired_on_arrival`, `retransmission` and
  `expired_before_show` (its deadline passed during the upload; the
  `frame_expired` line with that outcome precedes it).

The validation bridge writes the same lines and, for an observed frame
within its deadline, now answers a show request `ok` true (`call` `none`),
as it would have an image to show; frames of opcodes `1` and `4` get neither
line and are answered `no_image` as before.

A deadline is therefore renewed only by a frame with a newer identity, and
never beyond one second after what that frame says it observed. A producer
whose send loop outlives its detector, re-sending one observation under new
identities with the longest deadline it may claim, loses its tile one second
after that observation. What the bridge still cannot know is whether
`observed_ns` is true: a producer that stamps a stale picture with the current
time is believed. That rule (`observed_ns` is the source frame's capture time)
stays with the producer and its tests.

The validation bridge takes opcode `6` under the same rules, and still takes
opcode `4` exactly as before, bounded at one second from arrival; the
synthetic pipeline and its ledger are unchanged.
`sightcircuit.overlay.observed_frame_packet` encodes the packet and refuses
what the bridge would; `ObservedFrameClient` (L8) is its only sender.

### Expiry

- **At the deadline the bridge takes the tile down.** Every input wait polls
  for 20 ms at most, so a deadline is noticed within one poll period of
  passing whether or not anything arrives, including in the middle of a
  partial packet. `Overlay::withdraw()` then calls `HideOverlay` and asks
  `IsOverlayVisible`. It no longer calls `ClearOverlayTexture` mid-run (L23
  native review: no texture call microseconds after a hide while the
  runtime may still be using the buffer). Nothing is shown again without a
  fresh upload, and only the paced retirement clears the texture, so
  `texture_cleared` is now always false in a `frame_expired` line.
- **The withdrawal settles within a bound.** On the Frame (SteamVR 2.19.5,
  2026-11-28) the hide takes effect after it returns: `IsOverlayVisible`
  asked in the same instant still answered true, and the bridge then ended
  the run although the panel went. So the instant answer is kept but not
  judged. The withdrawal is settled when `IsOverlayVisible` reads false or
  `VREvent_OverlayHidden` is polled, within `kVisibilityEventBoundNs`
  (250 ms) after the hide returned. That is the bound the visibility path
  already gives the hidden event, and the allowance row G9 gives the hide
  after the deadline; no Frame measurement of the delay exists yet, and the
  first run's lines will give one. The input loop looks every 10 ms while
  it waits and keeps reading, except while a frame waits for the hide's
  answer (below). A frame that arrives meanwhile is not shown over the
  hide still unanswered: the bridge first awaits that hide's answer, until
  25 ms before the withdrawal's bound, so the withdrawal usually settles
  by its own answer. Only when the hide is still unanswered then does the
  frame end the wait (`settled_by` `next_frame`) and get shown; if the
  bridge's look at that point comes more than 25 ms late, the bound passes
  first and the run ends `overlay_visible_after_hide`, as for any
  withdrawal still unsettled at its bound. `next_frame` can also mean the
  next frame was uploaded but expired before it was shown. Both readings
  are watched for the whole bound, so one run records each.
- **No show over a hide still unanswered.** Before any packet that leads
  to a `ShowOverlay` (a frame while the panel is wanted visible, or a show
  request with a picture; never in validation, which calls nothing, nor
  for a settings packet, which the fixed HUD refuses), the bridge awaits
  the answer of every hide it called that is still outstanding: a
  take-down, a no-image hide, a withdrawal. It looks every 1 ms, in one
  wait of at most `kVisibilityEventBoundNs` (250 ms), or until 25 ms
  before a pending withdrawal's bound if that is earlier. At each look it
  also withdraws a shown tile whose deadline has passed and ends the run
  on a signal, with no show after it. The deadlines are judged again when
  the wait ends. So a show that follows a hide is made after that hide's
  answer, or after the bound, and a frame whose life ends during the wait
  is refused (`expired_on_arrival`) or withdrawn, never shown late. No
  hide the bridge decides on waits for an answer. Input is not read while
  a show waits, so a take-down, a stop packet, the client's final hide or
  a settings packet that arrives then is acted on when the wait ends:
  after the earlier hide's answer, within about 10 ms on the Frame (an
  upper bound: the bridge's next look, [E110](../evidence/e110.md),
  [E112](../evidence/e112.md)), and at most 250 ms for each wait it is
  queued behind when that hide stays unanswered (on the fake runtime about
  180 ms with a 200 ms hide lag and about 231 ms with a hide never
  answered, the packet sent 20 ms into the wait). Packets that each lead
  to a show wait one after another: on the fake runtime a take-down queued
  behind a show request and a frame that each waited for a hide never
  answered was acted on about 425 ms after it was sent, and with
  take-downs and show requests alternating every 5 ms at a 60 ms hide lag
  packets were held up to about 830 ms. A signal ends the wait at once
  (within about 2 ms on the fake runtime). The overlay's quit, closed and
  image-failed events polled during the wait are acted on when it ends. A
  take-down's hidden event polled during the wait is not reported as
  `overlay_hidden`: the show request then reports the take-down
  `visibility_event_missing`, as before the change. The reason for the
  wait: the OpenVR header promises no event for a hide that a show
  overtakes before it takes effect, and the fake runtime drops such a hide
  unanswered; the record below would then keep that hide at its front for
  good and never credit a later hide, and the run would end unconfirmed
  although the panel went (row L28). A hide still unanswered when a wait
  reaches its limit is marked waited out and not waited for again: the
  show is made as before, later frames are not held by it, each tile is
  withdrawn at its deadline, and the record still fails closed on that
  hide as before. A hide called after it is awaited in its own right;
  while the record stays stuck on the earlier hide, that wait runs the
  full bound even when the later hide was answered (about 250 ms for each
  later take-down or withdrawal followed by a show, on the fake runtime),
  and the run ends unconfirmed.
- **Only an answer that belongs to the hide settles it.** The bridge keeps
  every show and hide it called, in order, until the runtime answers it. A
  true reading answers the shows at the front of that record, a false
  reading the hides at the front, and an event the calls of its kind at
  the front, only when the front is of its kind (otherwise it answers no
  call). So no show is called over a hide still unanswered (above): a hide
  that nothing answers would stay at the front and starve every later
  answer. A reading that answers a call leaves that call's event owed,
  and the owed event is consumed when it comes, never counted for a later
  call. So a reading or an event left over from an earlier show or hide
  cannot settle a later hide. A reading that answers no call changes no
  state. After an event answers a call, readings answer nothing until one
  shows that answered state again: on the Frame the reading lags the event
  by hundreds of ms. A hidden answer to a hide also answers the hides called
  right after it with no show between (the client's take-down, then the
  retirement's hide). An event clears the owed events of the other kind,
  since events arrive in call order. A show or hide that changes nothing
  (the overlay already answered in that state, nothing outstanding) is
  answered at once. The withdrawal and the retirement each take one reading
  and one event poll at or after the bound before judging. A hide called when nothing was outstanding
  and the overlay was already answered hidden is recorded as
  `already_not_visible: true`: its own state, not a confirmation. A signal
  or a stop packet that arrives while a withdrawal waits gives the same
  outcome: the line is written once the bound has passed, and a panel still
  visible ends the run as `overlay_visible_after_hide`.
- **The record says when the tile went.** One `frame_expired` line per
  deadline: `deadline_ns`, `observed_ns` (when the bridge saw the deadline had
  passed), the frame's `frame_id` and `frame_observed_ns`, and in real output
  `outcome`, `hide_called_ns`, `hide_returned_ns`, `hide_ok` (with
  `hide_error`), `api_visible_after_hide` (the instant answer) and
  `texture_cleared` (false since the mid-run clear was removed). After a
  successful hide the line also carries what settled it: `api_hidden_ns` and
  `hidden_event_ns` with their `..._after_hide_ms`, `withdrawal_settled`,
  `already_not_visible`, `settled_by` (`api_reading`, `hidden_event`,
  `next_frame` or `already_not_visible`), `settle_bound_ms` and
  `settle_bound_from: hide_returned`. The two bounds are counted from
  different points. The bridge's 250 ms counts from the hide's return. The
  stop rule's 250 ms (`settled_after_deadline_ms`, with
  `settled_allowance_from: deadline`) counts from the frame's deadline, as
  row G9 is written. So a hidden event 240 ms after the hide passes the
  bridge but can fail the stop: with E108's 15.2 ms notice it is 255.2 ms
  after the deadline. The line is written
  once the withdrawal is settled or its bound has passed. The earliest the
  tile can be said to be down is the first of `api_hidden_ns` and
  `hidden_event_ns`; a device criterion should be read against that time,
  not `observed_ns`. A failed hide ends the run at once
  (`HideOverlay:<error>`). An overlay still visible when the bound passes
  ends the run after the line is written (`overlay_visible_after_hide`). In
  both cases cleanup hides, clears and destroys the overlay.
- **A late upload is never presented.** A frame is judged on arrival but its
  deadline is committed only once its pixels are presented. After
  `SetOverlayRaw` returns, both deadlines are read again before any
  `ShowOverlay`: if the new frame's has passed, it is not presented and is
  withdrawn with outcome `expired_before_show` (counted in
  `frames_expired_in_upload`). Its pixels are in the overlay from the
  upload's return until that withdrawal's hide, in the same loop pass, and
  can be seen in that time if the tile they replaced was up (about 0.08 ms on
  the fake runtime, measured in the review of #164; nothing is measured on a
  headset). If the tile
  it replaced outlived its own deadline during the upload, that expiry is
  recorded under that tile's deadline with outcome `replaced` and the time it
  was noticed.
- **End of input clears the tile.** Stop, end of file, a ten-second silence
  (`stdin_timeout`), SIGINT, SIGTERM, SIGQUIT, SIGHUP (a closed terminal's
  hang-up reaches the bridge in the foreground group) and the parent's death
  all end in the cleanup that hides, clears and destroys the overlay.
  SIGTSTP, SIGTTIN and SIGTTOU are ignored, so Ctrl-Z never leaves the
  bridge stopped with the tile up.
- **The retirement is paced.** On the Frame (2026-11-28) SteamVR's
  compositor died with SIGBUS in its render thread about 100 ms after a
  close that hid, cleared, destroyed and disconnected within 43
  microseconds. One crash and one survival cannot tell a race from a state
  left by the run's hide and show cycling, so every end of a session
  (`--fixed-hud`, the one runtime mode since L24 removed `--stdin` and the
  calibration marker's real output, which shared `Overlay::close`; the
  bound, a stop packet, end of input, a signal, an error, the parent's death)
  now runs the same sequence:
  1. `HideOverlay`, as fast as before: the acceptance rows time the hide.
  2. Wait for the runtime to say the overlay is hidden (`IsOverlayVisible`
     false or `VREvent_OverlayHidden`, up to 250 ms).
  3. Wait 250 ms, then `ClearOverlayTexture`.
  4. Wait 250 ms, then `DestroyOverlay`.
  5. Wait 250 ms, then `VR_Shutdown`.

  The settles are cloud choices, generous by the owner's allowance: about a
  second in all, each step inside its own re-armed cleanup alarm. A second signal
  does not shorten them. Nothing is uploaded or shown once the retirement
  has begun (`upload_after_retirement`, `show_or_hide_after_retirement`).
  The final report's `retirement_times` carries each step's called and
  returned time, `hide_confirmed_by` (`api_reading`, `hidden_event`,
  `already_not_visible` or null) and `hide_confirmed_after_ms`, both
  readings (`api_hidden_ns`, `hidden_event_ns` and their
  `..._after_hide_ms`), `already_not_visible`, and the settles waited. A
  retirement hide that nothing confirmed within the bound does not count as
  clean: `retirement_hide_confirmed: false`, `cleanup_ok: false`,
  `cleanup_failure_reason: retirement_hide_unconfirmed` and exit 1. An error
  that ended the run keeps its status and name. The client's
  `bridge_closed_cleanly` then gives `cleanup.bridge_ok` false, so the
  Frame manager asks the wearer. The cleanup alarm is re-armed for each
  step (`kRetireStepAlarmSeconds`, 3 s), so the deliberate settles never
  eat into a later step's allowance. The client waits up to 13 s for the
  bridge to exit after its stop (`BRIDGE_EXIT_SECONDS`, above four steps of
  3 s), and 4 s more after SIGTERM (`BRIDGE_TERMINATE_SECONDS`). The
  pinned OpenVR header says only that `ClearOverlayTexture` releases the
  overlay's texture set and that interface pointers are invalid after
  `VR_Shutdown`. It says nothing of how long the runtime may use the
  buffer behind `SetOverlayRaw`.
- **Each visibility request says when the runtime answered.** After every
  hide or show request the bridge reads `IsOverlayVisible` on each poll
  until it answers the requested state. It then writes one
  `visibility_api_reading` line (`hide`, `request_ns`, `api_turned_ns`,
  `api_turned_after_request_ms`, `outcome`: `turned`, `bound_passed`,
  `superseded` or `run_ended`), beside the existing `overlay_hidden` or
  `overlay_shown` event line. The client pairs each request with both. The
  camera and synthetic reports' `bridge.visibility_latency` then gives, per
  kind, the requests and the event's and the API reading's milliseconds
  after the request (count, minimum, median, maximum). It also counts the
  requests the next request settled before either came, and those neither
  answered within the 250 ms bound. A show answered `no_image` (nothing to
  show, so the bridge hid instead, as each scheduled pause's keepalive is)
  is counted as `answered_no_image` and kept out of those figures. Input
  that ends, or a signal or error that ends the run, with a request's event
  still pending still writes that request's `visibility_api_reading` line
  (`run_ended`). Counts and times only. SIGSTOP and SIGKILL cannot be answered:
  the tile then stays until the runtime drops a dead client's overlay
  (unverified on the Frame).

**Staying connected with nothing to show.** Settings are refused, so there is
no heartbeat, and ten seconds without a complete packet ends the bridge. A
producer with no labels to show sends a show request (opcode `5`, visible 1)
at least that often; every few seconds is ample. With nothing presented the
bridge answers `show_returned` with `ok` false and reason `no_image` (the
call it makes is `HideOverlay`), displays nothing, and leaves the tile free to
show when the next frame arrives. Each such request later counts one
`visibility_events_missing`, which is expected here. A hide request would
also keep the connection but leaves the tile hidden until a show request, so
it is the wrong keepalive.

**Limits.** The loop is one thread and OpenVR's calls are synchronous. While
`SetOverlayRaw` or `HideOverlay` is running nothing else happens: a tile that
is up stays up past its deadline for as long as the call takes, and when an
upload replaces a visible tile the new pixels may be on screen from the moment
the runtime swaps them until the bridge's hide, which follows the call's
return directly. What bounds this is the 5 s per-step watchdog, which ends the
process without cleanup (exit 124); whether the runtime then removes a dead
client's overlay on the Frame is not established. The records state the
overrun (`observed_ns` and `hide_returned_ns` against `deadline_ns`); they do
not prevent it. `frame_expired` reports calls and the runtime's own answer,
not what the headset displayed.

**Python stays the outer guard.** `OverlayClient` starts `--validate-stdin` and
nothing else (its real output, `--stdin`, is refused by name since L24,
`overlay_stream_real_output_retired`), and `submit_frame(expires_ns=...)` and
`freeze_settings` still refuse real output through `LIVE_HUD_OUTPUT`, whatever
a bridge reports. The mode's client, `ObservedFrameClient` (L8, the
[camera HUD reference](camera-hud.md#the-observed-frame-client)), starts the
validation bridge and refuses to start this mode through the same gate unless
a [one-run scope record](camera-hud.md#the-one-run-scope-record) verifies
(L10), which opens no gate. While its tile is
taken down that client's keepalive is a hide request, not the show described
above, so that it cannot bring back a tile that has not reached its deadline.

**The Frame's bridge.** The binary on the Frame predates this mode and rejects
`--fixed-hud` as an unknown mode (exit 64). Rebuilding it there
(`scripts/build_overlay_bridge.sh`) changes the checkpoint manifest's `bridge`
and `native_sources` digests and the contract digest the bridge reports, and
happens only inside an approved device step; a cloud session never rebuilds or
runs it.

**Cloud checks.** `tests/test_fixed_hud_runtime.py` runs the real binary in
`--fixed-hud` against `tests/fixtures/fake_vrclient.cpp`, a `vrclient.so` the
SDK's loader finds through `VR_PATHREG_OVERRIDE`. The fake displays nothing;
it logs the bridge's calls with their times and can delay or fail them. The
tests cover expiry with silent input and with a half-sent packet, a slow
upload with nothing up and with a tile up, a slow hide, a failing hide and an
overlay that stays visible, renewal attempts, retransmission and stale frames,
end of input and SIGTERM with a tile up, each refusal with its cleanup, and
the keepalive against the ten-second timeout. The dispatch fixture
(`tests/fixtures/overlay_dispatch_fixture.cpp`) runs the packet rule of each
mode and the deadline rule with a fake clock; `tests/test_overlay_bridge.py`
(`FixedHudModeTests`) pins that the units use those helpers alone and the set
of OpenVR calls the bridge names; `tests/test_display_expiry.py` times the
same rules on the validation bridge and checks the Python gate.
`tests/test_box_panel_bridge.py` runs the whole of
`tests/test_fixed_hud_runtime.py` a second time with the bridge launched on
the box panel's layout and a megabyte per tile, and adds the layout's own
cases (item B3). None of this is a Frame measurement.

## Still panel for L-D2 (work-order item L7, 2026-11-16)

Device step L-D2 shows a public picture at the HUD position and size,
re-submitted at 5 Hz for 120 s, while a camera recognition run checks that the
panel is not recognised. The replay window cannot present it: it needs a
decodable recording, runs a detector on it, starts at the default placement
(0.8 m wide, centred) and takes another placement only from its spin boxes.
`sightcircuit/hud/still_panel.py` is the smallest driver that can:

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null   # the seed images, checksum-pinned
.venv-replay/bin/python -m sightcircuit.hud.still_panel --validate --seconds 120
```

It letterboxes one image of `evaluation/seed.json` (default `darknet-horses`,
verified by SHA-256 before decoding) into the 320 × 128 tile and sends it
through `OverlayClient` as frames without a deadline, with the HUD placement
as the client's settings from its first packet. The only input is a seed image
id, to the command and to `run_still_panel` alike: the function builds the
tile itself, hashing and decoding the same bytes, and takes neither pixels nor
a source label from its caller, so it cannot show camera-derived content. `--validate` uses the validation bridge and displays
nothing, and is the only mode left. Real output is retired (work-order item
L21, owner decision of 2026-11-28): `--allow-device-output` is refused by
name (`still_panel_real_output_retired_use_camera_hud_synthetic_picture`,
exit 2), and so is `run_still_panel(validation_only=False)`, before any
client exists, so no command puts this picture in the headset outside a
one-run record. The JSON report counts `updates_submitted`,
`updates_acknowledged` (the bridge's `frames_received`) and
`updates_replaced`, and `complete` is true only when all 5 × seconds updates
were acknowledged and the bridge closed cleanly. Those are software counts,
not a picture anyone saw. `tests/test_still_panel.py` covers it.

`--layout` takes the contract's fixed layout ids. The default,
`fixed-edge-hud-v1`, is the strip and the command above unchanged. Since
2026-11-24 the box panel is the phase's display and L-D2 shows its panel at
the box panel's position and size:

```bash
.venv-replay/bin/python -m sightcircuit.hud.still_panel --layout head-fixed-box-panel-v1 --validate --seconds 120
```

The image is then letterboxed into the panel's 512 × 512 pixels and placed
where `BOX_PANEL_CONFIG` places the box panel (0.9 m wide at 0.75 m, centred);
the report's `geometry` names that layout, its digest, pixel size and
placement. The picture is fully opaque and the letterbox bars are transparent
(alpha 0, the panel's transparent pixel). The picture then covers the middle
of the wearer's view, about 62 degrees wide, and is opaque, so the step is run
seated.

In the headset the picture is shown only by `camera_hud --synthetic-picture`
(`sightcircuit/hud/synthetic_picture.py`), the synthetic rows' driver with
`seed_tile`'s panel tile as its picture: the same bytes, through the
observed-frame path at 5 Hz, each update with its one-second deadline, under
a one-run scope record for L-D2 that names the panel and with its own notice
([camera HUD guide](../guides/camera-hud.md#the-canarys-picture-step-l-d2-nothing-camera-derived-displayed)
has the staging and run commands). The stream mode carries no deadline, so
a frozen driver there left the picture up; the observed-frame path takes it
down by the bridge's own expiry about a second after the last update.

## Visibility cycle API (fallback item F2, 2026-11-08)

The Python side of one [fallback cycle](hud-fallback.md#bridge-events), in
`sightcircuit/overlay.py`; cloud-checked only, no device run. The client keeps
the bridge's lines and sends the requests; the sink turns them into a hide and
a show that block on their outcome. Nothing here changes the pipeline (F4) or
adds the stage (F5).

| Call | Does |
| --- | --- |
| `OverlayClient.request_visibility(cycle, visible, settings=None)` | Queues the opcode `5` request for the writer thread and returns a `VisibilityRequest` (`cycle`, `visible`, `requested_ns` on `time.monotonic_ns()`, `deadline_ns`). With `settings`, the client's settings change in the same step and are sent right after the request. `MarkerClient.request_visibility` (F3b) writes the request straight to the marker bridge instead (no writer thread, no settings: marker mode refuses a settings packet) and the calls below read its lines unchanged |
| `OverlayClient.await_visibility(request, deadline_ns=None)` | Blocks until the request's terminal line, the deadline (`request.deadline_ns` by default) or the bridge's end, and returns a `VisibilityOutcome`; it never raises for a failed request |
| `OverlayClient.visibility_outcome(cycle, visible)` | The same reading without blocking: `None` while the request is pending |
| `OverlayClient.cycle_lines(cycle)` | Every line the bridge wrote for the cycle, in arrival order; the newest 1,024 cycles are kept (`VISIBILITY_HISTORY_CYCLES`) and dropped cycles are counted in `visibility_cycles_dropped` |
| `transition_outcome(cycle, visible, lines, ended=None)` | The pure reading of a cycle's lines (below) |
| `OverlaySink.hide(cycle, deadline_ns=None)` | Starts a cycle on an owned client: sends the hide with the hidden placement and blocks for its outcome. Cycle numbers increase, and the previous cycle's show must have been requested |
| `OverlaySink.show(cycle, closes_ns, deadline_ns=None)` | Ends the cycle: waits until `closes_ns` (the admission window's close on the same clock, at most `MAX_DISPLAY_AGE_NS` ahead) has passed, sends the show with the visible placement and blocks for its outcome, so the bridge's `request_ns` is at or after `closes_ns` |
| `OverlaySink.cycle` | The current `FallbackCycle`: `cycle`, the `hide` and `show` outcomes, `hidden` (between the two requests) and `hidden_ns`, the confirmed hide's `observed_ns` from which the admission window opens, or `None`: no window this cycle |

A `VisibilityOutcome` is `confirmed` only when the runtime's event line
(`overlay_hidden` for a hide, `overlay_shown` for a show) followed the
request's own requested line and a returned line with `ok` true; `observed_ns`
is then the event's time in the bridge's `CLOCK_MONOTONIC`, the clock of
`Frame.observed_ns` on the same host. Otherwise `reason` names the failure:
the returned line's `reason` (`no_image`, or the call's error), the missing
line's name, `visibility_deadline`, `overlay_bridge_ended` or the client's
error, or `visibility_lines_out_of_order`. `terminal` names the line that ended
the request (`None` when none did) and `lines` are the request's own lines.
The bridge writes a hide's lines before the cycle's show lines and exactly one
terminal line per request, so a hide's lines end at the first show line and a
show's begin at `show_requested`; a missing line belongs to the request whose
lines it falls among, and a returned line with `ok` false ends the request here
even though the bridge still awaits, and later reports missing, its event. The
line names come from `VISIBILITY_HIDE_LINES`, `VISIBILITY_SHOW_LINES` and
`VISIBILITY_MISSING_LINE`, derived from `VISIBILITY_LINES` in the contract.

**Deadline.** `VISIBILITY_TERMINAL_DEADLINE_NS` is 320 ms from the moment a
request is queued: the bridge's `VISIBILITY_EVENT_BOUND_NS` (250 ms), plus one
of its 20 ms input polls (`BRIDGE_INPUT_POLL_NS`; the missing line is written
on the first poll at or after the bound, and `tests/test_visibility_cycle.py`
pins the period against the sensing unit's `poll(2)` call), plus a 50 ms
margin (`VISIBILITY_DEADLINE_MARGIN_NS`) for this side's pipe write, the
bridge's decode, the line's write, the reader's `readline` and the waiter's
wake-up. A cloud choice, **unmeasured on the Frame**; the hidden-event
delivery measurement (F3) replaces the bound it is built on. The deadline
passing is a failed request like a missing line: the caller opens no window.
The deadline counts from the moment the request is queued, not sent: a writer
blocked in a pipe write (bounded at 2 s) can let it lapse before the request
reaches the bridge, and the bridge may then perform and confirm that hide
after the sink has recorded `visibility_deadline`. The sink's recorded
outcome (`sink.cycle.hide`, `sink.cycle.show`) is the one that counts for the
cycle; `client.visibility_outcome` reads the queue as it stands and can
diverge from it after a deadline.

**Why the settings move with the request.** The bridge applies every settings
packet as a show or hide call (`configure()` ends in `visibility()`), and the
client heartbeats the settings every second, so a hide sent by opcode `5`
alone would be undone by the next heartbeat. The cycle API therefore changes
the settings' visibility with each request, and in a writer iteration that
carries a cycle request the order is the pending frame, then the cycle
requests, then the settings: a tile submitted before a show is presented
before it, the request's call is the transition the runtime's event answers,
and the heartbeat then repeats the cycle's state. An iteration without a
cycle request keeps the pre-F2 order, the settings and then the frame, so an
interactive hide on the replay window's client still lands before the frame
it shares an iteration with. While a cycle is hidden, `OverlaySink.submit` leaves the panel down
(`panel_visible` is false), so the tile submitted during the window is
presented by the show. A visibility change through the settings packet alone
remains the pre-F1 path: no cycle, no lines.

**Blocking, not callbacks.** The fallback stage (F5) is a sequential state
machine on the pipeline's own thread that needs the confirmed hidden time
before it opens the window; the client's reader thread already fills the
queue, so a bounded wait on a condition is the smallest consumer that is
correct, and `visibility_outcome` serves a caller that interleaves. Cloud
checks: `tests/test_visibility_cycle.py` against the validation bridge (every
hide ends missing, every show returns `no_image`, the heartbeat keeps a
cycle's hide, the show waits for `closes_ns`) and against a scripted fake for
the confirmed paths, the packet order, a bridge that never writes a terminal
line and one that ends mid-request. No runtime has produced an
`overlay_hidden` line; the confirmed path is exercised by the fake only.

## Marker mode input (fallback item F3a, 2026-11-08)

(Since 2026-11-29 the marker client starts the validation marker only, and since the third part of L24 the
bridge has no real marker mode: `--calibration-marker` is an unknown mode, exit 64. What follows is kept as the
record of F3a; it holds now for `--validate-calibration-marker` alone.)
The marker modes (`--calibration-marker`, `--validate-calibration-marker`)
read stdin for one packet kind only, the visibility request (opcode `5`), so
that the F3 device measurements can hide and show the one tile the device has
been approved to display, the calibration marker, with F1's lines and
counters; cloud-checked only, no device run. The rules, each pinned by
`tests/test_overlay_bridge.py` (`MarkerVisibilityLineTests`) and
`tests/test_hud_marker_check.py` against the validation marker:

- **The display timer stays the authority.** The marker is generated,
  submitted and sampled exactly as before; the loop then polls stdin for 10 ms
  at a time in place of its former 10 ms sleep, beside the runtime's events
  and the pending request's bound. A run that receives nothing has the same
  lines (`ready`, the final report), the same timer, the same report fields and
  the same cleanup as before F3a, plus `visibility_requests_received` and
  `visibility_events_missing`, both `0`. The observer and the marker command
  never write to the bridge's stdin, so their runs are these.
- **End of input never ends the run.** The marker client closes stdin as its
  stop request and the timer ignores it, as before; a null or closed stdin is
  the same. Only the polling stops.
- **Requests write the stream mode's lines.** A hide or show request writes
  `hide_requested`/`show_requested`, `hide_returned`/`show_returned`, then the
  event line or `visibility_event_missing` after `VISIBILITY_EVENT_BOUND_NS`,
  with the same fields, from the same reporting unit and through the one
  decoded-request path of the sensing unit (`Overlay::visibility_request`)
  that the stream loop uses. In validation the return line's `call` is `none`
  and a show returns `no_image`, as in `--validate-stdin`; in the runtime mode
  the hide is a `HideOverlay` call on the marker and the show a `ShowOverlay`
  call while the marker image is presented, the calls `visibility()` has
  always made. A request still pending when the timer ends is reported
  missing before the final report, so every request ends in exactly one
  terminal line here too.
- **Nothing else is accepted.** A frame, settings, stop or expiring-frame
  packet, or any other opcode, ends the run as `marker_accepts_visibility_only`
  through the invalid-packet path (exit code 1, the error report, the same
  cleanup); a bad magic, a wrong payload size, a visibility value above 1 or a
  packet cut off by end of input end it as `invalid_packet_magic`,
  `invalid_packet_size`, `invalid_visibility` or `truncated_packet`, as the
  stream loop names them. Before F3a the marker modes ignored stdin
  altogether; a stray packet is now a named stop, never an image and never a
  settings change (the marker's placement is fixed, as before).

The final marker report keeps `overlay_shown_event_seen` and
`overlay_hidden_event_seen` as the flags they were; an event with no pending
request is still only a flag. The contract header is unchanged: no new value
was needed. Two consequences worth knowing: a show request processed inside
the final poll window, at or after the display deadline, meets
`Overlay::visibility()`'s existing `calibration_deadline_before_show` and ends
the run with exit code 1 instead of a missing line (fail closed, the marker's
late-show rule; not reachable in validation, which makes no call); and a
marker binary run by hand from a terminal now ends `invalid_packet_magic`
after twelve bytes of keyboard input, which no documented procedure does. No `overlay_hidden` or `overlay_shown` line has been produced by
any runtime; in the cloud every request ends missing.

## Shared pictures (work-order item L42, 2026-12-25)

**Off unless asked for, since item L43, and not working on the Frame.** In
session 5 the Frame's runtime took these buffers and answered every call without
an error, and the wearer saw old boxes stay in front of them, where copies
followed and cleared ([E122](../evidence/e122.md)). In session 6 both repairs of
item L44, `shared` and `shared-shown`, left old boxes there too
([E123](../evidence/e123.md)). They stay only as a request, until
[item L46](../live-capture.md#the-running-program-2026-12-22) replaces them. So every picture goes as a copy
(`SetOverlayRaw`, then `ShowOverlay`), as before item L42, and nothing below is
made or tried, unless `SIGHTCIRCUIT_PICTURES` in the environment of the
command is `shared` or `shared-shown`. What follows describes that way; a third
one, `vulkan`, is [below](#vulkan-pictures-2026-12-28).

`SetOverlayRaw` gives the runtime a copy of every picture. Public reports of
other programs describe overlays updated so as flickering
([openvr #772](https://github.com/ValveSoftware/openvr/issues/772)), one of
them with both ways side by side in one headset: through `SetOverlayRaw` a
small panel flickered at 10 updates a second, through `SetOverlayTexture` it
did not ([d47 #1132](https://github.com/dseelinger/d47/issues/1132); another
headset, Windows). In session 4 the wearer saw the app's boxes flicker, and
in another run the memory free on the headset fell; neither is shown to be the
copies' doing ([E121](../evidence/e121.md)).

So in real output the bridge, when asked, makes three buffers of the panel's size once,
before anything is shown, and hands them to the runtime once:

1. `libgbm.so.1`, a part of the system's graphics driver, is loaded, not
   linked, and makes three linear buffers (`AB24`: R, G, B, A in memory) on the
   first render node in `/dev/dri` that opens.
2. Each is given to the runtime as a dma-buf
   (`IVRIPCResourceManagerClient::ImportDmabuf`) with the layout "linear", and
   the runtime is asked to keep it (`RefResource`). A runtime that names the
   layouts it takes (`GetDmabufModifiers`) and not this one gets copies.
3. A picture is written into the buffer written longest ago, through the
   graphics driver's own mapping (`gbm_bo_map` for writing, `gbm_bo_unmap`;
   item L44), and `SetOverlayTexture` names that buffer
   (`TextureType_SharedTextureHandle`). The mapping would wait for whoever
   still reads the buffer, without a bound, so the bridge looks first, for 4 ms
   a buffer at most, and passes over one still marked as in use to the next
   (`busy` counts these), but never to the one named last. A reader that leaves
   no fence on the buffer is not seen, so `busy` 0 does not show that nobody reads. If none is free, copies take over
   (`buffers_busy`).
4. Before the `ready` line each buffer is named twice with a picture that is
   clear all over, while the overlay is hidden, and 100 ms are left for the
   runtime to say that it cannot read one. The header names that event for
   copies and files only, so silence proves nothing.
5. At the end the runtime's handles and the buffers are let go after the
   overlay is destroyed and that has settled, before the disconnect.

With shared buffers a picture equal to the one that is up is not handed over
again; its frame is presented all the same, with its own deadline. And a
picture over one that is up, by the runtime's own answer just then, is not
followed by a `ShowOverlay` (with `shared-shown` both are done for every picture). Copies go exactly as they did before. The deadlines, the hide, the
acknowledgements and the retirement are the same for both ways.

If any of this fails, the run goes on with copies, and the `ready` line says so:
`pictures` is `shared` or `copied`. If the runtime refuses a shared picture
later, or says that it could not read one (`VREvent_ImageFailed`), copies take
over from that picture or the next, and a `pictures_copied` line gives the
reason. It may say so once for each: within two seconds of the change that ends
nothing. A copy that is refused ends the run by name, as before, and so does one
that the runtime could not read, after those two seconds. No answer of
the runtime's says that a picture is empty, upside down or in wrong colours, or
comes at all when the driver hangs. Without the request the reason is
`not_asked_for`. The final report's `pictures` block says which way
was in use at the end (`way`), why not the shared one (`not_shared_reason`), how many went
each way (`shared`, `copied`), how many needed no handing over
(`unchanged_not_sent`), what handing one over took (`call_mean_ms`,
`call_max_ms`), what making the buffers took (`making_ms`), and what size the
runtime says the overlay's picture has (`runtime_size_after_trial`,
`runtime_size_at_end`: readings, judged by nothing). **In a camera run the
Python client ends real output 100 seconds after the bridge said that the
pictures go as copies at the latest** (`COPIED_PICTURES_SECONDS`, from the
`ready` line or the `pictures_copied` line), as at the run's own bound. The
synthetic steps, five pictures a second, keep their own bounds alone.

On the Frame it has run three times. The first, before item L44, was for 100
seconds ([E122](../evidence/e122.md)): 1,222
pictures named, none refused, no buffer busy, no `VREvent_ImageFailed`, the
runtime's size of the overlay's picture 0x0, and old boxes in the wearer's view.
Until item L44 the bridge wrote each picture into the dma-buf's
own mapping, between that buffer's begin and end calls (`DMA_BUF_IOCTL_SYNC`).
Another program for the Frame, Frametop, describes the same three linear
buffers, imported once and named in turn, as its cure for the flicker of
`SetOverlayRaw`, and writes them through `gbm_bo_map` and `gbm_bo_unmap`
([its panel](https://github.com/Frametop/frametop/blob/main/screens/overlaypanel.h),
read in excerpts only). By the independent review's reading of the public driver
sources both ways reach the same memory on this kind of graphics chip. A runtime
that keeps what it once read of a buffer, or reads it again only at a show, would
look the same to the wearer. For the second
`SIGHTCIRCUIT_PICTURES=shared-shown` asks for the same buffers with every picture
named and followed by a `ShowOverlay`, as copies are (the report's
`asked` names the way asked for, also after a change to copies).

The other two were in session 6 ([E123](../evidence/e123.md)), written through the
driver's mapping: 100 seconds with `shared`, 1,312 pictures named, and 70 seconds
with `shared-shown`, 1,246 named and shown. None was refused, and by the wearer's
clicks old boxes stuck in front of them both times. So neither the way of writing
nor a missing show is the whole cause, by the coordinator's reading; why the
buffers show old pictures is not known. The tests drive the real binary against
a pretend driver and a pretend runtime (`tests/test_shared_pictures.py`), which
read each buffer when it is named: they show the calls and the bytes, and could
not show this.

## Vulkan pictures (2026-12-28)

`SIGHTCIRCUIT_PICTURES=vulkan` asks for a third way: each picture is an ordinary
Vulkan image of the bridge's own. **It has not run on the headset.** It is off
unless asked for, like the shared pictures.

With shared buffers nothing in this project waits for SteamVR's reading of a
buffer, or tells it that a new picture is in it. That this left the old boxes in
view is a guess, not proven. With `TextureType_Vulkan` the application keeps its
image, and SteamVR's own library in the application's process schedules its work
on the application's queue
([Valve's page](https://github.com/ValveSoftware/openvr/wiki/Vulkan)). By common
description it copies the image there into one that it shares with the
compositor; neither the header nor that page says so, or how the two are kept in step.

Before anything is shown the bridge

1. asks the runtime (`IVRCompositor`) which Vulkan extensions it needs and
   (`IVRSystem::GetOutputDevice`) which graphics device it uses. The header does
   not say that an overlay application may not have `IVRCompositor`; a runtime
   that withholds it gets copies;
2. loads `libvulkan.so.1` (never linked), and makes an instance and a device with
   exactly those extensions, one graphics queue, one buffer to upload from, and
   three images in the graphics chip's own layout (`OPTIMAL`), to be copied from,
   copied into and sampled. The graphics driver's shader cache on the disk is
   off, as in the camera helper;
3. names each image twice with a picture that is clear all over, and leaves
   100 ms for a complaint, as with shared buffers.

Then, for every picture, it writes the bytes into the buffer, uploads them to the
image named longest ago, waits until the upload has ended, 50 ms at most,
and names the image (`SetOverlayTexture`), which is then in the layout
`TRANSFER_SRC_OPTIMAL`, as Valve's page asks. A `ShowOverlay` follows. As with
copies, every picture is given and shown, also one that is up already. One
buffer is enough, since each upload is waited for before the next picture is
written. An upload into an image is ordered after what the runtime submitted for
it on the same queue; that there are three is a margin for a runtime that reads
one later. The bridge's one thread is the only one of its own to use the queue, so none does
while the runtime's call runs.

The images have the format `R8G8B8A8_SRGB` and are named with
`ColorSpace_Gamma`, the overlay's setting for copies too. Both say that the bytes
are what a display takes. Copying keeps the bytes under this format as under
`UNORM`; a runtime that read the image by its format alone would show it right
with this one and too bright with `UNORM`. Whether the colours equal those of
the copies on the headset is to be looked at there.

If any step fails, or an upload does not end in time, or the runtime refuses an image
or says that it cannot read one, copies take over as with shared buffers: before
the start the `ready` line says `copied` with `pictures_copied_reason`, later a
`pictures_copied` line comes. Then the 100 seconds of a run with copies
count. Calls into the driver or the runtime that never return are ended by the
watchdog, as before.

At the end the overlay is destroyed and that settles, SteamVR is disconnected
(`VR_Shutdown`), and only then, as the header asks, does the bridge wait for its
queue, one second at most, and let the images, the device and the instance go. If the queue
does not come to rest, they are left to the end of the process. What was made
before a step that failed goes at the same place.

The report's `pictures` block has `asked` and `way` `vulkan`, the number of
pictures given so (`vulkan`), the call times, which hold the upload and the runtime's call,
and the graphics driver's name (`device`); `not_shared_reason` says why not, for this way too.

The tests drive the real binary against a pretend `libvulkan`, which runs the
uploads late and notes what the specification forbids of what the bridge uses, and a pretend runtime
(`tests/test_vulkan_pictures.py`), and against a real driver that draws in
software (`tests/test_vulkan_pictures_driver.py`). In both the pretend runtime
copies each named image on the bridge's queue and gets the bytes sent, picture for
picture. How SteamVR's library does it, and whether the wearer sees each picture,
they do not show.

## Source layout

The bridge is one binary built from seven translation units in `tools/`
(work-order item E1, 2026-11-08; the pictures unit since item L42, the vulkan unit since 2026-12-28). The split moved code only: the modes, their
protocol lines, report fields, exit codes and error names are those of the
single-file bridge that the accepted device runs used ([E89](../evidence/e089.md),
[E90](../evidence/e090.md)), and the offline tests of every validation-only
mode and no-server refusal pass against the rebuilt binary unchanged.

| File | Unit | Holds |
| --- | --- | --- |
| `overlay_bridge.hpp` | shared header | the `Overlay` state (connection, handle, retirement, event flags, settings), the stop flag, the watchdog budgets, `Settings`, and the declarations of the other units |
| `overlay_bridge.cpp` | entry point | `main`: argument parsing (`--fixed-hud`, the validation modes, the marker renderer and the view record; every other mode is unknown, exit 64), and the connect, run, cleanup, report sequence |
| `overlay_bridge_lifecycle.cpp` | lifecycle | the stop signal, arming a watchdog phase, the Background-then-Overlay connect of `--fixed-hud` (`Overlay::init`), error names, and `Overlay::close` |
| `overlay_bridge_pictures.cpp` | pictures | the buffers shared with the runtime (`SharedPictures`): libgbm, the import, the writing and the letting go |
| `overlay_bridge_rendering.cpp` | rendering | settings decoding and bounds, `hud_settings`, `layout_settings` and `marker_settings`, the calibration marker, the upload (`SetOverlayTexture` or `SetOverlayRaw`), show and hide, and `--render-calibration-marker` |
| `overlay_bridge_reporting.cpp` | reporting | `emit` (the only JSON writer), the watchdog line, the usage text, the initial, marker, connect and final report fields, and the `ready`, `frame_*` and visibility lines |
| `overlay_bridge_vulkan.cpp` | vulkan | the pictures as Vulkan images (`VulkanPictures`): libvulkan, the device, the upload and the letting go |
| `overlay_bridge_sensing.cpp` | sensing | `monotonic_ns` (the clock every reported timestamp reads), the stdin protocol loop with its bounded reads and expiry poll, the decoded visibility request shared by both loops and the validation marker's stdin poll (`MarkerInput`), runtime event polling, the visibility queries and the read-only headset view record |

`overlay_lifecycle.hpp` (stdout isolation, the SIGALRM handler, the connect
order) and `overlay_frame.hpp` (packet decoding, each stream mode's packet rule, the fixed layouts and their size rule, the frame deadline, retirement) stay the OpenVR-free
helpers that the fixture tests compile on their own; every contract value still
comes from the generated `hud_contract.hpp`. The `Overlay` member functions are
defined in the unit that owns them, as the header notes beside each group.

`scripts/build_openvr_tool.sh` compiles exactly these seven units into
`artifacts/overlay-bridge/sightcircuit-overlay-bridge`, and the native CI job's
`-Werror` syntax check names the same seven. The checkpoint manifest pins the
units and every local header they include (`NATIVE_SOURCES` in
`sightcircuit/runtime/manifest.py`); `tests/test_checkpoint_manifest.py` fails
when the pin list, the build script's list and the CI line disagree, or when a
pinned header is included by no unit. A bridge rebuilt from the split sources
has a different binary digest from one built before it, so a manifest recorded
after the split differs from an earlier one in `bridge` and `native_sources`:
the expected checkout difference the device procedure records, not drift.

The source-text tests moved with the code: the panel-limit check reads the
rendering unit (`tests/test_overlay_bridge.py`), the connect-budget check
reads the shared header and every pinned source (`tests/test_hud_contract.py`),
and no pinned source may name `SetHeadsetView`. The fallback design's
[bridge events](hud-fallback.md#bridge-events) (item F1) land in the reporting
unit, with the opcode decoded in the sensing unit and the show and hide calls
in the rendering unit; the marker mode's input (item F3a) reuses that decoded
request, and `tests/test_overlay_bridge.py` pins that the two loops share it
and that the entry point writes no visibility line.
