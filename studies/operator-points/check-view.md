# Check of analysis-view.md (points 10 and 11)

Checked against: code at <checkout> (HEAD 6589156; `git diff --stat 357b45b HEAD` on boxes.py,
contract.py, display_guide.py, display_window.py, camera/guide.py, box_scenes.py, still_panel.py, box_render.py,
synthetic_rows.py and tools/overlay_bridge_rendering.cpp prints nothing, so every code line below holds on the
headset's build); documents in tree2 (49dfc8a); the draft card (524 lines); the owner's answers of 2026-12-06; the
Frame manager's reports; E113, E114; and the canary procedure, which now exists
(scratchpad/canary/final.md and procedure.md; the analysis says neither existed when it read).

Tags: (read) file:line read by me; (computed) arithmetic from read values; (FM) reported by the Frame manager, not
verified from the cloud; (not known).

## What holds (re-checked, no change needed)

- No label filter on the display (read): `camera_boxes` drops only invalid, below threshold (boxes.py:250),
  unnamed, outside the region (:258-259), off the panel, duplicate, over the cap (:270). `max_boxes: int = 5`
  (contract.py:464). `--target-label` help "--camera: a class of the detector for the report's G10 window verdict"
  (camera_hud.py:1852-1853); "Its intervals have a budget of their own" (camera_stage.py:372). Names are drawn on
  the panel, up to sixteen characters (box_render.py:29, contract.py:477), so "tvmonitor" shows whole.
- The window's questions say "the box" (display_guide.py:82, :88, :90; same at 357b45b).
- Labels today (FM, drafts): E113 "bottle, cat, person, tvmonitor" (e113.md:122); E114 `labels_seen` "bottle, car,
  cat, dog, person, tvmonitor" (e114.md:106); out of view "tvmonitor in 12 (0.99)" (e114.md:177). The analysis's
  "car, cat or dog" is right.
- Panel and picture (read): head-fixed, `SetOverlayTransformTrackedDeviceRelative(handle,vr::k_unTrackedDeviceIndex_Hmd,&matrix)`
  (overlay_bridge_rendering.cpp:79-80); `panel_width_m: float = 0.9`, `distance_m: float = 0.75`,
  `opacity: float = 1.0` (contract.py:465-469); letterbox with transparent bars (still_panel.py:9, :21-22).
  (computed) 62 by 43 degrees: correct.
- The window sets only its size, `self.resize(*(size or (1280, 800)))` (display_window.py:299). The cue is the big
  text (display_window.py:489-494). The canary's steps advance by clock, 14000 and 10000 ms (guide.py:182-184).
- A missed cue gives `label_frames_print` 0, L-D2 fails, and under S(2) B4, L-D4 and L-D5 do not run that day;
  an early sight of the picture puts a horse in the panel-only frames. Both correct (final.md 0.1 says the same).

## Findings

### must_fix 1 (point 11, analysis section 2 "L-D3 shows where the panel is", and Edit 3): the square of the corner boxes is narrower than the opaque picture

Where: analysis line 134, "(computed) A window outside the square of corner boxes is outside the opaque picture",
and the check text of Edit 3 (analysis line 163-164).

Problem: wrong at the left and right. The corner boxes sit `ORIENTATION_INSET = 6` sixty-fourths in from each
edge (box_scenes.py:36) (read). The seed picture is 773 by 512 and is letterboxed into the 512 by 512 tile, so it
fills the tile's whole width and 339 of its 512 rows (still_panel.py letterbox) (computed). So at the sides the
opaque picture reaches 6/64 beyond the outer edges of the corner boxes: half-angles 31.0 against 26.0 degrees, a band
about 5 degrees wide on each side (computed). A window whose Stop button lies just outside the square on the left or
right would be hidden at L-D2, after a truthful Yes at L-D3. Above and below the check is safe: the picture's top
and bottom are 10.8/64 in from the edge, inside the boxes' 6/64 (computed).

Replacement for the check sentence in Edit 3 (the instruction to the wearer):
"... see whether you can read the window's text and see its Stop button outside the square that the four corner
boxes mark. If the text or Stop is to the left or right of that square, it counts only if it is farther out than
the width of the large box at the top left (L-D2's picture reaches a little beyond the corner boxes at the sides).
Above or below the square, outside it is enough."
And the question after Close becomes: "With your head pointed the way you will face for the canary, were the
window's text and its Stop button outside the square of the four corner boxes, and, at the left or right, farther
out than the width of the large top-left box? Yes or no."

### must_fix 2 (point 11, all four edits): the analysis assumes the canary is done by turning the head; the written procedure keeps the head still

Where: analysis section 3 ("most likely by turning the head"), Edit 1, Edit 3's remedy, Edit 4.

Problem: the canary procedure is now written. Its recommendation is (K): the monitor straight ahead of the seat,
black, and at the second cue the wearer presses "next" on a presenter, keeping "the head still, facing the
monitor" (final.md, procedure K, "At each window text"; "Recommended: (K)", procedure.md:245-247). The turning
variant (T) is a fallback only (procedure.md:251-252). Consequences:
- Edit 4's "After the second part ... face the first way again, so that Stop is in sight" has no meaning under K
  and would move the head while frames still count (final.md: frames to the camera run's end count to the second
  part).
- Edit 3's remedy "or else to turn their seat so that the window lies farther to one side" breaks K's set-up:
  the monitor must stand straight ahead of the seat at a measured distance (final.md P6, K1). The Frame manager
  would be asked to change the canary's geometry with no way to re-measure it.
- Edit 1's "the way the canary's procedure has you face for its first part" is right in spirit; under K it is
  "facing the monitor, straight ahead, in the canary's seat". The presenter must lie on the table during L-D3
  (final.md 0.9).

Replacement for Edit 1 (replacing card line 39):
"- Seated for L-D3 and L-D2, on the same chair, which does not move between them, facing the canary's monitor
straight ahead as L-D2's set-up describes; the presenter lies on the table during L-D3. L-D2's picture is opaque,
about 62 degrees wide and 43 degrees tall in the middle of the view, and moves with the head. L-D3's panel is the
same panel, so L-D3 shows where the window falls (Step 1). Standing or seated for B4, L-D4 and L-D5, with room to
turn the head."

Edit 3's remedy and Edit 4: replaced in must_fix 3 and 4 below.

### must_fix 3 (point 11, Edit 4): the fallback sentence contradicts itself, misstates what follows, and weakens the Stop instruction

Where: Edit 4, analysis line 169-170.

Problem: (1) "If you cannot read the window when the picture is up, ... press Stop if you can see it" asks the
wearer to press a button in the window they have just said they cannot see. (2) "that run then does not count, and
nothing is lost by waiting" is false: the record is spent once Start is granted (card line 493); the step is read
by its list (rule (c), card line 159), `label_frames_print` 0 fails it, and under S(2) B4, L-D4 and L-D5 do not run
that day. Telling the owner otherwise misleads them, and "does not count" is not the Frame manager's or the
wearer's call. (3) "keep your hands down ... until the picture is gone" for up to 130 s, with no Stop in sight,
leaves no way to act on a passthrough change; the last notice page tells the wearer to press Stop at any passthrough
change (card line 127), and the passthrough rule must not be softened. The way to stop without the window is point
1's agreed signal, which this text must name, not replace. (4) "about ten seconds" invites the counting the same text
forbids.

Replacement for Edit 4 (after card line 256), written for K; the brackets are the only words that change if the
owner's set-up is C or T:
"Before the window opens (with the other instructions of this step), show the wearer in a dialog, with the one
choice "Understood", and write down the time: "During the canary, keep facing the monitor as you did when you
checked the window at the boxes. Do the second part [press "next" three times] only when the window's text tells
you to, never by counting seconds. If at any time you cannot read the window's text or see Stop, do nothing with the
presenter and keep facing the monitor; the canary will then fail and the camera steps after it will not run today.
If the passthrough changes and you cannot see Stop, [the agreed signal of point 1, e.g. take the headset off]."
After Close, besides the five questions, ask: "Could you read the window's text and see Stop all through the
picture's time? Yes, no, or only part of the time." Write the answer word for word with its time. It changes nothing
in the reading of L-D2 (line 264)."

### must_fix 4 (point 11, Edit 3): the re-check after a No has nothing to compare against

Where: Edit 3, the "With No" branch (analysis line 166).

Problem: "Is the window now well outside where the corner boxes reached?" is asked after L-D3 has ended. The boxes
are gone, and nothing may be displayed between steps ("Nothing displayed or opened between steps except the next
step itself", card line 511). The wearer would answer from memory, and a wrong Yes produces exactly the failure the
check exists to prevent. Moving the gamescope window is also not known to be possible (the code sets no position;
display_window.py:299), and turning the seat is excluded (must_fix 2).

Replacement for the two bullets after the question in Edit 3:
"- With Yes, L-D2 goes on as written.
- With No or "I cannot tell": L-D2 is not staged on this card. Under rule S(2) B4, L-D4 and L-D5 then do not run
today (B4 needs L-D2); the Stop run still runs last, on the owner's words. Do not ask the wearer to move the window
or the chair. Tell me the answer with its time."

### must_fix 5 (point 10, Edit 3): the Frame manager cannot know at Close that the wearer answered No in the window

Where: Edit 3 of point 10 (analysis line 81), "If the wearer answered No in the window ... ask after Close".

Problem: the Frame manager cannot see the window (FM point 1: "I cannot see the headset's view"). The questions
after Close come at item 9 (card line 129), before the extraction at item 10 (card line 140); the window's
`gone_on_turn_away`, `gone_out_of_view` and `back_in_view` reach the Frame manager only through the extraction. The
condition cannot be evaluated when it applies.

Replacement (after card line 409 for L-D4 and after line 473 for L-D5, asked every time, among the questions after
Close):
"Ask also: "During the run, did you see boxes with a name other than bottle? Yes, no, or I cannot tell." and "When
you answered the window's questions about the box and where it sat, did you answer about the box named bottle? Yes,
no, or I could not tell which box was which." Write both answers word for word with their times and send them. They
change nothing: the window's answers stand as given and the step is read by its list as written."

### must_fix 6 (point 10, Edit 2): the instruction covers only "gone" and "came back"; the place questions can trigger rule (f) on the wrong box

Where: Edit 2's wording (analysis line 78): "When a question asks whether the box was gone or came back, answer about
the box named bottle only."

Problem: every other question about the box also says only "the box": `boxed_and_named`,
`boxed_through_the_minute` (display_guide.py:81, :86-87), the place questions "On the bottle" / "Touching it" /
"Off it" / "No box" (card lines 409, 473), the question after Close "Where did the box sit relative to the bottle"
(card line 409) and the L-D5 agreement (line 473). A centre answer "Off it" given about a `person` or `tvmonitor`
box is rule (f): L-D5 is not staged and B4 is to be repeated (card line 165; S(3)). The analysis's own facts (person
in 19 of 20 centre frames, e114.md:172) make this the likeliest wrong-box answer.

Replacement for the quoted words in Edit 2:
"In this run only the box named bottle counts. Boxes with other names, for example person or tvmonitor, may appear
and stay; every question about the box, in the window and after it (whether the bottle was boxed, where the box sat,
whether it was gone or came back), means the box named bottle only."

### should_fix 1 (points 10 and 11): "tell the wearer, in these words" has no channel as written

Where: point 10 Edit 2; point 11 Edit 3 and Edit 4.

Problem: there is no audio (FM point 1). Today every word and answer went by the Frame manager's dialog (FM point 2;
20261206T183110Z-30799.md: "13:24 heat, after I gave the temperatures: "Go on now" (the other choices: ...)"). The
edits also put the instructions "before the release", inside the 600 s hold that point 3 says is already crowded.

Replacement: in each of these edits, "Before the release, besides the screen question, tell the wearer, in these
words:" becomes "Before the window opens, show the wearer in a dialog, with the one choice "Understood", and write
down the time:". Point 11's Edit 3 is at L-D3, which has no screen question (card line 220 asks it before camera
steps only); drop "besides the screen question" there.

