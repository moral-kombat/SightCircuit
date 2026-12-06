# Literal check of the preparation sitting card (adversarial read)

Card read: `prep/preparation-sitting-card.md` (82,706 bytes, 523 lines, 21:04). Code: <checkout> at main
ca02d42 (6589156 plus two evidence-only merges; `git diff --stat 6589156 ca02d42 -- sightcircuit scripts tools tests` is
empty; `git diff --stat 357b45b 6589156 -- sightcircuit/camera/guide.py sightcircuit/commands/camera_guide.py
sightcircuit/camera/region.py` is empty too, so the window texts below hold for both builds).

Tags: **read** (file:line), **ran** (by me here), **not known** (on the headset). What I ran here: only read-only commands
(grep, sed, sha256sum, `git show`/`git diff` read-only, loadavg 0.28). I executed no script, no window and no test; I
rely on the draft's rehearsal outputs in `prep/cardblocks/` and `prep/doctored/` where I say so. Nothing touched the
headset; nothing here approves a run.

Line numbers are the card's.

---

## must_fix

### M1. Line 5: the placeholder rule forbids the card's own run-time placeholders

Problem (read): line 5 says a card that still holds a placeholder in a part in force is not to be used for that part. But
`<REGION_D>` and `<REGION_D_IN_WORDS>` (lines 368, 370, 431, 439, 469, 517) are filled only by the coordinator's answer
after Part C when C and D are both in force; `<D2>` (487, 521) is computed by the Frame manager at the time; `<N>` and
`<on / off>` (186, 212, 299, 431, 522) are the Frame manager's readings. Read literally, Part D can never run when C is
in force, and no first-word dialog can be put up.

Replacement for line 5:

> DRAFT: every `<...>` is a placeholder. All but five are filled by me when the card is issued (the list is at the end).
> The five filled later are: `<N>` and `<on / off>` (your readings at the time, Part 0 item 4); `<D2>` (you compute it
> at the time, Part D's repeat); `<REGION_D>` and `<REGION_D_IN_WORDS>` when Part C is in force (my answer after Part C
> names them; until it arrives Part D does not run). A card that still holds any other placeholder in a part that is in
> force is not to be used for that part: tell me.

### M2. Line 393: the dry run describes a different page from the one the owner has

Problem (read): the page has ten screens, "The first two are plain black. The other eight show the picture"
(`canary/page/setup-text.txt`; `owner-note.md:13` "press next once (still black), again (horses), again (horses)";
fix-report.md: tests "one early next black, two put the picture on"; final.md K4 "Black, press, black, press, horses,
press, horses"). From the first black screen, the first "next" stays black and the **second** shows the horses. The card
says "Press next: black. Next: black. Next: horses. Next: horses." The owner doing the dry run sees horses at the second
press, where the card says black, and by the card's own logic answers "Not possible" or doubts the page.

Replacement for line 393's first two sentences ("Enter: ... the presses past the first screen do nothing."):

> 6. **The dry run.** Enter: the monitor goes black and full screen (if not full screen, F11). Press next once: still
>    black (the second black screen). Next: the horses. Next: the horses. Then previous ten times: black, and the
>    presses past the first screen do nothing. Check that no browser frame, tab bar or taskbar shows.

(The rest of item 6 stays.)

### M3. Lines 64-66, 386, 391 and 393: when the owner does the set-up contradicts the rest of the card

Problem (read): item 6 says the set-up is done "before the headset goes on for Part D (its 15-minute presenter test can
run during Parts A to C)" and that "Until Part D the presenter lies on the table, not in the hand". Line 386 puts the
set-up dialog ("Done, as written" / "Not possible") **before Part 0's report**, and line 391 asks for W and the distance
**in Part 0's report**. So (a) at the set-up dialog the owner has usually not done the set-up yet, and "Done, as written"
cannot be answered truthfully; (b) the 15-minute test's last steps (press "next" once, then "previous" ten times) would
fall during Parts B or C, with the headset on, the presenter in hand against item 6, and possibly during a camera run or
its watch; (c) measuring W and the distance needs the headset off, which Part B and C exclude. The Frame manager cannot
resolve this order without asking.

Replacement for item 6's Part D bullet (line 66):

