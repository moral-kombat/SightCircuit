# VR replay panel prototype

**Retired on 29 November 2026. Do not run the commands in old copies of this page.** This is a short record
for readers who follow an old link.

The replay window could show a recording, with its boxes and names, on a panel in the headset. It worked. The
owner retired it because it showed something in the headset without a
[one-run record](reference/one-run-record.md).

- `scripts/replay_window.py --overlay` is refused before anything opens. The name of the refusal is
  `replay_window_overlay_retired`.
- The [overlay bridge](reference/overlay.md#presentation-path) lost the modes `--test-panel`, `--stdin` and
  `--calibration-marker`. It ends with exit code 64 when it is given one of them.
- What shows something in the headset today is [`camera_hud`](guides/camera-hud.md): camera boxes, each run
  under its own one-run record.

## What still works

- **Replay in a window on the desktop:** the [replay guide](guides/replay.md).
- **The panel's controls and data path, with nothing shown:** `scripts/replay_window.py --validate-overlay`. It
  sends the pictures to the bridge's test mode. SteamVR is not used.

The window then has the panel's controls: **Show VR panel**, width, distance, horizontal and vertical position,
and opacity. They start at 0.8 m wide, 1.5 m away, 0 m across, 0.2 m below the middle, and opacity 0.95. The
[overlay reference](reference/overlay.md#transport-and-cloud-verification) has their limits and the format of the
data.

## What was seen

- The wearer saw a ten-second test panel, and then a replay that followed their head
  ([E6](evidence/e006.md), [E47](evidence/e047.md)). Passthrough stayed normal.
- A run of 400 frames on 3 November 2026 kept changing to the end and closed cleanly
  ([E81](evidence/e081.md)).
- The panel also appears in the SteamVR mirror ([E18](evidence/e018.md)), so the mirror shows our own output too.
- **Not measured:** whether the names were right, how readable the text was, colour, and delay.

## Earlier sections

<details>
<summary>Older links to this page lead here</summary>

- <a id="planned-edge-hud"></a>[Planned edge HUD](hud-qualification.md), the plan on the mirror route, ended
- <a id="first-device-test-a-timed-panel"></a>[First device test: a timed panel](evidence/e006.md)
- <a id="annotated-replay-after-the-panel-test-passes"></a>[Annotated replay after the panel test](evidence/e047.md)
- <a id="shutdown-and-reports"></a>[Shutdown and reports](reference/overlay.md#how-a-run-ends)
- <a id="connect-order-output-and-watchdog-package-k-2026-11-04"></a>[Connect order, output and watchdog](reference/overlay.md#connect-order-output-and-watchdog-package-k-2026-11-04)
- <a id="transport-and-cloud-verification"></a>[Transport and cloud verification](reference/overlay.md#transport-and-cloud-verification)

</details>
