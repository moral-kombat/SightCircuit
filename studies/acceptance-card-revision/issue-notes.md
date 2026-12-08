# Before the acceptance sitting's card is issued: what is left (2026-12-08; replaces before-sending.md)

For the coordinator; not part of the card. The card `acceptance-sitting-card.md` in this folder now carries every
answer of the owner (2026-12-06 to 2026-12-08), the preparation sitting's results (E115), row L30's card steps and
the preparation card's amendments where they carry over. It was rehearsed in the cloud on 2026-12-08 at main 6268a6f
(`rehearsal.md`), and the two files sent with it were regenerated from that rehearsal. No `[ASSUMES` mark is left.

## Left before issue

1. **Rows L-D4 and L-D5, decision 12, option (a).** The card is not issued while this edit is pending: decision 12 says
   the rows are edited before the runs they apply to. The edit is in the pull request that also records the owner's
   "Stop click" answer. Once it is merged, fill `<ROW_EDIT_A_REF>` in condition 7 with its merge commit and date, delete
   the paragraph "DRAFT: what is left before issue" and the word DRAFT in the title, and take the card's SHA-256 again.
2. **An independent review of this revision**, against the sources (the owner's answers, E115, the L30 study, the
   amendments) and against the rehearsal record.
3. **The Frame manager's acceptance of Dialog B for this card.** It accepted Dialog B on 2026-12-06 (about 22:39 UTC)
   for the preparation sitting's release dialog. The card says so and asks it to object before Part 0 if it does not
   accept it here. Ask it when the card is sent.
4. **The state just before the sitting.** If a read-only check (the Frame manager's at 06:48 and 18:48 EST, or
   condition 4's before Part 0 and the first first word) finds a change in the platform, the application's build or
   the camera service, the two camera checks come first, each on the owner's word, as the preparation sitting's Part B
   with its amendments 1 to 3; if both are as expected the sitting goes on with L-D3 to L-D5 as on the card (route step
   6), otherwise only L-D3 and then the run ended by Stop run, and a later sitting for the camera steps is reopened only
   by the owner (decision 3). Nothing in the card changes for that.

## Sent with the card

- `acceptance-sitting-card.md` (its SHA-256, taken again after item 1).
- `extract_sitting.py`, SHA-256 `302e79366fcfe1aaae3b644fd38b0a2ac9042e97e1403df2284eb66c2b6da6c8`. This is the Stop
  run's patched script: the card branch's `extract_sitting.py` with `studies/stop-run/extract_sitting.final.diff`
  applied. The unpatched copy at the branch root (`0630d902…702af`) is not sent.
- `acceptance-sitting-notice-pages.md` and `acceptance-sitting-expected-output.md`, both from this folder.
- `answers-for-frame-manager.md`.

The canary's page is the one the owner already has (`3ef54b4f…ffa8`, re-sent on 2026-12-07).

## The issuing message

It contains:
- the words "This card is issued for the acceptance sitting";
- the card's SHA-256;
- the attachments' digests;
- that the Stop run counts toward no row and comes last.

The owner's answers are in the card's head. The message does not repeat them, but it says where they are.

## Not done, and why

- **Not applied: the 45 to 49 frames rule of amendment 1, item 2.** It is about the 10-second check, which this card
  does not run. Condition 4 names it for the case in which the checks must run again.
- **Not rehearsed in the cloud:** the dialogs, the journal and the standby readings, Part 0 step 10's reading of
  settings, and the SDK helper (see `rehearsal.md`).
