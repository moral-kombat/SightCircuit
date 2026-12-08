# The acceptance sitting: the extraction script's output, from the cloud rehearsal

**From the cloud rehearsal of 2026-12-08 at main 6268a6f (the code of `779f0e7`) on a fake OpenVR runtime, with a fake camera helper in the SDK helper's place and synthetic frames, in an offscreen window pressed by a script; the card's blocks run as written, the region `0.07,0.33,0.93,0.97`. Not a measurement on the Frame.** The commit and manifest digest in these outputs are the cloud checkout's (`6268a6f…`, `8c2f616a…`), not the Frame's.

The fake frames hold no horse and no bottle where a wearer would hold one, so on them the canary's real-copy line, B4's solve and L-D5's named minute are not met, and the turn-away figures mean nothing. The solved B4 hand-over was shown only on a copy of the camera report rewritten in the cloud so that a bottle sits at each target (`b4-camera-DOCTORED.json`, solved by the product's own solver into `b4-solve-DOCTORED.json`): **not device data**, its numbers never to be used. With it the record check prints one false line, `inputs.recognition is among the files given = false`, as it should: the doctored copy is not the camera report `b4.json` names. On the Frame there is no doctored file and every line must be true.

Script SHA-256 for these outputs: `302e79366fcfe1aaae3b644fd38b0a2ac9042e97e1403df2284eb66c2b6da6c8`.

