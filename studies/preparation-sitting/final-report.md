# Preparation sitting card: final version, report (for the coordinator; not part of the card)

Cloud only, 2026-12-06. Nothing touched the headset; nothing approves a run. <checkout> was not changed
(HEAD ca02d42, `git status --porcelain` empty); no writing git command ran anywhere; the only git command I ran was a
read-only `git -C .cache/openvr rev-parse HEAD` in the original checkout. Runs were in a `cp -a` copy of the earlier
rehearsal, prep/final/r/ (its git stand-in answers read-only queries only). Interpreter .venv-replay, offscreen for
windows; one run at a time; load 0.1 to 0.6 throughout. test_frame_claude_install.py, `unittest discover` and
run_tests_no_skips.py were not run. Tags: **read** (file:line), **ran** (here), **not known** (headset).

Files: preparation-sitting-card.md (rewritten in place, 96 KB), canary_check_summary.py (unchanged, a86adefb…8693),
expected-output.md (updated), before-sending.md (new), this file; run logs in prep/final/r/logs/F-*.

## 1. Findings applied

From the literal check (L) and the rehearsal report (R); duplicates merged.

| Finding | What the card does now | Basis |
| --- | --- | --- |
| L-M1 placeholder rule | Head: five placeholders filled later named (`<N>`, `<on / off>`, `<D2>`, `<REGION_D>`, `<REGION_D_IN_WORDS>`); `<absent>`, `DIR`, SCHEMA said not to be placeholders | read |
| L-M2 = R-M1 dry run | "next once: still black; next: horses; next: horses"; also item 4 "Enter, then next twice" for W | read: canary-monitor.html:84, :1595 `FIRST_PICTURE_SLIDE = 3`; owner-note.md step 6 |
| L-M3 set-up timing | Set-up with the headset off (before the sitting, during A, or after C); text shown after Dialog 0, "Done, as written" when the owner says it is done; W and distance in that message | read |
| L-M4 Dialog 0 | `<NEEDS_FOR_PARTS_ISSUED>` and the presenter-on-table sentence in the text; placeholder row added | read |
| L-M5 = R-M2 query-gpu | Output to `~/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json`, byte count and SHA-256 printed and compared | ran (2931 B, e899d4fa… here) |
| L-M6 "Not today" / half-done A | Defined: "Not today" keeps 357b45b, B does not run, C/D may; A stopped after A3's merge: no build in place, no camera part; A1/A2 stop waits | read; my choice of option, flagged in before-sending |
| L-M7 "never an image" | Scoped to camera data; the public picture in the page is not; `<PAGE_DELIVERY>` placeholder for who hands the page over | read |
| L-M8 monitor carve-out | Standing rule, wearer's words and D's question say the rest of the view getting brighter/darker etc. counts; the "Only the monitor changed" label and its re-asking removed (two labels, the first saying only the monitor itself lit up) | read; final.md (K) rule conflicts. Simplified beyond L's text |
| L-M9 window says click Stop | C and D wearer's words follow the starting screen's "If this does not change, click Stop…"; Stop reason "Another reason" | read: guide.py:109, :194, :351 |
| L-M10 no bound after release | "If Start is not clicked": `pgrep -c -f -- '--export-frames'`; chat line at 3 min, Ctrl-C at 10 min, then "If it did not start" | read: camera_guide.py:866-882; ran: pgrep 0 during hold, 1 during run, 0 after |
| L-S1 waits | Item 5: tell the owner, 30 min, then later parts lapse | read |
| L-S2 journal lines | Standing rule with the operator-points command and which lines stop what | read: accard4/operator-points.md point 9; ran: syntax only (cloud has no journal) |
| L-S3 rise of counts | Added to Part 0 item 1 | read: operator-points point 7 |
| L-S4 pinned-binary check | `sha256sum` of the helper before B1 (with HEAD), as C and D preparation step 5 | ran |
| L-S5, R-S4 A6 | `mkdir` first; `nice -n 10 taskset -c 0,1`; file names with `<COMMIT_SHORT>`; a time per line | read: fm-all 20261204T041115Z; ran (247 s) |
| L-S6 cold start | Narrowed to `consumer_stalled` or `frames_sent` 0 | read: tcc/teardown-check-card.md step 7 |
| L-S7 OpenVR fetch, hint lines | Read-only `git -C .cache/openvr rev-parse HEAD` before the builds; the two hint lines named "do not run" | read: scripts/build_openvr_tool.sh:21-22, :47-66; ran: 0924064… on the original cache |
| L-S8 guide link | B1 reads the Phase B block from the checkout's own guide | read |
| L-S9 rule 4 references | Points to C/D's two sections and B's "Every other end" | read |
| L-S10 Stop question | "I took the headset off" label; "input green" replaced | read |
| L-S11 distance | 32-inch example 0.50 m; too-small picture: no seat position helps, larger screen or no Part D | read: canary/final.md 0.6 table |
| L-S12 page hazards | Tape over extra presenter buttons; never Escape/F11/Windows/Alt+Tab/Ctrl+W; switch the monitor on before the first word; instruction screen during a run: press nothing more | read: owner-note.md, setup-text.txt |
| L-S13 D second attempt | One in all, either cause, names listed for every place | read |
| L-S14 F unbounded | "Complete" also needs F at least 19 in centre, up, down | read: positions_summary.py:182-183; E114 F = 20; flagged as the coordinator's choice |
| L-S15 Arcturus with window open | Release nothing, Ctrl-C once | read: operator-points point 6 |
| L-S16 chat during a run | Item 3: stop requests and passthrough/tracking reports act at once | read: fm-all 20261206T202056Z |
| L-S17 repeat seat moved | Headset off, tape measure, headset on, passthrough question | read |
| L-S18 platform change without A | Chosen strictly: no camera part on this card unless A runs to A10 | read: docs/live-capture.md:134-140 |
| L-S19 long dialog text | Item 6: split beside two labels or two dialogs | read: fm-all 20261206T202056Z item 2 |
| L-N1, N2, N3, N6, N7, N9 | "after about a second"; full key `guide.observations.passthrough_after`; "every binary this sitting uses"; Dialog 0 explains "approved before this window"; head says A+C/D need B; item 7 says what "End the sitting here" does | read: guide.py:108; camera_guide.py:168-169 |
| R-S1 A3 git lines | Expected git lines listed; only the last line decides | not rehearsable (writing git) |
| R-S2 A4 lines | Three lines for bridge and watcher; SDK line with comma and "(ignored artifacts/). Report: …" | ran; read build_camera_helper.sh:270, :351-352 |
| R-S3 build times | `date +%T` before and after each build line | ran |
| R-S5 = L-N4 | `capture.stream.ready.build.build_commit` / `.build_dirty` in B2 and C | ran (earlier rehearsal) |
| R-S6 Stop/Ctrl-C ends | "The run was stopped." and exit 1; Ctrl-C exit 130; summary exit 0 is not "complete" | ran (earlier); read guide.py:500-531 |
| R-S7 conditional question | Stop question as a third dialog in C and D | read |
| R-S8 "Keep the headset on." | Quoted in D's wearer words | read: guide.py:220-222 |
| R-S9 line counts | "a block of some 150 to 250 lines ending `window exit 1`" | ran (earlier: 215, 159) |
| R note "of F" | Rule line examples as "N of F as printed" | ran |

