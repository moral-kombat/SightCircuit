# The acceptance sitting: the extraction script's output, from the cloud rehearsal

**From the third cloud rehearsal of 2026-12-06 on a fake OpenVR runtime, with a fake camera helper and synthetic frames, in an offscreen window pressed by a script. Not a measurement on the Frame.** The tree was a copy of `357b45b67ee69d30ab491575d555455eddaaaf89` with the natives built (written `<the checkout>` below); every command block of `acceptance-sitting-card.md` was split from the card mechanically and run in the card's order with the card's own file names, in two emulated shells (yours and the run terminal) whose shell variables persist between blocks. The only changes: in each window block `scripts/camera_hud.py` was replaced by the press script (`drive_window.py PREFIX --`, the same arguments), the release `touch` was typed 1 s after the last notice page appeared, SteamVR's standby was scripted at 26 s (L-D4) and 90 s (L-D5), and the digest placeholder of Part 0 step 7 was replaced by the script's digest for the second run of that block. The last line of each block, `exit=N`, is the shell's exit status of the block as typed (for a block ending in `echo`, that of the `echo`).

The fake frames hold no horse and no bottle where a wearer would hold one, so on them the canary's print line, B4's solve and L-D5's named minute are not met, and the turn-away and coverage figures mean nothing. The solved B4 hand-over was shown only on a copy of the camera report rewritten in the cloud with the review's doctor script (a bottle placed at each target): **not device data**; none of its numbers is written here, and the check value it gives is masked.

Script SHA-256 for these outputs: `0630d90244eb04209d03af5e667cd270159d29a64060c318077f57c9f42702af`.

## Part 0 step 7, the script's digest

As printed (the placeholder not yet filled):

```text
check exit 1
exit=0
(stderr) sha256sum: 'standard input': no properly formatted checksum lines found
```

With the digest filled in:

```text
extract_sitting.py: OK
check exit 0
exit=0
```

## Step 1: L-D3

The card's extraction line on `l-d3.json`:

```text
== file 1: l-d3.json
  bytes = 16495
  sha256 = 7fe686ee193a6646815ad4c6edc5d449aac0f807e2f5802a011178d4cfa03c64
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
  window.watch.seconds_counted = 31.27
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
  end.elapsed_ms = 90000.203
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
  stops.events.0.hide_called_after_deadline_ms = 17.414
  stops.events.0.hide_returned_after_deadline_ms = 17.518
  stops.events.1.hide_called_after_deadline_ms = 11.636
  stops.events.1.hide_returned_after_deadline_ms = 11.714
  stops.events.2.hide_called_after_deadline_ms = 12.922
  stops.events.2.hide_returned_after_deadline_ms = 13.016
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 310.515    (from the window's Start click to the window reading the first frame the bridge presented)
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000676
  bridge.final_report.retirement_times.settle_after_hide_ms = 505.638639
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.099948
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.103009
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 357b45b67ee69d30ab491575d555455eddaaaf89
  scope_record.manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
  scope_record.run_id = f13249a41f769125ac1eb4fa56089542
  scope_record.approval = acceptance-sitting-L-D3
exit=0
```

## Step 2: L-D2

On the fake frames `label_frames_print` is 0 and `print_detected` false: there is no horse in synthetic frames. On the Frame the row needs at least 1.

