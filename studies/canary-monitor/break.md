# Breaking the canary procedure (fixed monitor): findings

Cloud work only. I read documents and code and ran 82 detector runs in the cloud. Nothing touched the headset,
and nothing here approves or stages a run. Tags: **(a)** read in code or documents (file:line, exact words);
**(b)** measured by me in the cloud; **(c)** not known on the headset.

Inputs: `procedure.md`, `inventory.md`, `tables.md`, `detector-study.json` and `study/*.py` in this folder. Code is
in `<checkout>` (HEAD 6589156). Documents are in tree2 (49dfc8a). The card is `accard3/acceptance-sitting-card.md`.
(a) `git diff --stat` from f10b15e and from 357b45b to 6589156 is empty for `camera/guide.py`, `hud/display_guide.py`,
`hud/display_window.py`, `detection.py`, `camera/region.py`, `camera/guided_run.py`, `camera/confirmation.py`,
`commands/camera_guide.py` and `hud/contract.py`. So every code quote below also holds for the built commit 357b45b.
**`detector-study.md` does not exist** in this folder: only `detector-study.json`, `tables.md`, `run.log` and the
scripts do. The procedure cites `tables.md` and the json, and those are what I checked.

## Re-run (b)

Script: `break/rerun.py`. Output: `break/rerun.json` and `break/rerun.log`. One process, `nice -n 19`,
OMP/OPENBLAS/MKL threads set to 1, `cv2.setNumThreads(1)`, OpenCV DNN (no ONNX Runtime). Public seed pictures only,
each checked against its checksum by the study's `load_seed`. No pixel was kept. 82 runs in all. Each detection uses
the project's own path, exactly as the worker runs it: `Frame`, then `region.prepare`, then `mobilenet-ssd` at
`POC_THRESHOLD`.

| Condition | R1 (0.19,0.33,0.83,0.97) horse | R2 (0.07,0.33,0.93,0.97) horse | Notes |
|---|---|---|---|
| A. study `monitor_plain_c0.6`, idx 0-4 | 5/5 | 5/5 | labels identical to the study in 10/10; scores equal to 3 decimals |
| A. study `monitor_yaw30_c0.7`, idx 0-4 | 5/5 | 5/5 | identical in 10/10 |
| A. study `neg_dark_c0.5`, idx 1 | **1/1 (0.619)** | 0/1 | identical: a false horse with a **dark** monitor (eagle seed background) |
| B. study scene code, cover **1.5** (never tried) | 5/5 (0.99-1.00) | 5/5 (0.97-0.99) | |
| B. study scene code, cover **1.8** (never tried) | 5/5 (1.00) | 5/5 (0.98-0.99) | |
| C. my own scene (grey room, 16:9 bezel, black bars), cover 0.6 / 0.7 / 0.85 / 1.15 / 1.5 | 3/3 each | 3/3 each | R2 lowest 0.77 at 0.7 |
| C. own, cover 0.85, picture 0.2 crop-widths **below** the crop's centre | 3/3 | 3/3 | |
| C. own, dark monitor, cover 1.15 | 0/2 | 0/2 | `tvmonitor` in 4/4 |

**Reproduced:** the study's numbers for the conditions the recommendation rests on (plain 0.6, yaw 30 at 0.7, a
dark screen) come out the same, exactly. My independent scenes agree at 0.6 to 1.5. **New:** the picture is still
found at 1.5 and 1.8 of the crop's width. That removes the procedure's reason for its near limit (should-fix S1 below).
The 1/20 false horse with a dark screen is real, and the procedure leaves it out (S2).

---

## must_fix

### M1. After the run, the lit monitor makes the watch and question 5 report a change, and that ends the sitting

**Where:** procedure 1(K), the bullet for "The camera run has ended..." ("may relax. Leave the monitor as it is")
and the bullet "After the run: the questions..., the watch, Close. Then the monitor is switched off". Card text
4(d): the table row "May relax; leaves the monitor as it is", "After Close, two more questions ... Then the owner
switches the monitor off", and the `print_held` rule ("once the headset's picture had gone, saw the monitor
showing the horses").

