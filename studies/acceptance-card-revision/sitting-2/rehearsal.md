# Sitting 2's card: cloud rehearsal of 2026-12-12 (for the coordinator; not part of the card)

Cloud only, 2026-12-12 (17:40 to 18:03 UTC), x86_64 container. Nothing touched the headset, and nothing here approves a
run. This is a rehearsal on a fake OpenVR runtime with a fake-backend camera helper, not a measurement on the Frame.
`tests/test_frame_claude_install.py`, `unittest discover` and `run_tests_no_skips.py` were not run. One run at a time.

## What ran, and on what

- **The card.** `acceptance-sitting-2-card.md` in this folder, as it stood on 2026-12-12 (the corrections of
  2026-12-13 and their re-rehearsal are at the end). Every bash block of it was split out verbatim (47
  blocks, by the card line of its opening fence; `blocks-ran.json` in this folder) and run with `bash` in the
  checkout, in the card's order. After the rehearsal only prose changed in the card: the split of the final card gives
  the same 47 block texts at the same lines.
- **Checkout.** The rehearsal worktree of 2026-12-08, main at `6268a6ffb3cce92b1a2c9d0d0558333ddee19b83`. Since
  `779f0e7`, main has changed documents only: `git diff --name-only 779f0e7 6268a6f` lists `README.md` and eight files
  under `docs/`, and `git diff --stat 779f0e7 6268a6f -- sightcircuit scripts tools tests patches` is empty. The same
  holds up to main `f2e6cfa` of 2026-12-12. The tree stayed clean before and after (`artifacts/`, `.venv-replay` and
  `.cache` are ignored).
- **Environment and stand-ins**, as on 2026-12-08: `.venv-replay` from `scripts/setup_window.sh`; the bridge, the
  presence watcher and the fake helper built there; a stand-in script in the SDK helper's place that runs the
  fake-backend helper (adding `--fake-scenario export_nv12 --pixel-path cpu_linear` for `--export-frames`); the fake
  OpenVR runtime of `tests/fake_vrclient.py` through `VR_PATHREG_OVERRIDE`; the presence watcher's standby scripted with
  `FAKE_VR_EVENTS` (event 106) at 26 s for L-D4 and at 90 s for L-D5; `HOME` a scratch home holding
  `~/acceptance-sitting/extract_sitting.py` (`302e7936…a6c8`) and, for the probe's block, a link `~/sightcircuit` to the
  checkout; `XDG_RUNTIME_DIR` a scratch folder (mode 700); `DISPLAY` and `QT_QPA_PLATFORM` unset in the blocks.
- **The manifest.** The container had been replaced again and reported another kernel release, so the manifest of
  2026-12-11 read `differs` (`platform.kernel_release` only). A new rehearsal manifest was written
  (`checkpoint_manifest.py --write … --camera-hud`, SHA-256 `d2e9d256…f13d`); the earlier ones are kept beside it.
- **The folder.** The earlier rehearsals' folder was moved aside (kept) and a new, empty
  `artifacts/camera-hud/acceptance/` made. To stand for sitting 1, the **issued** card's L-D3 blocks and Stop run blocks
  were run first under the new manifest: L-D3 `completed`/`schedule` with 403 of 405 updates presented (`complete`
  false, exit code 1: the cloud machine's timing; the list's line is at least 375), the Stop run `cancelled`/
  `stop_button`, `after_pause_1`, last count 152. The folder then held exactly the six names the card's Part 0 step 6
  expects.
- **Window blocks** ran with only the interpreter word changed: the driver of 2026-12-08 runs the product's own
  `camera_hud` main with its window offscreen and presses the window's buttons as a wearer would ("Colour, stable";
  each notice page scrolled to its end, then Next; Start once it comes on; the first label of every question; the place
  answer "On the bottle"; "Headset back on"; "Passthrough unchanged"; Close). The release block ran from a second
  process 15 s after the window block.
- **The two camera checks' blocks** ran on a pseudo-terminal, with `yes` typed once the prompt "Type yes to
  continue:" had been printed: the helper asks for the typed answer on a terminal and refuses without one.
