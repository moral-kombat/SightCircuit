# Decision 12: the region for the acceptance sitting's camera steps. A brief for the coordinator

Everything here was done in the cloud. Nothing here touches the headset, approves a run, opens a gate or accepts a row.
The headset figures are the Frame manager's reports (E113, E114). They were user-reported and not verified from the
cloud. Code was read on main f10b15e. The checkout is at 6589156, which is documents only on top of f10b15e.
`git diff --stat 357b45b main` on the solver, the targets, the region and the boxes modules prints nothing, so the
headset build behaves the same here. Files referred to below:
- `S/region/b4sim/b4-simulation.md`
- `S/region/b4sim/verify.md`
- my supplement, `S/region/b4sim/supp/`
  (`supp.py`, `analyze_supp.out`, `window_timing.py`, `window_timing.out`). It uses the same model, seeds and real
  solver. A, W1 and FP reproduce the simulation's table 3.2 exactly, as a control.

## 1. What is known

1. E114 (one run, user-reported): through A, the bottle was found at the centre (18 of 20), left (11 of 11 once it
   arrived), up (15 of 15) and down (15 of 15). Boxes lay at or within 0.01 of A's left, top and bottom sides. At the
   wearer's free "right" hold the bottle was found in 0 of 17 frames, and where it was is unknown. The centre hold sat
   at 0.38 down, 0.10 to 0.17 higher than every earlier record.
2. The simulation (a model run through the real solver, with f = the visible fraction needed and t = the thinnest side
   the detector still finds, both swept): what refuses B4 through A is the vertical, not the right side. The up target
   is lost off A's top when the panel sits high, and the down target off A's bottom when the panel sits low and large.
   A small footprint fails on bottle size in every region. Widening to the right does not help B4.
3. My supplement: a taller region with A's width, T = `0.00,0.33,1.00,0.97`, solves B4 in at least as many cases as A
   in every f/t column, with both bottles, with or without holding offsets, and under both timing forms. In the
   middle columns it solves 12 to 25 points more. Its thin side at the detector is the same as A's.
4. Only the headset can show the panel's footprint (S, centre), whether the bottle is found at 22 to 33 px thick, and
   whether the frame's top and bottom 7 %, which no run with a bottle has looked through, detect as well as the
   middle.

## 2. Where the simulation and its verification differ, and which is right

On every point I checked, verify.md is right and the simulation's summary overstates.
- **Must_fix 1 (the sides bind at S 1.10).** The appendix map for the card's bottle at f 1.0, t 26 shows A at S 1.10
  as `++++`. Verify is right.
- **Must_fix 3 (FP is not available to the first B4).** This follows from how the solver works: the footprint comes
  out of B4, so the first B4 cannot use it. Verify is right.
- **Must_fix 4 (the ranking assumes every S and cy equally likely).** My rerun gives verify's S-band figures exactly.
  For example, for the card's bottle at S 0.94 or more: A 17 against W1 67 at f 1.0, t 26; 38 against 85 at f 0.9,
  t 30; 79 against 100 at f 0.75, t 34. Verify is right.
- **Should_fix 5 and 6 (holding offsets).** I added per-target offsets, uniform within ±0.03 of the panel.
  - S read from a refused solve's left and right medians is off by a median of 4.2 % of S (p95 8.2 %, max 8.5 %). The
    simulation's "within 0.004" holds only with every bottle exactly centred (0.7 % relative).
  - With offsets, A's spacing refusals rise from 24 to 44 cases. T, W1 and FP have none either way.
  - Offsets change A's solved share by −4 to +3 points, and T's by −4 to +1. Verify's direction is right, and the size
    is small.
