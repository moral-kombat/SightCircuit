# Judge's report: the region for the acceptance sitting's camera steps, after the positions run of 2026-12-06

Cloud only. Nothing here was run on a headset, and nothing here approves a step. All headset figures are the Frame manager's
user-reported output (fm-all/20261206T183110Z-30799.md, …183154Z-30815.md, …183219Z-30826.md, …182237Z-30735.md) and
the evidence entries E103, E105 to E107 and E109. None of them was verified from the cloud. Where I say "inference",
I mean a reading of mine that no source states. The code was read on main (f10b15e). The headset runs 357b45b. Main
differs from it in documents and in seven code files, all for the one start-up change (`prime`): camera_stage,
camera_hud, camera_recognize, camera_helper, first_use, recognition_report and generate_status. None of those changes
touches the region, the solver, the guide scripts or the display guide, so for this question main and 357b45b behave
the same.

None of the three analyst reports was written: the harness refused each file. I judged the summaries given in my task
and the analysts' scripts (geom.py, cands.py, foot.py, calc_proc.py). My own arithmetic is in
`S/region/judge_calc.py`.

## 1. Figures checked against the sources

### Confirmed
- **Counts.** Centre: 18 of 20 found, pattern `01110111111111111111`. Left: 11 of 11 after arrival; the first 5 frames are
  still at the centre (across up to 0.347, down from 0.372), then 4 misses. Up: 15 of 15 after 5 misses. Down: 15 of 15
  after 3 frames still at the up place (down from 0.243) and 2 misses. Right: 0 of 17; its 3 early hits are at the left
  place (across 0.078 to 0.082). Out of view: its first 5 hits are at the down place. Steady holds: 59 of 60
  (centre 18 of 19, frames 2 to 20). The "steady" spans were chosen after looking at the pattern.
- **Margins to the region's side.** Left 0.012 (y1 median 0.958 against 0.97), 7 of its 11 boxes within 0.01. Up 0.017
  (x0 median 0.087 against 0.07). Down 0.003 (x1 median 0.927 against 0.93), 6 boxes at the side and 13 of 15 within
  0.01.
- **Centre hold and region.** The centre hold is at upright (0.353, 0.381). Region A spans 0.03 to 0.67 across and
  0.07 to 0.93 down. Crop 2120 by 1577, resized 960 by 714. The detector stretches its input to 300 by 300
  (`detection.py` line 97).
- **Detector size.** The bottle is 120 by 38 px at the detector (850 by 199 camera px). The summary prints this and I
  recomputed it.
- **The 10-second check of today.** Its boxes are in the whole frame scaled to 960, not in the crop (`FRAME_PIXELS`,
  camera_recognize.py lines 151 to 153). Its 297 to 374 by 85 to 156 is therefore 0.31 to 0.39 of the frame long, and
  145 to 183 by 42 to 76 px at the detector.

### Recomputed sizes at the detector (today's centre bottle, 850 by 199 camera px)

| Region | Crop (x by y) | Long by thin, px |
| --- | --- | --- |
| A 0.07,0.33,0.93,0.97 | 2120 by 1577 | 120 by 38 |
| Check 0.19,0.33,0.83,0.97 | 1577 by 1577 | 162 by 38 |
| 0.07,0.28,0.93,0.97 | 2120 by 1700 | 120 by 35 |
| 0.07,0.23,0.93,0.97 | 2120 by 1823 | 120 by 33 |
| B' 0.07,0.23,1,1 | 2292 by 1897 | 111 by 31.5 |
| C' 0.07,0.18,1,1 | 2292 by 2020 | 111 by 30 |
| W1 0,0.20,1,1 | 2464 by 1971 | 104 by 30 |
| Whole frame | 2464 by 2464 | 104 by 24 |