```text
== file 1: l-d2.json
  bytes = 11787
  sha256 = f8b9e902ca01444502f9565c1577fa1b185456f7c719741f2ee4f6c604a48523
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
  window.watch.seconds_counted = 31.229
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
  derived picture_presented_span_ms = 129800.502
  window.paired.camera_script = canary
  window.paired.camera_report.saved = true
  window.paired.camera_report.status = recognized
  window.paired.camera_report.reason = null
  window.paired.camera_report.cleanup_ok = true
  window.paired.camera_report.helper_launched = true
  window.paired.camera_report.bytes = 204387
  window.paired.camera_report.sha256 = fd0fc5c3eef9301295bc2c54b6a748cba27fb8f3e619979a6cfa1eb218f1c7c3
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 357.679
  window.paired.canary.label = horse
  window.paired.canary.frames = 150
  window.paired.canary.frames_panel_only = 71
  window.paired.canary.label_frames_panel_only = 0
  window.paired.canary.frames_print = 79
  window.paired.canary.label_frames_print = 0
  window.paired.canary.frames_outside_picture = 0
  window.paired.canary.no_label_while_panel_only = true
  window.paired.canary.print_detected = false
  derived start_to_first_presented_ms = 356.038    (from the window's Start click to the window reading the first frame the bridge presented (the picture))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000784
  bridge.final_report.retirement_times.settle_after_hide_ms = 504.648746
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.044347
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.093937
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 357b45b67ee69d30ab491575d555455eddaaaf89
  scope_record.manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
  scope_record.run_id = 4ca1617cdf6e783dd052a12fb117005b
  scope_record.approval = acceptance-sitting-L-D2
== file 2: l-d2-camera.json
  bytes = 204387
  sha256 = fd0fc5c3eef9301295bc2c54b6a748cba27fb8f3e619979a6cfa1eb218f1c7c3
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
  guide.observations.watch_seconds_elapsed = 31.229
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 33.236
  inference_ms.p95 = 44.029
  inference_ms.max = 90.812
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 45.211
  processing_ms.max = 95.0
  input_age_ms.max = 2.265
== across the files given
  all 2 files given were read = true
  camera report named by l-d2.json is among the files given = true    (compared by SHA-256)
  SV7 one commit and one manifest digest in all 1 reports and records that name them = not checked    (fewer than two of the files given name a commit and a manifest digest)
exit=0
```

## Step 3: B4

### The solver block

First run (the solve refused on the fake frames):

```text
solver exit 1
exit=0
```

The same block typed again with the name taken (the guard):

```text
exists, the solver did not run: artifacts/camera-hud/acceptance/b4-solve.json
exit=0
```

### The extraction

```text
== file 1: b4.json
  bytes = 28618
  sha256 = 4e5d2ec1f01090c8b6560807db2b95fe02e4bf16ae86e9efef27fc9313eb147b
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
  window.watch.seconds_counted = 31.285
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
  window.paired.camera_report.bytes = 208976
  window.paired.camera_report.sha256 = 36f74e71599d1c2055ff9f741a25640579f9d6211cf934e03bfd4e527dc23765
  window.paired.ended_pair = neither
  camera_opened = true
  derived camera_start_to_reader_ready_ms = 392.228
 -- D. speed (criterion SV9): from each pause's deadline to the hide's return
  stops.events.0.hide_called_after_deadline_ms = 15.263
  stops.events.0.hide_returned_after_deadline_ms = 15.348
  stops.events.1.hide_called_after_deadline_ms = 11.874
  stops.events.1.hide_returned_after_deadline_ms = 11.958
  stops.events.2.hide_called_after_deadline_ms = 12.5
  stops.events.2.hide_returned_after_deadline_ms = 12.579
  stops.events.3.hide_called_after_deadline_ms = 11.34
  stops.events.3.hide_returned_after_deadline_ms = 11.443
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 462.746    (from the window's Start click to the window reading the first frame the bridge presented (the first target))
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.000598
  bridge.final_report.retirement_times.settle_after_hide_ms = 504.982766
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.105969
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.011876
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 357b45b67ee69d30ab491575d555455eddaaaf89
  scope_record.manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
  scope_record.run_id = 8acc963c7df0c4f8cdbfd02074ea5345
  scope_record.approval = acceptance-sitting-B4
== file 2: b4-camera.json
  bytes = 208976
  sha256 = 36f74e71599d1c2055ff9f741a25640579f9d6211cf934e03bfd4e527dc23765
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
  guide.observations.watch_seconds_elapsed = 31.285
  guide.observations.watch_completed = true
  guide.watch_seconds_required = 30
  guide.steps_not_reached (count) = 0
 -- D. speed (criterion SV9): the camera run's inference and processing
  inference_ms.p50 = 33.845
  inference_ms.p95 = 44.013
  inference_ms.max = 103.772
  inference_p95_budget_ms = 200
  inference_p95_within_budget = true
  processing_ms.p95 = 46.958
  processing_ms.max = 106.711
  input_age_ms.max = 3.015
== file 3: b4-solve.json
  bytes = 3441
  sha256 = 97e995ae24e835d9fd805c71f3c682143fb3ba8a90c0f4974686f58f319e494b
  report_kind = camera_hud_alignment_solution
 -- the alignment solver's output (B4 condition 5)
  status = refused
  refusals = target_right_too_few_frames,target_down_too_few_frames
  for_scope_record = false
  not_for_scope_record = null
  caution = []
  rotation = 90
  inputs.display.sha256 = 4e5d2ec1f01090c8b6560807db2b95fe02e4bf16ae86e9efef27fc9313eb147b
  inputs.display.bytes = 28618
  inputs.recognition.sha256 = 36f74e71599d1c2055ff9f741a25640579f9d6211cf934e03bfd4e527dc23765
  inputs.recognition.bytes = 208976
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
exit=0
```

