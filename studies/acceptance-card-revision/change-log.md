# Change log: acceptance sitting card, draft (tcc, 524 lines) to revision accard5 (859 lines), then the final text version (878 lines)

Sections 1 to 5 describe the first pass (tcc to accard5); their "new:N" line numbers are those of the 859-line revision, kept as `accard5/work/card-before-final.md`. Section 6 onward describes the final text pass, which applied the findings of `literal-check.md` (L-) and `sources-check.md` (S-) after verifying each against the sources and the code; its line numbers are those of the final `accard5/acceptance-sitting-card.md` (878 lines). Section 7 replaces section 2.

Text work only; nothing was run, built or rehearsed, and nothing touched the headset. "draft:N" is a line of
`tcc/acceptance-sitting-card.md`; "new:N" a line of `accard5/acceptance-sitting-card.md`. Sources: **owner** (the
owner's words of 2026-12-06, owner-answers file and poc-scope rows 201 to 216); **ovr1** / **ovr2** (the Frame
manager's answers of 20:20 UTC: (1) the standby stage is the signal, `HMD off` only noted; (2) a dialog blocks it
entirely, at most four questions of two to four labels, a time after every dialog, its wait between release and Close
is look-only); **stop** (stoprun/stop-run-block.md: the block and its eight edits); **canary** (canary/final.md 4(d)
with the page: owner-note.md, fix-report.md, the batch-7 notes on the page); **region** (decision-12-brief.md section
6); **op n** (accard4/operator-points.md, point n); **over** ("Where the draft is overtaken by 2026-12-06");
**Qn** (questions-batch-7.md, the recommended answer); **prep** (preparation-sitting-card.md, used for wording only).

## 1. Every change, in the order of the new card

