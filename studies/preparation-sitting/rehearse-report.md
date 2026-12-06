# Preparation sitting card: independent cloud rehearsal (for the coordinator; not part of the card)

Cloud only, 2026-12-06, x86_64 container, 4 cores. Nothing touched the headset; nothing here approves a run. No file in
<checkout> was changed (its `git status --porcelain` is empty before and after; HEAD ca02d42, which moved
from 6589156 during the day by documents-only merges #184 to #187: `git diff --stat 6589156 ca02d42 -- sightcircuit
scripts tools tests` is empty). No writing git command ran anywhere: the copy has no `.git`, and a stand-in `git` on
PATH answers only read-only queries with fixed values (HEAD ca02d42…, branch main, clean tree, empty diff) and refuses
everything else; all 157 calls are logged and the only refused ones are A3's `fetch` and test_scope_record's 96
`git init` (rehearse/shim/calls.log). tests/test_frame_claude_install.py, `unittest discover` and
run_tests_no_skips.py were not run. One run at a time.

Tags: **read** (code or documents, file:line), **ran** (run by me here), **not known** (on the headset).

## How the copy was built and driven

- `rehearse/home/sightcircuit/`: `cp -a` of every tracked top-level entry of the checkout and of `.cache/{openvr,
  sightcircuit,vulkan-headers,Microsoft,mesa_shader_cache}` (no `.git`, no `.venv*`, no uv/pip caches);
  `.venv-replay` is a symlink to the given interpreter's environment. HOME = `rehearse/home`, so the probe guide's
  `cd "$HOME/sightcircuit"` lands in the copy, and `~/acceptance-sitting` is `rehearse/home/acceptance-sitting`.
  XDG_RUNTIME_DIR = `rehearse/xdg` (mode 700). DISPLAY and QT_QPA_PLATFORM unset in the shell blocks (as the card's
  run terminal expects); `QT_QPA_PLATFORM=offscreen` only for the window runs.
- State before Part A, standing for the Frame at 357b45b (setup, not card): the SDK helper's place held by a
  stand-in script that runs the fake-backend helper built in the copy (adding `--fake-scenario export_nv12
  --pixel-path cpu_linear` for `--export-frames`, as the earlier rehearsals did), a stand-in `build-report.json`
  (the probe block copies it under `set -e`), an "old" manifest written with `checkpoint_manifest.py --write …
  --camera-hud` (it needs `artifacts/camera-hud/` to exist; ran: without it, "Checkpoint manifest not written:
  artifacts/camera-hud is not an existing directory", exit 1), and `positions_summary.py` (cfc9e732…bc47, from tcc/)
  in `~/acceptance-sitting`.
- Placeholders filled with the copy's values (rehearse/fill.sh): `<COMMIT>` ca02d420225996d828054bae9c4da48037f016d3,
  `<COMMIT_SHORT>` ca02d42, `<SCHEMA>` 5, `<REGION_D>` 0.07,0.33,0.93,0.97 (and once 0.00,0.33,1.00,0.97),
  `<CANARY_SUMMARY_SHA256>` a86adefb…8693 (the draft's script, unchanged), `DIR` left literal (no SDK here).
- Every bash block of the card was split out verbatim (rehearse/blocks/b01 to b26, by card line) and run with
  `bash` (rehearse/run.sh: stdout, stderr, exit of the block's last command, seconds, /proc/loadavg before and after,
  in rehearse/logs/). B1 and B2 ran under a pseudo-terminal (rehearse/ptydrive.py) that types `yes` when the
  notice and prompt have appeared. The window blocks ran with only the interpreter word replaced by the driver of
  the earlier rehearsals (rehearse/drive.py, a copy of prep/drive.py: the product's own `camera_guide` main inside a
  QApplication, clicking visible enabled buttons, the card's release block run from a second process at a set time);
  every screen is logged in rehearse/logs/<name>.jsonl.
- Part C and D detection cases the fake helper cannot produce (bottle often, horses at all) were made from real
  reports by rehearse/doctor2.py: it writes or strips the target label in chosen frames and recomputes the
  per-frame target records, `summary`, `target.frames_with_target` and `labels_seen` with the product's own
  `marks.target_of` and `marks.summarize`. Check (ran): on the undoctored positions and canary reports, `summarize`
  reproduces the report's own `summary` exactly ("summary reproduced: True"), so the doctored copies are internally
  consistent the way a real report is.

## Block by block (ran unless marked)

Times are this container's (not Frame figures). Load is the 1-minute average.

| Card block (line) | Exit / last line | Time, load | Matches the card? |
| --- | --- | --- | --- |
| Part 0 `ps … -C vrserver,vrcompositor,CameraControl` (51) | prints nothing, exit 1 | 0.0 s | as the card says for the cloud. **Frame: not known** |
| A2 tree (88) | `main`, `ca02d420…`, `clean` | 0.0 s | yes (Frame: 357b45b…, not known until run) |
| A3 fetch and fast-forward (96) | stand-in refused `fetch`, exit 1, nothing else | 0.0 s | **not rehearsable** (writing git). Read-only in the original: 357b45b is an ancestor of ca02d42; `git diff --stat 357b45b ca02d42` is 41 files, 4,027+/201- (more once L28 is in). On the Frame the block will also print git's own lines, which the card's "Expect" omits (see Differences 1) |
| A4 `--sdk DIR` (104) | stderr "refused: SDK directory not found: DIR", stdout `sdk helper exit 1` | 0.0 s | not rehearsable (no SDK, x86_64). Expected text read: scripts/build_camera_helper.sh:270, :351-352 (Differences 2) |
| A4 four builds (110-113) | `fake helper exit 0`, `bridge exit 0`, `watcher exit 0`, `shm reader exit 0` | 27.0 s in one paste (load 0.42 to 0.62); separately 6.6, 10.2, 8.4, 1.5 s | yes, but bridge and watcher print three lines each, not two (Differences 3); no per-build times are printed (Differences 4) |
| A4 sha256sum (119) | six lines | 0.0 s | yes. Rebuilding in place gave identical checksums for all four builds (ran), so the bridge check of `<BRIDGE_SOURCES_CHANGED>` is meaningful: same sources, path and compiler give the same binary. (The draft's tree gave other checksums: different absolute path, embedded by jsoncpp's `__FILE__`, `strings` of the bridge, ran) |
| A5 describe, describe, query-gpu (127-129) | helper describe (backend `fake` here, build_commit ca02d420…, build_dirty false, contract_digest 947f2ce1…083b, sdk_release null); watcher describe; `query-gpu exit 0` | 0.1 s | yes for the cloud; **the block sends `--query-gpu` to /dev/null, so the comparison the card then asks for cannot be made from it** (Must-fix M2). The output is deterministic here (two runs, same SHA-256, 2,931 B) |
| A6 seven modules (137) | seven lines; six `exit 0 … OK`; `tests.test_scope_record exit 1: Ran 99 tests … FAILED (errors=96)` | 251.5 s (load 0.88 to 1.74) | counts 16, 31, 17, 99, 25, 33, 133 as `<TEST_COUNTS>` says at 6589156. test_scope_record's 96 errors are the stand-in refusing `git init` (it builds temporary git repositories, tests/test_checkpoint_manifest.py:96-98); not a product result. The block runs on all cores (Differences 5) |
| A7 manifest (145-146) | write JSON (`status written`, commit ca02d420…, `dirty false`, `problems []`, seven groups, manifest_sha256), `write exit 0`; verify (`verified`, `differences []`, `exit_code 0`, same digest), `verify exit 0` | 0.4 s | yes, word for word. Rerun with the old name taken: only `write exit 1`, then verify `verified` and `verify exit 0` (as the card says) |
| A8 fetch (154) | stderr six "Verified cached fixture: darknet-….jpg" and a 24-line table; stdout `fetch exit 0` | 1.3 s | yes |
| A9 validate (162-163) | `validate exit 0`, `"status": "validated",`, `"schema_version": 9,` | 107.9 s (load 1.72 to 1.16) | yes; 13 parts each `ok: true` (checked by key), `camera_opened false`, helper backend fake |
| B1 probe (the guide's Phase B block, docs/guides/camera-probe.md "Phase B", unchanged) | notice, "Type yes to continue: yes", "Saved …/artifacts/camera-probe/phase-b-XXXXXX"; exit-code.txt 0 | 2.0 s | notice byte-identical to the card's quotation (diff, ran). probe.ndjson: hello 1, controls 2, frame_set 10, final 1; final ok / 0 / cleanup_ok / passes 10 / frame_sets 10 / format_changed false / reader activated and deactivated / pixels_read, images_saved, controls_written, led_written false; hello core_limit_zero and not_dumpable true. Format, controls digest and calibration values are the fake's (Frame values: not known until run) |
| B2 check (223-229) | notice, "Bounds: 50 frames, 10 seconds, 5 frames a second, cameras 0.", "Type yes to continue: yes", the report (3,457 lines), `check exit 0` | 10.5 s | notice and bounds line identical to the card (diff, ran). Report: recognized, no reason, exit 0, 50/50, max_frames, helper exit 0, cleanup_ok, core_limit_zero, not_dumpable true, images_saved, pixels_in_report, display_started, overlay_requested false, schema 5, prime_ms 0.919, contract digest checkout = helper. **`build_commit` and `build_dirty` are not top-level fields**: they are `capture.stream.ready.build.build_commit` / `.build_dirty` (Differences 6). Name taken: only `check exit 1` at once (ran) |
| C prep 1 tree (272) | ca02d420…, `clean` | 0.0 s | yes |
| C prep 2 summary digest (278) | `positions_summary.py: OK`, `check exit 0` | 0.0 s | yes |
| C prep 3 names (284) | `names free` | 0.0 s | yes |
| C prep 4 environment (290) | `DISPLAY= XDG_RUNTIME_DIR=… QT_QPA_PLATFORM=unset`, `700 root` | 0.0 s | yes in form (Frame: a display, the user's runtime directory, the user name) |
| C window (304-309) + release (319) at 15 s | `window exit 0`, report printed (9,737 lines) | 60.0 s (15 s before release; Start clicked 1.25 s after the release; run 30 s; watch 10 s; Close 3 s) | screens as the card's "What to expect" (Expected output file). The "Please read" page lines are exactly the six the card's second-word dialog lists, and the notice is the B2 notice without "Type yes to continue." (ran) |
| C summary (339) | 280 lines, `summary exit 0` | 0.0 s | yes; `view.region: 0.0,0.33,1.0,0.97`, `guide.ended_by: helper`, `guide.watch: held`, `passthrough_after: unchanged`, `steps_not_reached: none`, six intervals (20, 20, 20, 20, 21, 48 frames; one frame before the first mark), the last line "…the same as the report's own: true". Crop and resized size are the fake's (0,11,62,31 and 62,20); for 2464 x 2464 frames the product's `Region.pixels` and `processing_size` give 0,813,2464,2390 and 960,614 (and 172,813,2292,2390 and 960,714 for the drafted region), as the card says (ran) |
| C removal (346) | nothing, exit 0 | 0.0 s | yes |
| D prep 2 digest (417) | `canary_check_summary.py: OK`, `check exit 0` | 0.0 s | yes |
| D prep 3 names (423) | `names free` | 0.0 s | yes |
| D window (436-441) + release (449) at 15 s | `window exit 0`, report printed (9,021 lines; 8,984 through full height) | 59.9 s | screens as the card says: reader ready 0.46 s after Start, out_of_view mark 0.49 s, "Now hold…" (in_view mark) at 14.54 s, "That is all…" at 24.54 s, run end about 30.3 s, watch 10 s, result page "The run finished on its bound." / "150 frames were looked at." / "horse seen in 0 of 15 seconds while it was held in view." / "in_view: horse in 0 of 79 frames." / "Detection time, 95th percentile: 42 ms." |
| D summary (469) | 92 lines, `summary exit 0` | 0.0 s | yes (cases below) |
| D removal (476) | nothing, exit 0 | 0.0 s | yes |

## Part C cases (the rule applied as the card writes it)

| Case | How made | Summary result (ran) | Rule |
| --- | --- | --- | --- |
| Complete, meets the rule | real run, doctored: centre 17, up 13, down 16 | exit 0; recognized; ended_by helper; steps none; unchanged; centre "20, with the target: 17", up "20 … 13", down "21 … 16"; agreement true | full height ("Region by the rule: full height (complete; centre 17 of 20, up 13 of 20, down 16 of 21)") |
| Complete, exactly at the bounds | doctored 15 / 12 / 12 | exit 0, agreement true | full height |
| Complete, does not meet (the real fake run) | as written | exit 0; centre 8, up 11, down 8 | drafted ("Region by the rule: drafted (centre 8 of 20)") |
| Complete, up short by one | doctored 18 / 11 / 18 | exit 0 | drafted |
| Complete but the watch answer "Something changed" | real run | exit 0, `passthrough_after: changed` | not complete, drafted; and the passthrough rule stops the camera track |
| Incomplete: Stop at 8 s | real run | `status: stopped`, `reason: stop_requested`, exit_code 1, helper_end stop_signal, ended_by stop_button, watch held (the 10 s watch runs after Stop), steps not reached right,up,down,out_of_view; **summary exit 0**; window exit 1; result page "The run was stopped." | not complete, drafted |
| Incomplete: Ctrl-C at 8 s | real run, SIGINT to the run's process group | `status: cancelled`, `reason: signal`, exit 130, ended_by signal, `guide.watch: run_not_started`, `passthrough_after: null`; summary exit 0; **window exit 130**; no watch, window gone at once | not complete, drafted |
| Not started: Cancel | real | error / confirmation_declined, ended_by cancel_button, summary exit 3 ("no interval placed…", agreement false); window exit 1; result "Not started. Nothing was launched."; no helper process started; release file not made (window ended before the release time) | no camera opened; second attempt allowed |
| Second attempt `-02` after the Cancel | sed `-01.` to `-02.` in window, release, summary, removal | page line "…full-height-positions-02.json"; window exit 0; summary exit 0 | as the card says |
| Not started: Ctrl-C with the first page unanswered | real | error / confirmation_declined, ended_by signal, summary exit 3, window exit 1 | as the card says |
| Not started: hold ran out | real, the 600 s bound shortened to 8 s by the harness only | error / start_hold_not_released, ended_by start_hold_timeout, timed_out true, summary exit 3; result "Not started: the Frame manager did not say go in time. Nothing was launched. Tell the Frame manager." | as the card says |
| Not started: "Something else" | real | error / starting_state_not_stable, ended_by not_started, summary exit 3 | as the card says |
| Refusal before the window (report name taken) | real | 215 lines at once, `"status": "error"`, `"reason": "report_path_refused"`, `"error": "--report needs a new .json path in an existing directory"`, `window exit 1`, no window | "about 200 lines": yes |

## Part D cases

| Case | How made | The summary's last lines (ran) | Exit |
| --- | --- | --- | --- |
| Shown at the cue (horses only from the mark on) | real run, doctored: horses in 60 frames from the 6th frame after the mark | before 71 / 0, from the mark 79 / 60, first horse frame 6 from the mark, 1,116.9 ms after it; "no horse before the mark: yes", "at least five horse frames from the mark on: yes", "the mark present and every count the same as the report's own: true" | 0 |
| Shown early (a horse before the mark) | doctored: the last 8 frames before the mark and 60 after | before 71 / 8 ("first frame before the mark with a horse: frame 64 of the run"), "no horse before the mark: no", "at least five…: yes", agreement true | 0 |
| Never shown | the real fake run, as written | 71 / 0, 79 / 0, "first frame from the mark on with a horse: none", "yes", "no", true | 0 |
| Four horse frames / exactly five | doctored | "at least five…: no" / "yes" | 0 |
| Window ended before the camera was opened: Cancel | real | "the window ended before Start: no frame was read and there is no mark"; error / confirmation_declined, ended_by cancel_button; window exit 1 (159 lines printed) | 3 |
| Window ended before the camera: Ctrl-C on the "Please read" page (the "Yes, I pressed something" path), as the `-02` attempt | real | same line; ended_by signal | 3 |
| Stop before the second cue | real, Stop 5 s after the run screen | "in_view mark: absent", 24 frames all before, "the mark present and every count…: false"; status stopped | 3 |
| Full-height region | real, `<REGION_D>` 0.00,0.33,1.00,0.97 | report's `view.region: 0.0,0.33,1.0,0.97` accepted (the script compares numbers); exit 0 | 0 |
| Region given wrong (drafted on a full-height report) / schema 4 | real report | "not the run the card names: view.region is 0.0,0.33,1.0,0.97" / "…: schema_version is 5" | 2 |

The card's exit-code reading for Part D (0, 3 for no mark or disagreement, 2 for another run) matched every case.

## Must-fix

M1. **Part D set-up item 6, the dry run, does not match the page.** The card says "Enter: … black. Press next:
black. Next: black. Next: horses." The page (canary/page/canary-monitor.html: `FIRST_PICTURE_SLIDE = 3`, "The show
has ten screens. The first two are plain black.") and its owner-note.md (step 6: "press next once (still black),
again (horses), again (horses)") show the horses on the **second** press. Read. Followed literally, the owner sees
horses one press early and may answer "Not possible" or think the page faulty. Fix: "Press next: black. Next:
horses. Next: horses." (item 4's "Enter, then 'next' three times" for a picture screen is right; so are the 15-minute
press and the three presses at the cue, which land on screen 4.)

M2. **A5 throws away the `--query-gpu` output it then asks the Frame manager to compare** (`> /dev/null`). Ran: the
block prints only `query-gpu exit 0`. On 2026-12-06 the Frame manager compared size and SHA-256 (6,297 B,
bf0afb95…7183; fm-all 20261206T180537Z). Fix, for example:
`artifacts/camera-helper/sightcircuit-camera-helper --query-gpu > "$HOME/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json"; echo "query-gpu exit $?"; wc -c < "$HOME/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json"; sha256sum "$HOME/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json"`
(then: expect 6,297 and bf0afb95…7183 if the helper's sources did not change; `git diff --stat 357b45b ca02d42 --
tools/` is empty, read, but L28 is not in that range).

## Should-fix

S1. A3's "Expect `<COMMIT>` and then `at the named commit, clean`" omits what git prints before them: `git fetch` on
stderr ("From https://github.com/moral-kombat/SightCircuit", " * branch main -> FETCH_HEAD", a "357b45b..xxxxxxx
main -> origin/main" line) and `git merge --ff-only` ("Updating 357b45b..<short>", "Fast-forward", a diffstat of
some 40 files, "N files changed, …", possibly "create mode" lines). Not run here (writing git); the counts are from
`git diff --stat 357b45b ca02d42` in the original (read-only). The stop rule (the last line) still works; add "after
git's own fetch and fast-forward lines".

S2. A4 bridge and watcher builds print three lines each, not "the same two lines": bridge adds "Validation check
(no VR, nothing shown): artifacts/overlay-bridge/sightcircuit-overlay-bridge --validate-stdin < /dev/null", watcher
"Offline check: artifacts/presence-watcher/sightcircuit-presence-watcher --describe (no SteamVR call)" (ran). The
SDK build prints "SDK verified: source_revision <rev>, agreement_version <date>; headers match the vendored copies."
(a comma, not as the card writes it) and "Built …/sightcircuit-camera-helper (ignored artifacts/). Report:
…/build-report.json." then the reminder line (read, scripts/build_camera_helper.sh:270, :351-352).

S3. A4 asks for each build's start and end time but the four builds are one paste with no time printed. Add
`date +%T;` before each build line (or one line per paste).

S4. A6 says "two cores" but the block runs on all cores; on 2026-12-03 the Frame manager ran them as `nice -n 10
taskset -c 0,1 …` (fm-all 20261204T041115Z). Either put `nice -n 10 taskset -c 0,1` in the block or drop "two
cores". Also the block writes `~/acceptance-sitting/offline-tests.<module>.txt` and would overwrite files of the same
name from an earlier sitting if any exist (not known on the Frame); a `<COMMIT_SHORT>` in the name avoids it.

S5. B2's "Expected end" names `build_commit` and `build_dirty` as if top-level; in the report they are
`capture.stream.ready.build.build_commit` and `.build_dirty` (ran; `grep -m1 '"build_commit"'` finds them).

S6. Part C "If it started but did not run to its end" reads as if Stop gives "The run did not work" and "Tell the
Frame manager". Ran: after Stop the result page says "The run was stopped." and the window exits 1 after the watch;
after Ctrl-C the window is gone at once and the run terminal prints `window exit 130`; "The run did not work: …" is
only for an error status (read, sightcircuit/camera/guide.py:504-531). Also state there that after Stop or Ctrl-C the
summary still exits 0 (ran), so "summary exit 0" does not mean the run was complete: the rule's other conditions
decide.

S7. Part C "Afterwards" second dialog puts Question 2 ("Why did you press Stop?") conditional on Question 1 in the
same dialog; a dialog shows all its questions at once (the Frame manager's facts, fm-all 20261206T202056Z). Make it a
follow-up dialog, as Part D's "a third if needed" does.

S8. Part D wearer's words quote the plan sentence without its last words: the window shows "…for about 10 seconds.
Keep the headset on." (ran; guide.py:222). Harmless, but the card says the quotations are what the window shows.

S9. "If the command prints at once and opens no window (about 200 lines)": the positions refusal printed 215 lines;
a canary window that ends before Start prints 159 lines (ran). Fine as "about"; a refusal in Part D will be shorter.

## Notes (no change needed)

- Every notice the card quotes (B1, B2, and the "Please read" page of C and D) is byte-identical to what the programs
  print here (ran, diff). Every expected field the card lists for A7, A9, B1 (field names), the C and D summaries was
  present with the expected value or with the fake backend's value where the card says the Frame's.
- The rule in Part C uses absolute counts N; F varied 20 to 21 here (and may differ on the Frame). The example line
  "down 16 of 20" should read "of F" as printed.
- The canary summary compares regions as numbers: `0.00,0.33,1.00,0.97` on the command line accepts the report's
  `0.0,0.33,1.0,0.97` (ran).
- The page's current SHA-256 is 3ef54b4f3ae1dea3e17d298664189c98da8dd9222d6f18a39a07466d6df3ffa8 (ran; still a
  placeholder `<PAGE_SHA256>` in the card, and the page may still change). owner-note.md exists now (it did not when
  the draft's author read the folder); it agrees with the page and with the card except for M1.
- final.md section 2 names two window words that are wrong for this run (guide.py:220 and :230); the card's wearer
  words cover both, and also the run texts (read, card lines 399-409).
- Timing-sensitive parts (window phases) ran at load 0.1 to 0.9; the reader was ready 0.33 to 0.46 s after Start.
  On the Frame the reader's readiness and the inference times are **not known** until the runs.

## Not run here, and why

A3 (writing git), the SDK build and the SDK helper (no SDK, x86_64), test_scope_record as a real test (it builds git
repositories), anything with SteamVR, the journal, the camera service, the socket and lease, heat, battery and
`record.sh`, the real camera (all camera blocks ran on the fake helper's 62 x 32 synthetic frames; its detections are
artefacts of that scene), the monitor page with a presenter, and the dialogs (the Frame manager's own tool).

## Files

- S/prep/rehearse/logs/ (every
  block's filled text, stdout, stderr; index.txt with exit, seconds and load; window screen logs *.jsonl; the B1 and
  B2 typescripts)
- S/prep/rehearse/doctored/
  (all real and doctored reports used for the cases)
- S/prep/rehearse/{run.sh,
  run_window.sh, fill.sh, ptydrive.py, drive.py, doctor2.py, env.sh, shim/git}
- S/prep/expected-output.md