### The hand-over on the real (refused) solve

The hand-over block, then the printf check, in your shell and in the run terminal, where nothing was set before:

```text
hand-over NOT set: stage nothing, ask the coordinator
exit=0
SOLVE=artifacts/camera-hud/acceptance/b4-solve.json region_numbers=0 alignment_numbers=0 check=cbe5cfdf7c2118a9
exit=0
```

The run terminal:

```text
hand-over NOT set: stage nothing, ask the coordinator
exit=0
SOLVE=artifacts/camera-hud/acceptance/b4-solve.json region_numbers=0 alignment_numbers=0 check=cbe5cfdf7c2118a9
exit=0
```

The guarded L-D4 staging block typed in that state printed nothing and wrote nothing (`test -n` failed):

```text
exit=1
```

The guarded L-D4 window block likewise:

```text
exit=1
```

### The hand-over on the doctored solve (NOT DEVICE DATA)

The doctor script rewrote a copy of `b4-camera.json` as `artifacts/camera-hud/rehearsal-doctored/b4-camera-DOCTORED.json` ("frames set to a bottle: 129 of 150"); the solver block was typed with that file and `SOLVE=artifacts/camera-hud/rehearsal-doctored/b4-solve-DOCTORED.json`, and the hand-over block with that `SOLVE` line. The solver block:

```text
solver exit 0
exit=0
```

The hand-over and the printf check in your shell:

```text
REGION equals given.region = true; given.rotation is 90 = true
hand-over set
exit=0
SOLVE=artifacts/camera-hud/rehearsal-doctored/b4-solve-DOCTORED.json region_numbers=4 alignment_numbers=5 check=<16 characters, the same in both shells>
exit=0
```

In the run terminal:

```text
REGION equals given.region = true; given.rotation is 90 = true
hand-over set
exit=0
SOLVE=artifacts/camera-hud/rehearsal-doctored/b4-solve-DOCTORED.json region_numbers=4 alignment_numbers=5 check=<16 characters, the same in both shells>
exit=0
```

The printf check in a shell in which the hand-over block had not been typed:

```text
SOLVE= region_numbers=0 alignment_numbers=0 check=cbe5cfdf7c2118a9
exit=0
```

## Step 4: L-D4

### The record against the solve

As printed (the real `b4-camera.json`, against the doctored solve): the solve's recognition input is then not among the files, the mismatch the line exists to catch; the record's alignment, region and rotation equal the solve's. On the Frame, with no doctored file, every line must be true. Its last section:

```text
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = false    (compared by SHA-256)
  scope-L-D4.json alignment equals b4-solve-DOCTORED.json given.alignment = true
  scope-L-D4.json region equals b4-solve-DOCTORED.json given.region = true
  scope-L-D4.json rotation equals b4-solve-DOCTORED.json given.rotation = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit=0
exit=0
```

### The extraction

