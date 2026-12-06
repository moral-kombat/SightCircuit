# Final text version of the acceptance sitting card: report

Text work only. Nothing was run, built, tested or rehearsed, nothing touched the headset, and no git command wrote
anything. Findings were checked against the sources in the scratchpad and the code and documents on main (ca02d42).

## Files

- `accard5/acceptance-sitting-card.md`: rewritten in place, 859 to 878 lines (the version before this pass is kept
  as `accard5/work/card-before-final.md`; the edit scripts are `accard5/work/apply1.py` and `apply2.py`).
- `accard5/change-log.md`: sections 6 to 9 added (every finding, its decision and its line; the new list of
  [ASSUMES] places; the conflicts; what was not applied); first-pass conflict 2 updated.
- `accard5/before-sending.md`: placeholders, each [ASSUMES Qn] with the other options, the Frame manager question and
  its replacement text, decision 12, the script and page digests, the rehearsal list (both regions), the row and
  work-order edits, what is deleted at issue.
- `accard5/answers-for-frame-manager.md`: the fourteen points in order, with the card's sections and lines.

## Findings applied

All 13 findings marked must_fix (9 literal, 4 sources) were applied, three of them in another place or form:
- L-M7: the check that the window can be read from the way the wearer faces is in Dialog B's new question "Facing".
  It cannot go in Dialog A or the break, because no window is open then.
- L-M2 and L-M4: the 10-minute limits count before a dialog goes up. The Frame manager cannot time out its own open
  dialog.
- S-M3: condition 7 is a gate filled at issue, without [ASSUMES Q2]. Q2 does not ask decision 12.

All 29 findings marked should_fix were applied. S-S2 says "wait for my answer" instead of "stop". The notes were
applied wherever they changed card text. The main changes:
- The passthrough rule reads "displayed step" (from the window's opening to its Close), with the journal guard read
  over the same span.
- When the journal shows one of the three ambiguous camera lines, the owner is asked whether the passthrough picture
  changed.
- Dialog B while Start is held is an exception that the Frame manager must confirm (`<FM_DIALOG_B_CONFIRMED>`).
- Rows L-D2/G8 and L-D4/L-D5 are tied to their edits (`<ROW_EDIT_L_D2_G8>`, `<ROW_EDIT_L_D4_L_D5>`).
- After a failed step, the Frame manager waits for my answer, and the Stop run stays last.
- A standby counts as the planned one at L-D4 only from 25 s after the release, and at L-D5 from 89 s.
- A removal before Start has its own dialog. Dialog D's third label now leads somewhere.
- Every truthful answer about the canary's monitor can now be given. The numbers are taken at the set-up, and a
  change in the room is not read as a change in the passthrough.
- The window's text "click Stop and tell the Frame manager" is covered.
- Input age is sent, not judged, when it is above 1,000 over the whole run.
- Shell variables are covered. The duration reads 75 to 95 minutes worn.
- Every Card over guide that applied to 357b45b only is tagged Q1.
- The Q9, Q5, Q1/Q12 and Q11 tags are complete.
- The appendix for monitor options C and T is complete. It includes the picture checksum on the device.

## Not applied, with reasons

- L-M7's question in Dialog A and in "The break": no window is open at either point. Applied in Dialog B instead.
- The 10-minute timeouts in L-M4 and L-M2 that count while a dialog is open: a dialog blocks the Frame manager.
- S-M3's [ASSUMES Q2] on condition 7: decision 12 is not Q2.
- Notes that needed no card change (L-N10; S-N3, N4, N6, N7, N9, N11).
- Items that are not card text, now in before-sending.md: L-N14 (send the patched script), S-N1 (delete the DRAFT
  paragraphs and the appendix at issue), S-N5 (row L28 must exist), S-N8 (route step 6's "only L-D3").

No finding was rejected as wrong. Two were wrong in a detail and were corrected as described above (L-M7's place, and
the dialog timeouts).

## Still open

1. **The Frame manager's answer on Dialog B during the hold.** This is a real conflict with its own rule of
   2026-12-06. The question and the text that replaces Dialog B are in before-sending.md, C2. Under Q9 option 3,
   "Clicks only", the replacement is impossible.
2. **Decision 12.** Q2 as drafted does not settle it. Either add the sentence to Q2 or ask decision 12 again.
3. **The owner's answers.** None of Q1 to Q13 is answered yet. Each mark can be applied by search, using section C
   of before-sending.md.
4. **The preparation sitting.** It provides the build, the two camera checks, the region (Part C) and the canary
   check (Part D). Then the placeholders are filled, including `<RESULT_CANARY_LINE>` and the canary's cue words at
   `<COMMIT>`.
5. **Row and work-order edits.** Rows L-D2/G8, rows L-D4/L-D5 (required), route step 6's sentence, row L28, and the
   scope rows for batch 7 to 9.
6. **The rehearsal at the final commit.** Every block, the four region blocks and the solved/refused hand-over for
   both `0.07,0.33,0.93,0.97` and `0.00,0.33,1.00,0.97`. Then the notice pages file and the expected-output file are
   regenerated.
7. **The files to ship.**
   - Script: `stoprun/final/extract/extract_sitting.py`, SHA-256 `302e7936…a6c8`. Not the `tcc/` copy
     `0630d902…702af`.
   - Patch digest: `2ce9e736…67af`.
   - Page: `3ef54b4f…ffa8`.
8. **Q13, "Fixed in the room".** Can the wearer read the L-D4 "Turn back" cues while turned away? Ask the Frame
   manager what E114's positions run shows.
9. **The duration.** 75 to 95 minutes is an estimate from the card's own numbers.
