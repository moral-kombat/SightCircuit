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