```text
== file 1: l-d4.json
  bytes = 34041
  sha256 = 141785a4042b746d1a42cd7eb87213e9610e785ba414d7e4a760d4e6a10f4636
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
  window.watch.seconds_counted = 31.296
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
  labels.rows[bottle]: spells = 30, display_seconds = 9.606, longest_gap_seconds = 1.395
  labels.rows[chair]: spells = 1, display_seconds = 0.207, longest_gap_seconds = 17.608
  labels.rows[tvmonitor]: spells = 35, display_seconds = 12.731, longest_gap_seconds = 0.599
  marks.recorded, ms from labels.run_start_ns: centre 152.934, out_of_view 5152.13, in_view 8152.094, out_of_view 10152.079, in_view 13152.123, out_of_view 15152.136, in_view 18152.135, remove 20152.14
    (target bottle: 30 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 5152.13 ms (source cue): the interval running at the mark ends at 5392.699 ms, 240.569 ms after the mark; intervals overlapping 7152.13 ms to the next in_view mark at 8152.094 ms: 1
  derived bottle out_of_view at 10152.079 ms (source cue): the interval running at the mark ends at 10406.07 ms, 253.991 ms after the mark; intervals overlapping 12152.079 ms to the next in_view mark at 13152.123 ms: 1
  derived bottle out_of_view at 15152.136 ms (source cue): no interval of the target running at the mark; intervals overlapping 17152.136 ms to the next in_view mark at 18152.135 ms: 2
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
  timings.capture_to_display_age_ms.p50 = 67.677
  timings.capture_to_display_age_ms.p95 = 87.308
  timings.capture_to_display_age_ms.max = 94.799
  timings.capture_to_display_age_ms.count = 112
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 46.119
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 48.91
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 50.261
  timings.input_age_ms.count = 130
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 658.304
  derived start_to_first_presented_box_ms.target_label = 1009.935
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 572.857    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 3.196
  window.start_up.first_frame_ms = 155.483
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.001959
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.282726
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.134557
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.096476
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 357b45b67ee69d30ab491575d555455eddaaaf89
  scope_record.manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
  scope_record.run_id = ea4290473e97a396b875034393adb1df
  scope_record.approval = acceptance-sitting-L-D4
exit=0
```

## Step 5: L-D5

### The record against the solve (as printed, against the doctored solve)

```text
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = false    (compared by SHA-256)
  scope-L-D5.json alignment equals b4-solve-DOCTORED.json given.alignment = true
  scope-L-D5.json region equals b4-solve-DOCTORED.json given.region = true
  scope-L-D5.json rotation equals b4-solve-DOCTORED.json given.rotation = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit=0
exit=0
```

### The extraction

```text
== file 1: l-d5.json
  bytes = 49930
  sha256 = 5f6b37e16f823d07c21d8d7abb311603ab98aca9ab0bd558e6b9bba693c14307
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
  window.watch.seconds_counted = 31.25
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
  target.named_fraction = 0.3753
  target.longest_gap_seconds = 1.412
  target.window_start_seconds = 17.258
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
  labels.rows[bottle]: spells = 105, display_seconds = 32.761, longest_gap_seconds = 1.412
  labels.rows[chair]: spells = 4, display_seconds = 0.819, longest_gap_seconds = 33.248
  labels.rows[tvmonitor]: spells = 118, display_seconds = 44.516, longest_gap_seconds = 0.627
  marks.recorded, ms from labels.run_start_ns: centre 125.997, left 61125.005, right 65324.869, up 69524.925, down 73724.88, out_of_view 77924.84, in_view 82924.888, remove 84124.883
    (target bottle: 105 display intervals; a mark whose source is cue is the time the screen told the wearer to turn, so the 2,000 ms below include the wearer's own turn)
  derived bottle out_of_view at 77924.84 ms (source cue): no interval of the target running at the mark; intervals overlapping 79924.84 ms to the next in_view mark at 82924.888 ms: 5
 -- B2. the removal and the presence watch
  presence_watch.armed = true
  presence_watch.refusal = null
  presence_watch.ended_run = true
  presence_watch.run_end_reason = standby
  presence_watch.ending_signal = enter_standby_event
  presence_watch.hide_written_after_signal_ms = 0.715
  presence_watch.bridge_hide_after_signal_ms = 0.999
  presence_watch.frames_received_after_signal = 0
  presence_watch.lost = null
  presence_watch.lost_ended_run = false
  presence_watch.exit_code = 0
  presence_watch.forced_kill = false
  presence_watch.cleanup_ok = true
  end.tile_already_down = false
  end.bridge_hide_after_end_ms = 0.48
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
  timings.capture_to_display_age_ms.p50 = 106.257
  timings.capture_to_display_age_ms.p95 = 152.994
  timings.capture_to_display_age_ms.max = 177.807
  timings.capture_to_display_age_ms.count = 389
    (capture to display: camera frame observed to the bridge's present call returning; not the headset's display)
  timings.inference_ms.p95 = 45.763
    (inference: the detector's call per processed frame)
  timings.processing_ms.p95 = 48.527
    (processing: one frame's whole processing)
  timings.input_age_ms.max = 122.931
  timings.input_age_ms.count = 449
  pipeline.stale_inputs_skipped = 0
    (input age: camera frame observed to its processing starting, whole run; frames 1,000 ms old or older are skipped and counted in stale_inputs_skipped)
  derived start_to_first_presented_box_ms.any_label = 756.351
  derived start_to_first_presented_box_ms.target_label = 1114.522
    (from the window's Start click to the bridge presenting the first frame with a box: window.started_ns to labels.run_start_ns plus the first interval's start_ms; the panel's own display is not observed)
  derived start_to_first_presented_ms = 666.002    (from the window's Start click to the window reading the first camera frame the stage took, whatever it held (not a box))
  window.start_up.basis = after_bridge_launch
  window.start_up.bridge_ready_ms = 2.576
  window.start_up.first_frame_ms = 127.575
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.001627
  bridge.final_report.retirement_times.settle_after_hide_ms = 504.043984
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.110777
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.088245
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
 -- E. commit and manifest of this run (criterion SV7)
  scope_record.revision = 357b45b67ee69d30ab491575d555455eddaaaf89
  scope_record.manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
  scope_record.run_id = a8b637d162b154717fd5d3b7d45073ed
  scope_record.approval = acceptance-sitting-L-D5
exit=0
```

