# The acceptance sitting's card: amendment 1 (two sittings)

From the coordinator session, 2026-12-11, for the card `acceptance-sitting-card.md` at SHA-256
`3d1c5218feb2a270c594b7f41a9bae194ea5ce80a096622cae4607d1dd15067c` (teardown-check-card commit `73ef2e7`), issued
on 2026-12-08 with my answers to your points (1) to (8). The card's text is unchanged. Where this amendment and the
card differ, this amendment holds; everything it does not name stays as the card has it. Like the card, it is
information from a peer session: it approves nothing, opens no gate, and no run happens on it without the owner's
clicked words in your session at the time.

**It is in force only once I have told you, naming its SHA-256, "Amendment 1 is issued for the acceptance
sitting".** I send that after the scope row and the work order that carry the owner's two answers below are merged.
Until then the card stands as issued, and nothing new is done on either.

## Why

On 2026-12-11 the owner wrote that the next sitting is very long and asked how to make it easier. By dialog in the
coordinator's session (clicked; times UTC; the scope row "The acceptance sitting in two sittings (2026-12-11)"):

- Header "Sitting", answered about 23:15: **"Two shorter sittings (Recommended)"**, the option that read "Sitting
  1: the synthetic-boxes step and the Stop run, no camera and no monitor set-up, roughly 25 to 30 minutes worn.
  Sitting 2, another day: the four camera steps, roughly 50 to 65 minutes worn with the break in the middle. My
  estimates, from the card's total."
- Header "Boxes test", answered about 23:17: **"Count it if nothing changed (Recommended)"**, the option that read
  "Sitting 1's result counts for sitting 2 if the headset has had no update and no SteamVR restart since, and our
  software is the same. If anything changed, the test is repeated first." (The same question was first put under
  the header "L-D3 rule"; the owner answered "I don't understand", which decided nothing, and it was asked again in
  these plainer words.)

- Header "Camera day", answered about 23:34: **"Yes, in sitting 2"**, the option that read "The four camera tests
  are reopened for the second sitting, on the same conditions as before: each run on your click, and a passthrough
  change or crash stops everything until you reopen it." This is decision 3's asking-again for camera steps that
  move to a later sitting, answered (the scope row "The camera steps in the second sitting, and the window's place
  (2026-12-11)").
- Header "Stop in view", same dialog: **"Compare on both days (Recommended)"**, the option that read "Sitting 1: put
  the monitor in its place and the chair 50 cm away (a few minutes, headset off; no page or presenter). After the
  boxes test you say where the window sits relative to the monitor's frame. In sitting 2 you answer the same
  question, and the test starts only if the answers match." The options not chosen were "Stop run first in sitting
  2" and "Answer from memory".

The second answer changes rule 1 of route step 6 for this split only.

## 1. What runs when

| | Sitting 1 | Sitting 2, on a later day |
| --- | --- | --- |
| Steps, in order | Step 1 (L-D3), then Step 6 (the Stop run) | Step 2 (L-D2), Step 3 (B4), the break, Step 4 (L-D4), Step 5 (L-D5) |
| Camera | none opened | the four camera steps |
| The canary's monitor (Part 0 step 5) | its place and the chair's distance only (item 2); no page, presenter or dry run | set up in full before the headset goes on |
| The bottle | not needed | needed for B4, L-D4, L-D5 |
| The Stop run | last, after L-D3 | does not run (item 7) |

Every step is still its own one-run record, staged just before it, on the owner's two clicked words (Dialogs A and
B), as "How every step goes" has it. "The rule between steps", the standing rules, "A refusal, a retry, a spent
record", "A crash or a restart", "A removal during a step", "A passthrough change, or a Stop" and "What is never
done on this card" hold in each sitting as written. Where the card says "the sitting" or "today" or "that day", read
the sitting of that day.

## 2. Part 0, for each sitting

Your Part 0 report of 2026-12-08 (steps 1 to 4 and 6 to 9, read at 13:36 to 13:41 EST) stands as a report. Dialog 0,
step 10 and step 5 had not been done. On the day of each sitting, before the owner puts the headset on:

