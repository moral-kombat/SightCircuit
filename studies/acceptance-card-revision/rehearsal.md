# The acceptance sitting's card: cloud rehearsal of 2026-12-08 (for the coordinator; not part of the card)

Cloud only, 2026-12-08, x86_64 container. Nothing touched the headset, and nothing here approves a run. This is a
rehearsal on a fake OpenVR runtime, not a measurement on the Frame. tests/test_frame_claude_install.py,
`unittest discover` and run_tests_no_skips.py were not run. One run at a time.

## What ran, and on what

- **Checkout:** a git worktree of main at `6268a6ffb3cce92b1a2c9d0d0558333ddee19b83`. Since `779f0e7`, main has
  changed documents only: `git diff --stat 779f0e7 6268a6f -- sightcircuit scripts tools tests` is empty. The tree
  stayed clean before and after: `artifacts/`, `.venv-replay` and `.cache` are ignored.
- **Environment:** `scripts/setup_window.sh` with Python 3.12 made `.venv-replay`. The bridge, shared-memory reader,
  capture supervisor, GPU check and presence watcher were built with their scripts, and the fake helper with
  `scripts/build_camera_helper.sh --fake`.
- **Stand-ins:**
  - The SDK helper's place held a stand-in script. It runs the fake-backend helper, and adds
    `--fake-scenario export_nv12 --pixel-path cpu_linear` for `--export-frames`, as the earlier rehearsals did.
  - The manifest was written with `checkpoint_manifest.py --write ... --camera-hud`, SHA-256 `8c2f616a…22af`.
  - The fake OpenVR runtime is `tests/fake_vrclient.py`'s, reached through `VR_PATHREG_OVERRIDE`.
  - The presence watcher's standby was scripted with `FAKE_VR_EVENTS` (event 106): at 26 s for L-D4 and at 90 s
    for L-D5, from the watcher's start.
- **Home and runtime folder:** `HOME` was a scratch home, so `~/acceptance-sitting/` holds the shipped
  `extract_sitting.py` (`302e79366fcfe1aaae3b644fd38b0a2ac9042e97e1403df2284eb66c2b6da6c8`, the Stop run's patched
  script, rebuilt here from the card branch's `extract_sitting.py` and `studies/stop-run/extract_sitting.final.diff`).
  `XDG_RUNTIME_DIR` was a scratch folder (mode 700). `DISPLAY` and `QT_QPA_PLATFORM` were unset in the blocks.
- **Blocks:** every bash block of the card was split out verbatim, by the card line of its opening fence, and run
  with `bash` in the checkout. Blocks that share shell variables (the hand-over, printf, staging, record check and
  window) were sent together as one command, as the card's paragraph on shells without variables says.
- **Window blocks:** these ran with only the interpreter word changed. The driver runs the product's own
  `camera_hud` main with its window offscreen and presses the window's buttons as a wearer would: "Colour, stable";
  each notice page scrolled to its end, then Next; Start once it comes on; the first label of every question; the
  place answer "On the bottle"; "Headset back on"; "Passthrough unchanged"; Close. The release block ran from a
  second process 15 s after the window block.
- **Logs:** each screen change and each notice text was logged, and the notice pages file was regenerated from
  those logs. The expected-output file was regenerated from the blocks' outputs. Both are in this folder, and both
  say they are not device data.
- **Unchanged after the card's last edit:** every block text in the card is the same as the text that ran (checked by
  comparing the split blocks).

- **Still valid at main ad66112** (2026-12-08): `git diff --name-only 779f0e7 ad66112` lists documents only (README,
  docs/), so the card's code references and this rehearsal hold there.

## Block by block

