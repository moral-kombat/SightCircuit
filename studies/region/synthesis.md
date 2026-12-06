# Synthesis: decision 12 and the region of the acceptance sitting's camera steps, after the positions run of 2026-12-06

This is cloud work only. Nothing was run on a headset, and nothing here approves a device step.

Labels used throughout:
- **[FM]** marks the Frame manager's user-reported output, saved word for word in `sitting-1206/fm-all/`, and the
  evidence entries built from such output. None of it was verified from the cloud.
- **[Cloud]** marks what I read in code or documents, or worked out by arithmetic on the printed numbers.
- **[Inference]** marks my own reading. No source states it.

The code was read on main f10b15e. The headset runs 357b45b. Main differs from it in documents and in seven code
files for the one start-up change (`prime`). That change touches neither the region, the solver, the guide scripts
nor the display guide (judge's reading, consistent with `git diff --stat`). For this question the two behave the same.

**Inputs.** None of the three analyst reports exists: the harness refused each file, as judge-refute.md says.
I worked from judge-refute.md, the analysts' scripts (geom.py, cands.py, foot.py, calc_proc.py) and the primary
sources. I checked every figure I carry over against its source; my additions are marked. Paths are under
`S/` unless absolute.

Abbreviations: **A** = the drafted region `0.07,0.33,0.93,0.97`, rotation 90. Upright coordinates are (across from
the left = 1 − y, down from the top = x). **S** = the panel's footprint in the camera picture, as a fraction of the
frame's side.

---

## 1. What the positions run shows (and what it does not)

What it shows, in ten lines:

1. **[FM]** The run was clean and complete. 150 of 150 frames were processed through A (crop 172,813,2292,2390,
   resized 960 by 714, mobilenet-ssd). All six steps were reached, and every interval matched the report's own
   counts. Source: 183154Z-30815 "the run", "the view", "the window".
2. **[FM, Cloud]** Wherever the bottle was held inside A, it was found:
   - centre: 18 of 20 frames (pattern `01110111111111111111`);
   - left: 11 of 11 once there (the first 5 hits were still at the centre, then 4 misses);
   - up: 15 of 15 after 5 misses;
   - down: 15 of 15 (the first 3 hits were still at the up place, then 2 misses);
   - steady holds: 59 of 60. The steady spans were chosen after looking at the patterns.

   Source: 30815 and 30826, "frames in order" and the min/median/max lines.
3. **[FM, Cloud]** At the right place: 0 of 17. Its 3 early hits sit at upright across 0.078 to 0.082, which is the
   left place. No box appeared anywhere in A for the rest of that interval. Source: 30815, interval 3.
4. **[FM, Cloud]** The places reach A's sides (A spans 0.03 to 0.67 across and 0.07 to 0.93 down):
   - left: 7 of its 16 boxes lie within 0.01 of the upright-left side (median y1 0.958 against 0.97);
   - down: 6 boxes at the upright-bottom side and 13 within 0.01 (median x1 0.927 against 0.93), and the box is short
     there (0.252 against 0.345 at the centre), so it is cut;
   - up: only 1 box at the side and 2 within 0.01 (median x0 0.087 against 0.07). That is near the side, not at it.

   Source: the "at the region's side" and "within 0.01" lines.
5. **[FM]** The centre hold lies at upright (0.353, 0.381). The box is 850 by 199 camera pixels, which is 120 by 38
   at the detector's 300 by 300 input. The thinnest box found anywhere in the run was 34 px at the left place; it was
   35 or 36 px at the others. Source: interval 1 and the "detector's 300 by 300 input" lines.
6. **[Cloud, Inference]** Uncut, the down bottle would reach about 0.99 to 1.02 down: its top is at 0.677, plus the
   0.31 to 0.345 length found elsewhere. So today's "down low" lies at or past the frame's own bottom edge. Extending
   A down by its remaining 0.07 would contain most of it, and no region contains all of it.
7. **[FM, Cloud]** The centre hold was high compared with the other records:
   - today's positions run: 0.381 down;
   - E105: 0.55; E107: about 0.50;
   - today's own 10-second check, minutes earlier: about 0.44 to 0.64. Its boxes are in whole-frame 960 space,
     `regions.FRAME_PIXELS` = "whole_frame_processing_pixels".

   Across, the centre holds are stable at 0.32 to 0.35. Sources: e105.md (table), e107.md (Where), 182237Z-30735
   line 30.
8. **[FM]** The owner answered "About an arm's length" for the distance and "Mostly, with small differences" for
   holding it the same way. By box size, today's hold equals the half-metre holds of E105 and E107 (0.34 to 0.35 of
   the frame long). So the distance answer is not a measurement. Sources: 183110Z-30799, e105.md, e107.md.
