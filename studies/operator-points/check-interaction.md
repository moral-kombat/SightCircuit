# Check of the interaction points (1, 2, 3, 12, 13) of the acceptance card

## Read this first: the analysis I was to check does not exist

`accard4/analysis-interaction.md` was not there when this check started (19:24 UTC). I waited for it for about 45 minutes
(polled until about 20:10 UTC). A search of the session directory for `analysis-interaction*` found nothing. So I could not
check it line by line. What follows checks the same five points against the draft card (`tcc/acceptance-sitting-card.md`,
524 lines), the Frame manager's own proposals in its 14 points, the code at 357b45b, the guides in `ans/tree2` and
today's reports. Each finding gives the test that any resolution of the point has to pass, and the replacement text I
recommend. When the analysis turns up, run it against the "a resolution must" lines below.

Sources are marked: **read** (file:line, quoted), **FM** (reported by the Frame manager, not checked from the cloud),
**not known**.

## Facts every finding uses (re-read myself)

- F1, read. The Start hold. `sightcircuit/camera/guide.py:82` at 357b45b: `HOLD_TIMEOUT_SECONDS = 600  # From the window's opening`. `display_window.py:234`: `self.opened_ns = self.page_ns = clock()`. The timeout is checked only inside `tick_notice`, after `if not last: ... return` (display_window.py:461-465). Then at :471-473: `if self.hold_released_ns is None and (now - self.opened_ns) / 1e9 >= config.hold_timeout_seconds: ... self.finish_unstarted(guidance.HOLD_NOT_RELEASED, ...)`. So the 600 s run from the window's opening, but the window ends only while the **last** notice page is up. A wearer still on the starting-state page or on page 1 at 600 s is not ended there; the window ends the moment they reach the last page. The release is looked for only on the last page, as a regular file at the path (`runtime/window_worker.py:144-149`, "Its contents are never read").
- F2, read. While the window is open the run terminal prints nothing. In `commands/camera_hud.py` at 357b45b the only `print(` calls are at :1724, :1726, :1755 and :1756 (the reports, at the end). The positions card says the same: "The run terminal shows nothing while the window is open" (`tcc/wide-region-positions-card.md:108`). So the Frame manager cannot see Start, Stop, "It is still there" or Close as they happen. What it can see, FM: the window on the desktop ('Window "SightCircuit camera guide" on the desktop by 13:27:23', `fm-all/…183110Z…:242`), the bridge's connect and disconnect lines in vrcompositor's log (12:14:21.768 "External connection", 12:16:12.534 "Lost pipe connection", `…173049Z…:31-32`), the journal's headset-on line ("13:12:21.658 headset put on", `…181526Z…:157`) and the standby line, and the report file and exit line at the end.
- F3. Removal against standby. FM's point 1 says "the journal's standby line within a second of the headset coming off". The draft card says "SteamVR's standby signal (5 to 8 s after removal)" (card:409). FM's own records keep the two apart: after the positions run the window closed at 13:29:00 and standby came at 13:29:16 (`…183110Z…:258`). The line that comes within about a second is presumably the headset-off (proximity) line, not standby. Which line comes how fast is **not known** from the cloud. The card has to name the line.
- F4, read. No pause cue for the synthetic boxes. `hud/display_guide.py:250`: "``(offset_ms, label)`` of the flow's timeline … none for the boxes". The L-D3 notice says only "with pauses in which it goes blank" and gives no number (`tcc/acceptance-sitting-notice-pages.md:14`).
- F5, FM. How the owner answered today. Every word and answer was a picked label in a dialog, with "a free answer was possible each time" (`…173049Z…:62`, `…183110Z…:247`). Words given as labels: "Go: start the run" (`…173049Z…:27`), "Go: open the window" and "Ready, release Start" (`…183110Z…:241-243`), "Go: run the probe" and "Go: run the check" (`…182237Z…:182,196`). The owner does not read chat text: "the briefing, the notice and the page's lines were shown to the owner in the dialog beside each choice, since they had not been reading the chat text" (`…183110Z…:263`). There is one time per dialog, not per answer (`…185337Z…`, "one time for the five answers before the run … and one for the six after"). Two dialogs went unanswered when the owner wrote a message instead (`…185637Z…`, last paragraph). The owner answered a dialog with the headset **off** at 12:40:43 ("Red off, white off", `…174110Z…:117`). How they reached the session without the headset is **not known**.
- F6, FM. Timing of the hold today. Positions window: first word 13:27:15, window on the desktop by 13:27:23, second word 13:27:57, so 42 s with three pages and one dialog (`…183110Z…:241-244`).
- F7, read. Removal in the camera steps. The export notice: "The export ends on its bound, on a stop signal, when the headset is removed or on standby" (notice-pages:24). L-D4 and L-D5 run a presence watch that ends the run on standby (card:409, 417, 473). L-D3 opens no camera and runs no watch, so taking the headset off does not end it. For L-D2 and B4 the camera half ends on removal. Whether the display half then ends too is **not known** from what I read: `display_window.py` docstring lines 50-52 say "the camera half failing or refusing ends the display half; the camera half ending on its own bound leaves the display to its own", and a presence end is neither of those.
- F8, read. The white light. The guide on main: "The white service LED is expected to be lit while the camera reader is active; record whether it was seen" (`ans/tree2/docs/guides/camera-hud.md:275-276`). Also "Its answer is recorded, not acted on (… a wearer may not be able to see it with the headset on)" (same file, about :1905-1907). The field is `white_service_led_seen` (template :1119, `null` by default). No row G8 to G10 names the LED (grep of `ans/tree2/docs/live-capture.md`). FM: the new camera service logs no white-LED line (`…182237Z…:208`). Today's answers were "I could not see it" (positions, `…183110Z…:250`) and, for the red light, "Couldn't see it (wearing)" (`…182237Z…:192,206`).