The smallest thicknesses ever found are single-frame minima from today: 34 at the left place, 35 at the up, down and
early-right frames, 36 at the centre. The medians were 38 to 39, and E107 and today's check were at 42 or more. So no
run shows the bottle found at 30 to 33 px. Geometry and detection are right on that. The procedure analyst's "about a
sixth smaller" for W1 understates the loss: the thickness is ×0.80, a fifth smaller; only the length is ×0.86.

### Wrong, unsupported or stated more firmly than the source

1. **"The right place most likely lay beyond A's right side, like E105's right place (+0.31)"** (geometry; procedure
   assumes it). This is not supported in that form.
   - E105's right hold was at 0.63 across in absolute terms (E105 table). Its box (about 0.585 to 0.675) would reach
     only 0.005 beyond A.
   - A mirror of today's left offset (−0.272) puts the right place at 0.625, inside A.
   - Boxes 0.003 to 0.017 from A's sides were found at every other place.

   So a right hold like either one would probably have been found (inference). The 0/17 means that today's right hold
   was farther right than both, or that something else failed, such as the hand covering the bottle, the bottle turned,
   the head moving ("Mostly, with small differences"), or the bottle leaving the frame. Where the right hold was is
   unknown. "At or beyond the side" is all that can be said, and "how far beyond" is the open question. Two conclusions
   fall with this: that a widening of 0.05 to 0.10 (detection) or 0.10 to 0.15 (geometry) would catch it, and that W1
   "fixes" the right place (procedure). Each is a guess of distance.
2. **"Four places held at the region's very sides"** (geometry) and **"on the left, up and down it was at the part's
   edge"** (procedure). This is true for the left (7 of 11) and the down place (13 of 15). For the up place only 2 of 15
   boxes were within 0.01, and the median was 0.017 inside. "Near the side" is accurate; "at" is too firm.
3. **"It may not get through B4"** (procedure), and the implicit link between today's right place and B4.
   - B4's targets are fixed on the panel. They do not depend on where the wearer chooses to hold "to your right"
     (`synthetic_targets.py` TARGETS: panel 0.25 and 0.75; target 7/64 by 20/64 of the panel).
   - In a linear model with the panel centred at today's centre hold, B4's right target stays inside A up to a
     footprint of about 1.04 frame-sides. The up target leaves A's top at about 0.77 (centre at 0.381 down) to 0.93
     (centre at 0.45 down). See `judge_calc.py` and section 2.
   - Today's run gives no evidence about B4 either way. The panel's footprint is unknown until B4 runs, which geometry
     says correctly.
4. **The footprint of "0.64 or 1.1 of the frame"** (geometry) is stated as two hints of equal standing. They are not.
   - The 1.1 combines B4's design assumption (a 22 cm bottle at 0.59 m) with the owner's "About an arm's length".
   - By box size, today's hold equals the half-metre holds of E105 and E107 (0.34 to 0.35 of the frame long).
   - E106's far hold, which the record calls "roughly arm's length", was 0.234 long.

   So "arm's length" today is not a measurement, and the 1.1 is weaker than it reads. The 0.64 rests on one wearer's
   "About the same" size in E109, which is also rough. Neither hint should carry a recommendation.
5. **"The region can only grow toward the wearer's right"** (geometry). This holds across the picture only. It can
   also grow 0.07 at the top and 0.07 at the bottom, and the top is the side that binds B4's up target (section 2).
6. **"No further run is needed"** and "if that fails, the alignment step shows it before anything is drawn"
   (procedure). The second half is true, because B4 displays nothing camera-derived. But under the owner's sitting rule
   (answer S, item 2), a failed B4 stops L-D4 and L-D5 for the day, and a repeat needs a new approval. Cost: the
   sitting.
7. **W1 "untried"** (procedure). This omits the one near-whole-frame result: in E103, mobilenet-ssd found the bottle in
   0 of 6 frames through the whole frame turned 90. There the bottle was about 134 by 61 px at the detector, larger than
   today's, so the miss is not explained by size.

   E103 is weak evidence: 6 frames, another bottle (clear plastic), and the wearer "moved". But it is the only evidence,
   and it says the pixel-size argument all three analysts use does not by itself predict success. Detection is right to
   count it against whole or near-whole regions. Procedure dismissed it.