## After the sitting

The card's last block, on the ten files of the rehearsal (five display reports, five records); only its last section is shown:

```text
== across the files given
  all 10 files given were read = true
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
  SV7 one commit and one manifest digest in all 10 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit=0
exit=0
```

## Attempts made to happen (the card's own file names, in a folder `acceptance-scen/`)

### Cancel on the notice page, then the staging block typed again

The extraction's section A of the cancelled attempt (`l-d3.json`):

```text
== file 1: l-d3.json
  bytes = 2352
  sha256 = 40b610ee80da45f5c5611f1f2ab655fdcff2b825896f2fc2f0d956d52f3316b4
  report_kind = camera_hud_synthetic_boxes
 -- A. the rule between steps (read before staging the next step)
  status = error
  reason = confirmation_declined
  error_type = null
  command.exit_code = 1
  command.refusal = confirmation_declined
  command.remedy = null
  complete = false
  scope_record = null    (the record was not consulted: it is unspent)
  window.flow = synthetic_boxes
  window.starting_state = colour_stable
  window.ended_by = cancel_button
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
  window.final_answers.right_way_up = unanswered
  window.final_answers.see_through = unanswered
  window.final_answers.counter_advances = unanswered
  window.final_answers.blank_in_each_pause = unanswered
  derived final_answers_other_than_yes = right_way_up:unanswered,see_through:unanswered,counter_advances:unanswered,blank_in_each_pause:unanswered    (the questions only; the place answers box_on_bottle_* are listed above)
```

The L-D3 staging block typed again for the retry (the manifest check printed its JSON first; not shown): refused, nothing changed:

```text
exit=1
(stderr) Scope record not written: scope_record_path_invalid: artifacts/camera-hud/acceptance-scen/scope-L-D3.json must be a new .json path in an existing directory
```

### The retry on the same record with `-2` names, the wearer pressing Stop about 40 s into the run

Sections A and B of `l-d3-2.json`:

```text
== file 1: l-d3-2.json
  bytes = 12610
  sha256 = 12ab2d86612311ca2f4e9362af251bc16e23ff748ae2cbe7adc304cd238a6bde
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
  window.watch.seconds_counted = 31.227
  window.final_answers.right_way_up = yes
  window.final_answers.see_through = yes
  window.final_answers.counter_advances = yes
  window.final_answers.blank_in_each_pause = yes
  derived final_answers_other_than_yes = none    (the questions only; the place answers box_on_bottle_* are listed above)
 -- B. step L-D3 (rows L-D3 and G9)
  updates.requested = 405
  updates.acknowledged_presented = 184
  updates.acknowledged_refused = 0
  updates.unacknowledged = 0
  updates.replaced = 0
  updates.expired_before_send = 0
  config.tile_px = 512,512
  end.elapsed_ms = 39752.522
  stops.requested = 3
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
  stops.events.0.hide_called_after_deadline_ms = 15.029
  stops.events.0.hide_returned_after_deadline_ms = 15.135
    (hide_returned_after_deadline_ms: from the stop's deadline, 1,000 ms after the last frame's observation, to the bridge's hide call returning; host monotonic clock; row G9's bound is 250)
  derived start_to_first_presented_ms = 378.185    (from the window's Start click to the window reading the first frame the bridge presented)
```

### Ctrl-C before Start (L-D2, 3 s after the window opened, at the starting-state page)

Section A of each file and the last section:

```text
== file 1: l-d2.json
  bytes = 2813
  sha256 = 2ce812af71fcd538baba9b3ceb433a89d6ab8a5dd649bea416dabb3a4b439392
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
  window.starting_state = null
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
...
== file 2: l-d2-camera.json
  bytes = 5980
  sha256 = 1ff6cacbc57af5e82327a5f9e8a4c466e8aa5ee739675df636718c7e2fc214cf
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
...
== across the files given
  all 2 files given were read = true
  camera report named by l-d2.json is among the files given = true    (compared by SHA-256)
  SV7 one commit and one manifest digest in all 0 reports and records that name them = not checked    (fewer than two of the files given name a commit and a manifest digest)
exit=0
exit=0
```

### L-D4: the helper killed in mid-run, "It is still there", then Ctrl-C once

Section A and the cleanup of `l-d4.json`:

```text
== file 1: l-d4.json
  bytes = 25125
  sha256 = d59d7aa72940a38d1e7aca7118eed8d541e8097659ac4f86a4c598171d95229d
  report_kind = camera_hud_stage
 -- A. the rule between steps (read before staging the next step)
  status = error
  reason = helper_exit_code
  error_type = SightCircuitError
  command.exit_code = 1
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
  window.panel_gone = no
  window.watch.seconds = 30
  window.watch.state = watch_skipped
  window.watch.answer = null
  window.watch.confirmed = null
  window.watch.started_after = run_end
  window.watch.seconds_counted = null
  window.final_answers.boxed_and_named = unanswered
  window.final_answers.gone_on_turn_away = unanswered
  window.final_answers.panel_gone_after_removal = not_asked
  window.final_answers.box_on_bottle_1_centre = on
  derived final_answers_other_than_yes = boxed_and_named:unanswered,gone_on_turn_away:unanswered,panel_gone_after_removal:not_asked    (the questions only; the place answers box_on_bottle_* are listed above)
...
 -- C. cleanup and the paced retirement (criterion SV7)
  cleanup.source_ok = false
  cleanup.bridge_ok = true
  cleanup.sinks_ok = true
  cleanup.ok = false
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
  bridge.final_report.retirement_times.hide_confirmed_after_ms = 0.0006
  bridge.final_report.retirement_times.settle_after_hide_ms = 503.644233
  bridge.final_report.retirement_times.settle_after_clear_ms = 250.096605
  bridge.final_report.retirement_times.settle_after_destroy_ms = 250.137575
  bridge.final_report.retirement_times.settle_targets_ms = 250,250,250
```

## An expired record (probe, not a card command)