| Card block | Result here | Matches the card? |
| --- | --- | --- |
| Part 0 step 2, the tree | `6268a6ff…` (the Frame: `779f0e7…`) | yes in form |
| step 3, the manifest and binaries | `verified`, `differences []`, `exit_code 0`; four digests (the cloud's) | yes in form |
| step 4, `--validate` | exit 0 in 107.8 s, `validated`, schema 9, 13 parts ok, `camera_opened`, `images_saved`, `pixels_in_report` false | yes (schema 9 as the card says) |
| step 5, the seed picture | `c8f0a677…dcb4` | yes |
| step 6, the folder | nothing printed | yes |
| step 7, the script's digest | `extract_sitting.py: OK`, `check exit 0` | yes |
| step 8, the environment | `DISPLAY= XDG_RUNTIME_DIR=<scratch>`, `700 root` | yes in form (the Frame: `:0`, `/run/user/1000`, `700 steamos`) |
| step 9, the process reading | nothing printed, exit 1 | as the card says for the cloud. **Frame: not known** |
| step 9 (3), the journal | "Failed to parse timestamp" with the letters still in place (exit 1), as the card describes | the journal itself was not rehearsable |
| step 10, the input listing (new) | `input devices exit 1`, `bluetoothctl not found` (a container has neither). After the review the paired list goes through `cut -d' ' -f3-`, so only names are printed; re-run: the same output, and with a stand-in `bluetoothctl` printing two `Device <address> <name>` lines it printed the two names only and `paired exit 0` | the card quotes this. The block was first written so that its last exit said nothing useful, and was changed before the run that counts |
| Step 1, L-D3: staging, window, release, extraction | `written`; the window exit 0 in 143.6 s; `completed`/`schedule`, 405 presented, 3 stops within bound, every stop line true, `api_visible_after_hide` false, `frame_expired.count` 3, the four answers `yes`, watch `held`/`unchanged`; the result page "The run ended on its bound. The display was taken down." | yes |
| Step 2, L-D2: first window, Ctrl-C on the first notice page | `cancelled`, `signal`, exit 130, `scope_record` null (unspent), the camera report `error`/`camera_half_not_started`, `helper_launched` false | yes (item 2's case). It came about because the first driver could not read the notice and stopped there; the window was ended by one SIGINT |
| L-D2: the retry, same record, `-2` names | the window exit 0 in 183.5 s; `completed`/`schedule`, 650 presented; the camera report `recognized`, 150 of 150 frames, `max_frames`, helper exit 0, presence watch armed; canary 0 of 71 panel-only, 0 of 79 from the cue (no horse in synthetic frames); the result page "Picture only: 0 of 71 camera frames had a horse. Real copy shown: 0 of 79. Outside the picture's time: 0." | yes; the card's result line and the four window words are the ones shown (below) |
| Step 3, B4: staging, window, solver, solver again, extraction | window exit 0 in 161.7 s; `completed`, 4 stops within bound; the camera report `recognized`; `solver exit 1`, refused (right, up, down too few frames); then `exists, the solver did not run: …b4-solve.json`; the extraction's lines "all 3 files given were read = true" etc. | yes. The refusals vary between rehearsals on fake frames; the card now says so |
| The hand-over on the refused solve | `hand-over NOT set: stage nothing, ask the coordinator`; printf `region_numbers=0 alignment_numbers=0`; the guarded L-D4 staging printed nothing, exit 1 | yes |
| printf in a shell without the hand-over | `SOLVE= region_numbers=0 alignment_numbers=0` | yes |
| The hand-over on the doctored solve (not device data) | `REGION equals given.region = true; given.rotation is 90 = true`, `hand-over set`; printf 4 and 5; L-D4 staging `written`, `max_seconds` 40, `presence_watch` true, `rotation` 90 | yes. The solve's region printed as `0.070000,0.330000,0.930000,0.970000`, which the card now quotes |
| Step 4, L-D4: the record against the solve | seven lines true and one false, `inputs.recognition is among the files given = false` (the doctored copy); SV7 true | yes, as the card explains |
| L-D4: window and extraction | window exit 0 in 81.1 s; `presence_ended`/`standby`, armed, `ended_run` true, `bridge_hide_after_signal_ms` 0.618, `tile_already_down` false; the three answers `yes`, the place `on`; watch `held`/`unchanged`, `started_after` `headset_back_on`; inference and processing p95 36.2 and 38.1 ms; `cleanup.ok` true | yes |
| L-D4: a later attempt under a new record, one Ctrl-C about 12 s after the release | exit 130, `cancelled`/`signal`, the record spent, `watch_skipped`, `ended_run` false, `cleanup.ok` true | yes (the Ctrl-C path the card prescribes for an early standby) |
| Step 5, L-D5: staging, the record against the solve, window, extraction | staging `written`; the record check as at L-D4; window exit 0 in 144.9 s; `presence_ended`/`standby`; five place answers `on`; four answers `yes`; `target.found` false (fake frames), window 60.0 s; `frames.written_past_deadline` 0, `frame_expired` 0 and 0; `bridge_hide_after_signal_ms` 0.906; capture to display p95 103.2 ms; input age max 81.6 ms; `cleanup.ok` true | yes |
| Step 6, the Stop run: staging, window, pgrep, extraction | `written`, `L-D3`, `max_seconds` 70, approval `acceptance-sitting-stop-run`; Stop pressed 33.4 s after the run page; window exit 1 in 86.8 s; `cancelled`/`stop_button`, exit 1, consumed; `stop_requested` true, `bridge_left_on_stop` false, `after_pause_1`, last count 152; cleanup and retirement as listed; watch `held`/`unchanged`; result page "The run was stopped with Stop. The display was taken down."; `pgrep exit 1` with nothing printed | yes |
| After the sitting, the SV7 line | "all 11 files given were read = true"; "SV7 one commit and one manifest digest in all 10 reports and records that name them = true" | yes |
| The reader check after a camera step (new, inline) | `pgrep -af -- '[-]-export-frames'` printed nothing, `pgrep exit 1` | yes |
| An L-D3 window opened once more under `scope-L-D3-2.json` | only to capture the notice text for the file, which the first driver did not log; ended by one SIGINT on the notice page: `cancelled`/`signal`, exit 130, `scope_record` null | the notice is byte-identical to the 357b45b file |

## The window's words at the pin (L-D2), as shown

- Cue 1: "Keep your hands down and look straight ahead at the picture. Do not show the real copy yet"
- Cue 2: "Now show the cameras the real copy of the picture, straight ahead of you, and keep it there"
- Then: "That is all. The run ends by itself", about 24 s after the run page, while Stop is still live. In E115
  the Stop came about 1.8 s after this text; the card's table now says that this text is not the end.
- Then: "The camera run has ended. The picture stays up until the run ends: keep your hands down and wait"
- The plan sentence, which ends the second notice page: "The screen says what to do: first hands down, looking at
  the picture; then show the cameras the real copy of the picture."
- The question: "Did you show the real copy when the screen asked?"
- The result line: "Real copy shown: N of M"

Of all the notice pages, only L-D2's second page changed from the 357b45b file (2013 to 2034 characters, the
neutral words).

## Not rehearsable in the cloud (check by reading)

- Every dialog: its size, its labels, Clicks only, and asking again.
- The standby-stage reading and its 25 s and 89 s thresholds.
- The journal.
- Part 0 step 10's reading of the Steam Input layout and of hand-tracking and gaze settings.
- The monitor page on the owner's device.
- The SDK helper.

The SDK helper's notice sentence ("this helper writes no file except one empty lock file") belongs to the helper's
own terminal notice and is not on the window's pages.
