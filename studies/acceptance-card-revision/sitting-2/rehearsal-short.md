# Sitting 2's short card: cloud rehearsal of 2026-12-20 (for the coordinator; not part of the card)

Cloud only, 2026-12-20, x86_64 container; nothing touched the headset, and nothing here approves a run. The same
rehearsal checkout as before (main `6268a6f`, the code of `779f0e7`), on the fake OpenVR runtime with the
fake-backend camera helper and the offscreen window driver of the earlier rehearsals. `tests/test_frame_claude_install.py`,
`unittest discover` and `run_tests_no_skips.py` were not run. The container reported another kernel release, so a new
rehearsal manifest was written (SHA-256 `f51bbb3e…219d`; the earlier ones kept beside it), and the folder of 2026-12-12
was moved aside (kept) for a new one holding sitting 1's six stand-in files.

## The blocks of `acceptance-sitting-2-card-short.md`

51 bash blocks (`blocks-short.json`, after the review's corrections of 2026-12-20). **48 are unchanged** in text from the issued card (`blocks-ran.json`), where they
ran on 2026-12-12 and 2026-12-13; their output is in `acceptance-sitting-2-expected-output.md`. **One block is gone**
(the probe's). **Three are changed or new** and ran here:

| Line | Block | Result |
| --- | --- | --- |
| 134 | Part 0 step 6, the check of 2026-12-07's report file (new, the review's finding 4) | with a stand-in `artifacts/camera/prep-check-01.json` (a copy of this rehearsal's `sitting-2-check-01.json`, **not device data**, removed after): one line, the stand-in's digest `8f7d2a49…3179` and the file's name, exit 0 (on the Frame the card expects `568c3455…0952`, E115). With the file missing: "No such file or directory", exit 1 |
| 226 | Part 0 step 11, the fan controller's warnings, with the pattern of answer 1 at the issue | as written: "No journal files were found." and `0` for each line (no journal in the cloud). The pattern on sample lines: it took the Frame's line "C3 temperature of 95.34 greater than max 95.00! …" and the older "C3 temperature 96.20 greater than max 95.00" (count 2), and not a line without "greater than max"; the issued pattern counted 1, missing the Frame's form |
| 415 | the 10-second check, the probe's values its report keeps (new) | with a stand-in `prep-check-01.json` (a copy of this rehearsal's `sitting-2-check-01.json`, **not device data**, removed after): two lines, `cameras 2`, the controls digest at start and end and the calibration digest, equal (the fake's values). With `prep-check-01.json` missing it stops with `FileNotFoundError`, exit 1: on the Frame that file is the check of 2026-12-07 (E115) |

## One click per run: a window released as soon as it was there

The L-D3 blocks of the card (staging, window, release, extraction, unchanged in text) ran in the order this card
gives them: the release line was typed as soon as the window's process ran (0.03 s after it was found), before the
driver had read the window's pages. The window took the release only once its last notice page was up, showed "The
Frame manager has said go. You can start in 5 s" counting down, and enabled Start 5 s after the last page appeared
(`window.start_hold.release_to_start_click_ms` 5094.4, the driver clicking Start as soon as it came on); the run went on as
before: exit 1 in 139.0 s (`complete` false on the cloud machine's timing, as on 2026-12-12: the list's line is at least
375), and the extraction read:

```text
  status = completed
  reason = schedule
  complete = false
  window.watch.state = held
  window.watch.answer = unchanged
  window.final_answers.right_way_up = yes
  window.final_answers.see_through = yes
  window.final_answers.counter_advances = yes
  window.final_answers.blank_in_each_pause = yes
  updates.acknowledged_presented = 403
  stops.reached = 3
  stops.within_bound = true
  cleanup.ok = true
```

## The 48 unchanged blocks (line in the short card, line in the issued card, first line)

| Short card | Issued card | First line |
| --- | --- | --- |
| 73 | 64 | `SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --sinc` |
| 93 | 84 | `test -z "$(git status --porcelain)" && git rev-parse HEAD` |
| 99 | 90 | `.venv-replay/bin/python scripts/checkpoint_manifest.py --verify artifa` |
| 107 | 98 | `.venv-replay/bin/python scripts/camera_hud.py --validate` |
| 122 | 111 | `sha256sum .cache/sightcircuit/evaluation/darknet-horses.jpg` |
| 128 | 117 | `mkdir -p artifacts/camera-hud/acceptance && ls -A artifacts/camera-hud` |
| 140 | 123 | `(cd ~/acceptance-sitting && echo "302e79366fcfe1aaae3b644fd38b0a2ac904` |
| 146 | 129 | `echo "DISPLAY=$DISPLAY XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR"; test -d "$XD` |
| 152 | 135 | `ps -o pid=,lstart=,comm= -C vrserver,vrcompositor,CameraControl` |
| 158 | 141 | `p="$(pgrep -f '^XRService ' \| head -1)"; if [ -n "$p" ]; then echo "XR` |
| 164 | 147 | `found=0; for w in $(pgrep -x steamwebhelper); do pp="$(ps -o ppid= -p ` |
| 170 | 153 | `ps -o pid=,lstart=,comm=,args= -C gamescope-wl,Xwayland \| cut -c1-110` |
| 181 | 164 | `SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --sinc` |
| 190 | 173 | `SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --sinc` |
| 203 | 186 | `grep -E '^N: Name=' /proc/bus/input/devices; echo "input devices exit ` |
| 214 | 197 | `if command -v bluetoothctl >/dev/null; then bluetoothctl devices Conne` |
| 222 | 205 | `top -b -n 2 -d 3 -o %CPU -w 160 \| awk '/^top - /{n++} n==2' \| awk 'NR>` |
| 333 | 321 | `SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --sinc` |
| 371 | 359 | `test -z "$(git status --porcelain)" && git rev-parse HEAD; sha256sum a` |
| 394 | 439 | `mkdir -p artifacts/camera` |
| 441 | 477 | `.venv-replay/bin/python scripts/checkpoint_manifest.py \` |
| 453 | 489 | `.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allo` |
| 464 | 500 | `touch artifacts/camera-hud/acceptance/l-d3-2.go` |
| 476 | 512 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |
| 518 | 554 | `.venv-replay/bin/python scripts/checkpoint_manifest.py \` |
| 530 | 566 | `REGION=0.07,0.33,0.93,0.97` |
| 544 | 580 | `touch artifacts/camera-hud/acceptance/l-d2.go` |
| 570 | 610 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |
| 590 | 630 | `.venv-replay/bin/python scripts/checkpoint_manifest.py \` |
| 602 | 642 | `REGION=0.07,0.33,0.93,0.97` |
| 616 | 656 | `touch artifacts/camera-hud/acceptance/b4.go` |
| 628 | 668 | `REGION=0.07,0.33,0.93,0.97` |
| 642 | 682 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |
| 656 | 696 | `SOLVE=artifacts/camera-hud/acceptance/b4-solve.json` |
| 667 | 707 | `printf 'SOLVE=%s region_numbers=%s alignment_numbers=%s check=%s\n' "$` |
| 685 | 723 | `test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&` |
| 699 | 737 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |
| 707 | 745 | `test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&` |
| 723 | 761 | `touch artifacts/camera-hud/acceptance/l-d4.go` |
| 735 | 773 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |
| 743 | 781 | `.venv-replay/bin/python -I -c 'import json,sys; r=json.load(open(sys.a` |
| 761 | 799 | `test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&` |
| 775 | 813 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |
| 781 | 819 | `test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&` |
| 797 | 835 | `touch artifacts/camera-hud/acceptance/l-d5.go` |
| 807 | 845 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |
| 815 | 853 | `.venv-replay/bin/python -I -c 'import json,sys; r=json.load(open(sys.a` |
| 893 | 931 | `.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py art` |

## Not rehearsable in the cloud

Every dialog (Dialog A with its moved questions, Dialog C, "Block 1", "Set-up", "Short set-up", "Face away", the
check's one dialog); the journal (the standby test, the fixed search, the fan pattern on the real journal); the real
processes; Bluetooth; the SDK helper; the monitor page; whether the Frame's window keeps the release file from before
its last page in the same way (the code is the same at `779f0e7`).

## The two blocks' output as run

```text
### block 220 as written (no journal in the cloud)
No journal files were found.
0
No journal files were found.
0
exit 1

### the pattern on sample lines
Dec 12 11:58:07 frame fancontrol.py[1010]: Warning: C3 temperature of 95.34 greater than max 95.00! Setting fan to max speed.
Dec 12 11:52:31 frame fancontrol.py[1010]: Warning: C3 temperature 96.20 greater than max 95.00
Dec 12 11:52:32 frame XRService[809526]: temperature sensor ok
-- new pattern count:
2
-- issued pattern count:
1

### block 409 with a stand-in prep-check-01.json (a copy of this rehearsal's sitting-2-check-01.json; not device data)
prep-check-01.json cameras 2 controls 6bab07d37527fa7b72dbc05732fe5851159e5cb6beae086578e7ce10515c4da6 6bab07d37527fa7b72dbc05732fe5851159e5cb6beae086578e7ce10515c4da6 calibration da0999f7bdf434ca0e724403611ad952f1e538cf427fc889f013ed6f66b38f57
sitting-2-check-01.json cameras 2 controls 6bab07d37527fa7b72dbc05732fe5851159e5cb6beae086578e7ce10515c4da6 6bab07d37527fa7b72dbc05732fe5851159e5cb6beae086578e7ce10515c4da6 calibration da0999f7bdf434ca0e724403611ad952f1e538cf427fc889f013ed6f66b38f57
exit 0

### block 409 with prep-check-01.json missing
  File "<string>", line 3, in <module>
FileNotFoundError: [Errno 2] No such file or directory: 'artifacts/camera/prep-check-01.json'
exit 1
```

```text
### Part 0 step 6, the new block, with a stand-in artifacts/camera/prep-check-01.json (a copy of this rehearsal's sitting-2-check-01.json; not device data, removed after)
8f7d2a49ecb9a6e4030308f894951bee7a2f008d9325df223781a340c3743179  artifacts/camera/prep-check-01.json
exit 0

### the same with the file missing
sha256sum: artifacts/camera/prep-check-01.json: No such file or directory
exit 1
```