### should_fix 2 (point 11, Edit 2, new condition 10): its consequence is unfounded and it contradicts "Who checks"

Where: analysis lines 156-160 and 172.

Problem: (1) "With "It moved with my head", L-D2 does not run on this card" has it backwards. A window that moves with
the head keeps a fixed place relative to the head-fixed picture, so the L-D3 check then decides with certainty; it is
a world-fixed window whose place depends on where the head points. Stopping L-D2, and with it B4, L-D4 and L-D5 under
S(2), on a recalled answer costs the day's camera steps for nothing. (2) "The coordinator reads condition 10's
answers before issuing the card" (line 172) contradicts a card condition that the Frame manager applies after the
card is issued. (3) The owner's recall adds nothing the L-D3 check does not settle on the day.

Replacement: drop condition 10 from the card. If the coordinator wants the owner's recollection, it asks through the
Frame manager before issuing, as information only, and the card says nothing about it. "Who checks" becomes: "The
wearer, the only one who can see it: at L-D3, and again in the question after L-D2's Close. The Frame manager asks,
records, and stages L-D2 only after a Yes at L-D3."

### should_fix 3 (point 10, owner question): it leaves out that the canary's monitor stands straight ahead of the canary's seat, and its recommendation does not weigh that

Where: analysis lines 84-87.

