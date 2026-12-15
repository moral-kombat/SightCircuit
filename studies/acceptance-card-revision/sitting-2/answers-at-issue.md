# Answers given at issue (2026-12-13), part of the sitting-2 card's issue

The card stays as issued (SHA-256 39123dbbf40139323ac81c8d1d3b9cb88c2fc613f6f422bb9559cc85f551521f at commit 374138e).
The Frame manager read it and raised these points; the coordinator answered them as part of the issue.

1. **The fan-control warning count.** On the Frame the line reads "fancontrol.py[1010]: Warning: C3 temperature of
   95.34 greater than max 95.00! Setting fan to max speed." The card's pattern `temperature [0-9.]* greater than max`
   does not match it (counted 0 from 11:58 to 12:05 on 2026-12-12, where 27 lines exist). Everywhere the card counts
   fan-control warnings (Part 0 step 11's second block, Dialog A's two-minute count and its fan-limit sentence,
   Part 0's ten-minute count, the per-step counts) the pattern is `grep -cE 'temperature (of )?[0-9.]+ greater than
   max'` (counted 27 on the same span), and the card's quotation of the line reads "C3 temperature of 95.64 greater
   than max 95.00".
2. **The session block** also prints Xwayland :1. Only Xwayland :0 is compared, as written; Xwayland :1 is reported
   only, and a change in it is told to the coordinator but is not a difference by itself.
3. **Dialog B** is accepted by the Frame manager for this card, with the readings it takes when it returns.

## Answer 4, given on 2026-12-15: Part 0 ahead of the sitting (to shorten the owner's time)

The owner asked to keep the sitting as short as it can be. Nothing on the card is dropped and no step, word,
dialog, watch or reading changes; only **when** Part 0 is done:

1. **Part 0 may be done ahead, on the same day as block 1** (the same boot): the readings of steps 1 to 4 and 6 to 9
   and the fixed search, Dialog 0, step 10 on the owner's click, step 11's reading and its request, and step 5's
   set-up by its dialog, in the card's order, then the Part 0 report. The owner may leave the monitor during the 15
   minutes the presenter lies untouched; the set-up dialog's "Done, as written" is clicked after the dry run's last
   presses, as written. The dialog asking for the headset is put up only when the owner says, by clicking a dialog,
   that they are ready for block 1 (see 3).
2. **Not ahead:** nothing is staged, no window is opened and no camera is opened before block 1's first word, as on
   the card.
3. **When the owner is ready for block 1**, one dialog, header "Block 1": "Ready to start the camera steps now? Before
   you put the headset on, please check: the monitor shows its black first screen, full screen; the presenter is on
   the table; the browser and any video on the headset are closed; the headset is on its charger." - "Ready: block 1
   now" / "Not now". On "Not now" stage nothing; put it up again when the owner writes that they are ready.
4. **On "Ready: block 1 now", read again before the dialog asking for the headset**: step 1 (state and the counts),
   step 9 (the process reading and the fixed search since the Part 0 reading), step 10's connected devices, and step
   11's two readings (the busiest processes, heat, load and the fan-control warnings, with the pattern of answer 1).
   Compare with the Part 0 values. Anything that differs is read exactly as the card reads a difference in Part 0
   (wait for the coordinator where the card says so); a browser or video process among the busiest processes: put
   step 11's request up again. Send these readings with the first step's report.
5. **If the day ends before block 1**, Part 0 is done again on the day the sitting is held.
