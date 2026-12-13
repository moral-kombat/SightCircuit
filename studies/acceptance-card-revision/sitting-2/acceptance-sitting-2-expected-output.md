# Sitting 2 of the acceptance sitting: what the card's blocks printed in the cloud rehearsal

**From the cloud rehearsal of 2026-12-12 at main 6268a6f (the code of `779f0e7`; the commits between change documents only) on a fake OpenVR runtime, with a fake camera helper in the SDK helper's place and synthetic frames, in an offscreen window pressed by a script; the blocks of `acceptance-sitting-2-card.md` run as written, in the card's order, in a folder that held a sitting 1's six files. Not a measurement on the Frame.** The commit and the manifest digest in these outputs are the cloud checkout's (`6268a6f…`, `d2e9d256…`), not the Frame's (`779f0e7…`, `ed4521f0…`). `<scratch>` stands for the rehearsal's own folder.

The fake frames hold no horse and no bottle where a wearer would hold one, so on them the canary's real-copy line, B4's solve and L-D5's named minute are not met, and the turn-away figures mean nothing. The solved B4 hand-over was shown only on a copy of the camera report rewritten in the cloud so that a bottle sits at each target (`b4-camera-DOCTORED.json`, solved by the product's own solver into `b4-solve-DOCTORED.json`): **not device data**, its numbers never to be used. With it the record check prints one false line, `inputs.recognition is among the files given = false`, as it should: the doctored copy is not the camera report `b4.json` names. On the Frame there is no doctored file and every line must be true.

The cloud has no SteamVR, no journal, no Bluetooth and no camera service: the readings of Part 0 steps 9 to 11 and the click lines print there what is shown below, which says only that the blocks are well formed. Script SHA-256 for the extraction outputs: `302e79366fcfe1aaae3b644fd38b0a2ac9042e97e1403df2284eb66c2b6da6c8`.

## Part 0 step 2, the tree (the cloud checkout's commit; on the Frame `779f0e76767c9c8f356990fae70d338829fa856e`)

```text
6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
(exit 0)
```

## Part 0 step 3, the manifest and the binaries (the cloud's digests; the helper is the stand-in)

```text
{
  "commit": "6268a6ffb3cce92b1a2c9d0d0558333ddee19b83",
  "differences": [],
  "exit_code": 0,
  "groups": [
    "agent",
    "assets",
    "bridge",
    "camera_hud",
    "modules",
    "native_sources",
    "scripts"
  ],
  "manifest": "artifacts/camera-hud/checkpoint-manifest.json",
  "manifest_sha256": "d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d",
  "report_kind": "checkpoint_manifest_verification",
  "scope": "Pins software identity only (checkout, interpreter, packages, the SteamVR package and the bridge built on this machine); not device, Frame, physical-display or qualification evidence",
  "status": "verified"
}
d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d  artifacts/camera-hud/checkpoint-manifest.json
381997faef551b4f3099e70fd7d5e67bec7895f3c75ffa7f13ffa2a2ee8d3142  artifacts/camera-helper/sightcircuit-camera-helper
7324e1a5efe4c31f88ca3b34e8a1685ed200a191dead7dd654f6a7ca35e80d7c  artifacts/overlay-bridge/sightcircuit-overlay-bridge
4faedabca02668bf37d8b9c5065556f81e59b7c7c735093e5bb5f83301dec29a  artifacts/presence-watcher/sightcircuit-presence-watcher
(exit 0)
```

## Part 0 step 4, the validation (summarised: the whole report is long)

```text
validate exit 0 in 111.3 s; "status": "validated", "schema_version": 9; parts camera, camera_panel, camera_end, presence_end, synthetic_rows, synthetic_boxes, synthetic_targets, synthetic_picture, window_boxes, window_l_d4, window_l_d5, window_canary, window_targets each ok: true; camera_opened, images_saved and pixels_in_report false
```

On the Frame the validation is not run again while the boot is still `ca8b1f76` (it ran there on 2026-12-08: 107 s, `validated`, 13 of 13).

## Part 0 step 5, the seed picture

```text
c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4  .cache/sightcircuit/evaluation/darknet-horses.jpg
(exit 0)
```

## Part 0 step 6, the folder: a sitting 1's six files and nothing else

```text
l-d3.go
l-d3.json
scope-L-D3.json
scope-stop-run.json
stop-run.go
stop-run.json
(exit 0)
```

Made for the rehearsal by running the issued card's L-D3 and Stop run blocks first, under the same manifest.

## Part 0 step 7, the script's digest

```text
extract_sitting.py: OK
check exit 0
(exit 0)
```

## Part 0 step 8, the run terminal's environment (the Frame: `DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000`, `700 steamos`)

```text
DISPLAY= XDG_RUNTIME_DIR=<scratch>/rxdg
700 root
(exit 0)
```

## Part 0 step 9, the process reading, first block (no SteamVR in the cloud)

```text
(nothing printed)
(exit 1)
```

## Part 0 step 9, XRService by its command line: nothing running

```text
XRService: not found
(exit 0)
```

## Part 0 step 9, XRService by its command line: with a stand-in process started as `XRService --stand-in`

```text
XRService 13674 Sat Dec 12 17:46:55 2026
(exit 0)
```

The Frame prints XRService's own process id and start time (at the end of sitting 1: 809526, 2026-12-12 11:55:22 EST).

## Part 0 step 9, the main steamwebhelper: nothing running

```text
main steamwebhelper: not found
(exit 0)
```

## Part 0 step 9, the main steamwebhelper: with stand-ins (a script `steam`, its child `steamwebhelper`, that child's own child, and one more `steamwebhelper` that is no child of steam)

```text
main steamwebhelper 13680 Sat Dec 12 17:46:55 2026 (child of steam 13677)
(exit 0)
```

Only the direct child of steam is printed.

## Part 0 step 9, the session: with stand-ins named `gamescope-wl`, `Xwayland :0` and `Xwayland :1`

```text
13676 Sat Dec 12 17:46:55 2026 Xwayland        Xwayland :0 -rootless -terminate
13678 Sat Dec 12 17:46:55 2026 gamescope-wl    gamescope-wl --stand-in
13679 Sat Dec 12 17:46:55 2026 Xwayland        Xwayland :1
(exit 0)
```

Without stand-ins the block printed nothing. On the Frame, read the gamescope-wl line and the Xwayland line whose arguments begin `:0`.

## Part 0 step 9 (1), the fixed search for the tracking service, the letters still in place

```text
(nothing printed)
(exit 1)
```

standard error:

```text
Failed to parse timestamp: YYYY-MM-DD HH:MM:SS
```

## Part 0 step 9 (1), the fixed search, with `SINCE="2026-12-12 11:55:22"` (the cloud has no journal)

```text
(nothing printed)
(exit 1)
```

standard error:

```text
No journal files were found.
```

## Part 0 step 9 (3), the passthrough lines, with a time filled in (the cloud has no journal)

```text
(nothing printed)
(exit 1)
```

standard error:

```text
No journal files were found.
```

## Part 0 step 10, the input listing (a container has neither)

```text
input devices exit 1
bluetoothctl not found
(exit 0)
```

## Part 0 step 10, the input listing with a stand-in `bluetoothctl` that prints two `Device <address> <name>` lines

```text
input devices exit 1
Example Presenter
Example Mouse
paired exit 0
(exit 0)
```

## Part 0 step 10, the connected reading (no `bluetoothctl` in the cloud)

```text
bluetoothctl not found
(exit 0)
```

## Part 0 step 10, the connected reading with the same stand-in `bluetoothctl`: names only

```text
Example Presenter
Example Mouse
connected exit 0
(exit 0)
```

On the Frame the expected output is `connected exit 0` alone: no device connected.

## Part 0 step 11, the five busiest processes (the cloud container's own)

```text
1.3 % claude
0.0 % process_api
0.0 % kthreadd
0.0 % pool_workqueue_release
0.0 % kworker/R-rcu_gp
(exit 0)
```

## Part 0 step 11, the fan controller's warnings over ten and over two minutes (the cloud has no journal: two zeros)

