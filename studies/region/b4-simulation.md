# B4 simulated offline with the real solver, through candidate camera regions

Cloud only. Nothing here ran on a headset or approves a step. It is a model run through the real solver
(`alignment_solver.solve`, the function behind `camera_hud --solve-alignment`), not a measurement. Where it cites
headset figures (E113, E114), they are the Frame manager's reports: user-reported, not verified from the cloud.
Code read on main f10b15e. `git diff --stat 357b45b main` on the solver, the targets, the region and the boxes
modules prints nothing, so the headset build behaves the same for this question. Documents are read from the
tree that main will shortly hold.

Files, all in `S/region/b4sim/`:
`sim.py` (the model, the reports and the L-D5 mapping), `run.py` (the sweep), `analyze.py` (these tables),
`b4-simulation.json` (raw results: 62,208 cases, 18,809 solver runs), `tables.json` (every table, including the
verdict maps in the appendix).

## Summary

- **What binds B4 is the vertical, not the right side.** At cx 0.35, no region refused B4 because the left or right
  target alone had too few frames. The refusals come from two things. The up target runs off the region's top
  (raw x0) when the panel's centre is high (cy 0.38 to 0.44) and S is large. The down target runs off the region's
  bottom (x1) when cy is 0.55 and S is 1.04 or more. Small S makes the bottle too thin for the detector. The
  left/right sides of A bind only if the panel's centre moves by 0.03 across (cx 0.32 or 0.38) and S is 1.0 or more
  (cx table).
