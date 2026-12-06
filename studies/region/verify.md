# Verification of the offline B4 simulation (b4-simulation.md, .json, sim.py, run.py, analyze.py)

Cloud only. Nothing here ran on a headset or approves a step. Headset figures (E113, E114) are the Frame manager's
reports: user-reported, not verified from the cloud. Nothing in either checkout was changed.

Code was read at the checkout's main, which is 6589156 (#183). That is one documents-only commit after f10b15e:
`git diff --stat f10b15e HEAD -- sightcircuit tests` prints nothing.
`git diff --stat 357b45b HEAD` on alignment_solver.py, synthetic_targets.py, camera/region.py and hud/boxes.py also
prints nothing. Since 357b45b, camera_hud.py has changed only in the `prime` timing fields; `parse_alignment` is
untouched. My scripts are in `verify/`: `common.py`, `marker.py` (+ `marker.out`), `driver.py` (+ `sample.json`) and
`claims.py`, `claims2.py`, `claims3.py` (+ `.out`). I ran one process at a time, under nice 19, single-threaded.

## Verdict

**The machinery is right; the summary is not yet right.**
- The simulator calls the real solver, its coordinates are right, and the raw results reproduce exactly (300 of 300
  sampled cases, my own driver).
- The model's arithmetic checks by hand.
- But four summary statements go beyond, or against, the report's own tables (must_fix 1 to 4). Three of them bear on
  the region ranking.
- f and t are swept honestly in the headline tables. They are effectively fixed at f 0.9 in the L-D5 conclusions,
  which are then stated for all cases.
- The ranking also rests on an unweighted S × cy grid, and the summary does not say so. Its "A is best" holds for
  small S or cy 0.50. It does not hold, with the card's bottle, for S ≥ 0.94 (in the three f/t columns I checked) or for cy ≤ 0.44
  (f 0.9, t 30).

Usable for the coordinator after the corrections below. Not usable as written for a ranking of the regions.

## What I checked and found right

1. **Solver statements, file:line.** Every line cited in section 1 holds, except as noted below. That covers
   display_segments 208-293, segment_intact 296-311, recognition_frames 314-349, docstring 13-16, window 515-518,
   SETTLE/END 86-87, MIN_FRAMES 90 with its refusal at 521-522, early return 533-534, MAX_SPREAD 94 / 528-529,
   rotation 536-541, degenerate/mirrored 542-553, checks 562-574, SPACING_BOUND 113 (1.32 × SLACK 0.03 at 101) =
   0.0396, MIDDLE_BOUND 117 = 0.075, unbounded 588-589, clipped/given 590-609, caution 622-623, BOTTLE_ON_PANEL
   132-133, MAX_ANCHOR 145, Alignment limits boxes.py:53-54, turned boxes.py:116-131 (at 90: (u, v) -> (1 - v, u)),
   drop rules boxes.py:258-266, and TARGETS / TARGET_SIZE synthetic_targets.py:70-73 (target 56 by 160 px of 512 =
   7/64 by 20/64).
   - Recognition centre: whole frame, unturned, over the 960 box space. This is `marks.target_of` -> `cell_of`
     (sightcircuit/camera/marks.py:340-345, 366) over `view["mapping"].space` (camera_recognize.py:142, 159),
     rounded to 4 decimals.
   - The run's constants are the real ones: `sim.solver.__file__` is
     `<checkout>/sightcircuit/hud/alignment_solver.py`; SPACING_BOUND (0.0396, 0.0396), MIDDLE_BOUND
     (0.075, 0.075), MIN_FRAMES 5.
2. **Real solver, not a copy.** sim.py imports `sightcircuit.hud.alignment_solver`, and run.py calls
   `sim.solver.solve(DISPLAY, rec, rotation=90, region=raw)`. No `def solve` or bound constant exists anywhere in
   b4sim/. The L-D5 drawing uses the real `camera_boxes`, `region.Mapping` and `camera_hud.parse_alignment`. My
   driver shares only the solver with sim.py: its report builders, geometry and detection model are mine.