```text
0
0
(exit 1)
```

standard error:

```text
No journal files were found.
No journal files were found.
```

## "The order of a step", the click lines, with a time filled in (the cloud has no journal)

```text
(nothing printed)
(exit 1)
```

standard error:

```text
No journal files were found.
```

## The journal blocks' patterns, tried on sample lines written from the Frame manager's quotations of 2026-12-12 (a stand-in text, **not a journal**)

```text
# The card's grep patterns tried on sample lines written from the Frame manager's quotations of 2026-12-12 (a stand-in text, not a journal)
## the fixed search for the tracking service (Part 0 step 9 (1)): grep exit 0
2026-12-12T11:52:39-0500 frame XRService[2392]: SIGXCPU handler called on thread TrackingCamPoll (tid 338318)
2026-12-12T11:52:39-0500 frame select_steamvr.sh[1234]: [XRServiceManager] Process exited gracefully, won't restart it automatically. Awaiting potential restart
2026-12-12T11:52:39-0500 frame vrserver[2273]: AppInfoManager.ProcessDisconnected: Clearing application system.generated.xrservice PID because 2392 has exited
2026-12-12T11:52:54-0500 frame vrserver[2273]: Too long in 3DoF fallback (15.0 seconds since activation). Attempting an XRService process restart.
2026-12-12T11:52:55-0500 frame vrclient_XRService[807900]: XRService 2.19.5 startup with PID=807900

## the passthrough lines (Part 0 step 9 (3)): grep exit 0
2026-12-12T11:55:28-0500 frame XRService[809526]: Color passthrough cameras disconnected, switching Room View to use tracking cameras.

## the click lines and the bridge markers: grep exit 0
2026-12-12T11:37:37-0500 frame vrserver[2273]: New Connect message from /stand/in/artifacts/overlay-bridge/sightcircuit-overlay-bridge (VRApplication_Background) 802178
2026-12-12T11:37:38-0500 frame vrserver[2273]: AppInfoManager.ProcessDisconnected: Clearing application system.generated.sightcircuit-overlay-bridge PID because 802178 has exited
2026-12-12T11:37:38-0500 frame vrserver[2273]: New Connect message from /stand/in/artifacts/overlay-bridge/sightcircuit-overlay-bridge (VRApplication_Overlay) 802178
2026-12-12T11:39:08-0500 frame vrserver[2273]: AppInfoManager.ProcessDisconnected: Clearing application system.generated.sightcircuit-overlay-bridge PID because 802178 has exited
2026-12-12T11:37:27-0500 frame eyetracking[999]: Usercal click accepted
2026-12-12T11:46:21-0500 frame eyetracking[999]: Usercal click rejected: L too far, R too far

## the fan controller's warnings (first line's pattern): grep exit 0
1
```

The fixed search matched the five lines of the tracking service and none of the overlay bridge's; the click-lines block matched the two click lines and the bridge's four marker lines, and not the "Checking input type" line.

## The two camera checks: the tree and the helper (the cloud's commit and the stand-in's digest)

```text
6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
381997faef551b4f3099e70fd7d5e67bec7895f3c75ffa7f13ffa2a2ee8d3142  artifacts/camera-helper/sightcircuit-camera-helper
(exit 0)
```

## The probe's block, pasted on a terminal, `yes` typed after the notice (fake-backend helper)

```text
sightcircuit-camera-helper --probe-frames: activates this client's frame reader for both passthrough cameras (avCam0 and avCam1) and reads the metadata of up to 10 frame sets within 10 seconds, one pass every 200 ms. Metadata only; no images are read; this helper writes no file except one empty lock file; anything you redirect or publish falls under the owner's consent decision (licence section 3.2); if you remove the headset during the run, metadata reading continues until the time bound. Watch passthrough during the run and for at least 10 seconds afterwards.
Type yes to continue: yes
Saved <scratch>/rhome/sightcircuit/artifacts/camera-probe/phase-b-KK9QMg
(exit 0)
```

Its run directory held `build-report.json`, `describe.json`, `ended.txt`, `exit-code.txt` (`0`), `probe.ndjson`, `revision.txt`, `started.txt`; in `probe.ndjson` 1 hello, 2 controls, 10 frame_set and 1 final record with `outcome` `ok`, `exit_code` 0, `cleanup_ok` true, `passes` 10, `frame_sets` 10, `format_changed` false, the reader activated and deactivated, `pixels_read`, `images_saved`, `controls_written` and `led_written` false; hello `core_limit_zero` and `not_dumpable` true. The format, the digests and the calibration are the fake's.

## The probe's block run with no terminal: refused before anything is read

```text
Saved <scratch>/rhome/sightcircuit/artifacts/camera-probe/phase-b-FENovc
(exit 0)
```

standard error:

```text
sightcircuit-camera-helper --probe-frames: activates this client's frame reader for both passthrough cameras (avCam0 and avCam1) and reads the metadata of up to 10 frame sets within 10 seconds, one pass every 200 ms. Metadata only; no images are read; this helper writes no file except one empty lock file; anything you redirect or publish falls under the owner's consent decision (licence section 3.2); if you remove the headset during the run, metadata reading continues until the time bound. Watch passthrough during the run and for at least 10 seconds afterwards.
sightcircuit-camera-helper: stdin is not a terminal; confirmation is required and cannot be given.
```

Its `exit-code.txt` held `5`, and the final record had no pass and no frame set. On the Frame the block is pasted into the run terminal.

## The 10-second check's block, pasted on a terminal, `yes` typed after the notice and the bounds line (fake-backend helper)

```text
sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step. Type yes to continue.
Bounds: 50 frames, 10 seconds, 5 frames a second, cameras 0.
Type yes to continue: yes
{
  "report_kind": "camera_recognition",
  "schema_version": 5,
  "mode": "recognize",
  "status": "recognized",
  "exit_code": 0,
  "cleanup_ok": true,
  "images_saved": false,
  "pixels_in_report": false,
  "display_started": false,
  "overlay_requested": false,
  "source_kind": "arcturus_camera_export",
  …   (3487 more lines of the report, not reproduced)
}
check exit 0
(exit 0)
```

The report `artifacts/camera/sitting-2-check-01.json`: `status` `recognized`, no `reason`, `exit_code` 0, `frames_received` and `frames_processed` 50, `helper_end.reason` `max_frames`, `capture.helper_exit_code` 0, `cleanup_ok`, `core_limit_zero`, `not_dumpable` true, `images_saved`, `pixels_in_report`, `display_started`, `overlay_requested` false, schema 5, `prime_ms` 0.934, `capture.contract_digest` checkout and helper both `947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b`; `pixel_path` `cpu_linear` and backend `fake` (the Frame: `gpu_convert`, `sdk`); the first frame 260.6 ms after the run's start (a cloud time).

## The 10-second check's block typed again: the name is taken, nothing is launched

```text
check exit 1
(exit 0)
```

## Step 1, L-D3 again: the staging block with the `-2` names

```text
{
  "commit": "6268a6ffb3cce92b1a2c9d0d0558333ddee19b83",
  "differences": [],
  "exit_code": 0,
  "groups": [
    "agent",
    "assets",
    "bridge",
    "camera_hud",
    "modules",
    "native_sources",
    "scripts"
  ],
  "manifest": "artifacts/camera-hud/checkpoint-manifest.json",
  "manifest_sha256": "d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d",
  "report_kind": "checkpoint_manifest_verification",
  "scope": "Pins software identity only (checkout, interpreter, packages, the SteamVR package and the bridge built on this machine); not device, Frame, physical-display or qualification evidence",
  "status": "verified"
}
{
  "alignment": null,
  "approval": "acceptance-sitting-L-D3-2",
  "created_utc": "2026-12-12T17:50:28Z",
  "deadline_utc": "2026-12-12T18:50:28Z",
  "hud_config_id": "head-fixed-box-panel-v1",
  "hud_config_sha256": "fdf848dd3c31b8ee80f3b165b0fc997bcee34e5dfd2aa70861d1028ac3c6c9c2",
  "manifest_sha256": "d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d",
  "max_seconds": 120,
  "presence_watch": false,
  "record": "artifacts/camera-hud/acceptance/scope-L-D3-2.json",
  "region": null,
  "report_kind": "one_run_scope_record",
  "revision": "6268a6ffb3cce92b1a2c9d0d0558333ddee19b83",
  "rotation": null,
  "run_id": "a30ef8ebca3007941bb4d3dde14b8cef",
  "runner": "camera_hud",
  "schema_version": 2,
  "source": "synthetic",
  "statement": "One-run scope record: a procedural control, not a cryptographic one. It opens no gate and is not an approval; the owner's approval in the Frame manager's session is the authority.",
  "status": "written",
  "step": "L-D3"
}
(exit 0)
```