> - Part D: the canary's monitor set up as Part D's "Set-up" says, done by the owner with the headset off: during Part A
>   (which needs no headset), or before the sitting, or, if neither, after Part C with the headset off. The 15-minute
>   presenter test ends with the headset off and never during a camera run or its watch. A tape measure; the wireless
>   presenter (or the keyboard of the monitor's device); the controller for the window. Apart from the set-up, until
>   Part D the presenter lies on the table, not in the hand or on the lap, and the monitor shows the page's first black
>   screen or is switched off.

Replacement for line 386's second sentence:

> In short, shown to the owner in one dialog when the owner writes that the set-up is done (before Part B's first word
> if Part B is in force, otherwise before Part D's "Before the first word"), the text shown beside a label "Done, as
> written" / "Not possible" (on "Not possible", Part D does not run; tell me what they picked or typed). Before that,
> the same text is shown once in Dialog 0's follow-up so the owner knows what to do.

Replacement for line 391's "Tell me W and the distance in Part 0's report.":

> Tell me W and the distance in the message after the set-up dialog (with Part A's report if it comes then).

### M4. Line 69 (Dialog 0): the words item 6 says are told in Dialog 0 are not in Dialog 0's text

Problem (read): item 6 (line 64) says "What the owner needs ready, told in Dialog 0", but the quoted Dialog 0 text
(line 69) says nothing of the bottle, the monitor set-up, the tape measure, the presenter on the table or the
controller. The Frame manager shows the quoted text; the owner is never told.

Replacement: insert into Dialog 0's text, before "Please do not open the Arcturus app":

> "Please have ready: <NEEDS_FOR_PARTS_ISSUED>. Until the check at the monitor, leave the presenter on the table, not
> in your hand."

and add to the placeholders table: "`<NEEDS_FOR_PARTS_ISSUED>` | Dialog 0 | from item 6 for the parts in force: B and
C: 'the brown glass bottle, in reach'; D: 'the monitor set up as the set-up text says, with the headset off; a tape
measure; the presenter; the controller'".

### M5. Line 129 (A5): `--query-gpu` output is discarded, then the card asks to compare it

Problem (read): the block sends `--query-gpu` to `/dev/null`, and line 132 asks the Frame manager to compare its output
with the record of 2026-11-28 (byte-identical then, 6,297 bytes, `bf0afb95…7183`, E113:77). Nothing is left to compare.
(`--query-gpu` reads no camera and no buffer: docs/reference/camera-helper.md:69, read.)

Replacement for line 129:

```bash
artifacts/camera-helper/sightcircuit-camera-helper --query-gpu > "$HOME/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json"; echo "query-gpu exit $?"; wc -c < "$HOME/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json"; sha256sum < "$HOME/acceptance-sitting/query-gpu-<COMMIT_SHORT>.json"
```

and in line 132 replace "Compare the `--query-gpu` output with your record of 2026-11-28" with "Compare the byte count
and SHA-256 with your record of 2026-11-28". (Put `mkdir -p ~/acceptance-sitting` at the start of A5; see S5.)

### M6. Line 79 and line 174: "Not today" and a Part A that stops half-way leave the build in place undefined

Problem (read): on "Not today", "Part A does not run, and nor does any part that needs it". No part says it needs Part A:
Part B's build in place (line 174), C's "When" (252) and the pinned-binary rule (36) all switch on "if Part A is in
force", and Part A *is* in force (issued) even when declined. The Frame manager must decide whether B to D run on
357b45b. Worse, if Part A stops after A3 (checkout moved) or inside A4 (some binaries rebuilt), neither "357b45b as
built on 2026-12-03" nor "`<COMMIT>` as built in Part A" describes the Frame; the stop rule says "wait" but nothing
says that B to D cannot run.

Replacement for line 79's second label text:

> "Not today" (Part A does not run; Parts B to D then run, if in force, on 357b45b as built on 2026-12-03, exactly as
> if Part A had not been issued: tell me)

(or, if the coordinator prefers: "...; no other part runs in this sitting: tell me" -- the coordinator's choice; the
card must say one.)

Replacement for line 174:

> **The build in place** is `<COMMIT>` as built in Part A of this sitting if Part A ran to A10 as it expects; `357b45b`
> as built on 2026-12-03 if Part A was not issued or the owner answered "Not today". If Part A started (A3's merge ran)
> and did not end as it expects, there is no build in place: no camera part runs in this sitting.

### M7. Line 33 and line 388: "never an image" forbids handing the owner the monitor page; and who hands it over is undefined

Problem (read): line 33 says "never pixels, never an image, never a part of one" are saved or sent, with no scope. The
monitor page carries the public horses picture as an embedded image (canary-monitor.html, 196,450 bytes;
setup-text.txt: "Picture: darknet-horses.jpg, 773 x 512 pixels"). Read literally, the Frame manager may not pass the
page on, and the owner must "save the page sent with this card" (line 388): the card goes to the Frame manager, not to
the owner, and nothing says who gives the owner the page or how.

Replacement for line 33:

> - No gate opens and no row is accepted by anything here. Of the cameras' data, only counts, labels, scores, boxes,
>   timings and format metadata are saved or sent; never a camera pixel, never a camera image, never a part of one.
>   (The public horses picture inside the monitor page of Part D is not camera data; it is the picture the canary
>   shows.)

Replacement for line 388's first sentence:

> 1. **The page.** On the device that drives the monitor, the page `canary-monitor.html`, which <PAGE_DELIVERY> (you
>    do not send it yourself unless that says so), saved there.

and add `<PAGE_DELIVERY>` to the placeholders table ("how the owner receives the page: from me directly, or from you
with this card").

### M8. Lines 35, 409 and 464: the monitor carve-out softens the passthrough rule

Problem (read): the standing rule is "any change to the passthrough picture during a camera run or its watch stops the
camera track". The card adds that the monitor lighting up "is a change in the room", gives the wearer a label "Only the
monitor changed", and tells them "the monitor lighting up and going black again is a change in the room". final.md
section 1 (K) "Rule conflicts" keeps open whether the bright monitor moves the camera's exposure (c) and says any change
of the passthrough picture the wearer sees falls under the rule "unchanged and not softened by any briefing". A wearer
who sees the whole view dim or shift colour as the monitor lights up is, by the card's words, invited to answer "Only
the monitor changed".

Replacement for line 35's last sentence:

> The monitor of Part D showing the picture where it was black is a change of what is in the room. Everything else
> counts: if, as the monitor lit up or went black, the rest of the view got brighter or darker, changed colour, froze,
> flickered or juddered, that is a change of the passthrough picture and the rule applies, whatever its cause.

In line 409 replace "the monitor lighting up and going black again is a change in the room, and anything else that
changed in the passthrough counts" with "the monitor itself lighting up and going black again does not count; if the rest
of the view got brighter or darker, changed colour, froze, flickered or juddered, that counts, whatever caused it".

In line 464, Question 1's text, replace "The monitor lighting up and going black is not a change of the passthrough."
with "The monitor itself lighting up and going black does not count; the rest of the view getting brighter or darker or
changing colour does." and the label "Only the monitor changed" with "Only the monitor itself changed; the rest of the
view stayed as it was".

### M9. Lines 297 and 399-409: the window tells the wearer to click Stop where the card says not to

Problem (read): while the reader is not ready, the window shows "Waiting N s" and, from 10 s on, "Waiting N s. If this
does not change, click Stop and tell the Frame manager" (`sightcircuit/camera/guide.py:109`, `:194`, `:351`). The
card's wearer words for C (line 297) and D (line 409) say "Press Stop only if the passthrough changes or you want to
stop", and D's list maps "Starting the camera reader. Please wait" to "hands down" without that line. The wearer meets
a contradiction mid-run with no way to ask. In D it matters: a reader later than about 10 s cannot reach the second cue
(the card's own line 454).

Replacement: add to the end of the wearer's words in C (line 297, before "The report holds") and in D (line 408, as a new
list item after 'Starting the camera reader. Please wait'):

> - If under 'Starting the camera reader. Please wait' the window adds 'If this does not change, click Stop and tell the
>   Frame manager': click Stop, as it says. That ends this run; nothing else is needed from you.

and in "If it started but did not run to its end" (line 330) add: "A Stop pressed because the starting screen said so
is such an end; the owner's Stop reason is 'Another reason' (write down what they type)."

### M10. Lines 322 and 452: after the release nothing bounds the wait for Start, and the Frame manager has no rule

Problem (read): the 600 s hold applies only until the release; once released the window no longer polls or times out
(`sightcircuit/commands/camera_guide.py:866-868`: `poll_hold` returns once `hold_released_ns` is set). If the wearer
never clicks Start (did not see it come on, put the controller down, waits for a sign), the window waits indefinitely
with Start live, and the card forbids any dialog "until the run terminal's prompt is back". Nothing says what the Frame
manager does.

Replacement: add after line 322 (and by reference in D after line 452):

> If no run has started 3 minutes after the release (no camera line in the journal since the release and no
> `sightcircuit-camera-helper` process), write the owner one chat line in your session, not a dialog: "Start is on in
> the window: click it when you are ready, or click Cancel." If nothing has started 10 minutes after the release,
> press Ctrl-C once in the run terminal: the window ends with no camera opened (`guide.ended_by` `signal`); then "If it
> did not start", with the reason dialog. A Start click after your chat line is the run as usual.

(The process check is read-only; whether a helper process is visible by name on the Frame is not known.)

---

## should_fix

### S1. Lines 46, 168, 244 and 358: the waits for my answer have no bound or default

Problem (read): the Frame manager cannot ask during a sitting, yet the card waits for the coordinator at Part 0 (if
anything differs), A10, after Part B (if anything differs) and between C and D. Nothing says how long, what the owner is
told, or what follows silence. Line 358 at least says D does not run without the answer, but not when to give up.

Replacement: add to "How words and answers are given" a fifth item:

> 5. **Waiting for my answer.** Where this card says to wait for my answer, tell the owner by chat that you are waiting
>    for the coordinator and that they may take the headset off. If no answer has come 30 minutes after your message,
>    the parts after that point do not run in this sitting: tell the owner, then send me "After the sitting".

### S2. Lines 35 and 42: the journal lines that stop the camera track have no command and are incomplete

Problem (read): operator-points point 9 (3) settled one read-only `journalctl ... | grep -E 'Color passthrough cameras
disconnected|Color passthrough requested: 0|Passthrough cameras paused|Restarting cameras|Large shown VIO jump|Game
process added'` after each run, with "requested: 0" and "Restarting cameras" as stops and "Passthrough cameras paused"
a stop only without a standby in the 10 s before it. The card names only "Color passthrough cameras disconnected" and
gives no command.

Replacement: add after line 42:

> - **After each camera run's watch**, read only, from that run's first word (`SINCE="YYYY-MM-DD HH:MM:SS"`, local time):
>   ```bash
>   journalctl --no-pager -o short-iso --since "$SINCE" | grep -E 'Color passthrough cameras disconnected|Color passthrough requested: 0|Passthrough cameras paused|Restarting cameras|Large shown VIO jump|Game process added'
>   ```
>   Between Start (or the typed `yes`) and the end of the watch: "Color passthrough cameras disconnected" is the
>   passthrough rule; "Color passthrough requested: 0" or "Restarting cameras" stops every further camera run: tell
>   me; "Passthrough cameras paused" does the same only when the journal shows no standby in the 10 s before it.
>   "Large shown VIO jump" is only reported. "Game process added": "The Arcturus application". Lines outside that
>   span are only reported. (Not rehearsed: the cloud has no journal.)

### S3. Line 48: what a rise of a usual count means is missing

Problem (read): operator-points point 7: "A rise of IPE at a headset-on, and of colour or ownership at an opening of the
application, is reported only; a rise of any other count during a step is rule (e)". The card lists the counts but
not this rule.

Replacement: add to item 1 after "counts IPE 5, colour 1/1, ownership 1, the rest 0.":

> A rise of IPE at a headset-on, and of colour or ownership at an opening of the application, is only reported; a rise
> of any other count between a run's first word and the end of its watch stops every further camera run: tell me.

### S4. Line 36: the pinned-binary rule has no step that checks it

Problem (read): Parts B, C and D never compute a checksum before running the helper, so "If a binary's SHA-256 is not
the one ... stop" is never tested.

Replacement: add to B's "When" (line 176), and as item 1a of C's and D's preparation:

> ```bash
> sha256sum artifacts/camera-helper/sightcircuit-camera-helper
> ```
> Expect the helper's SHA-256 of A4 (without Part A: `d92eebc8…37c7`). Anything else: stop and tell me.

### S5. Lines 137-140 (A6): the directory is made after the block, and "two cores" is not in the block

Problem (read): the block redirects into `$HOME/acceptance-sitting/` while the `mkdir` stands in a parenthesis after it;
read in order, the block runs first. "Two cores" is not in the command; E112:61 records the 2026-12-03 run "at nice 10
on cores 0 and 1".

Replacement: start the block with `mkdir -p ~/acceptance-sitting;` and write "two cores, as you ran them on 2026-12-03
and 2026-12-06 (nice 10, cores 0 and 1)" in place of "two cores".

### S6. Line 166 (A9): the cold-start exception is wider than the one known since 2026-12-03

Problem (read): teardown-check-card.md:57 allowed it only for a `camera` part whose reason is `consumer_stalled` or whose
`frames_sent` is 0. The card drops that qualifier, so any camera-part failure counts as "the cold start".

Replacement: "If the first failed only in its `camera` part (every other part ok), with that part's reason
`consumer_stalled` or its `frames_sent` 0, and the second says `validated`, ..."

### S7. Line 116 (A4): the OpenVR fetch and the builds' hint lines

Problem: the card says the bridge and watcher builds "fetch it only if it is missing (it is not)". The build clones
OpenVR when `.cache/openvr` is missing (scripts/build_openvr_tool.sh:47-59, per the draft report; read by the draft,
not re-read by me), which would be a pull that Part A does not name if the cache had gone. Also, ran in the cloud
(`prep/build-*.log`), the bridge build prints "Validation check (no VR, nothing shown): artifacts/overlay-bridge/... 
--validate-stdin < /dev/null" and the watcher build prints "Offline check: ... --describe"; a literal reader may take
these as steps.

Replacement: insert before the second block of A4:

> First, read only: `git -C .cache/openvr rev-parse HEAD` must print `0924064316de3effbcd1acf1e309182a2deb1c05`. If it
> prints anything else or fails, stop: the builds would download OpenVR, which this card does not name.

and after the expected lines: "The bridge's 'Validation check ...' line and the watcher's 'Offline check ...' line are
hints the scripts print; do not run them (A5 runs the watcher's `--describe`)."

### S8. Line 194 (B1): the guide link names `<COMMIT>` even when the build in place is 357b45b

Problem (read): without Part A the link points at a commit that is not on the Frame. The block (docs/guides/
camera-probe.md:386-408, read) is the same at 357b45b and 6589156 (draft report), but the card must not depend on that.

Replacement: "the command block of 'Phase B: the reader active for at most 10 seconds, metadata only' in the
checkout's own `docs/guides/camera-probe.md` (the build in place), exactly as printed there, with `--probe-frames 10
--max-seconds 10`."

### S9. Line 29: rule 4 sends the Frame manager to sections Part B does not have

Problem (read): "follow 'If it did not start' or 'Any other end' of that part"; Part B has "Every other end" (lines
202, 240) and nothing named "If it did not start".

Replacement: "...and then follow, in Parts C and D, 'If it did not start' (before Start) or 'If it started but did not
run to its end'; in Part B, that check's 'Every other end'."

### S10. Lines 259, 334 and 464: the Stop question has no truthful answer after a headset-off end, and "input green"

Problem (read): after a standby and your Ctrl-C, "Did you press Stop, or did the run end by itself?" offers only "It
ended by itself" / "I pressed Stop". "Passthrough changed or input green" is old wording for a displayed run; nothing is
displayed here.

Replacement: second dialog, Question 1 labels "It ended by itself" / "I pressed Stop" / "I took the headset off";
Question 2's first label "The passthrough changed (for example it turned green)".

### S11. Line 391: the distance examples and the too-small screen case

Problem (read): the rule gives one distance (0.8 × W, clamped), but the 32-inch example gives a range "0.50 to 0.54 m"
(the clamp gives 0.50). And for 0.9 × W under 0.5 m, "first move the seat" cannot help: no distance satisfies the rule
whatever the seat (final.md section 2: first seat, then monitor, applies to placement, not to W).

Replacement: "32-inch, W about 0.60 m: 0.50 m" and "If 0.9 × W is less than 0.5 m (...), no seat position meets the rule:
use a larger screen at its own distance by the same rule; otherwise Part D does not run."

### S12. Lines 388-393 and 66: page hazards the owner note names are missing; the monitor may be off

Problem (read): owner-note.md:5 "If the presenter has a start/stop, blank-screen or laser button, cover it with tape";
:13 "Check that the browser frame and taskbar are still hidden"; :21 Escape, F11, the Windows key, Alt+Tab and Ctrl+W can
leave full screen; :22 "If the instruction screen appears during a run, press nothing until the run is over". Item 6
lets the monitor be switched off until Part D, but "Before the first word" (line 429) never says to switch it on (and a
monitor's own input banner may show for a moment after power-on: not known).

Replacement: add to item 5 of the set-up: "If the presenter has a start/stop, blank-screen or laser button, cover it with
tape. Never press Escape, F11, the Windows key, Alt+Tab or Ctrl+W on that device during the sitting: they can leave full
screen." and begin line 429's dialog text with "If the monitor is off, switch it on and wait until it shows only black."

### S13. Line 458: how the second attempts of Part D are counted, and what is renamed

Problem (read): "allowed once in Part D in all ... and also after 'Yes, I pressed something'": "also" reads as an extra
attempt. And unlike C (line 328), D does not list where the new names go.

Replacement: "A second attempt (no camera opened) is allowed once in Part D in all, whether its cause was one of Part C's
three reasons or 'Yes, I pressed something': with the `-02` names for the first run, or the `-04` names for the repeat,
in the window block, on the 'Please read' page line, in the release, in the summary and in the removal. No third
attempt."

### S14. Lines 353-356: Part C's rule does not say what F must be

Problem (read): N is compared with 15 and 12 "out of their F, about 20 each" but F is not bounded. The summary prints F
per interval (positions_summary.py:182-183, read; ran in the draft: centre 21, others 20). With dropped frames, F could
be 12 and N 12, which the rule would pass. The coordinator must decide; the card must state it.

Replacement (the coordinator's choice; one way): add to "The run is complete when": "; and F is at least 19 in each of
the centre, up and down intervals".

### S15. Line 38: the Arcturus application opened while a window holds Start

Problem (read): "at any other time no further camera part runs" does not say what to do with an open window before
Start (operator-points point 6: release nothing, Ctrl-C once).

Replacement: add "If a window is open and Start not yet clicked: release nothing and press Ctrl-C once (no camera is
opened); then as at any other time."

### S16. Lines 28 and 322: a chat message from the owner during a run

Problem (read): the Frame manager's wait returns on an owner chat message (fm-all 20261206T202056Z, item 1), but the card
covers chat only while a dialog is open.

Replacement: add to item 3: "A chat message from the owner between your release (or the typed `yes`) and the prompt
coming back: if it asks to stop, or says the passthrough or tracking changed, press Ctrl-C once if the run's process
still runs and write down the time, then follow that part's end rules; anything else, answer after the prompt is back."

### S17. Line 487: the seat moved and measured with the headset on

Problem: moving a chair and measuring "eyes to screen" while wearing the headset is neither safe nor how W and the first
distance were measured (with the headset off, sitting upright, line 391).

Replacement: "On 'Yes': the owner takes the headset off, moves the seat to `<D2>` m eyes to screen by the tape measure
(the monitor does not move), puts the headset back on (item 4: a standby between runs is not a restart; the passthrough
question goes into the first-word dialog), ..."

### S18. Line 56: on a changed platform the work order also asks the offline checks

Problem (read): docs/live-capture.md:134-137 lists, after a platform update, `--describe`, the offline tests and
`--query-gpu`, and after an Arcturus update the two camera checks. With Part A in force A5 and A6 cover the first three;
without it the card runs Part B on a changed platform without them.

Replacement: in item 2 after "Part B runs before anything else that opens the camera": "(without Part A, Part B then
runs only after A5 and A6 have been run as written, on the build in place; they open no camera)".

### S19. Lines 444 and 386: dialog text longer than was shown on 2026-12-06

Problem (read): the Frame manager showed "about 30 lines" beside a label (fm-all 20261206T202056Z, item 2). D's
second-word dialog carries the export notice, the plan-page and notice-page mapping and seven required lines; the set-up
dialog carries six long items. Not known whether more fits.

Replacement: "If the text beside one label would be longer than about 30 lines, put it beside two labels' texts or
split the dialog; the labels and their order stay."

---

## note

- N1. Line 324: "Something changed" can be chosen after the 1.2 s guard, not "at once" (guide.py:108 `GUARD_MS = 1200`;
  camera_guide.py:1049-1050). Replace "at once" with "after about a second".
- N2. Lines 349 and 353: the printed key is `guide.observations.passthrough_after: unchanged` (positions_summary.py:270-
  276; ran in the draft, `cardblocks/b19_L338.out`). Write the full key so the Frame manager matches the line as printed.
- N3. Line 79: "every SightCircuit program is rebuilt": the paused capture-provider binaries (CLAUDE.md
  `build_capture_supervisor.sh`, `build_capture_gpu_check.sh`) are not rebuilt, as on 2026-12-03
  (teardown-check-card.md:41-45). Say "every program this sitting uses".
- N4. Line 238: the field is `capture.stream.ready.build.build_commit` (and `build_dirty`), as the summaries print.
- N5. Line 388: the forced-colours warning is no longer needed after fix F1 (page/fix-report.md); harmless.
- N6. The notice page says "It is a start, not an approval: the run was approved before this window was opened"
  (camera_guide.py:168-169). The card could tell the owner once that this refers to their own "Go".
- N7. Head (line 3) and C's "When" (252): with Part A issued, C and D need Part B in force. Say it in the head so the
  coordinator does not issue A+C or A+D alone.
- N8. Line 326: "it ends `summary exit 3`" for a positions report of a window that ended before Start: by the code
  (positions_summary.py:292-297) `agreed` is false and the exit 3; not run by me (the draft ran the canary case only).
- N9. Labels "End the sitting here" (B, C, D): say once what follows (stage nothing more; send "After the sitting").
- N10. setup-text.txt says one early press "still leaves the screen black, two ... put the picture on" and calls early
  presses "not harmless"; owner-note.md:15 calls one "harmless". The card's Ctrl-C on any press (line 444) is the
  stricter reading; fine.

---

## Checked and found as the card says

| Card | Against | How |
| --- | --- | --- |
| Probe notice (190) | tools/camera_helper.cpp:1741-1746 with 10, 10, 200 | read: equal |
| Export notice (216), bounds line (218) | sightcircuit/camera/contract.py:98-108; confirmation.py:129, :139 | read: equal; E113:115 |
| B2 flags, region 0.19,0.33,0.83,0.97 | commands/camera_recognize.py:687-721; E113:106-109 | read |
| Window title, buttons, page lines (312-314, 444) | camera_guide.py:167-177, 627, 696-697; guide.py:86-100, 226, 230, 387-391 | read; report path shown relative (window_worker.py:58, 68) |
| Canary texts (400-407), steps 14 s / 10 s, needs 6 s, cue at ~14.4 s | guide.py:179-184, 193-197, 218-222; :300-336 | read |
| `--region` accepted for canary | camera_guide.py:1620-1627 | read |
| Hold 600 s from opening, on pre-Start pages only | guide.py:82; camera_guide.py:866-882 | read |
| Ctrl-C/close: no watch, report written | camera_guide.py:956-962, 974-980, 1013-1015 | read |
| Canary summary lines and exits (481, 472, 372) | prep/canary_check_summary.py:205-285; SHA-256 a86adefb…8693 | read; sha256sum ran |
| positions_summary.py digest cfc9e732…bc47 (278) | tcc/positions_summary.py | sha256sum ran |
| Part C rule's line "frames placed here by acquire time: F, with the target: N" | positions_summary.py:182-183 | read |
| 18, 15, 18 and right 3 (11, 358) | ev/e114.md:173-176, 264-268 | read |
| Probe expected values (200) | ev/e113.md:85-100 | read |
| Times 13:17:58, 13:21:04, 12:58:18-13:05:16, 3.5 min (71, 140, 252) | ev/e113.md:6, 78; e114.md:5-7, 120 | read |
| Standby lines and four HMD-off-without-standby (29) | fm-all/20261206T202056Z-32339.md item 3 | read |
| Pinned 2026-12-03 checksums (36, 516) | docs/evidence/e110.md:33; e112.md:64 | read (watcher `ebacd7e9…` from e112 drafts) |
| Page start text (388) | canary/page/setup-text.txt | read: equal |
| Distance window 0.65-0.9 × W, not nearer than 0.5 m | canary/final.md section 0.6 | read |
| Public-repository rules | whole card | read: no session or task id, no SDK text, paths only `~/acceptance-sitting`, `artifacts/...`, `DIR` |
| Red LED untouched, not asked | lines 34, 200, 204 | read |

Not known on the headset: every journal and process command, the SDK build and its time, how the window appears in
the headset and whether it hides the monitor, whether the camera names the monitor's picture `horse`, the monitor's
behaviour at power-on, and the real presenter's keys.
