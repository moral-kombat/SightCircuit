# Your fourteen points on the acceptance sitting's draft card: how the card now answers them

From the coordinator session, sent with the card. This is information from a peer session; it approves nothing, and
every run still starts only on the owner's clicked word at the time, in your session. Find each place by its section
and words: the numbers in brackets after "Where" are the lines of the first draft (878 lines) and no longer hold. The
card now carries the owner's answers of 2026-12-06 to 2026-12-08 (its head, "The owner's answers this card carries");
where an answer changed what a point below first said, the point says so.

Two of your answers of 2026-12-06 (20:20 UTC) override what I first planned, and the card follows them throughout:
(1) the wearer's signal is the standby stage (`entering standby`, `onEnterStandby`), about five seconds after
`HMD off`, which you write down with its time but do not act on; (2) a dialog of yours blocks you until it returns, so
the card never has one open from your release to the window's Close, and each dialog has at most four questions of
two to four labels, with a time logged after every dialog.

**Point 1. How the wearer reaches you during a run.** Two ways from the window's opening to its Close: the window's
Stop, and taking the headset off ("I cannot press Stop", or "something the run showed is still in view"). You act on
the standby stage only; `HMD off` is noted with its time. From your release to the prompt coming back you keep your
look-only wait (journal, run terminal, report file) and put up no dialog. A chat message from the owner in that time
that asks to stop or names a passthrough or tracking change: Ctrl-C once, then "A removal during a step" from its
numbered list. At L-D4 and L-D5 the planned standby is the first one at least 25 s (L-D4) or 89 s (L-D5) after your
release; an earlier one, or one after the headset was back on, is handled like any other standby (Ctrl-C at once). A
standby before Start (a notice page, the hold) has its own short dialog once the headset is back on, and a retry needs
no answer from me when nothing is wrong. Dialog D's "The headset is off; I cannot tell" now has a next step (ask again
once `onLeaveStandby` shows). Where: "How the wearer reaches you" (line 49), Dialog 0 (159), Dialog D (189), "The
order of a step" items 2 and 7 (202, 207), "A removal during a step" (773 to 785).