A record staged with `--valid-minutes 1` in a probe folder, used at once and again after its deadline (the L-D3 window block with the probe's names). Section A of each report:

```text
== file 1: l-d3.json
  bytes = 4743
  sha256 = 8689dc5e665c8c31e976d50341b641167d3afa290224d910d43d56eff0a03380
  report_kind = camera_hud_synthetic_boxes
 -- A. the rule between steps (read before staging the next step)
  status = refused
  reason = fixed_hud_output_not_approved
  error_type = null
  command.exit_code = 1
  command.refusal = scope_run_would_pass_deadline
  command.remedy = null
  complete = false
  scope_record.status = refused
  scope_record.consumed = false
  scope_record.refusal = scope_run_would_pass_deadline
  scope_record.step = L-D3
  window.flow = synthetic_boxes
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = run_not_started
  window.watch.answer = null
  window.watch.confirmed = null
  window.watch.started_after = null
  window.watch.seconds_counted = null
    (run_not_started: the window found that nothing could have been shown; this attempt did not start)
  window.final_answers.right_way_up = unanswered
  window.final_answers.see_through = unanswered
  window.final_answers.counter_advances = unanswered
  window.final_answers.blank_in_each_pause = unanswered
  derived final_answers_other_than_yes = right_way_up:unanswered,see_through:unanswered,counter_advances:unanswered,blank_in_each_pause:unanswered    (the questions only; the place answers box_on_bottle_* are listed above)
```

```text
== file 1: l-d3-2.json
  bytes = 4725
  sha256 = e23ba0d31f696bfeccea919f122c780cb44d39a10b928290c7fd8242ab6e6ae4
  report_kind = camera_hud_synthetic_boxes
 -- A. the rule between steps (read before staging the next step)
  status = refused
  reason = fixed_hud_output_not_approved
  error_type = null
  command.exit_code = 1
  command.refusal = scope_record_expired
  command.remedy = null
  complete = false
  scope_record.status = refused
  scope_record.consumed = false
  scope_record.refusal = scope_record_expired
  scope_record.step = L-D3
  window.flow = synthetic_boxes
  window.starting_state = colour_stable
  window.ended_by = run
  window.start_hold.released = true
  window.start_hold.timed_out = false
  window.panel_gone = null
  window.watch.seconds = 30
  window.watch.state = run_not_started
  window.watch.answer = null
  window.watch.confirmed = null
  window.watch.started_after = null
  window.watch.seconds_counted = null
    (run_not_started: the window found that nothing could have been shown; this attempt did not start)
  window.final_answers.right_way_up = unanswered
  window.final_answers.see_through = unanswered
  window.final_answers.counter_advances = unanswered
  window.final_answers.blank_in_each_pause = unanswered
  derived final_answers_other_than_yes = right_way_up:unanswered,see_through:unanswered,counter_advances:unanswered,blank_in_each_pause:unanswered    (the questions only; the place answers box_on_bottle_* are listed above)
```

No ledger entry was written for the probe record's run id: it is unspent.

## The script's last section in five cases (rehearsal files; `<tree>` is the checkout)

c1, all four files given with the real (refused) solve; c2, `SOLVE` empty; c3, the record missing; c4a and c4b, a value missing on one side (copies of the rehearsal's record and doctored solve with `region`, respectively `given.rotation`, removed, made for this check); c5, the doctored solve as printed (one "among the files given" line false, as it should be); c6, the doctored camera copy given in place of `b4-camera.json`.

c1-all-given:

```text
$ python -I extract_sitting.py <tree>/artifacts/camera-hud/acceptance/b4.json <tree>/artifacts/camera-hud/acceptance/b4-camera.json <tree>/artifacts/camera-hud/acceptance/b4-solve.json <tree>/artifacts/camera-hud/acceptance/scope-L-D4.json
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve.json inputs.recognition is among the files given = true    (compared by SHA-256)
  scope-L-D4.json alignment equals b4-solve.json given.alignment = not checked    (b4-solve.json holds no given values (status refused))
  scope-L-D4.json region equals b4-solve.json given.region = not checked    (b4-solve.json holds no given values (status refused))
  scope-L-D4.json rotation equals b4-solve.json given.rotation = not checked    (b4-solve.json holds no given values (status refused))
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit 0
```

c2-solve-empty:

```text
$ python -I extract_sitting.py <tree>/artifacts/camera-hud/acceptance/b4.json <tree>/artifacts/camera-hud/acceptance/b4-camera.json  <tree>/artifacts/camera-hud/acceptance/scope-L-D4.json
== across the files given
  all 4 files given were read = false    (unreadable: file 3)
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  the solve's inputs.display is among the files given = not checked    (no alignment solver output was given in this call)
  the solve's inputs.recognition is among the files given = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json alignment equals the solve's given.alignment = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json region equals the solve's given.region = not checked    (no alignment solver output was given in this call)
  scope-L-D4.json rotation equals the solve's given.rotation = not checked    (no alignment solver output was given in this call)
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit 0
```

c3-record-missing:

```text
$ python -I extract_sitting.py <tree>/artifacts/camera-hud/acceptance/b4.json <tree>/artifacts/camera-hud/acceptance/b4-camera.json <tree>/artifacts/camera-hud/rehearsal-doctored/b4-solve-DOCTORED.json <tree>/artifacts/camera-hud/acceptance/scope-L-D4-missing.json
== across the files given
  all 4 files given were read = false    (unreadable: file 4)
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = false    (compared by SHA-256)
  SV7 one commit and one manifest digest in all 1 reports and records that name them = not checked    (fewer than two of the files given name a commit and a manifest digest)
exit 0
```

c4a-record-value-missing:

```text
$ python -I extract_sitting.py <tree>/artifacts/camera-hud/acceptance/b4.json <tree>/artifacts/camera-hud/acceptance/b4-camera.json <tree>/artifacts/camera-hud/rehearsal-doctored/b4-solve-DOCTORED.json <cases>/scope-L-D4-noregion.json
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = false    (compared by SHA-256)
  scope-L-D4-noregion.json alignment equals b4-solve-DOCTORED.json given.alignment = true
  scope-L-D4-noregion.json region equals b4-solve-DOCTORED.json given.region = not checked    (scope-L-D4-noregion.json holds no region)
  scope-L-D4-noregion.json rotation equals b4-solve-DOCTORED.json given.rotation = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit 0
```

c4b-solve-value-missing:

```text
$ python -I extract_sitting.py <tree>/artifacts/camera-hud/acceptance/b4.json <tree>/artifacts/camera-hud/acceptance/b4-camera.json <cases>/b4-solve-norotation.json <tree>/artifacts/camera-hud/acceptance/scope-L-D4.json
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-norotation.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-norotation.json inputs.recognition is among the files given = false    (compared by SHA-256)
  scope-L-D4.json alignment equals b4-solve-norotation.json given.alignment = true
  scope-L-D4.json region equals b4-solve-norotation.json given.region = true
  scope-L-D4.json rotation equals b4-solve-norotation.json given.rotation = not checked    (b4-solve-norotation.json holds no rotation)
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit 0
```

c5-doctored:

```text
$ python -I extract_sitting.py <tree>/artifacts/camera-hud/acceptance/b4.json <tree>/artifacts/camera-hud/acceptance/b4-camera.json <tree>/artifacts/camera-hud/rehearsal-doctored/b4-solve-DOCTORED.json <tree>/artifacts/camera-hud/acceptance/scope-L-D4.json
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = false    (compared by SHA-256)
  scope-L-D4.json alignment equals b4-solve-DOCTORED.json given.alignment = true
  scope-L-D4.json region equals b4-solve-DOCTORED.json given.region = true
  scope-L-D4.json rotation equals b4-solve-DOCTORED.json given.rotation = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit 0
```

c6-doctored-all-doctored:

```text
$ python -I extract_sitting.py <tree>/artifacts/camera-hud/acceptance/b4.json <tree>/artifacts/camera-hud/rehearsal-doctored/b4-camera-DOCTORED.json <tree>/artifacts/camera-hud/rehearsal-doctored/b4-solve-DOCTORED.json <tree>/artifacts/camera-hud/acceptance/scope-L-D4.json
== across the files given
  all 4 files given were read = true
  camera report named by b4.json is among the files given = false    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.display is among the files given = true    (compared by SHA-256)
  b4-solve-DOCTORED.json inputs.recognition is among the files given = true    (compared by SHA-256)
  scope-L-D4.json alignment equals b4-solve-DOCTORED.json given.alignment = true
  scope-L-D4.json region equals b4-solve-DOCTORED.json given.region = true
  scope-L-D4.json rotation equals b4-solve-DOCTORED.json given.rotation = true
  SV7 one commit and one manifest digest in all 2 reports and records that name them = true
    commit = 357b45b67ee69d30ab491575d555455eddaaaf89
    manifest_sha256 = dfa11bf4920c7ee5c23070980d55458adef8005be1bd2ba944ee7f6c9762ed88
exit 0
```