- **The two unmeasured limits decide more than the region does.** With the card's bottle (7 by 22 cm):
  - under lenient limits (t 22 to 26), the true footprint (FP, decision 12 (b) used as B4's own region) solves 83 to
    100 % of the plausible range, W1 71 to 100 %, and A 51 to 97 %;
  - under t 34, the only thickness today's run shows found, A is best or within 7 points of the best (26 to 72 %),
    W1 falls to 33 to 50 % and FP to 26 to 42 %; the whole frame never solves.

  With the slimmer bottle (width to height 0.23, today's box), A is best in 13 of the 16 (f, t) combinations, and tied at zero in one more. At
  t 34 no region solves more than 22 % of the range. Under FP the slim bottle is about 22 to 26 px thick, so FP
  fails at any t of 26 or more.
- **Today's run gives some evidence on f, by inference.** E114's down-place boxes were 0.252 of the frame long
  against 0.345 at the centre and lay at the region's bottom side, yet 15 of 15 settled frames were found. If the
  bottle was as tall there, about 0.73 of it was visible, so f near 0.75 is consistent with today's run. f 0.5 is
  not shown. t below 34 is not shown either.
- **Region "check" (0.19,0.33,0.83,0.97) is the worst for B4** (0 to 58 % with the card's bottle). Its top and
  bottom cut the up and down targets at almost every S. It should not be B4's region.
- **Bias from cut boxes passes unnoticed, but stays small.** With f 0.9 or more, every solved case is within 0.024
  of the panel (y) and 0.009 (x) at the five places, in every region; this is jitter, not cuts. With f 0.75 the
  largest is 0.035 in the A family. With f 0.5 it reaches 0.044 in A: the up target cut at A's top gives a spacing
  of -0.038 against the bound 0.0396. In "check" it reaches 0.090, because both the up and the down target are cut,
  the cuts cancel in the spacing check, and the y scale is wrong by about 0.08. For comparison, the bottle on the
  panel is 0.099 wide and 0.31 tall.
- **L-D5.** These hold under every solved alignment and region:
  - the free centre, left, up and mirrored-right holds are boxed with errors of 0.003 to 0.011;
  - the right hold 0.10 farther is cut by A's right side and is never boxed in A or 0.07,0.28,0.93,0.97; it is boxed
    in 76 to 100 % of the wider regions;
  - today's free down hold (+0.42 below the centre hold) is boxed in no case under A. Its box runs past A's bottom,
    then past the frame's bottom, and its true place is at or below the panel's bottom edge, so it is cut or dropped
    `off_panel` whatever the region (at most 43 %, and only in regions that reach the frame's bottom, at cy 0.38 to
    0.44, with drawn errors of 0.03 to 0.09);
  - B4's own places are boxed in 100 % of solved cases under option (a), with errors of 0.007 or less.

  A card sentence that sends L-D5's side holds to B4's places turns the down and far-right failures into boxes
  (inference from the model; the owner's call).
- **A refused B4 still measures S.** In refused cases with left and right found, S from their medians is within
  0.004 (median; 0.026 under the barrel variant). From up and down (rarely both found when refused) it is within
  0.03.
- **Barrel distortion.** A mild barrel (5 % at the frame's side) leaves 93.6 % of verdicts unchanged. It
  slightly helps A, because it pulls the up target inward, and roughly doubles the x bias to a median of 0.005.
- **Caution in every solve.** Every solved case carries `worst_case_x_over_bottle_size`, a property of the
  solver's worst-case bound with these slacks. It does not fail the step, but the owner will see it on any solve.

## 1. The solver's inputs and checks, from the code

File:line refer to main f10b15e.

- **Display report** (`display_segments`, `alignment_solver.py:208-293`).
  - Required: `report_kind` `camera_hud_synthetic_targets`; `validation_only` false (or `accept_validation`);
    `status` `completed` or `stopped`; a `segments` block with `timebase` `host_clock_monotonic`, an anchor and
    events.
  - Each event carries `index`, `target` (the plan's: centre, left, right, up, down in turn), `box_fraction` equal
    to the target's own box, `planned_updates`/`updates`/`presented`, and `first_presented_ns` and
    `last_presented_ns`.
  - A segment counts when at most one update is missing and its span is on cadence (`segment_intact`, 296-311).
    Overlapping segments are skipped.
- **Recognition report** (`recognition_frames`, 314-349).
  - Required: `report_kind` `camera_recognition`; `guide.script` `targets`; `status` `recognized`; a timebase anchor
    within 2 s of the display's (`MAX_ANCHOR_DIFFERENCE_NS`, 145).
  - Per frame: `observed_ns` and `target.present`, with `target.centre_fraction`.
  - The centre is over the **whole frame as exported, unturned** (docstring 13-16), in the 960 by 960 box space
    (`marks.cell_of`, `marks.py:340-345`, of the box `region.Mapping.to_frame` returns, `region.py:146-163`, rounded
    to whole pixels, then to 4 decimals).
  - So the region enters the solver only through which frames have a box and where the box was cut. The solver turns
    each centre by `rotation` (`boxes.turned`, `boxes.py:116-131`: at 90, (u, v) -> (1 - v, u)).
- **Settled window** (515-518). A frame counts for a target when its `observed_ns` lies in
  [first + `SETTLE_SECONDS` 1.5 s, last - `END_SECONDS` 0.25 s] (86-87). Cycles pool.
  - With the documented run (`--seconds 110 --dwell-seconds 4 --stop-seconds 3`; 24 segments of 20 updates, last =
    first + 3.8 s; guide `camera-hud.md` lines 807-838, window form 1585-1600), the window is 1.5 to 3.55 s: 10 or 11
    frames at 5 Hz.
  - The camera run is 30 s from the Start click, with its reader ready within 4 s, so at least 26 s of frames: each
    target's window once, most twice.
- **Refusals, in order.**
  - Each target needs `MIN_FRAMES` 5 frames (90, refusal 521-522: `target_<name>_too_few_frames`) and a spread
    (median absolute deviation per upright axis) of at most `MAX_SPREAD` 0.05 (94; 528-529).
  - If any target is short, the solve returns at once (533-534), without a fit or a footprint.
  - Then the rotation checks (536-541; `ROTATION_MIN_DIRECT_RMS` 0.05, `ROTATION_EVIDENCE` 2), a degenerate fit (span
    under 0.02) or a mirrored one (542-553).
  - Then, per axis, the checks (562-574):
    - spacing, the middle's offset from the ends' midpoint in panel fractions, at most `SPACING_BOUND` 0.0396
      (113, = 1.32 × `SLACK` 0.03, 101);
    - middle agreement, at most `MIDDLE_BOUND` 0.075 (117);
    - and `worst_case_<axis>_unbounded` (588-589).
  - Then the clipped region (`region_too_small`, `alignment_outside_limits`: scales 0.25 to 4 and offsets ±1,
    `boxes.py:53-54`) and the given region (598-609).
- **What a refused solve still reports.**
  - If refused for too few frames: per target, the frames used, the median upright centre and the spread for every
    target that had 5 or more frames (519-532). No fit, footprint or alignment.
  - If refused by the checks: the fit, the residuals, the checks, the landing estimates, the footprint, the clipped
    and given alignments (590-609), with `status` `refused` and `for_scope_record` false (613-619).
- **The clipped solution** (590-603). The footprint is where panel 0 and 1 fall under the fitted lines, turned back
  to a raw region (`raw_region`, 380-385). Clipped to [0, 1], it is the region for which the alignment is neutral.
  Its alignment comes from `alignment_for` (392-410).
- **Caution** (622-623): `worst_case_<axis>_over_bottle_size` when the worst-case landing exceeds
  `BOTTLE_ON_PANEL` (0.0994, 0.3125; 132-133). It refuses nothing.
- **Panel drop rules** (`camera_boxes`, `boxes.py:258-266`): `outside_region` (a box centre outside the region) and
  `off_panel` (a mapped centre off the panel); a kept box is cut to the panel.
- **Report helpers reused.** The display report is the tests' `Pair` (`tests/test_synthetic_targets.py:329-372`),
  made with five cycles and cut to the documented 24 segments. Each recognition frame is `Pair.frame` (374-379).

## 2. The model

- **Footprint.** The panel (`head-fixed-box-panel-v1`, 512 by 512 px, 0.9 m by 0.9 m at 0.75 m; `contract.py:461-466`)
  is square, so its footprint in the upright picture is S by S, centred at (cx, cy).
  - Linear: panel (P, Q) -> (cx + S(P - 0.5), cy + S(Q - 0.5)).
  - Barrel variant: the linear point moved radially about the frame's centre, r -> r(1 - 0.2 r²), that is 5 % inward
    at the frame's side and 10 % at a corner.
- **Bottle box.** The target is 20/64 of the panel tall and centred on its place (`synthetic_targets.py:69-73`).
  - The bottle's box spans the target's image from top to bottom, so its height is 0.3125 S (linear).
  - Its width is height × 7/22 (the card's bottle) or × 0.23 (today's box: 199 by 850 camera px).
  - It is centred on the target, with no holding offset.
- **Jitter**, per frame, from E114's steady holds (each range over about 15 frames divided by 3.47, as for a normal):
  - centre: σ 0.009 across (up hold 0.286 to 0.316) and 0.019 down (up hold 0.218 to 0.284; an upper figure, since
    the up boxes sat near the region's top);
  - size: ±5 % σ on height and on width (heights 0.265 to 0.321, widths 0.074 to 0.089);
  - a random detector miss with probability 0.02 (59 of 60 steady frames found).

  These are kept in picture fractions at every S.
- **Timing.**
  - The display: the documented 110 s run.
  - The Start click: uniform from the first target to 75 s in. The reader is ready 1 to 4 s after it, and frames
    run at 5 Hz to 30 s after the click.
  - The arm stays at the previous target for the first 1.0 s of a segment, as in the tests' `Pair`; the solver's
    1.5 s settle excludes those frames. No bottle is in view in a stop.
  - Three seeds, with common random numbers: each seed is one wearer and camera run, shared by every geometry and
    region.
- **Region.** The detector sees only the crop, so a box is the bottle's box cut at the region's sides and at the
  frame's edges. It is reported as the cut box, in whole-frame raw 960 px.
  - (i) A frame is found only if at least a fraction f of the bottle's box lies inside the region.
  - (ii) The bottle's own thin side (its upright width, uncut) after the crop is stretched to 300 px across must be
    at least t px (table 3.1).
  - Plus the random miss.
- **Sweep.** S in {0.64, 0.72, 0.80, 0.88, 0.94, 1.00, 1.04, 1.10}, cy in {0.38, 0.44, 0.50, 0.55}, cx 0.35, eight
  named regions plus FP (the true footprint clipped to the frame, as B4's own region: the region a B4 repeat would
  use under decision 12 (b)), f in {1.0, 0.9, 0.75, 0.5}, t in {22, 26, 30, 34}, three seeds and two bottles.
  - Main set (linear, cx 0.35): 27,648 cases.
  - Barrel variant: the same grid.
  - cx 0.32 and 0.38: thinned to cy {0.44, 0.50}, f {1.0, 0.75} and t {26, 34}. This was dropped to keep the solver
    runs under the budget.
  - Cases with identical solver input share one run. Total: 62,208 cases, 18,809 solver runs.
  - The solver is called as the window calls it: `solve(display, recognition, rotation=90, region=<the run's
    region>)`.
- **L-D5.** Each solved alignment is applied in two ways:
  - (a) through B4's region with the solution's `given` alignment;
  - (b) through the solution's own clipped footprint with its `clipped` alignment.

  `camera_boxes` (the real mapping, with its drop rules) does the drawing. The bottle at each place is tested with
  the same f and t:
  - free holds: today's offsets from the centre hold, with today's box size (0.345 tall). The centre hold is assumed
    at the panel's centre;
  - B4 places: B4's own size.

  Error = drawn box centre minus the bottle's true panel position, in panel fractions.

## 3. Results

### 3.1 The bottle's thin side at the detector, px (card / slim), from the geometry alone

| Region (upright across width) | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A (0.64) | 30 / 22 | 34 / 24 | 37 / 27 | 41 / 30 | 44 / 32 | 47 / 34 | 48 / 35 | 51 / 37 |
| check (0.64) | 30 / 22 | 34 / 24 | 37 / 27 | 41 / 30 | 44 / 32 | 47 / 34 | 48 / 35 | 51 / 37 |
| y0.28 (0.69) | 28 / 20 | 31 / 22 | 35 / 25 | 38 / 28 | 41 / 29 | 43 / 31 | 45 / 33 | 48 / 34 |
| y0.23 (0.74) | 26 / 19 | 29 / 21 | 32 / 23 | 35 / 26 | 38 / 27 | 40 / 29 | 42 / 30 | 44 / 32 |
| B' (0.77) | 25 / 18 | 28 / 20 | 31 / 22 | 34 / 25 | 36 / 26 | 39 / 28 | 40 / 29 | 43 / 31 |
| C' (0.82) | 23 / 17 | 26 / 19 | 29 / 21 | 32 / 23 | 34 / 25 | 36 / 26 | 38 / 27 | 40 / 29 |
| W1 (0.80) | 24 / 17 | 27 / 19 | 30 / 22 | 33 / 24 | 35 / 25 | 37 / 27 | 39 / 28 | 41 / 30 |
| whole (1.00) | 19 / 14 | 21 / 16 | 24 / 17 | 26 / 19 | 28 / 20 | 30 / 22 | 31 / 22 | 33 / 24 |
| FP (clipped footprint width at cx 0.35) | 30 / 22 | 30 / 22 | 32 / 23 | 33 / 24 | 34 / 25 | 35 / 25 | 36 / 26 | 36 / 26 |

Today's smallest found was 34 to 36 px (single frames); medians 38 to 39.

### 3.2 Solved share of the plausible range, % (32 points of S × cy, 3 seeds each), by f/t

**Card's bottle (7 × 22 cm)**

| Region | 1.0/22 | 1.0/26 | 1.0/30 | 1.0/34 | 0.9/22 | 0.9/26 | 0.9/30 | 0.9/34 | 0.75/22 | 0.75/26 | 0.75/30 | 0.75/34 | 0.5/22 | 0.5/26 | 0.5/30 | 0.5/34 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 51 | 51 | 39 | 26 | 65 | 65 | 52 | 40 | 90 | 90 | 77 | 65 | 97 | 97 | 84 | 72 |
| check | 9 | 9 | 3 | 0 | 17 | 17 | 7 | 2 | 30 | 30 | 21 | 11 | 58 | 58 | 48 | 39 |
| y0.28 | 51 | 51 | 39 | 23 | 66 | 66 | 53 | 38 | 90 | 90 | 77 | 60 | 97 | 97 | 84 | 68 |
| y0.23 | 51 | 39 | 26 | 17 | 66 | 53 | 41 | 29 | 90 | 77 | 65 | 52 | 97 | 84 | 72 | 59 |
| B' | 61 | 49 | 36 | 22 | 74 | 61 | 49 | 31 | 90 | 77 | 65 | 44 | 97 | 84 | 72 | 51 |
| C' | 61 | 41 | 27 | 15 | 74 | 53 | 38 | 22 | 90 | 69 | 52 | 31 | 97 | 76 | 59 | 40 |
| W1 | 83 | 71 | 46 | 33 | 93 | 80 | 55 | 43 | 100 | 88 | 62 | 50 | 100 | 88 | 62 | 50 |
| whole | 58 | 42 | 12 | 0 | 68 | 51 | 19 | 0 | 75 | 58 | 25 | 0 | 75 | 58 | 25 | 0 |
| FP | 83 | 83 | 62 | 26 | 93 | 93 | 72 | 34 | 100 | 100 | 79 | 42 | 100 | 100 | 79 | 42 |

**Slim bottle (0.23)**

| Region | 1.0/22 | 1.0/26 | 1.0/30 | 1.0/34 | 0.9/22 | 0.9/26 | 0.9/30 | 0.9/34 | 0.75/22 | 0.75/26 | 0.75/30 | 0.75/34 | 0.5/22 | 0.5/26 | 0.5/30 | 0.5/34 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 39 | 26 | 7 | 0 | 53 | 41 | 20 | 6 | 77 | 65 | 40 | 19 | 84 | 72 | 47 | 22 |
| check | 3 | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 21 | 10 | 2 | 0 | 48 | 38 | 23 | 9 |
| y0.28 | 34 | 17 | 3 | 0 | 49 | 29 | 9 | 0 | 73 | 52 | 28 | 3 | 80 | 59 | 35 | 7 |
| y0.23 | 26 | 7 | 0 | 0 | 41 | 20 | 5 | 0 | 65 | 40 | 15 | 0 | 72 | 47 | 19 | 0 |
| B' | 33 | 17 | 0 | 0 | 46 | 25 | 4 | 0 | 60 | 35 | 6 | 0 | 68 | 43 | 7 | 0 |
| C' | 27 | 10 | 0 | 0 | 38 | 17 | 0 | 0 | 52 | 25 | 0 | 0 | 59 | 30 | 0 | 0 |
| W1 | 46 | 23 | 0 | 0 | 55 | 30 | 0 | 0 | 62 | 38 | 0 | 0 | 62 | 38 | 0 | 0 |
| whole | 9 | 0 | 0 | 0 | 16 | 0 | 0 | 0 | 21 | 0 | 0 | 0 | 21 | 0 | 0 | 0 |
| FP | 58 | 2 | 0 | 0 | 68 | 6 | 0 | 0 | 75 | 8 | 0 | 0 | 75 | 8 | 0 | 0 |

Across the 32 (bottle, f, t) combinations, A is best (or tied) in 17 and within 5 points of the best in 21. FP is
best in 14, and W1 in 7. The others are rarely near the best.

### 3.3 Verdict maps (selected; all 32 in the appendix)

Cell: four characters for cy 0.38, 0.44, 0.50, 0.55. `S` means solved in all three seeds; a digit means solved in
that many seeds. Otherwise the refusal that most seeds gave: a target letter (`u`, `d`, `l`, `r`, `c`) for that
target having too few frames, `+` for two to four targets too few, `*` for all five too few (the size limit), `E`
for not evenly spaced, `M` for middle disagree, `P` for spread.

**card7x22, f 0.9, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uu2d` |
| check | `uSSS` | `uuS2` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `dddd` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| C' | `****` | `1111` | `2SSS` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| W1 | `****` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `****` | `****` | `2222` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |

**card7x22, f 0.75, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `dddd` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `+ddd` | `uSSS` | `uuSS` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `****` | `****` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| C' | `****` | `****` | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| W1 | `****` | `****` | `dddd` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `dddd` | `SSSS` | `SSSS` |
| FP | `dddd` | `1111` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.75, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `****` | `++++` | `uuSS` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `****` | `2222` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `****` | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `****` | `****` | `****` | `1111` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| C' | `****` | `****` | `****` | `****` | `d111` | `uSSS` | `uSSS` | `uSSS` |
| W1 | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| FP | `****` | `****` | `****` | `++++` | `1111` | `SSSS` | `SSSS` | `SSSS` |

**slim0.23, f 0.9, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| check | `****` | `****` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `****` | `****` | `****` | `++++` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `****` | `****` | `****` | `****` | `u222` | `uuSS` | `uuSS` | `uuSS` |
| C' | `****` | `****` | `****` | `****` | `++++` | `uu22` | `uuSS` | `uuSS` |
| W1 | `****` | `****` | `****` | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `++++` | `++++` | `++++` | `u222` |

**slim0.23, f 0.75, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `****` | `****` | `****` | `++++` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `****` | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `++++` | `u222` | `u2SS` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `u222` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

### 3.4 Where each region fails, % of all main cases (all f, t, S, cy, seeds)

**Card's bottle**

| Region | solved | up/down too few | left/right too few | mixed too few | all five too few | not evenly spaced | middle disagree | spread |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 66 | 23 | 0 | 7 | 3 | 1 | 0 | 0 |
| check | 23 | 64 | 0 | 7 | 3 | 3 | 0 | 0 |
| y0.28 | 65 | 20 | 0 | 4 | 9 | 1 | 0 | 0 |
| y0.23 | 57 | 22 | 0 | 9 | 10 | 1 | 0 | 0 |
| B' | 60 | 19 | 0 | 3 | 17 | 1 | 0 | 0 |
| C' | 53 | 19 | 0 | 5 | 22 | 1 | 0 | 0 |
| W1 | 69 | 8 | 0 | 4 | 19 | 0 | 0 | 0 |
| whole | 35 | 6 | 0 | 8 | 50 | 0 | 0 | 0 |
| FP | 74 | 10 | 0 | 6 | 9 | 0 | 0 | 0 |

**Slim bottle**

| Region | solved | up/down too few | left/right too few | mixed too few | all five too few | not evenly spaced | middle disagree | spread |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 39 | 23 | 0 | 6 | 31 | 1 | 0 | 0 |
| check | 10 | 50 | 0 | 7 | 31 | 2 | 0 | 0 |
| y0.28 | 30 | 18 | 0 | 9 | 43 | 1 | 0 | 0 |
| y0.23 | 22 | 15 | 0 | 8 | 54 | 1 | 0 | 0 |
| B' | 22 | 9 | 0 | 7 | 61 | 0 | 0 | 0 |
| C' | 16 | 7 | 0 | 8 | 68 | 0 | 0 | 0 |
| W1 | 22 | 5 | 0 | 7 | 66 | 0 | 0 | 0 |
| whole | 4 | 2 | 0 | 3 | 91 | 0 | 0 | 0 |
| FP | 19 | 6 | 0 | 11 | 64 | 0 | 0 | 0 |

Which target is short, by the panel's centre height (card's bottle; % of cases with that target refused for too
few frames):

| Region | cy | up too few | down too few | left too few | right too few | centre too few |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | 0.38 | 50 | 7 | 9 | 7 | 5 |
| A | 0.44 | 27 | 7 | 9 | 7 | 5 |
| A | 0.5 | 8 | 12 | 9 | 7 | 5 |
| A | 0.55 | 4 | 27 | 9 | 7 | 5 |
| check | 0.38 | 96 | 9 | 9 | 7 | 5 |
| check | 0.44 | 77 | 24 | 9 | 7 | 5 |
| check | 0.5 | 50 | 48 | 9 | 7 | 5 |
| check | 0.55 | 31 | 66 | 9 | 7 | 5 |
| y0.28 | 0.38 | 55 | 9 | 12 | 9 | 10 |
| y0.28 | 0.44 | 32 | 9 | 12 | 9 | 10 |
| y0.28 | 0.5 | 14 | 15 | 12 | 9 | 10 |
| y0.28 | 0.55 | 9 | 29 | 12 | 9 | 10 |
| y0.23 | 0.38 | 59 | 18 | 20 | 12 | 14 |
| y0.23 | 0.44 | 36 | 18 | 20 | 12 | 14 |
| y0.23 | 0.5 | 18 | 23 | 20 | 12 | 14 |
| y0.23 | 0.55 | 14 | 38 | 20 | 12 | 14 |
| B' | 0.38 | 64 | 20 | 20 | 18 | 19 |
| B' | 0.44 | 42 | 20 | 20 | 18 | 19 |
| B' | 0.5 | 23 | 20 | 20 | 18 | 19 |
| B' | 0.55 | 19 | 22 | 20 | 18 | 19 |
| C' | 0.38 | 66 | 27 | 27 | 23 | 25 |
| C' | 0.44 | 46 | 27 | 27 | 23 | 25 |
| C' | 0.5 | 27 | 27 | 27 | 23 | 25 |
| C' | 0.55 | 23 | 29 | 27 | 23 | 25 |
| W1 | 0.38 | 39 | 24 | 23 | 20 | 21 |
| W1 | 0.44 | 23 | 24 | 23 | 20 | 21 |
| W1 | 0.5 | 20 | 24 | 23 | 20 | 21 |
| W1 | 0.55 | 20 | 26 | 23 | 20 | 21 |
| whole | 0.38 | 67 | 58 | 58 | 51 | 54 |
| whole | 0.44 | 55 | 58 | 58 | 51 | 54 |
| whole | 0.5 | 52 | 58 | 58 | 51 | 54 |
| whole | 0.55 | 52 | 60 | 58 | 51 | 54 |
| FP | 0.38 | 30 | 17 | 16 | 9 | 14 |
| FP | 0.44 | 14 | 17 | 16 | 9 | 14 |
| FP | 0.5 | 10 | 17 | 16 | 9 | 14 |
| FP | 0.55 | 10 | 19 | 16 | 9 | 14 |

In summary:
- A loses the up target at cy 0.38 from S 0.88, and at S 0.80 in some seeds (f 0.9 or more; from S 1.00 at f 0.75), and at cy 0.44 from
  S 1.00 (f 0.9).
- A loses the down target at cy 0.55 from S 1.04 (f 0.9 or more).
- W1 and the whole frame lose the up target only once it leaves the frame's top (cy 0.38, S 1.04 or more).
- `not evenly spaced` occurs in 171 main cases: 70 in "check", 17 to 24 in each of A, 0.07,0.28,0.93,0.97,
  0.07,0.23,0.93,0.97, B' and C', and none in W1, the whole frame or FP. These are cases where one end target was
  cut enough to move its centre past the spacing bound while still found.

### 3.5 cx 0.32 and 0.38 (subset; cy 0.44 and 0.50; solved %)

| Bottle | f/t | Region | cx 0.32 | cx 0.35 | cx 0.38 |
| --- | --- | --- | ---: | ---: | ---: |
| card7x22 | 1.0/26 | A | 54 | 62 | 54 |
| card7x22 | 1.0/26 | check | 12 | 12 | 12 |
| card7x22 | 1.0/26 | y0.28 | 54 | 62 | 62 |
| card7x22 | 1.0/26 | y0.23 | 42 | 50 | 50 |
| card7x22 | 1.0/26 | B' | 52 | 52 | 52 |
| card7x22 | 1.0/26 | C' | 44 | 44 | 44 |
| card7x22 | 1.0/26 | W1 | 75 | 81 | 81 |
| card7x22 | 1.0/26 | whole | 46 | 52 | 52 |
| card7x22 | 1.0/26 | FP | 88 | 94 | 94 |
| card7x22 | 1.0/34 | A | 29 | 38 | 29 |
| card7x22 | 1.0/34 | check | 0 | 0 | 0 |
| card7x22 | 1.0/34 | y0.28 | 25 | 33 | 33 |
| card7x22 | 1.0/34 | y0.23 | 17 | 25 | 25 |
| card7x22 | 1.0/34 | B' | 21 | 21 | 21 |
| card7x22 | 1.0/34 | C' | 12 | 12 | 12 |
| card7x22 | 1.0/34 | W1 | 38 | 44 | 44 |
| card7x22 | 1.0/34 | whole | 0 | 0 | 0 |
| card7x22 | 1.0/34 | FP | 46 | 35 | 15 |
| card7x22 | 0.75/26 | A | 88 | 100 | 88 |
| card7x22 | 0.75/26 | check | 42 | 42 | 42 |
| card7x22 | 0.75/26 | y0.28 | 88 | 100 | 100 |
| card7x22 | 0.75/26 | y0.23 | 75 | 88 | 88 |
| card7x22 | 0.75/26 | B' | 88 | 88 | 88 |
| card7x22 | 0.75/26 | C' | 79 | 79 | 79 |
| card7x22 | 0.75/26 | W1 | 88 | 88 | 88 |
| card7x22 | 0.75/26 | whole | 58 | 58 | 58 |
| card7x22 | 0.75/26 | FP | 100 | 100 | 100 |
| card7x22 | 0.75/34 | A | 62 | 75 | 62 |
| card7x22 | 0.75/34 | check | 17 | 17 | 17 |
| card7x22 | 0.75/34 | y0.28 | 58 | 71 | 71 |
| card7x22 | 0.75/34 | y0.23 | 50 | 62 | 62 |
| card7x22 | 0.75/34 | B' | 54 | 54 | 54 |
| card7x22 | 0.75/34 | C' | 42 | 42 | 42 |
| card7x22 | 0.75/34 | W1 | 50 | 50 | 50 |
| card7x22 | 0.75/34 | whole | 0 | 0 | 0 |
| card7x22 | 0.75/34 | FP | 58 | 42 | 21 |
| slim0.23 | 1.0/26 | A | 35 | 38 | 33 |
| slim0.23 | 1.0/26 | check | 0 | 0 | 0 |
| slim0.23 | 1.0/26 | y0.28 | 23 | 25 | 25 |
| slim0.23 | 1.0/26 | y0.23 | 12 | 15 | 15 |
| slim0.23 | 1.0/26 | B' | 15 | 15 | 15 |
| slim0.23 | 1.0/26 | C' | 8 | 8 | 8 |
| slim0.23 | 1.0/26 | W1 | 31 | 31 | 31 |
| slim0.23 | 1.0/26 | whole | 0 | 0 | 0 |
| slim0.23 | 1.0/26 | FP | 21 | 4 | 0 |
| slim0.23 | 1.0/34 | A | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | check | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | y0.28 | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | y0.23 | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | B' | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | C' | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | W1 | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | whole | 0 | 0 | 0 |
| slim0.23 | 1.0/34 | FP | 0 | 0 | 0 |
| slim0.23 | 0.75/26 | A | 67 | 75 | 67 |
| slim0.23 | 0.75/26 | check | 17 | 17 | 17 |
| slim0.23 | 0.75/26 | y0.28 | 54 | 62 | 62 |
| slim0.23 | 0.75/26 | y0.23 | 42 | 50 | 50 |
| slim0.23 | 0.75/26 | B' | 46 | 46 | 46 |
| slim0.23 | 0.75/26 | C' | 33 | 33 | 33 |
| slim0.23 | 0.75/26 | W1 | 38 | 38 | 38 |
| slim0.23 | 0.75/26 | whole | 0 | 0 | 0 |
| slim0.23 | 0.75/26 | FP | 29 | 8 | 0 |
| slim0.23 | 0.75/34 | A | 17 | 25 | 17 |
| slim0.23 | 0.75/34 | check | 0 | 0 | 0 |
| slim0.23 | 0.75/34 | y0.28 | 0 | 6 | 6 |
| slim0.23 | 0.75/34 | y0.23 | 0 | 0 | 0 |
| slim0.23 | 0.75/34 | B' | 0 | 0 | 0 |
| slim0.23 | 0.75/34 | C' | 0 | 0 | 0 |
| slim0.23 | 0.75/34 | W1 | 0 | 0 | 0 |
| slim0.23 | 0.75/34 | whole | 0 | 0 | 0 |
| slim0.23 | 0.75/34 | FP | 0 | 0 | 0 |

A is the only region that loses cells when the panel's centre moves across by 0.03 in either direction (by 8 to 13
points), because its upright left (0.03) and right (0.67) sides bind the left and right targets at S 1.04 to 1.10.
The regions that share A's left side, and the whole frame, lose a few points at cx 0.32 only. FP
gets worse at cx 0.38 for t 34 because the clipped footprint grows wider and the bottle thinner.

### 3.6 Bias of solved cases against the true model (panel fractions; max over the centre and four target places)

**Linear**

| Region | f | solved cases | x: median / p95 / max | y: median / p95 / max | centre x / y max | solved with any place off > 0.03 | > 0.05 |
| --- | --- | ---: | --- | --- | --- | ---: | ---: |
| A | 1.0 | 229 | 0.0027 / 0.0045 / 0.0086 | 0.0089 / 0.0207 / 0.0231 | 0.0049 / 0.0096 | 0.0 % | 0.0 % |
| A | 0.9 | 327 | 0.0027 / 0.0049 / 0.0087 | 0.0101 / 0.0204 / 0.0231 | 0.0048 / 0.0107 | 0.0 % | 0.0 % |
| A | 0.75 | 500 | 0.0026 / 0.0059 / 0.0082 | 0.0116 / 0.0260 / 0.0333 | 0.0046 / 0.0170 | 1.4 % | 0.0 % |
| A | 0.5 | 552 | 0.0025 / 0.0055 / 0.0082 | 0.0122 / 0.0313 / 0.0436 | 0.0046 / 0.0181 | 6.9 % | 0.0 % |
| check | 1.0 | 24 | 0.0039 / 0.0045 / 0.0086 | 0.0101 / 0.0229 / 0.0229 | 0.0049 / 0.0083 | 0.0 % | 0.0 % |
| check | 0.9 | 50 | 0.0033 / 0.0050 / 0.0084 | 0.0123 / 0.0204 / 0.0229 | 0.0048 / 0.0124 | 0.0 % | 0.0 % |
| check | 0.75 | 121 | 0.0034 / 0.0049 / 0.0087 | 0.0189 / 0.0495 / 0.0504 | 0.0051 / 0.0160 | 16.5 % | 0.8 % |
| check | 0.5 | 308 | 0.0025 / 0.0049 / 0.0082 | 0.0375 / 0.0835 / 0.0901 | 0.0046 / 0.0210 | 61.4 % | 37.0 % |
| y0.28 | 1.0 | 209 | 0.0027 / 0.0045 / 0.0089 | 0.0088 / 0.0204 / 0.0241 | 0.0047 / 0.0100 | 0.0 % | 0.0 % |
| y0.28 | 0.9 | 297 | 0.0027 / 0.0046 / 0.0089 | 0.0102 / 0.0204 / 0.0241 | 0.0047 / 0.0105 | 0.0 % | 0.0 % |
| y0.28 | 0.75 | 454 | 0.0025 / 0.0042 / 0.0089 | 0.0116 / 0.0260 / 0.0333 | 0.0047 / 0.0163 | 1.5 % | 0.0 % |
| y0.28 | 0.5 | 507 | 0.0024 / 0.0038 / 0.0089 | 0.0123 / 0.0313 / 0.0432 | 0.0047 / 0.0180 | 7.1 % | 0.0 % |
| y0.23 | 1.0 | 159 | 0.0027 / 0.0045 / 0.0069 | 0.0083 / 0.0204 / 0.0231 | 0.0040 / 0.0096 | 0.0 % | 0.0 % |
| y0.23 | 0.9 | 244 | 0.0027 / 0.0046 / 0.0067 | 0.0100 / 0.0194 / 0.0231 | 0.0038 / 0.0113 | 0.0 % | 0.0 % |
| y0.23 | 0.75 | 386 | 0.0025 / 0.0042 / 0.0067 | 0.0115 / 0.0265 / 0.0333 | 0.0038 / 0.0170 | 1.6 % | 0.0 % |
| y0.23 | 0.5 | 432 | 0.0024 / 0.0040 / 0.0067 | 0.0123 / 0.0313 / 0.0432 | 0.0038 / 0.0186 | 7.6 % | 0.0 % |
| B' | 1.0 | 210 | 0.0025 / 0.0049 / 0.0085 | 0.0088 / 0.0198 / 0.0231 | 0.0049 / 0.0103 | 0.0 % | 0.0 % |
| B' | 0.9 | 279 | 0.0025 / 0.0045 / 0.0083 | 0.0088 / 0.0191 / 0.0231 | 0.0046 / 0.0105 | 0.0 % | 0.0 % |
| B' | 0.75 | 362 | 0.0025 / 0.0042 / 0.0080 | 0.0109 / 0.0280 / 0.0347 | 0.0044 / 0.0169 | 1.7 % | 0.0 % |
| B' | 0.5 | 405 | 0.0024 / 0.0040 / 0.0080 | 0.0116 / 0.0314 / 0.0432 | 0.0044 / 0.0184 | 7.9 % | 0.0 % |
| C' | 1.0 | 174 | 0.0024 / 0.0046 / 0.0063 | 0.0088 / 0.0186 / 0.0241 | 0.0037 / 0.0096 | 0.0 % | 0.0 % |
| C' | 0.9 | 231 | 0.0025 / 0.0046 / 0.0065 | 0.0088 / 0.0183 / 0.0241 | 0.0037 / 0.0105 | 0.0 % | 0.0 % |
| C' | 0.75 | 306 | 0.0024 / 0.0046 / 0.0065 | 0.0104 / 0.0260 / 0.0333 | 0.0037 / 0.0163 | 1.3 % | 0.0 % |
| C' | 0.5 | 347 | 0.0023 / 0.0046 / 0.0063 | 0.0118 / 0.0369 / 0.0432 | 0.0036 / 0.0180 | 8.6 % | 0.0 % |
| W1 | 1.0 | 290 | 0.0025 / 0.0056 / 0.0090 | 0.0084 / 0.0186 / 0.0233 | 0.0050 / 0.0084 | 0.0 % | 0.0 % |
| W1 | 0.9 | 342 | 0.0025 / 0.0055 / 0.0090 | 0.0087 / 0.0183 / 0.0233 | 0.0050 / 0.0098 | 0.0 % | 0.0 % |
| W1 | 0.75 | 384 | 0.0024 / 0.0055 / 0.0090 | 0.0093 / 0.0187 / 0.0263 | 0.0050 / 0.0115 | 0.0 % | 0.0 % |
| W1 | 0.5 | 384 | 0.0024 / 0.0055 / 0.0090 | 0.0093 / 0.0186 / 0.0256 | 0.0050 / 0.0105 | 0.0 % | 0.0 % |
| whole | 1.0 | 117 | 0.0024 / 0.0060 / 0.0069 | 0.0084 / 0.0180 / 0.0188 | 0.0040 / 0.0079 | 0.0 % | 0.0 % |
| whole | 0.9 | 147 | 0.0024 / 0.0060 / 0.0069 | 0.0084 / 0.0175 / 0.0188 | 0.0040 / 0.0097 | 0.0 % | 0.0 % |
| whole | 0.75 | 172 | 0.0024 / 0.0057 / 0.0069 | 0.0093 / 0.0188 / 0.0263 | 0.0040 / 0.0120 | 0.0 % | 0.0 % |
| whole | 0.5 | 172 | 0.0024 / 0.0054 / 0.0069 | 0.0092 / 0.0186 / 0.0256 | 0.0040 / 0.0110 | 0.0 % | 0.0 % |
| FP | 1.0 | 303 | 0.0025 / 0.0054 / 0.0068 | 0.0089 / 0.0206 / 0.0231 | 0.0040 / 0.0081 | 0.0 % | 0.0 % |
| FP | 0.9 | 351 | 0.0025 / 0.0052 / 0.0067 | 0.0091 / 0.0204 / 0.0231 | 0.0038 / 0.0100 | 0.0 % | 0.0 % |
| FP | 0.75 | 388 | 0.0025 / 0.0052 / 0.0067 | 0.0096 / 0.0207 / 0.0267 | 0.0038 / 0.0121 | 0.0 % | 0.0 % |
| FP | 0.5 | 388 | 0.0024 / 0.0052 / 0.0067 | 0.0096 / 0.0207 / 0.0267 | 0.0038 / 0.0111 | 0.0 % | 0.0 % |

**Barrel variant**

| Region | f | solved cases | x: median / p95 / max | y: median / p95 / max | centre x / y max | solved with any place off > 0.03 | > 0.05 |
| --- | --- | ---: | --- | --- | --- | ---: | ---: |
| A | 1.0 | 279 | 0.0047 / 0.0089 / 0.0103 | 0.0081 / 0.0194 / 0.0224 | 0.0046 / 0.0134 | 0.0 % | 0.0 % |
| A | 0.9 | 380 | 0.0047 / 0.0087 / 0.0103 | 0.0073 / 0.0193 / 0.0224 | 0.0046 / 0.0128 | 0.0 % | 0.0 % |
| A | 0.75 | 498 | 0.0048 / 0.0073 / 0.0103 | 0.0097 / 0.0245 / 0.0330 | 0.0051 / 0.0194 | 1.4 % | 0.0 % |
| A | 0.5 | 551 | 0.0049 / 0.0069 / 0.0103 | 0.0103 / 0.0307 / 0.0411 | 0.0051 / 0.0194 | 5.4 % | 0.0 % |
| check | 1.0 | 26 | 0.0037 / 0.0098 / 0.0104 | 0.0116 / 0.0240 / 0.0240 | 0.0036 / 0.0103 | 0.0 % | 0.0 % |
| check | 0.9 | 57 | 0.0046 / 0.0098 / 0.0102 | 0.0090 / 0.0217 / 0.0222 | 0.0038 / 0.0122 | 0.0 % | 0.0 % |
| check | 0.75 | 135 | 0.0046 / 0.0093 / 0.0102 | 0.0189 / 0.0421 / 0.0425 | 0.0040 / 0.0148 | 23.7 % | 0.0 % |
| check | 0.5 | 317 | 0.0048 / 0.0071 / 0.0102 | 0.0343 / 0.0775 / 0.0814 | 0.0046 / 0.0202 | 57.4 % | 32.2 % |
| y0.28 | 1.0 | 246 | 0.0047 / 0.0074 / 0.0108 | 0.0081 / 0.0189 / 0.0277 | 0.0043 / 0.0129 | 0.0 % | 0.0 % |
| y0.28 | 0.9 | 331 | 0.0047 / 0.0073 / 0.0108 | 0.0080 / 0.0193 / 0.0277 | 0.0048 / 0.0122 | 0.0 % | 0.0 % |
| y0.28 | 0.75 | 438 | 0.0048 / 0.0070 / 0.0108 | 0.0097 / 0.0245 / 0.0323 | 0.0048 / 0.0194 | 1.4 % | 0.0 % |
| y0.28 | 0.5 | 485 | 0.0048 / 0.0066 / 0.0108 | 0.0103 / 0.0307 / 0.0419 | 0.0048 / 0.0194 | 5.4 % | 0.0 % |
| y0.23 | 1.0 | 199 | 0.0047 / 0.0071 / 0.0102 | 0.0083 / 0.0189 / 0.0224 | 0.0043 / 0.0134 | 0.0 % | 0.0 % |
| y0.23 | 0.9 | 286 | 0.0047 / 0.0065 / 0.0102 | 0.0080 / 0.0192 / 0.0224 | 0.0047 / 0.0122 | 0.0 % | 0.0 % |
| y0.23 | 0.75 | 377 | 0.0048 / 0.0063 / 0.0102 | 0.0096 / 0.0245 / 0.0331 | 0.0050 / 0.0194 | 1.6 % | 0.0 % |
| y0.23 | 0.5 | 420 | 0.0048 / 0.0063 / 0.0102 | 0.0103 / 0.0307 / 0.0411 | 0.0047 / 0.0194 | 5.7 % | 0.0 % |
| B' | 1.0 | 229 | 0.0047 / 0.0086 / 0.0107 | 0.0075 / 0.0168 / 0.0224 | 0.0046 / 0.0129 | 0.0 % | 0.0 % |
| B' | 0.9 | 277 | 0.0048 / 0.0083 / 0.0107 | 0.0074 / 0.0192 / 0.0236 | 0.0057 / 0.0122 | 0.0 % | 0.0 % |
| B' | 0.75 | 338 | 0.0048 / 0.0083 / 0.0107 | 0.0095 / 0.0245 / 0.0323 | 0.0050 / 0.0194 | 1.5 % | 0.0 % |
| B' | 0.5 | 381 | 0.0048 / 0.0080 / 0.0107 | 0.0098 / 0.0307 / 0.0411 | 0.0050 / 0.0194 | 5.8 % | 0.0 % |
| C' | 1.0 | 195 | 0.0047 / 0.0083 / 0.0094 | 0.0075 / 0.0168 / 0.0277 | 0.0051 / 0.0129 | 0.0 % | 0.0 % |
| C' | 0.9 | 235 | 0.0048 / 0.0083 / 0.0094 | 0.0074 / 0.0185 / 0.0277 | 0.0051 / 0.0125 | 0.0 % | 0.0 % |
| C' | 0.75 | 293 | 0.0048 / 0.0083 / 0.0098 | 0.0094 / 0.0245 / 0.0323 | 0.0051 / 0.0194 | 1.4 % | 0.0 % |
| C' | 0.5 | 331 | 0.0048 / 0.0083 / 0.0098 | 0.0097 / 0.0307 / 0.0411 | 0.0051 / 0.0194 | 6.0 % | 0.0 % |
| W1 | 1.0 | 307 | 0.0048 / 0.0063 / 0.0104 | 0.0071 / 0.0167 / 0.0228 | 0.0047 / 0.0118 | 0.0 % | 0.0 % |
| W1 | 0.9 | 336 | 0.0048 / 0.0063 / 0.0104 | 0.0072 / 0.0180 / 0.0228 | 0.0047 / 0.0114 | 0.0 % | 0.0 % |
| W1 | 0.75 | 349 | 0.0048 / 0.0063 / 0.0104 | 0.0074 / 0.0168 / 0.0228 | 0.0047 / 0.0118 | 0.0 % | 0.0 % |
| W1 | 0.5 | 349 | 0.0048 / 0.0063 / 0.0104 | 0.0074 / 0.0168 / 0.0228 | 0.0047 / 0.0118 | 0.0 % | 0.0 % |
| whole | 1.0 | 119 | 0.0048 / 0.0061 / 0.0086 | 0.0071 / 0.0147 / 0.0202 | 0.0047 / 0.0118 | 0.0 % | 0.0 % |
| whole | 0.9 | 131 | 0.0048 / 0.0060 / 0.0086 | 0.0071 / 0.0148 / 0.0202 | 0.0047 / 0.0114 | 0.0 % | 0.0 % |
| whole | 0.75 | 139 | 0.0049 / 0.0061 / 0.0086 | 0.0073 / 0.0148 / 0.0202 | 0.0047 / 0.0118 | 0.0 % | 0.0 % |
| whole | 0.5 | 139 | 0.0049 / 0.0061 / 0.0086 | 0.0073 / 0.0148 / 0.0202 | 0.0047 / 0.0118 | 0.0 % | 0.0 % |
| FP | 1.0 | 328 | 0.0048 / 0.0084 / 0.0103 | 0.0073 / 0.0192 / 0.0231 | 0.0057 / 0.0118 | 0.0 % | 0.0 % |
| FP | 0.9 | 349 | 0.0048 / 0.0083 / 0.0103 | 0.0073 / 0.0192 / 0.0231 | 0.0050 / 0.0114 | 0.0 % | 0.0 % |
| FP | 0.75 | 359 | 0.0048 / 0.0083 / 0.0103 | 0.0074 / 0.0192 / 0.0231 | 0.0050 / 0.0118 | 0.0 % | 0.0 % |
| FP | 0.5 | 359 | 0.0048 / 0.0083 / 0.0103 | 0.0074 / 0.0192 / 0.0231 | 0.0050 / 0.0118 | 0.0 % | 0.0 % |

The largest unnoticed biases (main set):

| Bottle | Region | S | cy | f | t | seed | spacing x / y (bound 0.0396) | centre | left | right | up | down |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| card7x22 | check | 1.1 | 0.55 | 0.5 | 22 | 0 | -0.0033 / +0.0170 | +0.001, +0.009 | -0.003, +0.009 | +0.005, +0.009 | +0.001, -0.072 | +0.001, +0.090 |
| slim0.23 | check | 1.1 | 0.55 | 0.5 | 22 | 0 | -0.0044 / +0.0170 | +0.000, +0.009 | +0.002, +0.009 | -0.002, +0.009 | +0.000, -0.072 | +0.000, +0.090 |
| slim0.23 | check | 1.1 | 0.55 | 0.5 | 34 | 0 | -0.0041 / +0.0170 | +0.000, +0.009 | +0.002, +0.009 | -0.002, +0.009 | +0.000, -0.072 | +0.000, +0.090 |
| card7x22 | check | 1.1 | 0.5 | 0.5 | 22 | 0 | -0.0026 / -0.0138 | +0.000, -0.003 | -0.003, -0.003 | +0.004, -0.003 | +0.000, -0.084 | +0.000, +0.077 |
| slim0.23 | check | 1.1 | 0.5 | 0.5 | 22 | 0 | -0.0037 / -0.0138 | -0.000, -0.003 | +0.002, -0.003 | -0.002, -0.003 | -0.000, -0.084 | -0.000, +0.077 |
| slim0.23 | check | 1.1 | 0.5 | 0.5 | 34 | 0 | -0.0033 / -0.0138 | -0.000, -0.003 | +0.002, -0.003 | -0.002, -0.003 | -0.000, -0.084 | -0.000, +0.077 |
| slim0.23 | check | 1.1 | 0.5 | 0.5 | 34 | 2 | +0.0007 / -0.0125 | +0.003, -0.001 | +0.004, -0.001 | +0.001, -0.001 | +0.003, -0.076 | +0.003, +0.073 |
| card7x22 | check | 1.1 | 0.5 | 0.5 | 22 | 2 | -0.0020 / -0.0129 | +0.002, -0.001 | -0.002, -0.001 | +0.006, -0.001 | +0.002, -0.076 | +0.002, +0.073 |
| slim0.23 | check | 1.1 | 0.5 | 0.5 | 22 | 2 | -0.0009 / -0.0129 | +0.002, -0.001 | +0.002, -0.001 | +0.002, -0.001 | +0.002, -0.076 | +0.002, +0.073 |
| card7x22 | check | 1.04 | 0.55 | 0.5 | 22 | 0 | -0.0042 / +0.0169 | -0.000, +0.009 | +0.002, +0.009 | -0.002, +0.009 | -0.000, -0.057 | -0.000, +0.075 |
| slim0.23 | check | 1.04 | 0.55 | 0.5 | 22 | 0 | -0.0041 / +0.0169 | -0.000, +0.009 | +0.002, +0.009 | -0.002, +0.009 | -0.000, -0.057 | -0.000, +0.075 |
| slim0.23 | check | 1.04 | 0.55 | 0.5 | 34 | 2 | -0.0022 / +0.0129 | +0.002, +0.013 | -0.000, +0.013 | +0.004, +0.013 | +0.002, -0.049 | +0.002, +0.074 |

In region A, the largest:

| Bottle | Region | S | cy | f | t | seed | spacing x / y (bound 0.0396) | centre | left | right | up | down |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slim0.23 | A | 1.04 | 0.38 | 0.5 | 34 | 0 | -0.0035 / -0.0384 | -0.001, -0.011 | +0.002, -0.011 | -0.003, -0.011 | -0.001, -0.044 | -0.001, +0.021 |
| card7x22 | A | 1.04 | 0.38 | 0.5 | 22 | 0 | -0.0041 / -0.0383 | -0.000, -0.013 | +0.002, -0.013 | -0.002, -0.013 | -0.000, -0.043 | -0.000, +0.017 |
| card7x22 | A | 1.0 | 0.38 | 0.5 | 22 | 0 | -0.0041 / -0.0347 | -0.000, -0.011 | +0.002, -0.011 | -0.002, -0.011 | -0.000, -0.039 | -0.000, +0.016 |

Reading:
- A cut end target pulls its median inward. The fit then stretches that axis, and a bottle truly at the end is drawn
  farther out (up: negative y error; down: positive).
- One cut end shows in the spacing check, and with f 0.5 in A it passes just under the bound (-0.038) with a 0.044
  error at the up place.
- Two cut ends (up and down in "check") cancel in the spacing check and pass with up to 0.09 of error in y.
- With f 0.9 or more, no solved case anywhere exceeds 0.024 (y) or 0.009 (x): what passes is jitter.
- solved main cases: |spacing y| median 0.0065, max 0.0395, share above 0.03: 2.8 %.

### 3.7 L-D5's places under each solved alignment

Cell: the share of solved cases in which the place is found (f and t) and drawn on the panel, %; the median drawn-box
error (max of x and y) among those; and, in brackets, the two commonest reasons when not:
- `cut`: inside fraction below f;
- `sma`: below t;
- `off`: `off_panel`;
- `not`: wholly outside the region.

**L-D5, card7x22, f 0.9, t 26, option (a): the B4 region and its given alignment** (cell: share of solved cases boxed on the panel, %; then the median drawn-box error, max of x and y, panel fractions; n = solved cases)

| B4 region (n) | free C | free L | free R (mirror) | free R (+0.10) | free U | free D | B4 C | B4 L | B4 R | B4 U | B4 D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (62) | 100 / 0.003 | 100 / 0.010 | 100 / 0.009 | 0 (cut) | 100 / 0.004 | 0 (cut,off) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.006 | 100 / 0.007 |
| check (16) | 100 / 0.004 | 69 / 0.011 (cut) | 69 / 0.010 (cut) | 0 (cut) | 81 / 0.005 (cut) | 0 (cut,off) | 100 / 0.004 | 100 / 0.005 | 100 / 0.004 | 100 / 0.006 | 100 / 0.007 |
| y0.28 (63) | 100 / 0.003 | 100 / 0.010 | 100 / 0.007 | 0 (cut,off) | 100 / 0.004 | 0 (cut,off) | 100 / 0.003 | 100 / 0.004 | 100 / 0.003 | 100 / 0.006 | 100 / 0.007 |
| y0.23 (51) | 100 / 0.003 | 100 / 0.009 | 100 / 0.005 | 76 / 0.009 (off) | 100 / 0.003 | 0 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.006 |
| B' (59) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 80 / 0.009 (off) | 100 / 0.003 | 14 / 0.089 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| C' (51) | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 | 92 / 0.005 (off) | 100 / 0.003 | 16 / 0.089 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| W1 (77) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 84 / 0.005 (off) | 100 / 0.003 | 34 / 0.067 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.007 |
| whole (49) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.004 | 100 / 0.002 | 43 / 0.055 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| FP (89) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 60 / 0.004 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.004 | 100 / 0.003 | 100 / 0.006 | 100 / 0.007 |

**L-D5, card7x22, f 0.9, t 26, option (b): the solution’s clipped footprint and its alignment** (cell: share of solved cases boxed on the panel, %; then the median drawn-box error, max of x and y, panel fractions; n = solved cases)

| B4 region (n) | free C | free L | free R (mirror) | free R (+0.10) | free U | free D | B4 C | B4 L | B4 R | B4 U | B4 D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (62) | 100 / 0.003 | 100 / 0.007 | 100 / 0.007 | 44 / 0.005 (cut) | 100 / 0.004 | 0 (cut) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.007 | 100 / 0.007 |
| check (16) | 100 / 0.004 | 100 / 0.008 | 100 / 0.008 | 0 (cut) | 100 / 0.006 | 0 (cut) | 100 / 0.004 | 100 / 0.005 | 100 / 0.004 | 100 / 0.007 | 100 / 0.007 |
| y0.28 (63) | 100 / 0.003 | 100 / 0.007 | 100 / 0.006 | 44 / 0.005 (cut) | 100 / 0.004 | 0 (cut) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.007 | 100 / 0.007 |
| y0.23 (51) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 55 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.006 | 100 / 0.007 |
| B' (59) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 61 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.006 |
| C' (51) | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 | 71 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.006 |
| W1 (77) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 69 / 0.004 (cut) | 100 / 0.003 | 1 / 0.029 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.007 |
| whole (49) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.004 | 100 / 0.002 | 2 / 0.029 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| FP (89) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 60 / 0.004 (cut) | 100 / 0.004 | 1 / 0.029 (cut) | 100 / 0.003 | 100 / 0.004 | 100 / 0.003 | 100 / 0.006 | 100 / 0.007 |

**L-D5, card7x22, f 0.9, t 30, option (a): the B4 region and its given alignment** (cell: share of solved cases boxed on the panel, %; then the median drawn-box error, max of x and y, panel fractions; n = solved cases)

| B4 region (n) | free C | free L | free R (mirror) | free R (+0.10) | free U | free D | B4 C | B4 L | B4 R | B4 U | B4 D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (50) | 100 / 0.003 | 100 / 0.009 | 100 / 0.007 | 0 (cut) | 100 / 0.003 | 0 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.006 | 100 / 0.006 |
| check (7) | 100 / 0.003 | 71 / 0.010 (cut) | 71 / 0.010 (cut) | 0 (cut) | 100 / 0.005 | 0 (cut) | 100 / 0.004 | 100 / 0.004 | 100 / 0.004 | 100 / 0.004 | 100 / 0.006 |
| y0.28 (51) | 100 / 0.003 | 100 / 0.008 | 100 / 0.005 | 0 (cut) | 100 / 0.003 | 0 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 | 100 / 0.006 |
| y0.23 (39) | 100 / 0.003 | 100 / 0.008 | 100 / 0.004 | 100 / 0.009 | 100 / 0.003 | 0 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.006 |
| B' (47) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.009 | 100 / 0.003 | 17 / 0.089 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| C' (36) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.005 | 100 / 0.002 | 17 / 0.079 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| W1 (53) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.004 | 100 / 0.003 | 43 / 0.065 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.002 | 100 / 0.005 | 100 / 0.006 |
| whole (18) | 100 / 0.003 | 100 / 0.005 | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 33 / 0.031 (cut) | 100 / 0.002 | 100 / 0.002 | 100 / 0.002 | 100 / 0.004 | 100 / 0.005 |
| FP (69) | 100 / 0.003 | 100 / 0.005 | 100 / 0.004 | 77 / 0.004 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.007 |

**L-D5, card7x22, f 0.9, t 30, option (b): the solution’s clipped footprint and its alignment** (cell: share of solved cases boxed on the panel, %; then the median drawn-box error, max of x and y, panel fractions; n = solved cases)

| B4 region (n) | free C | free L | free R (mirror) | free R (+0.10) | free U | free D | B4 C | B4 L | B4 R | B4 U | B4 D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (50) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 54 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.006 | 100 / 0.007 |
| check (7) | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 | 0 (cut) | 100 / 0.005 | 0 (cut) | 100 / 0.004 | 100 / 0.004 | 100 / 0.004 | 100 / 0.008 | 100 / 0.006 |
| y0.28 (51) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 55 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.006 | 100 / 0.007 |
| y0.23 (39) | 100 / 0.003 | 100 / 0.005 | 100 / 0.005 | 72 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.006 |
| B' (47) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 77 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.006 |
| C' (36) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.005 | 100 / 0.002 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| W1 (53) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.004 | 100 / 0.002 | 2 / 0.029 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| whole (18) | 100 / 0.003 | 100 / 0.005 | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 6 / 0.029 (cut) | 100 / 0.002 | 100 / 0.002 | 100 / 0.002 | 100 / 0.004 | 100 / 0.005 |
| FP (69) | 100 / 0.003 | 100 / 0.005 | 100 / 0.004 | 77 / 0.004 (cut) | 100 / 0.003 | 1 / 0.029 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.006 | 100 / 0.007 |

**L-D5, slim0.23, f 0.9, t 26, option (a): the B4 region and its given alignment** (cell: share of solved cases boxed on the panel, %; then the median drawn-box error, max of x and y, panel fractions; n = solved cases)

| B4 region (n) | free C | free L | free R (mirror) | free R (+0.10) | free U | free D | B4 C | B4 L | B4 R | B4 U | B4 D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (39) | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 | 0 (not) | 100 / 0.003 | 0 (cut,off) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.005 | 100 / 0.006 |
| check (2) | 100 / 0.005 | 100 / 0.005 | 100 / 0.005 | 0 (not) | 100 / 0.011 | 0 (cut) | 100 / 0.005 | 100 / 0.005 | 100 / 0.006 | 100 / 0.004 | 100 / 0.005 |
| y0.28 (28) | 100 / 0.002 | 100 / 0.004 | 100 / 0.004 | 0 (cut) | 100 / 0.002 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 |
| y0.23 (19) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.005 | 100 / 0.003 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 |
| B' (24) | 100 / 0.003 | 100 / 0.005 | 100 / 0.004 | 100 / 0.004 | 100 / 0.002 | 8 / 0.066 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.002 | 100 / 0.005 | 100 / 0.006 |
| C' (16) | 100 / 0.002 | 100 / 0.004 | 100 / 0.003 | 100 / 0.003 | 100 / 0.002 | 0 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.002 | 100 / 0.004 | 100 / 0.004 |
| W1 (29) | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 | 100 / 0.002 | 38 / 0.043 (cut) | 100 / 0.003 | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 |
| whole (0) |  |  |  |  |  |  |  |  |  |  |  |
| FP (6) | 100 / 0.002 | 100 / 0.006 | 100 / 0.006 | 100 / 0.006 | 100 / 0.002 | 0 (cut) | 100 / 0.002 | 100 / 0.002 | 100 / 0.002 | 100 / 0.003 | 100 / 0.008 |

**L-D5, slim0.23, f 0.9, t 26, option (b): the solution’s clipped footprint and its alignment** (cell: share of solved cases boxed on the panel, %; then the median drawn-box error, max of x and y, panel fractions; n = solved cases)

| B4 region (n) | free C | free L | free R (mirror) | free R (+0.10) | free U | free D | B4 C | B4 L | B4 R | B4 U | B4 D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (39) | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 | 82 / 0.005 (cut) | 100 / 0.003 | 0 (cut) | 8 / 0.001 (sma) | 8 / 0.001 (sma) | 8 / 0.003 (sma) | 8 / 0.011 (sma) | 8 / 0.010 (sma) |
| check (2) | 100 / 0.005 | 100 / 0.005 | 100 / 0.005 | 50 / 0.010 (cut) | 100 / 0.011 | 0 (cut) | 0 (sma) | 0 (sma) | 0 (sma) | 0 (sma) | 0 (sma) |
| y0.28 (28) | 100 / 0.002 | 100 / 0.004 | 100 / 0.004 | 100 / 0.005 | 100 / 0.002 | 0 (cut) | 11 / 0.001 (sma) | 11 / 0.001 (sma) | 11 / 0.003 (sma) | 11 / 0.011 (sma) | 11 / 0.010 (sma) |
| y0.23 (19) | 100 / 0.003 | 100 / 0.004 | 100 / 0.004 | 100 / 0.005 | 100 / 0.003 | 0 (cut) | 16 / 0.001 (sma) | 16 / 0.001 (sma) | 16 / 0.003 (sma) | 16 / 0.011 (sma) | 16 / 0.010 (sma) |
| B' (24) | 100 / 0.003 | 100 / 0.005 | 100 / 0.004 | 100 / 0.004 | 100 / 0.002 | 0 (cut) | 25 / 0.003 (sma) | 25 / 0.003 (sma) | 25 / 0.003 (sma) | 25 / 0.003 (sma) | 25 / 0.004 (sma) |
| C' (16) | 100 / 0.002 | 100 / 0.004 | 100 / 0.003 | 100 / 0.003 | 100 / 0.002 | 0 (cut) | 38 / 0.003 (sma) | 38 / 0.004 (sma) | 38 / 0.002 (sma) | 38 / 0.003 (sma) | 38 / 0.004 (sma) |
| W1 (29) | 100 / 0.003 | 100 / 0.003 | 100 / 0.004 | 100 / 0.005 | 100 / 0.002 | 3 / 0.029 (cut) | 31 / 0.003 (sma) | 31 / 0.003 (sma) | 31 / 0.002 (sma) | 31 / 0.003 (sma) | 31 / 0.003 (sma) |
| whole (0) |  |  |  |  |  |  |  |  |  |  |  |
| FP (6) | 100 / 0.002 | 100 / 0.005 | 100 / 0.005 | 100 / 0.005 | 100 / 0.002 | 17 / 0.029 (cut) | 100 / 0.002 | 100 / 0.002 | 100 / 0.002 | 100 / 0.003 | 100 / 0.008 |

Free down hold (today's +0.422 below the centre hold) boxed on the panel, option (a), card's bottle, f 0.9, t 26,
by the panel's centre height (boxed / solved cases):

| B4 region | cy 0.38 | cy 0.44 | cy 0.50 | cy 0.55 |
| --- | --- | --- | --- | --- |
| A | 0/8 | 0/15 | 0/23 | 0/16 |
| check | no solve | 0/3 | 0/8 | 0/5 |
| y0.28 | 0/8 | 0/15 | 0/24 | 0/16 |
| y0.23 | 0/5 | 0/12 | 0/21 | 0/13 |
| B' | 0/5 | 8/12 | 0/21 | 0/21 |
| C' | 0/3 | 8/10 | 0/19 | 0/19 |
| W1 | 9/14 | 17/21 | 0/21 | 0/21 |
| whole | 7/7 | 14/14 | 0/14 | 0/14 |
| FP | 0/17 | 0/24 | 0/24 | 0/24 |

What the L-D5 tables show:
- Today's centre, left, up and mirrored-right holds are boxed wherever B4 solves, with errors of about 0.01 or less.
- Today's down hold is the one that fails:
  - under A, and every region with A's bottom (0.93), it is cut below f or its true place lies below the panel's
    bottom edge (`off_panel`);
  - only the regions that reach the frame's bottom (B', C', W1, whole) box it at all, and only when the panel's
    centre is high (cy 0.38 to 0.44), with drawn errors of 0.03 to 0.09 because the cut box is pulled upward.

  If L-D5's "straight ahead" lands at 0.50 to 0.55 down, as on every other record, no region boxes today's down
  hold.
- The right hold 0.10 farther than the mirror is lost to A's right side. The wider regions box it in 76 to 100 % of
  cases; the rest are dropped `off_panel` when S is small and the hold lies past the panel's right edge.
- B4's own places are boxed under option (a) in every solved case.
- Under option (b), the slim bottle at B4's size is about 22 px thick in the footprint crop and fails t 26.

### 3.8 Barrel variant against linear

Barrel against linear, same case: solved/refused verdict the same in 93.6 % of 27648 cases. Most common changes (linear -> barrel): u->S 528, S->+ 433, S->d 268, d->S 231, S->u 147, E->S 101, +->S 40, S->l 35

**Barrel, card7x22: solved share, %**

| Region | 1.0/22 | 1.0/26 | 1.0/30 | 1.0/34 | 0.9/22 | 0.9/26 | 0.9/30 | 0.9/34 | 0.75/22 | 0.75/26 | 0.75/30 | 0.75/34 | 0.5/22 | 0.5/26 | 0.5/30 | 0.5/34 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 60 | 60 | 48 | 35 | 75 | 75 | 62 | 50 | 93 | 93 | 80 | 68 | 100 | 100 | 88 | 75 |
| check | 10 | 10 | 3 | 0 | 19 | 19 | 9 | 3 | 33 | 33 | 24 | 15 | 62 | 62 | 51 | 42 |
| y0.28 | 61 | 61 | 45 | 25 | 76 | 76 | 59 | 39 | 93 | 93 | 76 | 55 | 100 | 100 | 83 | 62 |
| y0.23 | 61 | 49 | 35 | 18 | 76 | 64 | 51 | 31 | 93 | 80 | 68 | 46 | 100 | 88 | 75 | 53 |
| B' | 71 | 58 | 36 | 23 | 80 | 68 | 45 | 31 | 93 | 80 | 57 | 40 | 100 | 88 | 65 | 48 |
| C' | 71 | 46 | 34 | 16 | 80 | 55 | 42 | 21 | 93 | 68 | 54 | 27 | 100 | 75 | 61 | 34 |
| W1 | 93 | 71 | 55 | 28 | 98 | 76 | 60 | 35 | 100 | 78 | 62 | 38 | 100 | 78 | 62 | 38 |
| whole | 68 | 42 | 9 | 0 | 73 | 47 | 9 | 0 | 75 | 49 | 11 | 0 | 75 | 49 | 11 | 0 |
| FP | 93 | 93 | 77 | 14 | 98 | 98 | 82 | 15 | 100 | 100 | 84 | 17 | 100 | 100 | 84 | 17 |

**Barrel, slim0.23: solved share, %**

| Region | 1.0/22 | 1.0/26 | 1.0/30 | 1.0/34 | 0.9/22 | 0.9/26 | 0.9/30 | 0.9/34 | 0.75/22 | 0.75/26 | 0.75/30 | 0.75/34 | 0.5/22 | 0.5/26 | 0.5/30 | 0.5/34 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 49 | 27 | 10 | 0 | 64 | 42 | 25 | 3 | 80 | 58 | 38 | 9 | 88 | 66 | 47 | 11 |
| check | 3 | 0 | 0 | 0 | 8 | 1 | 0 | 0 | 24 | 8 | 3 | 0 | 51 | 34 | 23 | 4 |
| y0.28 | 36 | 24 | 3 | 0 | 51 | 36 | 7 | 0 | 68 | 53 | 19 | 0 | 75 | 60 | 24 | 0 |
| y0.23 | 34 | 9 | 0 | 0 | 50 | 24 | 2 | 0 | 67 | 34 | 5 | 0 | 74 | 43 | 5 | 0 |
| B' | 34 | 16 | 0 | 0 | 43 | 22 | 0 | 0 | 55 | 27 | 0 | 0 | 62 | 34 | 0 | 0 |
| C' | 31 | 5 | 0 | 0 | 40 | 7 | 0 | 0 | 52 | 11 | 0 | 0 | 59 | 15 | 0 | 0 |
| W1 | 55 | 18 | 0 | 0 | 60 | 20 | 0 | 0 | 62 | 23 | 0 | 0 | 62 | 23 | 0 | 0 |
| whole | 5 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 9 | 0 | 0 | 0 |
| FP | 66 | 0 | 0 | 0 | 71 | 0 | 0 | 0 | 73 | 0 | 0 | 0 | 73 | 0 | 0 | 0 |


### 3.9 What a refused B4 still gives

| Set | refused cases with both left and right medians | median abs error of S from left-right | with up and down | median abs error of S from up-down |
| --- | ---: | ---: | ---: | ---: |
| main | 5369 | 0.0041 | 559 | 0.0324 |
| barrel | 4296 | 0.0259 | 259 | 0.0192 |

## 4. Optional detector check (item 7)

Skipped. No public picture with a bottle exists in the checkout's fixtures or caches:
- `evaluation/seed.json`'s six darknet photos list no bottle among their labels;
- `tests/fixtures/` holds only C++ fixtures;
- the checkout's `.cache/` holds Vulkan headers and pip's cache.

Nothing was downloaded.

## 5. What this shows and what it cannot

It shows, in a model, with the real solver:
- B4 through A is refused mainly by the vertical: the up target at a high panel centre, the down target at a low one
  with large S. A small S fails on size. The right side does not bind at cx 0.35.
- Widening to the right (0.07,0.28 to 0.07,0.23, B', C') gains nothing for B4. Every such step costs detector
  thickness, so each refuses more of the small-S range than A.
- W1 and FP help only if the detector finds the bottle at 22 to 30 px. "check" is a poor B4 region.
- f 0.75, which today's down place suggests, keeps A solved over most of the range for the card's bottle (65 to 90 %
  at t 22 to 34). For the slim bottle A stays best, but at t 30 to 34 nothing solves much (19 to 40 % in A).
- So the bottle matters as much as the region: the card's 7 by 22 cm bottle is about 40 % thicker at the detector
  than today's box.
- Cut boxes bias solved alignments by at most about 0.04 of the panel (f 0.5 in A), or 0.09 in "check". With f 0.9
  or more there is no visible bias.
- L-D5's free down hold fails in every region if the panel's centre is at 0.50 or lower. B4's own places are boxed in
  every solved case.

It cannot show:
- whether the Frame's detector finds this bottle at 22 to 33 px, or at a 0.5 to 0.9 fraction inside the crop (f and
  t are swept, not measured; only t 34 or more is shown found, and f near 0.75 only by inference from E114's down
  place);
- the panel's real footprint (S, cx, cy) or its shape: the model is linear or mildly barrel-distorted, on a fisheye
  (KB4) camera whose field of view no report gives;
- holding offsets (bottle centred on each target here; the solver's slack assumes ±0.03), arrival slower than 1.5 s,
  frames lost to the head moving, a hand covering the bottle, or E103's whole-frame failure that was not explained by
  size;
- where L-D5's free holds will fall (today's offsets, around an assumed centre at the panel's centre).

The jitter figures are E114's ranges turned into σ, and the miss rate is one run's.

## Appendix: every verdict map (main set, linear, cx 0.35)

**card7x22, f 1.0, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| check | `uuSS` | `uuSd` | `uu+d` | `uu++` | `u+++` | `u+++` | `u+++` | `++++` |
| y0.28 | `SSSS` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| y0.23 | `SSSS` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| B' | `SSSS` | `SSSS` | `uSSS` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| C' | `SSSS` | `SSSS` | `uSSS` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| W1 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |
| whole | `****` | `++++` | `SSSS` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |

**card7x22, f 1.0, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| check | `uuSS` | `uuSd` | `uu+d` | `uu++` | `u+++` | `u+++` | `u+++` | `++++` |
| y0.28 | `SSSS` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| y0.23 | `dddd` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| B' | `++++` | `SSSS` | `uSSS` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| C' | `****` | `1111` | `uSSS` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| W1 | `****` | `SSSS` | `SSSS` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |
| whole | `****` | `****` | `****` | `2222` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |

**card7x22, f 1.0, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `dddd` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| check | `++dd` | `uuSd` | `uu+d` | `uu++` | `u+++` | `u+++` | `u+++` | `++++` |
| y0.28 | `****` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| y0.23 | `****` | `++++` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| B' | `****` | `****` | `uSSS` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| C' | `****` | `****` | `++++` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| W1 | `****` | `****` | `dddd` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |
| whole | `****` | `****` | `****` | `****` | `****` | `++dd` | `uSS2` | `uuS1` |
| FP | `dddd` | `1111` | `SSSS` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |

**card7x22, f 1.0, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `++++` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| check | `****` | `++++` | `uu+d` | `uu++` | `u+++` | `u+++` | `u+++` | `++++` |
| y0.28 | `****` | `****` | `u222` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| y0.23 | `****` | `****` | `++++` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `++++` |
| B' | `****` | `****` | `****` | `+111` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| C' | `****` | `****` | `****` | `****` | `++11` | `uuSS` | `uu2S` | `uuu1` |
| W1 | `****` | `****` | `****` | `++++` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| FP | `****` | `****` | `****` | `++++` | `+111` | `uSSS` | `uSSS` | `uuS1` |

**card7x22, f 0.9, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uu2d` |
| check | `uSSS` | `uuS2` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| C' | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| W1 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |

**card7x22, f 0.9, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uu2d` |
| check | `uSSS` | `uuS2` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `dddd` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| C' | `****` | `1111` | `2SSS` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| W1 | `****` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `****` | `****` | `2222` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |

**card7x22, f 0.9, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `dddd` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uu2d` |
| check | `++dd` | `uuS2` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `****` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `****` | `****` | `2SSS` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| C' | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| W1 | `****` | `****` | `dddd` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `+ddd` | `uSSS` | `uSSS` |
| FP | `dddd` | `1111` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |

**card7x22, f 0.9, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uu2d` |
| check | `****` | `++++` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `****` | `****` | `2222` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `****` | `****` | `****` | `+111` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| C' | `****` | `****` | `****` | `****` | `+111` | `uuSS` | `uuSS` | `uuSS` |
| W1 | `****` | `****` | `****` | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| FP | `****` | `****` | `****` | `++++` | `1111` | `2SSS` | `uSSS` | `uSSS` |

**card7x22, f 0.75, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `uSSS` | `uSSS` | `uuSS` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| C' | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| W1 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.75, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `uSSS` | `uSSS` | `uuSS` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `dddd` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `++++` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| C' | `****` | `1111` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| W1 | `****` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `2222` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.75, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `dddd` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `+ddd` | `uSSS` | `uuSS` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `****` | `****` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| C' | `****` | `****` | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| W1 | `****` | `****` | `dddd` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `dddd` | `SSSS` | `SSSS` |
| FP | `dddd` | `1111` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.75, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `****` | `++++` | `uuSS` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `****` | `2222` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `****` | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `****` | `****` | `****` | `1111` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| C' | `****` | `****` | `****` | `****` | `d111` | `uSSS` | `uSSS` | `uSSS` |
| W1 | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| FP | `****` | `****` | `****` | `++++` | `1111` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.5, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| check | `1SSS` | `ESSS` | `uSSS` | `uESS` | `uESS` | `uESS` | `uuSS` | `uuS1` |
| y0.28 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| y0.23 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| B' | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| C' | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| W1 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.5, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| check | `1SSS` | `ESSS` | `uSSS` | `uESS` | `uESS` | `uESS` | `uuSS` | `uuS1` |
| y0.28 | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| y0.23 | `dddd` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| B' | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| C' | `****` | `1111` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| W1 | `****` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `2222` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| FP | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.5, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `dddd` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| check | `+ddd` | `ESSS` | `uSSS` | `uESS` | `uESS` | `uESS` | `uuSS` | `uuS1` |
| y0.28 | `****` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| y0.23 | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| B' | `****` | `****` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| C' | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| W1 | `****` | `****` | `dddd` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `dddd` | `SSSS` | `SSSS` |
| FP | `dddd` | `1111` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**card7x22, f 0.5, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| check | `****` | `++++` | `uSSS` | `uESS` | `uESS` | `uESS` | `uuSS` | `uuS1` |
| y0.28 | `****` | `****` | `2222` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| y0.23 | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| B' | `****` | `****` | `****` | `1111` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| C' | `****` | `****` | `****` | `****` | `1111` | `SSSS` | `SSSS` | `1SSS` |
| W1 | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| FP | `****` | `****` | `****` | `++++` | `1111` | `SSSS` | `SSSS` | `SSSS` |

**slim0.23, f 1.0, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `++++` | `SSSS` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `uu+d` |
| check | `++++` | `uuSd` | `uu+d` | `uu++` | `u+++` | `u+++` | `u+++` | `++++` |
| y0.28 | `****` | `2222` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `uu+d` |
| y0.23 | `****` | `++++` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `uu+d` |
| B' | `****` | `****` | `u222` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| C' | `****` | `****` | `++++` | `u2SS` | `uuSS` | `uuSS` | `uu2S` | `uuu1` |
| W1 | `****` | `****` | `++++` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |
| whole | `****` | `****` | `****` | `****` | `****` | `++++` | `u221` | `uuS1` |
| FP | `++++` | `dddd` | `SSSS` | `SSSS` | `1SSS` | `uSSS` | `uSSS` | `uuS1` |

**slim0.23, f 1.0, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `uSSS` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `uu+d` |
| check | `****` | `****` | `uu+d` | `uu++` | `u+++` | `u+++` | `u+++` | `++++` |
| y0.28 | `****` | `****` | `++++` | `u2SS` | `uuS1` | `uuSd` | `uu1d` | `uu+d` |
| y0.23 | `****` | `****` | `****` | `++++` | `uuSd` | `uuSd` | `uu1d` | `uu+d` |
| B' | `****` | `****` | `****` | `****` | `uu22` | `uuSS` | `uu2S` | `uuu1` |
| C' | `****` | `****` | `****` | `****` | `++++` | `uu22` | `uu2S` | `uuu1` |
| W1 | `****` | `****` | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uuS1` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `++++` | `++++` | `++++` | `uu2d` |

**slim0.23, f 1.0, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `++++` | `uuSd` | `uuSd` | `uu1d` | `uu+d` |
| check | `****` | `****` | `****` | `++++` | `u+++` | `u+++` | `u+++` | `++++` |
| y0.28 | `****` | `****` | `****` | `****` | `++++` | `uu2d` | `uu1d` | `uu+d` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `++++` | `uudd` | `uu+d` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `uuud` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

**slim0.23, f 1.0, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `****` | `****` | `++++` | `uudd` | `uu+d` |
| check | `****` | `****` | `****` | `****` | `****` | `++++` | `u+++` | `++++` |
| y0.28 | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `++++` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

**slim0.23, f 0.9, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| check | `++++` | `uuS2` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `****` | `2222` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `****` | `****` | `2222` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| C' | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uuSS` | `uuSS` | `uuSS` |
| W1 | `****` | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `++++` | `u222` | `uSSS` |
| FP | `++++` | `dddd` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` |

**slim0.23, f 0.9, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `2SSS` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| check | `****` | `****` | `uu2d` | `uu+d` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| y0.23 | `****` | `****` | `****` | `++++` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| B' | `****` | `****` | `****` | `****` | `u222` | `uuSS` | `uuSS` | `uuSS` |
| C' | `****` | `****` | `****` | `****` | `++++` | `uu22` | `uuSS` | `uuSS` |
| W1 | `****` | `****` | `****` | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `++++` | `++++` | `++++` | `u222` |

**slim0.23, f 0.9, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `++++` | `uSSS` | `uuS1` | `uuSd` | `uuSd` |
| check | `****` | `****` | `****` | `++++` | `uu+d` | `uu++` | `u+++` | `u+++` |
| y0.28 | `****` | `****` | `****` | `****` | `++++` | `uuSd` | `uuSd` | `uuSd` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `++++` | `uu2d` | `uuSd` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `uu22` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

**slim0.23, f 0.9, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `****` | `****` | `++++` | `uuSd` | `uuSd` |
| check | `****` | `****` | `****` | `****` | `****` | `++++` | `u+++` | `u+++` |
| y0.28 | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `++++` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

**slim0.23, f 0.75, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `++++` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `++++` | `uSSS` | `uuSS` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `2222` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `****` | `****` | `2222` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| C' | `****` | `****` | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| W1 | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `++++` | `2222` | `SSSS` |
| FP | `++++` | `dddd` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**slim0.23, f 0.75, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `SSSS` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `****` | `****` | `uuS2` | `uuSd` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `****` | `++++` | `SSSS` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `****` | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| B' | `****` | `****` | `****` | `****` | `1222` | `uSSS` | `uSSS` | `uSSS` |
| C' | `****` | `****` | `****` | `****` | `++++` | `u222` | `uSSS` | `uSSS` |
| W1 | `****` | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `++++` | `++++` | `++++` | `2222` |

**slim0.23, f 0.75, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `++++` | `2SSS` | `uSSS` | `uSSS` | `uSSS` |
| check | `****` | `****` | `****` | `++++` | `uu2d` | `uu+d` | `uu+d` | `uu++` |
| y0.28 | `****` | `****` | `****` | `****` | `++++` | `uSSS` | `uSSS` | `uSSS` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `++++` | `u222` | `u2SS` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `u222` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

**slim0.23, f 0.75, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `****` | `****` | `++++` | `uSSS` | `uSSS` |
| check | `****` | `****` | `****` | `****` | `****` | `++++` | `uu+d` | `uu++` |
| y0.28 | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `u12d` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

**slim0.23, f 0.5, t 22** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| check | `++++` | `ESSS` | `uSSS` | `uESS` | `uESS` | `uESS` | `uuSS` | `uuS1` |
| y0.28 | `****` | `2222` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| y0.23 | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| B' | `****` | `****` | `2222` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| C' | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| W1 | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `++++` | `2222` | `SSSS` |
| FP | `++++` | `dddd` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `SSSS` |

**slim0.23, f 0.5, t 26** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `SSSS` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| check | `****` | `****` | `u2SS` | `uESS` | `uESS` | `uESS` | `uuSS` | `uuS1` |
| y0.28 | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| y0.23 | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| B' | `****` | `****` | `****` | `****` | `2222` | `SSSS` | `2SSS` | `1SSS` |
| C' | `****` | `****` | `****` | `****` | `++++` | `2222` | `2SSS` | `1SSS` |
| W1 | `****` | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `SSSS` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `++++` | `++++` | `++++` | `2222` |

**slim0.23, f 0.5, t 30** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `2SSS` | `1SSS` |
| check | `****` | `****` | `****` | `++++` | `uESS` | `uESS` | `uuSS` | `uuS1` |
| y0.28 | `****` | `****` | `****` | `****` | `++++` | `SSSS` | `SSSS` | `1SSS` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `++++` | `2222` | `1SSS` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `1222` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `++++` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

**slim0.23, f 0.5, t 34** (each cell: cy 0.38, 0.44, 0.50, 0.55)

| Region | S 0.64 | S 0.72 | S 0.80 | S 0.88 | S 0.94 | S 1.00 | S 1.04 | S 1.10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | `****` | `****` | `****` | `****` | `****` | `++++` | `2SSS` | `1SSS` |
| check | `****` | `****` | `****` | `****` | `****` | `++++` | `uuS2` | `uuS1` |
| y0.28 | `****` | `****` | `****` | `****` | `****` | `****` | `++++` | `1222` |
| y0.23 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| B' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| C' | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| W1 | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| whole | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |
| FP | `****` | `****` | `****` | `****` | `****` | `****` | `****` | `****` |

Which target is short, by the panel's centre height, slim bottle:

| Region | cy | up too few | down too few | left too few | right too few | centre too few |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | 0.38 | 74 | 39 | 38 | 31 | 34 |
| A | 0.44 | 56 | 39 | 38 | 31 | 34 |
| A | 0.5 | 39 | 44 | 38 | 31 | 34 |
| A | 0.55 | 34 | 58 | 38 | 31 | 34 |
| check | 0.38 | 99 | 41 | 38 | 32 | 34 |
| check | 0.44 | 90 | 55 | 38 | 31 | 34 |
| check | 0.5 | 74 | 73 | 38 | 31 | 34 |
| check | 0.55 | 59 | 85 | 38 | 31 | 34 |
| y0.28 | 0.38 | 81 | 50 | 50 | 45 | 47 |
| y0.28 | 0.44 | 67 | 50 | 50 | 45 | 47 |
| y0.28 | 0.5 | 52 | 55 | 50 | 45 | 47 |
| y0.28 | 0.55 | 48 | 67 | 50 | 45 | 47 |
| y0.23 | 0.38 | 86 | 62 | 61 | 56 | 58 |
| y0.23 | 0.44 | 74 | 62 | 61 | 56 | 58 |
| y0.23 | 0.5 | 61 | 67 | 61 | 56 | 58 |
| y0.23 | 0.55 | 58 | 76 | 61 | 56 | 58 |
| B' | 0.38 | 88 | 66 | 66 | 62 | 67 |
| B' | 0.44 | 78 | 66 | 66 | 62 | 67 |
| B' | 0.5 | 67 | 66 | 66 | 62 | 67 |
| B' | 0.55 | 64 | 67 | 66 | 62 | 67 |
| C' | 0.38 | 92 | 75 | 75 | 72 | 72 |
| C' | 0.44 | 85 | 75 | 75 | 72 | 72 |
| C' | 0.5 | 76 | 75 | 75 | 72 | 72 |
| C' | 0.55 | 74 | 76 | 75 | 72 | 72 |
| W1 | 0.38 | 79 | 74 | 73 | 66 | 69 |
| W1 | 0.44 | 71 | 74 | 73 | 66 | 69 |
| W1 | 0.5 | 69 | 74 | 73 | 66 | 69 |
| W1 | 0.55 | 69 | 75 | 73 | 66 | 69 |
| whole | 0.38 | 96 | 94 | 93 | 91 | 93 |
| whole | 0.44 | 92 | 94 | 93 | 91 | 93 |
| whole | 0.5 | 92 | 94 | 93 | 91 | 93 |
| whole | 0.55 | 92 | 95 | 93 | 91 | 93 |
| FP | 0.38 | 77 | 76 | 74 | 65 | 70 |
| FP | 0.44 | 70 | 76 | 74 | 65 | 70 |
| FP | 0.5 | 68 | 76 | 74 | 65 | 70 |
| FP | 0.55 | 68 | 77 | 74 | 65 | 70 |
