# Preparation sitting card: draft report (for the coordinator; not part of the card)

Cloud work only, 2026-12-06. Nothing touched the headset; nothing here approves a run. No file in <checkout>
was changed and no writing git command was run anywhere. Rehearsals ran in a scratch copy made with `cp -a` (without
`.git` and the virtual environments), with a git stand-in on PATH that answers only the read-only queries the scripts
and the card's blocks make (fixed values: HEAD 6589156, a clean tree) and refuses everything else (`prep/shim/git`,
calls logged in `prep/shim/calls.log`). Interpreter: <checkout>/.venv-replay/bin/python, offscreen Qt.

Tags: **read** (code or documents, file:line), **ran** (run by me here), **not known** (on the headset).

## Files

- `prep/preparation-sitting-card.md`: the card (Part 0, Parts A to D, placeholders table at the end).
- `prep/canary_check_summary.py`: Part D's summary script, 15,032 bytes, SHA-256
  `a86adefb3328b0130307cb273a643bb7f883fc5a1355e82676963075e8638693` (the card's `<CANARY_SUMMARY_SHA256>`; any edit
  changes it). Ruff 0.14.2 clean (line length 120).
- Rehearsal material: `prep/cardblocks/` (every bash block of the card split out, `run.log`, outputs),
  `prep/runs/` (driver logs of every window), `prep/doctored/` (summary outputs on doctored and real reports),
  `prep/drive.py` (the window driver of the positions-card rehearsal, unchanged), `prep/run_block.sh`, `prep/doctor.py`.

## Decisions the coordinator must take before issuing (the card is written one way; each is easy to change)

1. **Part C to Part D, the region confirmation.** The task says the coordinator confirms Part C's region before
   anything uses it, and that the Frame manager cannot ask during a sitting. The card resolves it by a wait between
   the parts: if D is in force in the same sitting, the Frame manager sends C's result and waits for your answer,
   which names `<REGION_D>`; without it D does not run that day (precedent: on 2026-12-06 the Frame manager held the
   camera checks until you had answered its records, E113). Alternative: issue D with the drafted region fixed and
   leave C's rule for the acceptance sitting only.
2. **Second attempts and the repeat without your answer.** The positions card of 2026-12-06 required your answer
   before a second attempt. Because the Frame manager cannot ask during the sitting, this card allows one second
   attempt per part (C, D) only after an end with no camera opened caused by the owner's own mistake or need of time
   (Cancel by mistake, hold ran out, "Not now", a press on the presenter before the release), on the owner's two
   words again; any other no-camera end gets no second attempt. Part D's repeat nearer the screen is fully
   conditioned in the card (all of: summary exit 0, complete run, owner's answers that the presses came at the cue,
   the picture showed, the monitor was black before, head pointed at it; "no horse before the mark: yes" and
   "at least five ...: no"; the nearer distance at least 0.05 m nearer) and then needs only the owner's word.
3. **Part D's distance.** The card sets the first run at 0.8 × W (W = width of the picture on the screen), clamped to
   0.5 m and 0.9 × W, and the repeat at 0.65 × W, not nearer than 0.5 m, inside final.md's window (0.65 to 0.9 × W, not
   nearer than 0.5 m; final.md section 0.6). These are my choices within that window, not the study's.
4. **The red LED and the white light** are not asked (operator-points points 12 and the standing rule); the probe's
   saved `red_recording_led_enabled` at start and end is sent.
5. **The Arcturus application.** The card has no owner question on it: an opening outside a run ends the camera parts
   for the sitting (operator-points point 6 left the "between steps" case to an owner question; this card takes the
   conservative answer so nothing waits on it).
6. **B2's briefing** now asks the wearer to hold the bottle up before "Start" (on 2026-12-06 it was raised after Go and
   found only in the last 16 of 50 frames, E113). It changes nothing in what the check decides.

## Part A: each command against the scripts on main (6589156)