Found and fixed by me in this round:
- **SCHEMA on "Not today".** `<SCHEMA>` was filled for `<COMMIT>`; on 357b45b (schema 4) D's summary would exit 2.
  Now `<SCHEMA_COMMIT>` plus the word SCHEMA defined from the build in place (read: canary_check_summary.py:115-119;
  ran: schema 4 given on a schema 5 report exits 2).
- **The 15-minute presenter test could not detect a lost press**: one press from the first black screen stays black
  whether or not it registered. Now "press next twice: the horses must show" (read: the page's first two screens are
  black).
- **My own A6 form** `echo "$(date +%T) $m exit $?"` would have printed exit 0 always; fixed to `rc=$?` first (ran: both
  forms; the rehearsal shows test_scope_record's exit 1 reported).
- The "Understood" dialog after Dialog 0 has two labels (a dialog needs two to four).

## 2. Findings not applied, and why

- L-M6's alternative ("no other part runs on Not today"): one option had to be written; I chose to let C and D run on
  357b45b (their value does not depend on the bridge fix). Flagged in before-sending for the coordinator.
- L-S18's wording (run A5 and A6 on 357b45b without Part A): not applied; those blocks are written for `<COMMIT>`
  and Part A's stop rules. The card instead runs no camera part after a platform change without Part A.
- L-N5 (drop the forced-colours sentence): kept; harmless, and a real contrast theme is untested (page/fix-report.md).
- L-N8: no change needed; the earlier rehearsal ran Cancel on a positions report: summary exit 3 (ran).
- L-N10: no change; the card's Ctrl-C on any press before Start is the stricter reading.
- L-M10's process check by name (`sightcircuit-camera-helper`): replaced by `--export-frames`, because the window's own
  Python command line also contains the helper's path, so a name match would always count it (read:
  camera_guide's argv in the card's block; sources/camera_helper.py:75, :179).