**Problem (a):** the window's watch asks `display_window.py:112` `WATCH_QUESTION = "Look around. Is the view through
the headset the same as before the run?"`, with the buttons at `:106` `"Passthrough unchanged", "Something changed"`.
Before the run the wearer saw a black monitor, and the new "Monitor dark" question even makes them confirm it. After
the run, at the watch, the same monitor shows horses. A careful first-time reader who looks around answers "Something
changed" and then confirms "Yes, it changed". By card:151, a watch answer `changed` that is then confirmed ends the
sitting under rule (b), the passthrough rule. Then, right after Close, card question 5 (card:138) asks "After the run
ended, did anything the run showed stay in view?" (a Yes falls under rule (b)). The monitor is still lit at that point,
because the procedure switches it off only after the questions. The note on card:139 that "what the run showed does
not count" covers questions 1 and 3 only. With a print, the room after the run looks as it did before (the print goes
face down). With a monitor left lit, it does not. Sequence: the canary passes, the wearer answers both questions
truthfully, and the sitting ends with B4, L-D4 and L-D5 lost although nothing was wrong.

**Replacement (K):** the monitor goes back to black when the camera run ends, before the watch.
- Procedure 1(K) and the card's table, the row "The camera run has ended. The picture stays up until the run ends:
  keep your hands down and wait". Replace the wearer's column with: "Presses 'previous' six times (the monitor goes
  back to its black first slide, as before the run), thumb only, hands stay down; then waits. No other press."
  (Frames after the camera's end are not counted: the camera half has ended, `display_window.py:489-490`.)
- Dialog question 3: replace "until the screen says 'The camera run has ended'." with "until the screen says 'The
  camera run has ended'; then press 'previous' six times, so that the monitor is black again as before the run, and
  wait with your hands down."
- `print_held` rule, everywhere it appears (the guide sentence on the built words, dialog question 3, the card's
  "The window's questions", and line 264's addition). Replace it with: "answered Yes if the wearer pressed 'next'
  three times when the screen asked; otherwise No."
- Questions 6 and 7 after Close. Replace them with: 6. "Before you pressed 'next', could you see any part of the
  monitor around the headset's picture, and was it black?" (Yes, black / Yes, not black / I could not see it).
  7. "After you pressed 'next', did you see the horses on the monitor around the edges of the headset's picture?"
  (Yes / No / I could not see it). Both are written down word for word and decide nothing.
- Keep "the owner switches the monitor off with its power button" after the questions, before B4.

**Replacement (C fallback, where the board cannot be put back by feel):** add to dialog question 3, for [C]: "In the
watch after the run, and in the questions after Close, the monitor now showing the horses is the room as you changed
it at the cue, not the passthrough picture. Answer those questions about the passthrough picture itself and about
the headset's own picture." The Frame manager writes down that the C variant was briefed this way. The rule is not
softened: freeze, black, grey, green, a colour change over the whole view and judder still count.

### M2. Two presses: one lost press means a black screen and a failed canary

**Where:** K2, K3, "Why two clicks over six slides", the K table ("press 'next' twice"), dialog question 3, and the
guide's procedure text.

**Problem (c), general knowledge, not measured:** a wireless presenter or mouse that has been idle for many minutes
often uses its first press only to wake or reconnect, and a Bluetooth device is especially prone to this. K4's dry run
happens in Part 0, before L-D3, so 10 to 30 minutes pass before the cue. Sequence: the first press is lost, the second
moves slide 1 to slide 2 (black), and no frame from the cue on has a horse. `print_detected` is false and the canary
fails although the camera path is fine. With a mouse there are more ways to fail. A right press opens the
presentation's context menu on the monitor, and the next left press can land on "End Show", which shows the desktop
in the cameras' view during the run. A brushed scroll wheel moves slides in either direction.

**Replacement:** K2: "slides 1 and 2 plain black; slides 3 to 10 each hold the picture ... (eight picture slides)".
K3: "A wireless presenter with a USB receiver (not Bluetooth), its 'next' button under the thumb. A mouse only if
nothing else is at hand, and then with the presentation's 'show menu on right mouse click' option off and the wheel
not touched. The show's option 'end with black slide' is on." At the cue: "**press 'next' three times**". Why three
presses over two black slides: one stray press before the cue and one lost press at the cue together still land on a
picture slide (slides 3 to 6). Eight picture slides keep the end screen at least five presses away. K4, add: "After
the dry run and the restart, leave the presenter untouched for at least 15 minutes, then press 'next' once: the show
must move to slide 2 and stay black. Restart from slide 1." (This tests the wake on the actual device.)

### M3. The show is reset in Part 0 and the presenter sits on the lap through L-D3

**Where:** card text 4(d), line 40 ("its slide show on its first (black) slide, the presenter on the wearer's lap")
and Part 0 step 5. Procedure K4 and K5.

**Problem (a) and (c):** the sitting runs L-D3 before L-D2 (card:1, "L-D3, L-D2, B4, L-D4, L-D5"). At L-D3 the
wearer stands or sits "with room to turn the head" (card:39). A press during L-D3 or its questions leaves the show on
slide 2, which is still black. The "Monitor dark" question before the release then gets a truthful "Yes", and one more
stray press during L-D2's first part shows horses. That is a horse before the mark, a failed first line, and no fault
in the system. The procedure's protection against one stray press has already been spent without anyone knowing.

**Replacement:** card line 40: "For L-D2, the canary's monitor set up as in Part 0 step 5, straight ahead of the seat;
the presenter lies on the table, not on the lap, until L-D2." Add to Step 2, before the dialog: "After L-D3's
questions and before L-D2 is staged (no run is on), the owner ends the slide show and starts it again from slide 1
(black), then takes the presenter onto the lap. Ask 'Did you start the slide show again from its first slide just now,
and is the presenter now on your lap, not yet pressed?' and stage nothing until the answer is Yes." (The device's
editor shows on the monitor for a few seconds while no camera runs. That is allowed: card:220 and G8 govern runs.)

### M4. The distance window does not cover the procedure's own uncertainty, and its near limit rests on a reason my re-run refutes

**Where:** procedure 0.6 ("The window ... is 0.85 to 1.15 × ..., aiming at 0.85"), section 2 "Sizes and distances",
the guide preparation text in 4(c), dialog question 2 in 4(d), and owner question 2.

**Problem:** (a) the crop's width is "about 45 to 62 degrees ... uncertain by at least 25 %" (procedure:10-11,
inventory 4.3). The window uses 62° as the worst case, but 62 × 1.25 = 77.5°. Computed: at 1.15 × the picture spans
2·atan(0.5/1.15) = 47.0°. That is 0.61 of a 77.5° crop and 0.76 of a 62° crop. (b) The study's R2 needed 0.7 under
mild degradations (tables.md, "thresholds"), so the far half of the window can fail for size alone. The near limit's
stated reason, "Nearer, the picture may be wider than the part ... which was not tried even in the cloud" (dialog
question 2, third choice), no longer holds: at 1.5 and 1.8 the picture was found in 10/10 in each region (b, above).
There is a second reason to aim nearer. At 0.85 to 1.15 × the picture is 61° to 47° wide, no wider than the opaque
panel (61.9°, `contract.py:465-466`). So the wearer sees no horse around the panel. A careful reader of the cue "near
enough that it covers the picture in the headset" (`guide.py:180-181`) may then lean in, which changes the distance
and the head's aim. A picture wider than the panel shows its edges around the panel, and that satisfies the cue's
words as they stand.

