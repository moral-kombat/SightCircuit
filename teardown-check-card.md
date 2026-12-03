# Teardown check: step card for the Frame manager

From the coordinator session. This card is information from a peer session. It approves nothing. The run below happens only on the owner's word in your own session.

## Why

On 2026-11-28 SteamVR's compositor crashed about 100 ms after the bridge's normal close at the end of the first camera boxes run (E109), and the synthetic boxes run ended at its first pause on the bridge's same-instant hide check (E108). The camera track and every displayed step were stopped under the passthrough rule. PR #137 (item L23) changes the bridge: a hide is confirmed by its own event or reading within 250 ms, and every end runs a paced retirement (hide, confirmed, then 250 ms before each of clear, destroy and `VR_Shutdown`), each step timed in the report. Only a run on the Frame can show whether the compositor survives the new end.

## The owner's decision (verbatim, coordinator's session)

Question: "Once the bridge fix (#137) is merged (CI running now), reopen displayed steps for one test: a single 30 s synthetic boxes run on the Frame, no camera, under its own one-run record, to see whether SteamVR survives the bridge's new slow teardown? Camera runs stay stopped until you decide after seeing the result." Answer: "Yes, one synthetic run (Recommended)".

So the passthrough rule's stop is lifted for this one run only. Every camera run stays stopped. Confirm with the owner in your own session before the run.

## Pinned revision