8. **"Widening right by 0.05 to 0.10 is the most the evidence covers"** (detection). It covers detector thickness only
   (35 px at +0.05, close to the 34 to 36 minima). Nothing shows that such a widening reaches the right hold (item 1).
9. **"One single miss at the centre"** (detection). There were two misses (frames 1 and 5); one of them is inside the
   steady hold. Minor.
10. **"yolox-nano needs a code change for B4 and the canary"** (detection). Not verified by me; E103 shows it found
    the bottle through the whole frame (6 of 6). Its dismissal for this sitting is reasonable on time grounds, not
    shown on code.
11. **Procedure's "about 7 minutes" and "about a day more of preparation".** These are estimates with no source I could
    find.
12. **The coordinator's "dots in a desktop window, only a stand-in".**
    - For L-D5 it is a closer stand-in than that suggests. The positions script and L-D5 use the same words ("Hold the
      bottle to your left", "to your right", "up high", "down low"; guide.py POSITION_STEPS and display_guide.py
      TIMELINES), and the wearer chooses the place both times.
    - For B4 it is no stand-in at all, because B4's targets are fixed on the panel.
    - Today's briefing asked for "about half a metre, or a little more"; L-D4 says "about half a metre"; B4 lets the
      target set the distance.
13. **A one-run fact nobody flagged.** Today's centre hold (0.381 down) is 0.10 to 0.17 higher in the picture than
    every other centre hold on record: E105 0.55, E106 near 0.48 (cut), E107 0.50, and today's own 10-second check
    about 0.44 to 0.64. Across the picture it is stable (0.32 to 0.35).

    All three analysts take today's places as where L-D5's places will fall. If L-D5's "straight ahead" lands near
    0.50 to 0.55 down, as every other hold did, the down place moves to about 0.92 to 0.97. Its box then runs past the
    frame's bottom edge, and no region can reach that. That is an inference, but it makes the down place, not only the
    right, a likely L-D5 failure, and widening to the right does nothing for it.

## 2. The majority lean, widening the named region toward the wearer's right, and how it could still fail

All three entertain it. Geometry recommends B' or C' with a further run. Procedure recommends W1 now. Detection would
allow +0.10. I do not think it survives as the answer, for six reasons.

- **It aims at the wrong step first.** The sitting runs the canary, then B4, then L-D4, then L-D5. B4 gates both
  camera-box steps (answer S).
  - B4 refuses when any target has fewer than 5 frames in its settled window (alignment_solver MIN_FRAMES,
    SETTLE_SECONDS 1.5, END_SECONDS 0.25).
  - B4's targets are fixed on the panel, and in the linear model above B4's right target fits A up to S ≈ 1.04.
  - What binds B4 is the panel's size in the picture, S, which is unknown until B4 runs:
    - **Small S** (E109's hint, 0.64): every target fits A with room. But the bottle that "just fills" a target is
      only 0.2 of the frame long, about 70 by 22 px at the detector in A, far below any thickness found. A wider region
      makes it smaller still: about 60 by 18 in W1.
    - **Large S** (about 1.0 to 1.1): the bottle is about today's size. But the up target runs off A's top and then
      off the frame's top (up-target top at −0.07 to +0.05 for S 1.1, depending on where the panel's centre lies).
    - In A, both the size and the targets are fine only in a narrow band, about S 0.94 to 1.04 with the panel centre
      near 0.45 to 0.50 down. Widening to the right moves the size threshold the wrong way and leaves the top where it
      is; only W1's top edge (+0.07) helps.

    This is my inference from a linear camera model on a fisheye (KB4) lens, with an assumed panel centre. It is not a
    measurement, but it shows that the reasoning from today's free right hold does not carry over to B4.