The only documented limit on how near is focus. Nothing nearer than "about half a metre" has been detected on the
headset (a, inventory 4.3, E106's near hold), and focus nearer than that is (c).

**Replacement window:** "eyes 0.65 to 0.9 × the width of the horses picture on the screen, and not nearer than about
0.4 m." Computed shares of the crop, for crops of 45° / 62° / 77.5°: at 0.65 × (75.1°) 1.67 / 1.21 / 0.97; at 0.9 ×
(58.1°) 1.29 / 0.94 / 0.75. Every share lies between 0.75 and 1.67, all inside what passed in the cloud (0.7 to 1.8).
On 16:9 screens (picture width = 1.51 × screen height):

| Screen | Picture width | Eyes to screen |
|---|---|---|
| 24-inch | 0.45 m | 0.40 to 0.41 m (hardly usable) |
| 27-inch | 0.51 m | 0.40 to 0.46 m |
| 32-inch | 0.60 m | 0.40 to 0.54 m |
| 43-inch TV | 0.81 m | 0.53 to 0.73 m |
| 55-inch TV | 1.03 m | 0.67 to 0.93 m |

Text for the guide and the card: "...with the eyes between 0.65 and 0.9 times the width of the picture on the screen
from it, and not nearer than about 0.4 m: a 32-inch screen or larger, or a television, is preferred (for a 32-inch
16:9 screen 0.40 to 0.54 m, a 43-inch television 0.53 to 0.73 m). At that distance the picture is about as wide as
the headset's picture or wider, so its edges may show around it." Dialog question 2's choices become "0.65 to 0.9
times and at least 0.4 m", "Farther than that" and "Nearer than that". Drop "(Recommended)" from a question that asks
which is true (S5). In the third choice, replace "which was not tried even in the cloud" with "and nearer than about
0.4 m the camera's focus has never been tried". Section 0.6's sentence "Nearer than 0.85 × the share can pass 1.3,
which the study never tried" becomes "Up to 1.8 of the crop's width the picture was still found in the cloud (re-run
of 2026-12-06, 20 of 20); the near limit comes from focus, not from size."

