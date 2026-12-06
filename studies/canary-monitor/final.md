# The canary (L-D2, row G8) with a fixed monitor: procedure and texts, final version

Coordinator's working file, 2026-12-06. Cloud work only: documents and code were read, two reviews (`break.md`,
`rules.md`) were checked against code and documents, and the edited texts were checked in a scratch copy. Nothing
here touched the headset, and nothing approves a run, opens a gate or accepts a row. **None of the device steps
below has been tried on the headset.**

Tags: **(a)** read in code or documents, with file:line and exact words; **(b)** measured in the cloud (the detector
study and its tables, `tables.md` and `detector-study.json` in this folder; the second reviewer's re-run of 82
detector runs, `break/rerun.json`; the checks of section 6 below, run for this final version); **(c)** not known on
the headset. "Computed" marks arithmetic. "Estimate" marks numbers that rest on the guess of the camera's angle
(`inventory.md` section 4.3: the crop spans about 45 to 62 degrees across, "about ±25 % at least").

Sources (a): code in `<checkout>`, which stands at main **6589156** (#183 merged; the task text's
"main f10b15e, #183 in CI" is out of date). `git diff --stat 357b45b 6589156` over `sightcircuit/camera/`,
`sightcircuit/hud/display_guide.py`, `display_window.py`, `still_panel.py`, `contract.py`,
`sightcircuit/commands/camera_guide.py` and `sightcircuit/detection.py` lists only `camera/first_use.py` and
`camera/recognition_report.py`, which nothing below quotes. So every code quote below holds for the built commit
357b45b. Documents are quoted from tree2 (49dfc8a, which equals main); the card from
`accard3/acceptance-sitting-card.md` ("card:N" is its line); the owner's answer from
`owner-answers-2026-12-06.md`, Batch 6.

---

## 0. What fixes the design (facts the procedure has to respect)

1. **The two cues are the only timing, and they say "print".** (a) `sightcircuit/camera/guide.py:179`
   `CANARY_PANEL_TEXT = "Keep your hands down and look straight ahead at the picture. Do not hold up the print yet"`;
   `:180-181` `CANARY_PRINT_TEXT = ("Now hold the printed picture in front of you, near enough that it covers the picture in the " "headset, and keep it there")`.
   The `in_view` mark and the change to the second text happen on the same 50 ms window tick (`display_window.py:94`
   `TICK_MS = 50`; `:483-494` `tick_run`). The texts stay as built: the sitting runs on one build (SV7), and a new
   build depends on decision 9.
2. **What counts.** (a) `sightcircuit/hud/display_guide.py:478-490`: a frame inside the picture's time with
   `observed >= print_ns` (the `in_view` mark) counts to `frames_print`; every other frame inside the picture's time
   counts as panel-only. `"no_label_while_panel_only": counts["frames_panel_only"] > 0 and counts["label_frames_panel_only"] == 0`,
   `"print_detected": counts["label_frames_print"] > 0`. So **one horse frame before the mark fails the first line;
   one horse frame from the mark to the camera run's end passes the second.** With no `in_view` mark (a late reader,
   `out_of_time`), every frame counts as panel-only. The mark falls on the tick the cue appears; the picture appears
   only after the wearer acts, so the first frames after the mark have no picture.
3. **Only the crop matters.** (a) The detector sees only the region (`region.py:186-187`
   `image = view_bgr(view[top:bottom, left:right], order)`), at threshold 0.5 (`guided_run.py:68`
   `threshold: float = POC_THRESHOLD`, `detection.py:273` `POC_THRESHOLD = 0.5`). "Out of the cameras' view" means
   out of the crop. The region is provisional (card:27, "`REGION=0.07,0.33,0.93,0.97` with rotation 90 is
   **provisional**"); everything below about size rests on the two regions the study used, R1 (0.19,0.33,0.83,0.97)
   and R2 (0.07,0.33,0.93,0.97), which have the same span across (`inventory.md` 4.3). If the sitting's region
   changes, the distance window (item 6) is worked out again before the card is sent.
4. **The wearer cannot see the copy's middle during the run, but can see the monitor's sides.** (a) The picture is
   opaque: `confirmation.py:82-83` "The picture is opaque and covers the middle of the view, about 62 degrees wide,
   so the wearer sits for this run." The panel is 61.9 degrees wide (computed from `contract.py:465-466`
   `panel_width_m: float = 0.9`, `distance_m: float = 0.75`), and its opaque part is about 43.3 degrees tall,
   because the bars above and below the picture are transparent on the box panel (`still_panel.py:129-131`, `if layout is not HUD_CONFIG:`
   then `rgba[..., 3] = 0`; computed). Estimate: the crop lies behind the panel. A 16:9
   monitor in the window of item 6 is about 60 to 85 degrees wide in view (computed), so its sides show around the
   panel. Before Start the panel is not up, so the wearer sees the whole monitor through passthrough.
5. **How big the picture must be, and how small or hidden it must be first.** (b) In the study: horse in at least
   19 of 20 scenes from a picture width of 0.6 of the crop's width (both regions, plain monitor); with mild
   degradations R2 needed 0.7. The re-run found it in 10 of 10 at 1.5 and at 1.8 (plain monitor, both regions), so
   **up to 1.8 of the crop's width the picture is still found; nothing in the cloud limits how near.** Too small: 0.5
   gave 17/20 and 10/20; 0.4 gave 1/20 and 0/20. For the first part: a dark screen gave 0/20 at a picture width of
   1.0 and **1/20 at 0.5** (R1, score 0.62, with a seed photograph of an eagle beside the monitor; reproduced in the
   re-run); a covered screen 0/20; a picture no wider than 0.05 of the crop 0/20; a picture wholly outside the crop
   0/20. Not safe: 20 % of the picture's width inside the crop gave 19/20 and 16/20. A picture dimmed to 0.35 of its
   brightness was still found, so **turning the brightness down is not dark.** Seen at 60 degrees it was found in
   20/20, so an angle does not hide it. Strong blur (sigma 14) and the moire bands as modelled defeated it; whether
   the headset's camera does either is (c). The study's "cover" is a fraction of the crop's pixels and the shares
   below are angle ratios; for a rectilinear crop the share is a little lower (at 47 degrees in a 62-degree crop, 0.72
   against 0.76; computed). The window of item 6 keeps a margin either way.
6. **Distance rule (computed from 5 and from the crop estimate).** The crop's estimate is 45 to 62 degrees, uncertain
   by at least 25 %, so the window is chosen to hold for crops of 45, 62 and 77.5 degrees (62 × 1.25):

   | Eyes to screen, × picture width | Picture's angle | Share of crop (45° / 62° / 77.5°) |
   |---|---|---|
   | 0.65 | 75.1° | 1.67 / 1.21 / 0.97 |
   | 0.90 | 58.1° | 1.29 / 0.94 / 0.75 |
   | 1.00 | 53.1° | 1.18 / 0.86 / 0.69 |
   | 1.15 | 47.0° | 1.04 / 0.76 / 0.61 |

   **The window is 0.65 to 0.9 × the picture's width on the screen, and not nearer than 0.5 m** (estimate). Every
   share in it lies between 0.75 and 1.67, inside what passed in the cloud (0.7 to 1.8). Farther than 0.9 × the
   worst case falls below R2's 0.7. The near limit is not size: the nearest distance at which anything has been
   detected on the headset is a bottle held "about half a metre" away (E106's near hold, `inventory.md` 4.3; the
   distance was instructed, not measured); nearer, the camera's focus is (c).

   On a 16:9 screen the picture (773 × 512 px) is fitted by height, so its width is 1.51 × the screen's height
   (computed). On a 16:10 screen it is about 0.85 × the screen's width; the owner's tape measure decides, not the
   table:

   | 16:9 screen | Picture width | 0.65 × to 0.9 ×, not nearer than 0.5 m |
   |---|---|---|
   | 24-inch | 0.45 m | 0.29 to 0.41 m: cannot meet the window |
   | 27-inch | 0.51 m | 0.33 to 0.46 m: cannot meet the window |
   | 32-inch | 0.60 m | 0.50 to 0.54 m |
   | 43-inch television | 0.81 m | 0.53 to 0.73 m |
   | 55-inch television | 1.03 m | 0.67 to 0.93 m |
   | 65-inch television | 1.22 m | 0.79 to 1.10 m |

   A monitor at the back of a desk, 0.7 to 1.0 m away, is at 1.55 to 2.2 × for a 24-inch screen (computed:
   0.7/0.451, 1.0/0.451), shares 0.47 to 0.81 of a 45 to 62-degree crop by the inventory's own table. That matches
   the owner's own option text, "from a desk it fills less of the view". By the study it is likely to fail.