`main` at `357b45b67ee69d30ab491575d555455eddaaaf89` (#133, #137 to #154 and #156 to #166 merged; CI green on each pull request, and on this commit on x86_64 and on ARM64). Stay on it, also when `main` moves on. This replaces the earlier pins (`f250af8`, `40d294f`, `b2054b4`, `8fa371c`, `4daa084`, `8391d9f`); anything prepared at an earlier commit is redone at this one.

What changed since the earlier pin, all of it rebuilt by Part 0:
- #141 and #144: the bridge has no `--test-panel`, no `--stdin` and no real `--calibration-marker` mode any more (every spelling exits 64 before any OpenVR call). `--fixed-hud` is the one mode that shows anything. Its connect, run and end are unchanged: in review the bridge from before #144 and the one after it made the same OpenVR calls in the same order on a fake runtime in 31 scenarios. The end that this check is about is #137's.
- #143 and #145: the watch sentence in the camera helper's notices changed by the owner's decision of 2026-11-30, so the contract digest moved to `947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b`; and since #145 a helper states that digest in `--describe`, and every command that exports frames refuses a helper that states another digest or none (`contract_digest_mismatch`) before anything is launched for the export. Every helper built on the Frame so far states none, so the rebuild in Part 0 is what makes the next camera step possible. After it, `--describe` of the SDK-built helper shows `contract_digest` equal to the value above; report it.
- #142 and #147: Python and documents only, no native program. #142 adds the headset window's second part (the canary and the alignment targets by window, each with a camera run); this run does not use the window. Both change notices by the owner's decisions: the ledger sentence names the process id (2026-11-30) and the pause clause is a sentence of its own (2026-12-01). #147 also sets the guided camera window's watch to 10 s.
- #140, #146: documents only. #148: tests only.
- #149 and #150: #149 is documents, the report template and their tests. #150 is Python only; no native source changed after `4daa084`, and the contract digest is the one above. For this run two things differ. `--validate` now forces offscreen Qt itself (step 7). And the report's `cleanup.bridge_ok` is now true also for a bridge that was ended from outside but retired paced and said so in its own final report; before, such an end gave `cleanup.ok` false. The run's two commands, its notice and the report's field names are unchanged. The rest of #150 is about runs by window and the camera worker, which this run does not use.
- New at this pin, #151 to #154, #156 to #160, #162, #165 and #166: tests, CI, documents and the README's generated account. #157 also puts the run's bounds on the headset window's first notice page; this run does not use the window.
- New at this pin, #161 and #163: `camera_hud --validate` (step 7) only. Its strip and panel camera passes now end once the stage has processed six frames, and one more pass (`camera_end`) ends on the fake helper's own bound, as a device run ends. The report is schema 8, and each camera part carries its pass's counts (`frames_processed`, `stale_inputs_skipped`, `stale_results_skipped`, `processing_ms_max`). The reason: in the cloud a first run failed with `camera_path_failed` in three sessions. It was then captured once at this pin, on a machine restarted eleven minutes before: the first frame of the first camera pass took 6.9 s, nothing read the fake helper's stream meanwhile, and the helper ended the pass after its two seconds without a reader (`camera` part: status `error`, reason `consumer_stalled`, `frames_sent` 0, `processing_ms_max` 6930.791); the run straight after said `validated`. #163 does not prevent that case. A fix is in work and is not in this pin. My note to you of 2026-12-03 about step 7 is replaced by step 7 below.
- New at this pin, #164: the display ledger of camera runs (a label's spells). This run opens no camera and does not use it. It matters for reading an earlier camera report; see the last section.
- Between `8391d9f` and this pin no native source, no build script and nothing under `sightcircuit/camera`, `sightcircuit/runtime` or the synthetic drivers changed; in `camera_hud.py` only the camera run and the validation changed, not `run_synthetic_rows`. The contract digest is the one above. The run's two commands, its notice and its report's field names are unchanged.

This run opens no camera. The notice it shows is the synthetic boxes notice. It now reads, in full, so that you can compare it with the terminal:

> camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in the headset, for the bounds shown below. In any scheduled pause the panel must go blank within about a second. The largest box, which is wider than tall, should appear at the top left. No camera is opened and nothing is detected. Nothing is saved but the report of counts and timings, printed on this terminal and written to a file only if you named --report. The approval record is marked as used (run id, step, time and process id; no camera data). Stop with Ctrl-C at any passthrough change, any green input, or when the wearer asks. Typing yes starts this one run; it is not an approval and creates no scope record.

## Part 0: preparation (no camera, nothing displayed)

1. State: boot, OS build, SteamVR build, the usual counts and `record.sh` baseline; whether the camera service's socket is present (not needed for this run).
2. Check out the pinned revision with a clean tree.
3. Rebuild everything (the bridge, the watcher, the helper and the shm reader sources changed since the Frame's last builds):

   ```bash
   bash scripts/build_camera_helper.sh --sdk DIR
   bash scripts/build_camera_helper.sh --fake
   bash scripts/build_overlay_bridge.sh
   bash scripts/build_presence_watcher.sh
   bash scripts/build_shm_reader.sh
   ```

4. Offline tests on the charger, two cores, one module at a time, each once: `tests.test_coredump`, `tests.test_presence_watcher_native`, `tests.test_scope_record`, `tests.test_fixed_hud_runtime`. Never `tests/test_frame_claude_install.py`.
5. Move the earlier manifest aside, then write a new one:

   ```bash
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --write artifacts/camera-hud/checkpoint-manifest.json --camera-hud
   ```

6. Fetch the public seed images (checksum-pinned, from the project's evaluation set; the canary's validation part needs them): `.venv-replay/bin/python scripts/evaluate_detectors.py --fetch`.
7. `.venv-replay/bin/python scripts/camera_hud.py --validate`: expect `validated`, exit 0, report schema 8. The command forces offscreen Qt itself, whatever `QT_QPA_PLATFORM` says in your environment, so nothing appears on the Frame's display (checked in the cloud at this pin with `QT_QPA_PLATFORM=xcb` set). It took about 108 s in a cloud container; allow several minutes on the Frame's two cores. If it does not say `validated`: keep the whole report it printed (counts and timings of the fake path only; each camera part says how far its pass got) and run it once more. If the first report failed only in its `camera` part (every other part `ok`), with that part's reason `consumer_stalled` or its `frames_sent` 0, and the second run says `validated`, that is the cold start described above: send me both reports with your Part 0 report and carry on; Part 1 does not use the camera path and still waits for the owner's word. In every other case send me both and do not go on to Part 1 on your own reading. If a camera part says `contract_digest_mismatch`, a program from before this pin's rebuild is still in place: redo step 3.

Report Part 0 to me in one message, with the helper's `build_commit` and `contract_digest` (from `--describe`), the bridge binary's SHA-256 and the new manifest's digest.

## Part 1: one synthetic boxes run, 30 s, no camera (owner's approval needed)

Run it in the tmux session that lives outside your own service unit, as on 2026-11-28. Never close that pane or send Ctrl-Z during the run; stop only with Ctrl-C.

Before the run: have the recovery procedure of 2026-11-28 at hand (what you did after the compositor crash). When the command shows its notice and bounds, the owner reads them or you read them out; type `yes` only on the owner's word for this run.

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout head-fixed-box-panel-v1 \
  --approval teardown-check-2026-11-29 --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/scope-teardown-check.json
```

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/scope-teardown-check.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 30 --stops 1 --stop-seconds 3 \
  --report artifacts/camera-hud/teardown-check.json
```

If the command is refused after the typed `yes` (for example `scope_manifest_not_verified` because the tree is not clean), nothing was launched and the record is unspent, but the report file is already written: repeat with another `--report` name, since the command refuses an existing file.

The wearer sits. They should see about 14 s of boxes, the panel blank for about 2 s, then about 13 s more; at the end the panel goes away.

Ask the wearer afterwards: did the panel go blank in the pause and come back; did the centre box's counter advance after the pause; did the panel go away at the end; did anything go black or restart; passthrough during the run and for 30 s after. Record the journal from the bridge's start to 30 s after its end: any vrcompositor or vrserver line, any crash dump or coredump line.

## What to send me

From the report, no pixels:
- status, reason, exit code, `complete`, updates submitted and presented (`updates.acknowledged_presented`);
- the stop's event: `withdrawal_settled`, `settled_by`, `api_hidden_after_hide_ms`, `hidden_event_after_hide_ms`, `settled_after_deadline_ms`, `within_bound`;
- `bridge.visibility_latency` in full;
- the bridge's final report: `retirement_times` in full, `cleanup_ok`, and `cleanup_failure_reason` if it is there (it is written only when cleanup failed);
- `cleanup` block; the report's size and SHA-256;
- the wearer's answers word for word; the journal lines; the baselines after.

If the compositor crashes again: stop, restart nothing, and send me the journal timeline as on 2026-11-28.

## Separate from the check: one reading of the saved E109 report (no run, nothing displayed, only on the owner's word)

#164 found that the display ledger booked one spell too many each time a tile's deadline passed while the next frame was uploading: the overlay stayed up, but the report shows two intervals a fraction of a millisecond apart. Displayed time and the longest gap are not affected. E109's "22 spells" may include such splits. Nothing is re-run for this; it is a count from the report file saved on 2026-11-28.

If the owner agrees in your session, send me from that report, counts only:
- for each row of `labels.rows`: its label, `spells`, and how many consecutive pairs of its `intervals` are less than 1 ms apart (the next `start_ms` minus this `end_ms`);
- `labels.spells_dropped` and `labels.target_spells_dropped`;
- `frame_expired.count`, `frame_expired.dropped`, and how many of `frame_expired.events` have `outcome` `replaced`;
- `frames.expired` and `frames.expired_in_upload`.