| new | draft | Source | Change and reason |
| --- | --- | --- | --- |
| 1 | 1 | over, stop 8 | Title names "then the Stop run": the owner reopened the five steps and the Stop run (poc-scope row 210). "DRAFT" kept until issue. |
| 3 | 3 | over, stop 8 (items 4, 5) | Rewritten: reopened, order accepted, provider back, checks, pause run and positions run done (E111 to E114); the waiting words become "This card is issued for the acceptance sitting", sent after decisions 9 and 12; "no peer's message is the owner's approval" added (standing rule). |
| 5 | none | task 2 | New head paragraph: which placeholders I fill at issue and which the Frame manager fills at the sitting; lower-case dialog slots explained. |
| 7 | none | task 1 (Q tags) | New head paragraph: the thirteen unanswered questions, the recommended answer the draft assumes, the [ASSUMES Qn] marks, and that an issued card carries none. |
| 9 | 5 | Q1 | Rehearsal sentence: rehearsals ran at 357b45b (Stop run also on main); every block is rehearsed again at `<COMMIT>` before issue. |
| 13 | 9 | standing rules (task) | "at the time" and "A peer's message is never the owner's approval" made explicit. |
| 14 | 10 | over, standing rules | "Every gate stays closed"; the reopening of 2026-12-06 for one sitting replaces "until the owner reopens them (my message above)". |
| 15 | 11 | op 6, standing rules | Passthrough rule widened from "a change the wearer sees" to any change to the passthrough picture, including one the journal shows. The sentence that no record is staged before the reopening dropped (overtaken: reopened). |
| 16 | 12 | over, standing rules | "scores" added to what may be saved or sent. |
| 17 | 13 | standing rules (task) | "One build" stated: the sitting runs on one build; a non-pinned binary is never executed. |
| 18 | none | standing rules (task) | "One run per record": spent by its run, a repeat is a new approval under a new record (was only in rule (f)). |
| 23 | after 17 | op 8 | New bullet: the scheduled read-only check deferred within a step. |
| 27 | 21 | over | "conditions 3 and 9" becomes "3, 4, 5, 7 and 8" (renumbered conditions that let L-D3 and the Stop run go on). |
| 29 | 23 | over, op 2/6/10, Q1-Q13 | Condition 1: the issuing message with decisions 9 and 12 and the owner's answers to Q1 to Q13 quoted. |
| 30 | 24 | over, Q3, owner S(1) | Condition 2: the pause run completed; [ASSUMES Q3] the row stays open and L-D3 settles it; "any other outcome, another card" dropped. |
| 31 | 25 | op 7, over, Q1, stop 8 | Condition 3: the provider check spelled out; the checks re-run in the preparation sitting's Part B at `<COMMIT_SHORT>` [Q1], the checks of 2026-12-06 named; no question about Developer camera access; "only L-D3 and then the Stop run". |
| 32 | 26 | op 7, Q1 | Condition 4: the camera service's version id added; process id/start time and boot rules; the expected values become placeholders (the state after the preparation sitting). |
| 33 | 27 | region, over, Q2 | Condition 5: the region brief's sentence with `<REGION>` and both candidates spelled out; rests on E114, Part C and the simulation. |
| 34 | 28 | stop 7 item 1 | Condition 6: the digest is now a placeholder filled at issue (`<EXTRACT_SCRIPT_SHA256>`, the patched script). |
| (removed) | 29 | over (owner item 9) | Condition 7 (decision 11) removed: answered "The list; late left to me (Recommended)". |
| (removed) | 30 | over (owner item S) | Condition 8 (rule (c)) removed: rule 2 accepted. |
| 35 | 31 | region, stop 8 item 5, Q2 | Condition 9 renumbered 7: the region brief's first sentence; "only L-D3 and then the Stop run". |
| 36 | none | canary, Q5, Q6, Q7 | New condition 8: the canary's screen, W and distance from the check at the monitor; without it L-D2 is not staged (canary section 2, "If the monitor cannot be placed"). |
| 40 | 35 | Q1, op 14, owner item 5 | Pinned revision rewritten for the rebuilt build (placeholders); SV7 is a criterion of the accepted Stable version 1; Card over guide adjusted (the one rebuild was Part A); the 357b45b values kept as the alternative (manifest 62ca127f…, op 14). |
| 44 | 39 | op 11 | Seat: L-D3 and L-D2 on one chair facing the canary's monitor; panel size; B4 to L-D5 per "Other boxes". |
| 45 | 40 | canary (line 40), Q5, Q4 | Print replaced by the monitor; presenter on the table until L-D2; the bottle becomes `<BOTTLE>` (Q4 has no recommended answer). |
| 46 | 41 | canary (line 41), Q5 | The canary's monitor is not a forbidden screen; black until the cue; off before B4. |
| 47 | after 41 | op 10, Q8 | New bullet "Other boxes" with the set-up of Q8's recommended answer. |
| 48 | 42 | none | Unchanged (G2 recovery). |
| 49 | after 42 | op 1a, ovr1, ovr2 | New bullet "How the wearer reaches you": standby stage acted on, `HMD off` only written down (ovr1 overrides op 1's headset-off line); no dialog between release and Close; a chat message from the owner during a run (ovr2; prep item 3 wording). |
| 50 | after 42 | op 4 | New bullet "Heat and power". |
| 52 | 44 | op 5, over | Duration 60 to 75 minutes plus breaks; the "route step 6 proposes" wording dropped. |
| 54 | 44 | op 5, owner S(5), Q8 | New paragraph "The break": accepted rule 5; the chair turned for Q8 in it; checks before the next first word; passthrough question; hand-over retyped. |
| 58 | 48 | over | "After my reopening message" becomes "After my issuing message". |
| 60 | 50 | op 7, Q1 | Part 0 step 1 spelled out (state, seven counts, which rises are only reported); values as placeholders (the 2026-12-06 values in the table). |
| 61 | 51 | Q1 | Expected commit `<COMMIT>`. |
| 67 | 57 | op 14, Q1 | Expected helper, bridge, watcher and manifest digests stated (placeholders); "another value: stop". |
| 75 | 65 | op 14, Q1 | `--validate` opens no camera (why), run before the headset goes on, schema `<VALIDATE_SCHEMA>`; "the cold start known at 357b45b". |
| 81 | 71 | canary (Part 0 step 5), page, Q5, Q6, Q7 | The seed picture kept on the Frame; the print replaced by the monitor page: page SHA-256 3ef54b4f…ffa8, the green "Picture checked" box (replaces the picture checksum on the device), own window, no contrast theme; device rules; distance from the monitor check; keys (Right/Page Down/Space next, Left/Page Up previous), no mouse, extra presenter buttons taped, no Escape/F11/Windows/Alt+Tab/Ctrl+W; dry run with Enter, black, black, horses, full screen still, the 15-minute press, previous ten times. Wording follows prep Part D's set-up. |
| 94 | 77, after 81 | op 14, Q1/Q2/Q6 | Folder sentence: nothing of earlier runs under `acceptance/`; stop if the listing prints. |
| 100 | 83-86 | stop 7 item 1 | The digest is `<EXTRACT_SCRIPT_SHA256>` in the block; "from the coordinator" dropped. |
| 106 | 89 | op 14, over, Q1 | The pause run ran at the terminal on 2026-12-06; compare with 13:23 of that day. |
| 112-127 | 95-98 | op 7, op 9, prep | Process reading adds CameraControl ("three lines"), "not rehearsed" sentence; journal reading (1) (2) (3) with the guard command; `SINCE` set on the same line and the error notes as in prep's same block. |
| 138 | 105-111 | stop 1 | New file-name row for the Stop run. |
| 148 | 119 | stop | "all five" becomes "all six". |
| 150-157 | after 119 | op 2, ovr2, Q9 | New subsection "Words and answers by dialog": Q9's rule; at most four questions of two to four labels, text beside a label; a time after every dialog; no dialog from release to the prompt (ovr2), Dialog B allowed before the release (see conflicts); a chat message closes a dialog. |
| 159 | after 119 | op 2 (Dialog 0), ovr1, Q10, op 6 | Dialog 0: "I see it about five seconds later, when the headset goes to standby" (ovr1); Q10's bracket filled. |
| 161-169 | after 119 | op 2 (Dialog A), op 3, op 4, op 5, stop 6 | Dialog A with heat readings, labels, the screen question, the passthrough-after-a-break question (op 5) as question 3; the Stop run's line from stop 6 (replaces op 2's). |
| 171-175 | after 119 | op 2 (Dialog B), ovr1, ovr2 | Dialog B; before the release, read the journal for a standby that came while the dialog was open (ovr2: the Frame manager could not act during the dialog). |
| 177-196 | after 119 | op 2 (Dialogs C, D, E, Stop question, repeat), stop | Dialogs C to E; Dialog C's second dialog points to the Stop run's own dialog; Dialog D only once the prompt is back (ovr2). |
| 198 | none | structure | New heading "The order of a step" so that the numbered list does not read as part of the dialog subsection; items 1 to 11 keep their numbers. |
| 200 | 121 | op 2 | Item 1 names Dialog A's "Go" label. |
| 201 | 122 | op 1b, stop (S2) | Item 2 "Is the window there": desktop title, Dialog B, "No window in my view"; the Stop run's title "SightCircuit display step L-D3". |
| 202 | 123 | op 2 | "show them in a dialog" for "read them out". |
| 203 | 124 | op 3 | The hold: 600 s from opening, applied only on the last page; Card over guide. |
| 204 | 125 | op 2 | Release only on Dialog B's label. |
| 206 | 127 | op 1, ovr2 | Item 7: the look-only wait, no dialog, pointer to "A removal during a step". |
| 207 | 128 | op 1 | Item 8: the wearer is told not to use "Taking the headset off". |
| 208 | 129 | op 2, op 12 | Item 9: Dialog C, "as soon as the prompt is back"; departures "four", with the dialog labels and the white light. |
| 210-215 | 131-137 | op 12 | Row 4 (white light) deleted from the table. |
| 217 | 139 | op 2, op 12 | "Not shown to the wearer beforehand"; the third labels lead to the second asking; the white light not asked, field null, Card over guide; a red light seen is rule (b). |
| 219 | 141 | op 2, ovr1 | "Send me" adds every dialog with time and labels, heat/load/charger/battery, and the `HMD off` and standby lines. |
| 227 | 149 | over, owner S(1), stop | Card over guide: the end after a No to the blank is rule 1, accepted; the Stop run does not run after a (b) end. |
| 229 | 151 | op 6, op 9 | First case adds a change the journal shows. |
| 232 | 154 | op 7 | A new boot and a Frame shutdown are restarts. |
| 233 | 155 | op 1d, ovr1 | `panel_gone` `no`: the Frame manager sees the standby stage (the second standby at L-D4/L-D5) and acts under "A removal during a step". |
| 234 | 156 | stop 2 | "(at Step 1 only; not at the Stop run, which is staged as L-D3)". |
| 237 | 159 | over, owner S(2), S(6) | Rule (c): rule 2 accepted; the Stop run depends on none and comes last, not after a (b) end. |
| 239 | 161 | op 4, op 9, ovr1 | Rule (d): heat, battery, fan warnings, camera lines, `frame_expired.count`, an `HMD off` with no standby; a Frame shutdown is a crash. |
| 241 | 163 | over, op 9, op 7 | Rule (e): decision 11 clause removed; Part 0 step 9 (3) lines; a new camera service process; camera lines covered by (d); a late interval is not (e). |
| 243 | 165 | over, owner S(3), S(4) | Rule (f): rules 3 and 4 accepted; "whatever my message said about route step 6" dropped. |
| 247 | 169 | op 13, over, Q3 | "in each of which the panel must go blank (for about 2 s ...)"; "Row L27 is still open, so this run settles it" [Q3]; Stable version 1 accepted. |
| 249 | after 169 | op 13 | L-D3's briefing in Dialog A (three pauses, about 20 s apart, about 2 s blank). |
| 274 | 194 | op 2 | Release "only on Dialog B's 'Ready, release Start'". |
| 280 | after 198 | op 11 | New paragraph "The window's place for L-D2" with the question after Close and its consequence (L-D2 staged only on Yes). |
| 284 | 202 | stop 3, op 13 | "At Step 1 (not at the Stop run):" before the blank answer; the briefing note. |
| 298-300 | 216-218 | canary, Q5 | Step 2 intro: the real copy is the monitor, black until three presses; conditions 3, 4, 5, 7, 8 and the window-place Yes. |
| 302 | none | Q12, owner (row 216) | New paragraph "The window's words": at `<COMMIT>` they speak of the real copy (placeholders); the report's field names stay. |
| 304 | 220 | op 3 | The screen question moved into Dialog A; release label repeats it; the canary's monitor excluded. |
| 306-317 | before 220 | canary 4(d), page, Q5, Q6, Q12, op 11 | The dialog before the first word: (1) set-up with the page's SHA-256, green box, full screen, taped buttons, previous ten times; (2) distance as at the monitor check [Q6] instead of a fresh measurement; (3) what to do, with the cue placeholders, op 11's sentences (no Stop in sight: do nothing with the presenter; take the headset off), prep's sentence on the instruction screen. |
| 319-322 | 220 (after) | canary 4(d) ("Monitor dark"), prep | Dialog B at L-D2 gets "Monitor dark" and prep's "Presenter" question; release only on the three answers. |
| 336 | 234 | canary (line 234), page, Q2 | Window lead: facing the monitor, page on its first black screen, presenter in the hand on the lap; `<REGION>` spelled out. |
| 339 | 237 | region, Q2 | `REGION=<REGION>` (block 1 of 4). |
| 348 | 248 | op 2 | Release only on Dialog B's answers. |
| 356 | 254 | Q1, Q11, Q12 | The notice openings kept; the pages at `<COMMIT>` in the regenerated file are right where they differ. |
| 358 | 256 | canary (line 256), Q12 | "The run" with the wearer's acts; the question as `<PRINT_QUESTION_TEXT>` answered by the rule of question 3. |
| 360-371 | after 256 | canary (table), Q12 | New table of the window's texts and the wearer's acts, with the cue placeholders and "black first screen" (page). |
| 373-377 | after 256 | canary (questions 6, 7), op 11 | After Close: questions 6, 7 and op 11's "Could you read the window's text..." in one dialog; the monitor switched off for B4. |
| 385 | 264 | canary (line 264) | Read by the rule: the monitor sentence appended. |
| 391 | 141 (per step) | canary ("What the FM reports after L-D2") | New "Send me after L-D2"; "which way was set up" dropped (the card carries one way). |
| 397 | before 274 | canary 4(d), Q5 | B4's Dialog A asks whether the monitor is switched off. |
| 409-411 | 286-289 | region, Q2 | `REGION=<REGION>` (block 2 of 4), both values spelled out before the block. |
| 423 | 300 | op 2 | Release label. |
| 437-439 | 312-315 | region, Q2 | `REGION=<REGION>` in the solver (block 3 of 4). |
| 457 | before 332 | region | New paragraph "Send me at once after B4, solved or refused". |
| 465-469 | 338-342 | region, Q2 | `REGION=<REGION>` in the hand-over (block 4 of 4); the `--same-region` note for the full-height value. |
| 488 | after 359 | op 10, Q8 | L-D4's briefing in Dialog A (only the box named bottle counts; turn toward no screen). |
| 528 | 399 | op 2 | Release label. |
| 538 | 409 | op 10, op 1 | After Close: the two questions on other boxes; the first standby after release is the planned one. |
| 548 | 419 | over (owner item 9) | The decision-11 paragraph replaced: rows name the shown intervals beside the wearer; turn-away lines sent, not judged, do not hold L-D5; `frame_expired.count` only reported; the explanation shortened to one sentence. |
| 556 | 427 | op 3, region, op 10, Q8 | L-D5's briefing in Dialog A: the one-metre sentence, the region brief's sentence on B4's places, the other-boxes sentences. |
| 592 | 465 | op 2 | Release label. |
| 602 | 473 | op 1, op 10 | Planned standby noted; the two other-boxes questions after Close. |
| 610 | 481 | over (owner item 9), stop | "nothing follows it" becomes "the Stop run follows it"; the G10 sentence on decision 11 replaced. |
| 616-750 | after 485 | stop (block), owner item 7, S(6), ovr2 | New Step 6, the Stop run, as the final block; one change: its five-label question is shown as four labels plus a typed answer (ovr2). |
| 757 | 491 | op 2, op 1, ovr1 | Dialog E for the retry questions; a Ctrl-C for a standby before Start acts under "A removal during a step"; "The order of a step" item 2. |
| 761 | 495 | stop 5 | "(at the Stop run this is the planned end)". |
| 765 | 499 | op 7 | A new boot added; a new camera service process in the same boot is rule (e). |
| 767-779 | before 501 | op 1c, ovr1 | New section "A removal during a step", acting on the standby stage (ovr1) instead of the headset-off line; the 2-minute rule reads "no `onLeaveStandby`"; a standby during Dialog B; L-D2's previous-ten presses. |
| 783 | 503 | op 1e, op 2 | First sentence: otherwise the headset comes off; the watch question asked by Dialog D. |
| 785 | 505 | op 2, stop 4 | The Stop question by dialog (the Stop run's own dialog); "(at Step 1; the Stop run is read by its own list)". |
| 787-794 | after 505 | op 6, Q10 | New section "If the owner opens the Arcturus application", last paragraph by Q10's recommended answer. |
| 798 | 509 | op 2, ovr2 | Release on "Ready, release Start"; no dialog between release and Close. |
| 799 | 510 | op 6 | Arcturus wording. |
| 807 | 518 | op 9, Q1 | Camera-line counts per minute and over the sitting; SV7 commit `<COMMIT_SHORT>`. |
| 813 | after 522 | stop 7 | The Stop run's files not in the SV7 line; its extraction sent with the step. |
| 815-835 | none | task 2 | New placeholder table (issue-time and sitting-time), with the 357b45b values for Q1's other answer. |
| 837-859 | none | canary 4(d), task 1 | New appendix: the exact replacement texts for ways C and T (coordinator only). |

## 2. Every [ASSUMES Qn] place, by question (first pass; superseded by section 7)

- **Q1 (fix first, one rebuild):** 7 (head list), 9 (rehearsal at `<COMMIT>`), 31 (condition 3, checks in Part B), 40 (Pinned revision, twice), 60 (Part 0 step 1 values), 94 (folder), 106 (run terminal), 356 (notice pages); in the table 821-827. Also dependent without a tag, through placeholders only: Part 0 steps 2 and 3, After the sitting's `<COMMIT_SHORT>`.
- **Q2 (test full height first; option (a)):** 7, 33 (condition 5), 35 (condition 7), 94, 106, 336 (L-D2 window), 411 (B4 window), 437 (solver), 465 (hand-over); table 828.
- **Q3 (L27 open, L-D3 settles):** 30 (condition 2), 247 (Step 1).
- **Q4 (bottle):** no recommended answer: `<BOTTLE>` (45; table), no tag.
- **Q5 (black until you press, the page):** 36, 45, 46, 81, 300, 306, 320, 360, 397, 771; the appendix replaces these for C or T.
- **Q6 (check at the monitor first):** 36, 81 (twice), 94, 106, 306; table 832.
- **Q7 (screen):** no recommended answer: `<CANARY_SCREEN>` (36, 84; table 832) tagged with Q6.
- **Q8 (face away from screens):** 47, 54, 488, 556.
- **Q9 (click or typed words):** 152.
- **Q10 (go on after five minutes):** 159 (Dialog 0), 794.
- **Q11 (notice names the lock file):** 356.
- **Q12 (neutral window words):** 302, 315, 356, 360; table 833 (the built words for the other answer).
- **Q13 (window in the headset):** no recommended answer and no tag: the card does not depend on it; the L-D3 window-place check (280) decides on the day whatever the answer.

## 3. Conflicts resolved (order: owner, overrides, Stop run, canary with page, region, operator points, draft)

1. **The wearer's signal** (op 1 against ovr1): op 1 acted on the journal's headset-off line with standby as fallback. ovr1 wins: only the standby stage is acted on; `HMD off` is written down. Applied at 49, 159, 233, 767-779 and in "Send me".
2. **Dialog B during the hold** (op 2/op 3 against ovr2 "no dialog open while a window can be running"): read as no dialog from the release to the prompt coming back, because before the release Start is off and nothing can be launched (prep item 3 reads it the same way). Added: when Dialog B returns, read the journal for a standby before releasing (171-175, 767). **Final pass:** put to the Frame manager before issue, placeholder `<FM_DIALOG_B_CONFIRMED>` (sources M1); without its answer Dialog B is replaced by typed release words (before-sending.md, item C2).
3. **Dialog D and the after-run dialogs** (op 1/op 2 against ovr2): all are put up only once the run terminal's prompt is back.
4. **Five labels in the Stop run's "centre box" question** (stop against ovr2's at most four labels): ovr2 wins; four labels plus "I did not see" as a typed answer (692).
5. **The Stop run's place and line** (op 2 Dialog A line and over's sketch against stop): stop wins: its line, its own read-by-rule list, its own dialog instead of the Stop question, `--max-seconds 70`, `--stops 1`, `--seconds 60`.
6. **Who answers "nothing follows L-D5"** (draft:481 against owner S(6)): the Stop run follows L-D5 but does not depend on it (610).
7. **The L-D5 hold sentence's moment** (region "before the release" against op 3 "in Dialog A"): not a real conflict: Dialog A is before the release; put in Dialog A with the other briefing (556).
8. **The canary's distance** (canary 0.65 to 0.9 × W, measured at the sitting; prep 0.8 × W) against Q6: the card asks for the distance used at the monitor check that found the horses (`<CANARY_DISTANCE_M>`), which already follows the rule; the canary's measurement question becomes a "same as at the check" question.
9. **The picture checksum on the monitor's device** (canary P1 against the page notes): the page's green box and the page's SHA-256 replace it.
10. **The slide show** (canary K2/K4 against the page): the page replaces it; the dry run and the 15-minute test are the page's (Enter, black, black, horses), as prep Part D words them.
11. **The window's canary words** (owner's row 216: "rewording them waits for a later build" against Q12's recommended "neutral words" in the rebuild): the rebuild of Q1 is that later build if the owner answers Q12 so; written with placeholders `<CUE_…>` and `<PRINT_QUESTION_TEXT>` and the built words in the table, so either answer is applied by filling.
12. **The expected state values** (op 7's 2026-12-06 values against Q1's preparation sitting): placeholders filled from the latest reading; the 2026-12-06 values kept in the table.
13. **Op 1's "two ways only"** against ovr2's chat message: the wearer is told two ways; a chat message that arrives during a run is still acted on (49).
14. **Dialog A question 3** (op 5's passthrough-after-break question as part of question 1) against ovr2's size: made a separate question so labels stay at most four.
15. **The bottle** (draft "about 7 cm by 22 cm" against region/Q4): Q4 has no recommended answer; `<BOTTLE>`, defaulting to the draft's size.

## 4. Not applied, and why

- Op 1's acting on `HMD off` (overridden by ovr1); its 60-second dialog after the display (already not applied by op 1).
- Op 2's Dialog A line for the Stop run (replaced by stop 6).
- The over sketch of the Stop run (`--step L-D3` with vrserver checks only) and its "blocks to be written": replaced by stop's final block.
- Canary 4(d)'s slide-show texts, the picture checksum on the device, and "which way was set up" in the report (the page replaces the slide show; the card carries one way).
- Canary 4(d)'s "Distance" question asking for a fresh measurement against the 0.65 to 0.9 window: replaced by "as at the monitor check" (Q6); the numbers are still asked.
- Canary 4(e) and op 2/3 owner questions: they are the coordinator's questions (Q5 to Q10), not card text.
- Region brief's work-order and row texts: not card text.
- Stop run section 7 items 1, 2, 6 (the before-sending list, the expected-output file, the notice-pages file): outside this task's two files; they must be done before issue (listed in section 5).
- Op 7's literal 2026-12-06 values in Part 0 (kept in the placeholder table instead; Q1).
- Op 14's "Expect report schema 8 at this pin" (schema becomes `<VALIDATE_SCHEMA>`; 8 kept for 357b45b).
- The page fix report's N7 (ArrowDown/ArrowUp) and the page-side full-screen re-request: page behaviour, not card text.
- Q13's answer: the card does not use it (the L-D3 check decides).
- Op 5 section 5 "Still open" items (guide corrections, the old scheduled task): not card text.

## 5. What must be rehearsed again (every block changed or newly in force)

At the final commit `<COMMIT>`, for both candidate regions where marked:
- Part 0 step 2 (tree), step 3 (manifest and binaries), step 4 (`--validate`, schema), step 5 (`sha256sum` of the seed picture), step 6 (folder), step 7 (the digest check with the patched script's digest), step 9 (the process reading with CameraControl; the journal block cannot be rehearsed in the cloud, as before).
- Every staging, window, release and extraction block of Steps 1 to 5 (the build changed under Q1), and the record-against-the-solve blocks of Steps 4 and 5.
- The four `REGION=<REGION>` blocks (L-D2 window, B4 window, solver, hand-over) **for 0.07,0.33,0.93,0.97 and for 0.00,0.33,1.00,0.97**, with the hand-over's `--same-region` and printf check on a solved and on a refused solve.
- Step 6 (the Stop run): staging, window, release, `pgrep` line, extraction with the patched script (stop section 7 item 7: rehearse again if the bridge fix of L28 is in the build).
- After the sitting's SV7 line.
- The notice pages and the window's canary words at `<COMMIT>` (to fill `<CUE_WAIT_TEXT>`, `<CUE_SHOW_TEXT>`, `<PLAN_SENTENCE_TEXT>`, `<PRINT_QUESTION_TEXT>`), and the expected-output file regenerated with the Stop run's section and the L-D3 Stop example's B5.
- Not rehearsable in the cloud and to be checked by reading only: the dialogs (their size against the four-question, four-label limit), the standby-stage reading, the monitor page on the owner's device.

## 6. Final text pass: every finding, its decision and where it landed (final card's lines)

Each finding was checked against the sources and, where it states a code fact, against main at ca02d42:
`display_window.py:453-475` (the 600 s applied only on the last page, from the window's opening),
`camera/guide.py:109, 193-194, 351` (the "click Stop and tell the Frame manager" text after 10 s, used by the window's
camera half), `display_guide.py:548` ("Print held"), the guide on main (`state_known` at camera-hud.md:1635, the
after-Close table at :1888, absent at 357b45b), `git merge-base` (#167, f6eda2a, is after 357b45b and in main),
live-capture.md:420-439 and :693-745 (decision 12 still open; "Without the provider only L-D3 runs"), rows L-D2, L-D4,
L-D5, G8, G10 on main (still the print and "that B4's step measured"; G10's input age "the maximum over the 60 s
window"), owner-answers 9b (decision 12 asked as (1)/(2), answered "Decide after larger-part run") and the Frame
manager's answer of 20:20 UTC, item 1 ("should never have one open while a window can be running").

| Finding | Decision | Final card | Note |
| --- | --- | --- | --- |
| L-M1 passthrough rule narrowed | applied | 15, 127, 193 | "displayed step" from the window's opening to its Close; Part 0 step 9 (3) reads from the window's opening; Dialog E's passthrough words are rule (b). |
| L-M2 Dialog D third label | applied, adjusted | 189 | the 10-minute limit counts from the answer, with no dialog open (a dialog cannot time out). |
| L-M3 / S-S7 own Ctrl-C retries | applied, merged | 763 | both causes named, with S-S7's Card over guide, plus L-S9's "I picked this by mistake". |
| L-M4 removal before Start | applied, adjusted | 763, 777 | the literal check's "if the owner does not answer within 10 minutes" replaced by "if the headset is not back on within 10 minutes, put up no dialog": the Frame manager cannot act while its dialog is open. |
| L-M5 distance measured on the black page | applied | 84, 315 | numbers taken at the set-up with the headset off. |
| L-M6 monitor changes read as passthrough | applied | 179, 318 | the passthrough picture itself still counts whatever its cause (Q5's note). [ASSUMES Q5] |
| L-M7 Q13 at L-D4 and L-D5 | applied in another place | 7, 47, 172, 176, 534, 600 | the check is Dialog B's question "Facing", not Dialog A or the break: no window is open then. |
| L-M8 after a failed step | applied, merged with S-S3 | 238, 461 | wait for my answer; rule 6 quoted as accepted, the (b) case marked as my ruling. |
| L-M9 "Why did you press Stop?" after a removal | applied | 780 | |
| L-S1 early standby at L-D4/L-D5 | applied | 234, 544, 775, 777 | 25 s / 89 s after the release. |
| L-S2 shell variables | applied | 488 | |
| L-S3 / S-S13 Dialog A question 3 | applied | 54, 168 | |
| L-S4 duration | applied | 52, 159 | 75 to 95 minutes worn. |
| L-S5 the ten minutes | applied | 171 | |
| L-S6 L-D5 removal margin | applied | 169, 562 | |
| L-S7 window text "click Stop" | applied | 187, 361, 369, 437 | |
| L-S8 question 1 asserts the presses | applied | 311, 313 | |
| L-S9 Dialog E after own Ctrl-C | applied | 174 | |
| L-S10 Stop run dialog before reading | applied | 695 | |
| L-S11 labels for "where the box sat" | applied | 544 | |
| L-S12 / S-S5 / S-S6 missing tags | applied | see section 7 | Q9 both per sentence and in one sentence at 152; Q1 with Q12; Q5 on the K-only sentences. |
| L-S13 Dialog B in line 49 | applied with S-M1 | 49 | made conditional on the Frame manager's confirmation. |
| L-S14 low battery next step | applied | 50 | |
| L-N1 pause spacing | applied | 250 | |
| L-N2 Stop run page speaks of pauses | applied | 643 | |
| L-N3 "at least three times" | applied | 318, 361 | |
| L-N4 "Print held" | applied | 305, 842 | new placeholder `<RESULT_CANARY_LINE>`. |
| L-N5 record check between staging and window | applied | 163 | |
| L-N6 / S-S10 no briefing for L-D2 and B4 | applied | 169 | |
| L-N7 "a first window" | applied | 763 | |
| L-N8 "Monitor dark" No | applied | 323 | |
| L-N9 Start never clicked | applied | 206 | |
| L-N10 | no change needed | | as the check says. |
| L-N11 / S-N2 one frame for both regions | applied | 33 | upright for both. |
| L-N12 `pgrep` before Dialog C | applied | 711 | |
| L-N13 `<STEP>` for the Stop run | applied | 5 | |
| L-N14 script copy | before-sending item | | not card text. |
| L-N15 no wait after a solved B4 | applied | 461 | |
| S-M1 Dialog B against the Frame manager's rule | applied | 49, 156, 804, table 838 | placeholder `<FM_DIALOG_B_CONFIRMED>`; the question goes to the Frame manager before issue. |
| S-M2 rows L-D2/G8 edit | applied | 303, table 841 | `<ROW_EDIT_L_D2_G8>`, two texts. |
| S-M3 option (a) not asked by Q2 | applied, adjusted | 7, 35, table 835 | condition 7 carries no [ASSUMES Q2]: decision 12 is not one of the thirteen; a gate checked at issue. |
| S-M4 rows L-D4/L-D5 edit | applied | 35, table 836 | `<ROW_EDIT_L_D4_L_D5>`; pending means not issued. |
| S-S1 "the guide at the pin" | applied | 9, 209, 301, 437, 463, 761 | |
| S-S2 cold-start retry | applied, adjusted | 75 | "wait for my answer" instead of "stop" (the same in Part 0's terms). |
| S-S3 rule 6 attribution | applied | 238 | |
| S-S4 reopening for a later sitting | applied | 31, 32, 33, 35, 36 | |
| S-S5 Q5 tags and the appendix | applied, extended | 44, 169, 281, 301, 309, 318, 323, 324, 339, 361, 378, 389, 395; appendix 849-878 | also covers the final pass's own new K sentences. |
| S-S6 Q9 tags | applied | see section 7 | |
| S-S8 journal lines under (e) | applied | 127 | the owner says whether it was a change. |
| S-S9 input age | applied | 616 | |
| S-S11 region of the monitor check | applied | 36 | |
| S-S12 rule 2 for a step not staged | applied | 36, 281 | |
| S-S14 G10's cue | applied | 554 | |
| S-S15 notice tag under Q11 | applied | 542, 606 | |
| S-N1 drafts deleted at issue | before-sending item | | |
| S-N3, N4, N6, N7, N9, N11 | no change | | as the check says. |
| S-N5 row L28 | before-sending item | | not on main yet. |
| S-N8 work order "only L-D3" | before-sending item | | the card is right; the work order is aligned. |
| S-N10 "Fixed monitor" | applied | 81 | |

## 7. Every [ASSUMES Qn] place in the final card (replaces section 2)

- **Q1:** 9, 31, 40, 60, 75, 94, 106, 209, 301, 305, 318, 359, 361, 363, 437, 463, 542, 606, 761; table 827-829, 832, 833, 842.
- **Q2:** 33, 94, 106, 339, 415, 441, 469; table 834. (Condition 7 no longer carries Q2.)
- **Q3:** 30, 248.
- **Q4, Q7:** facts: `<BOTTLE>` (45), `<CANARY_SCREEN>` (36, 84; tagged Q7 at 84 and in the table 840).
- **Q5:** 36, 44, 45, 46, 81, 169, 179, 281, 301, 309, 318, 323, 324, 339, 361, 363, 378, 389, 395, 401, 777; the appendix replaces these for C or T.
- **Q6:** 36, 81, 84, 94, 106, 309; table 840.
- **Q8:** 47, 54, 176, 494, 534, 562, 600.
- **Q9:** 152 (the one sentence), 157, 163, 172, 187, 201, 205, 275, 353, 429, 534, 600, 670, 804.
- **Q10:** 159, 800.
- **Q11:** 359, 542, 606.
- **Q12:** 305, 318, 359, 361, 363; table 842, 843.
- **Q13:** none; 7 says where the card checks on the day (281, 176).

## 8. Conflicts resolved in the final pass

1. **Dialog B during the hold** (the Frame manager's rule against the 2026-12-06 practice): neither the literal check's
   "allowed" (L-S13) nor silence; the card names it as an exception the Frame manager must confirm before issue
   (S-M1), with a replacement ready if it does not.
2. **Where the window-facing check goes** (L-M7 put it in Dialog A and the break): moved to Dialog B, the only dialog
   open while the window is up.
3. **Timeouts on an open dialog** (L-M2, L-M4): the Frame manager cannot time out its own dialog, so every 10-minute
   rule counts before a dialog is put up, on the journal.
4. **Decision 12 under Q2** (S-M3): Q2 does not ask it; condition 7 is a gate filled at issue, not an assumption.
5. **Removal timing at L-D4/L-D5** (L-S1 against the first-pass "first standby is planned"): the threshold rule.

## 9. Not applied in the final pass

- L-M7's facing question in Dialog A and in "The break" (no window is open then; applied in Dialog B instead).
- L-M4's and L-M2's timeouts while a dialog is open (replaced, see section 8 item 3).
- S-M3's [ASSUMES Q2] at the head of condition 7 (dropped; see section 8 item 4).
- S-S2's "send both and stop" (worded as "wait for my answer", which is what stop means in Part 0).
- Notes needing no card change (L-N10; S-N3, N4, N6, N7, N9, N11) and items that are not card text (L-N14; S-N1, N5,
  N8): they are in before-sending.md.

## 10. The pass of 2026-12-08: the owner's answers, E115, row L30, the amendments, the rehearsal

- **The owner's answers.** All applied, and every mark removed. The answers that were not the recommended option
  changed the card:
  - "Every pause was clear": condition 2 now says row L27 is closed on E112; Step 1's sentence that the run settles
    L27 is deleted. Rule 1 of route step 6 stays.
  - "Clicks only": only a clicked label is a word or an answer, and after a typed message the dialog goes up again.
    A typed message about passthrough, green input, tracking or a stop still stops staging; the clicked Stop question
    decides which rule applies. The Stop run's five-label question is now four labels and a follow-up.
  - The recommended answers kept their text.
  - The bottle, the screen and the distance are filled in.
  - The appendix for monitor options C and T is deleted.
- **Decision 12.** Condition 7 reads the owner's answer through the work order's decision 12 (option (a)). It carries
  `<ROW_EDIT_A_REF>` until the rows' edit is merged.
- **E115.** Filled in:
  - the build `779f0e7` with its digests, its manifest and schema 9;
  - the state values, the region `0.07,0.33,0.93,0.97` with its basis, and the monitor at 0.50 m with W 0.44 m;
  - the Arcturus application's update setting and the pending update.
  The two camera checks do not run again unless condition 4 finds a change; the condition states the values to read.
- **Row L30** ("Card steps only (Recommended)"):
  - Part 0 step 10, the input reading, on the owner's click;
  - the line in Dialog 0 and every Dialog A;
  - the unmeant-input question in Dialog C;
  - the mismatch rule (rule (e));
  - the reading of a run ended by Stop;
  - a note in the L-D2 table at "That is all".
- **From the preparation card's amendments:**
  - the power rule, at 50 % on the charger;
  - the journal and the application read before each release;
  - a dialog asked again every five minutes, at most four times;
  - labels never shortened;
  - the reader `pgrep` after each camera step;
  - thumbsticks and audio in the briefings;
  - the monitor-off line in the text of the first dialog after L-D2;
  - no wait where nothing calls for one;
  - set-up and the input reading done with the headset off, before the sitting.
- **The placeholder table** became "Where the filled values come from".
- **The rehearsal** (`rehearsal.md`): every block ran as written at main 6268a6f. It changed the card in four ways:
  - the input listing's block was rewritten so that its exit lines say something;
  - B4's refusals (they vary on fake frames);
  - the solve's region as printed for the drafted region;
  - the L-D4, L-D5 and Stop run values of the second rehearsal.
- **Regenerated:** the notice pages file, in which only L-D2's second page changed (the neutral words), and the
  expected-output file. The patched extraction script is in this folder.
- **Rewritten:** `answers-for-frame-manager.md`.
