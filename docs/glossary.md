# Glossary

What the words and codes in these pages mean. A code always stands after the words it names, so you
can read any page without looking it up.

**Looking for one code?** Go to [all kinds of codes](#how-to-read-the-codes),
[G1 to G10](#acceptance-rows-g1-to-g10), [the steps](#steps-on-the-headset),
[the L items](#work-items-of-the-live-display) or [the older items](#every-work-item).
**Looking for a person?** Go to [people and sessions](#people-and-sessions).
**Looking for a word?** Go to [the headset](#the-headset-and-its-software),
[what is shown](#what-is-shown-in-the-headset), [running something](#running-something-on-the-headset),
[measuring](#measuring-and-kinds-of-proof) or [the program's own terms](#implementation-terms).

This page explains. It sets no rule and gives no permission.

<a id="how-to-read-identifiers"></a>

## How to read the codes

| Code | What it is | More |
| --- | --- | --- |
| E119 and other E numbers | An evidence record: one result, written down once. Numbers follow the order of recording, not of the tests | [Catalog](evidence/README.md) |
| G1 to G10 | An acceptance row: a numbered criterion | [Below](#acceptance-rows-g1-to-g10) |
| L-D1 to L-D5, B4, `LIVE` | A step with the headset | [Below](#steps-on-the-headset) |
| RP1, RP2, RP4 to RP10 | A stage of the running program | [Below](#stages-of-the-running-program) |
| L1 to L48 | A work item of the live display | [Below](#work-items-of-the-live-display) |
| SV1 to SV9 | The criteria of stable version 1, which is suspended | [Snapshot](history/live-capture-2026-12-24.md#stable-version-1) |
| WP1 to WP12 | A work package of the first plan | [Scope](poc-scope.md#work-packages) |
| D1 to D8 | An architecture decision of 7 November 2026 | [Scope](poc-scope.md#architecture-decisions-2026-11-07) |
| A, B, C, F, N, P, R, S or T with a number | Another work item, mostly finished or replaced | [Below](#every-work-item) |
| `#200` | A pull request. In records from before 7 November 2026 it can be one of the former repository, Framejacker | GitHub |
| `779f0e7` | The start of a commit's id: one exact state of the code | `git show 779f0e7` |

### Acceptance rows: G1 to G10

| Row | What it asks | State |
| --- | --- | --- |
| G1 | Mask and expiry work in software (mirror route) | Passes offline |
| G2 | Runs end cleanly, and a recovery has been rehearsed | Closed on 3 November 2026 |
| G3 | The panel is found and measured in the SteamVR mirror | Superseded |
| G4 | The mirror mapping is proven | Superseded |
| G5 | The mirror route ignores its own output | Superseded |
| G6 | The mirror route's 60-second run | Superseded |
| G7 | Taking the headset off ends a camera run that shows nothing, and the bottle is found | Met on 28 November 2026 |
| G8 | The camera does not see what the headset shows | Open: not run |
| G9 | Old boxes disappear on time | Open: run twice, not accepted |
| G10 | The 60-second acceptance run with camera boxes | Open: not run |

[Current work](live-capture.md#edge-hud-acceptance-gates) has the evidence, and the exact numbers of the
open rows. Many older pages and records call an acceptance row a "gate". In today's pages a gate is a
[software switch](#running-something-on-the-headset).

### Steps on the headset

| Step | What it is | State |
| --- | --- | --- |
| L-D1 | Taking the headset off ends a camera run. Nothing is shown | Done ([E106](evidence/e106.md)) |
| L-D2 | The canary: a picture of horses in the headset, to see whether the camera picks it up | Not run |
| L-D3 | Made-up boxes on the panel, without the camera | Run ([E116](evidence/e116.md), [E117](evidence/e117.md)); its row G9 is not accepted |
| B4 | Target boxes on the panel that measure the alignment | Never run on the headset |
| L-D4 | The first camera boxes, 40 seconds at most | Not run for acceptance. The first camera boxes ever ([E109](evidence/e109.md)) used a one-run record of this step |
| L-D5 | The 60-second acceptance run with camera boxes | Not run for acceptance. The four runs of session 1 used one-run records of this step ([E118](evidence/e118.md)) |
| `LIVE` | Camera boxes until the wearer stops them, 30 minutes at most | Run twenty times, the longest 7 min 54 s ([E119](evidence/e119.md) to [E124](evidence/e124.md)) |

L-D1 had two preparations: L-D1a, the presence watcher alone ([E101](evidence/e101.md)), and L-D1b, a scan
for the part of the picture where the bottle is found ([E103](evidence/e103.md)).
[Current work](live-capture.md#the-steps-on-the-headset) has the limits and what each step needs first.

### Stages of the running program

"The running program" is the name of the current plan: camera boxes in longer and longer runs, up to
runs that last until the wearer stops them.

| Stage | What it is | State |
| --- | --- | --- |
| RP1 | The headset made ready | Done on 22 December 2026 |
| RP2 | Session 1: live camera boxes in short runs | Done on 22 December 2026 ([E118](evidence/e118.md)) |
| RP4 | Session 2: step `LIVE` in the app's window | Done on 24 December 2026 ([E119](evidence/e119.md)). A run of 10 minutes or more moved to RP5 |
| RP5 | Session 3: the app with boxes that glide | Done on 24 December 2026 ([E120](evidence/e120.md)), in one run of 100 seconds. A run of 10 minutes or more moved to RP6 |
| RP6 | Session 4: the app in free use | Run on 25 December 2026 ([E121](evidence/e121.md)), until SteamVR's compositor was killed. A run of 10 minutes or more is still open |
| RP7 | Session 5: box pictures handed over in a new way | Run on 26 December 2026 ([E122](evidence/e122.md)), two runs of 100 seconds. Whether the boxes still flicker moved to RP8 |
| RP8 | Session 6: two more ways to hand over the box pictures | Run on 28 December 2026 ([E123](evidence/e123.md)): neither works. With copies the boxes follow and clear, but flicker |
| RP9 | Session 7: the app from its icon, with the box pictures as a Vulkan image | Run on 1 January 2027 ([E124](evidence/e124.md)). The app from its icon works. Vulkan images leave old boxes too; with copies the wearer liked the boxes |
| RP10 | Session 8: the app's new version (item L48) | [Next](live-capture.md#what-comes-next) |

There is no RP3.

### Work items of the live display

Open are L13, L19, L31, L38, L48 and small leftovers of L12 and L28. The others are finished.
L48 is built and tested in the cloud, and has not run on the headset. [Open
items](live-capture.md#open-items) says what waits for what.

| Item | What it is |
| --- | --- |
| L1 | The owner's answers on the camera display, written into the scope page |
| L2 | False statements in the pages corrected |
| L3 | Rows G7 to G10 written |
| L4 | The camera export made longer: 90 seconds, 900 frames (version 2) |
| L5 | The camera helper as a source of frames in Python |
| L6 | Names for the edge strip, without the mirror route's mask |
| L7 | The bridge's mode `--fixed-hud`: each picture carries the time of its camera frame and expires |
| L8 | The camera display stage, between the detector and the bridge |
| L9 | The command `camera_hud` |
| L10 | The one-run record, and the gate for camera input |
| L11 | The replay window accepts recordings only |
| L12 | The independent review of the display path |
| L13 | Opening the gates, also called "the lift" |
| L14 | The region of view, and the `scan` script that looks for it |
| L15 | Cues for the wearer, and marks of when something happened |
| L16 | The presence watcher, for runs that show nothing |
| L17 | The region and the presence watch on displayed runs |
| L18 | `--hold-start`: Start waits until the operator releases it |
| L19 | The script that notes what has changed on the headset logs `unknown` for Camera Switch |
| L20 | The headset window |
| L21 | The canary under a one-run record of its own |
| L22 | No crash dump from a program that holds camera images |
| L23 | The bridge ends step by step, after the crash of SteamVR's compositor in [E109](evidence/e109.md) |
| L24 | Older ways to show something in the headset retired |
| L25 | Camera export version 3, and ten seconds more for L-D4 and L-D5 |
| L26 | A helper built from another contract text is refused by name |
| L27 | Whether a hidden panel leaves the view. Closed on what the wearer saw ([E112](evidence/e112.md)) |
| L28 | The bridge waits for the answer to a hide before it shows again |
| L29 | Two wordings: the helper's notice about files, and the canary's instructions |
| L30 | A press of Stop that nobody could explain ([E115](evidence/e115.md)) |
| L31 | The kills of the headset's tracking service |
| L32 | Step `LIVE` |
| L33 | The app's own window |
| L34 | The look of the app's window and its minimal running page |
| L35 | The boxes of step `LIVE` in the app window's look |
| L36 | The app's boxes glide, all four sides are drawn, and a name that turns up once is not shown |
| L37 | A better recognizer for the app: `yolox-nano` |
| L38 | The [box check](guides/box-check.md): how well the app's boxes sit, measured in the SteamVR mirror |
| L39 | The app's boxes the more solid, the surer the recognizer is. L40 has replaced it |
| L40 | The app's boxes in cyan when the recognizer is sure of the name, in white when it is not. They also glide more gently, and `yolox-nano` is the app's own recognizer |
| L41 | In a validation, the stand-in for the presence watcher always leaves on its stop signal |
| L42 | Box pictures in buffers shared with SteamVR, boxes that rest while their things do, and a window that ends with its desktop. The shared buffers left old boxes in session 5 ([E122](evidence/e122.md)) |
| L43 | Box pictures go as copies again, and a camera run with copies ends after 100 seconds |
| L44 | Two more ways to try shared pictures, off unless asked for. Neither works on the headset ([E123](evidence/e123.md)) |
| L45 | The [app from its icon](guides/camera-hud.md#the-app-from-its-icon): a launch screen whose Start approves the run. First used in session 7 ([E124](evidence/e124.md)) |
| L46 | The box pictures as an [ordinary Vulkan image](reference/overlay.md#vulkan-pictures-2026-12-28), off unless asked for. It left old boxes in session 7 ([E124](evidence/e124.md)) |
| L47 | The app from its icon ends a run itself on a display error or when memory runs down, and takes 5 seconds where a timed look around is left. It ended two runs in session 7 ([E124](evidence/e124.md)) |
| L48 | The app starts with Snappy, names say how strong their match is, and fewer pictures are sent. After a display error Start rests for two minutes. The report counts what can show why old boxes stick |

### One letter, two meanings

- **B4** is the alignment step. In the architecture plan it was the agent runner. **B1 to B6** exist in both
  lists.
- **D2** is the architecture decision on the mirror as input. **L-D2** is a step with the headset.
- **E1** is an evidence record. In the architecture plan it was the split of the bridge's source.
- **Phase A and B** are camera probes: the camera off, then on for at most ten seconds with only numbers read.
  **Phase 0 to 4** are the plan for the [agent on the headset](agent-on-frame.md).
- **Tier A, B and C** sort the tasks for the agent on the headset. It runs Tier A alone. Tier B needs a
  wearer; it is not built yet and is refused. Tier C it never runs. The **diagnostic tier** is
  something else: one displayed run under a one-run record.
- **Level 1, 2 and 3** say how well a box stays on its object: with the head still (today), while the head
  turns (the next phase), from the camera's own calibration (not planned).
- **Decision 9** is in two lists: that of 16 November 2026 and that of stable version 1.
- `P010`, `Q16`, `R8`, `R16` and `X11` are names of formats and systems, not codes of this project.

## People and sessions

| Name | Who or what |
| --- | --- |
| Agent, agent session | An AI program that reads these pages, writes code and runs commands; one conversation with it |
| The owner | The person who runs the project and wears the headset. Only the owner approves a camera run or a displayed step |
| The wearer | Whoever has the headset on. So far always the owner |
| The Frame manager | The agent session on the headset that runs the commands there, on the owner's clicks. In records also "Frame project manager" |
| The coordinator | The agent session in the cloud that plans, reviews, merges and records. In records also "planner" |
| A coder session | An agent session in the cloud that writes the code for one item |
| The guarded agent | An agent session in the headset's checkout. A [guard](agent-on-frame.md) limits it to a fixed list of tasks |
| Operator | Whoever runs the commands on the headset. Today that is the Frame manager |
| Session | A stretch of runs with the headset, opened by one click of the owner. Session 1 was on 22 December 2026. In "the Frame manager's session" the word means an agent session |
| Session click | The owner's click that opens a session and says what will run. A typed message is not one |
| The owner's word | A choice that the owner clicks in the Frame manager's dialog. After a typed message the Frame manager asks again with the choices. Every pull and every build on the headset needs one |
| Sitting | An older word for a planned stretch of steps with the headset. The two acceptance sittings were for stable version 1 |
| Card, step card | The page of commands for one sitting or session |

## The headset and its software

| Term | Meaning |
| --- | --- |
| Frame, frame | Steam Frame, the headset. With a small f: one image of a stream |
| Passthrough | The view of the room that the headset shows its wearer through cameras |
| SteamOS, SteamVR, OpenVR | The headset's operating system; the VR software on it; SteamVR's interface for other programs |
| SteamVR's compositor and server | `vrcompositor` puts the picture together. `vrserver` runs SteamVR. A run must leave both processes alive |
| Tracking service | `XRService`, the program that follows the headset's movement. It has been killed four times around our sessions; the cause is unknown. Before session 4 it also crashed twice with nothing of ours running ([E121](evidence/e121.md)) |
| Arcturus Vision Camera, the camera | The colour camera this project reads: an add-on in the headset's front port, with a left and a right camera. SightCircuit uses the left one. The headset's built-in cameras are others |
| Arcturus application | The camera vendor's app. Its camera service, also called the camera provider, serves one program at a time |
| Arcturus camera SDK | The vendor's library for reading the cameras. Only the camera helper links it |
| Camera Switch | A program that comes with the Arcturus application. It changes the view between colour and grey, and offers the camera service while the application is closed |
| Developer camera access | A switch in Camera Switch. Without it the camera helper gets no frames |
| Mesa | The package with the headset's graphics drivers |
| Standby | The state SteamVR enters some seconds after the headset comes off |
| Green view, green input | A past fault: the view turned green. Its cause is unknown ([E79](evidence/e079.md)) |
| SteamVR mirror | A copy of the picture SteamVR shows. It can contain our own output, so today it is only a diagnostic |
| Mirror route | The earlier plan to recognise objects in the SteamVR mirror. The camera replaced it on 16 November 2026 |
| Capture provider | An older plan, now paused: to read the cameras through a layer of our own inside SteamVR ([reference](reference/capture-provider.md)). Not the camera provider above |

<a id="project-and-display-terms"></a>

## What is shown in the headset

| Term | Meaning |
| --- | --- |
| HUD | Heads-up display: anything SightCircuit draws in the headset. There are two layouts, the next two rows |
| Box panel | The transparent square in the middle of the view that carries boxes and names. Layout `head-fixed-box-panel-v1` |
| Edge strip | The older strip of names and arrows at the edge of the view. Layout `fixed-edge-hud-v1` |
| Tile | In the code, in reports and in records: the picture that the bridge shows, of either layout |
| Overlay | A picture that SteamVR lays over the view. Both layouts are overlays |
| Head-relative, head-fixed | Moves with the wearer's head. Both layouts do |
| World-locked | Stays at a place in the room. Deferred |
| Region of view | The part of the camera's image that the detector gets, as four fractions of its width and height: left, top, right, bottom |
| Rotation | The quarter turn that sets the camera's image upright. Not the `turn` of the alignment |
| Alignment | Five numbers that move the boxes onto the objects: stretch across, stretch up-down, move across, move up-down, turn |
| Calibration | The camera vendor's lens and position data. Our programs do not use it. On the mirror route: a measured mapping |
| Expiry | A shown result is taken away one second after its camera frame, even if nothing newer arrives |
| Copies, shared pictures, Vulkan pictures | The ways in which the box pictures reach SteamVR. Copies are the standard; with the others old boxes stayed in view ([how](reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25)) |
| Display error | The headset's display driver reports that the display did not take a picture in time ("vblank timeout" in the kernel's log). What causes it is not known ([E124](evidence/e124.md)) |
| Strength of a match | The detector's score for the name on a box, in per cent, evened out over some looks. Since item L48 it stands after the name. It is not a probability |
| Gliding boxes | How the boxes of step `LIVE` move between two results, since #207 ([rules](reference/box-panel.md#how-the-apps-boxes-move)) |
| Sure, unsure box | A box of step `LIVE` is cyan when the recognizer is sure of its name, and white when it is not ([rules](reference/box-panel.md#sure-and-unsure-boxes)) |
| Cue, mark | An instruction to the wearer at a set time; a note of when something happened |
| Canary | The test of whether the camera sees what the headset shows (step L-D2) |
| Feedback exclusion | Keeping what we show out of the detector's input |
| Mapping, hardware mapping | On the mirror route: a measured match between our display and its place in the mirror's picture. One of the four gates is named after it |
| Marker, observer | Mirror route only: a known pattern shown in the edge strip's place, and the program that looked for it in the mirror |
| Footprint and mask | Mirror route only: the pixels our display covers, and cutting them out of the image |
| Qualification | Mirror route only: the evidence that a measured mapping meets its conditions |

## Running something on the headset

| Term | Meaning |
| --- | --- |
| Camera run, displayed run | A run that uses the camera; a run that draws over the wearer's view. One run can be both. A displayed step is a step with a displayed run |
| Camera helper | The program that reads the left camera through the SDK and hands frames to Python |
| Overlay bridge | The program that draws in the headset through SteamVR |
| Presence watcher | The program that hears SteamVR's signal that the headset came off |
| Presence watch, headset-off stop | The watcher armed for one run; the stop it causes |
| Headset window | The desktop window that walks the wearer through a displayed run (`camera_hud --window`) |
| The app | SightCircuit as the wearer uses it: step `LIVE` of `camera_hud`, in a window of its own. Not the Arcturus application |
| App window | The headset window's own pages for step `LIVE`, in builds since #202 |
| Launch screen | The first page of the app opened from its icon. A press on Start there approves one run ([guide](guides/camera-hud.md#the-app-from-its-icon)) |
| Box check | The program `box_check`. It compares the app's boxes with the things in the wearer's view ([guide](guides/box-check.md)) |
| Checkout | A folder with the project's code at one commit. The headset has two. The app is in the second; the first is the way back |
| Camera guide window | The window for camera runs that show nothing (`camera_guide`) |
| One-run record | The file that lets one displayed run through, once. Writing it on the headset is called staging it, and a used one is "spent". The code calls it a [scope record](reference/one-run-record.md) |
| Ledger | The folder that notes which one-run records are used up |
| Diagnostic tier | The rule that a displayed step may run under a one-run record while every gate stays closed. It guards against mistakes, not against forgery |
| Checkpoint manifest | The file with fingerprints of our programs and the platform's versions. Every displayed run names it |
| Digest, SHA-256 | A file's fingerprint. If one byte changes, so does the digest |
| Contract digest | The fingerprint of a shared format. A run that reads the camera's images refuses a camera helper built from another one |
| Gate | One of four software switches in `sightcircuit/gates.py` that keep live display closed. Not an acceptance row |
| The lift | The reviewed code change that would open two gates (item L13) |
| The running program | The plan since 22 December 2026: camera boxes in longer and longer runs, up to runs that last until the wearer stops them |
| Stable version 1 | One frozen build on which the owner would accept rows G8, G9 and G10. [Suspended](live-capture.md#stable-version-1), not cancelled |
| Counted run | A run that is evidence for an acceptance row. The runs of the running program are not |
| Bounded run | A run with a set length and a clear end |
| The watch after a run | The wearer looks at the view for 10 or 30 seconds after a run. Not the presence watch |
| First light | The first camera boxes in the headset, on 28 November 2026 ([E109](evidence/e109.md)) |
| Teardown check | The short run on 3 December 2026 that tested how the overlay bridge ends ([E110](evidence/e110.md)) |

## Measuring, and kinds of proof

| Term | Meaning |
| --- | --- |
| Device report | A result reported from the headset. It can be a failure |
| Offline record, cloud check | A result without the headset |
| CI | Continuous integration: automated checks on build machines. An ARM64 machine there is not a Steam Frame |
| Stand-in, fake | What a test uses in place of the camera, the SDK or SteamVR |
| Validation bridge | The overlay bridge in its test mode: it checks its input and shows nothing |
| Synthetic input | Made-up test images. Passing with them says nothing about the headset |
| POC | Proof of concept: a small demonstration with stated criteria |
| Seed set | The small public test set in `evaluation/seed.json` |
| Threshold | The lowest confidence a detection needs to count. The default is 0.5 |
| Recall | The share of the objects really there that were found |
| Coverage | The share of whole seconds with the object in view in which it was found |
| IoU, box recall | How far two boxes overlap, from 0 to 1; the share of objects whose box overlaps enough |
| p50, p95 | The middle value; the value that 95 of 100 stay under |
| Input age | The time from the camera's image to the start of its processing |
| Inference, processing | The time the detector takes for one image; the time from the start of the image's processing until the new picture is drawn |
| Output age | The time from the camera's image until the finished picture has been handed to the overlay bridge |
| Capture to display | The time from the camera's image to the end of the bridge's display call. When the picture reaches the eye is not measured |

## Implementation terms

| Term | Meaning |
| --- | --- |
| `FrameSource`, `Detector`, `Sink` | The three parts of the pipeline: get images, find objects, take results |
| Latest-only processing | A newer image replaces one that still waits. A recording can be worked through whole instead |
| Native resolution | The size of an image as it was captured, before it is made smaller for the detector |
| Fail closed | Refuse or stop when a needed condition cannot be shown |
| Guardian, supervisor | A process that limits a worker process and ends it. A clean end does not prove that the headset recovered |
| Heartbeat | A regular message that says "still here" |
| Opcode | The number in the header of a message to the overlay bridge. It says what kind of message it is |
| Monotonic clock, host clock | The headset's clock that only runs forward. The age of an image is measured with it |
| Producer synchronization | Proof that an image is complete and is not overwritten while it is read |
| Core file | A crash dump. Programs that hold camera images write none |
| NV12, UBWC, DMA-BUF | The colour format of the camera's images; how they are compressed; how programs share them without copying |
| Vulkan, Turnip, lavapipe | The graphics interface; the headset's driver for it; the software driver used in the cloud |
| MobileNet-SSD, YOLOX-Nano | The two [detectors](reference/detection.md), also called recognizers. YOLOX-Nano is the default in the app and in the box check, MobileNet-SSD everywhere else |

<a id="every-work-item"></a>

## Older work items

Evidence records and comments in the code still name these. The full text is in the
[snapshot of 24 December 2026](history/live-capture-2026-12-24.md). A group of items with one letter
was called a lane: lane S is S1 to S9.

<details>
<summary>B, S, R, T and N items, and the architecture plan of 7 November</summary>

**[The box panel](history/live-capture-2026-12-24.md#lane-b-the-box-panel)**, all built:

- B1: the panel and its drawing. B2: from the camera's image to the panel. B3: the bridge draws it.
- B4: the alignment step. B5: the one-run record binds layout, region, alignment and presence watch.
- B6: the numbers of rows G8 to G10. B6a: the still picture for the canary.

**The camera input**, all done:

- S1: the helper's build. S2: the helper. S3: the probe guide.
- S4: the probe with the camera off ([E95](evidence/e095.md), [E96](evidence/e096.md)). S5: with the camera on,
  numbers only ([E97](evidence/e097.md)).
- S6: frames out of the helper. S7: the command `camera_recognize`. S8: frames without saving any.
  S9: the first recognition ([E99](evidence/e099.md)).

**[Retiring the mirror route](history/live-capture-2026-12-24.md#lane-r-retiring-the-mirror-route)**:

- R0: the planned mirror run withdrawn. R1: the pages marked. Both are done.
- R2: the mirror's display commands set aside. R3: the mask code deleted. R4: the documents retired. These wait
  for G10 and the lift.

**Tests and documentation**, all done:

- T1: timings of the test suite. T2: one current account of the project. T3: the decoder test on its own.
  T4: table tests. T5: the completion notes.

**Ideas for later**:

- N1: a pause in place of an end when the headset comes off. N2: longer runs and the right-hand camera.
  N3: a smaller camera export.

**[The architecture plan](history/live-capture-2026-12-24.md#architecture-plan-work-order-2026-11-07)**,
finished, replaced or on hold:

- A1 to A11: the display on the mirror route. A2 is [E88](evidence/e088.md), A4 [E89](evidence/e089.md),
  A5 [E90](evidence/e090.md).
- B1 to B10: starting and ending programs, tests, and the agent runner. B10 is the test of its guard
  ([E92](evidence/e092.md)).
- C1 to C8: the detector comparison. C5 and C6, its pictures from the headset, are on hold
  ([E93](evidence/e093.md)).
- P0 to P3: Python 3.14, locked packages, entry points, downloads. E1: the bridge's source split into parts.
- F1 to F8: a design that hides the display while an image is taken. F1, F2, F3a and F3b were built. The rest was
  cancelled or replaced.

**Older still**:

- V2: the second trial of the paused capture provider ([E65](evidence/e065.md)). V4: a marker run on the mirror
  route, rejected ([E75](evidence/e075.md)).
- Packages A to N and O1 to O3: offline work of early November 2026 ([E76](evidence/e076.md),
  [E78](evidence/e078.md), [E84](evidence/e084.md)). "The O3 rule": the scene is checked before a marker is shown.

</details>
