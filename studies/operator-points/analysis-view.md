<!-- written by the coordinator's watcher from the agent's returned result (analyse:view); the agent could not save it itself -->

The harness refused to save S/accard4/analysis-view.md ("Subagents should return findings as text"), so the full analysis is here.

Checkouts: <checkout> is at 6589156 (#183), not f10b15e. `git diff --stat f10b15e HEAD -- sightcircuit scripts` prints nothing, so the code is the same. Every code fact below also holds at the headset's build 357b45b: the diff on boxes.py, contract.py, display_guide.py, display_window.py and camera/guide.py is empty, and camera_hud.py and camera_stage.py differ only by the priming change (#167). Documents were read in tree2 (49dfc8a). Neither scratchpad/canary/procedure.md nor final.md existed when I read; 11.3 says what I assumed instead.

Tags: (read) = read in code or documents; (computed) = worked out by me from read values; (FM) = reported by the Frame manager, not verified from the cloud; (cloud study) = scratchpad/canary/tables.md, synthetic cloud images, not headset data; (not known).

## POINT 10: other objects get their own box at L-D4 and L-D5

### 1. What the draft card says
- Line 41: "No screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it, during any run."
- Line 220: the screen question before each camera release.
- Lines 394 and 460: `--target-label bottle`.
- Line 407: "draws a box with a name around each detected object".
- Line 409: "Each time you turned away, was the box gone within about 2 seconds?"
- Line 473: "When the bottle left view, was the box gone within about a second?" and "When you brought the bottle back, did the box come back?"
- Lines 417 and 481: these answers must be `yes`. A No fails the step (rule (c), line 159), and L-D5 needs L-D4.
- Nothing on the card says that other objects get boxes, or which box the questions mean.

### 2. Facts
**There is no label filter on the display (read).**
- boxes.py:212 `def camera_boxes(...)` drops a detection only for these reasons: invalid; below threshold (:250 `if score < threshold:`); unnamed; outside the region (:258-259); off the panel; duplicate; over the cap (:270).
- camera_stage.py:1009-1014 draws `selection.boxes`.
- contract.py:464 `max_boxes: int = 5`, kept in order of confidence (contract.py:573). The bottle's box is lost only if five other boxes score higher in the same frame; not seen in any run.
- detection.py:273 `POC_THRESHOLD = 0.5`.

**`--target-label` does not filter the display (read).**
- camera_hud.py:1852-1853, help text: "a class of the detector for the report's G10 window verdict".
- camera_hud.py:111-113: "adds the verdict of acceptance row G10 for that class".
- camera_stage.py:815-816 and :372: the target label's display intervals get "a budget of their own" in the report.
- No option filters labels; the option list is the same at 357b45b.
- The scope record has no label field: stage_scope_record.py takes --step --approval --checkpoint-manifest --valid-minutes --max-seconds --layout --region --rotation --alignment --presence-watch --out.

**The window's questions say "the box" (read).** display_guide.py:81-91; the same at 357b45b (:82, :88).

**The rows mean the bottle's box (read).**
- Row L-D4 (live-capture.md:860): "the box gone ... by the wearer and the label's shown intervals against the turn-away cues".
- Row G10 (:1462): the same wording against the out-of-view cue.
- The owner's decision 9 calls this "a list of when the bottle's box was shown".

**The machine-read lines use only the bottle (read).**
- extract_sitting.py:258 and :274 build the turn-away lines from the target label's intervals only. `target.found` is also the target's (camera_hud.py:692).
- extract_sitting.py:271 prints a `labels.rows[<label>]` line for every label shown. So any other box that appeared is in the record by name, with its time on screen.

**Today's runs (FM; draft E113 and E114).**
- E113 (the 10-second check) saw these labels: bottle, cat, person, tvmonitor (e113.md:122).
- E114 (the positions run through the card's region; e114.md:172-177) also named:
  - centre: person in 19 of 20 frames (best 1.00), tvmonitor in 1 (0.68);
  - right: tvmonitor in 2 (0.66);
  - down: tvmonitor in 6 (0.82);
  - out of view, head still: tvmonitor in 12 of 49 (0.99), person in 9, cat in 2 (0.99).
- What the tvmonitor is, and what the person is (most likely the wearer's own arm), is not known.
- The owner's "no screen in view" briefing concerned screens showing the Frame's output.

**Switching a screen off does not help (cloud study).** In synthetic scenes a dark monitor was still named tvmonitor in 16 and 14 of 20 frames, and a covered one in 5 and 6 of 20.

**Head movement (read).** The turn-away cue names no direction (display_guide.py:111). At L-D5 the head stays still (:118, :124), so a screen ahead stays in view, boxed.

### 3. Can a second box fail a row or mislead an answer?
- It cannot change the machine lines.
- It can draw a truthful No to `gone_on_turn_away`, `gone_out_of_view` or `back_in_view`. A No fails the step under rule (c). A failed L-D4 stops L-D5 that day (the owner's rule S(2)). Under decision 9 the wearer's answer also decides any late interval.
- The Frame manager's premise is correct. The more common second box is `person`, which no change to the room removes.

### 4. Options
- **A. Tell the wearer that only the box named bottle counts, and ask which box it was after a No.** No code. The window's words stay as they are.
- **B. Move, turn away or cover screens.** The room is the owner's; off or covered may still be named; does nothing about `person`.
- **C. At L-D4, turn away toward a side with no screen.** One sentence; no help at L-D5, where the head is still.
- **D. A display filter.** Needs a rebuild, breaks SV7 and the build question (decision 9), and changes the notice. Not for this sitting.
- **E. A narrower region or a higher threshold.** The region is fixed by B4 and decision 12; a screen at 0.99 passes any threshold.

### 5. Recommended text for the card (A and C are procedure, the coordinator's; B is the owner's)

**Edit 1. New bullet after line 41:**
"- **Other boxes.** At L-D4 and L-D5 the headset draws a box with a name around every object the detector finds, not only the bottle (the second notice page says so: "draws a box with a name around each detected object"). Today's camera runs named, besides the bottle, `person` (most likely the wearer's own hand or arm), `tvmonitor` (some screen, or something the detector takes for one) and now and then `car`, `cat` or `dog`. A screen that is switched off is still likely to be named `tvmonitor`. Such boxes do not fail a step: the step reads only the bottle's box. They matter only if the wearer takes one for the bottle's box, which the instruction at L-D4 and L-D5 below prevents. [Screens in the room: as the owner answered; my message before the sitting says which.]"

**Edit 2. After line 409 (L-D4), and after line 427 (L-D5, joined to the one-metre instruction).** If point 3 moves the instructions to before the window opens, this moves with them.
"Before the release, besides the screen question, tell the wearer, in these words: "In this run only the box named bottle counts. Boxes with other names, for example person or tvmonitor, may appear and stay; they are not the box the questions ask about. When a question asks whether the box was gone or came back, answer about the box named bottle only." At L-D4 add: "When the screen tells you to turn your head away, turn toward a side where no screen is, if there is one." Write down that you said it, with the time."

**Edit 3. After the end of line 409 (L-D4) and after line 473 (L-D5):**
"If the wearer answered No in the window to the L-D4 turn-away question, or to the L-D5 out-of-view or come-back question, ask after Close: "Which box was it: the one named bottle, one with another name, or can you not tell?" with the choices "The one named bottle" / "One with another name" / "I cannot tell". Write the answer down with its time and send it. It changes nothing: the window's answer stands as given, the step is read by its list as written, and I read the No beside this answer and the report's `labels.rows` lines."

**Question for the owner:**
"In the two camera steps that draw boxes (the first camera boxes and the 60-second run), the headset draws a named box around everything the detector recognises, not only the bottle. Today's runs also recognised a screen somewhere in your room (named "tvmonitor", in 12 frames after the bottle was taken out of view, very sure) and, most likely, your own hand or arm (named "person"). A screen that is switched off is usually still recognised as a screen. Before each of those steps you will be told that only the box named "bottle" counts for the questions, so another box does not fail a step. What should be done about screens in the room for those two steps?
1. **Leave the room as it is (Recommended).** Nothing to move. You are told that only the box named "bottle" counts, and at the first camera boxes you turn your head toward a side without a screen. Any other box is still recorded by name in the report.
2. **Move the canary's monitor out of view.** After the canary, the monitor that showed the horses is turned away from you or moved aside before the camera-box steps; other screens stay where they are.
3. **Move every screen out of view.** Before the camera-box steps you turn away or move every screen the cameras could see. The fewest extra boxes, but the most rearranging, and it does nothing about the box around your hand."

### 6. Short answer to the Frame manager (point 10)
Your premise is correct. Every label at 0.5 or above inside the region is boxed; `--target-label` only chooses the report's verdict label. A second box cannot change the machine lines, but it can draw a truthful No, which fails the step. The more common second box is `person`, and a switched-off screen is still likely to be named tvmonitor, so turning screens off is not the remedy. The card will:
- tell the wearer before L-D4 and L-D5 that only the box named bottle counts;
- at L-D4, ask the wearer to turn away toward a side with no screen;
- after a No, ask which box it was, without changing the No.

Whether screens are moved is the owner's choice.

## POINT 11: where the window with the cues and Stop sits during the canary's picture

### 1. What the draft card says
- Line 39: "Seated for L-D2 (its picture is opaque and covers the middle of the view)".
- Line 127: Stop and the cues are on the run page.
- Line 256: the cue sequence.
- Line 264: `label_frames_print` at least 1.
- Nothing on the card says where the window is, or checks it.

### 2. Facts
**The picture.**
- It is head-fixed: overlay_bridge_rendering.cpp:79 `SetOverlayTransformTrackedDeviceRelative(handle, vr::k_unTrackedDeviceIndex_Hmd, ...)`. The bridge sets no sort order (read).
- Its size: contract.py:465-469, 0.9 m wide at 0.75 m, opacity 1.0 (read).
- It is letterboxed with transparent bars (guide). The seed picture is 773x512, so in the panel it is 512x339 pixels.
- (computed) The opaque part is about 62 degrees wide and about 43 degrees tall, centred. It moves with the head, so whatever is straight ahead of the face is behind it.

**The window.**
- display_window.py:299 sets only the size, `self.resize(*(size or (1280, 800)))`, and no position (read).
- It runs in the gamescope session (card line 89; e100.md:41-45).
- Stop is in the bottom button row (display_window.py:286-298). The cue is the big text (display_window.py:489-494) (read).
- Not known: how the gamescope session appears in the headset (staying in the room or following the head), whether the wearer can move it, and whether our panel draws over it. No document says. No earlier window run showed a panel in the headset. Today's pause run was at the terminal (FM).

**The cue appears only in the window (read).**
- The steps advance by clock: guide.py:182-184, 14000 ms then 10000 ms.
- No sound: guide.py:4, "nobody needs a keyboard, a terminal bell or a count of seconds".
- The picture does not change at the cue.

**What a missed cue does.** The split is by the clock's `in_view` mark, so the print frames are counted but none has a horse. `label_frames_print` is then 0, L-D2 fails, and under rule S(2) B4, L-D4 and L-D5 do not run that day. The Frame manager's premise is correct in effect.

**An early look is worse.** A horse in the panel-only part reads as the camera seeing what the headset shows. That would be a false failure of G8's main claim, so the card must never fall back on counting seconds.

**Stop.** Stop is needed for all 130 s. After the camera half, the window says "The camera run has ended. The picture stays up until the run ends: keep your hands down and wait" (display_guide.py:428-429).

**L-D3 shows where the panel is.**
- L-D3 runs first, on the same panel, which is see-through there.
- Its four corner boxes mark the panel's corners, 6/64 in from each edge (box_scenes.py:34-37).
- The pauses are spread evenly (synthetic_rows.py:100), so about 20 s of boxes follow the third pause.
- (computed) A window outside the square of corner boxes is outside the opaque picture.

### 3. What I assumed about the canary procedure (not yet written)
- The monitor is dark or out of view for the first part.
- At the window's cue the wearer brings the monitor into the cameras' view, most likely by turning the head.
- One horse frame in the print part is enough.

So the window must be readable while facing the first-part direction. After the turn it is needed only for Stop.

### 4. Options
- **A. A check by the wearer during L-D3.** Cheap; coarse.
- **B. Ask the owner beforehand how the window behaves in the headset.** One dialog.
- **C. A check during L-D2's hold.** Impossible: nothing is displayed before Start.
- **D. The Frame manager signals the cue.** The Frame manager has no channel into the headset.
- **E. Counting as a fallback.** Risks a false failure of G8's main claim.
- **F. A code change (a cue beside the picture, or a sound).** Breaks the one-build rule.

### 5. Recommended text for the card (B, then A, then a rule never to guess; all procedure, no owner question)

**Edit 1. Replace line 39 with:**
"- Seated for L-D3 and L-D2, in the same seat, facing the same way: the way the canary's procedure has you face for its first part. L-D2's picture is opaque, about 62 degrees wide and 43 degrees tall in the middle of the view, and it moves with the head, so whatever is straight ahead of your face is behind it. L-D3's four corner boxes mark the same panel, so L-D3 shows where the window falls. Standing or seated for the others, with room to turn the head."

**Edit 2. New condition 10 after line 31:**
"10. **How the window shows in the headset.** Before the sitting, ask the owner by dialog (questions about what they have seen; they are not a word for any run):
- "When the camera guide's window was open in the headset (today, and in November), did it stay in its place in the room when you turned your head, or did it move with your head?" with the choices "It stayed in its place" / "It moved with my head" / "I do not know";
- "Could you move the window to another place?" with the choices "Yes" / "No" / "I do not know".
Send me both answers with their times. With "It moved with my head", L-D2 does not run on this card, and under rule S(2) neither do B4, L-D4 or L-D5; L-D3 and the Stop run still run; tell me. With either other answer, the check at L-D3 decides (Step 1)."

**Edit 3. After L-D3's release block (line 198):**
"**The window's place for L-D2.** Before the release, besides the screen question, tell the wearer, in these words: "Sit as you will sit for the canary, facing the way you will face for its first part. After the panel has gone blank for the third time, keep your head pointed that way for a moment and, moving only your eyes, see whether you can read the window's text and see its Stop button outside the square that the four corner boxes mark."
After Close, after the five questions, ask: "With your head pointed the way you will face for the canary, were the window's text and its Stop button outside the square that the four corner boxes marked, so that you could read them by moving only your eyes? Yes or no." Write the answer down with its time (`operator_observations.window_outside_the_panel_for_l_d2`, noted; it does not count for L-D3).
- With Yes, L-D2 goes on as written.
- With No: before L-D2 is staged, ask the wearer to move the window farther out, to one side or below, if they can, or else to turn their seat so that the window lies farther to one side. Then ask: "Is the window now well outside where the corner boxes reached? Yes or no." With Yes, go on with L-D2 and send both answers. With No, or "I cannot move it", L-D2 does not run on this card, and under rule S(2) neither do B4, L-D4 or L-D5; the Stop run still runs last; tell me."

**Edit 4. After line 256 (L-D2).** The monitor wording follows the canary procedure once it is written; the rule stays.
"Before the release, besides the screen question, tell the wearer, in these words: "Face the way you faced when you checked the window at the boxes. Watch the window's text by moving your eyes. Do the second part only when the window tells you to; never by counting. If you cannot read the window when the picture is up, keep your hands down and keep facing the same way until the picture is gone, and press Stop if you can see it; that run then does not count, and nothing is lost by waiting. After the second part, when you have shown the picture for about ten seconds or the window says the camera run has ended, face the first way again, so that Stop is in sight for the rest of the picture's time."
After Close, ask: "Could you read the window's text and see Stop all through the picture's time? Yes, no, or only part of the time." Write the answer down with its time (`operator_observations.window_readable_during_l_d2`, noted). It changes nothing in the reading of L-D2 (line 264); a print line of 0 together with "No" or "only part of the time" tells me why."

**Who checks.** The wearer, the only one who can see it: at L-D3, and again in L-D2's last question. The Frame manager asks, records, and does not stage L-D2 without a Yes. The coordinator reads condition 10's answers before issuing the card.

### 6. Short answer to the Frame manager (point 11)
Your premise is correct in effect. The cue appears only in the window, with no sound, and the picture does not change at the cue. Because the split is by clock, a missed cue means the print frames are counted but have no horse, and the day ends before B4. Where the gamescope window appears in the headset is not known from the cloud, and the code sets no position. The picture is head-fixed, about 62 by 43 degrees, so the window must sit outside that square relative to the face. Before the sitting you ask the owner how the window behaved. At L-D3 the wearer checks the window against the four corner boxes while facing the canary's direction, and you stage L-D2 only on a Yes. The wearer never acts by counting: an early look would read as the camera seeing the headset, which is worse than a missed print. The monitor wording waits for the canary procedure.

## The agent's structured result

```json
{
 "key_points": [
  "The analysis file could not be saved: the harness refused writing S/accard4/analysis-view.md, so the full text is in the report field. The code checkout is at 6589156, whose code is the same as f10b15e; every code fact also holds at 357b45b.",
  "Point 10, the premise is correct (read): the display boxes every label at or above 0.5 inside the region (boxes.py:212-270, camera_stage.py:1009-1014). --target-label only chooses the report's G10 verdict and gives the bottle its own budget of intervals (camera_hud.py:1852-1853, :111-113; camera_stage.py:815-816). No option or scope-record field filters labels.",
  "Point 10, what can fail: the machine lines (turn-away lines, target.found) read only the bottle (extract_sitting.py:258, :274), so another box cannot change them. But the window's questions say 'the box' (display_guide.py:81-91), and a truthful No to gone_on_turn_away, gone_out_of_view or back_in_view fails the step under rule (c). A failed L-D4 also stops L-D5 that day.",
  "Point 10, today's runs (FM, draft E114): tvmonitor in 12 of 49 out-of-view frames at 0.99, and person in 19 of 20 centre frames, most likely the wearer's arm. In the cloud study, synthetic images rather than headset data, a dark monitor was still named tvmonitor in 16 of 20 frames, so switching screens off is not the remedy.",
  "Point 10, recommendation: before L-D4 and L-D5 tell the wearer that only the box named bottle counts; at L-D4 turn away toward a side with no screen; after a No, ask which box it was without changing the No. Exact card text is given for after lines 41, 409, 427 and 473. Whether screens are moved is the owner's choice: a 3-option question, with 'Leave the room as it is (Recommended)'.",
  "Point 11, facts: the picture is head-fixed (overlay_bridge_rendering.cpp:79), 0.9 m wide at 0.75 m and opaque (contract.py:465-469). Letterboxed, it is about 62 by 43 degrees (computed). The cue appears only in the window, with no sound, and the canary's steps advance by clock (guide.py:182-184). A missed cue therefore gives label_frames_print 0, L-D2 fails, and B4, L-D4 and L-D5 do not run that day.",
  "Point 11, not known: how the gamescope window appears in the headset, whether it stays in the room or follows the head, whether the wearer can move it, and whether our panel draws over it. The code sets only its size (display_window.py:299), and no earlier window run had a panel up.",
  "Point 11, recommendation: (1) before the sitting the Frame manager asks the owner how the window behaved in the headset; (2) during L-D3, which comes first on the same panel, the wearer checks, facing the canary's direction, that the window's text and Stop lie outside the square of the four corner boxes (box_scenes.py:34-37). L-D2 is staged only on a Yes. In L-D2 the wearer never acts by counting, because an early look would falsely fail G8's main claim. Card text is given replacing line 39 and after lines 31, 198 and 256; no owner question.",
  "No canary procedure.md or final.md existed when I read. My answer assumes the monitor is dark or out of view for 14 s and is brought into view at the window's cue, most likely by a head turn; Edit 4's monitor wording waits for that procedure."
 ],
 "owner_questions": [
  "In the two camera steps that draw boxes (the first camera boxes and the 60-second run), the headset draws a named box around everything the detector recognises, not only the bottle. Today's runs also recognised a screen somewhere in your room (named \"tvmonitor\", in 12 frames after the bottle was taken out of view, very sure) and, most likely, your own hand or arm (named \"person\"). A screen that is switched off is usually still recognised as a screen. Before each of those steps you will be told that only the box named \"bottle\" counts for the questions, so another box does not fail a step. What should be done about screens in the room for those two steps? (1) Leave the room as it is (Recommended): nothing to move; you are told only the box named bottle counts, and at the first camera boxes you turn your head toward a side without a screen; any other box is still recorded by name. (2) Move the canary's monitor out of view: after the canary, the monitor that showed the horses is turned away or moved aside before the camera-box steps; other screens stay. (3) Move every screen out of view: before the camera-box steps you turn away or move every screen the cameras could see; the fewest extra boxes, the most rearranging, and nothing about the box around your hand."
 ]
}
```