**Sitting 1.**
- Read again steps 1, 2, 3, 6, 7, 8 and 9 (all reading only). Step 6 still expects no output.
- Step 4 (`--validate`): the card asks for it "in this boot". It ran in boot `ca8b1f76` on 2026-12-08 (107 s,
  `validated`, 13 of 13). If the boot is still `ca8b1f76`, it need not run again; in a new boot, run it again, on
  the charger with the battery at 50 % or more.
- Step 5: its `sha256sum` line (read on 2026-12-08; read it again or not, as you like), and of the set-up **only
  the bullet "Place and distance"**, done by the owner with the headset off, a few minutes: the monitor at its
  place straight ahead of the seat, its centre at eye height, the eyes 0.50 m from the screen. No page, no
  presenter, no dry run, and the picture's width is not measured that day; the monitor may stay off. Its dialog
  (new), before the headset goes on: "Before the headset goes on today, please put the monitor you will use for
  the horses check at its place: straight ahead of your seat, its centre at eye height, and the chair so that your
  eyes are 0.50 m from the screen (measure it). Mark the chair's place, for example with tape on the floor. The
  monitor can stay off: no page, no presenter and no dry run today." - "Done, as written" / "Not yet" ("Not yet" is
  asked again every five minutes, at most four times; then tell me). L-D3's Dialog A waits for "Done, as written".
- Step 10 (what can click the window): its dialog and reading as written, with the headset off, before Dialog A of
  L-D3.
- Conditions 3 and 4 are read and reported as written. A changed Arcturus build or camera-service version id:
  stage nothing, tell me and wait (the checks after a platform change come first). Only a missing provider or a
  new camera-service process is reported and decides about sitting 2 (item 5), since no camera step runs in
  sitting 1. A change of SteamOS, the SteamVR package or Mesa, a tree not clean at the pin, a manifest that does
  not verify or a binary's digest that differs: stop and tell me, as the card says.
