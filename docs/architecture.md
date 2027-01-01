<a id="architecture-and-roadmap"></a>

# Architecture

SightCircuit has three separate parts: an input, a detector and a display. Every input uses the same
detectors. This page shows how the parts fit together, what may be shown in the headset, and which
parts are paused.

To build and test it, see [development](development.md). For what has been proven, see
[status](status.md). For what happens next, see [current work](live-capture.md). Words and codes are
explained in the [glossary](glossary.md).

<a id="frame-processing"></a>

## From a camera frame to a box

```mermaid
flowchart LR
    Camera[Left camera, an add-on] --> Helper[Camera helper]
    Helper --> Pipeline[Pipeline: newest frame only]
    Recording[Recorded video] --> Pipeline
    Mirror[SteamVR mirror, diagnostic] --> Pipeline
    Pipeline --> Detector[Detector]
    Detector --> Stage[Camera HUD stage]
    Stage --> Bridge[Overlay bridge]
    Bridge --> Panel[Box panel in the headset]
    Detector --> Window[Replay window on a screen]
    Detector --> Report[Report without pictures]
```

1. The **camera helper**, a small C++ program, reads the left camera of the Arcturus Vision Camera, an
   add-on for the headset, through its maker's SDK. It hands frames to Python.
2. The **pipeline** keeps only the newest frame. If detection is slower than the camera, older
   frames are dropped, not queued. Replay processes every frame in order, unless you pass
   `--realtime`.
3. The **detector** finds objects. A result always belongs to the frame it was made from.
4. The **camera HUD stage** (HUD, heads-up display: what is drawn in the headset) picks the boxes to
   show. It moves them by the alignment: five numbers, set with the wearer, that stretch, move and turn
   the picture so that a box sits over its object. Then it draws the panel's picture.
5. The **overlay bridge**, a second C++ program, shows that picture on the box panel. The panel is
   transparent, 0.9 m wide, 0.75 m in front of the eyes, and moves with the head.