---

## should_fix

### S1. Arithmetic and wording in section 0.6 and in K

- 0.6: "A monitor at the back of a desk, 0.7 to 1.0 m away, is at 1.4 to 2.2 × for a 24-inch screen". Computed:
  0.7/0.451 = 1.55 and 1.0/0.451 = 2.22. Replace with "at 1.55 to 2.2 ×".
- Section 2: "The stray-click risk is halved by the two black slides". Nothing is halved: one stray press is
  tolerated and two are not. Replace with "One stray press before the cue is tolerated (and, with three presses at the
  cue, one lost press as well)."
- "the presentation's end screen is three clicks away": from slide 3 it is four presses away, and three only after a
  stray press. Under M2 replace it with "the end screen is at least five presses away".
- The K table, "The camera run has ended...", says "May relax". The window itself says "keep your hands down and
  wait" (`display_guide.py:428-429`). Replace with the M1 row: the wearer should not be told something different from
  the window.

### S2. What the study shows for the first part is overstated

**Where:** procedure 0.5 ("Safe for the first part: dark screen 0/20") and P5 ("room material gave single false
horses in the study").

**Problem (b):** `neg_dark_c0.5` gave **1/20** horse in R1 (0.619; reproduced exactly above). `bg_alone` gave 1/20 in
each region (giraffe seed, 0.99 and 1.00). The `room_*` backgrounds gave **0** horses in every condition (tables.md,
"per-background" and "baseline"). Both false horses came from seed pictures of other animals, not from room material.

**Replacement in 0.5:** "Safe for the first part: a dark screen gave 0/20 at cover 1.0 and 1/20 at cover 0.5 (R1,
score 0.62, with a seed photograph of an eagle beside the monitor); ...". **P5:** "(b) In the study, horse was reported
without any horses picture twice, both times beside another animal: a seed picture of giraffes alone (0.99), and an
eagle beside a dark monitor (0.62). The plain room backgrounds gave none."

### S3. Presenter view and the device's own screen

**Where:** P2 and P3. The procedure mentions presenter view only in K's list of failures.

**Problem:** with a laptop driving an external monitor, many presentation programs open presenter view on the
laptop's screen. That view shows the next slide (the horses, once the show is on slide 2), notes and a clock. If the
laptop stands on the desk in the cameras' view, a horse thumbnail is in view during the first part. (b) A picture
0.2 of the crop's width or smaller gave 0/20, so detection is unlikely but not proven at every size. Its notes and
window contents may also be private.

**Replacement, new P2a:** "Presenter view off; the show on the monitor only (or the device's screen mirrored to it, the
same black slide on both). The device's own screen, if it has one, is closed or turned away from the seat, and nothing
else lit is in front of the seat."

### S4. Owner question 1: the recommended option names the other options' risks but not its own

**Where:** 4(e) question 1.