## Step 1, L-D3 again: the extraction of `l-d3-2.json`

```text
== file 1: l-d3-2.json
  bytes = 16442
  sha256 = 5e10c843ab4b6dd0fa50fcf7d10db18711fd105888a6df9763d95c9fa45fb8f6
  report_kind = camera_hud_synthetic_boxes
 -- A. the rule between steps (read before staging the next step)
  status = completed
  reason = schedule
  error_type = null
  command.exit_code = 0
  command.refusal = null
  command.remedy = null
  complete = true
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = L-D3
  window.flow = synthetic_boxes
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = 31.401
  window.final_answers.right_way_up = yes
  window.final_answers.see_through = yes
  window.final_answers.counter_advances = yes
  window.final_answers.blank_in_each_pause = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D3 (rows L-D3 and G9)
  updates.requested = 405
  updates.acknowledged_presented = 405
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  config.tile_px = 512,512
  end.elapsed_ms = 90000.228
  stops.requested = 3
  stops.reached = 3
  stops.expired = 3
  stops.within_bound = true
  stops.keepalives_sent = 3
  frame_expired.count = 3
  stops.events.0.expired = true
  stops.events.0.hide_called_within_poll = true
  stops.events.0.hide_returned_within_allowance = true
  stops.events.0.hide_ok = true
  stops.events.0.settled_within_allowance = true
  stops.events.0.api_visible_after_hide = false
  stops.events.0.withdrawal_settled = true
  stops.events.0.settled_by = api_reading
  stops.events.0.texture_cleared = false
  stops.events.0.within_bound = true
  stops.events.1.expired = true
  stops.events.1.hide_called_within_poll = true
  stops.events.1.hide_returned_within_allowance = true
  stops.events.1.hide_ok = true
  stops.events.1.settled_within_allowance = true
  stops.events.1.api_visible_after_hide = false
  stops.events.1.withdrawal_settled = true
  stops.events.1.settled_by = api_reading
  stops.events.1.texture_cleared = false
  stops.events.1.within_bound = true
  stops.events.2.expired = true
  stops.events.2.hide_called_within_poll = true
  stops.events.2.hide_returned_within_allowance = true
  stops.events.2.hide_ok = true
  stops.events.2.settled_within_allowance = true
  stops.events.2.api_visible_after_hide = false
  stops.events.2.withdrawal_settled = true
  stops.events.2.settled_by = api_reading
  stops.events.2.texture_cleared = false
  stops.events.2.within_bound = true
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 10.856
  stops.events.0.hide_returned_after_deadline_ms = 10.912
  stops.events.1.hide_called_after_deadline_ms = 9.631
  stops.events.1.hide_returned_after_deadline_ms = 9.69
  stops.events.2.hide_called_after_deadline_ms = 12.07
  stops.events.2.hide_returned_after_deadline_ms = 12.133
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 304.54    (from the window's Start click to the window reading the first frame the bridge presented)
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.bridge_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000577
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.291381
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.102377
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.09512
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  scope_record.run_id = a30ef8ebca3007941bb4d3dde14b8cef
  scope_record.approval = acceptance-sitting-L-D3-2
(exit 0)
```

## Step 2, L-D2: the extraction

```text
== file 1: l-d2.json
  bytes = 11767
  sha256 = 650350f0583147a96e5235a9265602eb9da2e1fb3b4d0bd442ed4142688a70fa
  report_kind = camera_hud_synthetic_picture
 -- A. the rule between steps (read before staging the next step)
  status = completed
  reason = schedule
  error_type = null
  command.exit_code = 0
  command.refusal = null
  command.remedy = null
  complete = true
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = L-D2
  window.flow = canary_picture
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = 31.308
  window.final_answers.picture_solid = yes
  window.final_answers.print_held = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D2 (rows L-D2 and G8), the display report
  updates.requested = 650
  updates.acknowledged_presented = 650
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  picture.seed_id = darknet-horses
  picture.sha256 = c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4
  picture.presented = 650
  derived picture_presented_span_ms = 129800.233
  window.paired.camera_script = canary
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 204385
  window.paired.camera_report.sha256 = 8608d3b108b1bbc8fe597b3a1dfcc357aa2bbe7064a810605a8467a51d4353e1
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 375.218
  window.paired.canary.label = horse
  window.paired.canary.frames = 150
  window.paired.canary.frames_panel_only = 71
  window.paired.canary.label_frames_panel_only = 0
  window.paired.canary.frames_print = 79
  window.paired.canary.label_frames_print = 0
  window.paired.canary.frames_outside_picture = 0
  window.paired.canary.no_label_while_panel_only = true
  window.paired.canary.print_detected = false
  derived start_to_first_presented_ms = 305.856    (from the window's Start click to the window reading the first frame the bridge presented (the picture))
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.bridge_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.00073
  bridge.final_report.retirement_times.settle_after_hide_ms = 504.196167
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.099104
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.064803
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  scope_record.run_id = 49a9cb464ff351fed425ab3d13e361d6
  scope_record.approval = acceptance-sitting-L-D2
== file 2: l-d2-camera.json
  bytes = 204385
  sha256 = 8608d3b108b1bbc8fe597b3a1dfcc357aa2bbe7064a810605a8467a51d4353e1
  report_kind = camera_recognition
 -- A. the camera run beside the display (L-D2's or B4's camera report)
  status = recognized
  reason = <absent>
  exit_code = 0
  cleanup_ok = true
  frames_received = 150
  frames_processed = 150
  stale_inputs_skipped = 0
  pending_frames_replaced = 0
  helper_end.reason = max_frames
  capture.helper_exit_code = 0
  core_limit_zero = true
  not_dumpable = true
  target_label = horse
  labels_seen = bottle,chair,tvmonitor
 -- B. B4 condition 2 reads: status recognized, cleanup_ok true, presence_watch armed true, refusal null, cleanup_ok true, lost null, and no state_known false
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.cleanup_ok = true
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.state_known = <absent>
  presence_watch.ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  guide.script = canary
  guide.ended_by = helper
  guide.out_of_time = false
  guide.watch = held
  guide.observations.passthrough_after = unchanged
  guide.observations.watch_seconds_elapsed = 31.308
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 26.267
  inference_ms.p95 = 34.417
  inference_ms.max = 78.066
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 35.667
  processing_ms.max = 80.616
  input_age_ms.max = 2.26
== across the files given
  all 2 files given were read = true
  camera report named by l-d2.json is among the files given = true    (compared by SHA-256)
  SV7 one commit and one manifest digest in all 1 reports and records that name them = not checked    (fewer than two of the files given name a commit and a manifest digest)
(exit 0)
```

## Step 3, B4: the solver block

```text
solver exit 1
(exit 0)
```

## Step 3, B4: the solver block typed again

```text
exists, the solver did not run: artifacts/camera-hud/acceptance/b4-solve.json
(exit 0)
```

## Step 3, B4: the extraction