3. **Marker case** (marker.out). I built my own display report (24 segments, 4 s dwell, 3 s stops) and my own
   recognition report: footprint upright x 0.11 to 0.94, y 0.07 to 0.90 (S 0.83), 20 frames per segment, no region
   limit. The known alignment is fit x (a, b) = (−0.13253, 1.204819) and y (−0.084337, 1.204819), with given numbers
   for A of scale 0.771084 / 1.036145 and offset −0.210843 / 0.018072.
   - Correct transform (raw = (v, 1 − u)): **solved**, with exactly that fit, footprint (0.11, 0.07, 0.94, 0.90) and
     those given numbers.
   - Raw x mirrored: refused `fit_y_mirrored`. Raw y mirrored: `fit_x_mirrored`. Transposed: `fit_y_mirrored`.
   - Turned as for 270: `fit_x_mirrored, fit_y_mirrored, rotation_looks_a_half_turn_off`.
   - Unturned (0 instead of 90): `rotation_looks_a_quarter_turn_off`.
   - sim.py's own conventions (`upright_rect` = (1 − y1, x0, 1 − y0, x1); `raw_from_upright`) match this. Its
     solved cases' bias of about 0.003 against the true model (table 3.6) is consistent only with a correct
     orientation.
4. **Sample re-run** (driver.py, sample.json): 300 cases drawn at random (seed 20261206): 170 main, 80 barrel and 50
   cx. My found-frame count, solver status, refusal list and per-target frames are identical to the raw results in
   300 of 300. The checks' spacing and agreement also match to 6 decimals in the two spacing refusals. Table below.
