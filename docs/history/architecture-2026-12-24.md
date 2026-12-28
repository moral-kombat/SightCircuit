<a id="architecture-and-roadmap"></a>

# Architecture

> Historical snapshot, kept word for word when the documentation was simplified on December 24, 2026.
> It holds the full reasoning, quoted answers and earlier plans; it is not a current work list or an approval.
> Use the [maintained page](../architecture.md) and [current work](../live-capture.md#current-work-order).

SightCircuit turns recorded or captured images into object names and boxes.
Input, detection and presentation are separate components, so they share a
recognition engine while retaining different operating limits.

Start here for the design. Use [development](../development.md) to build it,
[status](status-2026-12-24.md) for verified capabilities, and [current work](live-capture-2026-12-24.md)
for remaining work. A **head-relative** panel follows the wearer's view; a
**world-locked** label would stay attached to a location in the room.

## Current account

Generated from the current account in the status data, reviewed on 2026-12-28. Cloud tests and CI
runs exercise the path against stand-ins and say nothing about the headset; a result on a Steam Frame is
stated only where a device report in the [evidence catalog](../evidence/README.md#catalog) holds it.

- **Active input:** the left passthrough camera, read through the Arcturus SDK by the camera helper in bounded runs that save no image. The SteamVR mirror, the earlier input, is kept as a diagnostic route only.
- **Display:** boxes and names on the box panel, a transparent panel fixed in the middle of the view (layout `head-fixed-box-panel-v1`), drawn by the overlay bridge; each box expires one second after its camera frame (on the device, in a synthetic run, the runtime confirmed the withdrawal of an expired panel at a pause and the wearer did not see it go blank, E110; in a synthetic run with eight pauses the runtime confirmed each hide and the wearer, asked afterwards, picked "4 to 7 times" for how often the boxes disappeared, E112; asked with E112, the owner said every pause they saw was blank and they only lost count, which closes row L27 by the owner's word; in step L-D3 of the first acceptance sitting the bridge's hide returned about 11 ms after each of three deadlines, the runtime's reading confirmed each withdrawal, and the wearer answered that the panel went blank in each pause, E116; L-D3 again in the second acceptance sitting had the hide return about 10 to 11 ms after each deadline, in a run its card does not count, E117).
- **Last device outcome:** 2026-12-28, [E123](../evidence/e123.md), a device report: session 6 of the running program, on the owner's session click in the Frame manager's session. The app ran three times and nothing crashed or restarted. In the first run, 100 seconds, and in the second, ended by the wearer's Stop after 70, its box pictures went to SteamVR in shared buffers, in the two repaired ways of work-order item L44: every call succeeded, and by the wearer's clicks old boxes stuck in front of them both times. In the third, 100 seconds, each picture went as a copy: by their clicks the boxes followed and went away, and flickered quickly; "it was much better than the 2 tests", they typed. During that run the kernel reported two display errors (vblank timeout), the first since session 4, and by the session's page no further run was started. Why the shared buffers show old pictures, and whether copies cause such errors, is not known. Copies stay the standard way, and an ordinary Vulkan image is the next to be tried (item L46). The app opened from its icon (item L45) was not offered and has not run on a Frame. The runs count toward no acceptance row. Recorded from the Frame project manager's reports; nothing about the runs was verified from the cloud.
- **Open acceptance rows on the camera route:** G8, G9 and G10: none met or accepted. G9 has had two runs, each under its own record: step L-D3 in the first acceptance sitting on 2026-12-12 (E116), read for the sitting's stop rule only: whether the row is met is the owner's to accept with the sitting's record; and L-D3 again in the second sitting on 2026-12-20 (E117), which by that sitting's card is not counted, because the tracking service was killed in its step; G8 and G10 have had no acceptance run; the displayed runs of 2026-11-28 (E108, E109), of 2026-12-03 (E110) and of 2026-12-06 (E112) count toward no row, nor do that day's camera checks and positions run (E113, E114), the preparation sitting of 2026-12-07 (E115), the run ended by Stop of 2026-12-12 (E116), the camera checks of 2026-12-20 (E117), the camera check and the four camera-boxes runs of session 1 on 2026-12-22 (E118), the camera check and the six runs of the app in session 2 on 2026-12-24 (E119), the app's one run in session 3 the same day (E120), the camera check and the two runs of the app in session 4 on 2026-12-25 (E121), its two runs in session 5 on 2026-12-26 UTC (E122) or its three in session 6 on 2026-12-28 (E123): by the work order the runs of the running program and its checks count toward no row ([acceptance gates](live-capture-2026-12-24.md#edge-hud-acceptance-gates)). Every production gate is closed.
- **Stopped:** camera runs and every displayed step, with or without the camera, since 2026-11-28, until the owner reopens them. The teardown check (30 seconds of synthetic boxes, no camera) ran on 2026-12-03 (E110). On 2026-12-04 the owner reopened three runs and nothing else: the two camera checks after the platform updates (camera on, nothing displayed) and one synthetic run of 110 seconds with eight pauses to observe whether a hidden panel leaves the wearer's view (no camera). On 2026-12-06 the owner reopened, for one acceptance sitting of stable version 1, the five displayed steps and a short synthetic run ended by the window's Stop, each under its own one-run record and on the owner's word at the time, the four camera steps only once the camera provider is back and the two camera checks are done; and approved one guided positions run that displays nothing, in the sitting of the two camera checks and after both, on the owner's word at the time; a change in passthrough during a run or its watch, or a crash, stops them again, and no gate opens. By the Frame project manager's reports, recorded since: the pause observation ran on 2026-12-06 (E112); the camera provider came back that day when the owner opened the Arcturus application (E111); the two camera checks then ran (E113), and after them the positions run (E114); row L27 is closed by the owner's word on E112; by the owner's answers to decisions 9 and 12 a preparation sitting with nothing displayed comes first (one update and rebuild with the bridge's fix, the two camera checks on the new build, a positions run through the picture's full height and a camera check at the canary's monitor, each run on the owner's word at the time), and the acceptance sitting's card goes to the Frame manager only after it (work order); the preparation sitting ran on 2026-12-07 (E115), each run on the owner's clicked word, and by its positions run the acceptance sitting uses the drafted region. On 2026-12-11 the owner split the acceptance sitting in two and reopened the four camera steps for the second sitting; the first sitting ran on 2026-12-12 (E116), L-D3 and the run ended by Stop, each on the owner's clicked word. After it the headset's tracking service was killed and restarted twice with no SightCircuit process running, which by the sitting's card (a crash or a restart at any point of a sitting) stopped the camera track and every displayed step again from 2026-12-12 11:52 EST. The owner reopened them the same day for the second sitting and nothing else: first the two short camera checks, each on the owner's click, then L-D3 again under a new record, then L-D2, B4, L-D4 and L-D5, in one sitting with long pauses, each run on the owner's clicked word at the time; a change in passthrough during a run or its watch, or a crash, stops them again, and no gate opens. The second sitting's card was issued on 2026-12-13 and replaced on 2026-12-20 UTC by a shorter one, on the owner's answers to a dialog on which checks to drop and their click to use it. The second sitting began on 2026-12-20 (E117): the 10-second camera check ran twice and L-D3 again, each on the owner's clicked word; about 80 seconds after L-D3's run, in its window's watch, the tracking service was killed a third time, which by the card ended the sitting before L-D2 and stopped the camera track and every displayed step again from 2026-12-20 17:41 EST. They were not reopened until the session click of 2026-12-22 (below). The owner chose that day to update SteamOS and the Arcturus application. On 2026-12-22, on the owner's typed direction and clicked answers of that day, the coordinator made the running program the route in place of the acceptance sitting (work order): the next session with the headset was planned to go straight to live camera boxes in runs of at most 100 seconds, if the owner clicks for it at the session's start in the Frame manager's session, and that click is also what reopens the camera track and the displayed steps, for that one session with the headset only; a kill of the headset's tracking service then ends the run in progress, if there is one, and that run, or the run in whose watch the kill came, is discarded, the session going on once the owner clicks that the view looks normal, while a crash of SteamVR's compositor or server or any other unexplained change of the view stops them again; and the owner allowed runs of up to 30 minutes ended by the wearer, through the step `LIVE` (work-order item L32, in the running program's table). Until a session's click they stay stopped, and no gate opens. The owner gave that click on 2026-12-22 in the Frame manager's session, by the Frame manager's report (E118): it reopened the camera track and the displayed steps for that one session with the headset, and session 1 ran, a 10-second camera check and four camera-boxes runs. They were stopped again from that session's end (23:40 UTC that day). The owner gave the next session's click on 2026-12-24 at about 04:09 UTC, by the Frame manager's report (E119), and session 2 ran, a 10-second camera check and six runs of the app. They were stopped again from that session's end (04:40 UTC that day). The owner gave the next click the same day at about 23:34 UTC, by the Frame manager's report (E120), and session 3 ran, one run of the app. They were stopped again from that session's end (by 23:41 UTC that day). The owner gave the next click on 2026-12-25 at about 21:01 UTC, by the Frame manager's report (E121), and session 4 ran, a 10-second camera check and two runs of the app. SteamVR's compositor was killed at 21:20:23 UTC that day, which ended the session. The owner gave the next click on a page that named that crash, on 2026-12-25 at about 23:50 UTC and, after they had restarted the headset, again on 2026-12-26 at about 06:09 UTC, by the Frame manager's report (E122), and session 5 ran, two runs of the app. They were stopped again from that session's end (06:20 UTC that day). The owner gave the next click on 2026-12-28 at 05:36 UTC, on a question that named a crash of SteamVR on 2026-12-26 while the headset was shutting down, by the Frame manager's report (E123), and session 6 ran, three runs of the app. They are stopped again since the end of its last window (about 05:48 UTC that day), until the owner's click for the next one, in the Frame manager's session; no gate opens. Preparation that opens no camera and shows nothing is not stopped.
- **Current approvals and next steps:** the [work order](live-capture-2026-12-24.md#current-work-order).

## Frame processing

Solid arrows below show implemented paths. The live input is the Arcturus SDK
camera; the SteamVR mirror is the earlier input, kept as a diagnostic route.
Displaying camera results in the headset is gated: it runs only under a
one-run record for a device step, and the production gates remain closed.

```mermaid
flowchart LR
    Camera[Arcturus SDK camera] --> Helper[Camera helper: bounded export, no image saved]
    Helper --> CameraSource[CameraHelperSource: latest frame]
    CameraSource --> Engine[Shared Pipeline and detector]
    Engine --> Stage[camera_hud stage: boxes and names, each expiring 1 s after its frame]
    Stage --> BoxPanel[Overlay bridge: the head-fixed box panel, under a one-run record only]
    Recording[Recorded video] --> Replay[ReplaySource: every-frame or paced replay]
    Replay --> Engine
    Engine --> Window[Replay: annotated Qt window]
    Window --> Panel[Optional head-relative VR panel]
    Mirror[SteamVR mirror, diagnostic] --> Bounded[Bounded MirrorSource: latest input]
    Bounded --> Engine
    Engine --> Report[Mirror: report and optional still after capture]
```

`FrameSource` supplies owned images and source metadata. `Pipeline` converts
pixels, calls the selected `Detector`, and sends matching results to a `Sink`.
Camera recognition, replay and bounded mirror recognition share this engine.
The fixed edge HUD of the mirror route masked its reserved image region before
resizing or inference. That the camera images the room before the headset
composes its own output is a review's statement, not device evidence;
acceptance row G8 is to show it on the device.

A result always belongs to its original frame. Latest-only processing keeps
one pending input and replaces old input when inference is slower than capture.
Observation time records when the application read a frame; it is not a camera
exposure timestamp. See the [pipeline reference](../development.md#python-package-and-pipeline)
for interfaces and module layout.

<a id="fixed-edge-hud-decision"></a>

## Fixed edge HUD decision (superseded)

Until 2026-11-24 the proof of concept's display was up to three object names
and approximate direction arrows in a fixed, head-relative tile at the
lower-right edge of the view, with no scene video or world-space labels. On
that date the box panel replaced it ([scope decision](poc-scope-2026-12-24.md)). This
section is kept as the mirror route's design: the strip stays in the code as
the names-only fallback and a diagnostic, with no acceptance run of its own,
and `camera_hud --camera` still draws it when no `--layout` is named (its
default).

The mirror includes our VR output, so the detector must not see the HUD's own
pixels. Before resizing, the HUD stage masks the full footprint, its margin,
and every qualified eye copy at native resolution. It then fills that region
from surrounding scene pixels. The covered region is a blind region where
objects cannot be reliably presented.

The mapping binds the source, session, runtime, tracking origin, image format
and HUD configuration. Changed or expired context stops inference and output;
stale content expires from its original frame time, independently of inference.
Only synthetic calibrations are accepted today. Real mirror input with the HUD,
hardware mapping and real expiring HUD output remain closed in code.

The [qualification design](../hud-qualification.md) explains the missing device
evidence. Current [HUD runtime](../reference/hud-runtime.md),
[candidate records](../reference/hud-candidates.md), [session identity](../reference/hud-session.md)
and [observation tools](hud-observation-2026-12-24.md) have separate references.
A clean marker observation is still **unqualified**: it cannot establish eye
identity, hidden copies or feedback exclusion by itself.

## Recognition implementation and model replacement

MobileNet-SSD is the default CPU detector. YOLOX-Nano, implemented beside it,
names things in the app (step `LIVE`), by the owner's choice of 2026-12-24.
Models preserve their own labels; evaluation maps them to common names when
appropriate. Neither model has a rug class. A successful command or a single
detected object does not establish broad detection accuracy.

The [detection reference](../reference/detection.md) documents preprocessing,
coordinates, the detector interface and the model-replacement procedure.

### Candidate models

See [implemented models and later candidates](../reference/detection.md#candidate-models).

### Replacement procedure

See [adding and evaluating a detector](../reference/detection.md#replacement-procedure).
Keep representative Frame evaluation separate from the public regression set.

## Camera backend boundary

The live input is the left passthrough camera, read through the Arcturus SDK
by the camera helper in bounded runs: a time and frame limit, an export of
frames to the parent process, no image saved, and, under the presence watch
that every camera display run must hold, the run stopped when the headset
comes off. The [camera recognition guide](../guides/camera-recognize.md)
and the [camera HUD guide](camera-hud-guide-2026-12-24.md) describe its runs; what has
run on the Frame is in [status](status-2026-12-24.md). The earlier input, a bounded read
from the SteamVR composited mirror, is kept as a diagnostic route: it can
include our own output, which is why the mirror route needed a qualified
footprint mask and feedback validation.

The capture-provider track, a separate route from the SDK camera, is deferred
and paused. Its experimental provider
allows metadata inspection only; no synchronized ownership contract permits
pixel reads. A future provider must expose an owned copy through a supported
frame lease or a verified synchronized compositor access window. It is not a
prerequisite for the camera display path. See the [camera reference](../steam-frame-camera.md)
and [provider research](live-capture-2026-12-24.md#producer-synchronization-review-and-next-checkpoint).

## Presentation and spatial labels

The camera display draws boxes and names on the box panel, a transparent
panel fixed in the middle of the view, through a separate OpenVR bridge
process; each box expires one second after its camera frame, and the panel
is taken down at the end of every run. The replay window receives completed
annotated frames from a worker. The Qt thread owns its displayed image, and an
optional sink sends that same result to the bridge. The replay panel follows
the headset and can be positioned through the [overlay controls](../vr-overlay.md).

World-locked labels would require calibrated camera geometry, depth and a
headset pose aligned to the frame's timebase. A 2D box supplies none of those.
They remain deferred until the box panel's proof of concept is accepted
(rows G8 to G10), as the scope decision of 2026-11-24 records.

## Optional offline Gaussian splats

Gaussian splats reconstruct scene appearance from recordings; they do not
replace object detection. Reconstruction and headset viewing remain a separate,
unvalidated future experiment. The [camera reference](../steam-frame-camera.md#calibration-spatial-labels-and-gaussian-splats)
retains the researched recording workflow.

## Planned structure (2026-11-07)

The [architecture decisions of 2026-11-07](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)
shape the next changes. This section separates what the checkout implements
today from what the plan adds. Nothing below is implemented unless it says so,
and every production gate stays closed until its acceptance row passes.

### Supervision and lifecycle

Child supervision and signal handling existed in six places: the runtime
guard (the only one that reaps a whole process group), the bounded worker in
`runtime/process.py`, the agent runner, the paused capture supervisor, the
overlay client and the shared-memory check. They differ in grace periods, in
whether a signal raises or is recorded, and in how an inherited ignored signal
is treated. The plan replaces them with one primitive in `sightcircuit/runtime`,
seeded from the guard: owned-session spawning, a hold-and-arm protocol around
process start, group termination with reaping, deadline-based cleanup verdicts,
a declared policy for inherited signal dispositions, progress streaming and one
report block. **Implemented so far:** the primitive itself,
[`runtime/supervision.py`](../reference/pipeline.md#the-supervision-primitive),
and the guard on it (work-order item B3), with an arm handshake that closes
the window in which a cancellation reached a worker before its handlers were
installed; the agent runner on it (B4: its raise-mode signal policy with an
inherited ignore honoured, and the primitive's group termination with reaping,
the runner being its tasks' subreaper), and the agent package as its own
checkpoint-manifest group (decision D7); the mirror launcher's worker and the
synthetic run's progress streaming on it, so `runtime/process.py` is retired
(B5). Adoption by the paused capture supervisor remains planned (B6).

### Native bridge

The bridge carried connection lifecycle, overlay rendering, the marker,
context sensing, a watchdog and report assembly in one source file,
`tools/overlay_bridge.cpp`. It may end itself on its watchdog or on parent
death; the Python side owns escalation and the cleanup verdict. **Implemented
on 2026-11-08 (item E1):** the source is split into lifecycle, rendering,
reporting and sensing units behind one shared header, with `main` left in the
original file, and the source-text tests and manifest pins moved with the code
([source layout](../reference/overlay.md#source-layout)); the behaviour, lines and
report fields are unchanged and were compared offline against the single-file
build. The tracking reporter is still to be integrated behind its flag (A9).
Without the flag the bridge makes no new OpenVR call.

### Approval tiers

The [gate table](../../sightcircuit/gates.py) has four production gates, all
closed: since work-order item L10 (2026-11-16) camera input is a gate of its
own, and on the camera route the diagnostic tier is a
[one-run scope record](camera-hud-reference-2026-12-24.md#the-one-run-scope-record)
checked at the two permission sites, not a second table. The 2026-11-07 plan
for the mirror route, which follows and was not implemented, adds a second, equally closed table for a diagnostic tier: a
scope record issued only by a factory, bound to the checkpoint manifest, the
mapping record and model digests, with an absolute deadline and a consumed run
identifier. Each gated call site then permits a use when its synthetic
condition holds or a valid scope permits that gate. The diagnostic tier's mask
is the union of every observed marker copy plus the margin, so eye identity is
not required for the acceptance run; the capture layout must still be declared.
Two record changes come first: the calibration record must carry the mirror's
native format metadata, which until record version 2 made every real mirror
frame unrepresentable (implemented on 2026-11-07, item A6;
[record versions](../reference/hud-candidates.md#record-versions)), and the
candidate conversion needs the tracking tokens the reporter supplies. The
rest is a design; no diagnostic command exists.

### Commands and packaging

Implemented on 2026-11-07 (P1, P2): one hashed lock per requirement set,
installed by the setup scripts; the bodies of the active commands (ten at P2,
the box-annotation window `annotate_boxes` since C3b and the guard's
enforcement matrix `agent_enforcement_check` since B10, the fallback measurement `fallback_measure` since F3b, the camera recognition `camera_recognize` since S7 and the gated camera HUD `camera_hud` since L9, so fifteen; the guided recognition window `camera_guide` since 2026-11-19, so sixteen; the check of the app's boxes `box_check` since L38, 2026-12-24, so seventeen) in `sightcircuit/commands/`, each `scripts/<name>.py` a thin wrapper that is the
body module when imported and runs it when executed, and a `sightcircuit-<name>`
console entry point per command. The two commands that re-spawn a worker do so
by their own file path, the validators keep resolving by dotted name under
`sightcircuit`, and the checkpoint manifest pins the wrappers by name and the
bodies as package modules ([details](../development.md#commands-and-entry-points-2026-11-07)).

### Operations tooling

`sightcircuit/agent` (guard, runner, tasks) and the installer run tasks on the
Frame. They are outside the production gates: no gate claim, their own group in
the checkpoint manifest, their own evidence records and their own test timing
budget. Their design is in [agent-on-Frame](../agent-on-frame.md).

### Detector evaluation

The evaluation harness scores presence and, when boxes are supplied,
per-object matches, with box recall per label as well as overall; the manifest
helper enters boxes (`--object`, `--boxes-complete`) while the device session
script still collects presence labels only. The POC threshold and the live
budget are one named constant each in `sightcircuit/detection.py`
([reference](../reference/detection.md#poc-threshold-and-live-budget)), a test
checks that the private still directory stays ignored, and the evaluation
report names inputs by basename only (implemented, work items C1 to C4). The
representative set is built and scored on the Frame; only JSON leaves it.

### Fallback input design

If the marker-observation budget is exhausted, the plan switches to
time-multiplexed exclusion: the bridge hides the HUD, the mirror is read only
after a device-measured bound, the frame is admitted only if it differs from
the last pre-hide frame, and the HUD is shown again after the window. It reuses
the mirror source, latest-frame handling, the tile renderer and the bridge's
show and hide, and bypasses the mask, mapping and qualification stack. It needs
new bridge events with timestamps, an admission window in the pipeline and
device evidence for hide-to-absence latency and loopback repeat behaviour. Its
costs are HUD duty cycle and flicker. It is designed and costed in the
[fallback reference](hud-fallback-2026-12-24.md) (item A11, 2026-11-07), from
the draft in the
[council record](2026-11-07-architecture-council.md#fallback-time-multiplexed-exclusion).
The D2 budget was exhausted on 2026-11-08 ([E90](../evidence/e090.md)) and the
owner chose this design; it was built as
[lane F](live-capture-2026-12-24.md#architecture-plan-work-order-2026-11-07)
of the work order, after the bridge split E1, until the camera display work
order of 2026-11-16 replaced the mirror input: F3 was cancelled and F4 to F8
parked, to be retired after G10 (lane R). F1, the bridge's visibility
opcode and timestamped visibility lines, is implemented (2026-11-08,
cloud-checked; [the contract](hud-fallback-2026-12-24.md#bridge-events)).

## Milestones and acceptance checks

Use the [current work and gates](live-capture-2026-12-24.md#edge-hud-acceptance-gates)
for the active sequence and [POC acceptance](poc-scope-2026-12-24.md#acceptance) for success
criteria. The [historical milestones](architecture-2026-11-07.md#milestones-and-acceptance-checks)
retain the earlier replay, panel, world-space and reconstruction acceptance notes.

## Progress summary

Generated from reviewed capability rows and per-entry evidence. The
[historical dashboard](https://claude.ai/artifact/XNPpBHVFUy5Q8JQV9aLaKq)
was a dated snapshot; this table has a reproducible repository source.
[Status](status-2026-12-24.md) owns evidence and
[live capture](live-capture-2026-12-24.md#current-work-order) owns current work.

| Area | State | Evidence and limits |
| --- | --- | --- |
| Arcturus SDK camera input, bounded recognition without display | Frame-confirmed: the bottle is found through a region turned 90 degrees, in 11 of 13 one-second windows in the removal run; detection at a true 1 m not shown | The helper connected to the camera service and read NV12 UBWC frames with passthrough unchanged ([E96](status-2026-12-24.md#e96-second-phase-a-camera-probe-on-frame-the-helper-connected-to-the-camera-service-and-read-its-control-state), [E97](status-2026-12-24.md#e97-phase-b-camera-probe-on-frame-the-reader-delivered-nv12-ubwc-frame-metadata-with-passthrough-unchanged)). After a driver refusal ([E98](status-2026-12-24.md#e98-pixel-path-check-on-frame-the-gpu-import-of-the-ubwc-camera-buffer-was-refused-by-the-driver)) the GPU import delivered 100 frames to the detector, inference p95 39 ms ([E99](status-2026-12-24.md#e99-bounded-camera-recognition-on-frame-arcturus-camera-frames-reached-the-detector-through-the-gpu-import)). A 150-frame run kept the consent and passthrough rules and found the bottle in no frame ([E100](status-2026-12-24.md#e100-guided-window-recognition-run-on-frame-the-window-worked-the-bottle-was-not-detected-and-removal-did-not-end-the-run)). Left camera only; no image is saved; recognition quality is not evaluated. On SteamOS 0.5.10 with a newer camera service both probes were clean ([E102](status-2026-12-24.md#e102-camera-probes-on-frame-after-an-os-update-two-session-crashes-and-a-power-loss-both-probes-clean)), and a scan found the bottle with both detectors on the 90 and 270 axis only, 7 of 7 through the centre half at 90 ([E103](status-2026-12-24.md#e103-scan-run-on-frame-both-detectors-found-the-bottle-with-the-camera-image-turned-a-quarter-turn)). The positions run settled the turn at 90 and showed the first region off the wearer's centre ([E105](status-2026-12-24.md#e105-positions-run-on-frame-through-the-guided-window-the-camera-turn-settled-at-90-the-looked-at-region-off-the-wearers-centre)); with the region moved the removal run found the bottle in 11 of 13 windows at about arm's length ([E106](status-2026-12-24.md#e106-removal-run-on-frame-the-armed-presence-watch-ended-the-run-on-steamvrs-standby-signal-and-row-g7-is-met)) |
| Presence stop from SteamVR's signal | Frame-confirmed in a camera run without display: row G7 met and accepted by the owner on 2026-11-28; armed through the first displayed run, which ended on its bound, and on 2026-12-22 through four displayed runs in which it saw no event (E118); on 2026-12-24 it ended a displayed run when the wearer took the headset off, by the report and by the wearer's click (E119) | The camera service kept delivering frames with the headset off, so the frame-gap stop did not fire ([E100](status-2026-12-24.md#e100-guided-window-recognition-run-on-frame-the-window-worked-the-bottle-was-not-detected-and-removal-did-not-end-the-run)). The watcher of #100 received SteamVR's standby event as a background application, within 3 ms of SteamVR's log and 5.03 s after interaction ended ([E101](status-2026-12-24.md#e101-presence-watcher-alone-on-frame-steamvrs-standby-event-reached-a-background-application)). Whether a worn, still headset goes to standby is not known. The watcher was to observe during the scan and did not run ([E103](status-2026-12-24.md#e103-scan-run-on-frame-both-detectors-found-the-bottle-with-the-camera-image-turned-a-quarter-turn)). Armed in the removal run, it ended the run on SteamVR's standby event 7.8 s after the wearer's click, the helper's end 20 ms after the signal with no frame after it ([E106](status-2026-12-24.md#e106-removal-run-on-frame-the-armed-presence-watch-ended-the-run-on-steamvrs-standby-signal-and-row-g7-is-met)). On 2026-12-22 the watch was armed in four displayed camera runs and saw no event; the last was to be ended by taking the headset off and went to its bound, the wearer answering "Lifted it only briefly", so ending a displayed run by taking the headset off was not exercised that day ([E118](status-2026-12-24.md#e118-session-1-camera-boxes-on-frame-steamvrs-compositor-outlived-four-run-ends-the-tracking-service-was-killed-before-run-1-and-the-headset-off-stop-was-not-exercised)). On 2026-12-24, in the first run of session 2, it ended a displayed camera run on SteamVR's standby event, the hide written 0.61 ms after the signal and no camera frame after it; the wearer clicked that the headset was off their head when the boxes went, so they did not see it happen ([E119](status-2026-12-24.md#e119-session-2-the-apps-six-camera-box-runs-on-frame-taking-the-headset-off-ended-the-first-and-stop-two-more-nothing-crashed-or-restarted-and-the-wearer-missed-a-bottom-line-on-boxes-and-asked-for-fewer-false-names-and-smoother-boxes)) |
| Camera label display (`camera_hud`) | Shown on Frame outside the acceptance order: on 2026-11-28, in a 30 s run, a camera box was on the bottle for about 17 s (17.253 s in 22 spells), overlapping it and offset upward by the wearer's account, and SteamVR's compositor crashed as the bridge disconnected; two synthetic runs on the rebuilt bridge then ended with SteamVR running (E110, E112), and whether a hidden panel leaves the wearer's view (L27) is closed by the owner's word on the second of them (E112), not shown by a record; shown again on 2026-12-22 in four camera-boxes runs under one-run records, SteamVR's compositor and server unchanged through all four ends as reported, the wearer's Stop ending one and no alignment chosen as final (E118); on 2026-12-24 the app (step `LIVE`, with its own window and look) ran six times on the headset, up to 4 min 53 s, nothing crashed or restarted, and the wearer found the boxes jittery, often without a bottom line and with many false names (E119); in a second session that day the app, its boxes now gliding and named by the recognizer of 80 kinds of things, ran its 100 seconds, 2,458 box pictures, nothing crashed or restarted, and the wearer found the movement smooth and the wrong names fewer and saw no difference between sure and unsure boxes (E120); on 2026-12-25 it ran 100 seconds, after which the wearer could tell the white boxes from the cyan ones and said that they flicker and seem a little jittery, and then almost eight minutes of free use on battery, by their words a very successful sample run, until SteamVR's compositor was killed and the view went blank, the cause not known (E121); in the next session, on 2026-12-26 UTC, it ran 100 seconds twice and nothing crashed: with its box pictures in shared buffers the wearer saw old boxes stay in front of them, with copies the boxes followed and cleared as in the past (E122); on 2026-12-28 it ran three times: with two repairs of the shared buffers old boxes stuck in the wearer's view again, with copies they followed and cleared but flickered quickly, and the kernel reported two display errors, without a crash (E123); camera runs and displayed steps are stopped again since that session's end; gates closed | The camera stage, the bridge's real-output mode with expiry, the one-run scope record and the camera input gate are merged and independently reviewed in the cloud, as [current work](live-capture-2026-12-24.md#camera-display-work-order-adopted-2026-11-16) records. Since 2026-11-26 the box panel, the region of view and the presence watch are in it, and a camera display record without the watch is refused (#114, #116); acceptance rows G8 to G10, restated for the box panel, are not met or accepted (G9's step L-D3 ran in the acceptance sittings of 2026-12-12 and 2026-12-20, [E116](status-2026-12-24.md#e116-acceptance-sitting-1-on-frame-at-779f0e7-the-synthetic-boxes-with-every-line-of-their-list-holding-and-the-run-ended-by-stop-in-its-designed-case-then-the-tracking-service-killed-and-restarted-twice-after-the-last-run), [E117](status-2026-12-24.md#e117-acceptance-sitting-2-on-frame-at-779f0e7-the-10-second-camera-check-as-expected-and-l-d3-run-again-to-its-bound-then-the-tracking-service-killed-during-the-watch-after-that-run-and-the-sitting-ended-before-l-d2); G8 and G10 have had no acceptance run). On 2026-11-28, on the owner's first-light shortcut, the synthetic boxes showed upright and transparent and ended at their pause on the bridge's same-instant hide check ([E108](status-2026-12-24.md#e108-first-light-synthetic-boxes-on-frame-the-panel-showed-upright-and-see-through-the-run-ended-at-its-pause-on-the-bridges-same-instant-hide-check)), and the first camera boxes ran their 30 s with capture to display at 179 ms p95 and the box overlapping the bottle, offset upward with no alignment; the compositor took a bus error within about 100 ms of the bridge's normal close ([E109](status-2026-12-24.md#e109-first-light-camera-boxes-on-frame-a-box-overlapped-the-bottle-above-its-place-and-steamvrs-compositor-crashed-as-the-bridge-disconnected)). The preparation and two camera checks on SteamOS 0.5.11 were clean ([E107](status-2026-12-24.md#e107-first-light-preparation-and-camera-checks-on-steamos-0511-clean-at-abd0ef2-the-provider-socket-returned-when-the-headset-was-worn)). The bridge's hide confirmation and retirement were rebuilt (L23): on it the teardown check's synthetic boxes ended with the compositor surviving ([E110](status-2026-12-24.md#e110-teardown-check-on-frame-steamvr-survived-the-paced-end-of-a-synthetic-boxes-run-and-the-wearer-saw-no-blank-at-the-pause)), and the pause observation's 110 s with eight pauses completed, the runtime confirming each hide about 10 ms after its call, while the wearer, asked afterwards, said the boxes went away at the end and no number stood still and picked "4 to 7 times" for how often they disappeared ([E112](status-2026-12-24.md#e112-pause-observation-on-frame-eight-hides-confirmed-by-the-runtime-and-the-wearer-reported-the-boxes-going-with-no-number-standing-still-but-picked-four-to-seven-disappearances-from-offered-ranges)); row L27 was closed afterwards by the owner's word on that run. On 2026-12-22, in session 1 of the running program, four camera-boxes runs of at most 84 s from the headset window ended with SteamVR's compositor and server the same processes by the Frame manager's reports, the wearer's Stop ending one; the headset-off stop was not exercised, and no alignment was chosen as final ([E118](status-2026-12-24.md#e118-session-1-camera-boxes-on-frame-steamvrs-compositor-outlived-four-run-ends-the-tracking-service-was-killed-before-run-1-and-the-headset-off-stop-was-not-exercised)). On 2026-12-24, in session 2, the app was built on the headset at the revision merged with #204 and ran six times under one-run records: taking the headset off ended the first run and the wearer's Stop two, three went to their limit of 100 s; SteamVR's compositor, server and tracking service were the same processes from the session's click to its end; capture to present was 209 to 248 ms at the median with 5 pictures looked at a second and 193 ms with 8, which the wearer preferred; no run passed ten minutes, and what the wearer asked for (fewer false names, smoother boxes, a closed bottom line) is work-order item L36 ([E119](status-2026-12-24.md#e119-session-2-the-apps-six-camera-box-runs-on-frame-taking-the-headset-off-ended-the-first-and-stop-two-more-nothing-crashed-or-restarted-and-the-wearer-missed-a-bottom-line-on-boxes-and-asked-for-fewer-false-names-and-smoother-boxes)). Later that day, in session 3, the app as merged with #209 ran once for its limit of 100 s with `yolox-nano`: a name came up 54 times, against 238 in session 2's run at the same rate, capture to present was 179 ms at the median, the box panel took 2,458 pictures with none refused and SteamVR's memory grew by 1.4 MB at most; the wearer ended the session there, so no run passed ten minutes and the check of where the boxes sit did not run ([E120](status-2026-12-24.md#e120-session-3-the-app-with-gliding-boxes-and-the-second-recognizer-ran-its-100-seconds-on-frame-smooth-and-with-fewer-wrong-names-by-the-wearers-clicks-no-difference-seen-between-sure-and-unsure-boxes-and-the-session-ended-before-the-long-run-and-the-box-check)). On 2026-12-25, in session 4, the app as merged with #215 ran twice: 100 s to its limit, capture to present 111 ms at the median, and 7 min 54 s of free use, 10,050 box pictures and none refused, ended by SteamVR's compositor being killed by SIGXCPU, one minute after the last of three bursts of display errors in the kernel's log; such errors have come on three other days with nothing of ours running; free memory fell by 0.9 GB in the run and came back when SteamVR and most of our programs had ended, what held it not known ([E121](status-2026-12-24.md#e121-session-4-the-app-ran-100-seconds-on-frame-its-white-and-cyan-boxes-told-apart-but-flickering-and-a-little-jittery-by-the-wearers-words-and-then-almost-eight-minutes-of-free-use-until-steamvrs-compositor-was-killed-and-the-view-went-blank)). On 2026-12-26 UTC, in session 5, the app as merged with #216 ran twice for its limit of 100 s, SteamVR's processes the same throughout: with box pictures in three buffers SteamVR was given once, every call answered without an error, the wearer saw boxes that did not clear and stayed at the same place in front of them; with a copy of each picture, as before, they followed and cleared ([E122](status-2026-12-24.md#e122-session-5-the-app-ran-100-seconds-twice-on-frame-with-box-pictures-in-shared-buffers-the-wearer-saw-old-boxes-stay-in-front-of-them-with-copies-they-followed-and-cleared-as-in-the-past-and-nothing-crashed)). On 2026-12-28, in session 6, the app as merged with #217 ran three times, SteamVR's processes the same throughout: with the pictures written into the shared buffers through the graphics driver (100 s), and with every one of them also named and shown anew (70 s, ended by the wearer's Stop), every call answered without an error and the wearer saw old boxes stuck; with copies (100 s, 2,621 pictures, none refused, capture to present 138 ms at the median) the boxes followed and cleared but flickered, and about 99 s after that window was launched the kernel reported two display errors, with no crash after them ([E123](status-2026-12-24.md#e123-session-6-the-app-ran-three-times-on-frame-with-either-repair-of-the-shared-box-pictures-old-boxes-stuck-in-the-wearers-view-with-copies-the-boxes-followed-and-cleared-but-flickered-and-after-two-display-errors-of-the-kernel-no-further-run-was-started-without-a-crash)) |
| Annotated Qt replay window | Device-confirmed | E47 reports 576 frames and reports four labels; label accuracy remains unevaluated; [E47](status-2026-12-24.md#e47-recorded-recognition-and-vr-panel-poc-on-frame) |
| Bounded mirror recognition | Rewritten path re-run on Frame; broader accuracy open | The November 3 rerun had labels matching the owner’s view ([E81](status-2026-12-24.md#e81-catch-up-session-on-frame-regressions-400-frame-panel-run-mirror-and-wp2-stills)). [Earlier measurements, still export and limits](../evidence/capability-notes.md#bounded-mirror-recognition). |
| Candidate detector and evaluation harness | E61 miss reproduced; the representative set begun on Frame (six presence-only stills); Frame model choice open | The original still and digest were verified on Frame; the miss remains unexplained ([E80](status-2026-12-24.md#e80-file-only-detector-re-run-on-the-e61-still-with-audit-variants)). Five unboxed stills support the chair demo, not a model default. The C5 sitting's first part took six lamps-on chair stills at 1 to 2 m, pinned and scored file-only for presence (MobileNet-SSD 4 of 6, YOLOX-Nano 3 of 6, no absent violations, no boxes yet); it resumes on the owner's word ([E93](status-2026-12-24.md#e93-c5-evaluation-sitting-on-frame-part-one-six-presence-only-chair-stills-paused-by-the-owner)). [Evaluation details](../evidence/capability-notes.md#candidate-detector-and-evaluation-harness). |
| Fixed edge HUD, marker and offline live pipeline | Offline validation passed; G2 closed; G3 open, the D2 attempt budget exhausted; mirror-route device work ended with the camera route | The owner accepted rehearsed recovery; the green-input cause is unknown ([E79](status-2026-12-24.md#e79-g2-green-input-log-analysis-and-recovery-rehearsal-on-frame)). G3 stopped before any marker ([E83](status-2026-12-24.md#e83-g3-marker-observer-attempt-stopped-at-the-observer-scene-precondition)); the file-only analysis of the chair still on Frame predicts that the O3 precondition passes ([E88](status-2026-12-24.md#e88-a2-file-only-still-analysis-on-frame-the-chair-still-passes-the-o3-precondition)). On November 7 the marker tile appeared in the mirror for the first time and its whole pattern matched, but the corner tags did not decode at the tile's size in the mirror, so the attempt was rejected ([E89](status-2026-12-24.md#e89-a4-marker-observer-attempt-on-frame-the-marker-appeared-and-its-tags-did-not-decode-at-the-mirrors-scale)). On November 8 the decode change worked: one complete copy decoded at 0.885 of native with every check passing and was accepted as the first marker sample on the Frame; 0.2 s later the copy had moved about 45 px while the wearer turned and the run was rejected on the 8 px drift limit, the last budgeted attempt, so the D2 exit rule is reached ([E90](status-2026-12-24.md#e90-a5-marker-observer-attempt-on-frame-the-marker-decoded-and-the-run-was-rejected-on-marker-movement-the-d2-budget-is-exhausted)). Production gates stay closed; [implementation and limits](../evidence/capability-notes.md#fixed-edge-hud-marker-and-offline-live-pipeline). |
| Stereo depth and world-space labels | Deferred | Calibration, depth and pose/timebase alignment remain unresolved |
| Gaussian splat reconstruction and viewing | Deferred optional work | Recorded-data workflow researched; training and headset splat rendering not validated by this project |

The fixed edge HUD has offline validation, and since 2026-11-16 the
Arcturus SDK camera is the display's input in place of the mirror; since
2026-11-24 boxes on a head-fixed panel are the phase's display. The
presence stop is met in a run without display (row G7, 2026-11-28).
Camera boxes were first shown on the Frame on 2026-11-28, outside the
acceptance order; SteamVR's compositor crashed as that run ended. Since
then camera runs and every displayed step are stopped except what the
owner reopens: the first such run, the teardown check (synthetic boxes
without the camera), ran on 2026-12-03, and two sessions, each reopened
by the owner's click, showed camera boxes again: four short runs on
2026-12-22 and six runs of the app on 2026-12-24, one of them ended by
taking the headset off; by the Frame manager's reports SteamVR's
compositor and server stayed the same processes through them.
Coexistence without feedback, physical expiry and the 60-second headset
acceptance run remain separate gates (rows G8 to G10).
World-locked labels, the capture-provider track, depth and splats stay
deferred.