- **Past the panel's footprint, nothing is drawn.** Under option (a), a detection whose mapped box falls off the panel is
  dropped (`boxes.py`, `off_panel`). The window's L-D5 "on, touching, off" answers are about a box on the panel. If S
  is near 0.64, the panel's right edge in the picture sits near 0.67, which is A's right side. A right hold beyond it
  cannot be boxed under any region, so widening gains nothing there. Widening pays only if S is large, which is exactly
  the case where B4's up target fails.
- **Region sides bias the alignment as well as detection.** The solver fits box centres. A box cut by the region's side
  has its centre pulled inward by about half the cut. Today's down boxes were cut by about 0.09 of the frame, which at
  S 0.8 to 0.94 is about 0.05 to 0.06 of the panel. That exceeds SPACING_BOUND (0.0396), so B4 would refuse
  ("not evenly spaced"). A smaller cut would pass and quietly bias the alignment that L-D5 then judges. Margins around
  the targets matter more than reach. That speaks for regions with room at the top and bottom, or for decision 12 (b),
  not for more width on the right.
- **The detector.** Every widening option takes the thickness to 30 to 33 px, below the 34 px minimum ever found.
  The near-whole options (W1, C', D') also enter the only regime with a recorded failure not explained by size (E103,
  0 of 6). Neither risk is measured.
- **The one-run records.**
  - The right hold's position is unknown (section 1, item 1).
  - The centre hold moved 0.17 between records (item 13).
  - The distance self-report conflicts with the box size (item 4).
  - The bottle: the card asks for one "about 7 cm wide and 22 cm tall". Today's box aspect, 199 by 850, is 0.23, so
    today's brown glass bottle is either slimmer or taller than 7 by 22 (inference). If the sitting uses a different
    bottle, today's sizes do not transfer, and B4's target width (7/64) assumes the card's bottle.
- **Cheaper or safer options set aside too quickly.**
  - **Keep A and add one card sentence** (procedure proposed it, but tied to W1): at L-D5, hold the four side places
    where B4's boxes were. If B4 solved through A, each of its targets was found in A and lies on the panel, so L-D5's
    places would be inside A and on the panel by construction (head pitch and distance aside). That deals with the
    right and down failures that today's run shows, needs no new region, record or rehearsed blocks, and does not
    weaken the row: the row says "five cued positions" and gives no distance. It is the owner's call because it changes
    what the wearer is told.
  - **A failed B4 under A still tells us something.** The solver records each found target's median position before it
    refuses (alignment_solver around line 520), so a refused B4 still gives S and the panel's centre from four targets.
    A repeat, already in the owner's rules (S(3), under a new approval), can then use a region chosen from measured
    numbers, not from a free-hold stand-in.
  - **Ask the bottle's height**, and whether it is the bottle the sitting will use. This is not a device step. With a
    distance it brackets S (0.65 to 1.03 over plausible heights and distances by my arithmetic). Geometry made this
    optional; I would make it a prerequisite of any region change.

## 3. Where the analysts disagree, and who is right

- **A further run before the sitting.** Geometry says yes (option 3); procedure and detection say no.
  - Geometry is right that the right place and detection at 30 to 31 px are both untested.
  - But another free-hold positions run does not test B4's panel-fixed targets, and repeats a stand-in whose vertical
    positions have moved 0.17. It would settle only "found at about 30 px with this bottle, at these holds".
  - Procedure's "no run needed" is a judgement without support. My view: the run's value is real but narrow, and it
    does not justify changing the region by itself.
- **Wide or whole regions.** Detection is right: E103 counts against them. Procedure's W1 ignores that evidence.
  Detection overstates the mechanism by tying the risk to pixel size; E103's miss was not a size miss.
- **B4.** Geometry is right: the footprint and scale are unknown until B4 runs. Procedure's "may not get through B4" is
  possible but unsupported, and today's run is not evidence about B4. Detection is right that B4 may make the bottle
  smaller than today, and the model makes that the likelier failure if E109's hint holds.
