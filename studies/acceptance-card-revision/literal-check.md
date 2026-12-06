# Literal check of the acceptance sitting card, revision accard5 (859 lines)

Read as the Frame manager (no view of the headset, no sound, blocked while a dialog of its own is open) and as the
wearer (first-time reader, headset on). Text work only: nothing was run, built or rehearsed; nothing touched the
headset. Window texts were checked against the code on main (`sightcircuit/hud/display_guide.py`,
`sightcircuit/hud/display_window.py`, `sightcircuit/camera/guide.py`, `sightcircuit/camera/guided_run.py`). "Line N"
is a line of `accard5/acceptance-sitting-card.md`. Every replacement keeps the standing rules as they stand.

Verdict: not ready to issue. Nine must_fix (two unmapped or contradictory branches, one undefined early end, three
places where a truthful answer or an impossible instruction would end or stall the sitting, one standing rule
narrowed, one dependence on Q13 the card says it does not have, one undefined order after a failed step).

---

## must_fix

### M1. Line 15: the passthrough rule is narrowed from "displayed step" to "run"

Problem. The standing rule reads: any change to the passthrough picture during a *displayed step* or its watch stops
the camera track and every displayed step. Line 15 says "during a run or its watch". A change the wearer reports
between the window's opening and Start (a notice page, the hold) is then not the passthrough rule's stop on this card;
Dialog E sends it to rule (e) ("Something about the view, headset or window"). That is a softening. (Line 3 is the
owner's own reopening sentence, "during a run or its watch", and stays.)

Replacement for line 15, first sentence:
> - **The passthrough rule.** Any change to the passthrough picture during a displayed step or its watch (on this card: from the window's opening to its Close; one the wearer sees, or one the journal shows: Part 0 step 9 (3)), or a crash, ends the sitting: the camera track and every displayed step stop until the owner reopens them.

And in Dialog E (line 192), after "rule (e).", add:
> If the owner's words say that the passthrough picture itself changed while the window was open, it is rule (b), the passthrough rule, not rule (e).

And in Part 0 step 9 (3) (line 127), "Between Start and the end of the watch:" becomes "Between the window's opening and the end of the watch:".

### M2. Line 188: Dialog D's third label has no consequence

Problem. "The headset is off; I cannot tell" is mapped to nothing. A wearer who took the headset off (the removal
path always leads here) will often pick it. The Frame manager cannot proceed.

Replacement for line 188:
> **Dialog D, the view after a signal** (30 s after a run ended by your Ctrl-C, once the prompt is back): "Look around. Is the view through the headset the same as before the run?" - "Yes, the same as before" / "No, it changed" (rule (b)) / "The headset is off; I cannot tell". On the third label: wait until the journal shows `onLeaveStandby` after the last standby, then put the same question up again with only its first two labels, and write down both answers with their times; a No is rule (b). If the headset is not back on within 10 minutes, write that down, ask nothing more about the view, and tell me (rule (e)). Note that it was asked after a signal; the field `passthrough_unchanged_for_the_watch` stays null.

### M3. Lines 175, 321 against line 757: retries after your own Ctrl-C before Start contradict each other

Problem. Dialog B's "Not now: do not release" (line 175) and L-D2's "Presenter" "Yes, I pressed something" (line 321)
say: Ctrl-C, record unspent, retry on the owner's two words. Line 757 says, after Ctrl-C before Start, retry without me
only for a slip in typing or a standby, and "for any other cause restart nothing, change nothing, tell me and wait for
my answer". The Frame manager meets both rules at the same moment.

Replacement in line 757, after "after a Ctrl-C of yours for a standby before Start, act as "A removal during a step" says;":
> after a Ctrl-C of yours on Dialog B's "Not now: do not release", or on L-D2's "Yes, I pressed something", no answer from me is needed: the retry follows on the owner's two words (at L-D2 after the dialog before the first word again);

### M4. Lines 769 to 778: an early end before Start by a removal is undefined

Problem. A standby before Start (the wearer takes the headset off on a notice page, or while Dialog B was open and
you read it on its return) leads to "A removal during a step": Ctrl-C, then Dialog D ("the same as before the run?"),
"You took the headset off during step ...", then Dialog C ("During the run ..."). No run happened, so the wearer
cannot answer Dialog D or Dialog C truthfully, and nothing says whether a retry needs my answer. Line 757 sends
"a Ctrl-C of yours for a standby before Start" back to "A removal during a step": a loop.

Replacement: in line 771, replace "Before Start the run ends `cancelled`, `signal`, exit 130, the record unspent;" with:
> Before Start (no Start click yet: the window is on the starting state, a notice page or the hold) the window ends `cancelled`, `signal`, exit 130, the record unspent, and nothing below applies: once the prompt is back and the journal shows `onLeaveStandby`, put up one dialog, "You took the headset off before Start in step <the step>. Why?" - "To adjust it or rest; nothing is wrong" (the retry follows on the owner's two words with the `-2` names; no answer from me is needed; Dialog A's question 3 is asked) / "Something about the view, headset or window" (rule (e); if the passthrough picture itself changed, rule (b)) / "I do not want to go on today" (rule (b), the owner asking to stop). If the owner does not answer within 10 minutes, rule (e).

In line 757, "after a Ctrl-C of yours for a standby before Start, act as "A removal during a step" says" becomes:
> after a Ctrl-C of yours for a standby before Start, act as "A removal during a step" says for a standby before Start

### M5. Line 312: the distance question asks for a measurement the wearer cannot make

Problem. "Please also tell me the two numbers as you measure them now." The page is on its black first screen
(line 308), so there is no horses picture to measure the width of; the headset is on (L-D3 has just run), so measuring
the eyes-to-screen distance means taking it off (a standby, then Dialog A's question 3). A truthful answer is "I
cannot"; "Different" sends the wearer to move the seat. Also "Move the seat back" assumes the seat is too near.

Replacement for line 312 and its labels:
> 2. Header "Distance". Question: "Since you set up the canary before the sitting, have the chair and the monitor stayed where they were, with your eyes <CANARY_DISTANCE_M> m from the screen as at the check at the canary's monitor, and the horses picture <CANARY_W_M> m wide on the same screen? Please also type the distance and the width as you measured them when you set up, before the sitting."
>    - "Yes, unmoved since the set-up": "That is what the card asks."
>    - "Something was moved": "Put the chair and the monitor back as at the set-up, with the headset off if you need to, and answer again. If that cannot be done, the canary is not staged today; I tell the coordinator, and the steps that need it wait."

And in Part 0 step 5, "Place and distance" (line 84), add at its end: "The owner measures the distance and, on the dry run's horses screen, the picture's width, with the headset off, and keeps the two numbers for question 2 under Step 2." In "Send me after L-D2" (line 391), "the owner's two numbers (picture width, eyes to screen)" stays.

### M6. Lines 374 to 376 and Dialog C: at L-D2 truthful answers about the monitor end the sitting although nothing is wrong

Problem. During L-D2 the monitor goes from black to the horses (the wearer's three presses) and back (ten presses);
if the wearer forgets the ten presses, the horses stay lit through the watch. Dialog C question 1 asks whether the
passthrough stayed as it was "(no freeze, black, grey, green, colour change or judder)" "apart from what the run itself
showed"; the monitor is not what the run showed, so its going black is, read literally, "black" and "No, the
passthrough itself changed" (rule (b)). Question 5 ("did anything the run showed stay in view?") read literally
covers the horses still on the monitor: "Yes, and it is still there" (rule (b), headset off). The window's watch
("Is the view through the headset the same as before the run?") with the monitor still lit invites "Something
changed" / "Yes, it changed" (rule (b)). The card's Step 2 question 3 does not pre-empt any of these. The clarification
must not soften the rule: a change of the passthrough picture itself still counts whatever its cause (Q5's own note).

Replacement: at the end of Step 2's question 3 (line 315, before "Stay seated"), add:
> The canary's monitor going from black to the horses and back because you pressed is a change in the room, not in the passthrough, and it is not something the run showed: the run shows only the headset's own picture. Do not count it in any question, in the window's watch included. A change of the passthrough picture itself (the whole view darker or brighter, a freeze, grey, green, a colour change over the whole view, judder) counts as always, whatever its cause, also if it came when the monitor lit up. If you forgot to press 'previous' and the monitor still shows the horses, press 'previous' ten times when you notice; that is not a change of the view through the headset.

And in Dialog C (line 178 and line 181), for L-D2 only, show beside questions 1 and 5: "At this step the canary's monitor showing black or the horses is the room, not the passthrough and not what the run showed." [ASSUMES Q5]

### M7. Line 7 and line 47: the card depends on Q13 at L-D4 and L-D5 and checks nothing

Problem. Line 7 says the card does not depend on Q13 (how the window appears in the headset). It does: for L-D4 and
L-D5 the wearer turns the chair or stands "with their back to the canary's monitor" (Q8). The window was listed on
the desktop as 1920 by 1080 at 0,0, and nobody knows whether it is fixed in the room. If it is, turning away puts the
cues, the place questions and Stop behind the wearer: the wearer cannot follow "Turn your head away", cannot answer
the place question, and cannot press Stop (only removal is left). The L-D3 window-place check covers only the seat
facing the monitor.

Replacements.
- Line 7, last sentence, becomes: "Q4 (the bottle) and Q7 (the screen) are facts with no recommended answer: their values are placeholders. Q13 (the window in the headset) has no recommended answer; the card does not use its answer, but checks on the day where it matters: the L-D3 window-place check, and the facing check in Dialog A of L-D4 and L-D5."
- In "The break" (line 54), after "nothing is moved.", add: "Then, facing that way, the wearer checks that the window's text can be read and its Stop button seen. If no direction both avoids every screen and shows the window, the wearer faces the way the window can be read: a screen's box is noted, not a reason to hold the step. [ASSUMES Q8]"
- Dialog A for L-D4 and L-D5 gets one more question (L-D4: questions 1, 2, 3 and this one, four in all; L-D5 the same): "Facing the way you will face for this step, can you read the window's text and see its Stop button?" - "Yes, I can read it and see Stop" / "No". On "No": open no window, even after "Go"; ask the wearer to turn until both can be seen, and put Dialog A up again. [ASSUMES Q8]

### M8. Line 237 and line 457: what follows a failed step is left to the Frame manager, and can put the Stop run before an owner's repeat

Problem. Rule (c): "one that does not depend on it may still be offered" leaves the choice to the Frame manager.
B4's six pass conditions (line 395, the owner's of 2026-12-02) end "(6) otherwise B4 is repeated under a new
approval"; rule (f) offers a repeat only after my answer; line 457 says only that L-D4 and L-D5 are not staged. If the
Frame manager goes on to the Stop run at once after a failed B4 (it "does not depend on any step"), the Stop run is no
longer last when the repeat comes (rule 6), or the owner's condition (6) cannot be met that day. The same holds after a
failed L-D2 or L-D4.

Replacement for line 237, second sentence on:
> By rule 2 of route step 6 (accepted by the owner on 2026-12-06), the steps that depend on the failed one are not staged that day (B4 needs L-D2; L-D4 needs L-D3, L-D2 and B4; L-D5 needs L-D4 and B4). After a failed step send me its files and wait for my answer before the next first word: I answer whether a repeat is offered to the owner (rule (f); for B4 its own condition (6)) or the sitting goes on with the next step in the order that does not depend on the failed one, which you then offer in Dialog A. Nothing after L-D3 runs unless its blank-in-each-pause answer is `yes` (Step 1; rule 1). The Stop run depends on none: it comes last, after the last step that runs that day, including any repeat, but not after a sitting ended by rule (b) (rule 6).

Line 457, last sentence, becomes:
> A refused solve means B4 failed (condition 6): L-D4 and L-D5 are not staged; wait for my answer (rule (c)), which says whether B4 is offered again under a new approval (rule (f)) or the Stop run follows.

### M9. Line 774 and line 183: "Why did you press Stop?" is asked of a wearer who did not press it

Problem. The removal dialog's "I could not press Stop" leads to "the Stop question", whose words are "Why did you
press Stop?". The truthful answer is "I did not". Its labels are still right.

Replacement for line 774:
> - "I could not press Stop": then the Stop question in these words: "Why did you want to stop?", with the Stop question's four labels and their consequences (at the Stop run, its own dialog, with "When you pressed Stop" read as "When you took the headset off").

---

## should_fix

### S1. Line 769: "the first standby after your release is the planned one" misreads an early removal

Problem. A removal before the cue (the wearer cannot press Stop at 5 s; or takes the headset off after the release and
before clicking Start) is taken for the planned one, so you do nothing; at L-D4 the removal before Start leads to a
`headset_in_standby_at_start` refusal that spends the record. The cue comes 20 s (L-D4) or 84 s (L-D5) after the first
frame, which is after Start, which is at least about 1.2 s after your release; SteamVR's signal comes 5 to 8 s after
removal. So a standby less than 25 s (L-D4) or 89 s (L-D5) after your release cannot be the planned one.

Replacement for line 769, "One exception: at L-D4 and L-D5 the first standby after your release is the planned one (the window's cue at 20 s or 84 s)." with:
> One exception: at L-D4 and L-D5 the first standby that comes at least 25 s (L-D4) or 89 s (L-D5) after your release is the planned one (the window's cue at 20 s or 84 s after the first frame); an earlier standby is "any other standby" below.

The same in line 233 ("at L-D4 and L-D5, the second standby after your release" becomes "at L-D4 and L-D5, a standby after the planned one") and in line 538 ("this first standby after your release is the planned one" becomes "the first standby at least 25 s after your release is the planned one").

### S2. Lines 465 to 482: the hand-over relies on your shell keeping variables

Problem. The card sets `SINCE` on the same line as the journal command (line 124), as if your shell does not keep
variables between commands; the hand-over sets `SOLVE`, `REGION`, `ALIGNMENT` and `SOLVE_REGION` in one command and
uses them in later ones. If your shell does not keep them, the printf line prints `region_numbers=0` right after
`hand-over set`, the guarded L-D4 and L-D5 blocks print nothing, and the record check reads an empty `$SOLVE`: the
camera boxes cannot be staged at all, although nothing is wrong.

Add after line 482:
> If your shell does not keep variables from one command to the next (the printf line prints `region_numbers=0 alignment_numbers=0` right after `hand-over set`), send the hand-over block, the printf line and the block that uses the values (the staging block, or the record against the solve) together as one command each time, and compare that printf line with the run terminal's. The run terminal keeps its variables; type the hand-over there once, and again after a new shell.

### S3. Line 168: Dialog A's question 3 cannot be answered truthfully when there was no break

Problem. It is asked "after a break, or a standby since the last step". Before L-D5 (after L-D4's planned removal)
and before the Stop run there was no break; "as before the break?" has no referent.

Replacement for line 168:
> Question 3 (after a break, or a standby since the last step): "Does passthrough look as it did before you last took the headset off?" - "Yes, as before" / "No, it looks different" (on No stage nothing and tell me).

The same words in "The break" (line 54).

### S4. Lines 52 and 159: the duration does not follow from the card's own numbers

Problem. By the card's numbers: on 2026-12-06 the dialogs before the first word took about 3 minutes (heat, briefing,
readings), the window's opening to the release 42 s with one short page, the after-run dialogs about 1 minute and the
reading after it about 0.5 minute (E114), for a 30-second run without display. Each displayed step adds a 30 s watch,
the Result page, longer notice pages (two at the camera steps, the export notice long), two to three after-Close
dialogs and the journal and extraction readings. Per step: about 3 (Dialog A and briefing) + 1 to 4 (window to release)
+ the run (1.5, 2.2, 1.8, 0.7, 1.7, 1 minutes) + about 1.5 (window questions, watch, Result) + about 2 (Dialog C and
the step's own) + about 2 (readings, extraction, journal). That is about 11 to 14 minutes for L-D3, L-D4, L-D5 and the
Stop run, about 17 for L-D2 (the dialog before the first word, the extra after-Close dialog) and about 15 for B4 (the
solver, the hand-over, the send at once): about 80 minutes worn, without retries, plus the break and Dialog 0. "60 to
75 minutes" is short, and the owner is told it in Dialog 0 while wearing a headset that read 84 to 97 °C.

Replacement in line 52: "Plan on about 60 to 75 minutes" becomes "Plan on about 75 to 95 minutes, worn". In Dialog 0
(line 159): "plan on about 60 to 75 minutes" becomes "plan on about 75 to 95 minutes with the headset on".

### S5. Line 171: the wearer is not told the window's ten minutes

Problem. The hold ends the window if the last notice page is reached more than 600 s after the opening without a
release, and on the last page the 600 s still run while Dialog B is being answered. Nothing tells the wearer; at L-D2
Dialog B has three questions after two long pages.

Add to Dialog B's text (line 171), after "...when it comes on.":
> The window closes by itself ten minutes after it opened if Start has not been released by then; if that happens nothing was started, and you can try again.

### S6. Line 169 and line 556: L-D5's removal has almost no margin, and the wearer is not told to be quick

Problem. Line 602: "The timeline leaves no worst-case margin: removal at 84 s plus up to 8 s"; the code allows the
wearer 2 s to react. If the bound comes first, L-D5 failed. The wearer's line and briefing say only "take the headset
off when told", with a bottle in the hand.

Replacements. L-D5's line in line 169: "the 60-second run, at most 100 seconds; take the headset off at once when told". At the end of L-D5's briefing (line 556), before "[ASSUMES Q8 ...]", add: "When the screen says 'Take the headset off now', put the bottle down and take the headset off at once: the run has only a few seconds to spare after that cue."

### S7. Lines 358 and 365, and B4: a window text that tells the wearer to press Stop is not covered

Problem. If the camera reader is slow, the run page reads "Waiting N s. If this does not change, click Stop and tell
the Frame manager" (`camera/guide.py` lines 194 and 351, after 10 s). The card's table (line 365) and B4's "The run"
(line 433) do not mention it. A wearer who follows it then meets the Stop question with no label that fits.

Replacements. In the L-D2 table (after line 365) add the row:
> | "Starting the camera reader. Please wait" with "Waiting N s. If this does not change, click Stop and tell the Frame manager" | If the count passes about 20 s, presses Stop in the window; no press on the presenter |

In B4's "The run" (line 433) add: "If the run page shows 'If this does not change, click Stop and tell the Frame manager' and the count passes about 20 s, the wearer presses Stop." In the Stop question (line 186), "Another reason" adds: "(the window's own 'click Stop and tell the Frame manager' is one: the record is spent, rule (c), and rule (e))".

### S8. Line 308: question 1 asserts something the wearer has not been asked to do

Problem. "Just now you took the presenter from the table and pressed 'previous' ten times" is stated in a yes/no
question; nothing tells the wearer to do it first. A first-time reader picks "Not yet", which leads to "I wait" with
no next step.

Replacement: put this at the start of question 1's text: "Before you answer: take the presenter from the table and press 'previous' ten times, then look at the monitor through the headset." In the question, "Just now you took the presenter from the table and pressed 'previous' ten times, and through the headset the monitor is black and still full screen." becomes "After your ten presses of 'previous', the monitor is black and still full screen through the headset." "Not yet" becomes: "I wait. Write to me when it is ready, and I put this dialog up again."

### S9. Lines 773 to 778: Dialog E does not fit your own Ctrl-C after "The window ended or shows something else"

Problem. Dialog B's third label (line 174) has you press Ctrl-C if the window still runs, "then Dialog E". Dialog E's
text names "a Cancel / the ten minutes ran out / Something else": after your Ctrl-C you do not know which, and the
report says `signal`.

Replacement for line 174's consequence:
> release nothing; press Ctrl-C once if the window's process still runs; once the prompt is back, read the report's `status` and `reason` in the run terminal (or the extraction's section A). For `confirmation_declined`, `start_hold_not_released` or the starting state's "Something else", Dialog E as written. For your own `signal`: "What did the window show?" - "A page I did not expect" / "Something about the view or headset" / "I picked this by mistake" / "I do not want to go on today" (the first two rule (e); the third, a retry on the owner's two words with the `-2` names, no answer from me needed; the fourth rule (b)).

### S10. Lines 689 and 701: the Stop run's dialog states facts before you have read them

Problem. Question 5 is shown with "(the run ended when you pressed Stop)" before you know how it ended; after a run that
ended on its schedule this is false. "If the answer does not match the report" needs the report read before the
dialogs, but item 10 reads it after.

Replacements. Line 689: "Here question 5 is shown with "(the run ended when you pressed Stop)" after it." becomes "Before this dialog, read the report's `status` and `reason` from the run terminal. Only when they are `cancelled`/`stop_button`, question 5 is shown with "(the run ended when you pressed Stop)" after it." Line 701, first sentence, stays; it is then possible.

### S11. Line 538: the question after Close on where the box sat has no labels

Problem. "Where did the box sit relative to the bottle: on it, touching it, or off it?" gives no labels; rule (f)
acts on "off". "No box" (which the window offers) is missing.

Replacement: add after the question: `- "On the bottle" / "Touching it" / "Off it" / "I saw no box"` ("Off it": rule (f); "I saw no box": sent with the step's files, as a centre answer `no_box`).

### S12. Missing [ASSUMES] marks

Problem. The marks are to let a different answer be applied by search; these sentences depend on an answer and carry
none.
- Q9 (option 2 "Typed go-aheads only" changes the two go-aheads; option 3 "Clicks only" removes typed answers): line 163 ("Go: open the <the step> window": the first word), line 172 ("Ready, release Start ...": the second word), line 157 ("A typed answer that fits no label ..."), line 186 ("Typed words that name the passthrough ..."), line 200, line 204, line 274 and line 798. Add [ASSUMES Q9] to each.
- Q12 rests on Q1 (Q12 is asked "only if a rebuild is chosen in Q1"): lines 302, 315, 356, 360: [ASSUMES Q1, Q12].
- Q12: line 358 ("in the build's words, to show the real copy of the picture") and line 371 have no mark: add [ASSUMES Q12].
- Q8: line 169's L-D4 line ("turn away three times") does not depend; nothing to add. The new facing check (M7) carries [ASSUMES Q8].

### S13. Line 49: "the wearer answers your dialogs between steps and after a window has closed" contradicts Dialog B

Problem. Dialog B is answered while the window is open (in the hold). Line 156 allows it; line 49 does not mention it.
The Frame manager's own words of 2026-12-06 were "the card should never have one open while a window can be running";
the card's reading (nothing can be launched before the release) has a precedent: on 2026-12-06 "Ready, release Start"
was picked in a dialog at 13:27:57 while the guided window held Start (E114), and the hold took 42 s.

Replacement for line 49, its second sentence:
> Between steps, in the Start hold (Dialog B only: before your release nothing can start, as on 2026-12-06 at the positions run), and after a window has closed, the wearer answers your dialogs (a typed answer is always possible; any message the owner types also closes an open dialog).

### S14. Line 50: low battery has no next step

Problem. "If the charger is not online and the battery reads under 30 %, stage nothing: tell the owner and me." Then?

Add: "Put Dialog A up again once the charger reads online; until then stage nothing."

---

## note

- N1. Line 249: the L-D3 pauses start at about 20.4 s, 43.6 s and 66.8 s (405 updates in four segments of about 101, `synthetic_rows.schedule`), so "about 20 seconds apart" is the boxes' time between pauses, not the start-to-start spacing (about 23 s). Clearer: "There are three pauses: the first about 20 seconds after the boxes appear, then one about every 23 seconds."
- N2. Line 637 and line 670: the Stop run's last notice page shows the synthetic boxes' plan ("with pauses in which it goes blank. Two questions can be answered during the run, and all four are asked after it."). Add to the briefing: "The window's page speaks of pauses, as at the first step; in this run there is one."
- N3. Line 315 and line 358: "answer Yes if you pressed 'next' three times when the screen asked" reads "at least three times": a fourth press is harmless (the horses stay up), and a wearer who pressed four times would answer No truthfully under the present words.
- N4. Line 387 and the Result page: at L-D2 the window's result line reads "Print held: N of M" (`display_guide.py` line 548). Under Q12's recommended answer the card does not say whether this line is reworded; add it to `<PRINT_QUESTION_TEXT>`'s row of the placeholder table, or tell the wearer that "Print held" there means the monitor's picture.
- N5. Line 163: "Take the process reading, type the staging block, then the window block." At L-D4 and L-D5 the record check against the solve comes between them (lines 504 and 572). Add: "(at L-D4 and L-D5, the record against the solve in between)".
- N6. Line 162: B4 has no briefing in its section; the slot "<The step's briefing, in its section.>" is empty for B4. Say "(B4: none beyond its line)" in line 169.
- N7. Line 201 against line 757: item 2 says "This holds for every window of the sitting"; line 757 says "After a first window that did not appear". Use "a window that did not appear" in line 757.
- N8. Line 320: a "No" to "Monitor dark" has no next step for you. Add: "then put Dialog B up again with its three questions when the owner writes that it is right."
- N9. A released window whose Start is never clicked waits on (the 600 s apply only before the release, `display_window.py` lines 462 to 469), and your look-only wait returns only on the window's exit, a chat message or a standby. The record then expires after 60 minutes, which is handled. Optional sentence after line 204: "If the owner neither clicks Start nor Cancel, wait; the wearer can Cancel, write to you, or take the headset off."
- N10. Line 172: "the step's report file does not exist" does not prove the window is still before Start: after a Cancel or a hold run out the window stays on its Result page until Close. A release then is harmless (nothing can start); the extraction's section A sends the attempt to "A refusal, a retry, a spent record". No change needed beyond S9.
- N11. Line 33: the full-height candidate is described in upright terms and the drafted one in pre-turn terms ("0.07 to 0.93 across before the turn" against "0.03 to 0.67 across upright"). Use one frame for both, for example: "either `0.07,0.33,0.93,0.97` (upright: 0.03 to 0.67 across, 0.07 to 0.93 down) or `0.00,0.33,1.00,0.97` (upright: the same 0.03 to 0.67 across, the whole height down)".
- N12. Line 705: run the `pgrep` line right after the prompt is back, before Dialog C, so that it reads the state at Close: "Also, as soon as the prompt is back and before Dialog C, type this ...".
- N13. Line 5 and line 142: `<STEP>` for the Stop run is `stop-run` in file names (`scope-stop-run-2.json`), not "Stop run". Add "(the Stop run: `stop-run`)".
- N14. Before issue (not card text): the `extract_sitting.py` beside the draft in `tcc/` is the unpatched one (SHA-256 0630d902…702af); the card's `<EXTRACT_SCRIPT_SHA256>` is the patched one (302e7936…a6c8, `stoprun/final/extract/extract_sitting.py`). Sending the `tcc/` copy makes Part 0 step 7 fail, and nothing can be read by the rule.
- N15. Line 457: say whether you wait for my answer to "Send me at once after B4" when the solve is solved. As written you go on (break, then L-D4), which matches the region brief; add "When it is solved and the list holds, you need not wait for my answer."

---

## Walk-throughs

### The whole sitting in order (as written, with the fixes above)

Issue message; Part 0 (Dialog 0 before its report; `--validate` before the headset goes on; the owner sets up the
monitor with the headset off). L-D3: Dialog A (heat, briefing with the window-place sentences, labels mapped), process
reading, staging, window, item 2 (30 s), Dialog B (hold; allowed by S13), release, look-only wait, Close, Dialog C (two
dialogs), the window-place question, readings, extraction, rule. Blank `yes` and window-place Yes: L-D2. Dialog before
the first word (three questions; S8, M5), Dialog A (Q1, Q2, Q3 if a standby), staging, window with `--describe`, Dialog B
with two more questions, release, the run (cues reachable when the reader is ready within about 10 s; otherwise "not
enough time"), Dialog C (with M6), the three-question dialog, monitor off. B4: Dialog A with the monitor question (four
questions at most), run, solver, extraction, send at once, hand-over in both shells (S2). The break, facing away, facing
check (M7). L-D4: record check, run, planned standby (S1), "Headset back on", watch, Dialog C, the box questions (S11).
L-D5: the same with the one-metre and agreement questions (four in one dialog). Stop run: its briefing, its staging as
L-D3 with `--max-seconds 70`, run, Stop at count 0150 or later (about 33 s; until about 0285 at 60 s), Dialog C with its
own dialog (S10), `pgrep`, extraction, its own list. After the sitting: the SV7 call. Every dialog stays within four
questions of at most four labels, the Stop run's five-way question by a typed fifth answer.

### Each early end the six rules name

- Rule 1, a No to the blank at L-D3: rule (b), the sitting ends, the Stop run does not run (line 237; consistent with
  the owner's "the sitting ends after them"). "Not asked" or an early `yes`: rule (e), everything waits, the Stop run too.
- Rule 2, a failed step: as written, undefined whether to wait (M8). With M8: send, wait for my answer, then the next
  independent step or a repeat, the Stop run last.
- Rule 3, L-D4 centre `off`: rule (f), wait; B4 repeated under a new approval, the hand-over retyped with `b4-solve-2.json`,
  L-D4 again under `acceptance-sitting-L-D4-2`; L-D5 waits. Covered.
- Rule 4, a repeat: new approval, new record, `-2` names, only after my answer. Covered; the retry/repeat line between
  an unspent and a spent record is drawn (line 755). The two own-Ctrl-C retries contradicted it (M3).
- Rule 5, the break: covered; with M7 the facing check closes the Q13 gap.
- Rule 6, the Stop run last: covered for a clean day and a (b) end; open after a failed step (M8).

### Every end of a run

Completed: the step's list. Stop: the Stop question (M9 for the removal variant). Standby: "A removal during a step"
(M4 before Start, S1 at L-D4 and L-D5). Ctrl-C: Dialog D (M2). Refused before Start: "Did not start" and "An expired
record". A window that never appears: item 2, wait for my answer. A hold that runs out: Dialog E. A helper or bridge
error, a worker that does not report: rule (e). A crash: rule (b), "A crash or a restart". A Cancel: Dialog E. A
window that ended while Dialog B was open: Dialog B's third label (S9).

### The canary on the monitor, each wrong press

One "next" before the cue: harmless (the second black screen). Two before the cue: the horses show during the
panel-only span, `label_frames_panel_only` above 0, L-D2 fails; question 6 may show it. One press lost at the cue: the
horses still show (two presses from the first screen suffice). Two lost: black, `label_frames_print` 0, L-D2 fails;
the wearer truthfully answers Yes (three presses), the list still fails on the count. "Previous" pressed at the cue
instead of "next": black, L-D2 fails. A fourth "next": harmless (N3). The ten "previous" forgotten: the horses stay lit
through the watch; without M6 a truthful wearer may end the sitting. The page's instruction screen (Escape): press
nothing more; the canary may fail; tell afterwards. The window text "click Stop and tell the Frame manager": S7.

### Timing

First word to release: the process reading, staging (the manifest verified again), the window block (L-D2 and B4 with
`--describe` first), the starting state, one or two notice pages and Dialog B (three questions at L-D2): on 2026-12-06
the opening-to-release took 42 s for one short page; for the export notice allow several minutes. The 600 s run from the
window's opening and are applied only on the last page, and keep running while Dialog B is open (S5). The record allows
60 minutes from staging. The whole sitting: about 80 minutes worn by the card's own numbers (S4), plus the break.