```text
== file 1: b4.json
  bytes = 28509
  sha256 = 82022dd2283349d13db0e69b9dd71c0fc1fbc0b9f4aa63d6bfac345a3dfdeb33
  report_kind = camera_hud_synthetic_targets
 -- A. the rule between steps (read before staging the next step)
  status = completed
  reason = schedule
  error_type = null
  command.exit_code = 0
  command.refusal = null
  command.remedy = null
  complete = true
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = B4
  window.flow = alignment_targets
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = 31.399
  window.final_answers.held_in_each_box = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step B4 (its six pass conditions), the display report
    (1) complete, stops.within_bound, cleanup.bridge_ok
  complete = true
  stops.within_bound = true
  cleanup.bridge_ok = true
  updates.requested = 480
  updates.acknowledged_presented = 480
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  stops.requested = 4
  stops.reached = 4
  stops.expired = 4
  stops.within_bound = true
  stops.keepalives_sent = 4
  frame_expired.count = 4
  stops.events.0.expired = true
  stops.events.0.hide_called_within_poll = true
  stops.events.0.hide_returned_within_allowance = true
  stops.events.0.hide_ok = true
  stops.events.0.settled_within_allowance = true
  stops.events.0.api_visible_after_hide = false
  stops.events.0.withdrawal_settled = true
  stops.events.0.settled_by = api_reading
  stops.events.0.texture_cleared = false
  stops.events.0.within_bound = true
  stops.events.1.expired = true
  stops.events.1.hide_called_within_poll = true
  stops.events.1.hide_returned_within_allowance = true
  stops.events.1.hide_ok = true
  stops.events.1.settled_within_allowance = true
  stops.events.1.api_visible_after_hide = false
  stops.events.1.withdrawal_settled = true
  stops.events.1.settled_by = api_reading
  stops.events.1.texture_cleared = false
  stops.events.1.within_bound = true
  stops.events.2.expired = true
  stops.events.2.hide_called_within_poll = true
  stops.events.2.hide_returned_within_allowance = true
  stops.events.2.hide_ok = true
  stops.events.2.settled_within_allowance = true
  stops.events.2.api_visible_after_hide = false
  stops.events.2.withdrawal_settled = true
  stops.events.2.settled_by = api_reading
  stops.events.2.texture_cleared = false
  stops.events.2.within_bound = true
  stops.events.3.expired = true
  stops.events.3.hide_called_within_poll = true
  stops.events.3.hide_returned_within_allowance = true
  stops.events.3.hide_ok = true
  stops.events.3.settled_within_allowance = true
  stops.events.3.api_visible_after_hide = false
  stops.events.3.withdrawal_settled = true
  stops.events.3.settled_by = api_reading
  stops.events.3.texture_cleared = false
  stops.events.3.within_bound = true
    (2) is read from the camera report (give it in the same call)
    (3) window.final_answers.held_in_each_box; (4) window.watch.state and .answer (section A)
    (5) the alignment as the window's solve read it; the staging values come from the solver's output
  window.paired.alignment.status = refused
  window.paired.alignment.for_scope_record = false
  window.paired.alignment.refusals = target_right_too_few_frames,target_down_too_few_frames
  window.paired.alignment.caution = []
  window.paired.alignment.staging = false
  window.paired.alignment.rotation = 90
  window.paired.camera_script = targets
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 209891
  window.paired.camera_report.sha256 = 9894e1054cbbc0102c7d6a383ace4cd065e086af25786cd8923995ae65ff3bd1
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 358.511
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 8.656
  stops.events.0.hide_returned_after_deadline_ms = 8.693
  stops.events.1.hide_called_after_deadline_ms = 9.025
  stops.events.1.hide_returned_after_deadline_ms = 9.069
  stops.events.2.hide_called_after_deadline_ms = 9.586
  stops.events.2.hide_returned_after_deadline_ms = 9.617
  stops.events.3.hide_called_after_deadline_ms = 11.975
  stops.events.3.hide_returned_after_deadline_ms = 12.018
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 284.244    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.bridge_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000802
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.655636
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.095565
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.085611
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  scope_record.run_id = a5819a5a4a284503edad4cb9ca5afa79
  scope_record.approval = acceptance-sitting-B4
== file 2: b4-camera.json
  bytes = 209891
  sha256 = 9894e1054cbbc0102c7d6a383ace4cd065e086af25786cd8923995ae65ff3bd1
  report_kind = camera_recognition
 -- A. the camera run beside the display (L-D2's or B4's camera report)
  status = recognized
  reason = <absent>
  exit_code = 0
  cleanup_ok = true
  frames_received = 150
  frames_processed = 150
  stale_inputs_skipped = 0
  pending_frames_replaced = 0
  helper_end.reason = max_frames
  capture.helper_exit_code = 0
  core_limit_zero = true
  not_dumpable = true
  target_label = bottle
  labels_seen = bottle,chair,tvmonitor
 -- B. B4 condition 2 reads: status recognized, cleanup_ok true, presence_watch armed true, refusal null, cleanup_ok true, lost null, and no state_known false
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.cleanup_ok = true
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.state_known = <absent>
  presence_watch.ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  guide.script = targets
  guide.ended_by = helper
  guide.out_of_time = false
  guide.watch = held
  guide.observations.passthrough_after = unchanged
  guide.observations.watch_seconds_elapsed = 31.399
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 25.972
  inference_ms.p95 = 31.493
  inference_ms.max = 72.974
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 32.659
  processing_ms.max = 75.386
  input_age_ms.max = 3.332
== file 3: b4-solve.json
  bytes = 3439
  sha256 = 954635bff2d7c6eff664265d2b13259eca7c5332ff2ab58a5b1f26632e35de1c
  report_kind = camera_hud_alignment_solution
 -- the alignment solver's output (B4 condition 5)
  status = refused
  refusals = target_right_too_few_frames,target_down_too_few_frames
  for_scope_record = false
  not_for_scope_record = null
  caution = []
  rotation = 90
  inputs.display.sha256 = 82022dd2283349d13db0e69b9dd71c0fc1fbc0b9f4aa63d6bfac345a3dfdeb33
  inputs.display.bytes = 28509
  inputs.recognition.sha256 = 9894e1054cbbc0102c7d6a383ace4cd065e086af25786cd8923995ae65ff3bd1
  inputs.recognition.bytes = 209891
  given.rotation = <absent>
  command.exit_code = 1
  given.alignment present = false    (its numbers are read with --given, not printed here)
  given.region present = false
== across the files given
  all 3 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve.json inputs.recognition is among the files given = true    (compared by SHA-256)
  SV7 one commit and one manifest digest in all 1 reports and records that name them = not checked    (fewer than two of the files given name a commit and a manifest digest)
(exit 0)
```

## The hand-over on the real (refused) solve, with the printf line and the guarded L-D4 staging in one command

```text
hand-over NOT set: stage nothing, ask the coordinator
SOLVE=artifacts/camera-hud/acceptance/b4-solve.json region_numbers=0 alignment_numbers=0 check=cbe5cfdf7c2118a9
(exit 1)
```

## The printf line in a shell where the hand-over block was not typed

```text
SOLVE= region_numbers=0 alignment_numbers=0 check=cbe5cfdf7c2118a9
(exit 0)
```

## The hand-over on the doctored solve (NOT DEVICE DATA), with the printf line and the L-D4 staging

```text
REGION equals given.region = true; given.rotation is 90 = true
hand-over set
SOLVE=artifacts/camera-hud/acceptance/b4-solve-DOCTORED.json region_numbers=4 alignment_numbers=5 check=8f503a79e78c5e74
{
  "commit": "6268a6ffb3cce92b1a2c9d0d0558333ddee19b83",
  "differences": [],
  "exit_code": 0,
  "groups": [
    "agent",
    "assets",
    "bridge",
    "camera_hud",
    "modules",
    "native_sources",
    "scripts"
  ],
  "manifest": "artifacts/camera-hud/checkpoint-manifest.json",
  "manifest_sha256": "d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d",
  "report_kind": "checkpoint_manifest_verification",
  "scope": "Pins software identity only (checkout, interpreter, packages, the SteamVR package and the bridge built on this machine); not device, Frame, physical-display or qualification evidence",
  "status": "verified"
}
{
  "alignment": {
    "offset_x": 0.0,
    "offset_y": 0.0,
    "scale_x": 1.066667,
    "scale_y": 1.075,
    "turn": 0
  },
  "approval": "acceptance-sitting-L-D4",
  "created_utc": "2026-12-12T17:59:01Z",
  "deadline_utc": "2026-12-12T18:59:01Z",
  "hud_config_id": "head-fixed-box-panel-v1",
  "hud_config_sha256": "fdf848dd3c31b8ee80f3b165b0fc997bcee34e5dfd2aa70861d1028ac3c6c9c2",
  "manifest_sha256": "d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d",
  "max_seconds": 40,
  "presence_watch": true,
  "record": "artifacts/camera-hud/acceptance/scope-L-D4.json",
  "region": [
    0.07,
    0.33,
    0.93,
    0.97
  ],
  "report_kind": "one_run_scope_record",
  "revision": "6268a6ffb3cce92b1a2c9d0d0558333ddee19b83",
  "rotation": 90,
  "run_id": "56f48ae4fa168c8eb428979ac3d7af8a",
  "runner": "camera_hud",
  "schema_version": 2,
  "source": "arcturus_camera_left",
  "statement": "One-run scope record: a procedural control, not a cryptographic one. It opens no gate and is not an approval; the owner's approval in the Frame manager's session is the authority.",
  "status": "written",
  "step": "L-D4"
}
(exit 0)
```