6. In the app, step `LIVE`, the boxes [glide from one result to the
   next](reference/box-panel.md#how-the-apps-boxes-move). A box comes up when its thing has been
   found more than once, and stays through a few misses. It is cyan when the recognizer is sure of
   the name, and [white when it is not](reference/box-panel.md#sure-and-unsure-boxes). In every
   other run each newer result replaces the boxes at once.
7. No box stays longer than one second after the last camera frame in which its thing was found,
   even when detection hangs. The time starts when the frame arrives, not when the camera takes
   the picture.

A recording can be replayed with labels in a window on a screen. The camera and the mirror can also
be used for recognition alone, which shows nothing and writes a report. For the camera that is
`camera_recognize` or `camera_guide`. These two have a processing loop of their own and do not use
the pipeline above.

## Who does what

| Part | What it does | Where |
| --- | --- | --- |
| Camera helper | Reads the camera in bounded runs; saves no picture | `tools/camera_helper.cpp`, [reference](reference/camera-helper.md) |
| Sources | Turn a camera, recording or mirror into frames | `sightcircuit/sources/` |
| Pipeline | Converts frames, calls the detector, passes on results | `sightcircuit/pipeline.py`, [reference](reference/pipeline.md) |
| Detector | Finds and names objects | `sightcircuit/detection.py`, [reference](reference/detection.md) |
| Camera HUD stage | Turns results into the panel's picture and a report | `sightcircuit/hud/`, [reference](reference/camera-hud.md) |
| Overlay bridge | Shows the panel through OpenVR and takes it down | `tools/overlay_bridge.cpp`, [reference](reference/overlay.md) |
| Presence watcher | Notices that the headset came off | `tools/presence_watcher.cpp`, [guide](guides/camera-recognize.md#the-presence-stop---presence-watcher) |
| Runtime helpers | Start, limit and clean up the other programs; check one-run records | `sightcircuit/runtime/` |
| Commands | The programs you start | `sightcircuit/commands/`, thin wrappers in `scripts/`, [list](reference/pipeline.md#commands) |
| Agent guard and task runner | Limit what an agent on the headset can run | `sightcircuit/agent/`, [design](agent-on-frame.md) |

<a id="approval-tiers"></a>
<a id="presentation-and-spatial-labels"></a>

## What may be shown

- **Four gates**, software switches in [`sightcircuit/gates.py`](../sightcircuit/gates.py), stop
  normal use. One is for live camera input, one for real display output, and one for live images from
  the mirror and other sources. The fourth, hardware mapping, is needed only by the old mirror route.
  All four are closed. Only a reviewed code change can open one, after its
  [acceptance rows](live-capture.md#edge-hud-acceptance-gates) are met.
- **A one-run record** lets one approved run display something while the gates are closed. It is a
  file written for that run and used once. It is a check against mistakes. The owner's approval is
  what counts. See [the record](reference/one-run-record.md).
- **The presence watch** must be running in every camera run that shows something. It ends the run
  when SteamVR reports that the headset came off.
- **Every camera run has limits** on time and number of frames. No picture is saved.
- **At the end of a run** the panel is taken down. Python then checks whether every program really
  closed, and says so in the report.

Labels fixed in the room would need the camera's geometry, depth and the head's position at the
moment of the frame. A box in a flat picture has none of these. That work waits until the box panel
is accepted.

## Recognition implementation and model replacement

<a id="candidate-models"></a>
<a id="replacement-procedure"></a>
<a id="detector-evaluation"></a>

Two detectors work, both on the CPU. YOLOX-Nano names things in the app, by the owner's choice; it
also came out ahead in [a comparison on public
photographs](reference/detection.md#recognizers-compared-in-rooms-cloud-2026-12-24). The [box
check](guides/box-check.md) uses it too. MobileNet-SSD is the default everywhere else. One correct
detection says little about accuracy: both have missed objects and given wrong names.
MobileNet-SSD once called a rug a sofa ([E15](evidence/e015.md)).

The [detection reference](reference/detection.md) explains how to
[replace a detector](reference/detection.md#replacement-procedure) and lists
[other candidates](reference/detection.md#candidate-models). Detectors are compared with
[the evaluation tool](reference/detector-evaluation.md), on a public set of pictures and on private
ones, taken on purpose from the SteamVR mirror on the headset. The private pictures never leave the
headset; only the scores do. From the camera no picture is saved.

## Camera backend boundary

Only the camera helper talks to the Arcturus SDK, in one source file. Everything else sees frames and
their timestamps. So the tests can use a fake camera, and another camera could be added without
changing the detector or the display.

The left camera should not see our boxes, because it pictures the room before the headset adds its
own display. This is a conclusion from a review of the SDK. The test on the headset,
[acceptance row G8](live-capture.md#what-the-open-rows-ask), has not been run.

<a id="fixed-edge-hud-decision"></a>
<a id="fixed-edge-hud-decision-superseded"></a>
<a id="fallback-input-design"></a>
<a id="optional-offline-gaussian-splats"></a>
<a id="planned-structure-2026-11-07"></a>

## Paused, retired and deferred

| Part | State | Read more |
| --- | --- | --- |
| SteamVR mirror as the live input | Ended on 16 November 2026. The mirror contains our own display, so it needed a mask and a proven mapping. Recognition from it stays as a diagnostic | [Qualification](hud-qualification.md) |
| Edge strip with names and arrows | Replaced by the box panel on 24 November. The code stays, and `camera_hud --camera` still draws it unless you pass `--layout head-fixed-box-panel-v1` | [Camera HUD stage](reference/camera-hud.md#two-layouts-and-a-region-of-view) |
| Headset output of the replay, the marker tools and the fallback measurement | Retired on 29 November. The commands refuse it; their offline modes stay | [Scope](poc-scope.md#retired-outputs-2026-11-29) |
| Fallback input: hide the panel while reading the mirror | Partly built, then cancelled | [Fallback design](reference/hud-fallback.md) |
| Capture provider: camera images from inside SteamVR | Paused. It reads metadata only; pixels need an agreed way to share the images safely | [Provider](reference/capture-provider.md) |
| Native tracking reporter, a diagnostic of the mirror route | Not merged. It is on the branch `work/native-tracking-reporter-unintegrated` | [Session context](reference/hud-session.md) |
| Labels fixed in the room | Deferred to a later phase | [Held and later](live-capture.md#held-and-later) |
| Gaussian splats: rebuilding a room's look from recordings | An idea, not tested. It does not detect objects | [Camera reference](steam-frame-camera.md#calibration-spatial-labels-and-gaussian-splats) |

<a id="milestones-and-acceptance-checks"></a>

## Progress summary

<!-- BEGIN progress-summary: generated by scripts/generate_status.py; edit docs/status-data.json and docs/evidence/ -->
Generated from `docs/status-data.json`. The [status page](status.md) has every row, and
[current work](live-capture.md#current-work-order) has what comes next.

| Area | State | Evidence and limits |
| --- | --- | --- |
| Arcturus SDK camera input, bounded recognition without display | Works on the headset in short runs; accuracy not measured | Camera frames reach the detector through the GPU with passthrough undisturbed, and detection took 39 ms at the 95th percentile ([E99](evidence/e099.md)). The detector has to look at a part of the picture, turned 90 degrees ([E103](evidence/e103.md), [E105](evidence/e105.md)). A bottle at about arm's length was found in 11 of the 13 seconds in which it was in view ([E106](evidence/e106.md)) and later in 50 of 50 frames ([E118](evidence/e118.md)). On 2026-12-24 a bottle was found in 33 of 50 frames; how far away it was is not recorded ([E119](evidence/e119.md)). Detection at a true 1 m is still to be shown. |
| Presence stop from SteamVR's signal | Has ended a camera run that shows nothing (row G7, met on 2026-11-28) and, on 2026-12-24, one that shows boxes | SteamVR's signal came 7.8 seconds after the wearer clicked "I am taking it off now", and no frame followed it ([E106](evidence/e106.md)). In the run with boxes the hide was written 0.61 ms after the signal, and the wearer clicked that the headset was off when the boxes went ([E119](evidence/e119.md)). Whether a headset that is worn but still also sends the signal is not known. |
| Camera label display (`camera_hud`) | Shown on Frame on seven days, in runs of up to 7 min 54 s, none of them an acceptance run; its rows G8, G9 and G10 are open | 2026-11-28: the box overlapped the bottle but sat too high, and SteamVR's compositor crashed as the run ended ([E109](evidence/e109.md)). 2026-12-22: the box on a bottle straight ahead was right, and boxes toward the edges sat too near the centre ([E118](evidence/e118.md)). 2026-12-24: the app ran six times without a crash. The wearer found the boxes jittery, often without a bottom line, and with many false names ([E119](evidence/e119.md)). Later that day the changed app ran for 100 seconds: the wearer clicked "Smooth" for the movement and "Fewer" for the wrong names ([E120](evidence/e120.md)). 2026-12-25: the wearer could tell cyan boxes from white ones and saw them flicker. Then the app ran for almost eight minutes, until SteamVR's compositor was killed, from what is not known ([E121](evidence/e121.md)). 2026-12-26: two runs of 100 seconds and no crash. With shared pictures old boxes stayed in view; with copies they followed and cleared ([E122](evidence/e122.md)). 2026-12-28: three runs and no crash. With two repaired ways of sharing the pictures old boxes stuck in view again; with copies they followed and cleared but flickered, and the kernel reported two display errors ([E123](evidence/e123.md)). 2027-01-01: the app opened from its icon for the first time, six runs and no crash. With the pictures as Vulkan images old boxes stuck in view too; with copies the wearer liked the boxes and saw the labels flicker a little, and the app itself ended two runs at a display error ([E124](evidence/e124.md)). [All displayed runs](evidence/capability-notes.md#displayed-runs-so-far). |
| Annotated Qt replay window | Works on the headset | A replay showed 576 frames, reported four labels and closed cleanly. Whether the labels were right was not checked ([E47](evidence/e047.md)). |
| Candidate detector and evaluation harness | Two detectors run; the app uses YOLOX-Nano, by the owner's choice | On six chair stills taken from the SteamVR mirror, all with the lamps on, MobileNet-SSD found the chair in 4 and YOLOX-Nano in 3 ([E93](evidence/e093.md)). An earlier miss was reproduced and not explained ([E80](evidence/e080.md)). More stills are on hold. A [comparison in the cloud](reference/detection.md#recognizers-compared-in-rooms-cloud-2026-12-24) on public photographs of rooms gave YOLOX-Nano fewer wrong names. It has named things in the app on the headset in fourteen runs ([E120](evidence/e120.md) to [E124](evidence/e124.md)). [Details](evidence/capability-notes.md#candidate-detector-and-evaluation-harness). |

Open acceptance rows: G8, G9 and G10. [What each one asks](live-capture.md#edge-hud-acceptance-gates).
<!-- END progress-summary -->

<a id="current-account"></a>

## Where the project stands

The [glossary](glossary.md) explains codes such as G8 and E118, and words such as Frame manager and
session.

<!-- BEGIN current-account: generated by scripts/generate_status.py; edit docs/status-data.json -->
This summary was reviewed on 2027-01-01. A result counts as shown on the headset only when a device
report in the [evidence catalog](evidence/README.md#catalog) says so. Cloud tests and CI use stand-ins.

- **Active input:** the left camera of the Arcturus Vision Camera, an add-on for the headset, read through its maker's SDK in runs with a time limit. No picture is saved.
- **Display:** a box and a name for each object on the box panel, a transparent panel fixed in the middle of the view.
- **Last device outcome:** 2027-01-01, [E124](evidence/e124.md), a device report: session 7, six runs of the app, opened from its icon for the first time. Nothing crashed. In the first two, of 100 and 72 seconds, the box pictures went to SteamVR as ordinary Vulkan images, and by the wearer's click old boxes stuck again. In the other four each picture went as a copy. "Snappy was the best", the wearer typed, with "a little bit of flickering of the labels". The app is built to end a run when the kernel reports a display error, and it did so in two of these, after 38 and 20 seconds. What causes the old boxes and the errors is not known. Copies stay the standard.
- **Open acceptance rows on the camera route:** G8, G9 and G10: none is accepted yet. They ask that the camera does not see what the headset shows, that old boxes disappear on time, and that one 60-second run with camera boxes goes well ([what each row asks](live-capture.md#edge-hud-acceptance-gates)). Every software gate is closed.
- **Stopped:** every camera run, and every run that shows something in the headset, since session 7 ended on 2027-01-01 at 17:58:49 UTC. Only the owner reopens them, with a click at the start of the next session, and for that session alone. One exception: in the app opened from its icon the wearer's press on Start approves the run it starts. That app is installed now, and the owner was asked to leave it closed until its next version is there. The click is given in the dialog of the Frame manager, the agent that runs the commands on the headset. Preparation that opens no camera and shows nothing is not stopped, but every pull and build on the headset needs the owner's word.
- **Current approvals and next steps:** the [work order](live-capture.md#current-work-order).
<!-- END current-account -->

## Earlier sections

<details>
<summary>Older links to this page lead here</summary>

- <a id="supervision-and-lifecycle"></a>[Supervision and lifecycle](reference/pipeline.md#the-supervision-primitive)
- <a id="native-bridge"></a>[Native bridge](reference/overlay.md#source-layout)
- <a id="commands-and-packaging"></a>[Commands and packaging](development.md#commands-and-entry-points-2026-11-07)
- <a id="operations-tooling"></a>[Operations tooling](agent-on-frame.md)
- [The whole page as it was on 24 December 2026](history/architecture-2026-12-24.md)

</details>
