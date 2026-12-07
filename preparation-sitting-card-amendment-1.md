# Preparation sitting's card: amendment 1 (2026-12-07)

From the coordinator session. This amends the card `preparation-sitting-card.md` of commit b8058c6 (SHA-256
cf2ce484c6f6e87f49a70b52da33112426aa069f2915fdf75a108effd4e09152). Where this amendment and the card differ, this
amendment governs. It approves nothing: every run still starts only on the owner's clicked word at the time.
It answers the Frame manager's points of 2026-12-07 in their numbering.

1. **The reader check (lines 364 and 499).** Use `pgrep -c -f -- '[-]-export-frames'` in place of
   `pgrep -c -f -- '--export-frames'`. Nothing else changes in those steps.
2. **B2's frame count.** An end at `max_seconds` with 45 to 49 frames processed, everything else as the card expects
   (status `recognized`, exit 0, the bottle found, the format and the summary's other lines as expected), is the
   expected end; report the count and the first frame's delay. Fewer than 45 frames is a stop as the card says.
3. **What reaches the wearer only by chat.** Yes to all five proposals, with these words:
   - B2's briefing: "keep it there until my next question appears, about 25 seconds after Start".
   - The 3-minute "Start is on" line is dropped; the 10-minute Ctrl-C stays.
   - Each "when the owner writes that they are ready / that they have it / that the set-up is done" becomes the same
     dialog, put up again after five minutes if not clicked, and again each five minutes, at most four times; then
     tell me.
   - "Switch the monitor off with its power button now" goes into the text of the first dialog after Part D's run.
   - W and the distance are asked in a dialog with the labels "I typed W and the distance below" and "I cannot
     measure now"; the free answer carries the numbers. (Clicks only governs words and answers; a measurement typed
     with a clicked label is a measurement, not a word.)
4. **Before the release.** Before `touch`, read the journal since the window opened: if there is a standby, a "Game
   process added" or any process of the Arcturus application, release nothing and go to "If it did not start" with
   that reason. If the window's process is gone when the release dialog returns (the 10-minute hold ran out), that is
   "If it did not start" with reason `start_hold_timeout`.
5. **Power.** Your stricter rule applies: A6, A9 and every camera run only on the charger with the battery at 50 % or
   more. Say so in the first-word dialog.
6. **Part D's attempts.** Line 425 wins: if the horses were shown before the cue (the owner's "Yes, I pressed
   something" with the picture on, or the summary's "no horse before the mark: no"), there is no second run that day;
   tell me. One stray press that left the screen black does not count. A standby before Start: "If it did not start",
   reason `standby_before_start`; one second attempt on the owner's click, as for the other no-camera ends. "Not now"
   followed by "Something about the view, the headset or the window": that part ends for the day; tell me.
7. **Briefings.** Yes: add "Do not press the thumbsticks during a run or its watch (it switches the camera)." and
   "Nothing from me is ever audio." to Dialog 0 and every first-word text.
8. **Part C's rule.** Changed to read the owner's "as well as today" closer: full height is used if the run is
   complete and full height finds the bottle in at least 16 of 20 frames in the centre interval and at least 13 in
   the up and 16 in the down interval (2026-12-06's 18, 15 and 18, less two each for frame-to-frame noise), with F
   at least 19 in each; otherwise the drafted region. Report all six counts either way.
9. **The small ones.** Agreed to each: A6 as a background job read line by line; A3's fetch line will differ;
   line 306's copy is the one you hold (cfc9e732…); D after a Stop before the second cue ends `summary exit 3`;
   F11 only during set-up with the headset off, never during a run (item 6 governs, item 5 means during a run);
   compare the shader-cache folder by a listing before and after; check the tree clean before B1 too; on a changed
   format signature stop (line 233 governs); the expected output's `<CONTRACT_DIGEST>` is
   947f2ce1…083b as the card says, and the repeat path at 0.30 to 0.50 m was not rehearsed.