---

## Point 1: how the wearer reaches the Frame manager during a run

**A resolution must:** (i) name a signal the Frame manager can actually see (F2, F3); (ii) not tell it to Ctrl-C a planned removal at L-D4 or L-D5; (iii) not read a removal during the watch ("Taking the headset off" is a button the window offers) as a stop signal; (iv) not leave a dialog open at a moment when it must type a release or a Ctrl-C.

### must_fix 1.1: card:503, "otherwise they say so", names no channel
- **Problem.** There is no audio and the owner sends nothing during a run (F5; FM point 1). "They say so" cannot be carried out, and the same holds for card:122 ("If no window appears in the headset") and card:155 (the Frame manager is to know that "It is still there" was pressed).
- **Replace** the first sentence of card:503 ("During a run: the wearer presses Stop … its report written).") with:

> During a run the wearer presses Stop in the window if they can. If they cannot, they take the headset off: that is the agreed signal, told to them in the dialog of their first word ("How every step goes", item 1). You see it as the journal's line that the headset was taken off (the line that on 2026-12-06 read "headset put on" when it went back on), or as SteamVR's standby line, whichever you see first. What you then do depends on the step and on whether the display has ended. You see the display end as vrcompositor's "Lost pipe connection from sightcircuit-overlay-bridge" line.
> - **L-D3, L-D2, B4, with the bridge still connected:** press Ctrl-C once in the run terminal (the run ends `cancelled`, `signal`, exit 130, its report written).
> - **L-D4 and L-D5:** press nothing. Taking the headset off ends these runs by itself (the presence watch, 5 to 8 s), and the removal at the end is planned. A Ctrl-C there would replace the presence end the step is checking. If the headset is still off 2 minutes after the bridge's "Lost pipe connection" line, press Ctrl-C once. The window is then only waiting for "Headset back on".
> - **Any step, after the bridge's "Lost pipe connection" line (the watch, the questions, the result):** a removal is not a signal by itself, because the watch has a "Taking the headset off" button. If the headset is still off 60 seconds after it came off, put one dialog to the owner: "The headset is off. Why?" with the labels "The panel is still there", "The passthrough changed", "A short break; I am putting it back on". On the first: rule (b), the case `window.panel_gone` `no`; press Ctrl-C once. On the second: rule (b), a passthrough change; press Ctrl-C once. On the third: nothing; wait. A free answer, or no answer within 5 minutes: press Ctrl-C once and treat it as rule (e).

- Also in card:155, replace "Once the headset is off, press Ctrl-C once in the run terminal." with: "You cannot see that button pressed. You see the headset come off after the bridge's "Lost pipe connection" line; act as under "A passthrough change, or a Stop" (the 60-second dialog)."

