# Sitting 2's card: what changed from the issued card, and why

For the coordinator and the reviewer; the Frame manager may read it beside the card. It approves nothing. The card
`acceptance-sitting-2-card.md` was built from a copy of the issued card `acceptance-sitting-card.md` (SHA-256
`3d1c5218feb2a270c594b7f41a9bae194ea5ce80a096622cae4607d1dd15067c`) by deliberate edits: every sentence that did not
need to change is word for word the issued one. `card.diff` in this folder is the unified diff of the two. The issued
card and its amendment 1 (`2198cb32…f091`) are unchanged.

"Decision N" below is the coordinator's decision N for this card (1 to 15 of the first list, 16 to 26 from the Frame
manager's eleven points of 2026-12-12 after sitting 1, 27 and 28 from its read-only answers for E116). "Owner" names
the owner's clicked answer a change follows from.

## The command blocks

The card had 47 bash blocks on 2026-12-12; all 47 ran in the cloud rehearsal of that day (`rehearsal.md`). The
corrections of 2026-12-13 (at the end of this file) added three, run on 2026-12-13: 50 in all (`blocks-ran.json`,
at the corrected card's lines). The list below is of the 47.

- **31 are identical** to blocks of the issued card, which also ran on 2026-12-08: Part 0 steps 2 to 8, the first
  process reading, the passthrough lines, the input listing, and every block of L-D2, B4, the hand-over, L-D4 and
  L-D5.
- **5 are the issued card's blocks with names changed:** L-D3's staging, window, release and extraction with the
  `-2` names and `--approval acceptance-sitting-L-D3-2` (decision 1), and the closing extraction line with
  `l-d3-2.json` and `scope-L-D3-2.json` added (decision 15).
- **3 are the camera checks':** the tree and helper check (the preparation card's line with the test for a clean
  tree that its amendment 1 item 9 asked for); the probe's block, copied byte for byte from "Phase B" of
  `docs/guides/camera-probe.md` at `779f0e7` (the preparation card named that block and did not print it); and the
  10-second check's block of the preparation card with the report name `sitting-2-check-01.json` in place of
  `prep-check-01.json` (decisions 1 and 3).
- **8 are new readings:** XRService by its command line, the main steamwebhelper, the session (decisions 6 and 17);
  the fixed search for the tracking service's exits (decision 18); the connected Bluetooth devices (decision 7); the
  five busiest processes and the fan controller's warnings (decisions 5 and 21); the click lines with the bridge's
  markers (decisions 8 and 19).
- **10 blocks of the issued card are gone:** L-D3's four under the first names (replaced as above), the Stop run's
  five (staging, window, release, its `pgrep` line, extraction) and the issued closing line (replaced).

## Section by section, in the card's order