## Step 4, L-D4: the record against the solve (as printed, against the doctored solve)

```text
REGION equals given.region = true; given.rotation is 90 = true
hand-over set
== file 1: b4.json
  bytes = 28509
  sha256 = 82022dd2283349d13db0e69b9dd71c0fc1fbc0b9f4aa63d6bfac345a3dfdeb33
  report_kind = camera_hud_synthetic_targets
 -- A. the rule between steps (read before staging the next step)
  status = completed
  reason = schedule
  error_type = null
  command.exit_code = 0
  command.refusal = null
  command.remedy = null
  complete = true
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = B4
  window.flow = alignment_targets
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = 31.399
  window.final_answers.held_in_each_box = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step B4 (its six pass conditions), the display report
    (1) complete, stops.within_bound, cleanup.bridge_ok
  complete = true
  stops.within_bound = true
  cleanup.bridge_ok = true
  updates.requested = 480
  updates.acknowledged_presented = 480
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  stops.requested = 4
  stops.reached = 4
  stops.expired = 4
  stops.within_bound = true
  stops.keepalives_sent = 4
  frame_expired.count = 4
  stops.events.0.expired = true
  stops.events.0.hide_called_within_poll = true
  stops.events.0.hide_returned_within_allowance = true
  stops.events.0.hide_ok = true
  stops.events.0.settled_within_allowance = true
  stops.events.0.api_visible_after_hide = false
  stops.events.0.withdrawal_settled = true
  stops.events.0.settled_by = api_reading
  stops.events.0.texture_cleared = false
  stops.events.0.within_bound = true
  stops.events.1.expired = true
  stops.events.1.hide_called_within_poll = true
  stops.events.1.hide_returned_within_allowance = true
  stops.events.1.hide_ok = true
  stops.events.1.settled_within_allowance = true
  stops.events.1.api_visible_after_hide = false
  stops.events.1.withdrawal_settled = true
  stops.events.1.settled_by = api_reading
  stops.events.1.texture_cleared = false
  stops.events.1.within_bound = true
  stops.events.2.expired = true
  stops.events.2.hide_called_within_poll = true
  stops.events.2.hide_returned_within_allowance = true
  stops.events.2.hide_ok = true
  stops.events.2.settled_within_allowance = true
  stops.events.2.api_visible_after_hide = false
  stops.events.2.withdrawal_settled = true
  stops.events.2.settled_by = api_reading
  stops.events.2.texture_cleared = false
  stops.events.2.within_bound = true
  stops.events.3.expired = true
  stops.events.3.hide_called_within_poll = true
  stops.events.3.hide_returned_within_allowance = true
  stops.events.3.hide_ok = true
  stops.events.3.settled_within_allowance = true
  stops.events.3.api_visible_after_hide = false
  stops.events.3.withdrawal_settled = true
  stops.events.3.settled_by = api_reading
  stops.events.3.texture_cleared = false
  stops.events.3.within_bound = true
    (2) is read from the camera report (give it in the same call)
    (3) window.final_answers.held_in_each_box; (4) window.watch.state and .answer (section A)
    (5) the alignment as the window's solve read it; the staging values come from the solver's output
  window.paired.alignment.status = refused
  window.paired.alignment.for_scope_record = false
  window.paired.alignment.refusals = target_right_too_few_frames,target_down_too_few_frames
  window.paired.alignment.caution = []
  window.paired.alignment.staging = false
  window.paired.alignment.rotation = 90
  window.paired.camera_script = targets
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 209891
  window.paired.camera_report.sha256 = 9894e1054cbbc0102c7d6a383ace4cd065e086af25786cd8923995ae65ff3bd1
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 358.511
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 8.656
  stops.events.0.hide_returned_after_deadline_ms = 8.693
  stops.events.1.hide_called_after_deadline_ms = 9.025
  stops.events.1.hide_returned_after_deadline_ms = 9.069
  stops.events.2.hide_called_after_deadline_ms = 9.586
  stops.events.2.hide_returned_after_deadline_ms = 9.617
  stops.events.3.hide_called_after_deadline_ms = 11.975
  stops.events.3.hide_returned_after_deadline_ms = 12.018
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 284.244    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.bridge_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000802
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.655636
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.095565
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.085611
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  scope_record.run_id = a5819a5a4a284503edad4cb9ca5afa79
  scope_record.approval = acceptance-sitting-B4
== file 2: b4-camera.json
  bytes = 209891
  sha256 = 9894e1054cbbc0102c7d6a383ace4cd065e086af25786cd8923995ae65ff3bd1
  report_kind = camera_recognition
 -- A. the camera run beside the display (L-D2's or B4's camera report)
  status = recognized
  reason = <absent>
  exit_code = 0
  cleanup_ok = true
  frames_received = 150
  frames_processed = 150
  stale_inputs_skipped = 0
  pending_frames_replaced = 0
  helper_end.reason = max_frames
  capture.helper_exit_code = 0
  core_limit_zero = true
  not_dumpable = true
  target_label = bottle
  labels_seen = bottle,chair,tvmonitor
 -- B. B4 condition 2 reads: status recognized, cleanup_ok true, presence_watch armed true, refusal null, cleanup_ok true, lost null, and no state_known false
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.cleanup_ok = true
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.state_known = <absent>
  presence_watch.ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  guide.script = targets
  guide.ended_by = helper
  guide.out_of_time = false
  guide.watch = held
  guide.observations.passthrough_after = unchanged
  guide.observations.watch_seconds_elapsed = 31.399
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 25.972
  inference_ms.p95 = 31.493
  inference_ms.max = 72.974
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 32.659
  processing_ms.max = 75.386
  input_age_ms.max = 3.332
== file 3: b4-solve-DOCTORED.json
  bytes = 5986
  sha256 = 2bd218464c72d159cb8aeeea0b68eb9a0a85e3e3c74efdfe1266628bbd1e0fa7
  report_kind = camera_hud_alignment_solution
 -- the alignment solver's output (B4 condition 5)
  status = solved
  refusals = []
  for_scope_record = true
  not_for_scope_record = null
  caution = worst_case_x_over_bottle_size
  rotation = 90
  inputs.display.sha256 = 82022dd2283349d13db0e69b9dd71c0fc1fbc0b9f4aa63d6bfac345a3dfdeb33
  inputs.display.bytes = 28509
  inputs.recognition.sha256 = 7fdbe0f6ca1430e04811ccd10b2dd1349701a3769f02b8acd070e04179b3b803
  inputs.recognition.bytes = 126254
  given.rotation = 90
  command.exit_code = 0
  given.alignment present = true    (its numbers are read with --given, not printed here)
  given.region present = true
== file 4: scope-L-D4.json
  bytes = 1049
  sha256 = b7c04bdb13050ab16bcafa43cdbee9b49262e0870966494a00b370239dd948a6
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D4
  source = arcturus_camera_left
  max_seconds = 40
  presence_watch = true
  rotation = 90
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  run_id = 56f48ae4fa168c8eb428979ac3d7af8a
  approval = acceptance-sitting-L-D4
  created_utc = 2026-12-12T17:59:01Z
  deadline_utc = 2026-12-12T18:59:01Z
  region present = true
  alignment present = true
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = false    (compared by SHA-256)
  scope-L-D4.json alignment equals b4-solve-DOCTORED.json given.alignment = true
  scope-L-D4.json region equals b4-solve-DOCTORED.json given.region = true
  scope-L-D4.json rotation equals b4-solve-DOCTORED.json given.rotation = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
    manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
(exit 0)
```