- **Stand-in processes** for Part 0 step 9's new blocks: a small program that only sleeps, started under the command
  line `XRService --stand-in` (its process name is not `XRService`, as on the Frame); a script named `steam` whose
  child is a copy of that program named `steamwebhelper`, which starts a child copy of itself; one more
  `steamwebhelper` that is no child of steam; and copies named `gamescope-wl`, `Xwayland :0 -rootless -terminate` and
  `Xwayland :1`.

## Block by block

Lines are those of `acceptance-sitting-2-card.md` as corrected on 2026-12-13 (the same block texts stood 6 to 31 lines higher in the card of 2026-12-12). "Identical" means the block's text is the same as a block of the
issued card that ran on 2026-12-08 (compared with that rehearsal's block list): 31 of the 47 are; all 47 ran again
here.

| Card block (line) | Result here | Matches the card? |
| --- | --- | --- |
| Part 0 step 2, the tree (84; identical) | `6268a6ff…` (the Frame: `779f0e7…`) | yes in form |
| step 3, the manifest and binaries (90; identical) | `verified`, `differences []`, `exit_code 0`; four digests (the cloud's) | yes in form |
| step 4, `--validate` (98; identical) | exit 0 in 111.3 s, `validated`, schema 9, 13 parts ok, `camera_opened`, `images_saved`, `pixels_in_report` false | yes. On the Frame it is not run again in boot `ca8b1f76` |
| step 5, the seed picture (111; identical) | `c8f0a677…dcb4` | yes |
| step 6, the folder (117; identical block, new expectation) | the six names `l-d3.go`, `l-d3.json`, `scope-L-D3.json`, `scope-stop-run.json`, `stop-run.go`, `stop-run.json` | yes |
| step 7, the script's digest (123; identical) | `extract_sitting.py: OK`, `check exit 0` | yes |
| step 8, the environment (129; identical) | `DISPLAY= XDG_RUNTIME_DIR=<scratch>`, `700 root` | yes in form |
| step 9, the process reading, first block (135; identical) | nothing printed, exit 1 | as the card says for the cloud |
| step 9, XRService by command line (141; new) | nothing running: `XRService: not found`. With the stand-in: `XRService <pid> <start time>` | yes |
| step 9, the main steamwebhelper (147; new) | nothing running: `main steamwebhelper: not found`. With the stand-ins: one line, the direct child of `steam`, with steam's pid; neither the child's child nor the orphan was printed | yes |
| step 9, the session (153; new) | nothing running: nothing printed. With the stand-ins: three lines, `gamescope-wl`, `Xwayland … :0 -rootless -terminate`, `Xwayland … :1` | yes. After the stand-ins were killed the container kept them as `<defunct>` entries, which `ps -C` still lists; an ended process shows that word |
| step 9 (1), the fixed search (164; new) | letters in place: "Failed to parse timestamp" (exit 1); with a time: "No journal files were found." (exit 1) | the journal itself is not rehearsable. Its pattern, tried on sample lines written from the Frame manager's quotations of 2026-12-12, matched the five tracking-service lines and none of the overlay bridge's connect and disconnect lines |
| step 9 (3), the passthrough lines (173; identical) | as above | as on 2026-12-08 |
| step 10, the input listing (186; identical) | `input devices exit 1`, `bluetoothctl not found`; with a stand-in `bluetoothctl`: the two names only, `paired exit 0` | yes |
| step 10, the connected reading (197; new) | `bluetoothctl not found`; with the stand-in: the two names only, `connected exit 0` | yes in form. The Frame's `bluetoothctl` must accept `devices Connected`; the card gives the fallback |
| step 11, the busiest processes (205; new) | five lines "share % name" after a 3 s sample (the container's own processes) | yes in form |
| step 11, the fan controller's warnings (209; new) | `0` and `0` (no journal; "No journal files were found." on standard error) | yes in form. Its pattern matched the sample line "C3 temperature 96.20 greater than max 95.00" |
| "The order of a step", the click lines (321; new) | letters: "Failed to parse timestamp"; with a time: no journal | not rehearsable. Its pattern matched the sample click lines and the bridge's marker lines, and not the "Checking input type" line |
| The camera checks: tree and helper (359; new) | the commit and the stand-in's digest | yes in form |
| The probe's block (385; the guide's block at `779f0e7`, byte for byte) | on a terminal, `yes` typed: the notice exactly as the card quotes it, `Saved …/artifacts/camera-probe/phase-b-KK9QMg`, 2.1 s; `exit-code.txt` 0; 1 hello, 2 controls, 10 frame sets, final `ok`, `passes` 10, reader activated and deactivated, the four "false" claims false. With no terminal: refused, exit code 5, no pass (its own run directory `phase-b-FENovc`) | yes. The format, digests and calibration are the fake's |
| The 10-second check's block (439; the preparation card's block with the new report name) | on a terminal: the notice and the bounds line exactly as the card quotes them; after `yes`, 10.5 s, the report printed, `check exit 0`; `sitting-2-check-01.json` written: `recognized`, 50 of 50, `max_frames`, helper exit 0, schema 5, `prime_ms` 0.934, contract digest `947f2ce1…083b` on both sides, `cpu_linear`/`fake`. Typed again: only `check exit 1`. The reader check: nothing, `pgrep exit 1` | yes |
| Step 1, L-D3 again: staging, window, release, extraction (477, 489, 500, 512; the issued blocks with the `-2` names) | `written`, `L-D3`, `max_seconds` 120, `approval` `acceptance-sitting-L-D3-2`; the window exit 0 in 143.5 s; `completed`/`schedule`, `complete` true, 405 requested and presented, 3 stops within bound, `frame_expired.count` 3, the four answers `yes`, watch `held`/`unchanged`, `cleanup.ok` true; the result page "The run ended on its bound. The display was taken down." Sitting 1's three L-D3 files untouched | yes |
| Step 2, L-D2: staging, window, release, extraction (554, 566, 580, 610; identical) | `written`, `L-D2`, 180; the window exit 0 in 183.5 s; `completed`/`schedule`, 650 presented, 0 refused, 0 unacknowledged; the camera report `recognized`, 150 of 150, `max_frames`; canary 0 of 71 panel-only and 0 of 79 from the cue (no horse in synthetic frames); "Picture only: 0 of 71 camera frames had a horse. Real copy shown: 0 of 79. Outside the picture's time: 0."; reader check empty | yes |
| Step 3, B4: staging, window, release, solver, solver again, extraction (630, 642, 656, 668, 682; identical) | the window exit 0 in 161.7 s; `completed`, 480 presented, 4 stops within bound; the camera report `recognized`, presence watch armed; `solver exit 1`, refused (`target_right_too_few_frames`, `target_down_too_few_frames`); then `exists, the solver did not run: …b4-solve.json`; the extraction's lines true | yes. Which targets lack frames varies on fake frames, as the card says |
| The hand-over on the refused solve (696, 707, 723; identical) | `hand-over NOT set: stage nothing, ask the coordinator`; printf `region_numbers=0 alignment_numbers=0`; the guarded L-D4 staging printed nothing, exit 1 | yes |
| printf in a shell without the hand-over (707) | `SOLVE= region_numbers=0 alignment_numbers=0` | yes |
| The hand-over on the doctored solve (not device data) (696, 707, 723) | `REGION equals given.region = true; given.rotation is 90 = true`, `hand-over set`; printf 4 and 5; L-D4 staging `written`, `max_seconds` 40, `presence_watch` true, `rotation` 90 | yes |
| Step 4, L-D4: the record against the solve (737; identical) | seven lines true and one false, `inputs.recognition is among the files given = false` (the doctored copy); SV7 true | yes, as the card explains |
| L-D4: window, release, extraction (745, 761, 773; identical) | the window exit 0 in 80.8 s; `presence_ended`/`standby`, armed, `ended_run` true, `bridge_hide_after_signal_ms` 0.761, `tile_already_down` false; the three answers `yes`, the place `on`; watch `held`/`unchanged`, `started_after` `headset_back_on`; inference and processing p95 35.8 and 38.5 ms; `cleanup.ok` true | yes |
| Step 5, L-D5: staging, record check, window, release, extraction (799, 813, 819, 835, 845; identical) | staging `written`, 100, `presence_watch` true; the record check as at L-D4; the window exit 0 in 145.0 s; `presence_ended`/`standby`; five place answers `on`; four answers `yes`; `target.found` false (fake frames), window 60.0 s; `frames.written_past_deadline` 0, `frame_expired.count` 0; `end.tile_already_down` true with `bridge_hide_after_signal_ms` null (the list reads either); capture to display p95 123.3 ms; input age max 102.6 ms; `cleanup.ok` true | yes |
| After the sitting, the closing line (931; the issued line with `l-d3-2.json` and `scope-L-D3-2.json` added) | "all 12 files given were read = true"; "SV7 one commit and one manifest digest in all 12 reports and records that name them = true" (the cloud's commit and manifest digest) | yes: the SV7 line reads across both sittings |

## What the rehearsal changed in the card

- The session block first cut its lines at 72 characters and printed no name; it now prints the process name before
  the arguments and cuts at 110 (`ps -o pid=,lstart=,comm=,args= …`). The run that counts is the one with the final
  text.
- The fan controller's count got a block of its own, with a line for ten minutes (Part 0) and one for two (a Dialog
  A).
- Nothing else: every other block ran as first written.

## Not rehearsable in the cloud (check by reading)

- Every dialog: its size, its parts, its labels, Clicks only, asking again.
- The journal: the standby test, the fixed search, the passthrough lines, the click lines and their markers, the fan
  controller's warnings. Their patterns were tried only on sample lines (above).
- The process reading on real processes: `XRService` by its command line, `steam` and its `steamwebhelper` child,
  `gamescope-wl` and `Xwayland :0`. The Frame manager confirms the XRService command on reading the card; for the
  others the card says what to do if a block does not find what its own command found on 2026-12-12.
- `bluetoothctl devices Connected` on the Frame's version of bluetoothctl.
- The SDK helper: the two camera checks ran here with the fake-backend helper. Their blocks ran as written on the
  Frame on 2026-12-07 (E115), the 10-second check under the report name `prep-check-01.json`; on this card only that
  name differs (`sitting-2-check-01.json`), and the tree check before the probe now also tests that the tree is
  clean.
- The monitor page on the owner's device, and Part 0 step 10's reading of the Steam Input layout and of hand
  tracking and gaze settings.
- A tracking-service exit during a run (the card's precaution from row L31): the Ctrl-C it asks for is the one
  rehearsed on 2026-12-08 at L-D4 (a later attempt under a new record, one Ctrl-C about 12 s after the release: exit
  130, `cancelled`/`signal`, the record spent, `cleanup.ok` true).

## Re-rehearsal of 2026-12-13 (the corrections from the review and from row L31's study)

Cloud only, 2026-12-13, the same checkout (main `6268a6f`) and the same folder of 2026-12-12; nothing touched the
headset. The corrections changed prose and added three blocks; the 47 earlier blocks are unchanged in text (they now
stand 6 to 31 lines lower, as the table above gives them). `blocks-ran.json` lists all 50 at their new lines. Only
the three new blocks were run:

| Card block (line) | Result here | Matches the card? |
| --- | --- | --- |
| "How the wearer reaches you", the standby block (64; new) | letters in place: "Failed to parse timestamp" (exit 1); with a time: "No journal files were found." (exit 1) | the journal itself is not rehearsable. Its pattern, tried on eight sample lines: it took XRService's `onEnterStandby` and `onLeaveStandby`, vrserver's `0 - entering standby` and the `HMD off` and `HMD on` lines, and not `2 - entering standby`, `10 - entering standby` or a bridge connect line |
| Step 4, L-D4, the removal cue (781; new) | on this rehearsal's `l-d4.json`: `status presence_ended standby ; remove cue shown = True ; remove cue not reached = False`, exit 0 | yes. On a copy of that report rewritten in the cloud so that the run ends after the third cue (**not device data**): `remove cue shown = False ; remove cue not reached = True`. On `l-d3-2.json` (no cues): both False |
| Step 5, L-D5, the removal cue (853; new) | on this rehearsal's `l-d5.json`: `status presence_ended standby ; remove cue shown = True ; remove cue not reached = False`, exit 0 | yes |

Not rehearsable here, as before: the dialogs (the new ones included: the sitting's close, the connected device, the
panel question after a tracking-service exit, the Facing, monitor and Arcturus dialogs), the journal, a real
tracking-service exit, and the window's place after a standby.

Second round of 2026-12-13 (the re-check of 871fbd3): prose only; the 50 blocks are unchanged in text and line, so
nothing was run again.