Problem: under the canary procedure (K) the monitor stands straight ahead of the canary's seat at eye height, and is
switched off after Close (final.md P6, K1, "Then the owner switches the monitor off"). A dark monitor is still named
tvmonitor in 16 and 14 of 20 frames in the cloud study (final.md, procedure.md:166; synthetic images, not headset
data). If L-D5 is done from that seat, "Keep your head still. Hold the bottle straight ahead" (display_guide.py:118)
puts a monitor box behind the bottle for the whole minute, and boxes near each other can crowd their name plates
(box_render.py:51-53: when every place of a later box is taken, "its plate covers part of another box's outline or
lies partly under an earlier plate"). Facing away from screens costs nothing in the room and is not offered. Which way
the owner faces and whether anything is moved is the owner's (their room and comfort), so the question stays an
owner question.

Replacement question:
"In the first camera boxes and the 60-second run, the headset draws a named box around everything the camera
recognises, not only the bottle. Today's runs also recognised a screen somewhere in your room ("tvmonitor") and,
most likely, your own hand or arm ("person"). A screen that is switched off is usually still recognised. The canary's
monitor will stand straight ahead of your chair. Before each of the two steps you will be told that only the box
named "bottle" counts for every question. What should be done about screens for those two steps?
1. **Face a way with no screen in sight (Recommended).** Nothing is moved. After the canary, for these two steps
   you sit or stand facing a direction in which you see no screen, for example with the chair turned away from the
   canary's monitor. Fewer extra boxes near the bottle.
2. **Leave everything as it is.** You stay in the canary's seat. A box named "tvmonitor" will likely sit behind the
   bottle through the minute; you answer about the box named "bottle" only.
3. **Move or turn away every screen the cameras could see.** The fewest extra boxes, the most rearranging, and it
   does nothing about the box around your hand."
The break after B4 (S(5)) is where option 1 or 3 is done; say so in the card after the owner answers.

### note 1 (point 11): a window straight ahead would also hide the canary's monitor from the wearer

If the gamescope window sits straight ahead in the room, it stands where the canary's monitor stands under K, so the
wearer cannot see through passthrough that the monitor is black and straight ahead (final.md K5) and the window is
certainly behind the picture at L-D2. Where the window sits is not known (no document, no code position). The L-D3
check catches the second; the first belongs to the canary procedure's set-up and should be added there.

### note 2 (point 11): the window's own words still say "print"

The cue "Now hold the printed picture ..." (guide.py:180-181) and the question "Did you hold the printed picture up
when the screen asked?" (display_guide.py:94) are the build's. With a monitor, the wearer must be told beforehand what
each means (final.md does this for the cue). The `print_held` line in "Read by the rule (L-D2)" (card line 264) needs
the canary procedure's reading. Not points 10 and 11, but Edit 4 must use the same words as that procedure.

### note 3 (point 10, Edit 1): the bracketed placeholder must be resolved before issue

"[Screens in the room: as the owner answered; my message before the sitting says which.]" leaves the Frame manager a
choice to fill. The issued card must state the owner's answer to should_fix 3's question, or say that the message
names it in fixed words.

### note 4: provenance

The analysis cites extract_sitting.py by line without saying which copy (the scratchpad has several, accard2 and
accard3). The lines quoted match the copies read (label_intervals, the `labels.rows[...]` print). Name the copy that
goes with the card.

## Short answers to the Frame manager, as corrected

Point 10: your premise is correct. Every label at 0.5 or above inside the region is boxed; `--target-label` only
picks the report's verdict label. Another box cannot change the machine lines, but a truthful No, or an "Off it" at
the centre, given about the wrong box, fails L-D4 or stops L-D5. Before each of the two steps the wearer is told, by
dialog, that every question about the box means the box named bottle. After Close you ask, every time, whether other
boxes appeared and which box the answers were about; that changes nothing in the reading. Turning screens off does
not help (a dark screen is still likely named). Which way the owner faces, and whether screens are moved, is the
owner's; the question goes to them before the card is issued.

Point 11: your premise is correct. The cue is only in the window, with no sound, and the steps run by clock: a missed
cue fails L-D2 and stops B4, L-D4 and L-D5 that day; an early press is worse. Where the window appears in the headset
is not known. At L-D3, seated in the canary's seat facing the monitor, the wearer checks that the window's text and
Stop lie outside the square of the corner boxes, and at the sides farther out than the width of the large top-left
box. You stage L-D2 only on a Yes; on a No or "I cannot tell", L-D2 is not staged and you ask nobody to move anything.
The wearer never acts on the cue by counting.