| Section of the card | What changed | From |
| --- | --- | --- |
| Title | "Sitting 2 of the acceptance sitting (the two camera checks, L-D3 again, L-D2, B4, L-D4, L-D5)" | decision 1 |
| Opening paragraph | What the card replaces, for sitting 2 only; what ran in sitting 1 (E116); the tracking service's two exits, rule (b) and the owner's reopening; the one placeholder `<E116_REF>`; the issuing sentence "This card is issued for sitting 2 of the acceptance sitting", naming the SHA-256 | decision 13; owner 2026-12-12 |
| "You fill these at the sitting" | The Stop run's `<STEP>` sentence removed; the fan controller's warnings added to `<N>`; the last sentence names the one placeholder of the coordinator's | decisions 1, 5, 13 |
| "The owner's answers this card carries" | Two bullets added: the four answers of 2026-12-11 and the two of 2026-12-12, each label word for word with its option's text and its time (UTC) | decision 13; owner |
| The paragraph on the window's place | It no longer says the question "was not put"; one sentence says the comparison across two days has nothing left to compare | decisions 9, 26 |
| "The card is complete in itself" | Three files go with this card (the script, the expected output, the answers); the notice pages are those sent with the issued card (no page's words change); the rehearsal of 2026-12-12 named | deliverables; decision 1 |
| Standing rules: "Every gate stays closed" | Stopped by rule (b) on 2026-12-12, reopened that day for this one sitting | owner 2026-12-12 |
| Standing rules: the passthrough rule | At a camera check the span is from the typed `yes` to the end of its watch | decisions 1, 3 (Part B's standing rule) |
| "Before the sitting can start", first paragraph | Nothing runs if a condition does not hold (on the issued card L-D3 and the Stop run still could) | amendment 1 item 6; a judgement call (below) |
| Condition 1 | The new issuing sentence; it stands for amendment 1's "Sitting 2 … may be called" | decision 13; amendment 1 item 5 |
| Condition 2 | One sentence: rule 1 reads on this sitting's L-D3 | owner 2026-12-11 ("Count it if nothing changed") |
| Condition 3 | The provider check now also covers the two camera checks; the checks of E115 stay as history, and the two checks run again at the start of this sitting; without the provider nothing runs | decisions 1, 3; owner 2026-12-12 |
| Condition 4 | Sitting 1's values added; the waiting build (27330160) and "a waiting build that is not installed is not a change"; after a change: stage nothing, tell me and wait, with the reason; `--validate` in a new boot; the tracking service and the session at Part 0 (wait before Dialog 0 for an exit or restart in the same boot); six processes instead of two compared before every first word | decisions 4, 6 |
| Condition 8 | "L-D3 and then the Stop run still may" removed | decision 1 |
| "What the wearer needs ready": seated; the bottle | The two camera checks added to the seat's bullet; the bottle within reach from the start of block 1, for the 10-second check | decisions 1, 24 |
| "How the wearer reaches you" | **The standby test** written out once (XRService's `onEnterStandby`; vrserver's line only as `0 - entering standby`; another number is a controller; back on is `onLeaveStandby`); the look-only wait also watches the fixed search's lines, with the Ctrl-C at a tracking-service exit; a sentence on the camera checks, which have no window | decisions 16, 28 (a) |
| "Heat and power" | The fan controller's warnings of the last two minutes; the fixed sentence at 95 °C or more or after a warning; nothing blocked on heat; after "Wait" at such a dialog, the next Dialog A under 93 °C or after five minutes; the readings of 2026-12-12 | decisions 5, 21 |
| The planning paragraph | About 50 to 60 minutes with the headset on in three blocks, after at least 20 minutes of set-up, with sitting 1's pace as its basis (about 14 minutes from the click "The headset is on" to the Stop run's Close); Part 0's parts "need not be worn" instead of "with the headset off"; the rehearsal's five windows "about 12 minutes", as on 2026-12-12 | decisions 14, 25, 27 |
| "The three blocks" (new paragraph) | Block 1: the two camera checks, L-D3, L-D2. Block 2: B4. The break. Block 3: L-D4, L-D5 | decision 1; owner 2026-12-12 ("One sitting, long pauses") |
| "The break" | "Pause first" before L-D2, B4 and L-D5; a break or a pause is not timed by "Asking again"; the Stop run clause removed | decision 2; a judgement call (below) |
| Part 0, first paragraph | The order of Part 0 | decision 1 |
| Part 0 step 1 | The expected values as at the end of sitting 1 (XRService 809526, the lease's generation 3, the session's processes); the counts with what the restarts may have raised | decision 4; a judgement call (below) |
| Part 0 step 4 | Not run again while the boot is still `ca8b1f76`; "before the first camera check" instead of "before the owner puts the headset on"; this rehearsal's time (111 s) beside the earlier ones | decisions 4, 27 |
| Part 0 step 5 | Lengths with inches in the bullet "Place and distance"; the chair's place of 2026-12-12; "the headset need not be worn"; **the set-up's dialog** written out, in two questions with their parts | decisions 22, 23, 27; the coordinator's answer of 2026-12-08 to point 3 |
| Part 0 step 6 | The folder holds sitting 1's six files and nothing else | amendment 1 item 2 |
| Part 0 step 7 | The script is already in place since 2026-12-08 | fact |
| Part 0 step 8 | `camera_hud --window` has opened on the Frame (sitting 1); compare with the reading of 2026-12-12 | fact (E116) |
| Part 0 step 9 | Three new blocks for XRService, the main steamwebhelper and the session, with their guards; the fixed search with what each line was on 2026-12-12 and its Part 0 run; the camera checks named in (2) and (3) | decisions 6, 17, 18 |
| Part 0 step 10 | Asked again for this sitting; what sitting 1 read and the coordinator's answer to it; the notice; the connected reading with its block; what follows a connected device | decision 7; the coordinator's messages of 2026-12-12 (16:23, 16:31 UTC) |
| Part 0 step 11 (new) | The load and heat reading; the request to close the browser; nothing closed or restarted by the Frame manager; the busy steamwebhelper child reported only | decisions 5, 20 |
| "The Part 0 report, then the headset on" (new) | What the report holds; the dialog "The headset is on" / "Not yet" with the check by the standby test; nothing inferred from standby lines in Part 0 | decision 27 |
| "The sitting's file names" | L-D3's row with the `-2` names; the Stop run's row removed; the camera checks' names; what a later attempt of L-D3 is called, and that "the `-2` names" of a later attempt reads `-3` at L-D3 | decisions 1, 3; amendment 1 items 5, 6 |
| "How every step goes", first paragraph | Five steps; the camera checks go by their own section | decision 1 |
| "Words and answers by dialog": Size | Every split planned on the card; lengths with inches | decisions 22, 23 |
| "Asking again" | A break or a pause is not timed this way | a judgement call (below) |
| "No dialog while a window can be running" | The camera checks' span; the Frame manager is asked to say before Part 0 whether it accepts Dialog B for this card too | decision 12 |
| Dialog 0 | New text for sitting 2, in two questions of two parts each: the plan, the set-up, the estimate, the three blocks, pauses and cooling; then the ways to reach the Frame manager, the black view, the controller. The sentences on Stop, the headset, the controller, the thumbsticks, audio and the Arcturus application are the issued ones | decisions 1, 2, 14, 21, 23, 25, 27, 28 (b); amendment 1 item 3 |
| Dialog A | The fan controller's count and the fan-limit sentence; the parts; "Pause first"; what follows "Wait" after the fan-limit sentence; the Stop run's line removed | decisions 2, 5, 21, 23 |
| Dialog B | The standby test named; the connected Bluetooth devices read before the release | decisions 7, 16 |
| Dialog C; "If the answer does not match the report" | The Stop run's clauses removed | decision 1 |
| "A repeat after a spent record" | For L-D3 at the start of this sitting the card is the coordinator's answer | amendment 1 item 5 |
| "The order of a step", item 2 | The Stop run's window title removed; the window is looked for as on 2026-12-12 (xwininfo, xprop) | decision 1; the coordinator's answer of 2026-12-08 to point 6 |
| Items 10 and 11 | The connected Bluetooth devices once more; the click lines | decisions 7, 8 |
| "The click lines" (new paragraph and block) | What the lines are, the markers, what is sent, which clicks are expected in a run, that not every click writes a line | decisions 8, 19; the Frame manager's answers of 2026-12-12 |
| Rule (b) | The Stop run sentence removed; "No, it changed" after a camera check; the four further processes and XRService not found twice | decisions 1, 3, 6, 17 |
| Rule (c) | The Stop run sentences removed; every step needs both camera checks | decisions 1, 3 |
| Rule (d) | The busiest processes and the click lines are only reported | decisions 5, 8 |
| Rule (e) | A Bluetooth device connected before a release, other than the three paired ones | decision 7; a judgement call (below) |
| Rule (f) | L-D3's next names | decision 1 |
| "The two camera checks" (new section) | Part B of the preparation sitting's card with its amendments 1 to 3, written out: the rule, both checks with their dialogs (the power rule before each first word included), notices, blocks, watches, expected ends and what to send | decisions 1, 3, 5, 7, 8, 16, 19, 28 (a); owner 2026-12-12 |
| Step 1, L-D3 | "Again, and the owner's word for it" with the repeat dialog; the `-2` names in the four blocks; the window-place paragraph's sentence on amendment 1's question; "(not at the Stop run)" removed | decisions 1, 9, 26; amendment 1 item 5 |
| Step 2, L-D2 | The dialog before the first word goes up as two dialogs, question 3 in four parts; lengths with inches in question 2 | decisions 22, 23 |
| Step 3, B4 | "or the Stop run follows" became "or the sitting ends there"; the two rehearsal remarks on the refused solve name 2026-12-12 (that day without the up target, as on 2026-12-06) | decision 1; the rehearsal |
| Step 4, L-D4 | The rehearsal remark adds 2026-12-12's hide time (0.761 ms, the tile not already down) | the rehearsal |
| Step 5, L-D5 | "(the Stop run follows it …)" became "(nothing follows it in the sitting …)"; the rehearsal remark adds 2026-12-12 (the tile already down, the hide's time null) | decision 1; the rehearsal |
| Step 6, the Stop run | Removed whole (136 lines); in its place the short section "The run ended by Stop: not in this sitting" | decision 1; amendment 1 item 7 |
| "A refusal, a retry, a spent record" | "(at the Stop run this is the planned end)" removed | decision 1 |
| "A crash or a restart at any point" | How it is seen (the process reading, the fixed search); that it holds between steps and in a pause; **during a run** the Ctrl-C; that rule (b) governs over rule (e) when the tracking service has ended as well; the kills of 2026-12-12 | decisions 6, 17, 18, 28 (a); the coordinator's message of 2026-12-12 (17:10 UTC) |
| "A removal during a step" | The standby test; the time of every standby with its distance from the release and the cue; the Stop run's clauses removed | decision 16; the coordinator's answer of 2026-12-08 to point 7 |
| "A passthrough change, or a Stop" | The Stop run's clauses removed | decision 1 |
| "What is never done on this card" | Nothing closed or restarted to lower the load | decision 20 |
| "After the sitting" | The closing line over both sittings; the Stop run's and the camera checks' files not in it; the folder's listing; one evidence entry for sitting 2 | decision 15 |
| "Where the filled values come from" | The rows for the state, the camera checks, the new names, the estimate and the Frame manager's points; the Stop run's title removed from "Filled by you" | all of the above |

Not changed: "Pinned revision", conditions 5, 6 and 7, the "Other boxes" and G2 bullets, Dialogs D and E, the Stop
question, items 1 and 3 to 9 of "The order of a step", rule (a), every block and reading list of L-D2, B4, the
hand-over, L-D4 and L-D5, and "If the owner opens the Arcturus application".

**Rehearsal values.** The head keeps the issued card's rule that where a later rehearsal's value differs from an
earlier one the card gives the later. The values of 2026-12-12 that differed from the dated ones were therefore
added with their date at Part 0 step 4, Step 3 (twice), Step 4 and Step 5, and the planning paragraph's "about 11
minutes" became "about 12" (the five windows took 714.5 s). The values that depend on the fake frames differ from one
rehearsal to the next and are no Frame expectation.

## Decisions 27 and 28: precautions from row L31

Both follow from the tracking service's exits of 2026-12-12. They stood pending the cloud study of row L31; that study
is done (`studies/row-l31-tracking-exit/study.md`), and the coordinator's decisions of 2026-12-13 on it changed them
("Corrections of 2026-12-13" below). What follows is the form of 2026-12-12.

- **Decision 28 (a):** "How the wearer reaches you" and "A crash or a restart at any point" tell the Frame manager
  to press Ctrl-C once, at once, if a line of the fixed search appears between a release and the run's end, and then
  to follow rule (b); the camera checks' section says the same for a check. Checked against the card's rule that a
  helper, watcher or bridge death is rule (e): there is no contradiction. A tracking-service exit is in rule (b)'s
  own list ("the tracking service (XRService) … dying or restarting"); rule (e) says of a helper's death "unless (b)
  also holds"; and "The rule between steps" opens with "Where (b) holds it governs, whatever else also applies". The
  section now says so in one sentence.
- **Decision 28 (b):** Dialog 0, question 2, carries the sentence "If the whole view goes black during a step, as on
  12 December, press Stop if you can still point at it; if you cannot, take the headset off. I end the step as soon
  as I see it."
- **Decision 27** is not a precaution but a correction of fact: Part 0 never needed the headset off.

## Carried in from amendment 1 of the issued card

**Word for word** (the last bullet's sentences are also the issued card's; the others the issued card did not
have):

- The owner's four answers of 2026-12-11 with their option texts (its "Why"): "Two shorter sittings (Recommended)",
  "Count it if nothing changed (Recommended)", "Yes, in sitting 2" and "Compare on both days (Recommended)". They are
  in "The owner's answers this card carries".
- The repeat dialog for L-D3 (item 5): "Do you approve a repeat of L-D3 under a new record?" - "Yes, I approve a
  repeat of L-D3" / "No repeat today". It is in Step 1.
- The marks "(1 of 2)" and "(2 of 2)" for a split text (item 3).
- The set-up dialog's labels "Done, as written" / "Not yet", asked again every five minutes, at most four times
  (item 2, from the coordinator's answer of 2026-12-08). They are in Part 0 step 5.
- "So it runs once, in sitting 1, and not again after L-D5." and "This is my reading, …, not a question the owner
  answered" (item 7), in "The run ended by Stop: not in this sitting", with the work order's words "after L-D5, or
  after L-D3 on a day without camera steps".
- The message's name "Sitting 2 of the acceptance sitting may be called" (item 5) and the answer "Over or touching
  it" (item 6) are quoted only to say what replaces the one and that the other decides nothing.
- Of its Dialog 0 for sitting 2 (item 3), the eleven sentences that are also the issued card's: "During a step you
  have two ways to reach me: …", "Take the headset off during a step only if … when the window tells you to.", "I
  see it about five seconds later, …", "Do not use the window's button 'Taking the headset off'.", "Keep the headset
  on until the window has closed.", "After you click Start, point the controller … until the result page.", "'That
  is all. The run ends by itself' is not the end: …", "Do not press the thumbsticks during a run or its watch (it
  switches the camera).", "Nothing from me is ever audio.", and the two sentences on the Arcturus app ("Please do
  not open the Arcturus app today: …", "If you want to open it all the same, …").

**In substance, in this card's own words** (only what bears on sitting 2): the folder holding sitting 1's files, and
nothing removed (items 2 and 6); `--validate` again only in a new boot (item 2); the set-up in full and the chair's
place (item 2); step 10 again (item 2); "Step 1 then holds as written for that run, the window-place question
included … and item 6's added question is not asked" (item 5, second case); nothing runs where the issued card said
"only L-D3 and then the Stop run run" (item 6); the closing line with sitting 1's two files (item 6); one evidence
entry for each sitting (item 8).

**Not carried:** sitting 1's Part 0, Dialog 0 and closing dialog; Dialog 0's first two sentences for sitting 2 and
its estimates (50 to 65, or 60 to 80 minutes), replaced by decisions 14 and 25; the reference reading and its three
cases (decision 10); the question on the monitor's frame and its comparison (decisions 9 and 26); the comparison of
the SteamVR settings file (decision 10).

## Carried in from the coordinator's messages and decisions

**Fixed sentences, word for word:**

- "This card is issued for sitting 2 of the acceptance sitting" (decision 13): the head and condition 1.
- "Before we start, please close the browser and any video or game on the headset, and leave the headset on its
  charger. On 12 December its tracking service stopped twice while the headset was over its fan limit and a browser
  was open." - "Done" / "Not now" (decision 5): Part 0 step 11.
- "The headset is at its fan limit; waiting or a pause is recommended." (decision 5): "Heat and power", Dialog A,
  the camera checks' first-word dialogs.
- "A pause of ten minutes or more with the headset off and on its charger lets it cool: on 12 December it read
  87 °C just after such a pause and 92 to 96 °C during the runs." (decision 21): Dialog 0.
- "If the whole view goes black during a step, as on 12 December, press Stop if you can still point at it; if you
  cannot, take the headset off. I end the step as soon as I see it." (decision 28 (b)): Dialog 0.
- "A Pro Controller and two Bluetooth keyboards are paired with the headset but not connected. Please keep them
  switched off and out of reach during the sitting." - "Understood" / "A question first" (the coordinator's message
  of 2026-12-12, 16:31 UTC): Part 0 step 10.
- The label "Pause first" (decision 2); "0.50 m (19¾ inches)" and "0.44 m (17½ inches)" (decision 22); the labels
  "The headset is on" / "Not yet" (decision 27, the Frame manager's of 2026-12-12); the guard
  `p="$(pgrep -f '^XRService ' | head -1)"; …` (decision 17).

**In substance:**

- **2026-12-08, the answers to the Frame manager's eight points:** Dialog B accepted on its terms (1); the order
  before the first run and step 5's dialog (3); every device reported, virtual ones included (4); long texts in two
  parts beside two labels (5); the window found by xwininfo and xprop (6); the planned standby left as written, with
  every standby's time and distance written down (7); the scheduled check by the standing rule (8).
- **2026-12-12, before and during sitting 1** (16:23 and 16:31 UTC): XRService, the main steamwebhelper,
  gamescope-wl and Xwayland compared by process id and start time, the other steamwebhelper children reported only;
  the connected devices read before each release and after each run; bindings and hand tracking accepted as not
  determined; the gaze keys reported, no action.
- **2026-12-12, after sitting 1** (17:10 and 17:16 UTC): a tracking-service exit at any point of the sitting is rule
  (b); the decisions on the eleven points (16 to 26 above).

**Written for this card** (no source text; each follows from a decision): Dialog 0's sentences "This is the second
sitting.", "It starts with two short camera checks, then the boxes step again, because the headset's tracking
service restarted after the first sitting, and then four camera steps.", "First comes the set-up at your monitor: at
least 20 minutes, because the presenter must lie untouched for 15 of them; you need not wear the headset for it.",
"Then plan on about 50 to 60 minutes with the headset on (an estimate from the first sitting's pace), in three
blocks: …", "A pause is possible before any step, with the headset off for as long as you like: …", "I show you the
reading before every step, and you choose whether to wait." and "The two camera checks have no window: there, taking
the headset off is the way to stop."; the set-up dialog's two question texts; the dialog "Please have the headset on
now, …"; the dialog "A paired device, <its name>, is connected to the headset. Please switch it off." (on 2026-12-13 "A
Bluetooth device, <its name>, …") with "Done: it
is off" / "End the sitting here"; and "(about 20 inches)" in the 10-second check's briefing.

## Judgement calls (for the coordinator to confirm or change)

1. **Nothing runs without the camera conditions.** On the issued card L-D3 and the Stop run could run alone. Here,
   by amendment 1 item 6, nothing does: L-D3 alone would repeat sitting 1.
2. **"Skip the camera parts today" is not offered** in the camera checks' first-word dialogs. On the preparation
   card it left Part A to run; on this card it would mean the same as "End the sitting here".
3. **(Superseded on 2026-12-13 by the coordinator's decision on D2-3.)** **A device connected before a release:** release nothing, Ctrl-C once, then a new dialog "A paired device, <its
   name>, is connected to the headset. Please switch it off." with "Done: it is off" / "End the sitting here"; no wait
   for the coordinator if it was one of the three known devices; any other device waits (rule (e)). The
   coordinator's message said only "do not release; tell the owner and me".
4. **(Superseded on 2026-12-13, D2-7.)** **The counts at Part 0.** The last reading the reports give is "IPE 5, colour 2/2, ownership 2, the rest 0", in
   the Frame manager's report of about 11:56 EST on 2026-12-12; the report does not say whether it was taken before
   or after the second restart's own lines (11:55:22 to 11:55:28). The card says a rise of colour or ownership by
   those restarts is not a difference and takes the Part 0 reading as the baseline. If the Frame manager's check of
   18:48 that day gives the counts, they can replace this sentence.
5. **"(about 20 inches)"** added after "about half a metre" in the 10-second check's briefing, in the spirit of
   decision 22.
6. **A break or a pause is not timed** by the five-minute rule of "Asking again": the option the owner chose read
   "for as long as you like".
7. **(Withdrawn on 2026-12-13, D2-1: no pause before L-D2.)** **After a pause before L-D2** the dialog before the owner's first word (the monitor, the distance, what to do) is
   put up again.
8. **(Headers shortened on 2026-12-13, D2-13.)** **Headers for the planned parts:** "The sitting" and "During a step" (Dialog 0), "Page and device" and "Place,
   keys, dry run" (the set-up), "What to do" and "What counts" (Step 2's question 3). Labels and words are unchanged.
9. **The click lines' gaze figures are not sent:** times, accepted or rejected, and a rejection's reason in words.
10. **The probe's expected end is strict:** by decision 3 a different controls digest, LED value, calibration or
    sequence step is "Every other end", where the preparation card said "not by itself a stop".
11. **Step numbers are kept** (Step 1 is L-D3 … Step 5 is L-D5) so that every reference of the issued card stays
    word for word; the two camera checks are a section of their own before Step 1.
12. **The dialog "The headset is on"** has the labels the Frame manager used on 2026-12-12; its text is written
    here, since no report quotes the text used that day.
13. **The set-up dialog's times** are written down, and answers sooner than 15 minutes after the text was shown are
    sent, not judged (E115's early clicks).
14. **(Withdrawn on 2026-12-13, D2-6: a new boot waits too.)** **A new boot at Part 0** goes on as on the issued card (validation again, condition 3 read again); only an exit
    or restart in the same boot waits for the coordinator before Dialog 0.
15. **"The `-2` names" at L-D3.** The issued card's sentences on a later attempt say "the `-2` names" (Dialog B,
    Dialog E, "The order of a step", "A removal during a step", "A retry with the record unspent"). They are kept
    word for word, and "The sitting's file names" says once that at L-D3, whose names already carry `-2`, they
    read `-3`.
16. **The power rule before each camera check** is written into the first-word paragraph (the preparation
    sitting's amendment 1 item 5 had "every camera run only on the charger with the battery at 50 % or more").

## Corrections of 2026-12-13 (the independent review and row L31's study)

Made by the coordinator's message of 2026-12-13: every confirmed finding of the review (D2-1 to D2-17, N1 to N11) in
the reviewer's corrected form, with the coordinator's decisions where the reviewer left the call, and row L31's study
(`studies/row-l31-tracking-exit/study.md`, SHA-256 `29a6afb0…1bea`, added to this branch unchanged; its Q2 and Q3)
folded into the tracking-exit rule (decision 28). The build adds one edit module to those of 2026-12-12. The
placeholder `<E116_REF>` stays.

| Finding | Where in the card | What was done | From |
| --- | --- | --- | --- |
| D2-1 | "The three blocks", "The break", Dialog A ("Pause first", "Wait", the fan-limit sentence), Dialog 0 question 1, Step 1's window-place paragraph, Step 2 question 2 | The stricter form. No "Pause first" before L-D2; it is offered before L-D3 instead (L-D3's Dialog A: Go / Wait / Pause first / End). From L-D3's Close to L-D2's release the headset stays on, also while the files are read; "Wait" there is with the headset on, and at L-D2 the fan-limit sentence is followed by "(wait with the headset on)". A standby (the standby test) in that span: L-D2 is not staged, Ctrl-C if a window runs, tell me and wait; a repeat of L-D3 may follow under rule (f). "with the headset off if you need to" deleted from "Something was moved". No memory question. Dialog 0 tells the owner | coordinator's decision |
| D2-2 | Dialog B's release label; "Before you paste" at the camera checks | Before a release or a paste: the fixed search, block (3) since the first word, and XRService's and the main steamwebhelper's lines again; a line of the search, a "Color passthrough cameras disconnected" line or a changed process: release nothing (paste nothing), Ctrl-C once, rule (b) | the review |
| D2-3 | Part 0 step 10 (the connected reading), rule (e) | Release nothing, Ctrl-C once, tell me at once, the dialog "Done: it is off" / "End the sitting here" ("End" is rule (b)). My answer in advance: a known paired device, then no name listed: go on without waiting. Any other name, or a name still listed after a second showing: tell me and wait. The Part 0 sentence brought into line | coordinator's decision |
| D2-4 | standing rules (the scheduled check), "Before the sitting can start", condition 4, rule (c), the Arcturus section | "stage nothing" in place of "stage no camera step"; nothing runs without the camera conditions "by my ruling for this sitting", and the work order's "Without the provider only L-D3 runs" is named as not used; rule (c)'s camera-checks sentence attributed to the coordinator | the review |
| D2-5 | Part 0 step 9 (1), rule (b), "A crash or a restart" | Only the main steamwebhelper (the direct child of steam) is rule (b); a child's line is reported only | the review |
| D2-6 | condition 4, Part 0 step 1, the fixed search | A new boot waits for my answer before Dialog 0 too, with the new values and the fixed search since 2026-12-12 11:55:22 | the review (decision 4) |
| D2-7 | Part 0 step 1 | `record.sh` "baseline unchanged" as printed at 12:36 EST, after both restarts; only a rise of colour or ownership is not by itself a difference; any other count or a changed `record.sh` line waits | the review |
| D2-8 | "Before you paste" | A standby before the paste: the first-word dialog again once `onLeaveStandby` shows; the application: as between steps | the review |
| D2-9 | "You fill these at the sitting" | `SINCE` also "the time a block names"; `<its name>` and `<The fan-limit sentence, when it applies.>` named | the review |
| D2-10 | "The Part 0 report, then the headset on", Dialog A, the camera checks' first-word paragraph | The standby test in place of "the last headset line is on"; a failed check after "The headset is on" counts as "Not yet" | the review |
| D2-11 | "Size" | Where both labels already carry a part, the rest goes into a further question with the same labels | the review |
| D2-12 | the planning paragraph | "where amendment 1 had planned 25 to 30" | the review |
| D2-13 | Dialog 0, the set-up dialog, Step 2 | Headers of 12 characters or fewer. New: "In a step" (was "During a step"), "Page, device" (was "Page and device"), "Place, keys" (was "Place, keys, dry run"), "Canary" (was "Canary monitor"), and the new "Arcturus app", "View now", "Close" | coordinator's decision |
| D2-14 | L-D5's briefing and question | "within one metre (about 39 inches), about arm's length" in both | the review |
| D2-15 | Dialog 0 (now question 3) | "after which nothing more can run today: the checks after an update come first" | the review |
| D2-16 | "The break" | After a break or a pause, the installed build, the last lease line and "Game process added" read again | the review (optional, applied) |
| D2-17 | "An expired record" | At L-D3: `scope-L-D3-3.json` with the same `--approval acceptance-sitting-L-D3-2` | the review |
| N1 | new section "The sitting's close" | The coordinator's two questions of 2026-12-12, put up once nothing more will be staged today; "No, it changed": restart nothing, tell me | the review |
| N2 | condition 4 | A vrserver or vrcompositor change over only the planned standby of L-D4 or L-D5 is rule (e), as rule (e) says | the review |
| N3 | "How the wearer reaches you", "A removal during a step" | The standby block (new); only XRService's `onEnterStandby` is acted on; vrserver's device-0 line is written down beside it. Tried on sample lines with `2 - entering standby` and `10 - entering standby` (neither taken) | coordinator's decision |
| N4 | Part 0 step 10 | The connected block run once in Part 0: if it prints the paired names, the filter is not applied; read as on 2026-12-12 for the rest of the sitting | the review |
| N5 | L-D5, the Arcturus section, B4's monitor question, Dialog B's "Facing" | Labels "Yes" / "No" for L-D5's two questions; a dialog with text and labels for the Arcturus opening, for the monitor switched off, and for turning to read the window | the review |
| N6 | "What the wearer reads" | Between steps a typed wish to stop puts Dialog A up again; its "End the sitting here" decides | the review |
| N7 | "How the wearer reaches you", "A crash or a restart" | The run's end named (the bridge's last "Clearing application …" line; at a check, the prompt); if unsure, Ctrl-C | the review |
| N8 | Dialog 0, "The break" | "During a pause please keep the browser and videos closed."; the busiest processes read again after a pause, reported only | the review |
| N9 | Dialog 0 | The coordinator's corrected sentence: "A pause with the headset off and on its charger lets it cool: on 12 December it read 87 °C after about five minutes off, and 92 to 96 °C during the runs." | coordinator's decision |
| N10 | the set-up dialog | Not changed: the limit stays as the owner's answer of 2026-12-08 set it | coordinator's decision |
| N11 | the 10-second check's expected end | 45 to 49 frames only "with the bottle found in at least one frame" | the review |
| Row L31 | "A crash or a restart at any point" (**During a run**), Steps 4 and 5, Dialog 0 question 2, "Where the filled values come from" | Ctrl-C once in the run terminal, no other signal, never `kill -9`, restart nothing, do not wait for the step to end by itself; expect exit 130, and if the window's process has not exited 60 s after the Ctrl-C, tell me and do nothing more; the panel and the view asked by dialog (the panel question with Dialog D's question); the run not counted, reports and journal kept, XRService's pid and start time written down. At L-D4 and L-D5 a `presence_ended` end is the planned removal only after the removal cue, read by a new block (one per step); otherwise L-D4 or L-D5 failed, and rule (b) on an outage. Dialog 0: the coordinator's wearer sentence in place of decision 28 (b)'s | the study, Q2 and Q3; coordinator's decisions |

**Dialog 0** is now three questions: "The sitting" (two parts, 608 and 711 characters), "In a step" (two parts, 837
and 422) and "Arcturus app" (one text, 492): the two Arcturus sentences moved to a question of their own so that the
pause sentences fit. The wearer's sentence on the black view is the coordinator's text, as corrected in the second round below.

**Blocks.** Three new: the standby block, and the removal-cue block at L-D4 and at L-D5. The 47 earlier blocks are
unchanged in text. Re-rehearsal: `rehearsal.md` (its last section) and the expected output (its last section).

**New dialogs written for this correction** (no source text): the Facing request ("Please turn the chair, or stand,
until you can read the window's text and see its Stop button, away from screens if a direction allows both." -
"Done: I can read it and see Stop" / "End the sitting here"); the monitor request at B4 ("Please switch the canary's
monitor off with its power button." - "Done: it is off" / "End the sitting here", the reviewer's text); the Arcturus
opening (two questions, "You opened the Arcturus app. What did you do in it?" and "When it closed, did the view
through the headset change?", with labels of mine); and the panel question after a tracking-service exit ("Is the
panel from the run gone from the headset?" - "Yes, it is gone" / "No, it is still there" / "The headset is off; I
cannot tell"). The sitting's close uses the coordinator's two questions of 2026-12-12 with headers of mine.

## Second round of 2026-12-13 (the re-check of 871fbd3)

The re-check's findings 1 to 11 with its corrections and the coordinator's decisions, and the counts the Frame
manager read on 2026-12-12 at 19:41:18 EST. No block changed (50 blocks, the same texts at the same lines), so
nothing was rehearsed again. `<E116_REF>` stays.

| Item | Where | What was done | From |
| --- | --- | --- | --- |
| Counts | Part 0 step 1 | The baseline is the Frame manager's reading of 2026-12-12 19:41:18 EST in boot `ca8b1f76`: IPE_FRAME_PROCESS failures 5, colour connects 3 and disconnects 3 (the third pair at 11:55:24 and 11:55:28), ownership requests 3 (the third at 11:55:27), the other four 0, unchanged since 11:55:28 and the same at 19:18. A count that differs, or a changed `record.sh` line, is a difference: wait. D2-7's sentence on a rise of colour or ownership is gone | coordinator |
| 1 | Dialog B's release label, "A removal during a step" (before Start), Dialog A question 3 | At L-D2 "The break" governs a standby before the release: Ctrl-C, the dialog for the record, tell me and wait; no retry of L-D2 without my answer; question 3 cannot come up at L-D2 | re-check |
| 2 | "A retry with the record unspent" | A known paired device switched off is among the Ctrl-Cs that need no answer (my answer in advance) | re-check |
| 3 | Dialog 0 question 2 | "Take the headset off during a step if you cannot press Stop, if the view goes wrong (below), or if …"; "or the boxes freeze when they should move (the picture of horses at the monitor step never moves)" in place of "or the panel stops changing"; "Then tell me what you saw, by answering my next questions; the sitting ends there." Part (1 of 2) is now 951 characters | re-check; coordinator |
| 4 | "A crash or a restart at any point" | At a camera check: Dialog D's question only, then that check's questions | re-check |
| 5 | Steps 4 and 5, the removal cue | "the wearer's clicked answers (Dialog D, Dialog C, the Stop question)" in place of "the wearer's account" | re-check |
| 6 | "A removal during a step" | The planned standby is judged afterwards by the removal cue | re-check |
| 7 | Step 2 ("Not yet", "Something was moved"), Dialog B at L-D2 ("Monitor dark" No), Dialog A at L-D2 | "(keep the headset on)" in the three owner texts; L-D2's briefing slot holds "Please keep the headset on until this step has run." | re-check; coordinator |
| 8 | Part 0 step 10 | "A Bluetooth device, <its name>, is connected …" | re-check |
| 9 | Dialog 0 | Questions listed in the order 1, 2, 3 | re-check |
| 10 | the new dialogs | Headers "Device on", "Turn", "Monitor off", "Arcturus" and "View after", "After exit" and "View now" | re-check; coordinator |
| 11 | Part 0 step 10 | In Part 0 a connected device: the dialog, then the next Part 0 step | re-check |

The re-check's finding 7 named two texts and L-D2's Dialog A; the third "(keep the headset on)" is my reading of the
coordinator's "all three": Dialog B's "Monitor dark" No text, the other place where the owner puts the monitor right.

## At issue (2026-12-13, the coordinator)

`<E116_REF>` filled with "#196 (merged 2026-12-13, main d83a137e7aca4d7b269854f328eacd3be4dee92c)". Main changed only
documents since 779f0e7, so the card's code references and its rehearsal still hold. No other change.
