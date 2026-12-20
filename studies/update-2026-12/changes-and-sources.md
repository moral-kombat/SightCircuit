# The update card of December 2026: where each part comes from, and the judgement calls

For the coordinator, beside `update-card.md`. It lists the card's sources, the origin of each of its 32 bash blocks, the choices that were mine and not given, the slots to fill before issue, and what the card does not settle. `rehearsal.md` has the cloud's results; `blocks.json` has each block's text, card line, `bash -n` result and origin as a script found them.

Nothing here is a headset result. The card is not issued by this file.

## What the card is built from

| Part of the card | Source |
|---|---|
| The owner's update answer, its question and all three options | The coordinator's dialog of 2026-12-20 (header "Update"), answered 22:50:35 UTC: quoted word for word. |
| The two dialogs in the Frame manager's session (17:48 and 17:50 EST), the check's output, the state before, the install's mechanics, the note on going back | The Frame manager's message of 2026-12-20 beginning "the owner has already clicked here". They are the Frame manager's account, and the card says so ("as you reported them", "by your account"). |
| The three kills, the lead, the limits, the thread's scheduling | The Frame manager's reports of 2026-12-12 (E116) and 2026-12-20. The card calls the lead "a reading and not a proven cause". |
| Part U0's read-only blocks R1 to R9 | The short sitting-2 card (`studies/acceptance-card-revision/sitting-2/acceptance-sitting-2-card-short.md`), unchanged. |
| Part U3 (the rebuild and the checks without camera) | Part A of `preparation-sitting-card.md` (2026-12-07), steps A3 to A9, without its fetch of new code. |
| Part U4 (the two camera checks) | Part B of the preparation sitting's card with its amendments, in the one-dialog form of the short sitting-2 card; the probe's block and both notices from the long sitting-2 card. |
| The order "checks after a platform change come first" and "after an Arcturus update also the two camera checks, each its own approval" | Decision 3 of the work order in `docs/live-capture.md`; criterion SV7 for "one commit and one manifest digest for every counted run". |
| The Python and tool check of U3.1 | `docs/development.md`, "Python 3.14 on the Frame (2026-11-07)": SteamOS 0.5.8 removed Python 3.12 and broke `.venv-replay`. |

## The 32 blocks

"Unchanged" means byte for byte equal to the named card's block (compared by script, after removing the list indentation of the source). Those blocks ran on the Frame as written on the dates their cards were used. "New" blocks have not run on the Frame.