- **Should_fix 10 (timing form).** The window form starts the camera run "30 s from the first target"
  (camera-hud.md, "The alignment targets by window"). I ran that form.
  - A gains up to 8 points (card's bottle, f 1.0 to 0.9), T up to 1, W1 up to 8.
  - T stays at or above A in every column.
  - W1 passes T only at f ≥ 0.9 with t 22 (or f 1.0, t 26, where they tie). At t 30 and 34, T leads.
- **Must_fix 2 (L-D5 drawn at f 0.9 only).** I did not rerun this. By reading, the L-D5 tables are all at f 0.9, so
  verify's qualifier stands.
- **Should_fix 7 (what E114's down place says about f).** Verify's "about 0.6 to 0.75" is the fairer reading. It is an
  inference either way.

## 3. The options

B4 solved share, % of the model's range (eight S values × four cy values × three seeds, all equally likely), for the
card's 7 × 22 cm bottle unless the column says slim. The camera's start is uniform, as in the simulation. "Window"
uses the window form's timing. "Offsets" adds ±0.03 holding offsets.

| Region | f 0.9 t 30 | f 0.75 t 30 | f 0.75 t 34 | S ≥ 0.94, f 0.9 t 30 | slim, f 0.75 t 30 | window, f 0.9 t 30 | offsets, f 0.9 t 30 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A `0.07,0.33,0.93,0.97` | 52 | 77 | 65 | 38 | 40 | 60 | 55 |
| T `0.00,0.33,1.00,0.97` | 77 | 88 | 75 | 79 | 50 | 78 | 75 |
| Ttop `0.00,0.33,0.93,0.97` | 70 | 88 | 75 | 65 | 50 | 75 | 71 |
| W1 `0,0.20,1,1` | 55 | 62 | 50 | 85 | 0 | 59 | 56 |
| FP (a repeat only) | 72 | 79 | 42 | 85 | 0 | 80 | 73 |

What T still fails, and no region fixes:
- S of 0.72 or less at strict t (bottle size);
- S of 1.04 or more with the panel's centre at 0.38 (the up target leaves the frame's top);
- S 1.10 at f ≥ 0.9 (A's left and right sides, which T keeps).

**(1) Keep A as drafted.**
- Cost: none. The card's blocks are the rehearsed ones and no row needs editing.
- Risk: B4 is refused in roughly a quarter to a half of the model's range (52 to 77 % solved in the middle columns).
  For a large footprint (S ≥ 0.94) at f 0.9, t 30 it solves only 38 %. Most refusals are `target_up_too_few_frames`
  when the panel sits high, which today's centre hold at 0.38 hints at.
- Under the owner's rule S(2), a refused B4 stops L-D4 and L-D5 that day. A repeat is a new approval under a new
  record (S(4); B4's condition 6). In practice the camera-box steps move to another sitting, with the canary and the
  camera checks again if the platform changed.
- A also leaves the free down hold at L-D5 unboxed: 0 of every solved case at f 0.9 (simulation 3.7).

**(2) Keep A and add the L-D5 briefing sentence** (hold the four side places where B4's boxes were).
- Cost: one card sentence and its rehearsal. No row edit: the row says "five cued positions" and names no place. It is
  the owner's call, because it changes what the wearer is told.
- Gain: B4's own places are boxed in 100 % of solved cases, in every region, with errors of 0.007 or less (simulation
  3.7, f 0.9). That replaces today's down and far-right failures.
- It does nothing for B4's own refusal risk, which stays as in (1).

**(3) A taller region, T = `0.00,0.33,1.00,0.97` (upright 0.03 to 0.67 across, the whole height down), with the L-D5
sentence.** The simulation supports this one. (Ttop, the top only, is a little worse at f ≥ 0.9, because it keeps A's
bottom, which loses the down target when the panel sits low.)
- Cost:
  - the same value in the four card blocks that set `REGION` (the L-D2 window, the B4 window, the solver, the
    hand-over) and in condition 5;
  - those four blocks rehearsed again on the fake runtime ("before sending", item 1), in the cloud, with no owner
    time;
  - no row edit (row L-D2 says "the region the displayed runs use"; L-D4 and L-D5 stage from the solve) and no new
    build.
- Gain:
  - B4 solves 12 to 25 points more than A in the middle columns, and more than twice as often for a large footprint;
  - no cut-box spacing refusals and no quiet cut bias: the max bias at f 0.5 with offsets is 0.042, against A's 0.069.
- Risks, none measured:
  - the detector sees the bottle the same thickness but 0.86 times as long. Today's centre bottle would be 103 by
    38 px instead of 120 by 38; E114's down boxes were found at 88 px long;
  - the crop is stretched 1.56 : 1 instead of A's 1.34 : 1;
  - no run with a bottle has looked at the frame's top and bottom 7 %, a fisheye's edge. E103's whole-frame miss is
    not explained by size, but that region was also 1.56 times wider across than T;
  - the canary's horse picture is also 0.86 times as tall at the detector. The fixed-monitor canary study (task 38)
    should be run through the region chosen here.

**(3′) T, after another positions run through it.**
- Cost: a camera sitting with its checks, the owner's word and the card for it.
- What it settles: detection at the frame's top and bottom with the bottle at free holds.
- What it does not settle: B4's panel-fixed targets, or S. Given that, it is not needed in my view, but it is
  offered.

**(4) W1 or other widenings to the right.** Not recommended. They do no better than T except at lenient t, they fail
with the slim bottle at t ≥ 30, and they cut the thin side to 30 to 33 px, below anything found so far (34 to 36 px
single-frame minima in E114).

**(5) Decision 12 option (b): stage L-D4 and L-D5 from B4's footprint (`clipped`).** Costs as main states them:
- the procedure and the guide change, with their own rehearsal and review and a new card;
- the canary, which runs before B4, looks through another region than the displayed runs, so row L-D2 is edited or
  the canary is repeated after B4;
- B4 itself still needs a region for its first run, so (b) does not remove B4's first-run risk.

Model findings for (b):
- as B4's region in a repeat, FP solves about as often as T with the card's bottle at t ≤ 30, worse at t 34 (42
  against 75 at f 0.75), and nothing with the slim bottle at t ≥ 26;
- the measured footprint's own error (about ±4 to 8 % of S, above) is not modelled.

It suits a later repeat better than the first sitting.

**(6) After a refused B4, whatever the region.**
- A solve refused for too few frames still lists, for every target with 5 or more frames, `frames_used`,
  `median_upright` and `spread` (alignment_solver.py 519-532). It has no fit and no footprint.
- The camera report holds every frame's bottle box (`target.box_xyxy`, `centre_fraction`, times; no pixels). Together
  with the display report's segment times, the cloud can place targets that had 1 to 4 frames too, and read S from the
  boxes' height (the target is 0.3125 S tall).
- From left and right medians, S comes out within about ±4 % (median; p95 8 %) under ±0.03 holding offsets.
- A repeat follows the owner's rules: B4 under a new approval (condition 6, S(4)). L-D4 and L-D5 wait for a later
  sitting (S(2)). The region for the repeat is then chosen from measured numbers. A changed region again means the
  four blocks re-rehearsed and the owner's answer.

## 4. Recommendation

The recommendation is option (3): T = `0.00,0.33,1.00,0.97` turned 90, under option (a) of decision 12 (the written
procedure, `given`), with the L-D5 briefing sentence and the Frame manager's B4 report set so that a refused solve
still yields the footprint.

Why:
- B4 is the step whose refusal costs the most (the camera-box steps for the day). T is never worse than A for B4 in
  the model, in any setting tried, and is much better in exactly the case today's high centre hold hints at.
- It keeps A's width, so the detector sees the bottle exactly as thick as in E114, where it was found.
- It needs no row edit, no build and no headset run, only cloud rehearsal of four blocks.
- The L-D5 sentence removes the failure today's free holds predict.

What would change it:
- the bottle the owner names is much slimmer than 7 × 22 cm: T stays best, but the expected pass rate drops (50 % at
  f 0.75, t 30), and asking for a wider bottle becomes the larger lever;
- evidence that detection fails near the frame's top or bottom edge, or with the 1.56 : 1 stretch (for example from
  the fixed-monitor canary study or any public-fixture check): then keep A, or run (3′) first;
- the owner preferring not to change what has been rehearsed: (2);
- a measured footprint from a first B4: then a repeat's region, or (b), is chosen from it.

## 5. The question for the owner (dialog)

**Question** (97 words):
"Which part of the camera picture should the camera steps of the acceptance sitting look through? Today's test run
through the drafted part found the bottle at four of the five places, close to the part's edges. A computer model of
the alignment step, run since, says the step fails most often when its top box falls outside the part. The same width
with the picture's full height passed it in more cases in every setting tried, never fewer. It is untried on the
headset. If the alignment step fails, the camera-box steps stop for that day."

Options:
1. **Full height, same width (Recommended)**: "I change the part in four card steps and rehearse them again in the
   cloud; no headset run, no rule change. In the 60-second run you hold the bottle where the alignment boxes were.
   The bottle looks a little shorter to the detector."
2. **Keep the drafted part**: "As rehearsed, with the same holding instruction for the 60-second run. The model says
   the alignment step fails more often than with full height, mostly if your panel sits high in the camera's view."
3. **Test full height first**: "One more 30-second camera run through the full-height part, nothing shown, before the
   sitting, to see the bottle found at the top and bottom. It costs another sitting with the camera checks; the
   acceptance sitting waits for it."
4. **Panel's own area**: "The boxes look through exactly where the panel lies, as the alignment step measures it. It
   needs a changed procedure, a new rehearsal and review, and a change to the horse-picture step or its rule. The
   alignment step still needs a part first."

**The fact question** (it may go in the same dialog; the region choice does not wait for it):
"Which bottle will you hold at the acceptance sitting, and how big is it? The steps work best with a bottle about 7 cm
wide and 22 cm tall, as the card asks; a slimmer bottle is harder for the detector to find. In today's run the bottle
looked slimmer than that. Your answer does not change the choice of picture part, but it tells me how likely the
alignment step is to pass."

Options:
1. **Today's bottle (Recommended)**: "The bottle you used today, which the detector found at four places. Please type
   its height and width in centimetres in the answer box; a ruler is enough."
2. **A different bottle**: "Please type which bottle, and its height and width in centimetres. A wider bottle is
   easier to find, but it has not been tried on the headset."
3. **Tell you later**: "Before the sitting. The card keeps asking for a bottle about 7 by 22 cm."

## 6. Text as it would read once the owner has answered "Full height, same width (Recommended)"

None of these sentences approves a run, opens a gate or accepts a row.

**Card, condition 5** (replaces the provisional sentence):
"**The region.** `REGION=0.00,0.33,1.00,0.97` with rotation 90 (upright 0.03 to 0.67 across, the whole height down),
the owner's answer to decision 12 of [date]. It rests on the positions run of 2026-12-06 through
0.07,0.33,0.93,0.97 (the same width) and on an offline simulation of B4 in the cloud; no run has looked through this
region's top and bottom edges. The four blocks that set it (the L-D2 window, the B4 window, the solver and the
hand-over) carry this value and were rehearsed with it in the cloud on [date]."

**Card, the four blocks**: the line `REGION=0.07,0.33,0.93,0.97` becomes `REGION=0.00,0.33,1.00,0.97` in the L-D2
window, the B4 window, the solver block and the hand-over block. Nothing else in those blocks changes. The hand-over's
`--same-region` compares numbers, so the solve's `0.000000,0.330000,1.000000,0.970000` matches; checked by reading
extract_sitting.py `numbers`, and to be confirmed in the rehearsal.

**Card, condition 9, first sentence** (the coordinator's message is what confirms it):
"**Decision 12.** The owner chose option (a) on [date]: this card stages L-D4 and L-D5 from the solve's `given`
solution, and the canary looks through the same region."

**Card, L-D5, the briefing** (added after "Keep the bottle within one metre, about arm's length, whenever you hold
it."):
"Before the release also tell the wearer, in these words: "When the screen asks for left, right, up high and down low,
hold the bottle where the alignment step's box was for that place, at about the same distance as then, with your head
still." Write down that it was said and when."

**Card, after B4's extraction** (a new paragraph before "Read by the rule (B4)"):
"**Send me at once after B4, solved or refused**, before anything else is staged: the solve's whole output (its
`status` and `refusals`, and for each target `frames_used`, `median_upright` and `spread`; for a solved one also
`footprint`, `clipped` and `given`), and the extraction's whole output. Keep `b4.json` and `b4-camera.json` and send
them when I ask: they hold times, labels and boxes, no pixels, and from them I read where the panel lies even when the
solve was refused. A refused solve means B4 failed (condition 6): L-D4 and L-D5 are not staged."

**Work order, decision 12**: the closing sentence "Answered "Decide after larger-part run (Recommended)": still open
until ... before the acceptance sitting." becomes:
"Answered "Decide after larger-part run (Recommended)" on 2026-12-06. Asked again on [date] with the positions run's
result ([E114](evidence/e114.md)) and an offline simulation of B4 through the real solver in the cloud (a model, not
a measurement), answered "Full height, same width (Recommended)" (the other choices "Keep the drafted part", "Test
full height first" and "Panel's own area"): option (a). The sitting's one region for the canary, B4, L-D4 and L-D5 is
`0.00,0.33,1.00,0.97` turned 90, the drafted region's width with the picture's whole height, on the sitting's step
card. At L-D5 the wearer is told to hold the four side places where B4's boxes were. Rows L-D4 and L-D5 are edited to
the option (a) wording above, by a reviewed edit, before the runs they apply to. A refused B4 is repeated under the
owner's rules, and the region for the repeat is chosen from that solve's per-target medians and the camera report's
boxes."

**Rows** (option (a) wording, as decision 12 already gives it):
- L-D4: "through the region B4's solve was given and with the alignment that solve gave for it (its `given` solution)"
  in place of "through the region and with the alignment that B4's step measured";
- L-D5: "in the region B4's solve was given, with the alignment that solve gave for it (its `given` solution)" in place
  of "in the region of view, with the alignment the wearer set in B4's step".

## 7. What remains unknown until the headset

- The panel's footprint in the camera's picture: size S, centre, shape. B4 alone measures it, and the camera's field
  of view is in no report.
- Whether the brown bottle, or the sitting's bottle, is found at 22 to 33 px thick, and at what visible fraction when
  cut by a side (f and t were swept in the model, not measured).
- Detection near the frame's top and bottom edges and with T's 1.56 : 1 stretch; whether E103's near-whole-frame miss
  recurs there.
- How the wearer actually holds B4's targets: offsets, arrival time, the hand covering the bottle, head movement.
- Whether the L-D5 briefing places land on B4's places with the head "straight ahead", and why today's free right
  hold gave 0 of 17.
- The canary's horse picture through T on a fixed monitor.