7. **The other rules.** (a) G8, `docs/live-capture.md:1460`: "no screen showing the Frame's output in the cameras'
   view". A monitor driven by another device and showing only the public picture is not the Frame's output. The
   guide's heading "**No screen in the cameras' view.**" (`docs/guides/camera-hud.md:272`) says more than the
   sentence under it and is narrowed (4(c)). The built plan sentence opens with "Stay seated." (`display_guide.py:173`).
   Only counts, labels, boxes, timings and format metadata are saved (card:12, "Only counts, labels, boxes, timings
   and format metadata are saved or sent."). A screen in view can add the label `tvmonitor` (study: 16/20 and 14/20
   with a dark screen, (b)), which changes no count.
8. **The watch after the run compares the room with the room before it.** (a) `display_window.py:112`
   `WATCH_QUESTION = "Look around. Is the view through the headset the same as before the run?"`, buttons `:106`
   `"Passthrough unchanged", "Something changed"`, and `:113` `CONFIRM_QUESTION = "You said the passthrough picture changed."`
   with "Yes, it changed" / "No, it did not" (`:107`). A confirmed `changed` ends the sitting (card:151). After
   Close, question 5 asks "After the run ended, did anything the run showed stay in view?" (card:137; a Yes ends the
   sitting). A monitor left showing horses after the run differs from the black monitor before it. So in the
   recommended way the monitor goes back to black when the camera run ends, before the questions and the watch;
   frames after the camera run's end do not count (`display_window.py:489-490`, the camera-done text replaces the
   cue once `self.camera.done`).
9. **L-D3 runs before L-D2.** (a) card:1, "The acceptance sitting (L-D3, L-D2, B4, L-D4, L-D5)"; at L-D3 the wearer
   stands or sits "with room to turn the head" (card:39). A press of the presenter during L-D3 would move the show
   without anyone knowing. So the presenter stays on the table until L-D2 and the show is brought back to its first
   slide just before L-D2 is staged.
10. **The cue window's place is not known.** (c) No document or code says where the window sits relative to the
    opaque panel. If the panel hides it, the wearer never reads the second cue. That was equally true of the print.

---

## 1. Candidate procedures

The steps are common to all three candidates except where marked. "The window's text" means the big text
(`display_window.py:489-494`, (a)).

### Common preparation (before the first word)

P1. The owner puts `darknet-horses.jpg` on the device that drives the monitor (the Frame manager has already sent
it, owner-answers Batch 6) and checks its SHA-256 there:
`c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4` (card:71 and `evaluation/seed.json:47`, (a)). On
Windows: `certutil -hashfile darknet-horses.jpg SHA256`; on macOS or Linux: `shasum -a 256 darknet-horses.jpg`.
P2. The device shows nothing of the Frame: no SteamVR mirror, no Steam Link or other stream, no remote desktop of
the Frame, no cast.
P2a. Presenter view is off; the show is on the monitor only (or the device's screen mirrored to it, the same black
slide on both). The device's own screen, if it has one, is closed or turned away from the seat, and nothing else lit
is in front of the seat. (A laptop's presenter view would show the next slide, the horses, and its notes.)
P3. Nothing pops up: notifications off (Do Not Disturb or Focus), screen saver off, sleep and lock "never" for the
sitting, no chat or mail window open on that screen, the cursor hidden or off the screen. The monitor's own power
saving and any "eco" or auto-dimming setting are off.
P4. Brightness at the usual daytime level, not the lowest (low settings often flicker in a camera's picture: general
knowledge, (c)). The room lit as usual, with no lamp or window reflecting on the screen.
P5. Nothing else in front of the seat shows an animal (poster, toy, pet, other screen); no mirror or glass in front
of the wearer could reflect the monitor. (b) In the study, horse was reported without any horses picture twice, both
times beside another animal: a seed picture of giraffes alone (0.99), and an eagle beside a dark monitor (0.62). The
plain room backgrounds gave none.
P6. The seat does not move during the run. The monitor stands straight ahead of it, its centre at eye height, the
eyes 0.65 to 0.9 × the picture's width from the screen and not nearer than 0.5 m (section 0.6), sitting upright as
for the run (not for T, below).

### (K) Facing the monitor, black until the wearer presses

Set-up:
K1. As P6.
K2. On the monitor's device, a slide show of ten slides: slides 1 and 2 plain black, nothing on them (no title, no
slide number). Slides 3 to 10 each hold the picture fitted to the slide's full height on black, not stretched, not
cropped; image compression off when inserting. Advance only on a click or key: no timings, no transitions, no
animations. Where the program offers it, the show ends with a black slide. Black slides are used because a lower
brightness is not dark (section 0.5).
K3. A wireless presenter, with a USB receiver where one is at hand (not Bluetooth), its "next" and "previous" buttons
under the thumb. A mouse only if nothing else is at hand, and then with the program's "menu on right click" option
off and the wheel not touched. The presenter lies on the table, not on the lap, until L-D2 (section 0.9). The
controller is in the other hand for the window.
K4. Dry run before the headset goes on (Part 0): start the show fullscreen from slide 1. Black, press, black, press,
horses, press, horses. Then press "previous" ten times: the show must be back on slide 1, black, and the presses
beyond slide 1 must do nothing (the show must not end). Then leave the presenter untouched for at least 15 minutes
and press "next" once: the show must move to slide 2 and stay black; if that press is lost, a presenter with a USB
receiver is used instead. Press "previous" ten times again and leave the show on slide 1.
K5. After L-D3 and before L-D2 is staged (no run on): the wearer takes the presenter, presses "previous" ten times,
and sees through passthrough that the monitor is black, the show still fullscreen, straight ahead.

At each window text:
- Notice pages, and the plan sentence "...then hold the printed copy up..." (`display_guide.py:173-176`): read them.
  For the wearer, "hold the printed copy up" means "press 'next' three times".
- "Starting the display..." and "Starting the camera reader. Please wait" (`guide.py:193`): hands on the lap, thumb off
  the buttons, face the black monitor.
- "Keep your hands down and look straight ahead at the picture. Do not hold up the print yet": keep still, facing the
  monitor, which is now behind the headset's picture. **No press.**
- "Now hold the printed picture in front of you, near enough that it covers the picture in the headset, and keep it
  there": **press "next" three times**, then keep the head still, facing the monitor.