- canary_check_summary.py: no change. Every card case it serves gave the exit and last lines the card names (ran,
  section 3); a change would only alter its digest.

## 3. What was run in this round (prep/final/r/logs/F-*)

| Block | Result |
| --- | --- |
| A4 four builds with times | 27 s, each between two times, the lines the card lists, all exit 0 |
| A4 checksums | six lines |
| A5 | helper describe (fake here), watcher describe, `query-gpu exit 0`, `2931`, `e899d4fa…  -` |
| A6 (nice, taskset) | seven lines with times; six OK; test_scope_record exit 1 (git stand-in, as before), reported correctly; 247 s |
| B helper check, C/D helper check | commit and checksum lines |
| Journal line | cloud: "No journal files were found." exit 1; with letters left in: "Failed to parse timestamp" |
| C names, D names | `names free` (after moving the earlier rehearsal's reports aside in the copy) |
| C window + release + pgrep | `window exit 0` (9,716 lines); pgrep 0 until the Start click, 1 during the run, 0 after |
| C summary | exit 0; centre 7/20, left 9/21, right 10/20, up 10/20, down 9/20 (fake scene): complete, drafted by the rule |
| D digest, window, summary, removal | `check exit 0`; `window exit 0` (9,034 lines); summary exit 0, 71/0, 79/0, yes, no, true |
| Canary summary cases | at cue 0 (yes/yes); early 0 (no/yes); never 0 (yes/no); 4 frames 0 (no); 5 frames 0 (yes); Cancel 3; Ctrl-C before Start 3; Stop before the mark 3 (false); full height 0; wrong region 2; wrong schema 2; positions report 2; bad usage 2; missing file 2 |

Not run: A3 and the SDK build (writing git, no SDK), a real test_scope_record, the release-then-no-Start Ctrl-C
(by code it ends with `guide.ended_by` `signal` and no camera: read, camera_guide.py:956-962), anything with
SteamVR, the journal, the camera service, heat, battery, the page with a real presenter, and the dialogs.

## 4. What stays unknown until the headset

- Whether the camera names the monitor's picture `horse` at 0.8 × W, and whether the monitor lighting up changes the
  rest of the passthrough picture (exposure).
- How long the reader takes to be ready on the Frame (the canary's second cue needs it within about 10 s), and
  whether the starting screen's Stop text appears.
- Whether `pgrep -c -f -- '--export-frames'` counts exactly 1 for the SDK helper (rehearsed only with the stand-in).
- The journal's lines and whether `journalctl` reads them for the Frame manager's user as on 2026-12-06; the `ps -C`
  reading; the build times on the Frame; test_scope_record's result at `<COMMIT>`.
- The `--query-gpu` comparison after the rebuild; the bridge checksum change from L28.
- Whether a wireless presenter loses a press after 15 minutes idle, and the monitor's behaviour at power-on.
- Whether F reaches 19 in each interval through the full-height region; whether the full-height region meets 15/12/12.
- Whether the window covers the monitor in the wearer's view (the cameras see the room regardless).