## Step 4, L-D4: the extraction (standby scripted 26 s after the watcher started)

```text
== file 1: l-d4.json
  bytes = 39624
  sha256 = f00c18bf311e268de35b36d7adc6ccac14fac5f5516eced2e8cc10a6f91c5805
  report_kind = camera_hud_stage
 -- A. the rule between steps (read before staging the next step)
  status = presence_ended
  reason = standby
  error_type = null
  command.exit_code = 0
  command.refusal = null
  command.remedy = null
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = L-D4
  window.flow = camera_l_d4
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = headset_back_on
  window.watch.seconds_counted = 31.303
  window.final_answers.boxed_and_named = yes
  window.final_answers.gone_on_turn_away = yes
  window.final_answers.panel_gone_after_removal = yes
  window.final_answers.box_on_bottle_1_centre = on
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D4 (rows L-D4 / L-D5 and G10)
  target.label = bottle
  target.found = false
  target.named_fraction = 0.0
  target.longest_gap_seconds = null
  target.window_start_seconds = null
  target.window_seconds = 60.0
  target.void = null
  window.places[1] centre: asks = true, answer = on
  window.places[2] out_of_view: asks = false, answer = null
  window.places[3] in_view: asks = false, answer = null
  window.places[4] out_of_view: asks = false, answer = null
  window.places[5] in_view: asks = false, answer = null
  window.places[6] out_of_view: asks = false, answer = null
  window.places[7] in_view: asks = false, answer = null
  window.places[8] remove: asks = false, answer = null
  labels.basis = bridge_frame_presented_hide_show_and_expiry_lines
  labels.target_label = bottle
  labels.spells_dropped = 0
  labels.target_spells_dropped = 0
  frame_expired.count = 0
  frame_expired.recorded = 0
  frames.written_past_deadline = 0
    (frame_expired is also written up to about a second after a take-down, for a tile already down, during an upload when the shown tile's or the new frame's deadline passes before it returns, and when frames stop; its count neither shows nor rules out that the box went at a turn: sent, not judged)
  labels.rows[bottle]: spells = 31, display_seconds = 9.378, longest_gap_seconds = 1.402
  labels.rows[chair]: spells = 1, display_seconds = 0.21, longest_gap_seconds = 17.652
  labels.rows[tvmonitor]: spells = 33, display_seconds = 13.361, longest_gap_seconds = 0.607
  marks.recorded, ms from labels.run_start_ns: centre 109.709, out_of_view 5108.953, in_view 8108.899, out_of_view 10108.922, in_view 13108.945, out_of_view 15108.912, in_view 18108.911, remove 20108.957
    (target bottle: 31 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 5108.953 ms (source cue): the interval running at the mark ends at 5347.793 ms, 238.84 ms after the mark; intervals overlapping 7108.953 ms to the next in_view mark at 8108.899 ms: 1
  derived bottle out_of_view at 10108.922 ms (source cue): the interval running at the mark ends at 10350.258 ms, 241.336 ms after the mark; intervals overlapping 12108.922 ms to the next in_view mark at 13108.945 ms: 2
  derived bottle out_of_view at 15108.912 ms (source cue): no interval of the target running at the mark; intervals overlapping 17108.912 ms to the next in_view mark at 18108.911 ms: 1
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = true
  presence_watch.run_end_reason = standby
  presence_watch.ending_signal = enter_standby_event
  presence_watch.hide_written_after_signal_ms = 0.629
  presence_watch.bridge_hide_after_signal_ms = 0.761
  presence_watch.frames_received_after_signal = 0
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = false
  end.bridge_hide_after_end_ms = 0.309
 -- B3. the reports of helper, supervisor, worker, watcher and bridge (row G10's clean shutdown; sent, not judged)
  status = presence_ended
  reason = standby
  source.status = stopped
  source.reason = stop_requested
  source.end_reason = stop_signal
  source.presence_ended = false
  source.helper_exit_code = 130
  source.helper_exit_ok = null
  source.cleanup_ok = true
  source.frames_after_stop = 0
  source.export.status = stopped
  source.export.reason = stop_requested
  source.export.helper_exit_code = 130
  source.export.cleanup_ok = true
  source.export.supervision.status = stopped
  source.export.supervision.exit_code = 1
  source.export.supervision.cleanup_ok = true
  source.export.supervision.worker_exit_code = 130
  source.export.supervision.worker_reaped = true
  source.export.supervision.worker_tree_reaped = true
  source.export.supervision.worker_forced_termination = false
  source.export.stream.end.reason = stop_signal
  pipeline.cancelled = true
  pipeline.sink_clear_ok = true
  pipeline.sink_close_ok = true
  pipeline.capture_thread_alive = false
  presence_watch.exit_code = 0
  presence_watch.cleanup_ok = true
  bridge.worker_exit_code = 0
  bridge.final_report.exit_code = 0
  bridge.final_report.event = closed
 -- D. speed (criterion SV9)
  timings.capture_to_display_age_ms.p50 = 54.921
  timings.capture_to_display_age_ms.p95 = 69.178
  timings.capture_to_display_age_ms.max = 84.603
  timings.capture_to_display_age_ms.count = 115
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 35.818
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 38.521
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 41.457
  timings.input_age_ms.count = 130
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 541.941
  derived start_to_first_presented_box_ms.target_label = 888.612
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 458.201    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 2.59
  window.start_up.first_frame_ms = 111.576
    (from the bridge's launch)
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.source_ok = true
  cleanup.bridge_ok = true
  cleanup.sinks_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.00136
  bridge.final_report.retirement_times.settle_after_hide_ms = 504.353671
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.105235
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.009013
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  scope_record.run_id = 56f48ae4fa168c8eb428979ac3d7af8a
  scope_record.approval = acceptance-sitting-L-D4
(exit 0)
```

## Step 5, L-D5: the record against the solve (as printed, against the doctored solve)