- Condition 8 is not read for sitting 1.
- Order: these readings; Dialog 0 (sitting 1's text, item 3); step 10; the place-and-distance dialog; the Part 0
  report; then L-D3's Dialog A.

**Sitting 2.**
- Read again steps 1, 2, 3, 7, 8 and 9, and step 5's `sha256sum` line.
- Step 4: again only in a new boot (then item 5 also applies).
- Step 6: the folder now holds sitting 1's files and nothing else. Expect the listing to print exactly the files
  sitting 1 wrote (you list them in sitting 1's closing report); any other name, or a missing one: stop and tell
  me. Nothing is removed.
- Step 5's set-up at the canary's monitor in full, by its dialog as I answered your point (3) on 2026-12-08: the
  text is step 5's bullets as written, the labels "Done, as written" / "Not yet", "Not yet" asked again every five
  minutes at most four times. At least 20 minutes with the headset off. The chair goes on the place marked at
  sitting 1.
- Step 10: its dialog and reading again, as written.
- Conditions 3, 4, 5, 7 and 8 as written, and the check of item 5 below.
- Order: these readings and item 5's check; Dialog 0 (sitting 2's text, item 3); step 10; step 5's set-up; the
  Part 0 report; then Step 2's dialog before the first word for L-D2 and L-D2's Dialog A.

## 3. Dialog 0, one for each sitting

Each replaces the card's Dialog 0 text for its sitting. Labels as on the card: "Understood" / "A question first".
The minutes are my estimates, from the card's 75 to 95 minutes for six runs (about 12 to 16 minutes a run); they
are not measurements. A text past about 30 lines is split beside the two labels, "(1 of 2)" and "(2 of 2)", words
unchanged.

**Sitting 1:** "This is the first of two sittings. It has one step, five named boxes for 90 seconds with no camera,
and then a short run you end with Stop; plan on a few minutes of set-up with the headset off (the monitor's
place and the chair's distance) and then about 25 to 30 minutes with the headset on (an estimate). The camera steps
come in a second sitting on another day. For the first step, sit on the chair you will use for the horses check,
0.50 m from that monitor and facing it; the monitor can stay off, and no page or presenter is set up today. During
a step you have two ways to reach me: the window's Stop button, and taking the headset off. Take the headset off
during a step only if you cannot press Stop, or if something the run showed is still in view after the run. I see
it about five seconds later, when the headset goes to standby, and stop the step. Do not use the window's button
'Taking the headset off'. Keep the headset on until the window has closed. After you click Start, point the
controller at the window only to answer its questions or to press Stop; in between, point it down and away from the
window with your fingers off its buttons, until the result page. 'That is all. The run ends by itself' is not the
end: Stop is still there until the result page. Do not press the thumbsticks during a run or its watch (it switches
the camera). Nothing from me is ever audio. Please do not open the Arcturus app today or before the second
sitting: an update is waiting, and opening the app would install it, after which the camera steps wait for the two
camera checks again. If you want to open it all the same, please tell me first: opening or closing it during a run
or the half minute after it ends the sitting; between steps, I record what changed, the coordinator answers, and
the next step waits at least five minutes after the app closed and until you say the view looks normal. Today's
boxes step counts for the second sitting only if nothing changes on the headset until then: no restart or shutdown
of the headset or of SteamVR, and no update; please keep it on the charger, and leave the chair and the monitor
where they are, if you can. If the headset restarts or updates, the second sitting starts with the boxes step
again."

**Sitting 2:** "This is the second of two sittings. It has four camera steps; plan on about 50 to 65 minutes with
the headset on (an estimate), and a break is possible after the second step. During a step you have two ways to
reach me: the window's Stop button, and taking the headset off. Take the headset off during a step only if you
cannot press Stop, or if something the run showed is still in view after the run, and at the first camera boxes and
the 60-second run when the window tells you to. I see it about five seconds later, when the headset goes to
standby, and stop the step. Do not use the window's button 'Taking the headset off'. Keep the headset on until the
window has closed. After you click Start, point the controller at the window only to answer its questions or to
press Stop; in between, point it down and away from the window with your fingers off its buttons, until the result
page. 'That is all. The run ends by itself' is not the end: Stop is still there until the result page. Do not press
the thumbsticks during a run or its watch (it switches the camera). Nothing from me is ever audio. Please do not
open the Arcturus app today: an update is waiting, and opening the app would install it, after which the camera
steps wait for the two camera checks again. If you want to open it all the same, please tell me first: opening or
closing it during a run or the half minute after it ends the sitting; between steps, I record what changed, the
coordinator answers, and the next step waits at least five minutes after the app closed and until you say the view
looks normal."

If sitting 2 starts with L-D3 again (item 5), its Dialog 0 reads "It has the boxes step again, because something
changed on the headset since the first sitting, and then four camera steps; plan on about 60 to 80 minutes with
the headset on (an estimate), and a break is possible after the third step." in place of its second sentence.

## 4. Sitting 1

- **Step 1 (L-D3)** as written, the briefing and "The window's place for L-D2" included: the wearer sits on the
  chair they will use for the canary, 0.50 m from that monitor and facing it; the monitor may be off.
  The card's window-place question after Close is asked and written down as on the card.
- **Where the window sits against the monitor's frame** (new; the owner's answer "Compare on both days
  (Recommended)"). In sitting 1, L-D3's briefing in Dialog A adds, after the card's window-place sentences: "While
  you look, with your head pointed at the middle of the monitor, also note where the window's text and its Stop
  button are relative to the monitor's frame: wholly left of it, wholly right of it, wholly above or below it, or
  over or touching it." After Close, in the dialog with the card's window-place question and beside it, ask: "With
  your head pointed at the middle of the monitor, where are the window's text and its Stop button relative to the
  monitor's frame?" - "Wholly left of it" / "Wholly right of it" / "Wholly above or below it" / "Over or touching
  it". Write the label down with its time (`operator_observations.window_against_the_monitor_frame`, noted; it
  does not count for L-D3 and no rule of sitting 1 reads it) and send it with the step. It is compared at L-D2 in
  sitting 2 (item 6).
- **The reference reading.** After the watch of L-D3 (of the attempt whose list held), with the process reading and
  the journal reading of Part 0 step 9, write down and send me with the step's report, under the name "the
  reference of sitting 1's L-D3":
  1. the boot id;
  2. vrserver's and vrcompositor's process ids and start times (as read before the run and after the watch; they
     must be the same);
  3. the SteamOS build, the SteamVR package and Mesa;
  4. the Arcturus application's installed build;
  5. the tree's commit and that it is clean (Part 0 step 2);
  6. the manifest's verification status and SHA-256 and the three binaries' digests (Part 0 step 3);
  7. the process id and start time of XRService, of steamwebhelper and of the desktop session's compositor for
     `DISPLAY=:0` (name the process as you find it);
  8. the time of this reading (the journal is read from it at sitting 2, item 5);
  9. reported only: the SHA-256 and modification time of the SteamVR settings file, and the display mode and
     refresh rate, as far as you can read them without opening a settings page; name what you could not read.

  Take the same reading again after the Stop run's watch and send it with that step. Points 1 to 7 must then equal
  the first reading; if one differs, tell me (within a run with no planned standby a changed vrserver or
  vrcompositor is rule (b) already).
- **Then Step 6 (the Stop run)** as written, on the owner's two words: by rule 6 it comes after L-D3 on a day
  without camera steps. It does not run after a sitting ended under rule (b), and it waits while you wait for me
  under rule (e) or (f), as the card says.
- **What sitting 1's L-D3 decides for sitting 2** (Step 1's "The blank answer" and rule (c), read for the split):
  - every line of "Read by the rule (L-D3)" holds, the blank answer `yes` among them: sitting 1's L-D3 passed, and
    sitting 2 can be called (item 5);
  - a `no` to the blank: rule (b), the sitting ends, the Stop run does not run, and nothing of sitting 2 is called
    until the owner reopens it;
  - any other failed line, or rule (e): tell me and wait; sitting 2 is not called until I have answered;
  - the window-place answer No or "I cannot tell": as on the card, L-D2 is not staged on this card; tell me; the
    Stop run still runs last.
  A noted answer "Over or touching it" with the card's answer Yes: tell me with sitting 1's report; by item 6
  L-D2 could not be released on it.
  A case of rule (b) at the Stop run (a passthrough change, a crash, the owner asking to stop) ends sitting 1 and
  stops every displayed step until the owner reopens them, sitting 2 included.
