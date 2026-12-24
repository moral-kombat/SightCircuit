# Documentation

New to SightCircuit? Read the [project overview](../README.md), then choose the
development or Steam Frame path below. [Status](status.md) explains what has
been verified; [current work and acceptance](live-capture.md) owns next steps.

<a id="start-by-task"></a>

## Start here

- [What works and what remains open](status.md) — capabilities with supporting evidence.
- [Architecture](architecture.md) — the processing paths and how components fit together.
- [POC scope](poc-scope.md) — the intended proof of concept and accepted decisions.
- [Glossary](glossary.md) — project terms, gate numbers, and evidence IDs.

## Develop

1. [Set up Linux development](development.md) and run the first smoke check.
2. [Choose current work](live-capture.md#current-work-order), or use the
   [session handoff](execution-prompt.md) to resume a task.
3. [Contribute a change](../CONTRIBUTING.md), including checks and documentation updates.

## Use Steam Frame

Begin with [device access and inventory](on-device.md). A browser on Frame can
still display a cloud terminal: confirm where commands run before proceeding.

| Task | Guide |
| --- | --- |
| Inspect or replay a completed recording | [Recorded replay](guides/replay.md) |
| Read the record of the replay's headset panel (retired 2026-11-29, L24; `--validate-overlay` stays) | [VR panel](vr-overlay.md) |
| Run bounded recognition and compare detectors | [Mirror recognition and evaluation](guides/mirror-recognition.md) |
| Run a selected test session and record observations | [Frame sessions](guides/frame-sessions.md) |
| Read the record of the mapping observation (its marker output retired 2026-11-29, L24) | [HUD checkpoint](guides/hud-checkpoint.md) |
| Read the record of the fallback measurement (`fallback_measure`; its device run retired 2026-11-29, L24, `--validate` stays) | [Fallback measurement](guides/fallback-measurement.md) |
| Test the agent guard's enforcement on the Frame (Phase 2, approval needed) | [Agent guard enforcement test](guides/agent-enforcement-test.md) |
| Probe the Arcturus camera SDK's handshake and frame metadata without reading a pixel (lane S Phase A and Phase B, each separately approved) | [Camera SDK probe](guides/camera-probe.md) |
| Run bounded recognition on frames the camera helper exports (`camera_recognize`; it has run on the Frame, and each device run needs approval) | [Camera recognition](guides/camera-recognize.md) |
| Walk the wearer through a bounded camera recognition run in a window, with no keyboard, bell or counting (`camera_guide`; it has run on the Frame, and each device run needs approval) | [Camera guide window](guides/camera-guide.md) |
| Show camera-derived names on the fixed HUD under a one-run scope record (`camera_hud`; shown on the Frame in attended sessions, nothing accepted, and each device step needs its own approval) | [Camera HUD](guides/camera-hud.md) |
| Measure how well the app's boxes sit on things, in SteamVR's mirror (`box_check`; numbers only, nothing of it has run on the Frame, approval needed) | [Box check](guides/box-check.md) |

The checkpoint is experimental. It does not enable the production live HUD.
Each device guide describes prerequisites, operating limits, and shutdown.

## Technical reference

- [Development reference map](development.md) — pipeline, detector evaluation,
  builds, tests, and paused provider tools.
- [HUD qualification](hud-qualification.md) — mapping requirements, evidence,
  and the limits of offline validation.
- [HUD fallback input](reference/hud-fallback.md) — the time-multiplexed
  exclusion design, costed and not built, for when the marker-observation
  budget is exhausted.
- [Camera interfaces and research](steam-frame-camera.md) — mirror input,
  dedicated capture constraints, and pinned upstream sources.
- [Camera helper](reference/camera-helper.md) — the containment for the
  Arcturus camera SDK: one SDK translation unit, a fake backend for CI, an
  operator-only build against the Client Library, metadata-only modes.
- [Camera HUD stage](reference/camera-hud.md) — the stage that turns each
  processed camera frame into an observed frame on the bridge, its client and
  its report; library code, whose real output needs a scope record.
- [Box panel](reference/box-panel.md) — the second HUD geometry
  (`head-fixed-box-panel-v1`), its renderer and `camera_boxes` with the
  wearer's alignment, and the bridge's second fixed layout for it; contract,
  library and bridge code; drawn by the
  camera HUD stage and named by `camera_hud --layout`, and admitted as real
  output only under a scope record that names it.
- [Agent-on-Frame design](agent-on-frame.md) and
  [third-party attribution](../THIRD_PARTY.md).

## Project history

- [Evidence catalog](evidence/README.md) — numbered reports and their provenance.
- [Historical reviews and handoffs](history/README.md) — dated context, not current instructions.
- [Previous README](project-history.md) — preserved project background.
- [Documentation ownership and maintenance](documentation-plan.md).

## Reading order for a new session

For development: **overview → status → development setup → current work → contributing**.
For headset use: **status → device access → one task guide**.
Read a historical report only when you need the reasoning or evidence it preserves.
Planned capabilities and upstream claims are not verified SightCircuit behavior.
