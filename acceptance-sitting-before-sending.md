# Before the acceptance sitting's card is sent (for the coordinator; not part of the card)

Third revision with the coordinator's final edit, 2026-12-06. Line numbers were those of the card before the
final edit (523 lines); after it (524 lines) they are off by at most one below condition 8. Find each place by its
words.
Each item below is something the card leaves to you; the card itself only states it as a condition under "Before the
sitting can start" (lines 19 to 31) or, for the digest, as the one placeholder.

## What you settle, and where it touches the card

1. **The region: confirmed or replaced.** The card carries `REGION=0.07,0.33,0.93,0.97` with rotation 90 as
   provisional (condition 5, line 27). If it is replaced, the same value must change in all four blocks that set it:
   the L-D2 window (line 236), the B4 window (line 288), the solver block (line 314) and the hand-over block (line
   341), and in condition 5's sentence. The L-D2 "Card over guide" paragraph (line 217) names the guide's first-light
   region and needs no change. L-D4 and L-D5 stage from the solve's own region (`SOLVE_REGION`), so their blocks do not
   change; the hand-over's `--same-region` line compares the card's `REGION` with the solve's. Any change to a block
   means the blocks were not the ones rehearsed: say so to the Frame manager or have it rehearsed again.
2. **The script's digest for the one placeholder.** Part 0 step 7 (line 85) holds the literal text
   `SCRIPT_SHA256_FROM_THE_COORDINATOR`, the only occurrence in the card. The script as it stands,
   `accard3/extract_sitting.py`, has SHA-256
   `0630d90244eb04209d03af5e667cd270159d29a64060c318077f57c9f42702af` (the same digest is named in
   `acceptance-sitting-expected-output.md`). Any edit of the script changes it. Condition 6 (line 28) waits for it.
3. **How decision 11 was answered.** Until your message says how, L-D4's `frame_expired` clause is read under rule (e)
   and L-D5 is staged only after your answer: condition 7 (line 29), rule (e) (line 162), and the paragraph "The row's
   'and `frame_expired`' (decision 11)" in Step 4 (line 418). If the owner has ruled, your message says how the clause
   is read; the card already says the wait then falls away. L-D5's G10 deadline fields are "send, do not judge" either
   way (line 480).
4. **Whether the owner accepted route step 6's rule** that a failed step stops only the steps that depend on it:
   condition 8 (line 30) and rule (c) (line 158). Without that acceptance, any failed step means "stage nothing more
   and ask me".
5. **The order the owner accepted.** Condition 1 (line 23) asks for it in your reopening message. The card is written
   for L-D3, L-D2, B4, L-D4, L-D5 (title, Steps 1 to 5, rule (c)'s dependencies, "nothing after L-D3 runs unless" in
   condition 2 and rule (c)). If the owner keeps the order of 2026-11-28 (the canary first), the step order, condition
   2's L27 sentence and rule (c)'s last sentence need rewriting before the card is sent.
6. **The camera checks' results and the platform.** Condition 3 (line 25): the provider's socket present with the
   service listening, the probe's short run and the 10-second recognition check done on the platform as it is, with
   the results you name. Condition 4 (line 26): SteamOS build, SteamVR package, the Arcturus application's build and
   Mesa unchanged since those checks. Name the results and the platform's versions in your message. Without them only
   L-D3 runs.
7. **The words of the reopening message.** The card waits for exactly: "The owner has reopened the five steps of the
   acceptance sitting (L-D3, L-D2, B4, L-D4, L-D5)" (line 3, condition 1). Send those words verbatim, with the order
   the owner accepted, and only after the owner has said so in your session.
8. **Row L27's outcome.** Condition 2 (line 24): tell the Frame manager whether the pause observation ran and showed
   every pause clear; after any other outcome this card is not used.