| Card step | Command | Exists, flags (read) | What it prints (ran unless marked) |
| --- | --- | --- | --- |
| A2 | `git branch --show-current; git rev-parse HEAD; git status --porcelain` | standard git | ran read-only in the original with `GIT_OPTIONAL_LOCKS=0`: `main`, `ad48f89…`, `clean` (the original checkout moved from 6589156 to ad48f89 during this work, not by me: #184 and #185, documents only; `git diff --stat 6589156 ad48f89 -- sightcircuit scripts tools tests` is empty) |
| A3 | `git fetch origin main && git merge-base --is-ancestor HEAD <COMMIT> && git merge --ff-only <COMMIT> && …` | standard git; docs/on-device.md:86 says update a clean `main` with `git pull --ff-only`; E110 records "fast-forwarded from dc4b0a4". `merge --ff-only <COMMIT>` stops at the named commit even if `main` moved on | **not run** (writing git commands are not allowed here) |
| A4 | `build_camera_helper.sh --sdk DIR` | scripts/build_camera_helper.sh:6 `--sdk DIR [--check-sdk] [--image-id ID]`; aarch64 only (:276); prints "SDK verified: …" (:270) and "Built …" (:351) | **not run**: no SDK and x86_64 here. `--help` exit 0; `--sdk` on a missing directory: "refused: SDK directory not found: …", exit 1 |
| A4 | `--fake`, `build_overlay_bridge.sh`, `build_presence_watcher.sh`, `build_shm_reader.sh` | all exist, no flags | ran, all exit 0: fake 8.0 s, bridge 11.4 s, watcher 8.5 s, shm reader 2.0 s (x86_64 container, loadavg 0.4 to 0.7; not Frame figures). Lines as the card quotes. The bridge and watcher builds use `.cache/openvr` and run `git -C .cache/openvr rev-parse HEAD` / `status` (scripts/build_openvr_tool.sh:62-64); they clone OpenVR only if the cache is missing (:47-59) |
| A4 | `sha256sum …` six files | paths as built (scripts/build_*.sh; manifest.py:59, :85, :95) | ran: six lines |
| A5 | helper `--describe`, watcher `--describe`, helper `--query-gpu` | docs/reference/camera-helper.md:69 (`--query-gpu`: no camera, exit 0 when a device opened) | ran on the fake build: describe with `contract_digest` 947f2ce1…083b, `build_commit` 6589156…; watcher describe; `query-gpu exit 0` |
| A6 | seven `unittest` modules, one at a time | all exist | ran: test_coredump 16 OK (9 s), test_camera_export 31 OK (41 s), test_presence_watcher_native 17 OK (14 s), test_fixed_hud_runtime 25 OK (90 s), test_hud_box_panel 33 OK (5 s), test_camera_guide 133 OK (93 s). **test_scope_record not runnable here**: it creates and commits to temporary git repositories (tests/test_checkpoint_manifest.py:96, `git init`), which the rules forbid; with the stand-in it errors 96 of 99. 99 tests at 6589156 (98 on the Frame at 357b45b) |
| A7 | `mv` old manifest, `checkpoint_manifest.py --write … --camera-hud`, `--verify` | scripts/checkpoint_manifest.py:25-36; refuses an existing path (manifest.py:466) | ran: `"status": "written"`, `problems: []`, `dirty: false`, seven groups; `write exit 0`; verify `verified`, `differences: []`; `verify exit 0`. With the fake helper standing in for the SDK helper (the camera_hud group needs it, manifest.py:85, :97) |
| A8 | `evaluate_detectors.py --fetch > /dev/null` | `--fetch`: "Download missing checksum-pinned images" | ran: six "Verified cached fixture" lines and a ~25-line table on stderr, `fetch exit 0`, 2 s. (The table shows mobilenet-ssd with `horse present 1/2 hit (best miss 0.467)` on the seed set; I did not check which seed entry missed.) |
| A9 | `camera_hud.py --validate > file`, two `grep -m1` | camera_hud --validate (fake helper only; operator-points point 14 has the code lines) | ran twice: `validated`, exit 0, **schema 9** at 6589156 (8 at 357b45b), 13 parts each `ok: true`, `camera_opened: false`, 108 s both times (loadavg about 0.3 to 0.7) |

**Headset worn in Part A: none of it needs the headset** (read: no step opens a camera, a window on the headset or
SteamVR; `--validate` forces offscreen and runs the bridge without OpenVR). The card says to run A9 before the headset
goes on.

**Build times on 2026-12-03 (teardown card Part 0):** not in any report I read (E110's preparation table says only
"all exit 0"; the Frame manager's reports in fm-all start after the builds; the probe guide says the helper build's
duration on the Frame "is unmeasured", docs/guides/camera-probe.md "The build's duration on the Frame is unmeasured").
Known: `--validate` 107 s on the Frame on 2026-12-03 (operator-points point 14); the seven offline modules 12:58:18 to
13:05:16 on 2026-12-06 (E113). The card asks the Frame manager to time each build.

Things on main that differ from the build of 2026-12-03 and that the card states (read, `git diff 357b45b 6589156`):
no lock file, setup script, build script or `tools/` change; `camera_recognize` gained the cold-start prime
(`prime_ms`, reason `camera_path_prime_failed`) and the recognition report is **schema 5** (4 at 357b45b,
sightcircuit/camera/recognition_report.py:27-30); `camera_hud --validate` schema 9; test_camera_guide 133 tests,
test_scope_record 99. The contract digest is unchanged (947f2ce1…083b). camera_recognize still finds out that its
report exists only after the camera has run, so B2 keeps the `test ! -e` guard.

## Rehearsal of every block (ran unless marked)

| Block (card line) | Result |
| --- | --- |
| Part 0 `ps -o pid=,lstart=,comm= -C vrserver,vrcompositor,CameraControl` | ran: nothing printed, exit 1 (no SteamVR here). **On the headset: not known** |
| A2 / A3 / A4 `--sdk` | see the table above |
| B1 probe (the guide's Phase B block, docs/guides/camera-probe.md at 6589156, unchanged since 357b45b) | ran on the fake helper under the real name, under a pseudo-terminal (`script`), HOME pointing at the copy: notice equal to the card's quotation, `yes`, "Saved …phase-b-…", exit-code 0; `probe.ndjson`: hello 1, controls 2, frame_set 10, final 1; final `ok`, exit 0, `cleanup_ok`, 10 passes, 10 frame sets, reader activated and deactivated, nothing written. Without a terminal the helper refuses (`confirmation_required`, exit 5): the run terminal must be a terminal, as it is |
| B2 check | ran (pty): notice and bounds line as quoted, `check exit 0`, `recognized`, 50/50, schema 5, `prime_ms` 1.0, `max_frames`, contract digest by describe. With the name taken: only `check exit 1` at once. The plain fake build ends `pixel_path_error` (it needs `--fake-scenario export_nv12 --pixel-path cpu_linear`); the rehearsal used a wrapper under the real helper's name, as the earlier rehearsals did |
| C preparation (tree, summary digest, names, environment) | ran: commit and `clean` (stand-in); `positions_summary.py: OK`, `check exit 0` (the tcc copy's digest is cfc9e732…bc47); `names free`; environment lines (`700 root` here) |
| C window + release + summary + removal | ran with the driver (the real window, offscreen; release `touch` at 20 s): `window exit 0`, about 9,700 lines printed; summary exit 0, six intervals (centre 21, left/right/up/down 20, out_of_view 49 frames), `view.region 0.0,0.33,1.0,0.97`. The stand-in's frames are 62 x 32, so its crop is 0,11,62,31; on the Frame's 2464 x 2464 frames the code gives crop `0,813,2464,2390`, resized `960,614` (computed with sightcircuit/camera/region.py, Region.pixels and processing_size) |
| D preparation (summary digest, names) | ran: `canary_check_summary.py: OK`, `check exit 0`; `names free`; with one name taken: "a name is taken: stop and tell me" only |
| D window + release + summary + removal | ran (drafted region, and once through the full-height region): `window exit 0`; summary exit 0; reader ready 0.34 s after Start; out_of_view mark at 0.38 s, in_view at 14.43 s after Start; 71 frames before the mark, 79 from it; the window's screens are listed in `prep/runs/card-d.jsonl` |

Window texts seen in the D rehearsal (ran), which the card's wearer briefing maps: plan page "This run takes about 30
seconds. No click is needed after Start." / "The headset shows a picture of horses. First keep your hands down and
look at it, about 14 seconds." / "When the screen says so, hold the printed copy of the picture in front of you, near
enough that it covers the picture in the headset, for about 10 seconds. Keep the headset on." (sightcircuit/camera/
guide.py:218-222); notice lines "Looking for: horse. Guide: canary." and "Have the printed picture beside you, face
down, when you click Start." (guide.py:230); run texts (guide.py:179-184, 193-197); the watch (10 s; "Something
changed" live after about 1.2 s, "Passthrough unchanged" at 0); result page "The run finished on its bound.", "150
frames were looked at.", "horse seen in 0 of 15 seconds while it was held in view.", "in_view: horse in 0 of 79
frames.", "Detection time, 95th percentile: 44 ms." and Close after 3 s.

## The summary script, tested (ran)

Real reports from the fake helper: a complete run (exit 0; 71/0 and 79/0; the two lines "yes" and "no"); a Stop at
5 s (exit 3; no in_view mark; all 24 frames "before"); a Cancel and a Ctrl-C before Start (exit 3, "the window ended
before Start"; those reports have no `view` or `target_label`, which only then are excused); a positions report
(exit 2, names the three fields). Doctored copies of the complete run (horse target records written into chosen
frames, totals updated): 60 horse frames from the mark on (exit 0, yes / yes, first horse 1,313.7 ms after the mark);
the same plus one horse before the mark (yes line "no"); 4 after the mark ("no"); exactly 5 ("yes"); 60 without
updating the report's totals (exit 3, both agreement lines false). Wrong region or wrong schema on the command line:
exit 2 with the field named. Garbage file: exit 2. No output line holds a slash. No pixel is read anywhere: the
script reads one JSON file and the report holds none.

## Could not be run here, and why

- Anything with git that writes (A3), and test_scope_record (it builds git repositories): forbidden here.
- The SDK helper build (A4 first block): no SDK, and the library is aarch64 only.
- SteamVR, the journal, the camera service, the provider's socket and lease, `record.sh`, heat and battery readings,
  the process reading: none exist in the cloud.
- The real camera: every camera block ran on the fake helper (62 x 32 synthetic frames; backend `fake`, pixel path
  `cpu_linear`); its detections (bottle, tvmonitor, chair) are artefacts of the synthetic scene.
- The monitor page with a real presenter and monitor, and whether the camera names the monitor's picture `horse` at
  the distance: **not known** until the run. The page's own tests are in `canary/page/` (48/48 passed; one must-fix
  for light forced colours, F1, applied in the current file per `attack-report.md`; the page may still be under test,
  so its digest is a placeholder). `canary/page/owner-note.md` did not exist when I read the folder.
- Where the guided window appears in the headset and whether it hides the monitor from the wearer's eyes: **not
  known** (the Frame manager's answer 4 of 2026-12-06). The card tells the wearer it does not matter for the cameras.

## Notes

- The card uses only paths the earlier cards used for the headset (`~/acceptance-sitting`, `artifacts/...`, the probe
  guide's block by reference); no session id, no scheduled-task id, no SDK text.
- Expected values at Part 0 are the Frame manager's readings of 13:30:43 EST on 2026-12-06 (operator-points point 7);
  if the Frame changed since, your issuing message names it.