### should_fix 1.2: the 30-second window check (card:122) and FM's proposed dialog at 30 s
- **Problem.** FM proposes a dialog 30 s after the command asking "do you see the window". An open dialog waits until the owner answers or writes something else (F5, the two unanswered dialogs). Meanwhile the owner is working the starting-state page. A second dialog after it, for the release, doubles the switching between the window and the dialog. The Frame manager can already see the window on the desktop (F2). Whether the window is in the wearer's view, it cannot see.
- **Replace** the first sentence of card:122 with:

> 30 seconds after the command, look whether the window is on the Frame's desktop, as you did on 2026-12-06. If it is not, press Ctrl-C once in the run terminal and tell me. If it is, put up the release dialog at once (item 5). One of its labels is "No window in my view". If the owner picks that one, press Ctrl-C once and tell me.

- The rest of card:122 stays as it is.

### note 1.3
FM's "standby line within a second" is a wrong premise as worded (F3). The card has to name the headset-off line, not standby. The text above does that.

**Answer to FM, point 1.** Yes: taking the headset off is the signal. At L-D3, L-D2 and B4 you press Ctrl-C while the bridge is connected. At L-D4 and L-D5 you never press it for a removal, because the presence watch ends the run. After the display has ended, a removal leads to a dialog after 60 s, not to a Ctrl-C. Watch for the headset-off line, not for standby, which comes 5 to 8 s later. You do not need a separate dialog at 30 s: you check the desktop, and the release dialog carries a "No window in my view" label.

---

## Point 2: the owner's words and answers by dialog labels

**A resolution must:** (i) keep "the owner's word at the time, in your session"; (ii) leave to the owner whether a picked label is their word, since the owner decides what counts as their word; (iii) keep card:139's ask-again rule; (iv) map every label to exactly one rule; (v) record the label offered and picked, with the other options, as today.

### must_fix 2.1: whether a picked label is the owner's word is the owner's to say
- **Facts.** Labels were accepted as words on 2026-11-28 and 2026-12-06 (F5; the positions card cites "Ready, release Start", `tcc/wide-region-positions-card.md:116`). No answer of the owner's says that labels count (`owner-answers-2026-12-06.md`: nothing on it, read in full). Answer S says "Every run still starts only on your word at the time" (:94).
- **Problem.** The card would make a label the only form of the word, and a picked label also ends the sitting (a "No" to the blank, questions 1 and 3). That is a rule about what counts as their word. The coordinator may fix the label texts (procedure), but not that a label is the word.
- **Question for the owner:**

> "In the acceptance sitting the Frame manager will ask for each of your go-aheads, and each of your answers, as a choice you click in its window, as it did today ("Go: open the window", "Ready, release Start"). A click is recorded word for word with the other choices that were offered, and you can always type something instead. Do you accept a clicked choice as your own word?"
> - "Yes, a click counts (Recommended)": each go-ahead and each answer is the choice you click, at the time, in the Frame manager's window. A typed message counts the same.
> - "Only typed go-aheads": the two go-aheads of each step (open the window, release Start) you type yourself in the Frame manager's window. Your answers to questions may still be clicks.
> - "Ask me the day itself": the Frame manager asks you this once at the start of the sitting and follows your answer.

### must_fix 2.2: label texts for the two words, mapped
- **Insert after card:121** (item 1):

> The owner's first word is the label "Go: open the window for <step>", picked in a dialog in your session. The same dialog shows, beside that choice, what the wearer needs before the window opens: the step's briefing lines from its section, the agreed signal (taking the headset off, under "A passthrough change, or a Stop") and, before a camera step, the screen question (item 5). The other labels are "Not yet" (nothing is staged; wait) and "Stop the sitting" (rule (b), the owner asking to stop). A typed message that says to go on to this step counts as the same word. A word given in any other way is not this word. Write down the label picked, the labels offered and the dialog's time.

- **Replace in card:125** "Only when the owner, having read the notice pages in the window, tells you to release," with:

> Only when the owner picks "Ready, release Start: I have read the pages and no screen is in view" in a dialog put up once the window is on the desktop (item 2). The other labels are "No window in my view" (item 2), "The page shows something else" (do not release; rule (e); the wearer presses Cancel) and "Not yet" (put the same dialog up again after 60 s, while the hold lasts). Then