- "That is all. The run ends by itself" (`guide.py:196`): stay still, facing the monitor; it stays lit (frames to the
  camera run's end still count to the second part, `display_guide.py:481-484`).
- "There is not enough time left for the next step. The run ends by itself" (`guide.py:197`): **do nothing; no
  press.** The monitor stays black (with no `in_view` mark every frame is panel-only; a press would put a horse in
  the first part). A later reader may show no such text and go straight to the next one; "next" is pressed only at
  the second cue.
- "The camera run has ended. The picture stays up until the run ends: keep your hands down and wait"
  (`display_guide.py:428-429`): **press "previous" ten times** (thumb only, hands stay down), so that the monitor is
  black again as before the run; then wait. No other press. The same if the run stops for any reason.
- After the run: the window's questions, the watch, Close, the questions after Close (4(d)). Then the owner switches
  the monitor off with its power button before anything else is staged.

Why three presses over two black slides: one stray press before the cue still leaves the screen black (slide 2), and
at the cue one press lost to a sleeping presenter still reaches a picture slide; both together land on slide 4. Two
stray presses before the cue are not tolerated. Eight picture slides keep the end of the show at least five presses
away, and ten presses of "previous" reach slide 1 from any slide.

First part can fail (a horse seen early) if: two stray presses before the cue; the show not brought back to slide 1
(K5); a thumbnail or presenter view in sight (P2a); another animal in sight (P5; the study's dark-screen false horse
had an eagle beside the monitor); or the late-reader case handled wrongly.

Positive control can fail if: the cue is not seen (section 0.10, (c)); two presses lost, or the presenter's battery
or receiver fails (K4 catches most of it); the head turns away during the second part; the distance outside the
window (section 0.6); real moire, flicker, exposure, glare or focus (c).

Rule conflicts: a screen stands in the cameras' view from the start of the sitting, black except from the cue to the
camera run's end. It shows nothing of the Frame, so G8's clause holds; the guide's heading at camera-hud.md:272 is
narrowed (4(c)). The show is started before the headset goes on and the monitor is switched off with its power
button after Close, so the device's desktop never shows during a run. "Stay seated" holds. The monitor going from
black to bright and back is a change in the room, not in the passthrough; whether it moves the camera's exposure is
(c), and any change of the passthrough picture the wearer sees is handled under the card's rule (b), unchanged and
not softened by any briefing.

Owner's check before Start, without any camera: P1 to P6, K4 and K5. The distance comes from a tape measure: the
picture's width on the screen and eyes to screen.

### (C) Facing the monitor, covered until the wearer uncovers it

Set-up: as P6. The monitor shows the picture fullscreen and fitted, in an image viewer with nothing else on the
screen. A stiff opaque board (corrugated cardboard, foam board) at least 5 cm larger than the whole monitor on every
side, bezel included, leans against the screen or hangs from the top edge by a tape hinge, and cannot slip. Not a
blanket or cloth (a dimmed picture showing through was still found, section 0.5), and not a board smaller than the
screen (20 % of the picture inside the crop was found).

At the texts: as K, except at "Now hold the printed picture...": pull the board down and away to the floor with one
hand, the hand back to the lap, and keep the head still facing the monitor. At "There is not enough time left...":
leave the board where it is. At "The camera run has ended": nothing; the monitor stays lit until it is switched off
after Close.

First part can fail if: the board slips or sags; light leaks through or around it; the board is pulled early.
Positive control can fail if: the board is pulled only partly away; the monitor is knocked; and the risks common to
K. The arm crosses the view for a second or two, which harms nothing.

**C's own risk after the run:** the board cannot be put back by feel, so in the watch and after Close the monitor
shows the horses where it was covered before the run. A wearer who answers the watch "Something changed" and
confirms it ends the sitting (section 0.8). The wearer is told beforehand, factually, that the monitor will show the
horses after the cue until it is switched off after Close; nobody tells the wearer how to answer, and any change of
the passthrough picture counts, whatever its cause. This risk is why K is recommended over C.

Owner's check before Start: with the board on and the room as for the run, look at the board from the seat. No light
from the picture shows through it or around it. Pull it once and put it back, to be sure it comes away cleanly.

### (T) Monitor beside the wearer, out of view, turning to it at the cue

Set-up: the monitor at the wearer's side, at least 90 degrees from straight ahead (the crop is at most about 31
degrees either side of its centre across and about 41 up or down in R2, estimate). It shows the picture fullscreen
all along. Its distance is set so that after the turn the eyes are 0.65 to 0.9 × the picture's width from it and
not nearer than 0.5 m. The wearer sits on a swivel chair.

At the texts: as K, except at "Now hold the printed picture...": turn slowly on the chair to face the monitor; stop
when its sides show equally on both sides of the headset's picture, and hold still. At "There is not enough time
left...": do not turn. At "The camera run has ended" (or if the run stops): turn slowly back to straight ahead, so
that the view is as before the run.