- **Decision 12 (b), the panel's footprint.** Detection gives it the most weight, and it deserves more than any analyst
  gives it. Under (b), the detector's input for the panel is independent of S (the target is about 94 px long at
  300), and every box the panel can show is inside the looked-at region. Its costs are as main states them:
  - the canary looks through another region unless it is repeated after B4 or row L-D2 is edited;
  - a new card, rehearsal and review are needed;
  - B4 itself still needs a region for its own camera run, so (b) does not remove B4's first-run risk.

## 4. What the cloud can do before the owner is asked, and what only the headset can settle

In the cloud, without heavy runs on this machine (to be scheduled by the coordinator):
1. **Simulate B4 offline with the real solver.** Feed synthetic display and camera reports that place the five targets
   in the picture for S in {0.64, 0.8, 0.94, 1.04, 1.1} and panel centres between 0.38 and 0.50 down. Cut each box at
   the candidate region's sides and drop frames whose box is cut beyond a chosen fraction. Record which (S, region)
   pairs end "solved" and which are refused, and by which check. This turns section 2's model into the solver's own
   verdicts. It is the most useful single piece of cloud work.
2. **Settle by code reading, and write down:**
   - all five targets are needed (MIN_FRAMES 5 each);
   - cut boxes bias the centres, against SPACING_BOUND 0.0396 and MIDDLE_BOUND 0.075;
   - off-panel boxes are dropped under option (a);
   - a refused solve still reports the per-target medians.

   All four are in the code as read above, but none of the analysts used them.
3. **If the card's L-D5 briefing sentence (hold the side places at B4's boxes) is adopted**, rehearse the changed card
   on the fake runtime. If the region changes, rehearse the four blocks that set `REGION` (L-D2 window, B4 window,
   solver, hand-over) with the new value, since before-sending item 1 says a changed block is not a rehearsed one.
4. **Optionally, an indicative detector check** on public fixtures with bottles, downscaled to 22, 26, 30, 34 and 38 px
   thick at mobilenet-ssd's 300 input. It shows how steeply recall falls. It transfers weakly to the Frame's fisheye,
   lighting and brown glass, so it is indicative only.
5. **Correct the coordinator's first reading** in the evidence draft: the up place was near the side, not at it; today's
   centre hold was an outlier vertically; the right hold's position is unknown, not "beyond".

Only the headset can settle:
- the panel's footprint and centre in the camera picture (S), which B4 alone measures;
- whether this bottle is found at 22 to 33 px thick through any region;
- where the wearer actually holds L-D5's right and down places with the head still "straight ahead";
- why the right place gave 0 of 17 today;
- whether the near-whole-frame failure of E103 recurs with the brown bottle.

The camera's field of view is not in any report: the SDK backend copies only `intrinsics_valid`, and the probe records
only the error codes for the OpenVR intrinsics call. So S cannot be computed in the cloud from what the Frame has
already sent.

## Verdict for the coordinator

None of the three recommendations survives as stated.
- **Geometry** says the most that is true but frames the choice as reach to the right.
- **Detection** is the most careful about the detector, but its widening range answers a size question, not where the
  right hold was.
- **Procedure's W1** is the least supported. It ignores E103, overstates what today's run shows about B4, and calls a
  change that costs a sitting if it fails "no time from you".

Today's run shows that A finds the bottle near its left, top and bottom sides at today's holds and finds nothing at
today's free right hold. Where that hold was, and how the panel-fixed B4 targets fall in the picture, are unknown.

The evidence supports putting these to the owner with decision 12:
- keep A (the rehearsed blocks), adding the L-D5 briefing sentence that ties the side places to B4's boxes;
- ask the bottle's height and whether it is the sitting's bottle;
- let B4 measure the footprint, with the owner's existing repeat rule as the fallback;
- set (b) beside it with its stated costs.

Widening comes after the offline solver simulation (cloud item 1), not before it. That is my reading, not the owner's
question, which I have not written.