- **The closing dialog of sitting 1** (new; after the last reading by the rule, before "After the sitting"): "The
  first sitting is done. Until the second sitting, please leave the headset as it is and keep it on the charger:
  no restart or shutdown of the headset or of SteamVR, no update, and the Arcturus app not opened. Leave the chair
  and the monitor where they are, if you can. If the headset restarts or updates all the same, please tell me: the
  second sitting then starts with the boxes step again." - "Understood" / "A question first"
  (answer from this amendment, or ask me).
- **After the sitting**, as the card's section of that name, for sitting 1's attempts, with the folder's listing
  (`ls -A artifacts/camera-hud/acceptance`) and the reference reading. Its extraction line for sitting 1 (the Stop
  run's two files are not in it, as on the card; add a later attempt's `-2` files):

  ```bash
  .venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/l-d3.json artifacts/camera-hud/acceptance/scope-L-D3.json
  ```

  Expect "all 2 files given were read = true" and the SV7 line true with commit `779f0e7` and the manifest digest of
  Part 0.

## 5. Before sitting 2: is sitting 1's L-D3 still good

Sitting 2 is called only after my message "Sitting 2 of the acceptance sitting may be called", which I send once
I have read sitting 1's reports. Then, in sitting 2's Part 0 and again just before the first first word, read
points 1 to 7 and 9 of the reference reading again and compare each with the reference of sitting 1's L-D3, and
for point 8 read the journal, read only, from the reference's time to now for the lines of Part 0 step 9 (1) and
(3). A difference found at the second reading, just before the first first word, is treated exactly as one found
in Part 0. (A standby between the sittings is not a change. The camera service's process, version id, socket and
lease are condition 3's and 4's, as on the card, and are read as written; they are not part of this comparison.)

- **First case: points 1 to 7 the same, and the journal shows none of point 8's lines:** sitting 2 starts with
  L-D2. Rule 1 and the dependency "L-D4 needs L-D3" (rule (c)) read on sitting 1's L-D3.