| # | Card line | Where used | Origin |
|---|---|---|---|
| 1 | 61 | R1, the processes | Unchanged: short sitting-2 card, line 152 |
| 2 | 65 | R2, the tracking service | Unchanged: short card, line 158 |
| 3 | 69 | R3, Steam's main web helper | Unchanged: short card, line 164 |
| 4 | 73 | R4, the session | Unchanged: short card, line 170 |
| 5 | 81 | R5, the fixed search | Unchanged: short card, line 181 |
| 6 | 89 | R6, the standby test | Unchanged: short card, line 73 |
| 7 | 93 | R7, the passthrough lines | Unchanged: short card, line 190 |
| 8 | 101 | R8, Bluetooth | Unchanged: short card, line 214 |
| 9 | 107 | R9, the busiest processes | Unchanged: short card, line 222 |
| 10 | 111 | R9, the fan warnings | Unchanged: short card, line 226 |
| 11 | 118 | R10, limits and the camera thread | **New.** The Frame manager's reading of 2026-12-20 written as one block; reads `/proc` only |
| 12 | 126 | R11, the journal per minute | **New.** Counts the kinds of line the Frame manager counted by hand on 2026-12-20 |
| 13 | 149 | U0.2, boots and free space | **New.** Read-only |
| 14 | 155 | U0.3, the tree | Unchanged: short card, line 93 |
| 15 | 159 | U0.3, the kept files | **New.** `ls`, `sha256sum`, `wc -c` on files of the earlier sittings |
| 16 | 197 | U3.1, Python and the tools | **New.** |
| 17 | 206 | U3.3, the old build on the new platform | **New.** The digests line is the preparation card's A4 checksum line narrowed to four files with `tee`; the verify is A7's verify with its output kept; the helper's two lines are A5's with other file names and a `cmp` |
| 18 | 216 | U3.4, the SDK helper build | Unchanged: preparation card, line 121 |
| 19 | 222 | U3.4, the OpenVR copy | Unchanged: preparation card, line 129 |
| 20 | 226 | U3.4, the four other builds | Unchanged: preparation card, line 135 |
| 21 | 235 | U3.4, the six checksums | Unchanged: preparation card, line 144 |
| 22 | 241 | U3.5, describe and the graphics query | **Changed** from the preparation card's A5 (line 152): the file name `update-query-gpu.json`, a `cmp` against the record of 2026-12-07, and without its `mkdir` line (U3.3 has made the folder) |
| 23 | 247 | U3.5, the differing lines | **New.** `diff` of the two records through `json.tool`, at most 80 lines |
| 24 | 253 | U3.6, the offline modules | **Changed** from the preparation card's A6 (line 163): only the file names (`offline-update-…`) |
| 25 | 259 | U3.7, the new manifest | **Changed** from the preparation card's A7 (line 171): only the kept manifest's name (`checkpoint-manifest-779f0e7-os20261201.json`) |
| 26 | 266 | U3.8, the seed images | Unchanged: preparation card, line 180 |
| 27 | 272 | U3.9, the validation | **Changed** from the preparation card's A9 (line 188): only the file names (`validate-update-1.json`) |
| 28 | 285 | U4, the run terminal's environment | Unchanged: short card, line 146 |
| 29 | 289 | U4, the tree and the helper | Unchanged: short card, line 371 |
| 30 | 311 | U4.1, the probe | Unchanged: long sitting-2 card, line 385 (the guide's Phase B block at `779f0e7`) |
| 31 | 363 | U4.2, the 10-second check | **Changed** from the preparation card's B2 block (line 253), which the short card's check block also follows: only the report name (`update-check-01.json`) |
| 32 | 385 | U4.2, the values shared with the probe | **Changed** from the short card's comparison block (line 415): only the second file name |

All 32 pass `bash -n`. One command stands in the text and not in a block: `pgrep -af -- '[-]-export-frames'; echo "pgrep exit $?"` (as in the short card's text).

The two notices were compared with their sources: the export notice equals `kExportNotice` in `tools/camera_export_protocol.hpp` at `779f0e7` (940 characters) and both earlier cards; the probe notice equals the long sitting-2 card's (567 characters) and the text the helper builds for `--probe-frames 10 --max-seconds 10`.

## Judgement calls (mine; each can be changed before issue)

1. **The card starts after the SteamOS update.** By the coordinator's change of plan: the install is a record (Part U1), with two slots for what was not known when the card was written, and one sentence on going back as untried.
2. **Both camera checks use the one-dialog form** the owner chose for sitting 2 ("One click per run", 2026-12-20). That answer was given for the sitting's card; using it here is a choice and the card says so. Each check's text is split in three parts beside its three labels (the notice beside "Not today"), since the probe's text in one piece was 1,114 characters and the short sitting-2 card's rule on long texts asks for the split.
3. **Whether the two checks may run at all on this card** rests on the coordinator's reading of the update answer ("the camera checks must pass on it before any camera step"), while rule (b) keeps the camera track stopped. The card marks it as the coordinator's reading in its head, and each check's dialog tells the owner that the check "reopens nothing". If the coordinator reads it the other way, Part U4 needs the owner's reopening first and should be cut from this card.
4. **When the Frame manager goes on without waiting:** after U0, U2 and U3 if exactly as expected; after the probe only if every value equals 2026-12-07's; never after the 10-second check. A probe value that differs with a clean end is "waited on", not a failure, because a new camera service may give other values.
5. **U2 and U3 in either order,** one at a time; U4 needs both. The rebuild needs no headset on, the application needs the owner in the headset, so the owner can choose.
6. **U3.3 runs the old pinned helper's `--describe` and `--query-gpu` on the new platform before the rebuild,** to tell the platform's change from the rebuild's. It connects to nothing. An old helper that no longer runs is reported and is not a stop. The old bridge and watcher are not run.
7. **U3.1, the Python and tool check,** with no repair on the card: a missing interpreter or tool stops the card. Rebuilding `.venv-replay` would install packages, which no answer of the owner covers.
8. **The kept manifest's name** is `checkpoint-manifest-779f0e7-os20261201.json` (the platform it recorded). The preparation card's kept name (`checkpoint-manifest-357b45b.json`) named the commit it replaced; here the commit stays and the platform changes.
9. **New file names carry `update-`** so that nothing of 2026-12-07 or 2026-12-20 is overwritten: `update-check-01.json`, `validate-update-1.json`, `update-query-gpu.json`, `offline-update-….txt`.
10. **"Not today"** in place of "End the sitting here", since this is not a sitting; the fan-limit sentence reads "waiting is recommended".
11. **One repeat of the 10-second check** only on the owner's own asking when the bottle was not held up (`update-check-02.json`); no third run. The earlier cards had the same shape.
12. **Part U5 stands last,** as briefed. It could also run before Part U4, which would give ten quiet minutes on the new platform before any camera of ours has been opened in the boot; after U4 it shows the platform after our checks. If the coordinator wants the first, moving the part is one edit.
13. **A kill at any point makes the Frame manager wait for the coordinator,** even in a part with no camera, and the card asks for what ran since the boot.
14. **The run terminal's environment check** was added to Part U4 after the cloud rehearsal's first attempt failed for a missing runtime directory: the tmux run pane of 2026-12-03 does not survive a restart.
15. **The twice-daily check's dialog** has the two labels the coordinator gave; "re-create it as it was" leaves the times to the Frame manager's record (the dialog's text names 06:48 and 18:48: the first from the owner's answer "Leave it, check at 06:48 (Recommended)" of 2026-12-08, the second from the Frame manager's message of 2026-12-12; if the job ran at other times, the text must be corrected before issue).
16. **Developer camera access** is not asked about. If the updated camera service refuses the client, the probe ends `provider_unreachable` and the card waits for the coordinator; whether the owner is then asked to look at that setting is left to the coordinator and the owner.
17. **The probe runs although sitting 2's card dropped it** ("Drop probe, keep boxes"): that answer was for the sitting on an unchanged platform; decision 3 of the work order asks for both camera checks after an Arcturus update.

## The slots to fill before issue

From the Frame manager's reading of the new boot: `<FM: boot id>`, `<FM: SteamOS build and version>`, `<FM: kernel>`, `<FM: SteamVR package>`, `<FM: SteamVR application build>`, `<FM: XRService version and version string>`, `<FM: Mesa>`, `<FM: Arcturus installed build>`, `<FM: Arcturus StateFlags>`, `<FM: Arcturus AutoUpdateBehavior>`, `<FM: Arcturus pending build>`, `<FM: camera service: running or not; process id, start time, version id; the socket and its listener; the last lease line>`, `<FM: vrserver pid>`, `<FM: vrcompositor pid>`, `<FM: XRService pid and start>`, `<FM: steamwebhelper pid>`, `<FM: gamescope-wl pid>`, `<FM: Xwayland :0 pid>`, `<FM: counts>`, `<FM: record.sh lines that differ>`; and in Part U1: `<FM: the install's and the restart's times>`, `<FM: the boot menu's entries, or "not read">`. The head's explanation holds the literal `<FM: …>`, which stays.

Things to look at when filling them:

- If the new boot's reading shows that the Arcturus application's AutoUpdateBehavior is not 1, U2's sentence "The application updates when it is launched" needs the owner's or the coordinator's word on how it then updates.
- If the camera service does not run until the application has been opened in a boot, U2.1's "before" reading has no socket, which is then expected and should be said in the slot.
- If the XRService version did not change with 0.5.12, the card still stands, but its "Why" loses force: say so to the owner before U2.
- If the Python version in `.venv-replay` changed, U3.6's test counts and the manifest's Python field may differ; U3.1 prints the version first.
- R5's and R11's patterns are the words of XRService 2.19.5. The card tells the Frame manager what to do if a new version words them differently, but the counts of U5 are only comparable if the words are the same.

## What the card does not settle

- Whether a kill returns on the new platform. Ten quiet minutes and two short checks cannot show an absence; the three kills came after displayed runs, which this card does not make.
- The contents of SteamOS 0.5.12 and of the Arcturus build: no release note was read for either.
- Going back to the previous image: untried on this Frame.
- Evidence ids: none is assigned by the card; the coordinator allocates.