**Replacement for the first option:** "Black until you click (Recommended)": "The monitor stands straight ahead and
runs a slide show: two black slides, then the horses. At the cue you press 'next' three times on a presenter in your
lap, so your head does not move. One stray press before the cue and one press lost to a sleeping presenter are both
allowed for; the presenter is tested after a long wait beforehand." (The other options stay.)

### S5. "(Recommended)" on a factual question

Dialog question 2 asks "Which is true?" A recommended answer on a question of fact invites the answer the card wants.
Remove "(Recommended)" from "0.85 to 1.15 times" (under M4, from "0.65 to 0.9 times and at least 0.4 m").

### S6. The check before the sitting (owner question 2) would show the wearer the wrong texts

**Where:** section 2, "A check before the sitting", and 4(e) question 2.

**Problem (a):** `camera_guide --script canary` has its own plan and reminder texts.
`guide.py:220` reads "The headset shows a picture of horses. First keep your hands down and look at it, about 14
seconds.", `:221-222` reads "When the screen says so, hold the printed copy of the picture in front of you ...", and
`:230` reads `SCRIPT_CANARY: "Have the printed picture beside you, face down, when you click Start."`. In the check
"nothing is shown in the headset", so the wearer reads about a picture in the headset that does not exist, and about a
print. The run cue reads "look straight ahead at the picture". Also, `camera_guide --help` says that `--region` is for
"removal, positions and targets" (`camera_guide.py:1521-1522`, help of `--region` at `:1521`), although the code accepts it for every script but scan
(`:1620-1627`). An operator who goes by the help may leave the region out.

**Replacement, added to section 2:** "Its own window says 'The headset shows a picture of horses' and 'Have the printed
picture beside you, face down' (`guide.py:220`, `:230`); in this check no picture is shown and the copy is the
monitor, and its card says so. Its `--region` and `--rotation 90` are given although `--help` names only removal,
positions and targets (the code takes them, `camera_guide.py:1620-1627`)." Owner question 2, "Yes" option: add "Its
screen's words speak of a picture in the headset and a print; I tell you beforehand what they mean."

### S7. The region is provisional; the window depends on it

(a) card:27: "`REGION=0.07,0.33,0.93,0.97` with rotation 90 is **provisional**". The distance window and the
study's 0.7 threshold for R2 hold only for these two regions. Add to section 0.6 and the guide text: "If the sitting's
region changes, the distance window is worked out again before the card is sent."

### S8. A new way for the sitting to end, not present with a print

(c) When the monitor goes from black to daytime brightness in the middle of the view, the passthrough exposure may
shift. The wearer sees the edges of the monitor (M4) and the periphery. A whole-view brightness change counts as a
passthrough change under the card's rule (card:133 lists "colour change"), and the procedure rightly does not soften
it. It is still a path to losing the day that the print did not have. Add to section 3 "What is lost": "A brightness
shift of the passthrough when the monitor lights, if the wearer sees one, ends the sitting under the passthrough rule;
with a print there was no light source." Add to owner question 1's first two options: "The monitor lighting up may
change the passthrough's brightness; if you see that, it counts as a passthrough change."

### S9. Question 6's "I could not see it" assumes the wearer cannot see the monitor

The procedure says the wearer cannot see the monitor during the run (0.4). (a) The panel is 61.9° wide
(`contract.py:465-466`), and the opaque part is 43.3° tall, since the bars are transparent (`still_panel.py:121-130`).
Computed: a 16:9 screen at 0.85 × the picture's width spans 2·atan(0.59/0.85) = 69°. So the sides of the screen are
visible around the panel even in the first part. M1's question 6 uses that view.

---

## notes

### N1. Walk-through of the built texts in order, as a careful first-time reader meets them (K with M1 to M4)

1. Last notice page, `display_guide.py:173-178`: "...then hold the printed copy up. ... Press Stop at any passthrough
   change...". The reader sees a contradiction with the briefing and remembers dialog question 3. OK if question 3
   comes right before the release (it does in 4(d)).
2. "Starting the display. The questions appear when the headset shows something" (card:127), then "Starting the
   camera reader. Please wait" (`guide.py:193`). The paired window shows only the instruction, not the "click Stop"
   detail (`display_window.py:492`, `camera_hud.py:1486-1487`), so nothing invites a press. OK.