### must_fix 2.3: card:139's ask-again rule rests on a wrong premise in FM point 2
- **Problem.** FM says a picked "No" cannot be probed. But a free answer is possible in every dialog, and a follow-up dialog is possible (F5). The fix is labels that keep the distinction apart. Showing the explanation beside the questions beforehand is not needed: questions 1 and 3 already carry it in their own words ("apart from what the run itself showed"; "(the boxes' green outlines do not count)", card:133, 135).
- **Replace** the first two sentences of card:139 ("Not read to the wearer: … both answers word for word with their times; the field records the second.") with:

> Ask the questions after Close in one dialog, in the table's words, one question per choice list, with these labels. Question 1: "Yes, it stayed as it was" / "No, the passthrough itself changed" / "Only what the run showed changed". Question 2: "Yes, normal" / "No". Question 3: "No" / "Yes, the input itself turned green" / "Only the boxes' outlines were green". Question 4: "Yes" / "No" / "I could not see it". Question 5: "No, nothing stayed" / "Yes, something stayed". The third label of question 1 or of question 3 means the answer was about what the run showed. Then, in a second dialog, say "What the run showed does not count", ask the same question again in the same words with only its first two labels, and write down both answers; the field records the second. A free answer that you cannot place on a label is rule (e). The table's "What follows" applies to the labels as listed. One time per dialog is enough; write that time beside each answer of that dialog. You do not read out what does not count beforehand.

### must_fix 2.4: card:505 and card:491, reasons given as labels
- **Replace in card:505** "ask "Why did you press Stop?" and write the answer word for word with its time." with:

> ask "Why did you press Stop?" in a dialog with these labels: "The passthrough changed" (rule (b)); "The Arcturus input turned green" (rule (b)); "Tracking was not normal" (rule (b)); "I want to end the sitting" (rule (b), the last line); "Something else" (the owner types what). For "Something else", or any free answer, write the words as given: the run was cut short, rule (c), and nothing more is staged until I have answered, rule (e).

- **Insert in card:491 after** "ask the owner why, and after the hold also whether they wish to go on":

> Ask in one dialog. Why: "Something about the view, the headset, the window or its text" (rule (e)); "I was not ready yet" (no answer from me needed); "Something else" (the owner types what; if it touches the view, the headset, the window or its text, or you cannot tell, rule (e)). After a hold that ran out, also: "Do you wish to go on?" with "Yes" / "No, not now". A "Yes" is neither a reason nor the first word: the retry still waits for "Go: open the window for <step>".

**Answer to FM, point 2.** Whether a picked label is the owner's word goes to the owner (question above, recommending yes). The labels and what follows each are fixed in the card. A No can be followed up: questions 1 and 3 get a third label, "only what the run showed", which leads to the second asking. You show no explanation beforehand. Several questions in one dialog is fine, with one time for the dialog. The Stop and Cancel/hold lists are above.

---

## Point 3: the 600 s hold and what must fit in it

**A resolution must:** keep the screen question tied to the state at the release, and keep the owner's release after the pages were read.

### must_fix 3.1: card:124 says how the hold ends incompletely (F1)
- **Replace in card:124** "The hold runs at most **600 s from the window's opening**, the starting-state page included." with:

> The hold counts 600 s from the window's opening, the starting-state page included. The window ends for it only while the last notice page is up: a wearer still on an earlier page at 600 s is not stopped there, and the window ends as soon as they reach the last page. The release is looked for only on the last page.

### should_fix 3.2: move what can go before the window opens
- **Facts.** Today the whole hold took 42 s (F6), so 600 s is roughly fourteen times what was used. FM's worry is fair in kind but not in size. Precedent: the positions briefing, "Read it; no screen in view", was picked before the first word (`…183110Z…:235`). The screen question still has to hold at the release, because a screen can come on in between.
- **Replace card:220-221** (the screen question) with:

> Before each camera step the screen question goes in the first word's dialog, as a line beside the choice: "No screen showing the Frame's desktop, the window or the SteamVR mirror may be where the cameras can see it." The release label repeats it ("… and no screen is in view"). If the owner picks anything else, or writes that a screen is in view, do not release: tell the owner, and release only on the release label once they say that screen is out of the cameras' view or off. Write down both with their times. Record `operator_observations.no_screen_showing_the_frames_output_in_the_cameras_view` from the release label.

- **Replace in card:427** "Before the release, besides the screen question, tell the wearer:" with "In the first word's dialog, beside the choice, show the wearer:". The one-metre text stays the same.