9. **[FM]** Out of view worked: the first 5 frames still show the down place, then 44 frames have no bottle.
   Source: 30826, interval 6.
10. **[Cloud]** The positions script's cues use the same words as L-D5's cues: "Hold the bottle to your right",
    "up high", "down low" (`camera/guide.py` POSITION_STEPS, `hud/display_guide.py` lines 121 to 123). In both, the
    wearer chooses where to hold the bottle. B4's targets, by contrast, are fixed on the panel (`synthetic_targets.py`
    TARGETS at panel 0.25 and 0.75, TARGET_SIZE 7 by 20 sixty-fourths).

What it does not show:
- Where the right hold was. A hold mirroring the left offset (centre at 0.625 across) or like E105's right hold (box
  0.585 to 0.675) would lie inside A or 0.005 beyond it, and boxes 0.003 to 0.017 from A's sides were found at every
  other place. So 0/17 means either a hold farther right than both or another failure (hand, turn, head movement)
  [Inference]. Nothing tells how far right it was.
- Anything about B4. B4's targets are panel-fixed, and S is unknown until B4 runs. The camera's field of view is in no
  report, so S cannot be computed in the cloud (judge, section 4).
- Whether the bottle is found thinner than 34 px. That is the smallest box ever found, not a threshold.
- Whether the bottle of the acceptance sitting is this one.
- How L-D5's holds will fall. Today's vertical positions moved by 0.10 to 0.17 against every other record.

### Corrections to the coordinator's first reading