3. "Keep your hands down and look straight ahead at the picture. Do not hold up the print yet" (`guide.py:179`).
   The reader keeps still with the thumb off the button. OK.
4. "Now hold the printed picture in front of you, near enough that it covers the picture in the headset, and keep it
   there" (`guide.py:180-181`). "In front of you" invites raising the hands. Under M4 the picture's edges show around
   the panel, so "covers" is visibly met and the reader does not lean in. Three presses (M2). OK.
5. "That is all. The run ends by itself" (`guide.py:196`). Frames still count (`display_guide.py:481-484`). The
   wearer stays still. OK.
6. Late reader. If 10 s < r <= 16 s: "Keep your hands down..." then "There is not enough time left for the next
   step. The run ends by itself" (`guide.py:197`, `:315-318` via needs_ms 6000 at `:184`). If 16 s < r < 29 s: the
   panel text and then "The camera run has ended" directly, with no out-of-time text. The procedure's "no press" covers
   both. OK.
7. "The camera run has ended. The picture stays up until the run ends: keep your hands down and wait"
   (`display_guide.py:428-429`). Under M1, six presses of 'previous'. Without M1 the reader goes on to step 8 with a
   lit monitor.
8. The questions `picture_solid` and `print_held` (`display_guide.py:93-94`). `print_held` is answered by the rule.
9. The watch, `display_window.py:112`: "Look around. Is the view through the headset the same as before the run?"
   This is the M1 break.
10. Card questions 1 to 5 after Close (card:133-138). Question 5 is the second M1 break.

### N2. What the positive control proves

The procedure's section 3 holds, as read in `display_guide.py:478-490`. Everything a monitor can do wrong either adds
a horse before the mark or removes horses after it. A late frame timestamp moves a frame only toward the print part:
`observed_ns` is never earlier than the capture, and the wearer acts only after the text that follows the mark
(`display_window.py:483-494`). So no false pass is added. Two limits: (1) it proves detection at the monitor's size and
conditions on that day, not at the panel's exact size. With M4's window those are close (shares 0.75 to 1.67). (2) The
first line needs only `frames_panel_only > 0` (`display_guide.py:489`). On 357b45b a cold first conversion can thin the
panel-only frames (inventory section 0). That is not specific to the monitor, but a pass with very few panel-only
frames should be reported with its count, which the extraction already prints (`extract_sitting.py:231-233`).

### N3. Shares are angle ratios

Section 0.6 computes "share of crop" as θ / crop angle. The study's "cover" is a linear fraction of the crop's
pixels. For the kb fisheye family (inventory 4.3) an angle ratio is close. For a pinhole it is lower at small θ:
computed, at 47° in a 62° crop the tangent ratio is 0.72, against an angle ratio of 0.76. M4's window keeps a margin
either way.

### N4. 16:10 monitors

A 16:9 slide on a 16:10 screen is letterboxed. Computed: the picture's width is then 0.849 × the screen's width, not
1.51 × its height. That is 0.44 m on a 24-inch 16:10 screen against 0.49 m by the procedure's rule. The owner's tape
measurement in dialog question 2 catches this; the table in the guide should say "16:9 screens".

### N5. Citations checked

Every code citation in procedure section 0 and 4 was checked at its file:line, and each holds: `guide.py:179-184`,
`display_guide.py:94, 173-176, 428-429, 478-490`, `region.py:186-187`, `guided_run.py:68`, `detection.py:273`,
`confirmation.py:82-83`, `contract.py:461-468`, `display_window.py:483-494`, `camera_guide.py:1513-1519, 1620-1627`
(with S6's help-text caveat), and `extract_sitting.py:231-233`. The scope row's quotations match Batch 6 of
`owner-answers-2026-12-06.md` word for word. Tree2 line references checked: `live-capture.md:858`, `:1460`,
`:148-157`, `:850-851`, `:127-128`; `camera-hud.md:272-274`, `:1476-1489`, `:1529-1538`; `poc-scope.md:215`. Arithmetic
checked without error except S1's first item: 0.83 / 1.17 / 1.80 ×, the share table, every row of the screen table,
and 0.233 m for A4.
