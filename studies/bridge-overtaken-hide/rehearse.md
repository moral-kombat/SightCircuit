# The sitting's displayed steps with a late hide (key "rehearse")

**First line: at the pinned build 357b45b, through the card's own commands, the window and the real camera stage on the fake runtime, every step ended clean in every repeat with the hide taking effect 5, 10 or 20 ms late, the way E110 saw it: L-D4 15 of 15, L-D5 5 of 5, L-D3, L-D2 and B4 5 of 5 each. A real camera run reaches the defect only through a stall of the run's process of about 900 ms while a box is shown. With such a stall L-D4 failed 10 times in 39 attempts: 8 ended unconfirmed and 2 ended early. Every failure had the next frame's show land 0.3 to 9.2 ms after the expiry's hide returned. Every clean run with an expiry had that show 13 ms or more after the hide. Separately, at a hide lag of 200 ms or more, every L-D4 failed (6 of 6). At 150 ms all were clean (3 of 3).**

Written 2026-12-06. This was a rehearsal on the fake runtime in the cloud. Nothing ran on a headset. Nothing was committed, pushed or posted. No git command was run in any copy. `tests/test_frame_claude_install.py` was not run.

S = `S`. H = `S/rhu/rehearse` (my harness). T = `H/tree`, my `cp -a` of `S/accard3/rehearse3/tree` (357b45b, with its built binaries, the fake-backend helper stand-in and the checkpoint manifest).

Tags: **[ran]** I ran it here on the fake runtime. **[code]** I read it in the source. **[card]** read in `S/accard3/acceptance-sitting-card.md`. **[E110]** the evidence entry (a headset report relayed by the Frame manager). **[inference]** my own reading, not stated anywhere.

## 1. How it was run [ran]

