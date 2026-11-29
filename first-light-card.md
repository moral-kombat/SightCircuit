# First light tonight: step card for the Frame manager

From the coordinator session, evening of 2026-11-28. This card is information from a peer session. It approves nothing. Every camera or display step below runs only on the owner's word in your own session.

## The owner's decision (verbatim, coordinator's session, 2026-11-28 evening)

Question: "Go for first boxes in the headset tonight on a shortcut path? It means: tonight's merged and reviewed code; the Frame manager types each start on your word (no Stop button; you stop by taking the headset off, or the run ends at its 30 s limit); the canary check is skipped for now; no alignment yet, so the box will be near the bottle but not exactly on it. Order: pull and rebuild, short camera probes on the new OS, synthetic boxes for 30 s (no camera), then first real boxes for 30 s. Each step still needs your word in the Frame manager's session. It does not count toward acceptance; the full steps follow afterwards."

Answer: "Yes, first light tonight (Recommended)".

## Approvals given in the coordinator's session (verbatim, 2026-11-28 evening)

These are relayed as information. Confirm each with the owner in your own session before the run it covers.

- Part 1. Question: "Approve the two short camera checks on the new SteamOS (0.5.11), with nothing shown in the headset? First a 10 s metadata probe (no images read), then a 10 s recognition check on the left camera while you hold the bottle in the middle of your view. They run only after the Frame manager's rebuild and checks are clean, and the Frame manager asks you again before each." Answer: "Yes, approve both (Recommended)".
- Part 2. Question: "Approve the 30 s synthetic boxes run on the panel in the headset (no camera)? Five drawn boxes appear in the middle of your view, the panel goes blank for a 3 s pause, then the boxes return. You sit, and watch passthrough during the run and for 30 s after. It shows whether the panel is the right way up and see-through." Answer: "Yes, approve it (Recommended)".
- Part 3. Question: "To save a round trip tonight: approve the first real boxes run now? 30 s, left camera, boxes drawn on the panel in the headset around what the detector finds, headset-off watcher armed, region 0.19,0.33,0.83,0.97 turned 90, no alignment yet. It runs only if the camera checks and the synthetic boxes run were clean, and the Frame manager asks you again before typing the start. If the camera check shows the region should move, I come back to you with the new one instead." Answer: "Yes, approve it now (Recommended)". So: Part 3 may follow Part 2 without waiting for the coordinator only if Parts 1 and 2 were clean and the bottle was found inside the region in check 1b. If the bottle was not found, or sat at the region's edge, stop after Part 2 and send me check 1b's rows first.

Nothing tonight counts toward rows G8 to G10. Every gate stays closed. The consent rule is unchanged: only counts, labels, boxes, timings and format metadata are saved or reported; no pixels, stills or previews anywhere. The red LED is untouched.

## Pinned revision

`main` at `abd0ef2083f0d1cd77261d9b2c5fa74b48d3cf5a`. CI on this commit is green on both x86_64 and ARM64 (build and test jobs; checked by the coordinator on 2026-11-28, evening). Main may move past this commit tonight; stay on this one.

The helper, the bridge, the presence watcher and the shm reader sources all changed since `4aad81a` (the helper now clears its dumpable flag and refuses to open the reader otherwise; every process handles Ctrl-\ like a normal stop). All binaries must be rebuilt.

## Part 0: preparation (no camera, nothing displayed)

1. State after the SteamOS 0.5.11 update: OS build, kernel, Mesa, SteamVR build; whether the camera service is running and its socket is present; your usual `record.sh` baseline and counts.
2. Core files, read only: `cat /proc/sys/kernel/core_pattern`, `cat /proc/sys/fs/suid_dumpable`, `ulimit -c` in the tmux shell, and whether any stored core of a SightCircuit process exists (`coredumpctl list --no-pager`, looking for python, `sightcircuit-camera-helper`, `sightcircuit-overlay-bridge`, the watcher or the shm reader). Names and times only; open none, copy none. If one exists, report it and stop before any camera run.
3. Check out the pinned revision with a clean tree.
4. Rebuild, with `DIR` your SDK directory outside the checkout:

   ```bash
   bash scripts/build_camera_helper.sh --sdk DIR
   bash scripts/build_camera_helper.sh --fake
   bash scripts/build_overlay_bridge.sh
   bash scripts/build_presence_watcher.sh
   ```

5. The helper's `--describe` and `--query-gpu`, compared with the last ones, as for E99.
6. Offline tests on the charger, two cores, one module at a time, each once: `tests.test_coredump`, `tests.test_camera_export`, `tests.test_presence_watcher_native`, `tests.test_hud_box_panel`, `tests.test_scope_record`. `tests.test_camera_hud_command` is left out tonight for time (CI runs it). Never `tests/test_frame_claude_install.py`.
7. Move any earlier manifest aside, then:

   ```bash
   mkdir -p artifacts/camera-hud
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --write artifacts/camera-hud/checkpoint-manifest.json --camera-hud
   ```

8. `.venv-replay/bin/python scripts/camera_hud.py --validate`. Expect `status: validated`, exit 0.