## Part 0 step 3, the manifest and the binaries (the stand-in helper's digest is the cloud's)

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
  "manifest_sha256": "8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af",
  "report_kind": "checkpoint_manifest_verification",
  "scope": "Pins software identity only (checkout, interpreter, packages, the SteamVR package and the bridge built on this machine); not device, Frame, physical-display or qualification evidence",
  "status": "verified"
}
8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af  artifacts/camera-hud/checkpoint-manifest.json
381997faef551b4f3099e70fd7d5e67bec7895f3c75ffa7f13ffa2a2ee8d3142  artifacts/camera-helper/sightcircuit-camera-helper
7324e1a5efe4c31f88ca3b34e8a1685ed200a191dead7dd654f6a7ca35e80d7c  artifacts/overlay-bridge/sightcircuit-overlay-bridge
4faedabca02668bf37d8b9c5065556f81e59b7c7c735093e5bb5f83301dec29a  artifacts/presence-watcher/sightcircuit-presence-watcher
(exit 0)
```

## Part 0 step 4, the validation (summarised: the whole report is long)

```text
validate exit 0 in 107.8 s; "status": "validated", "schema_version": 9; parts camera, camera_panel, camera_end, presence_end, synthetic_rows, synthetic_boxes, synthetic_targets, synthetic_picture, window_boxes, window_l_d4, window_l_d5, window_canary, window_targets each ok: true; camera_opened, images_saved and pixels_in_report false
```

## Part 0 step 5, the seed picture

```text
c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4  .cache/sightcircuit/evaluation/darknet-horses.jpg
(exit 0)
```

## Part 0 step 6, the folder

```text
(nothing printed)
(exit 0)
```

## Part 0 step 7, the script's digest

```text
extract_sitting.py: OK
check exit 0
(exit 0)
```

## Part 0 step 10, the input listing

```text
input devices exit 1
bluetoothctl not found
(exit 0)
```

## Step 1: L-D3, the extraction

```text
== file 1: l-d3.json
  bytes = 16407
  sha256 = 368d707ecda96abf0c7d281a7fe45ee740976917e79820730354db742e6b4957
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
  window.watch.seconds_counted = 31.398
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
  end.elapsed_ms = 90000.166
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
  stops.events.0.hide_called_after_deadline_ms = 8.497
  stops.events.0.hide_returned_after_deadline_ms = 8.552
  stops.events.1.hide_called_after_deadline_ms = 7.458
  stops.events.1.hide_returned_after_deadline_ms = 7.53
  stops.events.2.hide_called_after_deadline_ms = 8.494
  stops.events.2.hide_returned_after_deadline_ms = 8.563
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 233.048    (from the window's Start click to the window reading the first frame the bridge presented)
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000639
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.963893
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.108898
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.080325
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 80165453a9d707b5c7e669c8f01a8f7b
  scope_record.approval = acceptance-sitting-L-D3
(exit 0)
```

## Step 2: L-D2, Ctrl-C on the first notice page (the window's process stopped before any release): the extraction

```text
== file 1: l-d2.json
  bytes = 2837
  sha256 = ca8cfafd5db7e9f2aed9d4e6af13257e5805ad2162c2126dc9454b11e77f3beb
  report_kind = camera_hud_synthetic_picture
 -- A. the rule between steps (read before staging the next step)
  status = cancelled
  reason = signal
  error_type = null
  command.exit_code = 130
  command.refusal = signal
  command.remedy = null
  complete = false
  scope_record = null    (the record was not consulted: it is unspent)
  window.flow = canary_picture
  window.starting_state = colour_stable
  window.ended_by = signal
  window.start_hold.released = false
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = run_not_started
  window.watch.answer = null
  window.watch.confirmed = null
  window.watch.started_after = null
  window.watch.seconds_counted = null
    (run_not_started: the window found that nothing could have been shown; this attempt did not start)
  window.final_answers.picture_solid = unanswered
  window.final_answers.print_held = unanswered
  derived final_answers_other_than_yes = picture_solid:unanswered,print_held:unanswered    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D2 (rows L-D2 and G8), the display report
  updates.requested = <absent>
  updates.acknowledged_presented = <absent>
  updates.acknowledged_refused = <absent>
  updates.unacknowledged = <absent>
  updates.replaced = <absent>
  updates.expired_before_send = <absent>
  picture.seed_id = <absent>
  picture.sha256 = <absent>
  picture.presented = <absent>
  derived picture_presented_span_ms = <absent>
  window.paired.camera_script = canary
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = error
  window.paired.camera_report.reason = camera_half_not_started
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = false
  window.paired.camera_report.bytes = 6006
  window.paired.camera_report.sha256 = ff9cbde6e26dc9d05aa2df9c5123fac5f271c18784bf27e82c3115e6c474216a
  window.paired.ended_pair = camera_not_started
  camera_opened = false
  derived camera_start_to_reader_ready_ms = <absent>
  window.paired.canary.label = <absent>
  window.paired.canary.frames = <absent>
  window.paired.canary.frames_panel_only = <absent>
  window.paired.canary.label_frames_panel_only = <absent>
  window.paired.canary.frames_print = <absent>
  window.paired.canary.label_frames_print = <absent>
  window.paired.canary.frames_outside_picture = <absent>
  window.paired.canary.no_label_while_panel_only = <absent>
  window.paired.canary.print_detected = <absent>
  derived start_to_first_presented_ms = <absent>    (from the window's Start click to the window reading the first frame the bridge presented (the picture))
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup = null
  bridge.started = <absent>
  bridge.cleanup_confirmed = <absent>
  bridge.forced_termination = <absent>
  bridge.worker_exit_code = <absent>
  bridge.error = <absent>
  bridge.final_report.exit_code = <absent>
  bridge.final_report.cleanup_ok = <absent>
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = <absent>
  bridge.final_report.retirement_hide_confirmed = <absent>
  bridge.final_report.hide_returned_ok = <absent>
  bridge.final_report.clear_texture_returned_ok = <absent>
  bridge.final_report.destroy_returned_ok = <absent>
  bridge.final_report.runtime_shutdown_returned = <absent>
  bridge.final_report.retirement_times.hide_confirmed_after_ms = <absent>
  bridge.final_report.retirement_times.settle_after_hide_ms = <absent>
  bridge.final_report.retirement_times.settle_after_clear_ms = <absent>
  bridge.final_report.retirement_times.settle_after_destroy_ms = <absent>
  bridge.final_report.retirement_times.settle_targets_ms = <absent>
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = <absent>
  scope_record.manifest_sha256 = <absent>
  scope_record.run_id = <absent>
  scope_record.approval = <absent>
== file 2: l-d2-camera.json
  bytes = 6006
  sha256 = ff9cbde6e26dc9d05aa2df9c5123fac5f271c18784bf27e82c3115e6c474216a
  report_kind = camera_recognition
 -- A. the camera run beside the display (L-D2's or B4's camera report)
  status = error
  reason = camera_half_not_started
  exit_code = 1
  cleanup_ok = true
  frames_received = 0
  frames_processed = 0
  stale_inputs_skipped = 0
  pending_frames_replaced = 0
  helper_end.reason = <absent>
  capture.helper_exit_code = <absent>
  core_limit_zero = true
  not_dumpable = true
  target_label = <absent>
  labels_seen = []
 -- B. B4 condition 2 reads: status recognized, cleanup_ok true, presence_watch armed true, refusal null, cleanup_ok true, lost null, and no state_known false
  presence_watch.armed = false
  presence_watch.refusal = null
  presence_watch.cleanup_ok = true
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.state_known = <absent>
  presence_watch.ended_run = false
  presence_watch.exit_code = null
  presence_watch.forced_kill = false
  guide.script = canary
  guide.ended_by = not_started
  guide.out_of_time = false
  guide.watch = run_not_started
  guide.observations.passthrough_after = null
  guide.observations.watch_seconds_elapsed = null
  guide.observations.watch_completed = false
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 2
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = <absent>
  inference_ms.p95 = <absent>
  inference_ms.max = <absent>
  inference_p95_budget_ms = 200
  inference_p95_within_budget = null
  processing_ms.p95 = <absent>
  processing_ms.max = <absent>
  input_age_ms.max = <absent>
== across the files given
  all 2 files given were read = true
  camera report named by l-d2.json is among the files given = true    (compared by SHA-256)
  SV7 one commit and one manifest digest in all 0 reports and records that name them = not checked    (fewer than two of the files given name a commit and a manifest digest)
(exit 0)
```

## Step 2: L-D2, the retry on the same record with the `-2` names: the extraction

```text
== file 1: l-d2-2.json
  bytes = 11768
  sha256 = e1cb4092bf1fc65c30d7049a6bc76b22a455acc0bd90d8f3a700a8b0a399af34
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
  window.watch.seconds_counted = 31.399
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
  derived picture_presented_span_ms = 129800.561
  window.paired.camera_script = canary
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 204397
  window.paired.camera_report.sha256 = 4823ae43c54d9de073acc37b2406ba6d9f406dd02644399fcdcead8c3d2ad0ed
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 327.577
  window.paired.canary.label = horse
  window.paired.canary.frames = 150
  window.paired.canary.frames_panel_only = 71
  window.paired.canary.label_frames_panel_only = 0
  window.paired.canary.frames_print = 79
  window.paired.canary.label_frames_print = 0
  window.paired.canary.frames_outside_picture = 0
  window.paired.canary.no_label_while_panel_only = true
  window.paired.canary.print_detected = false
  derived start_to_first_presented_ms = 278.567    (from the window's Start click to the window reading the first frame the bridge presented (the picture))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000454
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.822212
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.077454
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.083264
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 788941dd0b5a933358b5da33d881aa7e
  scope_record.approval = acceptance-sitting-L-D2
== file 2: l-d2-camera-2.json
  bytes = 204397
  sha256 = 4823ae43c54d9de073acc37b2406ba6d9f406dd02644399fcdcead8c3d2ad0ed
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
  guide.observations.watch_seconds_elapsed = 31.399
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 26.007
  inference_ms.p95 = 39.4
  inference_ms.max = 90.376
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 41.152
  processing_ms.max = 94.044
  input_age_ms.max = 2.647
== across the files given
  all 2 files given were read = true
  camera report named by l-d2-2.json is among the files given = true    (compared by SHA-256)
  SV7 one commit and one manifest digest in all 1 reports and records that name them = not checked    (fewer than two of the files given name a commit and a manifest digest)
(exit 0)
```

## Step 3: B4, the solver block

```text
solver exit 1
(exit 0)
```

## Step 3: B4, the solver block typed again

```text
exists, the solver did not run: artifacts/camera-hud/acceptance/b4-solve.json
(exit 0)
```

## Step 3: B4, the extraction

```text
== file 1: b4.json
  bytes = 28541
  sha256 = 7d496098701b557e9cb3df093347a3d82defa0f25aaccc4bc55b78f694bb922f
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
  window.watch.seconds_counted = 31.303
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
  window.paired.alignment.refusals = target_right_too_few_frames,target_up_too_few_frames,target_down_too_few_frames
  window.paired.alignment.caution = []
  window.paired.alignment.staging = false
  window.paired.alignment.rotation = 90
  window.paired.camera_script = targets
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 209897
  window.paired.camera_report.sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 297.276
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 7.188
  stops.events.0.hide_returned_after_deadline_ms = 7.24
  stops.events.1.hide_called_after_deadline_ms = 6.09
  stops.events.1.hide_returned_after_deadline_ms = 6.142
  stops.events.2.hide_called_after_deadline_ms = 8.473
  stops.events.2.hide_returned_after_deadline_ms = 8.521
  stops.events.3.hide_called_after_deadline_ms = 8.335
  stops.events.3.hide_returned_after_deadline_ms = 8.407
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 293.041    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000517
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.307283
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.083406
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.112994
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 4d50fc1730411370465146641dbfa796
  scope_record.approval = acceptance-sitting-B4
== file 2: b4-camera.json
  bytes = 209897
  sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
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
  guide.observations.watch_seconds_elapsed = 31.303
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 23.785
  inference_ms.p95 = 33.263
  inference_ms.max = 75.074
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 34.331
  processing_ms.max = 76.709
  input_age_ms.max = 2.03
== file 3: b4-solve.json
  bytes = 3387
  sha256 = 84f4a15656ad41041adaadf5813899ceeaff1325565cf5193ccdcc8ffea588be
  report_kind = camera_hud_alignment_solution
 -- the alignment solver's output (B4 condition 5)
  status = refused
  refusals = target_right_too_few_frames,target_up_too_few_frames,target_down_too_few_frames
  for_scope_record = false
  not_for_scope_record = null
  caution = []
  rotation = 90
  inputs.display.sha256 = 7d496098701b557e9cb3df093347a3d82defa0f25aaccc4bc55b78f694bb922f
  inputs.display.bytes = 28541
  inputs.recognition.sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
  inputs.recognition.bytes = 209897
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
  "manifest_sha256": "8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af",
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
  "created_utc": "2026-12-08T13:12:25Z",
  "deadline_utc": "2026-12-08T14:12:25Z",
  "hud_config_id": "head-fixed-box-panel-v1",
  "hud_config_sha256": "fdf848dd3c31b8ee80f3b165b0fc997bcee34e5dfd2aa70861d1028ac3c6c9c2",
  "manifest_sha256": "8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af",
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
  "run_id": "7d44f4f9fe89d02a46f46cabee5ea4a6",
  "runner": "camera_hud",
  "schema_version": 2,
  "source": "arcturus_camera_left",
  "statement": "One-run scope record: a procedural control, not a cryptographic one. It opens no gate and is not an approval; the owner's approval in the Frame manager's session is the authority.",
  "status": "written",
  "step": "L-D4"
}
(exit 0)
```

## Step 4: L-D4, the record against the solve (as printed, against the doctored solve)

```text
REGION equals given.region = true; given.rotation is 90 = true
hand-over set
== file 1: b4.json
  bytes = 28541
  sha256 = 7d496098701b557e9cb3df093347a3d82defa0f25aaccc4bc55b78f694bb922f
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
  window.watch.seconds_counted = 31.303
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
  window.paired.alignment.refusals = target_right_too_few_frames,target_up_too_few_frames,target_down_too_few_frames
  window.paired.alignment.caution = []
  window.paired.alignment.staging = false
  window.paired.alignment.rotation = 90
  window.paired.camera_script = targets
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 209897
  window.paired.camera_report.sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 297.276
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 7.188
  stops.events.0.hide_returned_after_deadline_ms = 7.24
  stops.events.1.hide_called_after_deadline_ms = 6.09
  stops.events.1.hide_returned_after_deadline_ms = 6.142
  stops.events.2.hide_called_after_deadline_ms = 8.473
  stops.events.2.hide_returned_after_deadline_ms = 8.521
  stops.events.3.hide_called_after_deadline_ms = 8.335
  stops.events.3.hide_returned_after_deadline_ms = 8.407
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 293.041    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000517
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.307283
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.083406
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.112994
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 4d50fc1730411370465146641dbfa796
  scope_record.approval = acceptance-sitting-B4
== file 2: b4-camera.json
  bytes = 209897
  sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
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
  guide.observations.watch_seconds_elapsed = 31.303
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 23.785
  inference_ms.p95 = 33.263
  inference_ms.max = 75.074
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 34.331
  processing_ms.max = 76.709
  input_age_ms.max = 2.03
== file 3: b4-solve-DOCTORED.json
  bytes = 5988
  sha256 = d8b17683794d9a651a44d8b3803510cbe9f842b57cdb63dfcf7e59bc91947232
  report_kind = camera_hud_alignment_solution
 -- the alignment solver's output (B4 condition 5)
  status = solved
  refusals = []
  for_scope_record = true
  not_for_scope_record = null
  caution = worst_case_x_over_bottle_size
  rotation = 90
  inputs.display.sha256 = 7d496098701b557e9cb3df093347a3d82defa0f25aaccc4bc55b78f694bb922f
  inputs.display.bytes = 28541
  inputs.recognition.sha256 = 19124cd359eee1502aef61a5602a4f29148c3e4d4f2bec2565e0b0b9498d0c80
  inputs.recognition.bytes = 126251
  given.rotation = 90
  command.exit_code = 0
  given.alignment present = true    (its numbers are read with --given, not printed here)
  given.region present = true
== file 4: scope-L-D4.json
  bytes = 1049
  sha256 = fe2a78b11d54aaa8b924dd074f63a6f3258ebe2454fd4e59f48fd7e987f1b3f6
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D4
  source = arcturus_camera_left
  max_seconds = 40
  presence_watch = true
  rotation = 90
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = 7d44f4f9fe89d02a46f46cabee5ea4a6
  approval = acceptance-sitting-L-D4
  created_utc = 2026-12-08T13:12:25Z
  deadline_utc = 2026-12-08T14:12:25Z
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
    manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
(exit 0)
```

## Step 4: L-D4, the extraction (standby scripted 26 s after the watcher started)

```text
== file 1: l-d4.json
  bytes = 39801
  sha256 = 451cb5e268e89c27c68ae66313b74fb7f20ac34854380b19b61bdd70b65f1548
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
  window.watch.seconds_counted = 31.397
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
  labels.rows[bottle]: spells = 31, display_seconds = 9.378, longest_gap_seconds = 1.403
  labels.rows[chair]: spells = 1, display_seconds = 0.2, longest_gap_seconds = 21.899
  labels.rows[tvmonitor]: spells = 35, display_seconds = 13.263, longest_gap_seconds = 0.602
  marks.recorded, ms from labels.run_start_ns: centre 86.44, out_of_view 5085.752, in_view 8085.721, out_of_view 10085.711, in_view 13085.708, out_of_view 15085.787, in_view 18085.697, remove 20085.702
    (target bottle: 31 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 5085.752 ms (source cue): the interval running at the mark ends at 5316.026 ms, 230.274 ms after the mark; intervals overlapping 7085.752 ms to the next in_view mark at 8085.721 ms: 1
  derived bottle out_of_view at 10085.711 ms (source cue): the interval running at the mark ends at 10323.333 ms, 237.622 ms after the mark; intervals overlapping 12085.711 ms to the next in_view mark at 13085.708 ms: 1
  derived bottle out_of_view at 15085.787 ms (source cue): no interval of the target running at the mark; intervals overlapping 17085.787 ms to the next in_view mark at 18085.697 ms: 1
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = true
  presence_watch.run_end_reason = standby
  presence_watch.ending_signal = enter_standby_event
  presence_watch.hide_written_after_signal_ms = 0.504
  presence_watch.bridge_hide_after_signal_ms = 0.618
  presence_watch.frames_received_after_signal = 0
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = false
  end.bridge_hide_after_end_ms = 0.37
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
  timings.capture_to_display_age_ms.p50 = 51.713
  timings.capture_to_display_age_ms.p95 = 68.621
  timings.capture_to_display_age_ms.max = 71.259
  timings.capture_to_display_age_ms.count = 114
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 36.186
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 38.084
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 40.151
  timings.input_age_ms.count = 130
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 465.763
  derived start_to_first_presented_box_ms.target_label = 824.86
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 396.258    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 1.994
  window.start_up.first_frame_ms = 87.816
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000539
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.659406
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.086081
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.125038
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 7d44f4f9fe89d02a46f46cabee5ea4a6
  scope_record.approval = acceptance-sitting-L-D4
(exit 0)
```

## Step 4: L-D4, a later attempt under a new record, ended by one Ctrl-C about 12 s after the release: the extraction

```text
== file 1: l-d4-2.json
  bytes = 33103
  sha256 = 7f21fd0b9e136966efa669253840de3376a7e0f3fb1fe7fbe881b03a400a4357
  report_kind = camera_hud_stage
 -- A. the rule between steps (read before staging the next step)
  status = cancelled
  reason = signal
  error_type = null
  command.exit_code = 130
  command.refusal = null
  command.remedy = null
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = L-D4
  window.flow = camera_l_d4
  window.starting_state = colour_stable
  window.ended_by = signal
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = watch_skipped
  window.watch.answer = null
  window.watch.confirmed = null
  window.watch.started_after = null
  window.watch.seconds_counted = null
  window.final_answers.boxed_and_named = unanswered
  window.final_answers.gone_on_turn_away = unanswered
  window.final_answers.panel_gone_after_removal = not_asked
  window.final_answers.box_on_bottle_1_centre = on
  derived final_answers_other_than_yes = boxed_and_named:unanswered,gone_on_turn_away:unanswered,panel_gone_after_removal:not_asked    (the questions only; the place answers box_on_bottle_* are listed above)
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
  labels.basis = bridge_frame_presented_hide_show_and_expiry_lines
  labels.target_label = bottle
  labels.spells_dropped = 0
  labels.target_spells_dropped = 0
  frame_expired.count = 0
  frame_expired.recorded = 0
  frames.written_past_deadline = 0
    (frame_expired is also written up to about a second after a take-down, for a tile already down, during an upload when the shown tile's or the new frame's deadline passes before it returns, and when frames stop; its count neither shows nor rules out that the box went at a turn: sent, not judged)
  labels.rows[bottle]: spells = 12, display_seconds = 3.999, longest_gap_seconds = 1.405
  labels.rows[tvmonitor]: spells = 14, display_seconds = 5.679, longest_gap_seconds = 0.608
  marks.recorded, ms from labels.run_start_ns: centre 91.461, out_of_view 5090.54, in_view 8090.529, out_of_view 10090.552
    (target bottle: 12 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 5090.54 ms (source cue): the interval running at the mark ends at 5326.075 ms, 235.535 ms after the mark; intervals overlapping 7090.54 ms to the next in_view mark at 8090.529 ms: 1
  derived bottle out_of_view at 10090.552 ms (source cue): the interval running at the mark ends at 10324.25 ms, 233.698 ms after the mark; no later in_view mark: not counted
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = false
  presence_watch.run_end_reason = null
  presence_watch.ending_signal = null
  presence_watch.hide_written_after_signal_ms = null
  presence_watch.bridge_hide_after_signal_ms = null
  presence_watch.frames_received_after_signal = null
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = false
  end.bridge_hide_after_end_ms = 0.297
 -- B3. the reports of helper, supervisor, worker, watcher and bridge (row G10's clean shutdown; sent, not judged)
  status = cancelled
  reason = signal
  source.status = stopped
  source.reason = stop_requested
  source.end_reason = stop_signal
  source.presence_ended = false
  source.helper_exit_code = 130
  source.helper_exit_ok = null
  source.cleanup_ok = true
  source.frames_after_stop = 1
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
  timings.capture_to_display_age_ms.p50 = 42.378
  timings.capture_to_display_age_ms.p95 = 51.513
  timings.capture_to_display_age_ms.max = 74.507
  timings.capture_to_display_age_ms.count = 48
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 32.068
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 33.789
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 23.169
  timings.input_age_ms.count = 52
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 449.53
  derived start_to_first_presented_box_ms.target_label = 804.528
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 376.127    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 2.758
  window.start_up.first_frame_ms = 93.462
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000841
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.587532
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.101016
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.079063
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 516d3769e68ab2536c6f6a2a01a8263a
  scope_record.approval = acceptance-sitting-L-D4-2
(exit 0)
```

## Step 5: L-D5, the record against the solve (as printed, against the doctored solve)

```text
REGION equals given.region = true; given.rotation is 90 = true
hand-over set
== file 1: b4.json
  bytes = 28541
  sha256 = 7d496098701b557e9cb3df093347a3d82defa0f25aaccc4bc55b78f694bb922f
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
  window.watch.seconds_counted = 31.303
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
  window.paired.alignment.refusals = target_right_too_few_frames,target_up_too_few_frames,target_down_too_few_frames
  window.paired.alignment.caution = []
  window.paired.alignment.staging = false
  window.paired.alignment.rotation = 90
  window.paired.camera_script = targets
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 209897
  window.paired.camera_report.sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 297.276
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 7.188
  stops.events.0.hide_returned_after_deadline_ms = 7.24
  stops.events.1.hide_called_after_deadline_ms = 6.09
  stops.events.1.hide_returned_after_deadline_ms = 6.142
  stops.events.2.hide_called_after_deadline_ms = 8.473
  stops.events.2.hide_returned_after_deadline_ms = 8.521
  stops.events.3.hide_called_after_deadline_ms = 8.335
  stops.events.3.hide_returned_after_deadline_ms = 8.407
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 293.041    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000517
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.307283
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.083406
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.112994
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 4d50fc1730411370465146641dbfa796
  scope_record.approval = acceptance-sitting-B4
== file 2: b4-camera.json
  bytes = 209897
  sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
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
  guide.observations.watch_seconds_elapsed = 31.303
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 23.785
  inference_ms.p95 = 33.263
  inference_ms.max = 75.074
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 34.331
  processing_ms.max = 76.709
  input_age_ms.max = 2.03
== file 3: b4-solve-DOCTORED.json
  bytes = 5988
  sha256 = d8b17683794d9a651a44d8b3803510cbe9f842b57cdb63dfcf7e59bc91947232
  report_kind = camera_hud_alignment_solution
 -- the alignment solver's output (B4 condition 5)
  status = solved
  refusals = []
  for_scope_record = true
  not_for_scope_record = null
  caution = worst_case_x_over_bottle_size
  rotation = 90
  inputs.display.sha256 = 7d496098701b557e9cb3df093347a3d82defa0f25aaccc4bc55b78f694bb922f
  inputs.display.bytes = 28541
  inputs.recognition.sha256 = 19124cd359eee1502aef61a5602a4f29148c3e4d4f2bec2565e0b0b9498d0c80
  inputs.recognition.bytes = 126251
  given.rotation = 90
  command.exit_code = 0
  given.alignment present = true    (its numbers are read with --given, not printed here)
  given.region present = true
== file 4: scope-L-D5.json
  bytes = 1050
  sha256 = 653a89a31011e693205f236f8bd0a5589e524b4ac512bdbd5e2f38764a3a0e91
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D5
  source = arcturus_camera_left
  max_seconds = 100
  presence_watch = true
  rotation = 90
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = dfa372f6858144594577376f4949bd9e
  approval = acceptance-sitting-L-D5
  created_utc = 2026-12-08T13:14:06Z
  deadline_utc = 2026-12-08T14:14:06Z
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
    manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
(exit 0)
```

## Step 5: L-D5, the extraction (standby scripted 90 s after the watcher started)

```text
== file 1: l-d5.json
  bytes = 60398
  sha256 = 9fff45768cf9971b000ad432bd088b7cdcf10277858a5d5598628cadaa40f7af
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
  window.watch.seconds_counted = 31.304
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
  target.named_fraction = 0.3739
  target.longest_gap_seconds = 1.404
  target.window_start_seconds = 20.61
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
  labels.rows[bottle]: spells = 105, display_seconds = 32.676, longest_gap_seconds = 1.404
  labels.rows[chair]: spells = 3, display_seconds = 0.604, longest_gap_seconds = 44.43
  labels.rows[tvmonitor]: spells = 118, display_seconds = 44.997, longest_gap_seconds = 0.612
  marks.recorded, ms from labels.run_start_ns: centre 118.068, left 61117.719, right 65317.534, up 69517.525, down 73717.501, out_of_view 77917.501, in_view 82917.548, remove 84117.564
    (target bottle: 105 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 77917.501 ms (source cue): the interval running at the mark ends at 78210.89 ms, 293.389 ms after the mark; intervals overlapping 79917.501 ms to the next in_view mark at 82917.548 ms: 3
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = true
  presence_watch.run_end_reason = standby
  presence_watch.ending_signal = enter_standby_event
  presence_watch.hide_written_after_signal_ms = 0.873
  presence_watch.bridge_hide_after_signal_ms = 0.906
  presence_watch.frames_received_after_signal = 0
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = false
  end.bridge_hide_after_end_ms = 0.29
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
  timings.capture_to_display_age_ms.p50 = 73.355
  timings.capture_to_display_age_ms.p95 = 103.172
  timings.capture_to_display_age_ms.max = 114.425
  timings.capture_to_display_age_ms.count = 390
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 31.956
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 34.285
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 81.613
  timings.input_age_ms.count = 450
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 475.96
  derived start_to_first_presented_box_ms.target_label = 823.612
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 398.629    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 2.266
  window.start_up.first_frame_ms = 119.834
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000478
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.911812
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.077067
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.077884
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = dfa372f6858144594577376f4949bd9e
  scope_record.approval = acceptance-sitting-L-D5
(exit 0)
```

## Step 6: the Stop run, the pgrep line right after Close

```text
pgrep exit 1
(exit 0)
```

## Step 6: the Stop run, the extraction (Stop pressed 33.4 s after the run page appeared)

```text
== file 1: stop-run.json
  bytes = 12581
  sha256 = 24d1784a29527acf1e257849affb8eef7bd4d608859648fdbb107226a9696da0
  report_kind = camera_hud_synthetic_boxes
 -- A. the rule between steps (read before staging the next step)
  status = cancelled
  reason = stop_button
  error_type = null
  command.exit_code = 1
  command.refusal = null
  command.remedy = null
  complete = false
  scope_record.status = granted
  scope_record.consumed = true
  scope_record.refusal = null
  scope_record.step = L-D3
  window.flow = synthetic_boxes
  window.starting_state = colour_stable
  window.ended_by = stop_button
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = held
  window.watch.answer = unchanged
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = 31.302
  window.final_answers.right_way_up = yes
  window.final_answers.see_through = yes
  window.final_answers.counter_advances = yes
  window.final_answers.blank_in_each_pause = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D3 (rows L-D3 and G9)
  updates.requested = 285
  updates.acknowledged_presented = 152
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  config.tile_px = 512,512
  end.elapsed_ms = 33352.434
  stops.requested = 1
  stops.reached = 1
  stops.expired = 1
  stops.within_bound = true
  stops.keepalives_sent = 1
  frame_expired.count = 1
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
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 9.039
  stops.events.0.hide_returned_after_deadline_ms = 9.14
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 224.742    (from the window's Start click to the window reading the first frame the bridge presented)
 -- B5. the end by the window's Stop (read at the Stop run; at any other step only sent)
  window.ended_by = stop_button
  end.stop_requested = true
  end.bridge_left_on_stop = false
  end.elapsed_ms = 33352.434
  updates.acknowledged_presented = 152
  updates.last_frame_id = 152
    (updates.last_frame_id: the last update sent; from the first update after the first pause on, the centre box showed it as its count, count NNNN)
  derived end_after_first_presented_ms = 33310.848    (end.ended_ns is when the run's driver ended on the stop; the press itself is not recorded)
  derived end_against_the_pauses = after_pause_1    (after_pause_N: boxes with the count shown; in_pause_N_blank: the panel already hidden by the pause)
  bridge.take_downs = 1
  bridge.lines.hide_requested = 1
  bridge.lines.overlay_hidden = 1
  bridge.lines.frame_expired = 1
  bridge.final_report.retirement_times.already_not_visible = true
  derived end_to_retirement.hide_called_ms = 0.323
  derived end_to_retirement.hide_returned_ms = 0.328
  derived end_to_retirement.clear_returned_ms = 502.823
  derived end_to_retirement.destroy_returned_ms = 752.965
  derived end_to_retirement.shutdown_returned_ms = 1003.054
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000447
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.437919
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.076369
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.081663
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 1b72440d6c3060a8c84cab7e43643950
  scope_record.approval = acceptance-sitting-stop-run
== file 2: scope-stop-run.json
  bytes = 901
  sha256 = 569081dae7dbb6c6f31707b2bc189c0b8289c4206e4db788069cc7a2948b722c
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D3
  source = synthetic
  max_seconds = 70
  presence_watch = false
  rotation = null
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = 1b72440d6c3060a8c84cab7e43643950
  approval = acceptance-sitting-stop-run
  created_utc = 2026-12-08T13:16:43Z
  deadline_utc = 2026-12-08T14:16:43Z
  region present = false
  alignment present = false
== across the files given
  all 2 files given were read = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
    manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
(exit 0)
```

## After the sitting: the script's last section over every report and record (the `-2` L-D2 report added to the line)

```text
== file 1: l-d3.json
  bytes = 16407
  sha256 = 368d707ecda96abf0c7d281a7fe45ee740976917e79820730354db742e6b4957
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
  window.watch.seconds_counted = 31.398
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
  end.elapsed_ms = 90000.166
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
  stops.events.0.hide_called_after_deadline_ms = 8.497
  stops.events.0.hide_returned_after_deadline_ms = 8.552
  stops.events.1.hide_called_after_deadline_ms = 7.458
  stops.events.1.hide_returned_after_deadline_ms = 7.53
  stops.events.2.hide_called_after_deadline_ms = 8.494
  stops.events.2.hide_returned_after_deadline_ms = 8.563
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 233.048    (from the window's Start click to the window reading the first frame the bridge presented)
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000639
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.963893
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.108898
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.080325
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 80165453a9d707b5c7e669c8f01a8f7b
  scope_record.approval = acceptance-sitting-L-D3
== file 2: l-d2.json
  bytes = 2837
  sha256 = ca8cfafd5db7e9f2aed9d4e6af13257e5805ad2162c2126dc9454b11e77f3beb
  report_kind = camera_hud_synthetic_picture
 -- A. the rule between steps (read before staging the next step)
  status = cancelled
  reason = signal
  error_type = null
  command.exit_code = 130
  command.refusal = signal
  command.remedy = null
  complete = false
  scope_record = null    (the record was not consulted: it is unspent)
  window.flow = canary_picture
  window.starting_state = colour_stable
  window.ended_by = signal
  window.start_hold.released = false
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = run_not_started
  window.watch.answer = null
  window.watch.confirmed = null
  window.watch.started_after = null
  window.watch.seconds_counted = null
    (run_not_started: the window found that nothing could have been shown; this attempt did not start)
  window.final_answers.picture_solid = unanswered
  window.final_answers.print_held = unanswered
  derived final_answers_other_than_yes = picture_solid:unanswered,print_held:unanswered    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D2 (rows L-D2 and G8), the display report
  updates.requested = <absent>
  updates.acknowledged_presented = <absent>
  updates.acknowledged_refused = <absent>
  updates.unacknowledged = <absent>
  updates.replaced = <absent>
  updates.expired_before_send = <absent>
  picture.seed_id = <absent>
  picture.sha256 = <absent>
  picture.presented = <absent>
  derived picture_presented_span_ms = <absent>
  window.paired.camera_script = canary
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = error
  window.paired.camera_report.reason = camera_half_not_started
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = false
  window.paired.camera_report.bytes = 6006
  window.paired.camera_report.sha256 = ff9cbde6e26dc9d05aa2df9c5123fac5f271c18784bf27e82c3115e6c474216a
  window.paired.ended_pair = camera_not_started
  camera_opened = false
  derived camera_start_to_reader_ready_ms = <absent>
  window.paired.canary.label = <absent>
  window.paired.canary.frames = <absent>
  window.paired.canary.frames_panel_only = <absent>
  window.paired.canary.label_frames_panel_only = <absent>
  window.paired.canary.frames_print = <absent>
  window.paired.canary.label_frames_print = <absent>
  window.paired.canary.frames_outside_picture = <absent>
  window.paired.canary.no_label_while_panel_only = <absent>
  window.paired.canary.print_detected = <absent>
  derived start_to_first_presented_ms = <absent>    (from the window's Start click to the window reading the first frame the bridge presented (the picture))
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup = null
  bridge.started = <absent>
  bridge.cleanup_confirmed = <absent>
  bridge.forced_termination = <absent>
  bridge.worker_exit_code = <absent>
  bridge.error = <absent>
  bridge.final_report.exit_code = <absent>
  bridge.final_report.cleanup_ok = <absent>
  bridge.final_report.cleanup_failure_reason = <absent>
  bridge.final_report.overlay_retirement_attempted = <absent>
  bridge.final_report.retirement_hide_confirmed = <absent>
  bridge.final_report.hide_returned_ok = <absent>
  bridge.final_report.clear_texture_returned_ok = <absent>
  bridge.final_report.destroy_returned_ok = <absent>
  bridge.final_report.runtime_shutdown_returned = <absent>
  bridge.final_report.retirement_times.hide_confirmed_after_ms = <absent>
  bridge.final_report.retirement_times.settle_after_hide_ms = <absent>
  bridge.final_report.retirement_times.settle_after_clear_ms = <absent>
  bridge.final_report.retirement_times.settle_after_destroy_ms = <absent>
  bridge.final_report.retirement_times.settle_targets_ms = <absent>
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = <absent>
  scope_record.manifest_sha256 = <absent>
  scope_record.run_id = <absent>
  scope_record.approval = <absent>
== file 3: l-d2-2.json
  bytes = 11768
  sha256 = e1cb4092bf1fc65c30d7049a6bc76b22a455acc0bd90d8f3a700a8b0a399af34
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
  window.watch.seconds_counted = 31.399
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
  derived picture_presented_span_ms = 129800.561
  window.paired.camera_script = canary
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 204397
  window.paired.camera_report.sha256 = 4823ae43c54d9de073acc37b2406ba6d9f406dd02644399fcdcead8c3d2ad0ed
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 327.577
  window.paired.canary.label = horse
  window.paired.canary.frames = 150
  window.paired.canary.frames_panel_only = 71
  window.paired.canary.label_frames_panel_only = 0
  window.paired.canary.frames_print = 79
  window.paired.canary.label_frames_print = 0
  window.paired.canary.frames_outside_picture = 0
  window.paired.canary.no_label_while_panel_only = true
  window.paired.canary.print_detected = false
  derived start_to_first_presented_ms = 278.567    (from the window's Start click to the window reading the first frame the bridge presented (the picture))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000454
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.822212
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.077454
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.083264
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 788941dd0b5a933358b5da33d881aa7e
  scope_record.approval = acceptance-sitting-L-D2
== file 4: b4.json
  bytes = 28541
  sha256 = 7d496098701b557e9cb3df093347a3d82defa0f25aaccc4bc55b78f694bb922f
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
  window.watch.seconds_counted = 31.303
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
  window.paired.alignment.refusals = target_right_too_few_frames,target_up_too_few_frames,target_down_too_few_frames
  window.paired.alignment.caution = []
  window.paired.alignment.staging = false
  window.paired.alignment.rotation = 90
  window.paired.camera_script = targets
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 209897
  window.paired.camera_report.sha256 = 7c45ca5dd6fa52f0d177964f10796ac17ee70621459d79d004cb2c5db3d5970d
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 297.276
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 7.188
  stops.events.0.hide_returned_after_deadline_ms = 7.24
  stops.events.1.hide_called_after_deadline_ms = 6.09
  stops.events.1.hide_returned_after_deadline_ms = 6.142
  stops.events.2.hide_called_after_deadline_ms = 8.473
  stops.events.2.hide_returned_after_deadline_ms = 8.521
  stops.events.3.hide_called_after_deadline_ms = 8.335
  stops.events.3.hide_returned_after_deadline_ms = 8.407
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 293.041    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000517
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.307283
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.083406
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.112994
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 4d50fc1730411370465146641dbfa796
  scope_record.approval = acceptance-sitting-B4
== file 5: l-d4.json
  bytes = 39801
  sha256 = 451cb5e268e89c27c68ae66313b74fb7f20ac34854380b19b61bdd70b65f1548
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
  window.watch.seconds_counted = 31.397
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
  labels.rows[bottle]: spells = 31, display_seconds = 9.378, longest_gap_seconds = 1.403
  labels.rows[chair]: spells = 1, display_seconds = 0.2, longest_gap_seconds = 21.899
  labels.rows[tvmonitor]: spells = 35, display_seconds = 13.263, longest_gap_seconds = 0.602
  marks.recorded, ms from labels.run_start_ns: centre 86.44, out_of_view 5085.752, in_view 8085.721, out_of_view 10085.711, in_view 13085.708, out_of_view 15085.787, in_view 18085.697, remove 20085.702
    (target bottle: 31 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 5085.752 ms (source cue): the interval running at the mark ends at 5316.026 ms, 230.274 ms after the mark; intervals overlapping 7085.752 ms to the next in_view mark at 8085.721 ms: 1
  derived bottle out_of_view at 10085.711 ms (source cue): the interval running at the mark ends at 10323.333 ms, 237.622 ms after the mark; intervals overlapping 12085.711 ms to the next in_view mark at 13085.708 ms: 1
  derived bottle out_of_view at 15085.787 ms (source cue): no interval of the target running at the mark; intervals overlapping 17085.787 ms to the next in_view mark at 18085.697 ms: 1
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = true
  presence_watch.run_end_reason = standby
  presence_watch.ending_signal = enter_standby_event
  presence_watch.hide_written_after_signal_ms = 0.504
  presence_watch.bridge_hide_after_signal_ms = 0.618
  presence_watch.frames_received_after_signal = 0
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = false
  end.bridge_hide_after_end_ms = 0.37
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
  timings.capture_to_display_age_ms.p50 = 51.713
  timings.capture_to_display_age_ms.p95 = 68.621
  timings.capture_to_display_age_ms.max = 71.259
  timings.capture_to_display_age_ms.count = 114
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 36.186
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 38.084
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 40.151
  timings.input_age_ms.count = 130
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 465.763
  derived start_to_first_presented_box_ms.target_label = 824.86
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 396.258    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 1.994
  window.start_up.first_frame_ms = 87.816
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000539
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.659406
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.086081
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.125038
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = 7d44f4f9fe89d02a46f46cabee5ea4a6
  scope_record.approval = acceptance-sitting-L-D4
== file 6: l-d5.json
  bytes = 60398
  sha256 = 9fff45768cf9971b000ad432bd088b7cdcf10277858a5d5598628cadaa40f7af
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
  window.watch.seconds_counted = 31.304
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
  target.named_fraction = 0.3739
  target.longest_gap_seconds = 1.404
  target.window_start_seconds = 20.61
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
  labels.rows[bottle]: spells = 105, display_seconds = 32.676, longest_gap_seconds = 1.404
  labels.rows[chair]: spells = 3, display_seconds = 0.604, longest_gap_seconds = 44.43
  labels.rows[tvmonitor]: spells = 118, display_seconds = 44.997, longest_gap_seconds = 0.612
  marks.recorded, ms from labels.run_start_ns: centre 118.068, left 61117.719, right 65317.534, up 69517.525, down 73717.501, out_of_view 77917.501, in_view 82917.548, remove 84117.564
    (target bottle: 105 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 77917.501 ms (source cue): the interval running at the mark ends at 78210.89 ms, 293.389 ms after the mark; intervals overlapping 79917.501 ms to the next in_view mark at 82917.548 ms: 3
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = true
  presence_watch.run_end_reason = standby
  presence_watch.ending_signal = enter_standby_event
  presence_watch.hide_written_after_signal_ms = 0.873
  presence_watch.bridge_hide_after_signal_ms = 0.906
  presence_watch.frames_received_after_signal = 0
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = false
  end.bridge_hide_after_end_ms = 0.29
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
  timings.capture_to_display_age_ms.p50 = 73.355
  timings.capture_to_display_age_ms.p95 = 103.172
  timings.capture_to_display_age_ms.max = 114.425
  timings.capture_to_display_age_ms.count = 390
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 31.956
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 34.285
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 81.613
  timings.input_age_ms.count = 450
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 475.96
  derived start_to_first_presented_box_ms.target_label = 823.612
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 398.629    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 2.266
  window.start_up.first_frame_ms = 119.834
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000478
  bridge.final_report.retirement_times.settle_after_hide_ms = 502.911812
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.077067
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.077884
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  scope_record.manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  scope_record.run_id = dfa372f6858144594577376f4949bd9e
  scope_record.approval = acceptance-sitting-L-D5
== file 7: scope-L-D3.json
  bytes = 898
  sha256 = 95b605f4e65c5eaf3b5ebbf81ccf12d98ddf08a9a1ad580c7cdb6893d081b6b3
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D3
  source = synthetic
  max_seconds = 120
  presence_watch = false
  rotation = null
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = 80165453a9d707b5c7e669c8f01a8f7b
  approval = acceptance-sitting-L-D3
  created_utc = 2026-12-08T12:55:02Z
  deadline_utc = 2026-12-08T13:55:02Z
  region present = false
  alignment present = false
== file 8: scope-L-D2.json
  bytes = 898
  sha256 = 2ca3746262bd0b483a9be5a8392bac64d0b8f45e29bc432d72f1f2e3f5ed3acf
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D2
  source = synthetic
  max_seconds = 180
  presence_watch = false
  rotation = null
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = 788941dd0b5a933358b5da33d881aa7e
  approval = acceptance-sitting-L-D2
  created_utc = 2026-12-08T12:57:41Z
  deadline_utc = 2026-12-08T13:57:41Z
  region present = false
  alignment present = false
== file 9: scope-B4.json
  bytes = 894
  sha256 = 01b5f7ec0dd135ae00b291794efc052b9c7ac59de71007a5acacb3d474948a0f
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = B4
  source = synthetic
  max_seconds = 120
  presence_watch = false
  rotation = null
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = 4d50fc1730411370465146641dbfa796
  approval = acceptance-sitting-B4
  created_utc = 2026-12-08T13:08:24Z
  deadline_utc = 2026-12-08T14:08:24Z
  region present = false
  alignment present = false
== file 10: scope-L-D4.json
  bytes = 1049
  sha256 = fe2a78b11d54aaa8b924dd074f63a6f3258ebe2454fd4e59f48fd7e987f1b3f6
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D4
  source = arcturus_camera_left
  max_seconds = 40
  presence_watch = true
  rotation = 90
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = 7d44f4f9fe89d02a46f46cabee5ea4a6
  approval = acceptance-sitting-L-D4
  created_utc = 2026-12-08T13:12:25Z
  deadline_utc = 2026-12-08T14:12:25Z
  region present = true
  alignment present = true
== file 11: scope-L-D5.json
  bytes = 1050
  sha256 = 653a89a31011e693205f236f8bd0a5589e524b4ac512bdbd5e2f38764a3a0e91
  report_kind = one_run_scope_record
 -- a staged one-run scope record
  step = L-D5
  source = arcturus_camera_left
  max_seconds = 100
  presence_watch = true
  rotation = 90
  hud_config_id = head-fixed-box-panel-v1
  revision = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
  manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
  run_id = dfa372f6858144594577376f4949bd9e
  approval = acceptance-sitting-L-D5
  created_utc = 2026-12-08T13:14:06Z
  deadline_utc = 2026-12-08T14:14:06Z
  region present = true
  alignment present = true
== across the files given
  all 11 files given were read = true
  camera report named by l-d2.json is among the files given = not checked    (no camera report was given in this call)
  camera report named by l-d2-2.json is among the files given = not checked    (no camera report was given in this call)
  camera report named by b4.json is among the files given = not checked    (no camera report was given in this call)
  the solve's inputs.display is among the files given = not checked    (no alignment solver output was given in this call)
  the solve's inputs.recognition is among the files given = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json alignment equals the solve's given.alignment = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json region equals the solve's given.region = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json rotation equals the solve's given.rotation = not checked    (no alignment solver output was given in this call)
  scope-L-D5.json alignment equals the solve's given.alignment = not checked    (no alignment solver output was given in this call)
  scope-L-D5.json region equals the solve's given.region = not checked    (no alignment solver output was given in this call)
  scope-L-D5.json rotation equals the solve's given.rotation = not checked    (no alignment solver output was given in this call)
  SV7 one commit and one manifest digest in all 10 reports and records that name them = true
    commit = 6268a6ffb3cce92b1a2c9d0d0558333ddee19b83
    manifest_sha256 = 8c2f616ae4a70eebdac44a35d4c255a5c03e8095354a317e230dad0beb2d22af
(exit 0)
```