- **Copies.** I copied the tree, `vr/` (the fake `vrclient.so`), `home/` (with `extract_sitting.py`), `env.sh`, `drive_window.py`, `h.sh`, the `run_*.sh` scripts and `blocks/` from `S/accard3/rehearse3/` into H. Every path that pointed at rehearse3 now points at H: `env.sh`, `h.sh`, `run_*.sh`, `vr/openvrpaths.vrpath`, and the stand-in `T/.venv-replay/bin/python`. H has its own `xdg/` (mode 700) and its own `out/`. Each run got its own `FAKE_VR_LOG`, `H/runs/<tag>/calls.jsonl`.
- **The commands.** `H/run1.sh STEP TAG` takes two of the card's blocks, byte for byte from `blocks/`. It types the staging block (09, 13, 17, 24 or 29) and then the window block (10, 14, 18, 26 or 31). The only change is a name suffix, so that each run gets a fresh one-run record, report, release file and approval (`scope-L-D4-<tag>.json`, `--approval acceptance-sitting-L-D4-<tag>`, `l-d4-<tag>.go`, `l-d4-<tag>.json`). For L-D4 and L-D5, `SOLVE_REGION` and `ALIGNMENT` come from `extract_sitting.py --given` on `b4-solve-2.json`, the doctored solve that rehearse3 used. The window ran through `drive_window.py` (the wearer's presses). The release file was touched 1 s after the last notice page appeared. The watch is the real 30 s.
- **What differs from rehearse3.** The blocks are run with `eval` in one non-interactive bash in T. They are not typed into tmux shells. The standby event is scripted as rehearse3 did it: `FAKE_VR_EVENTS=26000:106` for L-D4 and `90000:106` for L-D5. The process reading, the record check and the extraction blocks were not repeated.
- **Every count below comes from a run by window** (camera_hud `--window`). I used no terminal form.
- **Baseline.** L-D4 without a lag (`base0`): `presence_ended`/`standby`, exit 0, `cleanup.ok` true, bridge `closed`, 16 take-downs, 15 shows, `visibility_events_missing` 0. That is rehearse3's result (14/13 there; the bottle on the fake frames comes and goes at random).
- **Tools** (all in H): `run1.sh` (one run), `summ.py` (writes each run's `summary.json`: every field asked for), `rule.py` (the display-report lines of each step's "Read by the rule" list), `gaps.py` (from the fake log: for each hide called while the panel was visible, the gap to the next `ShowOverlay`), `stall.py` (the stall, see 4), `stallan.py` (each expiry: deadline, outcome, `settled_by`, and the next frame and show measured from the deadline and from the hide's return). Batches: `batch1.sh` to `batch4.sh`, with logs and summaries `batch*.log` and `batch*.sum`. Per run: `H/runs/<tag>/` holds `report.json`, `summary.json`, the drive log, the result page text, the notice pages, `calls.jsonl`, `scenario.txt`, `load_before`/`load_after`, `stage.out`, `window.err` and, for stall runs, `calls.jsonl.stall.jsonl`.
- **Load.** The machine has 4 CPUs. The runs went one at a time. The 1-minute load average was between 0.00 and 0.77 for every batch except the deliberate contention batch (4.4 to 6.4). One reading of 6.37 at the start of `sr890` was the load average still decaying after that batch.

## 2. The steps as E110 behaved: lag 5, 10, 20 [ran]

| Run (window) | Knobs | Repeats | Clean | Unconfirmed | Other | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| L-D4 baseline | no lag | 1 | 1 | 0 | 0 | td 16, sh 15, vem 0 |
| L-D4 | HIDE_LAG 10 | 5 | 5 | 0 | 0 | td 13-16, sh 12-15, ka 0, fe 0, vem 1; smallest take-down→show gap 176.7 ms |
| L-D5 | HIDE_LAG 10 | 5 | 5 | 0 | 0 | td 48-54, sh 47-53, ka 0, fe 0, vem 0; smallest gap 176.8 ms |
| L-D4 | HIDE_LAG 5 | 5 | 5 | 0 | 0 | td 14-17; smallest gap 173.0 ms |
| L-D4 | HIDE_LAG 20 | 5 | 5 | 0 | 0 | td 13-17; smallest gap 187.5 ms |
| L-D3 | HIDE_LAG 10 | 5 | 5 | 0 | 0 | 405/405, 3 stops each `settled_by api_reading` ~10.18 ms with `api_visible_after_hide` true (E110's shape); td 1, ka 3, fe 3, vem 4 |
| L-D2 | HIDE_LAG 10 | 5 | 5 | 0 | 0 | td 1, ka 0, fe 0, vem 1 |
| B4 | HIDE_LAG 10 | 5 | 5 | 0 | 0 | td 1, ka 4, fe 4, vem 5 |
| L-D4, model a1 | HIDE_LAG 10 + EVENTS_ON_CHANGE_ONLY | 5 | 5 | 0 | 0 | vem 0-1 |
| L-D4, CPU contention | HIDE_LAG 10 + six busy loops | 5 | 5 | 0 | 0 | load 4.4-6.4; processing p95 66-83 ms, max 120-131 ms; smallest gap 175.5 ms |
| L-D4 | HIDE_LAG 150 | 3 | 3 | 0 | 0 | smallest gap 192.2 ms |
| L-D4 | HIDE_LAG 200 | 3 | 0 | 3 | 0 | `error`/`overlay_client_failed`; vem 4-6 |
| L-D4 | HIDE_LAG 250 | 3 | 0 | 3 | 0 | the same; vem 14-16 |

(td take-downs, sh shows, ka keepalives, fe `frame_expired.count`, vem the bridge's `visibility_events_missing`. The "gap" is from the fake's log: a `HideOverlay` returning while the panel was visible, to the next `ShowOverlay`.)

**Every clean run** had the same values: status `presence_ended`/`standby` (L-D3, L-D2 and B4: `completed`/`schedule`), exit 0, `cleanup` `{source_ok, bridge_ok, sinks_ok, ok}` all true. The bridge's final report said `status` `closed`, `cleanup_ok` true, `cleanup_failure_reason` absent, `retirement_hide_confirmed` true and `hide_confirmed_by` `api_reading`, with the retirement's reading going false about 10.2 ms after its hide (event at the same time). There was no panel question. The result page said "The run ended when the headset came off, as planned. The display was taken down." (L-D3, L-D2 and B4: "The run ended on its bound. ..."). Every display-report line of the step's "Read by the rule" list held (`rule.py`; the camera-report, solve and canary lines were not checked here). Example retirement times, `d4L10n1`: `already_not_visible` false, `api_hidden_after_hide_ms` 10.180, `hidden_event_after_hide_ms` 10.181, `hide_confirmed_by` `api_reading`, `settle_after_hide_ms` 250.08, clear and destroy settles 250.14 each, shutdown returned.

**The one `visibility_event_missing` in clean L-D4 runs with a lag** is the client's final hide at the standby. The stop cut off its wait. E110 had the same ("whose wait the stop cut off"). Without a lag it was 0.

**Why it is clean [ran][code].** The client sends a frame only after prepare, detect and present. So the shortest gap from a take-down's hide to the next show was 173-197 ms in every run, even under contention. That is far above 5, 10 or 20 ms, so the take-down's hide had always taken effect, and been read, before the frame's `present()` and its show request came. The `present()` hide that came just before each show was then a no-op on a panel answered hidden, and was never entered in the queue (map, sensing.cpp:92-93). Keepalives were 0 in every camera run: the fake scene's bottle was never away for 2 s. L-D3 and B4 sent keepalives on a hidden panel (no-ops). No camera run had an expiry while a box was shown unless I caused one.

**The lag at which the window rehearsal flips** lies between 150 ms (3 of 3 clean) and 200 ms (3 of 3 unconfirmed). At 200 ms the take-down's hide is still due when the next frame's show comes about 190 ms later. That is the mechanism report's overtake.

## 3. Making L-D4 fail by a stall [ran]

I added no code to the tree. The harness stopped the run's worker process (`camera_hud.py --window-worker`, which holds the pipeline and the frame client) with SIGSTOP. It did this about 2.2-2.9 ms after a `SetOverlayRaw` returned on a visible panel, 8 s after the first show, and sent SIGCONT X ms later (`stall.py`). The bridge, the helper and the watcher kept running. This imitates a run's process that is not scheduled for X ms: a detector stall, a GC pause or a swap. Lag 10 every time.

| Stall X (ms) | Repeats | Clean | Unconfirmed | Show after the expiry's hide returned (failing / clean) |
| --- | --- | --- | --- | --- |
| 860 | 2 | 2 | 0 | no expiry while shown (one expiry on a hidden tile, show 156 ms after) |
| 880 | 2 | 2 | 0 | no expiry |
| 890 | 5 | 5 | 0 | no expiry |
| 900 | 7 (2 + 5) | 5 | 2 | failing 1.16, 0.27 ms; clean: no expiry |
| 905 | 5 | 1 | 4 | failing 4.82, 4.22, 1.15, 3.39 ms; clean: no expiry |
| 910 | 5 | 3 | 2 | failing 9.20, 4.44 ms; clean 13.04 ms, or no expiry |
| 920 | 2 | 2 | 0 | clean 13.63, 21.06 ms |
| 940 | 2 | 2 | 0 | clean 38.4, 38.7 ms |
| 960 | 2 | 2 | 0 | clean 54.9, 65.4 ms |
| 1000 | 2 | 2 | 0 | clean |
| 900 then 1400 (6 s later) | 3 | 1 | 0 | **2 ended early `error`/`overlay_visible_after_hide`** at 17.76 s (overtake at the first stall, then the second stall's withdrawal unsettled); the clean one had no overtake |
| 1400 alone (control) | 2 | 2 | 0 | its withdrawal settled by `api_reading` 12-15 ms after the hide; next frame about 490 ms after the deadline |

Out of 39 stall attempts (34 single stalls and 5 double), 8 ended unconfirmed and 2 ended early. Loads were 0.02 to 0.49.

**The rule, through the real command.** Every failing run had an expiry with `settled_by` `next_frame`, `withdrawal_settled` false and `api_visible_after_hide` true, where the next frame's `ShowOverlay` came 0.27-9.20 ms after the withdrawal's hide returned, inside the 10 ms lag. Every clean run that had an expiry had that show 13.04 ms or more after the hide, and the withdrawal `settled_by` `api_reading`. Whether a given X failed depended on the processing time after SIGCONT and the frame phase. The classification, though, is by the measured show-after-hide gap of each run, which has no exception in 39 runs. So load does not explain the pattern, and I did not pin these runs.

**The smallest change of timing.** A stall of 890 ms was clean 5 of 5. 905 ms failed 4 of 5. 920 ms was clean 2 of 2. Measured directly: a frame whose show lands 9.2 ms after the expiry's hide returned fails, and one at 13.0 ms is clean. At lag 10, the window is a little over the lag, because the fake applies a due hide only when queried (fake_vrclient.cpp:128-136) and the bridge reads just before it presents (mechanism report 2.5).

**Bunching and contention did not do it.** With six busy loops (load about 6), processing never exceeded 131 ms and no stall approached 800 ms: 5 of 5 clean. I did not script a scene that brings the bottle back at a keepalive. The fake scene gave no keepalives in a camera run, and the mechanism report shows a keepalive on a hidden panel is a no-op (sensing.cpp:92-93). Not run here.

## 4. When a step ends unconfirmed: what each side sees [ran][code][card]

### 4.1 At the end only, or early too
- **At the end only** (an overtake, and then no unsettled withdrawal): the run goes to its end as usual. In L-D4 the standby came at 26 s, and the watcher's signal did arrive (`presence_watch.signal_ns` set, `event_count` 1), but the report says `status` `error`, `reason` `overlay_client_failed`, `presence_watch.ended_run` false and `bridge_hide_after_signal_ms` null. `command.exit_code` 1. `cleanup` is `source_ok` true, `bridge_ok` false, `sinks_ok` false, `ok` false. Bridge final report (`st900n2`): `status` `cleanup_failure`, `exit_code` 1, `cleanup_ok` false, `cleanup_failure_reason` `retirement_hide_unconfirmed`, `retirement_hide_confirmed` false, `visibility_events_missing` 1, `bridge_error` null, `presentation_visible` false, `hide_returned_ok`, `clear_texture_returned_ok`, `destroy_returned_ok` and `runtime_shutdown_returned` all true. Its `retirement_times`: `already_not_visible` false, `api_hidden_ns` null, `hidden_event_ns` null, `hide_confirmed_by` null, `hide_confirmed_after_ms` null, `hide_confirm_bound_ms` 250, `settle_after_hide_ms` 503.90, `settle_after_clear_ms` 250.11, `settle_after_destroy_ms` 250.04, `settle_targets_ms` [250, 250, 250], `shutdown_called_ns` and `shutdown_returned_ns` set. Lag-200 runs read the same (`d4L200n1`: `settle_after_hide_ms` 503.36, vem 6).
- **Early** (an overtake, and then any expiry withdrawal that no frame settles within 250 ms): the bridge throws `overlay_visible_after_hide` and the run ends at once. In `sd900x1400n1` and `n2` that was at 17.76 s, before the removal cue at 20 s. Stage `status` `error`, `reason` `overlay_visible_after_hide`, exit 1, `cleanup` as above. Bridge final report: `status` `error`, `bridge_error` `overlay_visible_after_hide`, `cleanup_failure_reason` `retirement_hide_unconfirmed`, `hide_confirmed_by` null, `presentation_visible` false, hide, clear, destroy and shutdown all returned, with settles of 503.6, 250.1 and 250.1 ms. There was no `closed` line. In a real run such an expiry is a tile expiring while taken down, which E109 had 6 times in 30 s, or a second stall. The camera runs here had no expiry while taken down (fe 0), so I made it with a second stall.

### 4.2 The panel and the retirement
In every failing run the fake's log ends `HideOverlay` (the client's final hide, visible true at its return, as under any lag), `HideOverlay` (the retirement's), `ClearOverlayTexture` about 504 ms later, and `DestroyOverlay` 250 ms after that. The bridge then calls shutdown 250 ms later. All returned OK. No step was skipped. The pacing is longer only after the hide: the confirmation loop ran its full 250 ms, then the 250 ms settle (lifecycle.cpp:118-138). `presentation_visible` false. In the fake the panel was hidden about 10 ms after the final hide. **So the panel was taken down and the bridge retired in order. Only the confirmation is missing** (the mechanism report's cause, in the bookkeeping).

### 4.3 What the wearer sees and what the window asks [ran]
- **During the run [inference from the fake's calls].** Nothing unusual. In the stall case the tile froze for about 0.9 s, which is the stall itself, and the next frame replaced it. In the lag-200 case each take-down came 200 ms late. At the end the panel goes as usual.
- **After the run** the window asks **"The run could not confirm that the panel was taken down. Is it gone from the headset?"** It asked this in all 16 failing runs (8 stall, 6 lag 200/250, 2 early), and in no clean run. The condition is `cleanup.ok` and `bridge_ok` (display_guide.py:290-293, display_window.py:805-806). My driver answered "It is gone" (`window.panel_gone` `yes`). Then came the questions, then the watch. At the end only, the watch started after "Headset back on", because the removal cue had been shown (display_guide.py:266-270). Early, the removal question was `not_asked` and the watch started from `run_end`.
- **The result page**: "The run ended: error, overlay_client_failed. Tell the Frame manager." (at the end), or "The run ended: error, overlay_visible_after_hide. Tell the Frame manager." (early). Not "as planned": `planned_removal` needs `status` `presence_ended` (display_window.py:158-175). The drive log shows exit 1 in both.

### 4.4 What the card's rules make of it [card]
- **Rule (c), the step failed.** In L-D4's list (card line 417), `status presence_ended / reason standby`, `presence_watch.ended_run` true, `bridge_hide_after_signal_ms` at most 250 or `end.tile_already_down` true, and `cleanup.ok` true all fail (`rule.py`). L-D5's list fails the same way (line 481).
- **Rule (e), stage nothing and ask.** "any `error` end of a run" and "a helper, watcher, bridge or worker death" (line 163). Both ends are `error`. The card names `overlay_client_failed` and `overlay_visible_after_hide` among the "Ends of its own" (L-D3, line 214; L-D4 refers to bridge errors as rule (e)).
- **Rule (b)** applies only if the wearer answers "It is still there" (line 128), or reports something in the questions after Close. In these runs the panel was in fact gone. Under the mechanism the headset's panel would also be gone [inference], so a truthful wearer answers "It is gone", and (b) does not apply.
- **The one-run record is spent.** `scope_record.consumed` true, `status` `granted` in every failing run. Rule (f): a repeat is a new approval under a new record, offered only after the coordinator has answered.
- So at L-D4 the sitting stops at its first camera boxes, under (c) and (e). The display path did take the panel down. The defect sits in how the bridge confirms it.
- Separately, a stall that leaves an expiry while a box is shown writes `frame_expired.count` 1 or 2. L-D4's `frame_expired` clause is read under (e) until decision 11 is answered (line 419). So even a clean run after a stall stops the sitting until the coordinator answers.

## 5. What this says for the headset [inference]
- **At E110's lag (two samples, each at most 10.1 ms), the take-downs, shows and keepalives of L-D4 and L-D5 do not reach the defect.** The take-down to show gap in a real run is a processing time, at least about 170 ms here. E109's processing p95 was 86.8 ms, so a gap below about 10 ms would need a result produced in under 10 ms after the take-down's result.
- **The one way in at about 10 ms is a stall of about 0.9 s while a box is shown,** with the next frame landing within about the lag after the expiry's hide. In my sweep, of the stalls long enough to cause an expiry while shown (900-1000 ms, 25 single-stall runs), 8 hit the window. How often the Frame's camera run stalls that long is not known. E109's 30 s camera run (old bridge) had no expiry while shown.
- **If the headset's hide lag is ever near the take-down to show gap (about 170-200 ms), every L-D4 and L-D5 fails** (6 of 6 at 200 and 250 ms). Nothing on record bounds the lag under camera load. E110 measured it twice, at most 10.1 ms, in a synthetic run.

## 6. What I ran and what I only read
Ran: everything in sections 1-4, 94 windowed runs in all: 1 baseline, 74 with lag 10 (including 39 stall attempts, 5 under contention and 5 under model a1), 5 at lag 5, 5 at lag 20, and 3 each at 150, 200 and 250. Not run: the process reading, record check, extraction and after-sitting blocks; the knobs `FAKE_VR_HIDE_EVENT_ONLY`, `FAKE_VR_SHOW_READING_LAG_MS` and `FAKE_VR_ORDERED_LAG_MS` in a window run; L-D5 at any lag but 10; a scene that brings the bottle back at a keepalive; any pinned (taskset) run.
Read only: display_window.py (result_text 158-175, panel phase 770-812), display_guide.py (cleanup_confirmed 290-293, planned_removal 266-270), window_worker.py (RunWorker env 198), the card's rules (b), (c), (e), (f) and the lists of L-D3, L-D2, B4, L-D4 and L-D5, overlay_bridge_reporting.cpp (emit_frame_expired 129-175), and the mechanism report.

## 7. Not known
1. What SteamVR on the Frame does with a hide that a show overtakes before it takes effect (mechanism report, not known 1). The fake drops it, and that is what makes these runs fail.
2. The Frame's real hide lag and its spread under camera load. Only E110's two samples exist, each at most 10.1 ms.
3. How often a camera run on the Frame stalls for about 0.9 s while a box is shown.
4. Whether a real process stall behaves like SIGSTOP. A slow detector call keeps the client's writer thread running, but SIGSTOP stops every thread. In both cases no frame is submitted until the result is done (pipeline.py:389-438, code).
5. The edges of the window (about 9-13 ms at lag 10) are the fake's. The fake applies due hides only when queried.
6. The camera-report, solve and canary lines of each step's list were not checked. On fake frames they mean nothing (rehearse3).
