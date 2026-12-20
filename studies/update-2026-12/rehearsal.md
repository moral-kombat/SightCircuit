# The update card of December 2026: what was rehearsed in the cloud, and what could not be

For the coordinator, beside `update-card.md`. Everything below ran in a cloud container on 2026-12-20 (UTC), in a rehearsal checkout at `6268a6ffb3cce92b1a2c9d0d0558333ddee19b83`, whose code equals `779f0e7` (the commits between them changed documents only). **None of it is a headset result**, and none of it says anything about SteamOS 0.5.12, the Arcturus application, the tracking service or the Frame's cameras.

What the cloud is, for reading the results:

- x86_64, Python 3.12.3 in `.venv-replay`, no journal, no Vulkan driver, no SteamVR, no XRService, no Bluetooth tool.
- The "helper" at `artifacts/camera-helper/sightcircuit-camera-helper` is a stand-in shell script that runs the fake-backend helper (for `--export-frames` with the scenario `export_nv12` and the pixel path `cpu_linear`). The SDK helper cannot be built or run in the cloud.
- `HOME` pointed at a scratch folder; the "record of 2026-12-07" there (`query-gpu-779f0e7.json`) was a stand-in made by the same stand-in helper, so "same bytes" below is a property of the stand-in, not of any graphics driver.

## Syntax and origin of the blocks