- **Second case: only the boot id, vrserver's or vrcompositor's process, or a process of point 7 differs, or the
  journal shows an exit, crash or restart line of steamwebhelper, XRService or the session (a restart of the
  headset or of the SteamVR or desktop session), with everything in points 3 to 6 the same and the manifest
  `verified`:** sitting 1's L-D3 no longer counts
  for sitting 2. Tell me in the Part 0 report; you need not wait for my answer. If the boot is new, run `--validate` in it
  (Part 0 step 4) and read conditions 3 and 4 again (a new boot brings new process ids), and sitting 2 starts with
  L-D3 again: put up the card's dialog "Do you approve a repeat of L-D3 under a new record?" - "Yes, I approve a
  repeat of L-D3" / "No repeat today" (on "No repeat today" no camera step runs that day; tell me), then Dialogs A
  and B. It takes the next names not yet used, after sitting 1 normally `-2`: `scope-L-D3-2.json`, `l-d3-2.json`,
  `l-d3-2.go`, `--approval acceptance-sitting-L-D3-2`, in the staging block, the window block, the release and the
  extraction line. Step 1 then holds as written for that run, the window-place question included; rule 1 and the
  dependencies read on it, and item 6's added question is not asked.
- **Third case: anything in points 3 to 6 differs** (SteamOS, SteamVR, Mesa, the Arcturus build, the commit, a
  dirty tree, a manifest that does not verify, a binary's digest): stage nothing, tell me and wait. Condition 4
  and the work order's checks after a platform change come first, and criterion SV7 decides what is repeated; a
  change of our build or a manifest that does not verify stops the sitting.
- **Tell me and wait, whichever case the rest gives:** a journal line "Color passthrough cameras disconnected" or
  "Game process added" since the reference's time (the second is the Arcturus application opened: condition 4 and
  "If the owner opens the Arcturus application"); an exit, crash or restart line of the camera service (condition
  4); a difference in point 9 (the SteamVR settings file, the display mode or the refresh rate), or a point you
  could read at sitting 1 and cannot read now.

## 6. Sitting 2

- **The steps:** Step 2 (L-D2) with its dialog before the first word, Step 3 (B4) with the solver, the extraction
  and the hand-over, the break as the card has it (Dialog A before L-D4 offers "Break first"), Step 4 (L-D4), Step
  5 (L-D5). Step 2's opening words "after L-D3 and its questions" read "after Part 0 and Dialog 0", unless
  sitting 2 starts with L-D3 again. In Step 2's question 3 ("What to do") the last sentence reads, in sitting 2,
  "Stay seated, and keep facing the monitor as you did when you checked the window at the boxes in the first
  sitting."; if sitting 2 starts with L-D3 again, the card's words stand.
- **File names:** as in "The sitting's file names". Sitting 2's first attempts take the names without a number
  (`scope-L-D2.json`, `l-d2.json`, …), which sitting 1 did not use; nothing of sitting 1 is overwritten or removed.