```text
REGION equals given.region = true; given.rotation is 90 = true
hand-over set
== file 1: b4.json
  bytes = 28509
  sha256 = 82022dd2283349d13db0e69b9dd71c0fc1fbc0b9f4aa63d6bfac345a3dfdeb33
  report_kind = camera_hud_synthetic_targets
 -- A. the rule between steps (read before staging the next step)
  status = completed
  reason = schedule
  error_type = null
  command.exit_code = 0
  command.refusal = null
  command.remedy = null
  complete = true
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = B4
  window.flow = alignment_targets
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = 31.399
  window.final_answers.held_in_each_box = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step B4 (its six pass conditions), the display report
    (1) complete, stops.within_bound, cleanup.bridge_ok
  complete = true
  stops.within_bound = true
  cleanup.bridge_ok = true
  updates.requested = 480
  updates.acknowledged_presented = 480
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  stops.requested = 4
  stops.reached = 4
  stops.expired = 4
  stops.within_bound = true
  stops.keepalives_sent = 4
  frame_expired.count = 4
  stops.events.0.expired = true
  stops.events.0.hide_called_within_poll = true
  stops.events.0.hide_returned_within_allowance = true
  stops.events.0.hide_ok = true
  stops.events.0.settled_within_allowance = true
  stops.events.0.api_visible_after_hide = false
  stops.events.0.withdrawal_settled = true
  stops.events.0.settled_by = api_reading
  stops.events.0.texture_cleared = false
  stops.events.0.within_bound = true
  stops.events.1.expired = true
  stops.events.1.hide_called_within_poll = true
  stops.events.1.hide_returned_within_allowance = true
  stops.events.1.hide_ok = true
  stops.events.1.settled_within_allowance = true
  stops.events.1.api_visible_after_hide = false
  stops.events.1.withdrawal_settled = true
  stops.events.1.settled_by = api_reading
  stops.events.1.texture_cleared = false
  stops.events.1.within_bound = true
  stops.events.2.expired = true
  stops.events.2.hide_called_within_poll = true
  stops.events.2.hide_returned_within_allowance = true
  stops.events.2.hide_ok = true
  stops.events.2.settled_within_allowance = true
  stops.events.2.api_visible_after_hide = false
  stops.events.2.withdrawal_settled = true
  stops.events.2.settled_by = api_reading
  stops.events.2.texture_cleared = false
  stops.events.2.within_bound = true
  stops.events.3.expired = true
  stops.events.3.hide_called_within_poll = true
  stops.events.3.hide_returned_within_allowance = true
  stops.events.3.hide_ok = true
  stops.events.3.settled_within_allowance = true
  stops.events.3.api_visible_after_hide = false
  stops.events.3.withdrawal_settled = true
  stops.events.3.settled_by = api_reading
  stops.events.3.texture_cleared = false
  stops.events.3.within_bound = true
    (2) is read from the camera report (give it in the same call)
    (3) window.final_answers.held_in_each_box; (4) window.watch.state and .answer (section A)
    (5) the alignment as the window's solve read it; the staging values come from the solver's output
  window.paired.alignment.status = refused
  window.paired.alignment.for_scope_record = false
  window.paired.alignment.refusals = target_right_too_few_frames,target_down_too_few_frames
  window.paired.alignment.caution = []
  window.paired.alignment.staging = false
  window.paired.alignment.rotation = 90
  window.paired.camera_script = targets
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 209891
  window.paired.camera_report.sha256 = 9894e1054cbbc0102c7d6a383ace4cd065e086af25786cd8923995ae65ff3bd1
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 358.511
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 8.656
  stops.events.0.hide_returned_after_deadline_ms = 8.693
  stops.events.1.hide_called_after_deadline_ms = 9.025
  stops.events.1.hide_returned_after_deadline_ms = 9.069
  stops.events.2.hide_called_after_deadline_ms = 9.586
  stops.events.2.hide_returned_after_deadline_ms = 9.617
  stops.events.3.hide_called_after_deadline_ms = 11.975
  stops.events.3.hide_returned_after_deadline_ms = 12.018
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 284.244    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.bridge_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000802
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.655636
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.095565
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.085611
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  scope_record.run_id = a5819a5a4a284503edad4cb9ca5afa79
  scope_record.approval = acceptance-sitting-B4
== file 2: b4-camera.json
  bytes = 209891
  sha256 = 9894e1054cbbc0102c7d6a383ace4cd065e086af25786cd8923995ae65ff3bd1
  report_kind = camera_recognition
 -- A. the camera run beside the display (L-D2's or B4's camera report)
  status = recognized
  reason = <absent>
  exit_code = 0
  cleanup_ok = true
  frames_received = 150
  frames_processed = 150
  stale_inputs_skipped = 0
  pending_frames_replaced = 0
  helper_end.reason = max_frames
  capture.helper_exit_code = 0
  core_limit_zero = true
  not_dumpable = true
  target_label = bottle
  labels_seen = bottle,chair,tvmonitor
 -- B. B4 condition 2 reads: status recognized, cleanup_ok true, presence_watch armed true, refusal null, cleanup_ok true, lost null, and no state_known false
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.cleanup_ok = true
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.state_known = <absent>
  presence_watch.ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  guide.script = targets
  guide.ended_by = helper
  guide.out_of_time = false
  guide.watch = held
  guide.observations.passthrough_after = unchanged
  guide.observations.watch_seconds_elapsed = 31.399
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 25.972
  inference_ms.p95 = 31.493
  inference_ms.max = 72.974
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 32.659
  processing_ms.max = 75.386
  input_age_ms.max = 3.332
== file 3: b4-solve-DOCTORED.json
  bytes = 5986
  sha256 = 2bd218464c72d159cb8aeeea0b68eb9a0a85e3e3c74efdfe1266628bbd1e0fa7
  report_kind = camera_hud_alignment_solution
 -- the alignment solver's output (B4 condition 5)
  status = solved
  refusals = []
  for_scope_record = true
  not_for_scope_record = null
  caution = worst_case_x_over_bottle_size
  rotation = 90
  inputs.display.sha256 = 82022dd2283349d13db0e69b9dd71c0fc1fbc0b9f4aa63d6bfac345a3dfdeb33
  inputs.display.bytes = 28509
  inputs.recognition.sha256 = 7fdbe0f6ca1430e04811ccd10b2dd1349701a3769f02b8acd070e04179b3b803
  inputs.recognition.bytes = 126254
  given.rotation = 90
  command.exit_code = 0
  given.alignment present = true    (its numbers are read with --given, not printed here)
  given.region present = true
== file 4: scope-L-D5.json
  bytes = 1050
  sha256 = 42e954a582a5ed6ea73b0a6d877620a3e7300dbfcaaa112a9c54cff1a3e5854d
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D5
  source = arcturus_camera_left
  max_seconds = 100
  presence_watch = true
  rotation = 90
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  run_id = f464b52bd327c3db22fbdd487431cb40
  approval = acceptance-sitting-L-D5
  created_utc = 2026-12-12T18:00:36Z
  deadline_utc = 2026-12-12T19:00:36Z
  region present = true
  alignment present = true
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = false    (compared by SHA-256)
  scope-L-D5.json alignment equals b4-solve-DOCTORED.json given.alignment = true
  scope-L-D5.json region equals b4-solve-DOCTORED.json given.region = true
  scope-L-D5.json rotation equals b4-solve-DOCTORED.json given.rotation = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
    manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
(exit 0)
```

## Step 5, L-D5: the extraction (standby scripted 90 s after the watcher started)