9. **Decisions 1 and 9.** The pinned-revision paragraph (line 34) cites SV7 as a criterion of the proposed Stable
   version 1 and assumes the runs stay on 357b45b (decision 9). If the owner chose a newer build, the card is not
   usable as it stands (Part 0's digests, the helper and bridge digests, the manifest).
10. **Decision 12** (which of the solver's two solutions rows L-D4 and L-D5 name; on main since #179). The card
    stages L-D4 and L-D5 from the solve's `given` solution, and the canary looks through the same region.
    Condition 9 of the card: unless your message says the owner chose option (a), only L-D3 runs on this card. After option (b) (the footprint, `clipped`) the
    hand-over and the record check change, and the canary, which runs before B4, would look through another region
    than the displayed runs: a new card, a new rehearsal, a new review.
11. **The region, on evidence.** Through the provisional region (86% of the frame's width) the bottle is about three
    quarters of its first-light size for the detector (64% then; the crop is shrunk to a fixed size). A 30-second
    guided "positions" recognition run without display through the sitting's region is proposed to the owner with
    the camera checks (owner-dialog-batches, question 12). Confirm or replace the region on its result, and say in
    the message which run it rests on.

## Also before sending

- **The questions after Close** (line 128 onward): the final edit gave questions 1 and 3 the words asked of the
  guide in #177's last round ("During the run, apart from what the run itself showed, did the passthrough stay as it
  was (no freeze, black, grey, green, colour change or judder)?"; "Did the Arcturus input itself turn green at any
  time (the boxes' green outlines do not count)?"), with what does not count (the boxes, the canary's picture) and
  "ask again in the same words". BEFORE SENDING: compare all five questions, word for word, and the sentences around them (what does not
  count, asking again in the same words, question 4 only after the camera steps), with the guide on main
  once #177 is merged (docs/guides/camera-hud.md, "What the Frame manager asks the wearer after Close"); they must
  be identical, or the card says "Card over guide" with the reason.
- **A box off the bottle at L-D4** (rule (f)): the card now says "noted, not judged; L-D5 is not staged: tell me and
  wait for my answer". Be ready to answer on the day: if the owner has not accepted route step 6, their decision of
  2026-11-28 stands (the box's place is judged in L-D5), so L-D5 may go ahead on the owner's word; if they accepted
  it, B4 is repeated first under a new approval and a new record.
- **A retry after a Cancel or a hold that ran out** needs only the owner's two words unless the reason is about the
  view, the headset, the window or its text, or no reason is given, or the Frame manager cannot tell (the card says
  "Card over guide" there: the corrected guide sends every attempt that did not complete to the coordinator).
- **Part 0 waits for the reopening message** (the final edit's ruling): send the reopening words and the card
  together, or the words first.
- **The journal reading after each watch** (Part 0 step 9, line 94) is described, not given as a command: "as in your
  reading of 2026-12-06". The cloud has no journal to rehearse it on. If you want a command, it would have to be
  written from the Frame manager's own reading.
- The script's `frame_expired` note (lines 263-265) was corrected in the fix round; the digest in item 2 and the
  expected-output file (its lines 687 and 881) already reflect it. The final edit did not touch the script.
- The card's L-D4 paragraph on `frame_expired` no longer carries a "Card over guide" mark: #177's rounds corrected
  the guide, and the card's account is the work order's (decision 11 on main since #179). Check once more against
  the merged guide before sending.
- **The final edit was checked** by two independent readers (accard3/final-check-edit.md and
  final-check-literal.md: 4 must-fix and 17 should-fix, all in the coordinator's own prose) and their findings were
  applied in a second pass (accard3/final-edit-2.py). The 34 command blocks are byte for byte the rehearsed ones.
  A last look at the second pass (accard3/final-check-2.md) found one must-fix and three should-fix, applied as
  given; the card then stands as the reviewed draft.
- **Files to send with the card:** `extract_sitting.py` (the digest above), `acceptance-sitting-notice-pages.md`
  (unchanged from the second revision: every page of the third rehearsal is byte-identical to it) and
  `acceptance-sitting-expected-output.md` (regenerated from the third rehearsal; no doctored number in it; the
  doctored solve's printf check value is masked).
