# Documentation

New here? Read the [project overview](../README.md) first. This page lists the pages by what you
want to do. Short pages about old reviews are in the [project history](history/README.md).

<a id="start-by-task"></a>
<a id="reading-order-for-a-new-session"></a>

## Start here

| You want to know | Page |
| --- | --- |
| What works today, and the evidence for it | [Status](status.md) |
| What happens next, and the rules of a headset session | [Current work](live-capture.md) |
| How it is built | [Architecture](architecture.md) |
| What is in scope, and what the owner has decided | [Scope](poc-scope.md) |
| What the wearer sees and does, and what to do when the view goes wrong | [What the wearer sees](guides/camera-hud.md#what-the-wearer-sees), [when something goes wrong](guides/camera-hud.md#when-something-goes-wrong) |
| What a word or a code such as G8, L36 or E119 means | [Glossary](glossary.md) |

## Develop

1. [Set up a Linux machine](development.md) and run the smoke check. No headset is needed.
2. Pick a task from the [open items](live-capture.md#open-items). Most of them need the headset or the
   owner; the small known defects do not.
3. [Send a change](../CONTRIBUTING.md).

An AI agent that starts a new session can use the [short handoff](execution-prompt.md).

## Use Steam Frame

Start with [device access](on-device.md). It shows how to be sure that a command runs on the
headset and not in the cloud. **A guide is a procedure, not a permission:** every run that uses
the camera or draws over the wearer's view needs the owner's approval, and [all of them are
stopped](live-capture.md#current-work-order) between sessions. Replaying a recording does neither,
so it is not stopped. The [box check](guides/box-check.md) also does neither. But it looks at the
wearer's view of the room, so every check on the headset needs the owner's click for that check. A
click for the app's run alone is not enough. Before a run of [mirror
recognition](guides/mirror-recognition.md), ask the coordinator.

| Task | Guide |
| --- | --- |
| Replay a recording with labels (`replay_window`): the easiest first run | [Recorded replay](guides/replay.md) |
| Show camera boxes in the wearer's view (`camera_hud`) | [Camera HUD](guides/camera-hud.md) |
| Measure how well the app's boxes sit on the things (`box_check`) | [Box check](guides/box-check.md) |
| The suspended acceptance steps and their diagnostics | [Acceptance steps](guides/camera-hud-steps.md) |
| Recognise objects from the camera, with nothing shown (`camera_recognize`) | [Camera recognition](guides/camera-recognize.md) |
| The same, with a window that guides the wearer (`camera_guide`) | [Camera guide window](guides/camera-guide.md) |
| Check the camera connection, without reading a picture | [Camera probe](guides/camera-probe.md) |
| Run the checks an agent may run on the headset, and record what the wearer saw | [Frame sessions](guides/frame-sessions.md) |
| Test the guard that limits that agent | [Agent guard test](guides/agent-enforcement-test.md) |
| Recognise objects in the SteamVR mirror (a copy of the picture SteamVR shows), or compare detectors | [Mirror recognition](guides/mirror-recognition.md) |

Retired on 29 November 2026 and kept as records: the [VR replay panel](vr-overlay.md), the
[HUD checkpoint](guides/hud-checkpoint.md) and the
[fallback measurement](guides/fallback-measurement.md).

## Technical reference

You need these only when you change the part they describe.

| Part | Pages |
| --- | --- |
| Building and testing | [Development](development.md), [what each check covers](reference/development-checks.md) |
| Input and detection | [Pipeline](reference/pipeline.md), [detection](reference/detection.md), [detector evaluation](reference/detector-evaluation.md), [recorded replay](reference/replay.md) |
| Camera | [Camera helper](reference/camera-helper.md) and [its build](reference/camera-helper-build.md), [camera interfaces and research](steam-frame-camera.md) |
| Camera HUD | [From camera frame to box](reference/camera-hud.md), [the one-run record](reference/one-run-record.md), [the command and its windows](reference/camera-hud-command.md), [the report](reference/camera-hud-report.md) |
| Display | [Box panel](reference/box-panel.md), [overlay bridge](reference/overlay.md), [HUD runtime](reference/hud-runtime.md), [HUD development](reference/hud-development.md) |
| The agent on the headset | [Agent design](agent-on-frame.md) |
| Mirror route, ended | [Mirror source](reference/mirror.md), [HUD qualification](hud-qualification.md), [observation](reference/hud-observation.md), [session context](reference/hud-session.md), [candidates](reference/hud-candidates.md), [fallback design](reference/hud-fallback.md) |
| Capture provider, paused | [Provider](reference/capture-provider.md), [device checks](reference/capture-device-checks.md), [shared memory](reference/shared-memory.md) |
| Licenses of parts by others | [Third-party notices](../THIRD_PARTY.md) |

## Project history

- [Evidence catalog](evidence/README.md): every numbered report, newest first.
- [Earlier versions, reviews and handoffs](history/README.md): why things are as they are. They
  are not instructions.
- [Earlier README](project-history.md).
- [How the documentation is kept](documentation-plan.md): which page owns what, and how to write.