```text
== file 1: l-d5.json
  bytes = 60094
  sha256 = c63525d44b6409e2e97d616a52e7035ced03528e01b4e8604fb4bb180b708cd8
  report_kind = camera_hud_stage
 -- A. the rule between steps (read before staging the next step)
  status = presence_ended
  reason = standby
  error_type = null
  command.exit_code = 0
  command.refusal = null
  command.remedy = null
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = L-D5
  window.flow = camera_l_d5
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = headset_back_on
  window.watch.seconds_counted = 31.298
  window.final_answers.boxed_through_the_minute = yes
  window.final_answers.gone_out_of_view = yes
  window.final_answers.back_in_view = yes
  window.final_answers.panel_gone_after_removal = yes
  window.final_answers.box_on_bottle_1_centre = on
  window.final_answers.box_on_bottle_2_left = on
  window.final_answers.box_on_bottle_3_right = on
  window.final_answers.box_on_bottle_4_up = on
  window.final_answers.box_on_bottle_5_down = on
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D5 (rows L-D4 / L-D5 and G10)
  target.label = bottle
  target.found = false
  target.named_fraction = 0.3635
  target.longest_gap_seconds = 1.403
  target.window_start_seconds = 21.63
  target.window_seconds = 60.0
  target.void = null
  window.places[1] centre: asks = true, answer = on
  window.places[2] left: asks = true, answer = on
  window.places[3] right: asks = true, answer = on
  window.places[4] up: asks = true, answer = on
  window.places[5] down: asks = true, answer = on
  window.places[6] out_of_view: asks = false, answer = null
  window.places[7] in_view: asks = false, answer = null
  window.places[8] remove: asks = false, answer = null
  labels.basis = bridge_frame_presented_hide_show_and_expiry_lines
  labels.target_label = bottle
  labels.spells_dropped = 0
  labels.target_spells_dropped = 0
  frame_expired.count = 0
  frame_expired.recorded = 0
  frames.written_past_deadline = 0
    (frame_expired is also written up to about a second after a take-down, for a tile already down, during an upload when the shown tile's or the new frame's deadline passes before it returns, and when frames stop; its count neither shows nor rules out that the box went at a turn: sent, not judged)
  labels.rows[bottle]: spells = 103, display_seconds = 32.217, longest_gap_seconds = 1.407
  labels.rows[chair]: spells = 3, display_seconds = 0.607, longest_gap_seconds = 41.431
  labels.rows[tvmonitor]: spells = 117, display_seconds = 45.502, longest_gap_seconds = 0.608
  marks.recorded, ms from labels.run_start_ns: centre 125.578, left 61124.742, right 65324.705, up 69524.683, down 73724.652, out_of_view 77924.7, in_view 82924.805, remove 84124.718
    (target bottle: 103 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 77924.7 ms (source cue): no interval of the target running at the mark; intervals overlapping 79924.7 ms to the next in_view mark at 82924.805 ms: 4
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = true
  presence_watch.run_end_reason = standby
  presence_watch.ending_signal = enter_standby_event
  presence_watch.hide_written_after_signal_ms = null
  presence_watch.bridge_hide_after_signal_ms = null
  presence_watch.frames_received_after_signal = 0
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = true
  end.bridge_hide_after_end_ms = null
 -- B3. the reports of helper, supervisor, worker, watcher and bridge (row G10's clean shutdown; sent, not judged)
  status = presence_ended
  reason = standby
  source.status = stopped
  source.reason = stop_requested
  source.end_reason = stop_signal
  source.presence_ended = false
  source.helper_exit_code = 130
  source.helper_exit_ok = null
  source.cleanup_ok = true
  source.frames_after_stop = 0
  source.export.status = stopped
  source.export.reason = stop_requested
  source.export.helper_exit_code = 130
  source.export.cleanup_ok = true
  source.export.supervision.status = stopped
  source.export.supervision.exit_code = 1
  source.export.supervision.cleanup_ok = true
  source.export.supervision.worker_exit_code = 130
  source.export.supervision.worker_reaped = true
  source.export.supervision.worker_tree_reaped = true
  source.export.supervision.worker_forced_termination = false
  source.export.stream.end.reason = stop_signal
  pipeline.cancelled = true
  pipeline.sink_clear_ok = true
  pipeline.sink_close_ok = true
  pipeline.capture_thread_alive = false
  presence_watch.exit_code = 0
  presence_watch.cleanup_ok = true
  bridge.worker_exit_code = 0
  bridge.final_report.exit_code = 0
  bridge.final_report.event = closed
 -- D. speed (criterion SV9)
  timings.capture_to_display_age_ms.p50 = 83.42
  timings.capture_to_display_age_ms.p95 = 123.302
  timings.capture_to_display_age_ms.max = 133.431
  timings.capture_to_display_age_ms.count = 388
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 31.672
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 34.002
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 102.615
  timings.input_age_ms.count = 449
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 573.089
  derived start_to_first_presented_box_ms.target_label = 924.024
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 489.827    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 2.275
  window.start_up.first_frame_ms = 127.071
    (from the bridge's launch)
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.source_ok = true
  cleanup.bridge_ok = true
  cleanup.sinks_ok = true
  cleanup.ok = true
  bridge.started = true
  bridge.cleanup_confirmed = true
  bridge.forced_termination = false
  bridge.worker_exit_code = 0
  bridge.error = null
  bridge.final_report.exit_code = 0
  bridge.final_report.cleanup_ok = true
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = true
  bridge.final_report.retirement_hide_confirmed = true
  bridge.final_report.hide_returned_ok = true
  bridge.final_report.clear_texture_returned_ok = true
  bridge.final_report.destroy_returned_ok = true
  bridge.final_report.runtime_shutdown_returned = true
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000998
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.219835
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.098664
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.171933
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
  scope_record.run_id = f464b52bd327c3db22fbdd487431cb40
  scope_record.approval = acceptance-sitting-L-D5
(exit 0)
```

## After the sitting: the script's last section over the reports and records of both sittings, the line as the card has it

```text
…   (the sections before it, one per file, are not reproduced here)
== across the files given
  all 12 files given were read = true
  camera report named by l-d2.json is among the files given = not checked    (no camera report was given in this call)
  camera report named by b4.json is among the files given = not checked    (no camera report was given in this call)
  the solve's inputs.display is among the files given = not checked    (no alignment solver output was given in this call)
  the solve's inputs.recognition is among the files given = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json alignment equals the solve's given.alignment = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json region equals the solve's given.region = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json rotation equals the solve's given.rotation = not checked    (no alignment solver output was given in this call)
  scope-L-D5.json alignment equals the solve's given.alignment = not checked    (no alignment solver output was given in this call)
  scope-L-D5.json region equals the solve's given.region = not checked    (no alignment solver output was given in this call)
  scope-L-D5.json rotation equals the solve's given.rotation = not checked    (no alignment solver output was given in this call)
  SV7 one commit and one manifest digest in all 12 reports and records that name them = true
    commit = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
    manifest_sha256 = d2e9d25605369aacee7c267b02b91b3e84cdd4d8ee396a115dd9c85572cbf13d
(exit 0)
```

## Corrections of 2026-12-13: the three new blocks (the same checkout and folder; only these three were run again)

### "How the wearer reaches you", the standby block, the letters still in place

```text
Failed to parse timestamp: YYYY-MM-DD HH:MM:SS
exit 1
```

### The standby block, with a time filled in (the cloud has no journal)

```text
No journal files were found.
exit 1
```

### The standby block's pattern, tried on sample lines written from the Frame manager's quotations (a stand-in text, **not a journal**)

```text
## the sample lines
2026-12-12T11:23:48-0500 frame eyetracking[1234]: HMD off, stopping eye tracking
2026-12-12T11:23:53-0500 frame XRService[2392]: [UserPresence] Received onEnterStandby
2026-12-12T11:23:53-0500 frame vrserver[2273]: 0 - entering standby
2026-12-12T11:28:28-0500 frame XRService[2392]: [UserPresence] Received onLeaveStandby
2026-12-12T11:28:28-0500 frame eyetracking[1234]: HMD on, starting eye tracking
2026-12-12T11:29:02-0500 frame vrserver[2273]: 2 - entering standby
2026-12-12T11:29:05-0500 frame vrserver[2273]: 10 - entering standby
2026-12-12T11:29:06-0500 frame vrserver[2273]: New Connect message from /stand/in/artifacts/overlay-bridge/sightcircuit-overlay-bridge (VRApplication_Overlay) 802178

## taken by the pattern
2026-12-12T11:23:48-0500 frame eyetracking[1234]: HMD off, stopping eye tracking
2026-12-12T11:23:53-0500 frame XRService[2392]: [UserPresence] Received onEnterStandby
2026-12-12T11:23:53-0500 frame vrserver[2273]: 0 - entering standby
2026-12-12T11:28:28-0500 frame XRService[2392]: [UserPresence] Received onLeaveStandby
2026-12-12T11:28:28-0500 frame eyetracking[1234]: HMD on, starting eye tracking
grep exit 0

## not taken
2026-12-12T11:29:02-0500 frame vrserver[2273]: 2 - entering standby
2026-12-12T11:29:05-0500 frame vrserver[2273]: 10 - entering standby
2026-12-12T11:29:06-0500 frame vrserver[2273]: New Connect message from /stand/in/artifacts/overlay-bridge/sightcircuit-overlay-bridge (VRApplication_Overlay) 802178
```

The pattern takes XRService's two standby lines, vrserver's `0 - entering standby` and the `HMD off` and `HMD on` lines; it does not take `2 - entering standby`, `10 - entering standby` or a bridge line. Only XRService's `onEnterStandby` is acted on.

### Step 4, L-D4, the removal cue, on this rehearsal's `l-d4.json`

```text
status presence_ended standby ; remove cue shown = True ; remove cue not reached = False
exit 0
```

On a copy of that report rewritten in the cloud so that the run ended after its third cue (`l-d4-EARLY-END-DOCTORED.json`, outside the sitting's folder; **not device data**), and on `l-d3-2.json`, which has no cues:

```text
status presence_ended standby ; remove cue shown = False ; remove cue not reached = True
status completed schedule ; remove cue shown = False ; remove cue not reached = False
```

### Step 5, L-D5, the removal cue, on this rehearsal's `l-d5.json`

```text
status presence_ended standby ; remove cue shown = True ; remove cue not reached = False
exit 0
```