- **The window against the monitor's frame, asked again at L-D2** (new; the owner's answer "Compare on both days
  (Recommended)"; only when sitting 2 does not start with L-D3 again). L-D2's Dialog B, put up while the window
  holds Start off, carries one more question, header "Window place", in the words of sitting 1 and with no mention
  of the earlier answer: "With your head pointed at the middle of the monitor, where are the window's text and its
  Stop button relative to the monitor's frame?" - "Wholly left of it" / "Wholly right of it" / "Wholly above or
  below it" / "Over or touching it". Write the label down with its time. The release is typed only if all three
  hold (beside Step 2's answers): the label is the one clicked in sitting 1; sitting 1's answer to the card's
  window-place question was Yes; and the label is not "Over or touching it". Otherwise release nothing, press
  Ctrl-C once (the record is unspent), tell me both labels and wait for my answer; do not tell the wearer which
  label was expected. With this question L-D2's Dialog B has four questions.
- **The Stop run does not run in sitting 2** (item 7). Every sentence of the card that has the Stop run follow a
  step of sitting 2 does not apply ("the Stop run follows it" under "Read by the rule (L-D5)", "the Stop run
  still runs last" and the like): after L-D5's reading nothing more is staged.
- **A sitting 2 that ends early.** If the provider is absent, condition 8's or Step 2's set-up answers are not the
  first choices, or a step fails: as the card says for the camera steps (they wait; a later sitting for them is
  reopened only by the owner). Where the card then says "only L-D3 and then the Stop run run", nothing runs
  instead: both ran in sitting 1.
- **After the sitting**, as the card's section, for sitting 2's attempts. Its extraction line is the card's line as
  written, with sitting 1's `l-d3.json` and `scope-L-D3.json` in it (add later attempts, a repeated L-D3's `-2`
  files included; leave out the files of steps that did not run): the SV7 line then reads across both sittings.

## 7. The Stop run runs once

Decision 10 added one short run ended by Stop, and rule 6 puts it "after L-D5, or after L-D3 on a day without
camera steps". Sitting 1 is such a day, and the option the owner chose described sitting 2 as "the four camera
steps"; under "Stop in view" the owner did not choose the option that would have moved it to the start of
sitting 2. So it runs once, in sitting 1, and not again after L-D5. This is my reading, not a question the owner
answered. If it does not run in sitting 1, or does not end by the window's Stop there, tell me: where it goes is
put to the owner. A Stop run that did not run, or ended on its schedule, does not by itself hold up sitting 2. A
case of rule (b) at it stops sitting 2 until the owner reopens it, and a case of rule (e) until I have answered.

## 8. Records

I record each sitting as its own evidence entry, sitting 1 after its closing report and sitting 2 after its own.
You assign no evidence id.

## 9. Rehearsal of what this amendment changes (cloud, not the Frame)

2026-12-11/12, in the rehearsal checkout of 2026-12-08 (main 6268a6f, whose code is that of `779f0e7`; fake OpenVR
runtime, offscreen window pressed by a script). Not a measurement on the Frame.

- **Sitting 1's closing extraction line** (item 4), on the rehearsal's `l-d3.json` and `scope-L-D3.json`: "all 2
  files given were read = true", SV7 line true.
- **An L-D3 under later-attempt names** (item 5), with the card's four L-D3 blocks and only the names changed (the
  rehearsal folder had used `-2` and `-3`, so `-4`: `scope-L-D3-4.json`, `l-d3-4.json`, `l-d3-4.go`, `--approval
  acceptance-sitting-L-D3-4`): staging `verified`, `written`, step `L-D3`, `max_seconds` 120, the approval as
  typed, exit 0; the release exit 0; the window ran to its result page "The run ended on its bound. The display
  was taken down."; the extraction read `completed`/`schedule`, 3 stops reached, expired and within bound, the
  four answers `yes`, the watch `held`/`unchanged`, `cleanup.ok` true, `scope_record.approval`
  `acceptance-sitting-L-D3-4`. In this run 402 of 405 updates were presented (`complete` false, exit code 1; the
  list's line is at least 375): the cloud machine's timing, on the fake runtime.
- **The manifest and a changed platform.** The cloud container had been replaced since 2026-12-08 and reported a
  different kernel release. The rehearsal's manifest then read `differs` (the one difference
  `platform.kernel_release`), the staging block stopped at its `--verify` and the window refused before anything
  was launched (`run_not_started`). A new rehearsal manifest was written for the runs above. With reports under
  the two manifests in one extraction line, the SV7 line read false ("distinct manifest digests = 2"). On the
  Frame this is item 5's third case: tell me and wait.
- Not rehearsed: every dialog; the reference reading and its comparison (no SteamVR, journal or Steam in the
  cloud); step 6's listing in sitting 2.

## 10. Points for you to object to before sitting 1

1. The question on the monitor's frame is answered after Close in sitting 1, from what the wearer saw during
   L-D3, and in sitting 2 while the window is open on its hold. If the window is not in the wearer's view after
   L-D3's third blank in the way the briefing supposes, say so.
2. The comparison of item 5 needs the same boot and the same SteamVR session across days. If you know the headset
   will not keep them (a planned shutdown, a scheduled update), tell me before sitting 1: the owner may then
   prefer one sitting.
3. Point 7's compositor and point 9's settings file, display mode and refresh rate: tell me before sitting 1 which
   of them you can read, and how, without opening a settings page.
