# Before the acceptance sitting's card is issued (for the coordinator; not part of the card)

**Superseded on 2026-12-08 by `issue-notes.md`.** Kept for the history of the first draft.

For `accard5/acceptance-sitting-card.md`, final text version, 878 lines, 2026-12-06. Line numbers are that file's;
find each place by its words if lines move. This replaces `tcc/acceptance-sitting-before-sending.md` (its items 2, 3,
4, 5, 7, 8 and 10 are overtaken by the owner's answers of 2026-12-06 and the Stop run; item 11 became Q2 and Part C).
Nothing here was run. Every item is to be done, confirmed or re-run before "This card is issued for the acceptance
sitting" is sent.

## A. Order of work

1. Put Q1 to Q13 to the owner (questions-batch-7.md), and decision 12 (item D1 below). Record the answers word for word.
2. Apply each answer: search the card for `[ASSUMES Qn]`; for the recommended answer delete the mark, for any other
   answer apply section C's changes. Search also for `[ASSUMES` at the end: none may remain.
3. Put the Frame manager question of item C2 (Dialog B during the hold) to the Frame manager, before issue.
4. Hold the preparation sitting (its own card) for what the recommended answers need: Part A (rebuild, Q1), Part B
   (the two camera checks, Q1), Part C (full-height positions run, Q2), Part D (the canary's monitor check, Q6).
5. Merge the work-order and row edits of section F.
6. Fill every placeholder (section B) from those results.
7. At the final commit, rehearse every block of section E (both regions where marked), regenerate the two files that
   go with the card, and compare.
8. Section G: what is deleted at issue, and the issuing message.

## B. Placeholders (the card's table, lines 821 to 845)

Filled by the coordinator at issue (none may remain):

| Placeholder | Lines | From | If Q1 is "Stay on today's build" |
| --- | --- | --- | --- |
| `<COMMIT>`, `<COMMIT_SHORT>` | 9, 31, 40, 61, 75, 209, 301, 305, 437, 463, 542, 606, 761, 813 | main with row L28's bridge fix merged, CI green on both architectures, as built in Part A | `357b45b67ee69d30ab491575d555455eddaaaf89`, `357b45b` |
| `<HELPER_SHA256>`, `<BRIDGE_SHA256>`, `<WATCHER_SHA256>` | 40, 67 | Part A's digests | full values from the 2026-12-03 report (`d92eebc8…37c7`, `f0d4ee72…d39f`, `ebacd7e9…2222`) |
| `<MANIFEST_SHA256>` | 40, 67 | Part A's new manifest | `62ca127f00534a021c4314f6dca32b9fb74289a1dab6831ea2c7f2b94aa18025` |
| `<VALIDATE_SCHEMA>` | 75 | `--validate` at `<COMMIT>` (9 on main now) | 8 |
| `<EXTRACT_SCRIPT_SHA256>` | 34, 103 | the shipped script (section D3) | the same |
| `<PREP_DATE>`, `<CHECKS_REF>` | 31, 40 | the preparation sitting's date; the evidence or report of its Part B | the checks of 2026-12-06 (E113) |
| `<BOOT_ID>` … `<COUNTS>` (eleven) | 32, 60 | the last state reading before issue (the preparation sitting's end) | as at 13:30:43 on 2026-12-06 (E114), table line 833 |
| `<REGION>` | 33, 339, 342, 415, 418, 441, 444, 469, 473 | Part C's rule as you confirmed it: `0.07,0.33,0.93,0.97` or `0.00,0.33,1.00,0.97` | as Q2 is answered |
| `<DECISION_12_DATE>` | 33, 35 | the owner's answer that settles decision 12 as option (1) (item D1) | the same |
| `<REHEARSAL_DATE>` | 33 | the date of section E's rehearsal with `<REGION>` | the same |
| `<ROW_EDIT_L_D4_L_D5>`, inner `<ROW_EDIT_A_REF>` | 35 | the merged row edit (F2); pending means the card is not issued | the same |
| `<Q9_DATE>` | 152 | Q9's answer | the same |
| `<FM_DIALOG_B_CONFIRMED>` | 156 | the Frame manager's answer to C2; without it apply C2's replacement and delete the placeholder | the same |
| `<BOTTLE>` | 45 | Q4 (a fact); default "about 7 cm wide and 22 cm tall" | the same |
| `<CANARY_SCREEN>`, `<CANARY_W_M>`, `<CANARY_DISTANCE_M>` | 36, 84, 315 | Q7 and Part D (the run that found the horses, or its repeat) | the same |
| `<ROW_EDIT_L_D2_G8>`, inner `<ROW_EDIT_REF>` | 303 | rows L-D2 and G8 on main at issue (F1): the "Done" or the "Pending" text of table line 841 | the same |
| `<RESULT_CANARY_LINE>` | 305 | the result page's canary line at `<COMMIT>` with N and M for its counts | "Picture only: N of M camera frames had a horse. Print held: N of M. Outside the picture's time: N." |
| `<CUE_WAIT_TEXT>`, `<CUE_SHOW_TEXT>`, `<PLAN_SENTENCE_TEXT>`, `<PRINT_QUESTION_TEXT>` | 305, 318, 361, 365-371 | the window's words at `<COMMIT>`, from the regenerated notice pages file and the rehearsal | the built words, table line 843 (and add to question 3 at 318: "These words mean pressing 'next' three times.") |

Filled by the Frame manager at the sitting: `<N>`, `<the step>`, `<STEP>` (the Stop run: `stop-run`), `SINCE`, the
`-2`/`-3` numbers, and the lower-case dialog slots.

## C. Every [ASSUMES Qn]: the question, and what changes under each other answer

The card is written for each "(Recommended)" option. Lines carrying each mark are listed in change-log.md section 7.

**Q1, Build** (recommended "Fix first, one rebuild"). Marks: 9, 31, 40, 60, 75, 94, 106, 209, 301, 305, 318, 359,
361, 363, 437, 463, 542, 606, 761; table 827-829, 832, 833, 842.
- Option 2 "Stay on today's build": fill the 357b45b column of the table (line 821 onward); in 40 delete the bold
  "as built ... in Part A" and use the parenthesis "(Should my message name 357b45b instead ...)" as the sentence; in
  31 condition 3 names the checks of 2026-12-06 at 357b45b (13:17:58 and 13:21:04 EST) and no Part B; in 75 keep only
  the 357b45b parenthesis; in 9, 209, 301, 437, 463, 761 "the guide at 357b45b" reads "the guide at the pin" and the
  bracket goes; 60's expected values are those of 13:30:43 on 2026-12-06 unless a later reading exists; 94 and 106
  drop "the preparation sitting's" for Part A/B (keep it for Parts C and D if those still run). Q11 and Q12 are then
  not asked: the notice pages stay as built (the export notice's "This helper saves nothing and writes no file"), the
  canary words are the built ones (table 843 and `<RESULT_CANARY_LINE>`'s 357b45b text), and question 3 at 318 gets
  the sentence that these words mean pressing "next" three times. The bridge flaw of row L28 stays possible: if a
  camera-box step fails that way, every counted run is repeated on the fixed build (SV7).

**Q2, Region** (recommended "Test full height first"). Marks: 33, 94, 106, 339, 415, 441, 469; table 834.
- Option 2 "Full height now": `<REGION>` = `0.00,0.33,1.00,0.97`; condition 5 (33): "as the owner chose on <date>"
  in place of "as the rule of ... Part C chose it", and "through the full height no run looked through the region's
  top and bottom edges before this sitting"; no Part C in 94/106.
- Option 3 "Keep the drafted part": `<REGION>` = `0.07,0.33,0.93,0.97`; condition 5 rests on E114 and the
  simulation only; drop the Part C clauses in 33, 94, 106; the `--same-region` remark at 469 can stay.
- Under every option the L-D5 briefing sentence (562, "hold the bottle where the alignment step's box was") stays:
  Q2's text promises it in every case.

**Q3, Row L27** (recommended "Unclear; next sitting settles"). Marks: 30, 248.
- Option 2 "Every pause was clear": condition 2 reads that the row closed on the owner's answer of <date> on E112's
  record; 248's "Row L27 is still open, so this run settles it" is deleted. Rule 1 of route step 6 (nothing after
  L-D3 unless the blank answer is `yes`) stays: it is the owner's accepted rule, independent of L27.
- Option 3 "Unclear; repeat the run": condition 2 names the repeat's record and result before this card is issued;
  if it did not show every pause clear, the card is not issued.

**Q4, Bottle** (a fact): fill `<BOTTLE>` (45). If "Tell you later", it must be told before issue.

**Q5, Hide monitor** (recommended "Black until you press"). Marks: 36, 44, 45, 46, 81, 169, 179, 281, 301, 309, 318,
323, 324, 339, 361, 363, 378, 389, 395, 401, 777.
- Option 2 "Covered until you uncover it" (C) and option 3 "Beside you until you turn" (T): apply the appendix
  (lines 847 to 878) place by place, including its list "Also, under C or T" (850-858); drop Part 0 step 5's page,
  keys and dry run; then delete the appendix. Under C the monitor stays lit after the run: the sentence at 318 and the
  Dialog C sentence at 179 already say a room change is not a passthrough change, and C's caution (868) is shown
  beside question 3. Under T the first bullet of "What the wearer needs ready" and Step 1's window-place sentences
  change (878).

**Q6, Check first** (recommended "Yes, check first"). Marks: 36, 81, 84, 94, 106, 309; table 840.
- Option 2 "No, go straight to the sitting": condition 8 drops "used at the check ... found the horses"; the screen
  and W come from Q7 and the owner's measurement at the set-up, the distance from the rule 0.65 to 0.9 times W
  (canary/final.md section 4(d), "Distance"); question 2 at 315 asks for the distance and width measured at the set-up
  and checks the distance against that rule ("between <0.65 W> and <0.9 W> m"), with the same two labels; 94 and 106
  drop Part D. The risk the owner accepts: a canary that finds no horse ends the camera steps that day.

**Q7, Screen** (a fact): fill `<CANARY_SCREEN>` (36, 84; table 840) and use it for W and the distance.

**Q8, Screens in view** (recommended "Face away from screens"). Marks: 47, 54, 176, 494, 534, 562, 600.
- Option 2 "Leave everything as it is": delete the facing-away sentences in 47 ("For L-D4 and L-D5 the wearer faces
  ..." to "... not a reason to hold the step"), 54 (the turn in the break), the bracketed notes in 494 and 562, and
  in 494 "When the screen tells you to turn your head away, turn toward a side where no screen is, if there is one"
  may stay; keep Dialog B's "Facing" question (176) as the Q13 check (its "away from screens" clause goes), and the
  release lines 534 and 600 keep "Yes, I can read it and see Stop".
- Option 3 "Move every screen away": 47 and 54 read that before L-D4 the owner turns away or moves every screen the
  cameras could see (with the headset off if needed, then Dialog A's question 3); Dialog A's question 2 at L-D4 and
  L-D5 also asks about switched-off screens in view; "Facing" stays.

**Q9, Your word** (recommended "Click or typed words"). Marks: 152, 157, 163, 172, 187, 201, 205, 275, 353, 429,
534, 600, 670, 804.
- Option 2 "Typed go-aheads only": the first word becomes the owner's typed words for "Go: open the <the step>
  window" and the second the typed "Ready, release Start" (Dialog A and B still put up, their "Go" and "Ready" labels
  removed and replaced by "type it in Other"); 152's sentence names typed go-aheads; answers to questions stay
  clicks or typed. Note that the second word then counts against the window's ten minutes (171's sentence stays).
  This option also fits item C2's replacement best.
- Option 3 "Clicks only": 152 and 157 say a typed message is not the owner's word or answer: put the same dialog up
  again with its labels; 187's "Typed words that name the passthrough ..." becomes: a typed message naming the
  passthrough, green or tracking still leads to a Ctrl-C if a window runs and stops staging, but the rule (b) end is
  taken on the owner's clicked answer to the Stop question put up again (the passthrough rule's stop itself is not
  softened: stage nothing until it is answered). Item C2's replacement is then impossible: Dialog B must stay, and
  the Frame manager must accept it.

**Q10, Arcturus app** (recommended "Go on after five minutes"). Marks: 159, 800.
- Option 2 "No more camera steps": Dialog 0 (159) says that after an opening between steps the camera steps move to
  a later sitting, which only the owner reopens, and L-D3 and the Stop run may still run; 800 reads the same.
- Option 3 "End the sitting": Dialog 0 says that an opening ends the sitting; 800 reads "rule (b)"; the Stop run
  does not run that day.

**Q11, Notice** (only if Q1 is "Fix first"; recommended "Names the lock file"). Marks: 359, 542, 606. Any option: the
notice pages file regenerated at `<COMMIT>` is authoritative; check that the openings quoted at 359, 435, 542 still
match it, or replace them with its words. Q11 has no other card text.

**Q12, Window words** (only if Q1 is "Fix first"; recommended "Yes, neutral words"). Marks: 305, 318, 359, 361, 363;
table 842, 843.
- Option 2 "No, keep the built words": fill the cue placeholders with the built words (table 843); add to question 3
  (318): "The window speaks of a printed picture; at this step holding up the printed picture means pressing 'next'
  three times, and the window's question is answered Yes if you pressed 'next' at least three times when it asked.";
  `<RESULT_CANARY_LINE>` is the built line with "Print held".

**Q13, Window** (a fact; no mark). The card checks on the day: the window-place question after L-D3 (281) for the
canary's seat, and Dialog B's "Facing" (176) at L-D4 and L-D5. Under "Fixed in the room" one thing is open (section
H, item 3): whether the wearer, turned away at L-D4's cues, can still read the "Turn back" cues. Under "Moved with my
head" "Facing" is harmless.

## C2. The Frame manager question (before issue)

Send to the Frame manager, with the card: "Your answer of 2026-12-06 says no dialog of yours should be open while a
window can be running. The card keeps one exception: Dialog B, open while the window holds Start off (before your
release nothing can be launched and the record stays unspent; on 2026-12-06 at 13:27:57 you took the release word
this way). While it is open you cannot act on a standby; when it returns you read the journal first. Do you accept
that exception? If not, the card replaces Dialog B as below." Fill `<FM_DIALOG_B_CONFIRMED>` with the time of a Yes.

If the answer is No (and Q9 is not "Clicks only"), replace the third bullet of "Words and answers by dialog" (156)
with: "**No dialog while a window can be running.** None is open from the window block until the run terminal's
prompt is back. Before the window opens, Dialog A shows Dialog B's text (what to do in the window, the ten minutes)
and, at L-D2, Dialog B's two questions; at L-D4 and L-D5 it tells the wearer: 'If you cannot read the window or see
Stop from where you face, type cannot read.' From the window's opening keep the look-only wait you keep after a
release; it returns on a chat message from the owner. The second word is the owner's typed message 'Ready, release
Start' (camera steps: 'Ready, release Start; no screen in view'; at L-D2 also 'monitor black; nothing pressed'). On
that message do what Dialog B's first label says. A message 'no window', 'ended', 'not now' or 'cannot read' is
Dialog B's second, third or fourth label or 'Facing's No'." Then delete Dialog B's dialog text at 171 to 176 (keep its
consequences as the meaning of those typed messages), the Dialog B exception in 49 and 804, and the placeholder row.
The rehearsal is unchanged (no block changes), but the Frame manager must see the revision before issue.

## D. Other open decisions and the files that go with the card

**D1. Decision 12.** Q2 as drafted does not ask it: the owner's question of 2026-12-06 ("(1) The written procedure"
/ "(2) The panel's footprint") was answered "Decide after larger-part run (Recommended)", and Q2 dropped the fourth
option "Panel's own area" of the region brief. Either add to Q2's text "All three keep the written procedure, option
(1) of your question of 6 December; the panel's own area (option (2)) is not offered", or ask decision 12 again as its
own question (recommended option (1)). Condition 7 (35) waits for the answer; under (2) the camera steps need another
card (hand-over, record check and canary all change).

**D2. The rows** (section F1, F2) before issue.

**D3. The extraction script.** Ship the patched script `stoprun/final/extract/extract_sitting.py`, SHA-256
`302e79366fcfe1aaae3b644fd38b0a2ac9042e97e1403df2284eb66c2b6da6c8` (the patch: `stoprun/final/extract_sitting.final.diff`,
SHA-256 `2ce9e736b35f8bbcfe362e48c85c3ed45d6c14bac7f7a31ee2bf1dc2567d67af`). Do not send the copy beside the draft in
`tcc/` (`0630d90244eb04209d03af5e667cd270159d29a64060c318077f57c9f42702af`, unpatched): Part 0 step 7 would fail.
Take the digest again after any later edit and put it in `<EXTRACT_SCRIPT_SHA256>` and in the expected-output file's
header. If the bridge fix of row L28 changes a report field the script reads, patch and rehearse again.

**D4. The canary page.** `canary-monitor.html`, SHA-256
`3ef54b4f3ae1dea3e17d298664189c98da8dd9222d6f18a39a07466d6df3ffa8` (line 82; checked against
`canary/page/canary-monitor.html`). The owner received it on 2026-12-06; if the page is changed again, the digest at
82 and in question 1 (311, shortened "3ef54b4f…ffa8") changes, and the owner gets the new file.

**D5. The two files sent with the card.** Regenerate at `<COMMIT>`: `acceptance-sitting-notice-pages.md` (with the
Stop run's page, the export notice under Q11, the canary words under Q12) and `acceptance-sitting-expected-output.md`
(with the patched script's digest, the L-D3 Stop example's section B5 and the Stop run's section; no doctored number,
the doctored solve's printf value masked).

## E. Blocks to rehearse at the final commit (cloud, fake runtime; not a Frame measurement)

Every command block changed in force because the build changes under Q1, so all of them, on `<COMMIT>`:
1. Part 0 step 2 (tree), step 3 (manifest and three binaries), step 4 (`--validate`: status, exit, schema, time),
   step 5 (`sha256sum` of the seed picture), step 6 (folder), step 7 (the digest check with the shipped script:
   `extract_sitting.py: OK`, `check exit 0`), step 8 (environment line), step 9's process reading (prints nothing in
   the cloud, as before). The journal block of step 9 (3) cannot be rehearsed: check by reading.
2. Step 1 (L-D3): staging, window, release, extraction; the "Read by the rule" lines and the result page text.
3. Step 2 (L-D2): staging, window with `REGION=` **for 0.07,0.33,0.93,0.97 and for 0.00,0.33,1.00,0.97**, release,
   extraction; capture the notice pages, the cue texts and the result page's canary line to fill the Step 2
   placeholders; the Ctrl-C-before-Start case (item 2: `camera_half_not_started`).
4. Step 3 (B4): staging; window **for both regions**; solver **for both regions** (refused on the fake frames; and the
   name-taken refusal); extraction with the four lines.
5. The hand-over **for both regions**: on a refused solve (`hand-over NOT set`, zeros) and on a doctored solved solve
   whose `given.region` is each candidate (`--same-region` true, including `0.000000,...` against `0.00,...`), the
   printf line in two shells, a shell without the block; the variable-less case of line 488 (the three blocks sent as
   one command).
6. Steps 4 and 5 (L-D4, L-D5): guarded staging and window with empty values (print nothing) and with the doctored
   solve **for both regions**; the record against the solve (seven lines true except the doctored recognition line);
   a refusal by a mismatched region; the planned standby scripted after the cue; an early standby (before 25 s / 89 s
   after the release) to see the Ctrl-C path the card now prescribes (`cancelled`/`signal`).
7. Step 6 (the Stop run): staging with `--max-seconds 70`, window, release, a press at the cue and one at about 0283,
   the `pgrep` line right after Close, extraction with the patched script (section B5, SV7 line). Rehearse again if
   L28's bridge fix is in the build (stop-run-block.md section 7 item 7).
8. "After the sitting": the SV7 line over all reports and records.
9. Not rehearsable in the cloud, check by reading: every dialog's size (at most four questions of two to four labels:
   Dialog A at L-D4/L-D5 has 3 questions, at B4 4; Dialog B at L-D2 3, at L-D4/L-D5 2; Dialog C's first 4; the Stop
   run's centre question four labels plus a typed fifth); the standby-stage reading and its 25 s / 89 s thresholds;
   the monitor page on the owner's device.

Any block that differs from the rehearsed one after this: say so in the issuing message or rehearse again.

## F. Work-order and row edits the card presumes (reviewed changes, merged before issue)

1. **Rows L-D2 and G8** (live-capture.md:918 and :1520) name the fixed monitor in place of "a printed copy held in
   view for the last 10 s", as scope row 216 requires; the camera HUD guide's canary text the same. If not merged, the
   card carries the "Pending" text of `<ROW_EDIT_L_D2_G8>` (a Card over guide).
2. **Rows L-D4 and L-D5** (:920, :921) in option (a)'s wording (decision 12, :709-711 and :729-730). Required: the card
   is not issued while pending.
3. **Route step 6's text** (:439): "Without the provider only L-D3 runs" becomes "only L-D3 and then the Stop run".
4. **Row L28** (the bridge fix) exists on main and is merged with CI green on both architectures before `<COMMIT>`
   is named (Q1; the table at 827 names it).
5. **Scope rows** for the batch 7 to 9 answers (Q1 to Q13) and for decision 12, and the work-order's current-work row
   for the acceptance sitting, written as it will read once merged, with the preparation sitting's evidence (Parts A
   to D) as `<CHECKS_REF>`.
6. The guide's "ten minutes ... as in the camera guide" (Card over guide at 204) and the other Card over guide marks
   stay as they are; recheck them against the guide at `<COMMIT>` (S-S1: at `<COMMIT>` the corrected guide is the
   pin's).

## G. At issue

- Delete the head paragraphs "DRAFT: placeholders" (5) and "DRAFT: assumptions" (7), the word "DRAFT" in the title,
  and the appendix (847 onward). Keep the placeholder table only if you want the Frame manager to see the sources;
  every cell must then be filled.
- No `[ASSUMES` and no `<UPPER_CASE>` placeholder left (the sitting-time ones of the table's last paragraph excepted).
- The issuing message: the words "This card is issued for the acceptance sitting"; decisions 9 and 12 with the
  owner's words and times; the owner's answers to Q1 to Q13 word for word with times; the region with its basis; the
  canary's screen, W and distance and Part D's finding; the rows' state; any rehearsal value that changed; that the
  Stop run counts toward no row and comes last (rule 6).
- Send with it: the shipped `extract_sitting.py`, the two regenerated files, and `answers-for-frame-manager.md`.
- In `answers-for-frame-manager.md`: point 2's sentence on Dialog B becomes the Frame manager's answer as given (or the replacement of C2), the "recommended to the owner" sentences of points 2, 6 and 10 become the owner's answers, and the line numbers are re-taken after the deletions above (the two DRAFT paragraphs shift every later line by four).

## H. Still open, for the coordinator

1. The Frame manager's answer to C2.
2. Decision 12 (D1).
3. Q13 "Fixed in the room": whether the L-D4 cues "Turn back to the bottle" can be read while turned away; E114's
   positions run (out-of-view and return cues followed) is the nearest record; ask the Frame manager what it shows.
4. The duration (75 to 95 minutes worn) is an estimate from the card's own numbers (literal check S4); the owner sees
   it in Dialog 0 and may choose a break.