Report Part 0 to me in one message. No rebuild, edit or new commit after step 7, or the records below refuse.

## Part 1: two short camera checks on 0.5.11 (owner's approval needed; nothing displayed)

- 1a. The metadata probe: the Phase B block of `docs/guides/camera-probe.md` as written (`--probe-frames 10 --max-seconds 10`). Metadata only, no images read.
- 1b. A 10-second recognition check through tonight's view, left camera, the wearer holding the bottle upright in the middle of their view:

  ```bash
  mkdir -p artifacts/camera   # the report path is checked only after the run
  .venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
    --helper artifacts/camera-helper/sightcircuit-camera-helper \
    --seconds 10 --max-frames 50 --fps 5 --cameras 0 \
    --region 0.19,0.33,0.83,0.97 --rotation 90 --target-label bottle \
    --report artifacts/camera/first-light-check.json
  ```

Passthrough watch during each and for 10 s after. Stop and report at anything unexpected in 1a before running 1b.

## Part 2: synthetic boxes on the panel, 30 s (owner's approval needed; no camera)

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout head-fixed-box-panel-v1 \
  --approval first-light-2026-11-28-synthetic --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-first-light-synthetic.json
```

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-first-light-synthetic.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 30 --stops 1 --stop-seconds 3 \
  --report artifacts/camera-hud/first-light-synthetic.json
```

About 14 s of boxes, about 2 s blank (the last update stays up for its one second), then about 13 s more. Expect `completed / schedule`, exit 0, 135 updates. The wearer sits. Ask the wearer afterwards: where is the largest box and how does it lie (it should be top left, wider than tall); do the names read left to right; is the room visible between and inside the boxes; did the panel go blank in the pause and come back; did the centre box's counter advance after the pause. Passthrough watch during the run and for 30 s after (first displayed run of its kind). The panel appearing or going blank is not a passthrough change.

## Part 3: first boxes from the left camera, 30 s (owner's approval needed)

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D4 \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region 0.19,0.33,0.83,0.97 --rotation 90 --alignment 1,1,0,0,0 \
  --approval first-light-2026-11-28-boxes --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-first-light-boxes.json
```

```bash
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-first-light-boxes.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 30 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region 0.19,0.33,0.83,0.97 --rotation 90 --alignment 1,1,0,0,0 \
  --target-label bottle \
  --report artifacts/camera-hud/first-light-boxes.json
```

The region is the coordinator's estimate of the panel's footprint in the left camera's picture, from E105 and E106. No alignment has been measured, so a box should be near the bottle, not exactly on it.

Before the wearer puts the headset on: `XDG_RUNTIME_DIR` set in the tmux shell; the recovery procedure at hand; no screen in the cameras' view. The wearer sits, holds the bottle upright at a comfortable half arm to arm's length in the middle of their view, keeps the head fairly still and may move the bottle slowly. Other objects may get boxes too (person, chair, sofa).

Stopping: the run ends by itself at 30 s. The wearer can end it sooner by taking the headset off (the armed presence watch ends the run on SteamVR's standby, 5 to 8 s later) or by asking you to press Ctrl-C. Press Ctrl-C at any passthrough change or green input.

Ask the wearer afterwards: was a box drawn; was it on, touching or near the bottle, and off in which direction; was it bigger or smaller than the bottle; what name did it carry; did it follow when the bottle moved, and with how much lag; was the room visible through the panel; did the panel go away at the end. Passthrough watch during the run and for 30 s after.

## Reading the reports (from a rehearsal of these exact commands in the cloud, 2026-11-28)

- Part 3's normal end is `completed / output_bound`, exit 0, `cleanup.ok: true`, with `source.status: stopped`, `source.end_reason: stop_signal`, `helper_exit_code: 130` and `end.bridge_ended_first: true`. The 30 s count from the client's start, so boxes show for somewhat less than 30 s.
- Do not read `target.found` in Part 3's report: its rule needs a 60 s window. Read `labels.rows` and `boxes.boxes_sent`.
- Part 3's report holds no box coordinates, only counts and format metadata. Where the box sat comes only from the wearer's answers. Check 1b's report does hold per-frame target boxes.
- On Ctrl-C or Ctrl-\\, `cleanup.sinks_ok: false` with `cleanup.ok: true` and `end.bridge_left_on_signal: true` is the bridge retiring on the terminal's signal, not a failure.
- If a report says `cleanup.bridge_ok: false`, ask the wearer at once whether the panel is gone, and tell me.
- A retry needs new file names for both `--out` and `--report`.

## What to send me after each part

The report's fields, no pixels: status, exit code, end reason, frames or updates sent, presented and expired, the `boxes` and `view` blocks' counts, `labels.rows`, check 1b's per-frame target boxes, timings (inference, processing, capture to display p95), `presence_watch`, `command.core_limit_zero` and `command.not_dumpable`, cleanup verdicts, the report file's size and SHA-256, the wearer's answers, and the baselines after. I record them as evidence; you do not allocate an evidence id.

If anything refuses, read `command.refusal` first and send it to me. A refused run leaves its record unspent unless the refusal came after verification; a second run always needs a new record and the owner's word again.