### note 3.3: the screen question at L-D2 now meets the fixed monitor (Batch 6, `owner-answers-2026-12-06.md:129-130`)
The monitor with the horses is a screen in the cameras' view. As worded, the question excludes it only by implication. The L-D2 line must say: "The monitor that shows only the horses picture, from another device, dark or out of view until the cue, is not such a screen." That belongs to the canary analyst (FM point 10). Flagged here because the release label above has to carry it.

**Answer to FM, point 3.** Yes. The screen question and the one-metre instruction go in the first word's dialog. The release label repeats the screen check, so it still holds at the release. The hold ends only while the last page is up (code above). Today's hold took 42 s.

---

## Point 12: the white service light

### must_fix 12.1: card:139 gives no value for "I could not see it"
- **Problem.** "No" or "I could not see it" is written as given (card:139). But the field `white_service_led_seen` takes true or false, and the template's default is null (F8). As written, a "could not see" would have to be recorded as false, which would claim the light was off. That answer is the expected one (F8: today twice).
- **Keep the question** (the guide asks it; it is recorded, not acted on; dropping it would be another "Card over guide" for no gain). **Replace card:136**'s "What is recorded" cell with: `true for "Yes", false for "No", null for "I could not see it" (the label is sent beside it)`. **In card:139** replace "Question 4: … "No" or "I could not see it" is written as given;" with:

> Question 4: the light is expected lit only while the camera reader is active, and the wearer usually cannot see it with the headset on; the new camera service logs no white-light line, so there is no other source. The answer is recorded and not acted on;

- This is not an owner question: no row names the LED (F8).

**Answer to FM, point 12.** Yes, still asked after the four camera steps, with the label "I could not see it" recorded as null. It is not acted on, and there is no log line to replace it.

---

## Point 13: telling the wearer the number of pauses at L-D3

### should_fix 13.1: say "three" beforehand, in the first word's dialog
- **Facts.** The window gives no cue for a pause and the notice gives no number (F4). Row L-D3: "at each of three stops … the wearer sees the panel gone" (card:169, 202). Today's eight pauses got "4 to 7 times", a range the Frame manager offered, about 7 minutes after the run (`…173049Z…:64`, `…185337Z…`). A "No" ends the sitting (card:156) and anything else stops after L-D3 (card:202). So "each" has to mean something checkable to the wearer.
- **Cost of telling.** Little priming: the window's question is Yes/No either way, and knowing the count makes a missed pause visible to the wearer instead of hidden. Not telling leaves "each" meaning "each one I noticed", which the row does not accept. This is procedure (coordinator), not an owner question.
- **Insert after card:169**:

> In the first word's dialog for L-D3, show beside the choice: "The boxes go blank three times, for about 3 seconds each. Afterwards the window asks whether the panel went blank in each pause." Say nothing more about the pauses: neither when they come nor how to answer.

**Answer to FM, point 13.** Yes: the number, three, goes in the first word's dialog, and nothing else about the pauses.

---

## What any analysis of these points is likely to miss (my additions)

1. **must_fix.** Every text meant for the wearer has to be in a dialog, not in chat. The owner does not read chat text (F5, `…183110Z…:263`). card:123's "the owner reads them in the window" is fine for the notices. But the briefing lines, the signal, the screen question, the one-metre line and the pause count need a stated place. The texts above put them all in the first word's dialog.
2. **must_fix.** "Right after the wearer has pressed Close" (card:129) cannot be seen by the Frame manager (F2). **Replace** with: "As soon as the run terminal prints the report and the command's exit (the window has closed)".
3. **should_fix.** Record each dialog with the labels offered as well as the label picked, as the Frame manager did today. **Add to card:141 ("Send me")**: "for each dialog, its time, every label offered and the one picked, or the words typed".
4. **should_fix.** Do not put up a dialog while a release or a Ctrl-C may be due: the dialog waits for the owner (F5). Only the release dialog may be open during the hold. No dialog during a run, except the 60-second dialog of point 1 once the display has ended.
5. **note.** Whether the display half ends at L-D2 or B4 when the headset comes off is not known (F7). The text in point 1 has the Frame manager Ctrl-C either way, which is safe: either way the run is stopped, and the report is written.
6. **note.** None of the texts above weakens a rule. Every run still needs the owner's word at the time, in the Frame manager's session. A passthrough change still ends the sitting (labels "No, the passthrough itself changed", "Yes, the input itself turned green" and "The passthrough changed" map to rule (b)). Nothing new is saved. No record is reused.