5. **Hand arithmetic** (card bottle 7/22, cx 0.35, linear). h = 0.3125 S, w = h × 7/22, and thin = w / (upright width
   of the region) × 300.
   - **Solved in A**: S 0.94, cy 0.50, f 0.9, t 30, seed 0.
     - h 0.2938, w 0.0935.
     - Left box across 0.068 to 0.162 (A's side 0.03, margin 0.038). Right 0.538 to 0.632 (margin 0.038). Up down
       0.118 to 0.412 (A's top 0.07, margin 0.048). Down 0.588 to 0.882 (margin 0.048). Nothing is cut except
       under 4σ jitter.
     - Thin 0.0935/0.64 × 300 = 43.8 px; long 0.2938/0.86 × 300 = 102 px.
     - Raw: frames 19/10/10/10/9, solved. Spacing y by hand: middle mean 0.49785; ends 0.2716 and 0.7365 (scale
       0.9298), so (0.49785 − 0.50405)/0.9298 = −0.00667. Raw −0.006668.
   - **Refused for spacing in A**: S 1.10, cy 0.38, f 0.5, t 22, seed 0.
     - h 0.3438, w 0.1094. The up target is centred 0.105, its box −0.067 to 0.277. A's top 0.07 cuts it to 0.07 to
       0.277: 60 % visible (≥ f 0.5), so it is found. The cut centre is 0.173 against the true 0.105 (raw median
       0.18175 with jitter).
     - Down box 0.483 to 0.827, uncut (median 0.6568). Left box 0.020 to 0.130, cut at 0.03 (91 % visible).
     - Thin 51 px.
     - Spacing y: (0.37805 − (0.18175 + 0.6568)/2) / ((0.6568 − 0.18175)/0.5) = −0.04340, beyond 0.0396, so
       `targets_y_not_evenly_spaced`. Raw −0.04339.
   - **Refused for too few frames in A**: S 0.88, cy 0.38, f 0.9, t 26.
     - h 0.275, w 0.0875. Up centre 0.16, box 0.0225 to 0.2975. A's top 0.07 leaves 82.7 % < 90 %.
     - A frame is found only when the jitter moves the top to ≥ 0.0425, about +1σ: p ≈ 0.15, so 1 to 3 of about
       10 frames.
     - Thin 41 px.
     - Raw: up 3, 0 and 1 frames in seeds 0 to 2, all `target_up_too_few_frames`.
6. **Summary numbers that check out.**
   - Table 3.2 ranks: A best or tied in 17 of 32; FP 14; W1 7. Slim bottle: 13 + 1 tie.
   - The t 34 and lenient-t ranges.
   - 171 `not evenly spaced` main cases (check 70, A 24, y0.28 21, y0.23 20, B' 19, C' 17).
   - Caution `worst_case_x_over_bottle_size` on 7,593 of 7,593 solved runs.
   - Barrel: 93.6 % unchanged, x-bias median 0.0027 to 0.0047.
   - Table 3.1 cells (spot-checked: y0.23 S 0.88 card 35.5 px; FP S 1.10 36.5 px).
   - Jitter σ from E114's ranges / 3.47: 0.0086, 0.019, 5.4 %, 5.4 %.

## Findings

### must_fix

1. **"The right side does not bind at cx 0.35" is contradicted by the appendix.** It appears in Summary bullet 1 ("The
   left/right sides of A bind only if the panel's centre moves by 0.03 across") and in §5 ("The right side does not
   bind at cx 0.35").
   - At S 1.10, the left target's box reaches 0.020 against A's 0.03, and the right's 0.680 against 0.67. Each is
     cut by about 9 %.
   - The appendix map for card f 1.0 (t 26 and t 34) shows A at S 1.10 as `++++`, at every cy, cy 0.50 included.
   - In A main cases at S 1.10, the left or right target is among the short ones in 48 of 96 at f 1.0 and 16 of 96
     at f 0.9 (claims2.out). At f 0.75 or less, it is never.
   - Also, "no region refused B4 because the left or right target alone had too few frames" is false in 4 A cases.
   - Correction for bullet 1: "At cx 0.35, A's left and right sides cut the left and right targets by about 9 % at
     S 1.10. At f 1.0 that alone refuses B4 there (`++++` at every cy), and at f 0.9 it is one of the short targets
     in 16 of 96 cases. Below S 1.10, or at f 0.75 or less, the sides do not bind." Make the same correction in §5.
2. **The L-D5 conclusions were drawn at f 0.9 and stated for every case.** This fixes f quietly.
   - Summary: "These hold under every solved alignment and region"; "today's free down hold … is boxed in no case
     under A … (at most 43 %, and only in regions that reach the frame's bottom, at cy 0.38 to 0.44 …)".
   - §3.7: "If L-D5's 'straight ahead' lands at 0.50 to 0.55 down … no region boxes today's down hold."
   - §5: "L-D5's free down hold fails in every region if the panel's centre is at 0.50 or lower."
   - Over all f and t (claims2.out, claims3.out), the free down hold under A is boxed on the panel in 0 of 229 cases
     at f 1.0, 0 of 327 at f 0.9, 44 of 500 at f 0.75 (all at cy 0.38), and 370 of 552 at f 0.5. At f 0.5 that
     includes 140 of 144 at cy 0.50. The drawn errors are a median 0.077 and up to 0.23 of the panel: drawn, but
     off the bottle's true place.
   - "Every solved alignment and region" also fails for free left and mirrored right: they are boxed in 90 % of A's
     solved cases over all f and t, and 69 % in "check" at f 0.9, t 26 (the report's own table).
   - Correction: "At f 0.9 or more (the L-D5 tables), today's free down hold is never boxed through A. At f 0.5 it
     is drawn in most A cases up to cy 0.50, but 0.08 (median) to 0.23 of the panel away from the bottle's true
     place: a box L-D5 would call touching or off." Qualify "every solved alignment and region" with "at f 0.9, t 26
     and 30, the f/t shown". State that L-D5 was not tabulated at t 34. There, today's slim bottle in W1 is about 30
     px thick and every free hold fails, while A stays at about 37 px.
3. **FP is ranked as if it were available to the first B4.** The summary ranks FP first under lenient t ("FP solves
   83 to 100 %"; "FP is best in 14").
   - FP is the true footprint. It is unknown until B4 has run, so the first B4 cannot use it.
   - In a repeat it would be the measured footprint, with its error, which the simulation does not model.
   - Correction: add to the summary that "FP is not available to the first B4. It stands for a repeat under decision
     12 (b), with a perfectly known footprint." Rank the first-B4 candidates without FP. Then A is best or tied in
     20 of 32 combinations; W1 leads in most of the card bottle's lenient-t columns.
4. **The ranking depends on an unstated, uniform prior over S and cy.** The shares are averages over eight S values
   (two of them, 0.64 and 0.72, from the weakest hint) and four cy values, equally weighted. The summary calls this
   "the plausible range".
   - Restricted to the card's bottle (claims.out):

   | f/t | S ≥ 0.64 (report): A / W1 / FP | S ≥ 0.80: A / W1 / FP | S ≥ 0.94: A / W1 / FP |
   | --- | --- | --- | --- |
   | 1.0/26 | 51 / 71 / 83 | 35 / 78 / 78 | 17 / 67 / 67 |
   | 0.9/30 | 52 / 55 / 72 | 53 / 74 / 90 | 38 / 85 / 85 |
   | 0.75/34 | 65 / 50 / 42 | 86 / 67 / 56 | 79 / 100 / 83 |

   - By cy (card, f 0.9, t 30): A 21 / 50 / 83 / 54 % at cy 0.38 / 0.44 / 0.50 / 0.55; W1 33 / 62 / 62 / 62 %.
   - With the slim bottle at t ≥ 30, W1 and FP solve nothing and A leads at every S.
   - Correction: add to the summary that "The shares weight every S and cy equally. With the card's bottle, A's lead
     comes from small S (0.64 to 0.80) and from cy 0.50. At S 0.94 or more, W1 solves more than A in all three f/t
     shown, t 34 included (100 against 79 % at 0.75/34), and at cy 0.44 or less it does so at f 0.9, t 30. With
     today's slim bottle at t 30 or more, A leads at every S."

### should_fix

5. **"A refused B4 still measures S … within 0.004"** is the median absolute error, in a model with no holding
   offsets (p95 0.014, max 0.031; up-down median 0.032, max 0.19).
   - The solver itself assumes each target held within ±0.03 of the panel (SLACK, 101). Uniform offsets of that
     size alone give the left-right S an error with σ of about 0.05 S.
   - Say: "median 0.004 with targets held exactly on centre; under the solver's own ±0.03 holding assumption,
     expect about ±0.05 (1σ)."
6. **No holding offsets anywhere.** The solver's spacing and middle bounds are designed against ±0.03 holding offsets
   (113-117), and the simulation centres every bottle exactly.
   - So its spacing refusals come from cuts only. Its "not evenly spaced ≈ 1 %" and "bias stays small" are lower
     bounds.
   - Cuts plus offsets compound in the regions that cut (A family, check), not in W1, whole or FP. This can move A
     against W1 at f ≤ 0.75.
   - Add a variant with per-target offsets uniform in ±0.03 (one draw per target per seed), or state it in the
     summary's bias bullet.
7. **The inference "f near 0.75 is consistent with today's run" omits the width signal.**
   - E114's down boxes were 0.099 wide against 0.081 at the centre (E114 table, line 176): a ratio of 1.22.
   - If that is the bottle nearer, its full height was about 0.42, and the visible 0.252 is about 0.60, not 0.73.
     If it is the hand, the box is not the bottle's.
   - Say: "between about 0.6 and 0.75 visible, depending on whether the wider down boxes (0.099 against 0.081) mean
     a nearer bottle; one run, user-reported." §5's "f 0.75, which today's down place suggests" should carry the
     same qualifier.
8. **The thin-side test ignores cuts across.** `detect` tests t on the uncut width (sim.py:122). A box cut at the
   left or right side has a thinner visible side, so A's side cuts at S 1.04 to 1.10 are treated leniently. Use
   the visible width, or note it.
9. **Smaller overstatements.**
   - "within 0.024 (y) and 0.009 (x)" should read 0.0241 and 0.0090, linear only. Barrel at f ≥ 0.9 reaches
     0.0277 / 0.0108.
   - "within 0.03" from up-down is a median of 0.0324.
   - "the down target runs off … when cy is 0.55 and S is 1.04 or more": at f 1.0 from S 0.94 (`u2SS` → `uuS1`), and
     at f 0.9 in one seed at S 1.00.
   - "check is the worst for B4": at t 34 the whole frame is worse (0 %).
   - §3.5: W1 also loses 6 points at cx 0.32 (75 against 81), and A loses only 3 to 5 for the slim bottle at 1.0/26.
   - "FP fails at any t of 26 or more": it solves 2 to 8 % at t 26.
10. **Timing form.** The window form of B4, which the sitting uses (camera-hud.md 1583-1600), starts the camera "30 s
    from the first target", not at a Start click anywhere from 0 to 75 s. The verdicts' timing-only refusals (about
    5 % for the centre target at any cy) may therefore differ. State which form is modelled.
11. **Code revision.** The report says "main f10b15e". The checkout's main is 6589156, with no code difference. Say
    so.

### note

12. Citations: §1 gives `marks.py:340-345` without its path; it is `sightcircuit/camera/marks.py`. `region.py:146-163`
    is 147-163. The refused-by-checks reporting also includes the landing estimate (620-621).
13. Nothing reads as a headset result. The header says so, and E113/E114 figures are attributed. Table 3.1's "Today's
    smallest found was 34 to 36 px" would be better with "(E114, user-reported)".
14. The detector check (§4) was correctly skipped: no public bottle fixture exists in the checkout, and nothing was
    downloaded.

## What the simulation misses that could change the ranking

- **The priors on S, cy and cx** (must_fix 4).
  - cy is swept only from 0.38 (today's outlier centre hold) to 0.55, and it is taken from free holds. B4's panel
    is head-fixed at eye height (`y_m` 0). Nothing ties its picture position to where a hand holds a bottle
    "straight ahead".
  - A panel centre above 0.38 (cy < 0.38) loses A's up target at even smaller S and favours W1 or the whole frame.
  - cx beyond 0.32 to 0.38 penalises A only.
- **Holding offsets** (should_fix 6). They hit the cutting regions harder.
- **Hard thresholds.**
  - Recall is a step at f and at t. A graded recall curve would soften the cliffs that decide W1, C' and FP at
    small S (for example, FP with the slim bottle going from 58 % to 2 % between t 22 and 26). With MIN_FRAMES 5 of
    about 10, a 50 % recall often still solves.
  - The stretch's aspect distortion (A 1.34 : 1, W1 1.25, whole 1) and E103's whole-frame miss that was not
    explained by size are not modelled. Both count against the wide regions.
- **The sitting, not only B4.** The same region carries L-D4 and L-D5 at today's bottle size. At t 34, W1's free
  holds with today's bottle are about 30 px and fail, while A's are about 37 px. A ranking for the sitting favours A
  more than the B4-only headline at strict t.
- **Misses.** Misses are random at 2 % per frame. E114's misses came in runs at arrival (the patterns `00000…`,
  `11100…`), and head movement and the hand covering the bottle are absent. A slow arrival past the 1.5 s settle
  would cost every region equally, except where few frames remain, which is the cut targets in A.
- **FP for a repeat.** The measured footprint's error is not modelled (must_fix 3).

## My sample table (300 cases; driver.py vs b4-simulation.json)

All 300 cases are identical in found frames, status, refusals and per-target frames. The sample is 170 main, 80 barrel
and 50 cx.

| Region | cases | identical | solved ref/mine | some targets too few ref/mine | all five too few ref/mine | not evenly spaced ref/mine | frames found, sum ref/mine |
| --- | ---: | ---: | --- | --- | --- | --- | --- |
| A | 38 | 38 | 22/22 | 9/9 | 7/7 | 0/0 | 3037/3037 |
| check | 28 | 28 | 4/4 | 20/20 | 2/2 | 2/2 | 2259/2259 |
| y0.28 | 36 | 36 | 20/20 | 6/6 | 10/10 | 0/0 | 2525/2525 |
| y0.23 | 37 | 37 | 16/16 | 12/12 | 9/9 | 0/0 | 2560/2560 |
| B' | 34 | 34 | 13/13 | 6/6 | 15/15 | 0/0 | 1829/1829 |
| C' | 30 | 30 | 5/5 | 7/7 | 18/18 | 0/0 | 1066/1066 |
| W1 | 42 | 42 | 18/18 | 5/5 | 19/19 | 0/0 | 2305/2305 |
| whole | 19 | 19 | 4/4 | 0/0 | 15/15 | 0/0 | 435/435 |
| FP | 36 | 36 | 10/10 | 7/7 | 19/19 | 0/0 | 1421/1421 |

The two spacing refusals in the sample are both in "check", card/slim at cy 0.44, f 0.5, seed 1. Their spacing y is
−0.049179 and −0.040499 in both runs.

The agreement shows that the implementation does what the report says. It does not validate the modelling choices.
My driver follows the same random-draw protocol on purpose, so that it can compare case by case.
