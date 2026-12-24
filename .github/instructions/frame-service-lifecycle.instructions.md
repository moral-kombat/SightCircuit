---
description: Steam Frame service control and capture trial constraints
applyTo: 'scripts/*service*.py,scripts/*session*.py,scripts/live_pipeline.py,scripts/recording_growth_check.py,scripts/bounded_worker.py,scripts/overlay_client.py,scripts/capture_layer_trial.py,tools/overlay_bridge.cpp,tests/test_*service*.py,tests/test_*session*.py,tests/test_bounded_worker.py,tests/test_live_pipeline.py,tests/test_recording_growth_check.py,tests/test_overlay_cleanup.py,tests/test_display_expiry.py,docs/live-capture.md'
---

# Frame service and session rules

Read [CLAUDE.md](../../CLAUDE.md) first. These rules are for changes to service and session control, the metadata trial,
the live pipeline, the overlay bridge and their tests.

**This file allows nothing on the headset:** no deployment, no headset test, no restart, no change of the camera source, no
activation of a provider, no transfer of private pictures and no open server. An earlier approval does not cover another run.
[Current work](../../docs/live-capture.md#current-work-order) says what is open. For offline changes and pull requests, follow
the user's current request.

## Services and sessions

**Stopping SteamVR ends the headset's graphical session,** because `gamescope-session.service` has
`PartOf=steamvr.service` ([E63](../../docs/evidence/e063.md)).

- The service, session, capture and trial scripts belong to a paused track and are frozen. The exceptions are
  `frame_session_manifest.py`, `capture_gpu_check.py` and `shm_capture_check.py`.
  [Leave the others as they are](../../docs/reference/capture-provider.md#paused-capture-provider-track).
- Two of their commands start a test on the headset, and only the pause holds them back: `session_rehearsal.py --start`
  and `metadata_session_trial.py --start`, each with its option that allows a logout.
  [The code does not block them](../../docs/reference/capture-provider.md#what-these-commands-can-still-do). Never run them.
- Never add code that just stops and starts SteamVR, and never repeat such a test to learn more.
- Never remove a dependency of the platform.
- Keep the check that refuses with `steamvr_stop_propagates_to_graphical_session`. Keep the activation block in
  `capture_layer_trial.py`.
- Before you write new service control, work out the whole session: SDDM's automatic login and
  `start-gamescope-session` start the next one.
- `session_rehearsal.py` uses SteamOS Manager's `switch-to-game-mode` and watches the whole session
  ([E64](../../docs/evidence/e064.md)). Its preparation and its checks do not log out.
- **A session cycle that worked is never a permission to put a layer in place.** Never assume that SteamVR is stopped at
  some point of it.

## The metadata trial

If `metadata_session_trial.py` ever has to change, keep what protects the headset:

- Each trial has its own copy of the library, which never changes. Its manifest needs an environment switch and takes
  effect only at a later start of SteamVR.
- Cleanup removes exactly the trial's own manifest and drop-in, reloads the service manager, and ends the provider with a
  second session request.
- A trial never replaces or deletes a library that is in use, and never clears anybody else's configuration.
- The registry check inspects at most four times within 12 seconds and keeps every attempt. It is stable only
  after two full seconds without a change, with the same provider and session.
- Never accept a changed snapshot as stable. Never retry after a transport, identity or cleanup failure.
- Do not repeat the second trial (v2) unchanged ([E65](../../docs/evidence/e065.md)).
- Keep the check of the whole registry, and every block on reading pixels. A check of the candidate images alone is only a
  design.

## Pictures and expiry

- **The picture must come from the headset or its Arcturus camera.** Never fall back to an external camera.
- **Every picture ends at an absolute deadline on the monotonic clock.** It counts from when the picture was first
  observed, or earlier. Detection, sending the same picture again and a repeated setting must never extend it.
- An age check in the detection thread is not enough, because it stops when detection hangs. The bridge itself must keep
  the deadline.
- The plain expiring packet stays refused for real output. Real output takes
  [observed frames](../../docs/reference/overlay.md#the-observed-frame) only.
- After an invalid mapping, or an unexpected change of the capture or its settings, refuse or stop. Never go on.
- Matching metadata or a growing file never proves that the writer has finished, or that an image is safe to read.
- Experiments with the headset's recorder are paused. Do not repeat them, and add no recorder or lifecycle diagnostics.
- **Never open a gate.** All four in `sightcircuit/gates.py` stay closed. An approved run can show something under a
  [one-run record](../../docs/reference/one-run-record.md), which opens no gate.

## Learnings

- Keep the limits on every worker, the handling of signals, the cleanup of the whole process group, and reports that admit
  a forced stop.
- A Python `finally` block does not run after SIGKILL. So the guardian must own the worker's process group itself. It
  notices a dead parent through a pipe whose writing end no worker inherits.
- Cleanup after a parent's death shows only that nothing was left running. It is not a clean end report from the dead
  parent.
- When the guardian itself is stopped or killed, or a kernel call hangs, no cleanup is guaranteed.
- None of this proves what the headset showed. [E68](../../docs/evidence/e068.md) has the tests, all without VR, and what
  they leave open.