**Point 2. The owner's words and answers by dialog.** The owner answered "Clicks only" (2026-12-06, by 23:02 UTC):
only a clicked label is the owner's word or answer; after a typed message you put the same dialog up again with its
labels and write down both. A typed message that asks to stop or names a passthrough change, green input or
tracking still stops staging (and a Ctrl-C if a window's process runs), and the clicked answer to the Stop question
decides which rule applies. Size: at most four questions, two to four labels, text beside a label; never shorten a
label (split the text instead); a time after every dialog with every label offered and the one clicked; a dialog put
up again every five minutes, at most four times, where the owner is to write that they are ready. The one exception to
"no dialog while a window can be running" stays: Dialog B, open while the window holds Start off, which you accepted
on 2026-12-06 (about 22:39 UTC) for the preparation sitting's release dialog; tell me before Part 0 if you do not
accept it for this card. The Stop run's question on the centre box now has four labels and a follow-up, so no answer
has to be typed. Where: "Words and answers by dialog", "The order of a step" items 1 and 5, the Stop run's dialog.

**Point 3. The 600 s hold.** Confirmed from the code: the 600 s count from the window's opening but are applied only
while the last notice page is up; reaching the last page after 600 s without a release ends the window at once,
unstarted, the record unspent. The wearer is now told in Dialog B that the window closes by itself after ten minutes
without a release and that nothing was started then. The screen question and L-D5's one-metre instruction are in
Dialog A, before the window opens; the release label repeats the screen check. After a hold that ran out, Dialog E,
and a retry with the `-2` names on the owner's two words. Where: Dialog A question 2 (167), Dialog B (171), item 4
(204), L-D5's briefing (562).

**Point 4. Heat and power.** Before each first word you read the hottest CPU zone, the load, the charger and the
battery and show them in Dialog A, where the owner chooses whether to wait ("Wait: ask me in five minutes"). Your
stricter rule of 2026-12-07 now holds for every step and the validation: only on the charger with the battery at 50 %
or more; otherwise stage nothing, tell the owner and me, and put Dialog A up again once both hold. Readings again at the release (in your shell) and after the watch; the fan controller's warnings from
the first word to the end of the watch. All only reported (rule (d)); once the first word is given nobody waits for
cooling. Where: "Heat and power" (50), Dialog A (161 to 166), rule (d) (240).

**Point 5. Duration and the break.** The card now says about 75 to 95 minutes worn, without retries, plus the break
(your 60 to 75 was close; the card's own per-step numbers come out higher). The owner is told in Dialog 0. The break
after B4 is offered in Dialog A before L-D4 ("Break first"); any other pause is on the owner's asking and costs no
record. Before the next first word: headset on and out of standby, counts stable, the process reading and boot id
compared, and Dialog A's question 3, "Does passthrough look as it did before you last took the headset off?". Where:
52, "The break" (54), Dialog 0 (159), Dialog A (165, 168).

**Point 6. The owner opening the Arcturus application.** During a displayed step or its watch: the passthrough rule,
rule (b). In a window before Start: release nothing, Ctrl-C once (record unspent). Between steps: stage nothing,
record what changed as on 2026-12-06, ask the owner by dialog, send it to me and wait; then, by the owner's answer
"Go on after five minutes (Recommended)", the next step waits at least five minutes after the application closed and until the
owner says the view looks normal. Dialog 0 tells the owner this once. Nothing on the card asks about Developer camera
access. Dialog 0 now also asks the owner not to open the application today: an update is waiting, and opening it
would install it (condition 4). Where: the passthrough rule (15), condition 3 (31), Dialog 0 (159), "If the owner
opens the Arcturus application" (793 to 800).

**Point 7. The platform and the camera service's identity.** Condition 4 adds the camera service's version id, read
by hand. Before every first word you read the boot id, the camera service's process id and start time, and vrserver's
and vrcompositor's process ids: a new boot is a restart (rule (b)); a new camera service process in the same boot is
rule (e). The provider check (socket, listener CameraControl with the service's process id, the last lease line, no
process of the application) is spelled out. The expected values are filled from the preparation sitting's end state
(E115) and your read-only check of 2026-12-08 at 07:18 EST, with the application's manifest values (installed build,
`StateFlags`, `ScheduledAutoUpdate`) read in Part 0 and before the first first word; a changed build or version id
means the two camera checks first, on the preparation card's Part B. The process and journal commands are marked as not
rehearsed. Where: conditions 3 and 4 (31, 32), Part 0 step 1 (60), Part 0 step 9 (112 to 127), rule (e) (242).

**Point 8. The scheduled read-only check.** If it arrives between a step's first word and the end of that step's
reading by the rule, note the time, message no one, and run its look-ups right after that reading, before the next
first word, or in a break. A change it finds: conditions 3 and 4 decide, and no camera step is staged until you have
told me. Where: line 23.

**Point 9. The journal's camera lines after a camera step.** Only reported, counted per minute as you counted them on
2026-12-06 with what happened in each minute (rule (d)); they never stop a step. A narrow guard stays, now from the
window's opening (not from Start) to the end of the watch: "Color passthrough cameras disconnected" is a passthrough
change, rule (b); "Color passthrough requested: 0", "Restarting cameras", and "Passthrough cameras paused" with no
standby in the 10 s before it are rule (e), and for these you also stage nothing until I have put to the owner whether
the passthrough picture changed. Where: Part 0 step 9 (2) and (3) (120 to 127), rules (d) and (e) (240, 242).

**Point 10. Other objects get their own box at L-D4 and L-D5.** The briefing in Dialog A says only the box named
bottle counts, for every question in the window and after it. After Close two questions ask whether other boxes were
seen and whether the answers were about the bottle's box; they change nothing in the reading. By the owner's answer
"Face away from screens (Recommended)", the wearer faces away from screens in the break; if no direction both avoids every
screen and lets them read the window, readability wins, and Dialog B at L-D4 and L-D5 asks "Facing the way you will
face for this step, can you read the window's text and see its Stop button?" before you release. The question after
Close on where the box sat now has labels ("On the bottle" / "Touching it" / "Off it" / "I saw no box"). Where:
"Other boxes" (47), "The break" (54), Dialog B (176), L-D4 (494, 544), L-D5 (562, 608).

**Point 11. Where the window sits while L-D2's picture is up.** L-D3's briefing has the wearer, seated as for the
canary and facing its monitor, check after the third pause whether the window's text and Stop lie outside the square
of the corner boxes (at the sides, farther out than the middle box's width). After Close you ask it; only a Yes
stages L-D2; nobody moves the window or the chair. At L-D2 the head stays still facing the monitor; if the wearer
cannot read the window or see Stop, they do nothing with the presenter (the canary then fails) and take the headset
off only for a passthrough change. The monitor going from black to the horses and back is a change in the room, not
in the passthrough, and is not counted in any question; a change of the passthrough picture itself still counts.
Where: "What the wearer needs ready" (44), "The window's place for L-D2" (281), Step 2 question 3 (318), Dialog C
(179), the dialog after Close (377).

**Point 12. The white service light.** Not asked in this sitting; `white_service_led_seen` stays null, and you write
nothing for it (a Card over guide). If the owner says unprompted that they saw the red light lit, that is rule (b).
Where: item 9 and the note under its table (209, 218).

**Point 13. The number of pauses at L-D3.** The wearer is told in Dialog A: three pauses, the first about 20 seconds
after the boxes appear, then one about every 23 seconds, all boxes gone for about 2 seconds each; afterwards the
window asks whether the panel went blank in each of the three. Nothing tells the wearer how to answer. Where: Step 1
(248, 250), the blank answer (285).

**Point 14. Facts for Part 0.** Nothing under `artifacts/camera-hud/acceptance/`, the pause run at the terminal (so
L-D3 is still the first `camera_hud --window`), and `--validate` opening no camera (run it before the headset goes
on). By the owner's answer "Fix first, one rebuild (Recommended)" the commit is `779f0e7`, with the three binary
digests, the manifest `ed4521f0…822a` and the report schema 9 of the preparation sitting's Part A (E115). Where: "Pinned revision" (40), Part 0
steps 3, 4, 6 and 8 (67, 75, 94, 106).

**Added since the first draft (row L30 and the preparation sitting).** In E115 a click on the window's Stop ended the
check at the canary's monitor, and its source is not known. By the owner's answer "Card steps only (Recommended)"
(2026-12-08, 12:40 UTC), the card adds no rebuild but four things: Part 0 step 10, a read-only reading of what can
click the window (the owner's click first); a line in Dialog 0 and in every Dialog A (the controller pointed at the
window only to answer it or press Stop; "That is all" is not the end; no thumbsticks; nothing is ever audio); a
question after Close on unmeant input, with a rule for a report and an answer that do not match on Stop (rule (e));
and a reading of a run ended by Stop (the lists hold as written; for the record a Stop after the last cue's recording
is read on its counts). From the preparation sitting's amendments: the power rule (Point 4), the journal and the
application read before each release, a dialog asked again every five minutes at most four times, labels never
shortened, the reader check `pgrep -af -- '[-]-export-frames'` after each camera step, the monitor-off line in the
text of the first dialog after L-D2, and no waiting for me where nothing calls for it. The region is the drafted one,
`0.07,0.33,0.93,0.97`, and the canary's monitor stays at 0.50 m with W 0.44 m (E115).