All 32 bash blocks of the card were taken out of the card by script, written one to a file and checked with `bash -n`: 32 of 32 exit 0. The same script compared each block byte for byte with the blocks of the short sitting-2 card, the long sitting-2 card and the preparation card: 19 are unchanged, 13 are new or changed (`changes-and-sources.md` lists them; `blocks.json` has the script's output).

## Part U3, typed as on the card

The blocks of U3.1 to U3.9 were run in order, as the card prints them, except the SDK helper build (block 18).

| Step | Block | What it printed (cloud) | Reading |
|---|---|---|---|
| U3.1 | 16 | `python 3.12.3`, `python exit 0`, then `g++ ok`, `python3 ok`, `sha256sum ok`, `nm ok`, `realpath ok`, `cmp ok`, `git ok` | As the card expects, with the cloud's Python |
| U3.2 | 14 | `6268a6ffb3cce92b1a2c9d0d0558333ddee19b83` | The rehearsal checkout's commit; clean |
| U3.3 | 17 | Four digest lines (also written to `update-digests-before.txt`); `verify exit 0`, `"status": "verified"`; `describe exit 0`; `query-gpu exit 1`, `369`, a SHA-256, `query-gpu: same bytes as 2026-12-07` | The cloud's platform did not change, so the manifest verifies here. The "differs" branch was shown separately, below. `--query-gpu` exits 1 in the cloud (no Vulkan: the record holds the `vkCreateInstance` error) |
| U3.4 | 19 | `0924064316de3effbcd1acf1e309182a2deb1c05` | The OpenVR copy |
| U3.4 | 20 | The four builds' lines and `fake helper exit 0` (6 s), `bridge exit 0` (9 s), `watcher exit 0` (6 s), `shm reader exit 0` (2 s) | As the card expects. The bridge and the watcher came out with the same digests as before the rebuild, which the card allows either way |
| U3.4 | 21 | Six checksum lines | |
| U3.5 | 22 | One helper `describe` record (`"backend":"fake"`, the checkout's commit, `"build_dirty":false`), one watcher `describe` record, `query-gpu exit 1`, `369`, the SHA-256, `query-gpu: same bytes as 2026-12-07` | On the Frame `"backend":"fake"` is a stop; here it is the stand-in |
| U3.5 | 23 | `diff exit 0` and no differing line | Two equal files |
| U3.6 | 24 | Seven lines, each `exit 0` and `OK`: 16, 32 (`OK (skipped=5)`), 17, 99, 35, 33, 133 tests; about 4 min 40 s in all | The counts the card names. The five skips are the cloud's (capture fixtures not built) |
| U3.7 | 25 | `"status": "written"`, `"dirty": false`, `"problems": []`, a `manifest_sha256`, `write exit 0`; then `"status": "verified"`, `"differences": []`, `"exit_code": 0`, the same digest, `verify exit 0` | As the card expects |
| U3.7 again | 25 | `write exit 1` and nothing else | The kept name was taken: the card's stop case, and nothing was overwritten |
| U3.8 | 26 | Six "Verified cached fixture" lines, the seed evaluation's table (24 lines), `fetch exit 0` | The table goes to the terminal although the report is discarded; the card's sentence was corrected to say so, as the preparation card did |
| U3.9 | 27 | `validate exit 0`, `"status": "validated",`, `"schema_version": 9,` | As the card expects |

**The "differs" branch of U3.3.** An older kept manifest of the rehearsal checkout, written under another kernel build of the cloud, was verified with the block's verify line: `verify exit 1`, `"status": "differs"`, and one difference with `"field": "platform.kernel_release"`, its `"expected"` and its `"actual"`. So the line prints what the card asks the Frame manager to send. Which fields differ on the Frame after the update is not known from this.

## The new read-only blocks

| Block | How it was run | Result |
|---|---|---|
| R10 (11), limits and the camera thread | As typed, with no process named XRService | `XRService: not found`, exit 0 |
| R10 (11) | With a stand-in process started under the name `XRService` that names one of its threads `TrackingCamPoll` | Four `Max …` lines from its limits, `chrt`'s two lines for that thread (policy and priority), then the two `sched_rt` values. The stand-in has no realtime policy or limit, so the values are the container's (`SCHED_OTHER`, priority 0, timeout unlimited, 950000, 1000000); the test shows only that the block finds the process, the thread and the files |
| R2 (2) | On the same stand-in | `XRService <pid> <start time>` |
| R11 (12), the journal per minute | As typed | `Failed to parse timestamp: YYYY-MM-DD HH:MM:SS` (the letters were left in, and the cloud has no journal) |
| R11 (12), its awk program | Fed eleven sample lines written from the Frame manager's quotations of 2026-12-20 (three "ISP to kernel offset" lines of which one with the 64-bit-sized value, two "Late WM_DONE ISR" lines, one "not in-sync", one "We will drop", one fan warning, the SIGXCPU line, vrserver's "killed by signal 9" line, one unrelated line) | `17:39 wm1 isp0 big0 drop0 sync0 fan0 kill0`, `17:40 wm0 isp0 big0 drop0 sync1 fan0 kill0`, `17:41 wm1 isp3 big1 drop0 sync0 fan0 kill2`, `17:42 wm0 isp0 big0 drop1 sync0 fan0 kill0`, `17:43 wm0 isp0 big0 drop0 sync0 fan1 kill0`: every count as placed. The cloud's awk is mawk 1.3.4. The sample lines are mine: the journal's real line layout on the Frame (the first field's time format under `-o short-iso`) is as the earlier cards' blocks use it, but this block's reading of the minute from it has not run on a real journal |
| U0.2 (13), boots and space | As typed | `No journal files were found.`, then `df`'s lines, exit 0 |
| U0.3 (15), the kept files | With stand-in files | Nine names from the acceptance folder, one SHA-256 line, a byte count and a SHA-256 |
| U4 (28), the run terminal's environment | As typed in the cloud shell | `DISPLAY= XDG_RUNTIME_DIR=`, exit 1: the case the card stops on |
| U4 (28) | With a scratch runtime directory of mode 700 | `DISPLAY=:0 XDG_RUNTIME_DIR=…`, then `700 root` |
| R1, R3 to R5, R8 to R10 of the earlier cards (1, 3, 4, 5, 8, 9, 10) | As typed | Run without error; they print nothing or "not found" where the cloud has no such process, journal or tool |

## Part U4 in the cloud: the 10-second check's block only

The probe's block (30) was not run: `--probe-frames` needs the camera service. It is the guide's block, unchanged, and ran on the Frame on 2026-12-06 and 2026-12-07.

The check's block (31), on a pseudo-terminal, against the stand-in helper:

1. **First attempt, the cloud shell as it was:** `check exit 1`; the report's status `error`, reason `helper_exit_code`, the helper's exit 5 with its note `refused: runtime_dir_missing`; 0 frames. The helper refused before opening anything because `XDG_RUNTIME_DIR` was not set. This is why the card now has the run terminal's environment checked before the probe (the tmux run pane does not survive the headset's restart).
2. **Second attempt, with a scratch runtime directory of mode 700:** the helper printed the export notice and the line `Bounds: 50 frames, 10 seconds, 5 frames a second, cameras 0.`; the notice equalled the card's text; `yes` was typed; `check exit 0`. The report: status `recognized`, no reason, `exit_code` 0, 50 frames received and processed, `helper_end.reason` `max_frames`, `capture.helper_exit_code` 0, report schema 5, `cleanup_ok`, `core_limit_zero` and `not_dumpable` true, `images_saved`, `pixels_in_report`, `display_started` and `overlay_requested` false, the contract digest `947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b` on both sides. The pixel path was `cpu_linear` and the frames were the fake scenario's: neither is the Frame's.
3. **The block typed again, the report name present:** `check exit 1` at once and no notice. Nothing was launched.
4. **The comparison block (32)** on two stand-in reports: two lines, each with `cameras 2`, the two controls digests and the calibration digest; exit 0.
5. `pgrep -af -- '[-]-export-frames'; echo "pgrep exit $?"` after the run: no line, `pgrep exit 1`.

## Texts checked without running anything

- The export notice in the card equals `kExportNotice` in `tools/camera_export_protocol.hpp` (940 characters) and the notice of both sitting-2 cards. The probe notice equals the long sitting-2 card's (567 characters) and what `tools/camera_helper.cpp` builds for 10 frame sets, 10 seconds and 200 ms.
- The owner's update question, the three labels and the three option texts in the card were compared with the coordinator's record of the dialog of 2026-12-20: equal.
- Every dialog header in the card has 12 characters or fewer (the longest are "Daily check", "Passthrough" and "Quiet watch" with 11); no question has more than four labels, no dialog more than four questions.
- The longest dialog texts: the probe's first part 744 characters and its second 382; the check's first part 759 and its second 290; U2.2's text 634; each notice stands beside the third label.

## What could not be rehearsed

- **The SteamOS update itself** (`atomupd-manager`, the restart, the boot menu, going back). It was done before the card; the card records it from the Frame manager's account.
- **The Arcturus application:** its launch by the owner, its update on launch, its closing, the journal's lines for it, the manifest's fields, the camera service's restart, the socket, the listener and the lease. Part U2 rests on the earlier cards' wording and the Frame manager's reports.
- **The SDK helper:** its build against the SDK on the new system (block 18), its `--describe` and `--query-gpu` on the Frame's driver, the probe and the 10-second check with real cameras, the `gpu_convert` pixel path.
- **The journal:** R5 to R7, R9's warnings, R11 and the list of boots have no journal in the cloud. R5 to R7 and R9 ran on the Frame in earlier sittings as written; R11 and the boots block have not.
- **The real processes:** XRService with its limits and its realtime thread (R10 ran only on a stand-in), vrserver, vrcompositor, Steam's web helper, gamescope-wl, Xwayland; `bluetoothctl`.
- **Whether the new versions keep the log lines' words** that R5, R7 and R11 search for. The card says what to do if they do not.
- **Every dialog:** the dialogs exist only as text; their headers and label counts were checked by script, their showing in the Frame manager's session was not.
- **Timings on the Frame:** the card's "15 to 30 minutes" for Part U3 is from 2026-12-07 on the old platform.

## What the rehearsal changed and left

In the rehearsal checkout (not the Frame, not the repository): the fake helper, the bridge, the watcher and the shm reader were rebuilt; the manifest was written again by the card's block (the copy it kept was renamed afterwards to `checkpoint-manifest.before-update-rehearsal.json`); the stand-in reports were removed. `git status` there is clean; every changed file is under the ignored `artifacts/` folder. Nothing was pushed from it.