- **Confirmed:** the counts (18/20, 11/11, 15/15, 15/15, 0/17, with the right's 3 hits at the left place); left 7
  within 0.01; down 6 at the side and 13 within 0.01, with a cut box; the centre at (0.353, 0.381); A's span.
- **"At the side" for up:** it was near the side (2 of 15 within 0.01), not at it.
- **"Dots in a desktop window, only a stand-in":** for L-D5 they are a close stand-in, since the cues are the same and
  the wearer chooses the place both times. For B4 they are no stand-in at all.
- **Also to record:** the centre hold was an outlier in height, and the right hold's position is unknown. It is not
  shown to be "beyond".

---

## 2. Options that remain after the adversarial judgement

### How each option changes the bottle's size at the detector

**[Cloud]** arithmetic, under a linear model. **[Inference]**: the lens is a KB4 fisheye, and the linear model is an
approximation. B4 asks the wearer to hold the bottle "nearer or farther until it just fills" a target 20/64 of the
panel tall, which is about 21.2 degrees. So at B4 the bottle is 0.3125 × S of the frame long whatever its real size.
With today's bottle (199/850 = 0.234 wide for its length), its size at the detector is:

| S | A (long by thin, px) | (b) footprint (long by thin, px) |
| --- | --- | --- |
| 0.64 | 70 by 22 | 94 by 22 |
| 0.80 | 87 by 27 | 94 by 22 |
| 0.94 | 102 by 32 | 94 by 22 |
| 1.04 | 113 by 36 | 98 by 23 |
| 1.10 | 120 by 38 | 103 by 24 |

How each region changes this:
- **Widening to the right** (raw y0 0.23) changes nothing at B4, because the bottle's size there is set by S. For
  today's free hold it takes the thickness from 38 to 33 px.
- **Extending to the frame's top and bottom** (raw x 0 to 1) keeps the thickness and shortens the length (A's 120
  becomes 104 for today's bottle).

**Inference:** under (b), with today's bottle, the detector never sees the bottle thicker than about 22 to 24 px. That
is thinner than in A whenever S is above 0.64. So the advantage the work order gives (b) ("makes the bottle larger
for it wherever the footprint is smaller than the named region") holds for length only, and only for S below about
0.64. The judge's "independent of S, about 94 px long" is right about length but leaves out the thickness.

### What binds B4 in A

**[Inference]**, same model, panel centre at 0.353 across and `cd` down:
- The up target stays inside A while S ≤ (cd − 0.07)/0.406. That is 0.77 at today's 0.381, 0.94 at 0.45 and 1.06
  at 0.50.
- The right target stays inside A while S ≤ 1.04.
- The bottle reaches the thinnest box ever found (34 px) only at S ≥ about 0.99.

So B4 in A is comfortable only in a narrow band, and the band is not known to contain the real S. That 34 px is not a
threshold: below it, detection is unknown, not ruled out.

### Option 1. Keep A with decision 12 (a), as rehearsed, and let B4 measure

**What it is.** The four camera steps look through A, as on the drafted card. L-D4 and L-D5 are staged from B4's
`given` solution. At L-D5 the wearer is briefed to hold the four side places where B4's boxes were.

**Before the acceptance sitting.**
- Cloud, small:
  - edit rows L-D4 and L-D5 to (a)'s wording (given in decision 12) and record the owner's choice in scope;
  - card condition 5 (region confirmed, resting on this run) and condition 9 ((a) chosen);
  - one briefing sentence for L-D5, which is the owner's call because it changes what the wearer is told;
  - ask the owner the bottle's height and whether it is the sitting's bottle.

  About an hour of drafting plus an independent check. The sentence is not in a block, so the rehearsed blocks stand
  (before-sending item 1). The card's L-D5 section is re-read.
- Cloud, recommended though not required: an offline simulation of B4 with the real solver over S of 0.64 to 1.1 and
  panel centres of 0.38 to 0.50, cutting boxes at A's sides (judge, section 4, item 1). About half a day of coder
  time [Inference], and it uses no headset.
- Headset: no further run.

**What it risks in the sitting.**
- B4 is refused because the up target is cut at A's top (large S with a high centre), because the bottle is too thin
  to be found (small S), or because a cut end target biases the spacing past SPACING_BOUND 0.0396 (`alignment_solver.py`
  lines 86 to 117).
- Under the owner's rule S(2) a refused B4 stops L-D4 and L-D5 for that day. A repeat is a new approval (S(4)).
- **[Cloud]** A refused solve still records the median position of each target that had 5 or more frames
  (`alignment_solver.py` around lines 514 to 530). It records none for a target never found.
- **[Inference]** A repeat through another region would also need the canary repeated through that region (row L-D2
  asks for "the region and rotation the displayed runs use"). That probably means another sitting.

**What stays unproven.** S and the panel's centre; detection at B4's size; that L-D5's "right" and "down" fall inside
A if the briefing sentence is not adopted.

### Option 2. Enlarge A before the sitting, chosen by the offline simulation

**What it is.** Replace A by a larger region, chosen where the simulation shows it solves B4 for S or centres that A
does not. The likeliest candidate is extending to the frame's top and bottom (`0.00,0.33,1.00,0.97`: crop 2464 by
1577, today's bottle 104 by 38) [Cloud]. Widening to the right is less likely to help, by the analysis above.

**Before the acceptance sitting.**
- Cloud, medium [Inference]: about a day or two across coder and coordinator.
  - the simulation;
  - the new value in the four blocks that set `REGION` (L-D2 window, B4 window, solver, hand-over) and in condition
    5;
  - re-rehearsal of those blocks on the fake runtime and an independent check;
  - the owner's word on the new region, since the region has been part of what the owner approves (E106).
- Headset: none required. Optionally, one more positions run through the new region, under its own record and
  approval. It could join a sitting with other camera steps, or need its own [Inference].

**What it risks in the sitting.**
- The bottle is shorter for the detector than in any run since E103, in which the near-whole frame found a clear
  bottle in 0 of 6 frames for reasons not explained by size.
- The rehearsal is redone.
- A rightward widening makes the bottle thinner and is not shown to reach today's right hold.

**What stays unproven.** Everything in option 1, plus detection through the new shape.

### Option 3. Decision 12 (b): stage L-D4 and L-D5 from B4's footprint (`clipped`)

**What it is.** The first camera boxes and the 60-second run look at exactly the panel's footprint as B4 measured it.
B4 itself, and the canary, still need a named region, A.

**Before the acceptance sitting.**
- Cloud, large [Inference: several days]: a new card (hand-over and record check change), the guide's "Which solution
  stages L-D4" rewritten, rehearsal and review. Either row L-D2 is edited, or the canary is repeated after B4 (decision
  12 text; before-sending item 10).
- Headset: no separate run. The canary repeat lengthens the sitting.

**What it risks in the sitting.**
- Everything in option 1's B4.
- A thinner bottle at the detector for every S above about 0.64 [Inference].
- More untried steps in one day.

**What stays unproven.** As option 1, plus detection through a region nobody has looked through.

### Option 4. One more camera run before deciding

**What it is.** A further recognition run without display, in a sitting before the acceptance sitting. It would use,
for example, the bottle held farther away to probe sizes near B4's, or a candidate enlarged region.

**Before the acceptance sitting.** Cloud: a card, rehearsal and check, about half a day [Inference]. Headset: one run
under its own record and the owner's approval, in a sitting before the acceptance sitting.

**What it risks.** It delays the sitting. A free hold still cannot show where B4's targets fall, so its value is narrow
(judge, section 3).

**What stays unproven.** S, and B4's fit.

---

## 3. Recommendation: option 1 (keep A, decision 12 (a), the L-D5 briefing sentence, ask the bottle)

Reasoning:
1. **[FM]** Through A the bottle was found at every place held inside it (59 of 60 steady frames), including near its
   left, top and bottom sides. The one failure was at a right hold whose position is unknown, and no widening can be
   shown to reach it.
2. **[Cloud]** B4's targets are fixed on the panel, and the panel and the camera are both fixed to the head. Where B4
   puts the bottle in the picture therefore does not follow from today's free holds. Only B4 measures it, and no
   report gives the camera's field of view.
3. **[Inference]** No other region and not (b) gives the detector a thicker bottle than A at B4 for S ≥ 0.64.
   Widening and (b) also cost re-rehearsal, and (b) costs a canary repeat.
4. **[Inference]** If B4 solves through A, holding L-D5's side places where B4's boxes were puts them inside A and on
   the panel by construction, head pitch and distance aside. That answers today's right and down failures with no new
   block.
5. **[Cloud]** Being wrong costs that day's L-D4 and L-D5. A refused B4 still records where each found target lay, so
   a repeat could use a region chosen from measurements. That repeat would most likely be another sitting with the
   canary again.

What would change the recommendation:
- **The simulation:** if it shows A refused at plausible S and centres where top-and-bottom extension solves, take
  option 2 with that extension before the sitting.
- **The bottle answers:** if its height and distance imply S well below 0.9 (a thin bottle at B4), consider a fatter
  bottle closer to the card's 7 by 22 cm. In A it would be about 30 px thick at S 0.64 and about 51 px at S 1.1
  [Inference]. That would make the region question secondary.
- **The briefing sentence:** if the owner declines it, L-D5's free "right" and "down" carry today's failure risk. A
  top-and-bottom extension then addresses "down", and nothing shown addresses "right".

---

## 4. The question for the owner (ready to ask)

**Question** (99 words):

"Today's run looked through the part of the camera picture the detector is to use in the acceptance sitting. Each
time you held the bottle inside that part it was found (59 of 60 steady frames). At your right-hand place it was
never found, and where you held it is not known. Where the alignment step's targets fall in the camera picture will
only be known when that step runs. For the canary, the alignment step, the first camera boxes and the 60-second run:
which part of the picture should the detector look at, and should anything change first?"

**Options:**

1. **Keep today's part (Recommended)**: "The rehearsed part and written procedure. At the 60-second run you hold the
   bottle where the alignment step's boxes were. No more headset time. If the alignment step is refused, the camera
   boxes wait for a repeat, likely another day." (40 words)
2. **Enlarge it after a check**: "I first simulate the alignment step in the cloud and enlarge the part if that shows
   a gain; the card is rehearsed again. No headset time; some days more. The bottle becomes smaller for the detector
   than in recent runs." (41 words)
3. **Use the panel's footprint**: "The first camera boxes and the 60-second run look at exactly what the panel covers.
   New card, rehearsal and review; the canary is repeated after the alignment step. By my estimate the bottle would
   be no larger for the detector." (41 words)
4. **One more camera run first**: "Another recognition run without display, in a sitting before the acceptance
   sitting, with the bottle held smaller or through a larger part. About a minute of camera and your time. It still
   cannot show where the alignment step's targets fall." (41 words)

Separately, not part of this question: ask the bottle's height, and whether the sitting will use the same bottle.

---

## 5. What follows for option 1 (for a later brief)

- **Rows** (docs/live-capture.md):
  - L-D4 and L-D5 get decision 12 (a)'s wording as decision 12 gives it: "through the region B4's solve was given and
    with the alignment that solve gave for it (its `given` solution)", and for L-D5 "in the region B4's solve was
    given, …".
  - Decision 12 moves out of "For the owner to decide", and route steps 4 to 6 follow.
  - Scope records the owner's answer.
  - L-D2 is unchanged (same region).
  - If the briefing sentence is adopted, note it in L-D5's procedure. The row's "five cued positions" is not
    reworded.
- **Guide** (docs/guides/camera-hud.md): "Which solution stages L-D4" already stages from `given`. It needs only to
  name A as the sitting's region, cite today's run, and add the L-D5 briefing (hold the side places at B4's targets).
  The B4 section is unchanged.
- **Acceptance card** (accard3/acceptance-sitting-card.md):
  - condition 5 drops "provisional" and names the run it rests on (positions run of 2026-12-06,
    wide-region-positions-01.json, SHA-256 7eebea1e…);
  - condition 9 states that the owner chose (a);
  - the four `REGION=` blocks are unchanged, so no block rehearsal is needed;
  - the L-D5 section gains the briefing sentence and gets a text re-read and check;
  - before-sending items 1, 10 and 11 are closed.
- **Canary on a fixed monitor** (task 38): its rewrite and cloud detection study use A. A monitor seen from a desk is
  smaller in the picture, so through A the horses are smaller for the detector [Inference]. Check this in that study.
- **Evidence:** today's positions run is entered with the corrections in section 1 (up near, not at, the side; the
  centre an outlier in height; the right hold's position unknown), then status is regenerated.
- **Optional before the sitting:** the offline B4 simulation (the judge's cloud item 1). If it shows A refused at
  plausible S, return to the owner with option 2 before the card is sent.

---

## 6. Open points only the headset can settle

- S and the panel's centre in the camera picture, which B4 alone measures. No report carries the camera's field of
  view.
- Whether this bottle is found at B4's size, which is possibly 22 to 33 px thick at the detector, through A or any
  region.
- Where the wearer holds L-D5's places with the head "straight ahead", and whether today's high centre (0.381 down)
  recurs.
- Why the right place gave 0 of 17 today.
- Whether E103's whole-frame miss recurs with the brown bottle through a larger region, which matters only for option
  2.
- Whether the horses on a fixed monitor are found through A at the canary.
- Whether cut boxes at A's sides bias B4's solve enough to be refused, or quietly bias the alignment that L-D5 judges.