First part can fail if: the wearer turns early; the lit monitor is reflected in glass, a window or a glossy surface in
front (P5); or the monitor sits less far round than planned. Positive control can fail if: the aim after the turn is
off (the wearer aims by the monitor's sides only); the distance after the turn differs from the planned one (the
chair's axis is not at the eyes); the turn eats part of the 10 s; and the risks common to K.

Rule conflicts: the lit screen is out of view during the first part. A large turn during the run is allowed, but fast
turns can make passthrough look as if it lags; a wearer who reports that stops the camera track under the passthrough
rule, which the procedure does not soften. "Stay seated" holds on a swivel chair.

Owner's check before Start: sit, look straight ahead, and confirm the monitor is not in sight even at the edge of the
view through passthrough. Turn once to face it and check the distance. Turn back.

### Considered and not proposed

- Monitor dimmed or brightness 0 for the first part: a dim picture was still found in the cloud (section 0.5).
- Power button at the cue: a monitor waking takes seconds and may show a logo or input banner (general knowledge).
- Image viewer with two files (black, then picture) in place of a slide show: some viewers advance on their own or show
  a filmstrip or file name on key presses. Acceptable only if a dry run shows none of that.
- A second person lighting or uncovering the monitor: no one else is assumed in the documents, and the cue is in the
  headset window, which only the wearer sees.

---

## 2. Recommendation

**Recommended: (K), black until the wearer presses.** The monitor stays straight ahead, where the wearer lined it up
before Start; the only act at the cue is three presses of a button already in the hand, so the head stays where it
was in the first part; and the monitor goes back to black when the camera run ends, so the room in the watch is the
room before the run. One stray press before the cue and one press lost at the cue are tolerated.

**Fallback: (C), covered until uncovered.** It needs only the picture fullscreen in a viewer, with the same placement
and aim as K, but it leaves the monitor showing horses in the watch (C's own risk, above). (T) is for a room where the
monitor cannot stand straight ahead of a seat at the right distance; it has the cleanest first part, the weakest
positive control (aiming by the monitor's sides after a turn) and the most head movement.

**Sizes and distances (estimates; section 0.6):** eyes to screen 0.65 to 0.9 × the width of the horses picture on the
screen, and not nearer than 0.5 m. A 32-inch 16:9 screen at 0.50 to 0.54 m, a 43-inch television at 0.53 to 0.73 m,
a 55-inch at 0.67 to 0.93 m; a 24-inch or 27-inch screen cannot meet it. At that distance the picture is about as
wide as the headset's picture or wider, so its sides may show around it. The window rests on an estimate of the
crop's angle; the 0.6 to 1.8 range is a cloud result on synthetic scenes (b); the 0.5 m rests on the nearest
documented detection; none of it is measured on the headset (c).

**If the monitor cannot be placed in the window:** first move the seat, then the monitor. A larger screen (a
television) at its own distance by the same rule is the same procedure and is allowed: the decision is about a fixed
monitor showing only that picture. If neither works, **L-D2 is not staged that day.** The Frame manager tells the
coordinator, and the owner is asked. A failed canary would stop B4, L-D4 and L-D5 for the day (the owner's rule (2)
of 2026-12-06), and a repeat needs a new approval. Not staging L-D2 has the same effect on the dependent steps, but
it spends no record and leaves no failed run. L-D3 does not depend on L-D2.

**A check before the sitting (put to the owner as question 2 in 4(e)).** The biggest unknown is whether the headset's
camera labels a monitor's picture as horse at the chosen distance. One 30-second recognition run, nothing displayed,
would show it before the canary counts. It would use `camera_guide --script canary` with the sitting's region, turned
90, and `--target-label horse`. (a) `camera_guide.py:1514-1519` offers `canary`, and `:1620-1627` takes `--region`
for every script but `scan`, although its help names only "removal, positions and targets" (`:1520-1522`). The
exact command and record belong on that run's own card, and it runs only on the owner's word at the time; it is not
one of the runs the owner has reopened. That card must tell the wearer that its window's words about a picture in the
headset and a printed picture do not hold in that run: `guide.py:220` "The headset shows a picture of horses. First
keep your hands down and look at it, about 14 seconds." and `guide.py:230` "Have the printed picture beside you, face
down, when you click Start." Nothing is in the headset there, and the print is the monitor. The wearer sees the
monitor directly there (no panel), so the check shows detection at that size and distance, not the aim behind the
panel.

---

## 3. What the positive control proves with a monitor, compared with a print

What the canary as a whole shows (reading of rows L-D2 and G8 and `display_guide.py:453-490`): in the first part the
crop's frames have no horse while the headset shows an opaque picture of horses over the middle of the view, so the
cameras did not pick up what the headset displays. The positive control shows that in the same run, through the same
crop, rotation, detector and threshold, a horse really in the cameras' view is reported. The clean first part is
therefore not explained by a blind path: no frames, a wrong region, a broken detector.

With a monitor, a pass proves the same. The monitor's picture is a real object in the room, imaged by the camera as
a print would be. One frame labelled horse from the mark on is the evidence in both cases.

No false pass is added: everything a monitor can do wrong adds a horse before the mark (the first line fails) or
removes horses after it (the second line fails). A late frame timestamp moves a frame only toward the second part,
and the wearer acts only after the text that follows the mark. The first line needs only `frames_panel_only > 0`
(`display_guide.py:489`); a pass with very few panel-only frames is reported with its count, which the extraction
prints (`extract_sitting.py:231-233`).

What is lost:
- **A failure says less.** With a print, a missing horse after the cue pointed at the path or the aim. With a screen it
  may also come from moire, flicker, exposure or glare (c). In the study, moire as modelled stopped detection at every
  size (b), though its strength was the analyst's choice.
- **The size match.** The print was meant to be held "near enough that it covers the picture in the headset"
  (`guide.py:180-181`). In the window of section 0.6 the monitor's picture is 58 to 75 degrees wide, near the panel's
  61.9; outside it a failure may be about size.
- **The `print_held` answer is read by a rule.** The window's question speaks of a printed picture, so it is answered
  under a reading set beforehand (4(c), 4(d)) and recorded as such.
- **A new way to lose the day.** If the monitor lighting up shifts the passthrough's brightness and the wearer sees it,
  that is a passthrough change and ends the sitting; a print gives off no light. Whether it happens is (c).

What is gained: the monitor sits at 0.5 to 0.9 m for the screens that meet the window. An A4 print would have had to
be held about 0.23 m from the eyes to cover the headset's picture (computed: 0.28 m × 0.83), nearer than any
distance the camera has been used at. With K and C the dark monitor is already in the first part's scene, so the two
parts differ only by the picture.

---

## 4. Exact texts

The texts in 4(a) to 4(c) were applied to a scratch copy of tree2 and checked (section 6). In 4(c), the guide carries
only the way the owner chooses in question 1 of 4(e); the main text is K's, and the C and T replacements follow it.

### 4(a) New row for the table under "Architecture decisions (2026-11-07)" in `docs/poc-scope.md`

Insert after the row "| The engineering assessment's pull request (2026-12-06) | ... |", one line:

```
| The canary's copy on a fixed monitor (2026-12-06) | In the Frame manager's session the owner asked "can i display this fullscreen on a monitor instead?", "this" being the canary's public picture of horses, which the Frame manager had sent so that a print would not hold the acceptance sitting up. Asked then in the coordinator's session "For the canary in the acceptance sitting, the row says the horses picture is shown to the cameras as 'a printed copy held in view for the last 10 s'. You asked whether a monitor can replace the print. The cameras must see no horse for the first 14 s and then the picture close enough to fill the view; if the detector finds no horse then, the canary fails and the alignment step does not follow that day. None of these has been tried on the headset. Which should the sitting use?", the owner answered "Fixed monitor", the option that read "The monitor shows only that picture from another device. It must be dark or out of the cameras' view for the first 14 s, and from a desk it fills less of the view. Same rewrite as the handheld screen, and the most ways to fail." The other options were "Keep the print (Recommended)", "Handheld screen, like the print" and "Decide at the sitting". So at step L-D2 the positive control of rows L-D2 and G8 is the same public picture (`darknet-horses.jpg`, checksum-verified) shown fullscreen on a fixed monitor by a device that shows nothing of the Frame, dark or out of the cameras' view until the window's second cue, in place of a printed copy; the two rows, the [camera HUD guide](guides/camera-hud.md#the-canary-by-window-l-d2-row-g8) and the sitting's card take that wording by a reviewed edit. The condition is unchanged: no `horse` while only the panel shows the picture, and at least one `horse` from the cue to the camera run's end. The window's words are not changed by this answer: its two cues, its plan sentence, its question "Did you hold the printed picture up when the screen asked?" and "Print held" on its result page speak of a print, and the reports keep `frames_print`, `label_frames_print`, `print_detected` and `print_held`; in the sitting they mean the monitor's picture, the guide says how the question is answered, and rewording them waits for a later build (row L12 of the work order). The answer does not decide how the monitor is kept dark or out of the cameras' view until the cue, how near the wearer sits to it, whether a camera check of the monitor runs before the sitting, or which build the sitting uses (decision 9 of [stable version 1](live-capture.md#stable-version-1), still open); how the window's question is answered in the sitting is the coordinator's reading, which the wearer is given before the run, not part of the owner's answer. None of it has been tried on the headset. No run is approved, no gate opens and no row is accepted by this answer; L-D2 still runs only on the owner's word at the time, under its own one-run record. |
```

If questions 1 and 2 of 4(e) are answered before the pull request, the sentence "The answer does not decide ..."
records those answers in the same form (question, label, option text) instead of naming them as open.

### 4(b) `docs/live-capture.md`

**Row L-D2 (tree2 line 858), "What runs" column.** Old:

> the wearer is seated; a printed copy held in view for the last 10 s as the positive control.

New:

> the wearer is seated; the same picture put in the cameras' view for the last 10 s as the positive control, by the owner's decision of 2026-12-06 on a fixed monitor that shows only that picture from a device that shows nothing of the Frame, dark or out of the cameras' view until the window's cue ([scope](poc-scope.md#architecture-decisions-2026-11-07)).

**Row L-D2, acceptance column.** Old:

> no horse while only the panel shows it; the print detected at least once;

New:

> no horse while only the panel shows it; the monitor's picture detected at least once from the cue (`print_detected`);

**Row G8 (tree2 line 1460).** Old:

> at least one `horse` when a printed copy is held in view (the positive control)

New:

> at least one `horse` when the same picture is put in the cameras' view (the positive control: by the owner's decision of 2026-12-06 a fixed monitor showing only that picture from a device that shows nothing of the Frame, dark or out of the cameras' view until the window's cue, in place of a printed copy)

G8's last clause, "no screen showing the Frame's output in the cameras' view", stays as it is.

**The exit-criteria paragraph of "Stable version 1" (tree2 lines 150-157)**, which says decisions 11 and 12 are "two
cases" in which a row's wording may be edited. Old:

> be added to one (the owner added none), and decisions 11 and 12 are two cases
> in which, on the owner's word, a row's wording may be edited by a reviewed
> edit: to name the record that shows a condition, the condition staying as it
> is (decision 11, so edited in rows L-D4 and G10 by the owner's decision of
> 2026-12-06), or to say which solution of B4's step a run uses (decision 12,
> still open).

New:

> be added to one (the owner added none), and decisions 11 and 12 and the
> owner's answer of 2026-12-06 on the canary's copy are three cases in which,
> on the owner's word, a row's wording may be edited by a reviewed edit: to
> name the record that shows a condition, the condition staying as it is
> (decision 11, so edited in rows L-D4 and G10 by the owner's decision of
> 2026-12-06), to say which solution of B4's step a run uses (decision 12,
> still open), or to name what shows the canary's positive control (rows L-D2
> and G8: a fixed monitor in place of a printed copy, the condition staying as
> it is; [scope](poc-scope.md#architecture-decisions-2026-11-07)).

Checked and not made false (left as they are, (a)): SV3 "G8 accepted as written (step L-D2)" (line 164) and the goal
paragraph (lines 95-96) read the row as edited, which the new exit-criteria sentence covers; row L21 (line 831)
describes the item as built and as it was asked; row L12's "any reading of the horse, the print or the bottle" (line
822) is historical; the rule paragraph at lines 850-851 names only the Frame's desktop, the replay window and the
SteamVR mirror.

**Later-build item, in row L12 (line 822)**, where the work order keeps "Left for a later build". Old:

> and staging does not check that a record's alignment comes from a solved B4, so the order of the steps is held by procedure and by each record's approval.

New:

> staging does not check that a record's alignment comes from a solved B4, so the order of the steps is held by procedure and by each record's approval; and the canary's words in the window speak of a printed copy (its two cues during the run, its plan sentence before Start, its question "Did you hold the printed picture up when the screen asked?" and "Print held" on its result page), where by the owner's decision of 2026-12-06 ([scope](poc-scope.md#architecture-decisions-2026-11-07)) step L-D2 shows the picture on a fixed monitor: until a build rewords them they mean the monitor's picture and the [camera HUD guide](guides/camera-hud.md#the-canary-by-window-l-d2-row-g8) says how the question is answered; the plan sentence is an instruction, changed by review alone by the owner's answer of 2026-12-03; the cues and the question are not notices either, and no decision yet says who approves their new words; `tests/test_paired_window.py` pins the plan sentence (`PICTURE_TAIL`); the report's keys `frames_print`, `label_frames_print`, `print_detected` and `print_held` stay. There is no build for this alone, and no commit has the new words, so a move to a newer build under decision 9 does not bring them unless that build includes them.

### 4(c) `docs/guides/camera-hud.md` (K; the C and T replacements follow)

**Preparation of "The canary by window (L-D2, row G8)" (tree2 lines 1476-1480).** Old:

> Staged as in [the canary's picture](#the-canarys-picture-step-l-d2-nothing-camera-derived-displayed),
> with the seed images fetched. Preparation: print the picture the panel
> shows, `.cache/sightcircuit/evaluation/darknet-horses.jpg` (where the fetch
> puts it, checksum-pinned), and put the print beside the wearer, face down,
> before Start. The wearer is seated.

New:

> Staged as in [the canary's picture](#the-canarys-picture-step-l-d2-nothing-camera-derived-displayed),
> with the seed images fetched. Preparation, by the owner's decision of
> 2026-12-06 ([scope](../poc-scope.md#architecture-decisions-2026-11-07)): the
> positive control is a fixed monitor, not a print. The owner sets the monitor
> up; the Frame manager prepares nothing on it. A device that shows nothing of
> the Frame (no mirror, stream, cast or remote desktop of it) shows the
> picture the panel shows, the same file as
> `.cache/sightcircuit/evaluation/darknet-horses.jpg` (where the fetch puts it,
> checksum-pinned), its SHA-256 checked on that device. There a slide show of
> ten slides runs fullscreen on the monitor only, without presenter view:
> slides 1 and 2 plain black, slides 3 to 10 the picture fitted to the slide's
> height on black, advancing only on a press, without timings or transitions.
> The wearer uses a wireless presenter, with a USB receiver where one is at
> hand. The monitor stands straight ahead of the seated wearer, its centre at
> eye height, with the eyes between 0.65 and 0.9 times the width of the
> picture on the screen from it and not nearer than 0.5 m, so that the
> picture is about as wide as the headset's picture or wider (for a 16:9
> screen: a 32-inch at 0.50 to 0.54 m, a 43-inch television at 0.53 to
> 0.73 m, a 55-inch television at 0.67 to 0.93 m; a 24-inch or 27-inch screen
> cannot meet it). The window is an estimate from the camera's guessed angle
> and from the coordinator's cloud study of 2026-12-06 on synthetic scenes
> (not recorded as evidence), in which the picture was found reliably when
> its width was from about 0.6 or 0.7 up to 1.8 times (the widest tried) the
> width of the part of the camera picture that is looked at; the 0.5 m is the nearest distance at
> which anything has been detected on the headset (a bottle held about half a
> metre away). None of it is measured on the headset, and if the sitting's
> region changes the window is worked out again. Until the window's second
> cue the monitor is black: a lower brightness is not dark (a dimmed picture
> was still found in the cloud). Nothing else is on that screen:
> notifications, screen saver, sleep and lock are off on that device, its own
> screen, if it has one, is closed or turned away from the seat, the
> brightness is at its usual daytime level and not the lowest, the room is
> lit as usual with nothing glaring on the screen, nothing else in front of
> the wearer shows an animal, and no mirror or glass in front reflects the
> monitor. The monitor may stand in view, black, from the start of the
> sitting; the presenter lies on the table until L-D2. Before L-D2 is staged
> the wearer takes the presenter and presses "previous" ten times, which
> brings the show back to its first slide, and before Start, with the headset
> on and the picture not yet up, sees through passthrough that the monitor is
> black and straight ahead. The wearer is seated. After the run the monitor
> is switched off before the next step is staged.

**Procedure (tree2 lines 1482-1489).** Old:

> with the panel alone (hands down, looking at the picture), then about 10 s
> with the printed copy held in view, near enough that it covers the
> headset's picture (the positive control). Both steps whole need the run's
> full 30 s with the camera reader ready within 6 s of the camera's start
> (14 s and 10 s); a reader ready within 10 s still begins the print step,
> which is cut short by the run's end, and a later one leaves the print out
> (`out_of_time`: the step needs 6 s left to begin).

New:

> with the panel alone (hands down, looking at the picture; the wearer faces
> the black monitor, which the headset's picture now hides, and does not
> press), then about 10 s with the monitor's picture in view (the positive
> control): at the second cue, "Now hold the printed picture in front of you,
> near enough that it covers the picture in the headset, and keep it there",
> the wearer presses "next" three times and keeps the head still, facing the
> monitor. With two black slides and three presses, one stray press before
> the cue and one press lost at the cue still put the picture on the screen
> at the cue and not before it; any horse before the cue fails "no horse
> while only the panel shows it". When the screen says "The camera run has
> ended", or if the run stops, the wearer presses "previous" ten times, so
> that the monitor is black again as before the run, and waits with the hands
> down; frames after the camera run's end are not counted. Both steps whole
> need the run's full 30 s with the camera reader ready within 6 s of the
> camera's start (14 s and 10 s); a reader ready within 10 s still begins the
> second step, which is cut short by the run's end, and a later one leaves it
> out (`out_of_time`: the step needs 6 s left to begin). The wearer presses
> "next" only at the second cue: if it does not come (the screen may say
> "There is not enough time left for the next step. The run ends by itself"),
> the monitor stays black, since every frame then counts as panel-only.

The sentence that follows in the guide ("The picture then stays up until the display's bound; the wearer waits, and
presses Stop only for a reason to stop, ...") stays.

**The paragraph on the built words** (new, its own paragraph right after the paragraph that ends "acknowledged
updates."):

> The window's words are those of the build: "the print", "the printed
> picture", "the printed copy" and "Print held" in the window, and
> `print_detected`, `frames_print` and `label_frames_print` in the display
> report, mean the monitor's picture in this sitting, until a later build
> rewords them (row L12 of the [work order](../live-capture.md#current-work-order)).
> The question "Did you hold the printed picture up when the screen asked?"
> (`print_held`) is answered Yes if the wearer pressed "next" three times when
> the screen asked; otherwise No, also when the screen never asked.

**Reading paragraph (tree2 lines 1529-1534).** Old:

> Reading row G8 from the two files: the picture report's `picture` block
> gives the first and last presented times; the camera report's frames
> (`detections`, each with `observed_ns`) and its `in_view` mark (the print
> held up) split the frames into panel-only and print; each frame's `labels`
> (the detector's whole answer; the listed `detections` stop at 20) says
> whether it had a `horse`. "No horse while only the panel shows it" is no
> `horse` among the panel-only frames, and the print is detected when one
> print frame has a `horse`.

New:

> Reading row G8 from the two files: the picture report's `picture` block
> gives the first and last presented times; the camera report's frames
> (`detections`, each with `observed_ns`) and its `in_view` mark (the second
> cue, after which the wearer shows the monitor's picture) split the frames
> into panel-only and the frames from the cue on (`frames_print`); each
> frame's `labels` (the detector's whole answer; the listed `detections` stop
> at 20) says whether it had a `horse`. "No horse while only the panel shows
> it" is no `horse` among the panel-only frames, from whatever source, the
> monitor included, and the monitor's picture is detected (`print_detected`)
> when one frame from the cue on has a `horse`. Another label on the monitor,
> `tvmonitor` among them, changes no count; the camera report may list it
> among the frames' labels, which may be saved.

The rest of that paragraph ("Two edges of the reading: "Print held" counts the frames to the camera run's end, ...")
stays. It is why the monitor stays lit until the camera run has ended.

**The screen bullet (tree2 lines 272-274).** Old:

> - **No screen in the cameras' view.** No screen showing the Frame's desktop,
>   the replay window or the SteamVR mirror may be in the cameras' view during
>   a run.

New:

> - **No screen showing the Frame's output in the cameras' view.** No screen
>   showing the Frame's desktop, the replay window or the SteamVR mirror may be
>   in the cameras' view during a run. The canary's monitor is not such a
>   screen: it shows only the canary's public picture, from a device that
>   shows nothing of the Frame, dark or out of the cameras' view except from
>   the second cue of step L-D2
>   ([the canary by window](#the-canary-by-window-l-d2-row-g8)), and it is
>   switched off before the next step, so that the later camera runs do not
>   see it.

**If the owner chooses C ("Covered until you uncover it")**, in the K texts above:
- Preparation: replace "There a slide show of ten slides runs fullscreen ... with a USB receiver where one is at
  hand." with "There the picture is fullscreen in a viewer, with nothing else on the screen, behind a stiff opaque
  board at least 5 cm larger than the whole monitor on every side, which cannot slip and which the wearer pulls away
  to the floor at the cue; a cloth or a board smaller than the screen does not hide it." Replace "Until the window's
  second cue the monitor is black:" with "Until the window's second cue the monitor is covered:". Replace "The
  monitor may stand in view, black, from the start of the sitting; ... sees through passthrough that the monitor is
  black and straight ahead." with "The monitor may stand in view, covered, from the start of the sitting. Before
  Start, with the headset on and the picture not yet up, the wearer sees through passthrough that the monitor is
  covered, with no light of the picture through or around the board, and straight ahead."
- Procedure: replace "faces the black monitor, which the headset's picture now hides, and does not press" with "faces
  the covered monitor, which the headset's picture now hides, and leaves the board where it is"; replace "presses
  "next" three times" with "pulls the board away to the floor"; delete from "With two black slides" through "before
  it; " and capitalise the following "any"; replace "When the screen says "The camera run has ended", or if the run
  stops, the wearer presses "previous" ten times, so that the monitor is black again as before the run, and waits
  with the hands down; frames" with "The monitor then stays lit until it is switched off after Close; frames"; replace
  "The wearer presses "next" only at the second cue" with "The wearer pulls the board away only at the second cue" and
  "the monitor stays black" with "the board stays where it is".
- Built words: replace "pressed "next" three times" with "pulled the board away".
- Screen bullet: unchanged.

**If the owner chooses T ("Beside you until you turn")**, in the K texts above:
- Preparation: replace from "There a slide show of ten slides runs fullscreen" through "a 24-inch or 27-inch screen
  cannot meet it)." with "The monitor stands at the wearer's side, at least 90 degrees from straight ahead, showing
  the picture fullscreen, so that it is out of the cameras' view until the cue; the wearer sits on a swivel chair, and
  after turning to face it the eyes are between 0.65 and 0.9 times the width of the picture on the screen from it and
  not nearer than 0.5 m (for a 16:9 screen: a 32-inch at 0.50 to 0.54 m, a 43-inch television at 0.53 to 0.73 m, a
  55-inch television at 0.67 to 0.93 m; a 24-inch or 27-inch screen cannot meet it)." Replace "Until the window's
  second cue the monitor is black: a lower brightness is not dark (a dimmed picture was still found in the cloud)."
  with "Until the window's second cue the monitor is out of view: no part of it is in sight from the seat facing
  straight ahead." Replace "The monitor may stand in view, black, from the start of the sitting; ... sees through
  passthrough that the monitor is black and straight ahead." with "Before Start, with the headset on and the picture
  not yet up, the wearer sees through passthrough that the monitor is not in sight even at the edge of the view."
- Procedure: replace "faces the black monitor, which the headset's picture now hides, and does not press" with "faces
  straight ahead and does not turn"; replace "the wearer presses "next" three times and keeps the head still, facing
  the monitor." with "the wearer turns slowly on the chair to face the monitor, stops when its sides show equally on
  both sides of the headset's picture, and keeps still."; delete from "With two black slides" through "before it; "
  and capitalise the following "any"; replace "the wearer presses "previous" ten times, so that the monitor is black
  again as before the run," with "the wearer turns slowly back to straight ahead, so that the view is as before the
  run,"; replace "The wearer presses "next" only at the second cue" with "The wearer turns only at the second cue" and
  "the monitor stays black" with "the wearer stays facing straight ahead".
- Built words: replace "pressed "next" three times" with "turned to face the monitor".
- Screen bullet: unchanged.

Not edited, covered by the paragraph on the built words: "What the window shows" (lines 1447-1455, "then the print",
"while the print was held") and line 1580 (it quotes the result page). `docs/guides/camera-guide.md:233-237` quotes
the cues exactly and keeps them.

### 4(d) The L-D2 part of the acceptance card

The coordinator keeps only the way the owner chooses ([K], [C] or [T]) before sending; the K texts are given, with
the C and T wording where it differs.

**Line 40** ("What the wearer needs ready"). Old first sentence: "The printed seed picture (Part 0 step 5) face down
beside the seat, for L-D2." New (the sentence on the bottle stays):

> For L-D2, the canary's monitor set up as in Part 0 step 5, straight ahead of the seat; the presenter lies on the table, not on the lap, until L-D2.

[C]: "...straight ahead of the seat, covered." [T]: "...at the wearer's side, out of view, and a swivel chair."

**Line 41.** Old: "No screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it,
during any run." New:

> No screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it, during any run. The canary's monitor is not such a screen: it shows only the canary's picture, from a device that shows nothing of the Frame; it may stand in view, black, from the start of the sitting, shows the picture only from L-D2's second cue, and is switched off before B4 is staged.

[C]: "black" reads "covered", and "shows the picture only from L-D2's second cue" stays. [T]: "it stands out of the
cameras' view at the wearer's side".

**Part 0 step 5 (line 71).** Old: "**The seed picture.** Expect `c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4`.
Print it on paper (a public test picture, not camera data) and lay the print face down beside the seat." New:

> **The seed picture and the canary's monitor.** Expect `c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4` on the Frame (the command below). The owner puts the same file on the device that drives the monitor (a public test picture, not camera data) and checks it there: on Windows `certutil -hashfile darknet-horses.jpg SHA256`, on macOS or Linux `shasum -a 256 darknet-horses.jpg`; the two must match. By the owner's decision of 2026-12-06 the canary's copy is a fixed monitor, set up by the owner as the corrected guide's preparation says: a slide show of ten slides (two plain black, then eight of the picture fitted to the slide's height on black, no timings, no transitions, no presenter view) run fullscreen from slide 1; a wireless presenter, on the table until L-D2; the dry run (three presses show the horses; ten presses of "previous" bring back the black first slide and do nothing more; after 15 minutes untouched one press of "next" moves the show to the second, black slide; then "previous" ten times again). The device shows nothing of the Frame; its own screen is closed or turned away; notifications, screen saver, sleep and lock are off on it; brightness at its usual daytime level. You see none of this: you ask the questions under Step 2 by dialog and write the answers down.

[C]: from "a slide show" to "again)" reads "the picture fullscreen in a viewer behind a stiff opaque board at least 5
cm larger than the whole monitor, pulled away once and put back". [T]: "the picture fullscreen in a viewer, the
monitor at the wearer's side at least 90 degrees from straight ahead, a swivel chair".

**Step 2, new paragraph before "Before the release, ask the owner ..." (line 220): the dialog before the first word.**

> **Before the owner's first word for L-D2** (after L-D3 and its questions, with no run on), ask these by dialog, one at a time, each choice with the text shown beside it, and write each answer down with its time and the numbers given. Stage nothing for L-D2 until all three are answered with the first choice.
>
> 1. Header "Canary monitor". Question: "For the canary, is the monitor set up like this? It stands straight ahead of your seat with its centre at eye height. It is driven by a device that shows nothing of the Frame, and that device's own screen is closed or turned away. The picture's file on that device gave the same SHA-256 as on the Frame (c8f0a677…dcb4). The slide show runs fullscreen, without presenter view (two black slides, then eight of the horses), and the dry run went as planned. Just now you took the presenter from the table and pressed 'previous' ten times, and through the headset the monitor is black and the show still fullscreen. Notifications, screen saver, sleep and lock are off on that device; its brightness is at its usual daytime level; nothing else is on that screen. Nothing else in front of you shows an animal, and no mirror or glass in front of you reflects the monitor."
>    - "Yes, all of that": "I go on to the distance."
>    - "Not yet": "I wait. Nothing is staged until you tell me it is ready."
>    - "Something differs": "Tell me what. I write it down and ask the coordinator before anything is staged for the canary."
>
> 2. Header "Distance". Question: "Sitting as you will sit for the run, measure the width of the horses picture on the screen (only the picture, not the whole screen) and the distance from your eyes to the screen. Which is true? Please also tell me the two numbers."
>    - "0.65 to 0.9 times, at least 50 cm": "The distance is between 0.65 and 0.9 times the picture's width and at least 50 cm (for a 32-inch screen about 50 to 54 cm, for a 43-inch television about 53 to 73 cm). That is what the card asks."
>    - "Farther than that": "Bring the seat or the monitor nearer, or use a larger screen at its own distance by the same rule, and answer again. If neither works, the canary is not staged today; I tell the coordinator, and the steps that need it wait."
>    - "Nearer than that": "Move back into the range and answer again. Nearer than about 50 cm the camera's focus has never been tried."
>
> 3. Header "What to do". Question: "In this step the window's words about a printed picture mean your monitor. When the screen says 'Keep your hands down ... Do not hold up the print yet', keep still, facing the monitor, and do not press. When it says 'Now hold the printed picture in front of you ...', press 'next' three times and keep your head still, facing the monitor. When it says 'The camera run has ended', or if the run stops, press 'previous' ten times, so that the monitor is black again as before the run, and wait with your hands down. If the second text never comes (the screen may say 'There is not enough time left for the next step'), do not press 'next'. The window will ask 'Did you hold the printed picture up when the screen asked?': answer Yes if you pressed 'next' three times when the screen asked; otherwise No. A freeze, black, grey, green, a colour change over the whole view or judder counts as a passthrough change, as always, whatever its cause. Stay seated."
>    - "Understood": "I go on when you give your word for this step."
>    - "A question first": "Ask me. I answer from the card, or ask the coordinator."
>
> For [C], question 1 reads "...It stands straight ahead of your seat with its centre at eye height. It is driven by a device that shows nothing of the Frame, and that device's own screen is closed or turned away. The picture's file on that device gave the same SHA-256 as on the Frame (c8f0a677…dcb4). The picture is fullscreen in a viewer, behind a stiff board at least 5 cm larger than the whole monitor; you looked at the board from your seat and no light of the picture shows through or around it; you pulled it away once and put it back. ..." (the last three sentences as for K). In question 3, "do not press" reads "leave the board where it is"; "press 'next' three times" reads "pull the board away to the floor"; the sentence on 'previous' reads "After that the monitor shows the horses until it is switched off after Close."; "do not press 'next'" reads "leave the board where it is"; the Yes rule reads "if you pulled the board away when the screen asked".
>
> For [T], question 1 reads "...It stands at your side, at least 90 degrees from straight ahead, showing the horses fullscreen, and from your seat facing straight ahead you cannot see it even at the edge of the view; you turned once to face it and back. ..." (the device, file and room sentences as for K, without the presenter and slide-show sentences). In question 2, "Sitting as you will sit for the run" reads "Turned to face the monitor as you will at the cue". In question 3, "do not press" reads "do not turn"; "press 'next' three times and keep your head still, facing the monitor" reads "turn slowly on the chair to face the monitor, stop when its sides show equally around the headset's picture, and keep still"; "press 'previous' ten times, so that the monitor is black again as before the run," reads "turn slowly back to straight ahead"; "do not press 'next'" reads "do not turn"; the Yes rule reads "if you turned to face the monitor when the screen asked".

**Line 220 (the screen question before the release).** Keep it as written. Add after it, for L-D2 only:

> Then, for L-D2, ask by dialog: header "Monitor dark", question "Through the headset, before you start: is the canary's monitor straight ahead of you and black, as you set it up?", choices "Yes, black and straight ahead" ("I release when you tell me to.") and "No" ("Tell me what is wrong; I do not release until you have put it right and answered Yes."). Write down the answer and its time.

[C]: "black" reads "covered, with no light of the picture showing". [T]: "is the canary's monitor out of your sight,
even at the edge of the view, as you set it up?", choices "Yes, out of sight" and "No".

**Line 234.** Old: "The window (the wearer seated, the print face down beside them; ..." New: "The window (the wearer
seated facing the canary's monitor, its slide show on the black first slide, the presenter on the lap; ..." [C]:
"...facing the canary's monitor, covered by its board; ...". [T]: "...on a swivel chair, the canary's monitor at the
side, out of view; ...".

**Line 256, "The run" and "The window's questions".** Old: "**The run:** the screen asks first for hands down,
looking at the picture (about 14 s), then to hold the printed copy up so that it covers the headset's picture (about
10 s);" New:

> **The run:** the screen asks first for hands down, looking at the picture (about 14 s): the wearer faces the black monitor and does not press; then, in the build's words, to hold the printed copy up so that it covers the headset's picture (about 10 s): the wearer presses "next" three times and keeps still facing the monitor; on "The camera run has ended" (or if the run stops) the wearer presses "previous" ten times, so that the monitor is black again; if the second text never comes, the wearer does not press "next";

Old: "\"Did you hold the printed picture up when the screen asked?\" (`print_held`)." New:

> "Did you hold the printed picture up when the screen asked?" (`print_held`), answered as the wearer was told in question 3 (Yes: pressed "next" three times when the screen asked; otherwise No).

[C] and [T]: the acts as in question 3 for that way.

**What the wearer does at each text of the window (add after "The run", as a table; K):**

| The window shows | The wearer |
|---|---|
| Last notice page: "...then hold the printed copy up..." | Reads it; "hold the printed copy up" means press "next" three times |
| "Starting the display..." / "Starting the camera reader. Please wait" | Hands on the lap, thumb off the buttons, facing the black monitor |
| "Keep your hands down and look straight ahead at the picture. Do not hold up the print yet" | Keeps still, facing the monitor (now hidden by the headset's picture); no press |
| "Now hold the printed picture in front of you, near enough that it covers the picture in the headset, and keep it there" | Presses "next" three times; keeps the head still, facing the monitor |
| "That is all. The run ends by itself" | Stays still, facing the monitor; the monitor stays on |
| "There is not enough time left for the next step. The run ends by itself" | Does nothing; no press |
| "The camera run has ended. The picture stays up until the run ends: keep your hands down and wait" | Presses "previous" ten times (the monitor goes back to its black first slide), thumb only, hands stay down; then waits; no other press |
| The two questions, the watch, Result, Close | As the card says; `print_held` answered by the rule of question 3 |

[C]: the cue row reads "Pulls the board away to the floor; keeps the head still, facing the monitor"; the
"camera run has ended" row reads "Waits, hands down; the monitor stays lit". [T]: the cue row reads "Turns slowly to
face the monitor; keeps still"; the "camera run has ended" row reads "Turns slowly back to straight ahead; then
waits".

**After Close, two more questions** (after the five of "How every step goes", item 9, same manner, word for word with
times; no template field: they go to the evidence entry as the wearer's account and decide nothing):

> 6. "Before you pressed 'next', could you see any part of the monitor around the headset's picture, and was it black?" (Yes, black / Yes, not black / I could not see it)
> 7. "After you pressed 'next', did you see the horses on the monitor around the edges of the headset's picture?" (Yes / No / I could not see it)
>
> Then the owner switches the monitor off with its power button and moves the seat back as needed for B4. Before staging B4, ask "Is the canary's monitor switched off?" and stage B4 only on Yes.

[C]: "pressed 'next'" reads "pulled the board away", and question 6 asks "was it covered, with no light showing?".
[T]: question 6 reads "Before you turned, was the monitor out of your sight?" and question 7 "After you turned, did
you see the horses on the monitor around the edges of the headset's picture?".

**Line 264 (Read by the rule).** Unchanged in its lines: `print_held` `yes` stays, read as question 3 says. Add at its
end:

> `print_detected` and `frames_print` name the frames from the second cue to the camera run's end; at this step they are the monitor's picture (the owner's decision of 2026-12-06). A "Yes, not black" to question 6, or a No to question 7, is sent with the step's files and does not change how the list is read.

**What the Frame manager reports after L-D2** (add to "Send me" for this step): the answers to the three dialog
questions and to "Monitor dark", with times; the owner's two numbers (picture width, eyes to screen); which way was set
up ([K], [C] or [T]); answers 6 and 7 word for word; and the extraction's whole output as usual, which includes the
camera report's `labels_seen` and `guide.out_of_time` and the canary's counts with the number of panel-only frames
(`extract_sitting.py:231-233`). Nothing else is measured or saved: no photograph of the set-up, no pixel.

### 4(e) Questions for the owner (at most two)

**Question 1.** Header "Hide monitor".

"For the canary in the acceptance sitting, the monitor with the horses must give the cameras nothing to see for the
first 14 seconds, then show the picture straight ahead of you until the camera part ends. During the run you cannot
see the middle of the monitor, because the headset's own picture of horses covers the middle of your view. How should
the monitor be kept from showing the picture until the window's cue?"

- "Black until you press (Recommended)": "The monitor stands straight ahead and runs a slide show: two black slides,
  then the horses. At the cue you press 'next' three times on a presenter in your lap, so your head does not move; when
  the camera part ends you press 'previous' ten times and the monitor is black again, as before the run. One stray
  press before the cue and one press lost to a sleeping presenter are both allowed for; the presenter is tested after
  a long wait beforehand. If the monitor lighting up changes the passthrough's brightness and you see that, it counts
  as a passthrough change."
- "Covered until you uncover it": "The monitor stands straight ahead showing the horses behind a stiff board larger
  than the screen. At the cue you pull the board away. No slide show is needed, but the board must let no light
  through and must not slip, and after the run the monitor still shows the horses, which you may see as a change when
  the window asks whether the view is the same as before the run. If the monitor lighting up changes the
  passthrough's brightness and you see that, it counts as a passthrough change."
- "Beside you until you turn": "The monitor shows the horses at your side, out of the cameras' view. At the cue you
  turn on your chair to face it, and when the camera part ends you turn back. Nothing to press or uncover, but you aim
  at a monitor whose middle you cannot see, and a fast turn can look like a passthrough change."

**Question 2.** Header "Check first".

"A cloud test suggests the detector finds the horses only when the picture fills well over half of the part of the
camera picture it looks at. So how near you sit to the monitor matters, and none of this has been tried on the
headset. Do you want one short camera check before the acceptance sitting, with nothing shown in the headset? You
would sit at the monitor as planned and show the horses at the screen's cue for about 10 seconds, so that we learn
whether the camera finds them from where you sit."

- "Yes, check first (Recommended)": "About 30 seconds of camera, on your word at the time, in a sitting where the
  camera checks are done, like the positions run you added. Only counts and labels are kept. Its screen's words speak
  of a picture in the headset and a print; I tell you beforehand what they mean. If the horses are not found, the
  distance or the screen is changed before the acceptance sitting instead of losing the camera steps that day."
- "No, go straight to the sitting": "No extra run. If the canary does not find the horses that day, the alignment and
  camera-box steps do not follow that day, and a repeat needs a new approval."

---

## 5. What stays unknown (c)

- Whether the headset's camera labels a lit monitor's picture as horse at 0.5 to 0.9 m: moire, flicker, exposure,
  glare and focus on the headset are not known. The study's moire and blur strengths were the analyst's choices.
- The crop's angle (45 to 62 degrees, an estimate uncertain by at least 25 %), hence the distance window; and whether
  the crop is centred on straight ahead.
- Whether the camera's focus holds at 0.5 m (nothing nearer than about half a metre has been detected on the headset).
- Where the window with the cues appears relative to the opaque panel, and whether the wearer can read the second cue.
- Whether the camera's exposure shifts when the monitor lights, and whether the wearer then sees a change in
  passthrough.
- Whether the owner's presenter loses its first press after a wait, and whether "previous" on the first slide does
  nothing in the owner's program (K4 tests both on the device, not the headset).
- Whether a dark monitor is labelled `tvmonitor` on the headset (allowed either way).

---

## 6. Verification of the final texts (b)

Fresh scratch copy: `cp -a .../scratchpad/ans/tree2 .../scratchpad/canary/final-copy`; no git command was run inside
it. 4(a), 4(b) and 4(c) (the K texts) were applied by `.../scratchpad/canary/tools/apply_final.py`, which reads the
texts from this file; every old text was found exactly once (whitespace-insensitive), and only
`docs/live-capture.md`, `docs/guides/camera-hud.md` and `docs/poc-scope.md` differ from tree2 (`diff -rq`, `.git`
and pycache excluded). The built bridge was copied into the copy's ignored `artifacts/` so that the guide tests run.
(Run twice, the second time on a new copy after a wording fix in the preparation; the table gives the second run.) Each command alone, under `nice -n 19`, single-threaded:

| Command (in final-copy) | Result |
|---|---|
| `python3 scripts/check_docs.py` | `Documentation links and compatibility anchors are valid.` exit 0 |
| `python3 scripts/generate_status.py --check` | no output, exit 0 |
| `unittest tests.test_gates` | `Ran 7 tests in 13.687s OK` |
| `unittest tests.test_workflows` | `Ran 20 tests in 0.255s OK` |
| `unittest tests.test_check_docs` | `Ran 14 tests in 0.038s OK` |
| `unittest tests.test_generate_status` | `Ran 17 tests in 0.124s OK` |
| `unittest -v tests.test_camera_hud_command.GuideAndTemplateTests` (the guide's commands and its pinned sentence "No screen showing the Frame's desktop, the replay window or the SteamVR mirror may be in the cameras' view") | `Ran 3 tests in 0.042s OK` |
| `unittest tests.test_camera_hud_command` (whole module) | `Ran 66 tests in 13.032s OK (skipped=42)`; the skips need the OpenVR SDK checkout and g++, and none reads a document |

Nothing failed. The C and T replacements of 4(c) were not applied to the copy; they add no link and no command
block. `check_docs.py` and `test_workflows` run `git ls-files` inside the copy themselves (read-only).

---

## How the two reviews were decided

Both reviews were checked against the code and documents; every finding below was either confirmed or rejected on
that check, not taken on trust.

- **Where they agree** (the check run's misleading texts: break S6 and rules S8): merged into one paragraph in
  section 2 and one sentence in owner question 2.
- **Briefing about the monitor lighting up** (break M1's C text and S8 against rules S7). Rules S7 is right that the
  wearer cannot see the monitor's middle light up and that telling the wearer "the monitor lighting up is part of the
  room" invites putting a seen change down to it. Applied: rules S7's wording in dialog question 3 ("counts as a
  passthrough change, as always, whatever its cause"). Break S8's point is applied as the strict rule only (a
  brightness change the wearer sees counts), in section 3 and in owner question 1, which tells the owner of a risk and
  does not soften the rule.
- **C after the run** (break M1's C text against rules S7). Break M1 is right that C leaves the monitor showing horses
  in the watch (confirmed: `display_window.py:112`, card:151, card:137). Its C remedy, telling the wearer to "answer
  those questions about the passthrough picture itself", steers the answer, which rules S7 and the standing rule
  forbid. Decided: no instruction on how to answer; the wearer and the owner are told the fact and the risk (section
  1 C, owner question 1), and K, which avoids it, stays recommended.
- **The guide's variant** (rules M2; break did not address it): the guide carries only the way the owner chooses.
  4(c) gives K's text and exact C and T replacements, so no text has to be written after the answer.
- **The distance window** (break M4; rules checked only the old window's arithmetic, which is right as arithmetic):
  break M4 is right that 0.85 to 1.15 × does not hold across the stated uncertainty (computed: at 1.15 × a 77.5-degree
  crop gets 0.61) and that the old near limit rested on a gap the re-run closed (1.5 and 1.8 found in 10/10, checked
  in `break/rerun.log`). Applied with one change: the floor is 0.5 m, not 0.4 m (see "Findings not applied").

---

## Findings not applied

- **break M3 as written** ("the owner ends the slide show and starts it again from slide 1"): applied in another form.
  The finding is right (card:1 puts L-D3 first; a stray press there would be unseen). Ending and restarting the show
  puts the device's editor or desktop on the monitor and needs the wearer to work the device with the headset on;
  ten presses of "previous", tested in the dry run (K4), bring the show back to slide 1 with the presenter alone, and
  also wake it a few minutes before the cue. The presenter on the table until L-D2 is applied as written.
- **break M4's floor "not nearer than about 0.4 m"** and its screen table (24-inch at 0.40 to 0.41 m, 27-inch at
  0.40 to 0.46 m): not applied. The nearest documented detection on the headset is a bottle held "about half a metre"
  away (`inventory.md` 4.3, E106's near hold); 0.4 m is below anything tried, so the floor is 0.5 m. Consequence,
  stated in the texts: 24-inch and 27-inch screens cannot meet the window.
- **break M1's C remedy** ("Answer those questions about the passthrough picture itself and about the headset's own
  picture"): not applied; it steers the wearer's answers (rules S7; the standing rule that any change to the
  passthrough image stops the camera track). Replaced by a factual statement of what the monitor will show and a
  disclosed risk.
- **break M1's "Presses 'previous' six times"**: changed to ten, because under break M2 the show has ten slides and
  ten presses reach slide 1 from any of them.
- **break M4's sentence for section 0.6, "(re-run of 2026-12-06, 20 of 20)"**: corrected to "10 of 10" at each of 1.5
  and 1.8 (5 scenes × 2 regions each, `break/rerun.log`).
- **break S9's angle "2·atan(0.59/0.85) = 69°"**: the arithmetic mixes a screen half-width with a ratio; the point
  (the monitor's sides show around the panel) is applied in section 0.4 with the new window's numbers (about 60 to 85
  degrees, computed for 16:9 screens at 0.65 to 0.9 ×).
- **rules N2 (a pointer from "What the window shows" to the built-words paragraph)**: not applied; optional, and the
  built-words paragraph sits in the same section about 30 lines later.
- **procedure.md's two optional sentences** (after `live-capture.md:851`, and in `docs/guides/camera-guide.md`):
  not applied; neither review asked for them, the guide's screen bullet and the built-words paragraph cover them, and
  the smaller edit is kept.
- **rules N3 and break N3 (tangent against angle ratio)**: noted in section 0.5, nothing to change; the window keeps a
  margin either way.
- **break N5, rules N9 and N10** are confirmations with nothing to apply.

---

## What remains unknown until the headset

- Whether the camera finds the monitor's horses at 0.5 to 0.9 m (moire, flicker, exposure, glare, focus).
- The crop's real angle and centre, on which the distance window rests.
- Whether the wearer can read the second cue beside the opaque panel.
- Whether the monitor lighting up or going black shifts the passthrough's brightness, and whether the wearer sees it.
- Whether a dark monitor gives `tvmonitor` or a false horse on the headset.
