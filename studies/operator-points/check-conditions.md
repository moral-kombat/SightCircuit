# Check of analysis-conditions.md (points 4, 5, 6, 7, 8, 9, 14)

Adversarial check, 2026-12-06. Read only; nothing changed in either checkout, no git write, nothing on the headset.
Marks: [read] I read it myself (card:N = the draft acceptance-sitting-card.md; tree2 lc:/hud: = docs/live-capture.md and
docs/guides/camera-hud.md at 49dfc8a; code at 357b45b). [FM] = the Frame manager's report (fm-all/<receipt time>),
user-reported, not verified from the cloud. [not known] = nobody has recorded it.

## What I re-checked and found right

- Point 14, every fact: manifest `62ca127f…18025` written 2026-12-03 23:0x EST, `--validate` 107 s, `camera_opened`
  false, schema 8 [FM 20261204T041115Z items 4-5]; binaries incl. fake `806e119c…447c`, watcher `ebacd7e9…2222`
  [FM 20261206T064327Z:10]. Code [read, 357b45b]: `FAKE_HELPER` camera_hud.py:184, default at :933, the fake test and
  `validate_requires_fake_helper` :949-955, temporary `XDG_RUNTIME_DIR` :963-965, watcher stand-in :966-968, offscreen
  :1301; `runtime_initialized` must equal `not validation_only` overlay.py:387-388; the fake build refused if it links
  the Client Library build_camera_helper.sh:204-205. Pause run `operator_terminal` [FM 20261206T173049Z:15]. The
  Frame manager's reading stands: Part 0 is not a camera step.
- Point 4 numbers: positions run inference/processing p95 41.314/51.688 ms, input age max 34.429 ms [FM
  20261206T183154Z:60-67]; pause-run hide calls about 10.8-13 ms after the deadline against the 20 ms bound [FM
  20261206T173049Z:18-28]; E110 "discharging about 2 A while worn on the 900 mA supply" [read, evc tree e110.md:166];
  heat readings as quoted [FM]. Rows' numbers the only pass lines [read lc:186-190]; no row names heat [read].
- Point 5: break after B4 accepted (owner item S rule 5; hud:1759 [read]); `headset_in_standby_at_start` spends the
  record [read hud:533-539, card:423, card:493]; hand-over retyped in a new shell [read card:338].
- Point 7: record.sh's service-hash reads `unknown` [FM 20261206T084401Z:27]; checks on build 27155510, service 238694,
  version id f8011c83… [FM 20261206T182237Z].
- Point 9: the per-minute table and that the lines also occur with nothing of ours running [FM 20261206T185337Z];
  the `drop` column excludes the kernel's camss lines (13:21: drop 35 < camss 50), so the awk's `!/qcom-camss/` matches
  the Frame manager's own count. The premise that card:163's "anything this section does not cover" would make every
  camera step (e) is right [read card:163].

## must_fix

### M1. Point 7, condition 4 replacement: a reboot during the sitting would read as "go on"

Where: the proposed replacement of card:26, sentence "If the boot changed and the version id did not, a new process id
is expected: read condition 3 again, go on if it holds … Read this before the first camera step's first word and again
before each later camera step's first word."
Problem: read literally at the re-reading before L-D4, a reboot between B4 and L-D4 is "the boot changed … go on if it
holds". A reboot after the sitting's first step is a restart of the session: card:154 and card:499 make that rule (b)
("the session dying or restarting"), and the positions card made a restart of the headset a lapse. The text also
contradicts the analysis's own card:50 replacement, which lists boot `ca8b1f76` and vrserver 2273 / vrcompositor 2394 as
"Expected", while Part 0 says "If anything in Part 0 differs from what is expected, wait for me" (card:48): one place
says go on after a reboot, the other says wait.
Replacement for that part of condition 4:
"The camera service's process id and start time: at Part 0, if the boot is the one of the checks (`ca8b1f76`) and they
differ from 238694 / 2026-12-06 12:25:09, the service restarted without a reboot: stage no camera step and tell me
(rule (e)). If the boot is a new one and the version id is unchanged, a new process id is expected: read condition 3
again, go on if it holds, and give me the new boot id and process ids in Part 0's report. From the sitting's first
first word on, the boot id, the camera service's process id and start time, and vrserver's and vrcompositor's process
ids must stay the same: read them before every first word and compare them with the reading after the last watch. A
new boot is a restart: "A crash or a restart at any point", rule (b). A new camera service process in the same boot is
rule (e). Read this before every first word, not only before the camera steps."
And in the card:50 replacement, replace "Expected, as at 13:30:43 on 2026-12-06 unless I tell you of a change: boot
`ca8b1f76`; … vrserver 2273 and vrcompositor 2394;" with "Expected, as at 13:30:43 on 2026-12-06 unless I tell you of a
change (a new boot with new process ids of the camera service, vrserver and vrcompositor is not a difference; give the
new values): boot `ca8b1f76`; …".

### M2. Point 4, heat rule B (and C's "Cool first"): the reading is taken after the first word, on which the card stages and opens the window

Where: HEAT_RULE B, "If the hottest zone reads 90 °C or more at the first word, tell the owner, and the owner takes the
headset off … and the first word is asked again." Option C: "Before each first word give the owner the readings …
'Cool first': as B."
Problem: card:121 says that on the first word the Frame manager takes the process reading, types the staging block and
then the window block. A reading "at the first word" comes when the record is staged and the window may already be
open; its 600 s hold runs from the window's opening (card:124) and would run out during a 10-minute cool-down
(`start_hold_not_released`, a retry under "A retry with the record unspent"). B also leaves open whether the earlier
word still counts. And neither B nor C says what happens at the fan limit once the window is open, which is the Frame
manager's question ("before a release").
Replacement for HEAT_RULE B:
"Read the hottest CPU zone just before you ask for the step's first word (before anything is staged). If it reads 90 °C
or more, tell the owner the reading before asking; the owner takes the headset off until it reads 85 °C or less (read it
every 30 s), at most 10 minutes; then the headset goes back on, the counts are stable again, and you ask for the first
word. If it does not reach 85 °C in 10 minutes, stage nothing and tell me. Once the first word is given nobody waits for
cooling: the window's hold runs 600 s from its opening. The fan at its limit or a higher reading after the first word is
reported with the step, not a reason to wait or to hold the release."
For C, replace "'Cool first': as B." with "'Cool first': as in rule B, before the first word. Once the first word is
given nobody waits for cooling (the window's hold runs 600 s); the fan at its limit after it is reported, not a reason
to wait or to hold the release."
For A, keep the analysis's sentence; it already says the fan limit before a release is reported.

### M3. Point 9 (3): a journal line that shows the passthrough image switched is filed under (e), not as a passthrough change

Where: the proposed Part 0 step 9 (3) and the card:163 insertion: "A 'Color passthrough cameras disconnected', 'Color
passthrough requested: 0' or 'Restarting cameras' line between Start and the end of the watch is rule (e)".
Problem: the standing rule is "any change to the passthrough image during a displayed step or its watch stops the camera
track and every displayed step until the owner reopens them". "Color passthrough cameras disconnected, switching Room
View to use tracking cameras" [FM 20261206T174110Z item 9] says, in the service's own words, that the passthrough picture
went from the colour cameras to the tracking cameras: that is a change to the passthrough image, whether or not the
wearer noticed it. Filing it under "ask me" reads as a weaker rule than the work order's. (The draft card's own line 11
already narrows the rule to "a change the wearer sees"; the work order's and the coordinator's rule is not limited so.)
Replacement for the sentence in (3):
"A 'Color passthrough cameras disconnected' line (with 'switching Room View to use tracking cameras') between Start and
the end of the watch is a passthrough change shown by the journal: rule (b), the passthrough rule, whatever the wearer
answered; send me the lines with the wearer's answers. A 'Color passthrough requested: 0' or 'Restarting cameras' line in
that span is rule (e): stage nothing and send them; I put to the owner whether the passthrough rule's stop applies."
And in card:11 replace "A change the wearer sees in passthrough during a run or its watch" with "A change to the
passthrough picture during a run or its watch (one the wearer sees, or one the journal shows: Part 0 step 9 (3))".
Note: on 2026-12-06 the colour counts stayed 1/1 through the probe, the 10-second check and the positions run [FM
20261206T182237Z, 20261206T183110Z], so our camera runs did not cause that line on that day; this classification is not
expected to fire on a clean run.

### M4. Point 9 (3): "Passthrough cameras paused" makes a headset taken off during any watch rule (e)

Where: "So is 'Passthrough cameras paused' in that span, except at the standby that L-D4 and L-D5 plan".
Problem: the window's watch in every step offers "Taking the headset off" and pauses its count (card:128); the wearer
may also take the headset off at "It is still there" (card:155). The provider logs "Passthrough cameras paused" at every
standby [FM 20261206T174110Z: "The provider pauses and resumes its cameras with it"; 13:29:16 standby]. As written, an
allowed act halts the sitting under (e) and the Frame manager cannot tell from the journal line alone why it came.
Replacement: "So is 'Passthrough cameras paused' in that span when the journal shows no standby of the headset within
10 s before it (a standby with the headset taken off, planned at L-D4 and L-D5 or chosen by the wearer at the watch's
'Taking the headset off', is not this case)."

## should_fix

### S1. Point 4, owner question: two statements are not what happened

Where: the owner question. (a) Option 2: "today it fell from 96 to 79 °C in about a minute and a half". 96 °C was read at
the release, 13:27:59, with the headset worn and a camera run to follow until 13:28:31; standby began 13:29:16; 82 °C at
13:30:11 and 79 °C at 13:30:43 [FM 20261206T183110Z:29-30, 20261206T185337Z:29]. So it is 2 min 44 s from the 96 °C
reading, and about 1.5 min of headset off, from an unknown starting value. The analysis's options section repeats it.
(b) The lead says "still every speed figure was well inside its pass line"; the analysis itself names the hide poll (at
most about 13 ms against 20 ms, a 7 ms margin) as the tightest, and that line decides L-D3 and B4's condition (1).
Replacement question:
"The headset ran hot while you wore it today: its hottest processor reading was 84 to 97 °C, and the fan reached its
limit. The camera's speed figures stayed far inside their pass lines (about a quarter of the allowed time); the one
closest to its line was the timing of the synthetic boxes' pauses, about 13 of the allowed 20 milliseconds, and that
run was at 84 to 93 °C. In the acceptance sitting, what should happen when it is hot before a step?
1. Go on and report (Recommended): The Frame manager reads the temperature at each step and sends it with the results;
   nobody waits for it to cool. If a step misses a pass line while hot, it fails like any other and is repeated only on
   a new approval from you.
2. Cool first when hot: If it reads 90 °C or more before a step starts, you take the headset off until it reads 85 °C or
   less (today, with the headset off, it went from 82 to 79 °C in about half a minute), then put it back on and go on.
   A few minutes per step; the heat comes back within about a minute of wearing.
3. Ask me each time: As today, before each step the Frame manager tells you the temperature and you choose 'Go on now',
   'Cool first' or 'Stop here for today'. One more question per step."

### S2. Point 4, power: "stage nothing until the charger is online" decides the owner's comfort

Where: the proposed "Power" bullet: "If the charger is not online, tell the owner and stage nothing until it is
online. If the owner wants to go on without it, stage nothing more and tell me."
Problem: being on the charger means wearing the headset on a cable, which is the owner's comfort and room. A 40 to
100 s run does not need the charger if the battery is well charged; the risk the rule guards against is a battery that
runs down during the sitting (a shutdown is rule (b)). The owner did choose the charger today, but nobody has asked
them to make it a condition.
Replacement:
"- **Power.** Before each step's first word read the charger and the battery. On 2026-12-06 the owner wore the Frame on
the 15 V (USB-PD) charger, and it charged from 66 % to 97 % (by your readings); on 2026-12-03, on the 900 mA supply, it
discharged about 2 A worn (E110). If the charger is not online and the battery reads under 50 %, tell the owner the
reading and stage nothing; whether to plug in is theirs; if they want to go on without it, stage nothing more and tell
me."

### S3. Point 5, the break: the process reading after the break is not compared with the one before it

Where: the proposed "The break" paragraph: "Before the next step's first word: the headset is on and out of standby …,
the counts are stable again, and you take the process reading then."
Problem: card:154 and card:499 make a changed vrserver or vrcompositor a restart, but card item 1 takes the "before"
reading fresh on each first word; nothing compares it with the reading after the last watch, so a restart during a
break (headset off, nobody looking) would pass unseen. The positions card made standby harmless only "as long as the
boot id and the process ids of vrserver and vrcompositor are unchanged and the owner, with the headset on again, reports
passthrough as before".
Add after "and you take the process reading then": "Compare it, and the boot id, with your reading after the last watch:
a difference is a restart, 'A crash or a restart at any point' (rule (b)). With the headset on again, ask the owner how
passthrough looks and write down the answer with its time; anything other than as before: stage nothing and tell me."
Also: "the journal's leave-standby line" is defined for the Frame manager by its own word (XRService's
`onLeaveStandby`, FM 20261206T064327Z:17); write "XRService's `onLeaveStandby` line" to make it literal.

### S4. Point 6: continuing after an opening of the Arcturus application rests on an owner decision given for another sitting

Where: the proposed section "If the owner opens the Arcturus application", last paragraph ("Otherwise the next first word
comes no earlier than five minutes after the application's close … and the step … goes on the owner's two words"), and
the answer to the Frame manager "Yes, today's rule applies".
Problem: the five minutes are the owner's condition of decision 5(b), given for the two camera checks in the sitting of
the re-install [read lc:485-495; probe guide tree2 docs/guides/camera-probe.md:70-85: "the owner set this aside on
2026-12-06 for the sitting in which they re-install its camera service … the two camera checks … may follow in that
sitting"]. No owner answer covers camera steps (displayed ones) after an opening in the acceptance sitting, and what runs
is the owner's. The analysis's "after my answer" gate keeps the coordinator in the loop, but its text pre-writes the
answer and tells the Frame manager the rule already applies. Also: the dialog text "ends the sitting under the passthrough
rule" is wrong when the wearer sees no change (the analysis itself then ends it "by my ruling").
Replacement for the last paragraph of the new section:
"After my answer, and only as it says. What I will answer is fixed in advance as follows: a changed version id ends the
camera steps on this card (condition 4); a new camera service process in the same boot is rule (e); otherwise
[OWNER_ANSWER]."
[OWNER_ANSWER] by the owner's choice: (1) "the next first word comes no earlier than five minutes after the
application's close by the journal, with the owner telling you that passthrough looks normal, and the step (or the
retry, under the same unspent record and the next `-2` names) goes on on the owner's two words"; (2) "the camera steps
end for the day; the steps without a camera that are still due (L-D3, the Stop run) may go on on the owner's words";
(3) "the sitting ends".
Replace the first-dialog sentence with: "If you want to open the Arcturus application during the sitting, please tell me
first. Opening or closing it during a run or the 30-second check after it ends the sitting (today the view went dark for
a moment each time it closed). Between steps it costs at least five minutes and a check by the coordinator."
Owner question (needed; it is what runs):
"In the acceptance sitting you may want to open the Arcturus app between two steps, as you did today to check a setting.
Each time today the view went dark for a moment when it closed, and the first time the app replaced its camera service.
If you open it between steps, and its camera service is unchanged afterwards, what should happen to the rest of the
sitting?
1. Go on after five minutes (Recommended): As today before the camera checks: the Frame manager records what changed,
   I answer, and the next step waits at least five minutes after the app closed and until you say the view looks
   normal. Each step still runs only on your word.
2. No more camera steps that day: The steps without a camera that are still due may go on; the camera steps move to a
   later sitting, which I ask you for again.
3. End the sitting: Nothing more runs that day; I come back to you."
(Opening it during a run or its watch ends the sitting in every case; that is not asked.)

### S5. Point 6: the readings do not show an opening of the application

Where: the new section says "You learn of an opening from the owner or from the journal (the application running)", but
neither the card's process reading (card:98, `ps … -C vrserver,vrcompositor`) nor the analysis's journal greps of point
9 (2)-(3) look for the application. Today the Frame manager learned of the first opening only from the socket appearing
[FM 20261206T172912Z:3].
Add to Part 0 step 9 (3)'s grep pattern: `|Game process added|App Running` and to its sentence: "An application start
('Game process added' or the application running) since the last reading: 'If the owner opens the Arcturus
application'." Add to the process reading, before every first word and after every watch: "and no process of the
Arcturus application (as you checked it before the camera checks on 2026-12-06)".

### S6. Points 6 and 7: the card must not ask for Developer camera access

Where: missing from the analysis. The recovery card and the positions card had the Frame manager "confirm with the owner
that Developer camera access is on" before each camera run [read wide-region-positions-card.md:37, :95]. Today that
question sent the owner into the application: the second opening, 13:12:48, "Me: checking Developer access", with a dark
moment at the close that lapsed the positions card's first issue [FM 20261206T181526Z, 20261206T185337Z item 1]. The
Frame manager has said it will ask nothing that sends the owner there.
Add to condition 3 (the analysis's replacement), after the read-only check: "Do not ask the owner whether Developer camera
access is on: checking it means opening the Arcturus application. The socket, its listener and the lease line stand in
for it; if the setting were off the camera step would end in an error (rule (e))." Before sending, the coordinator
confirms from the helper's behaviour that a switched-off setting ends the run as an error and not otherwise; this is
[not known] to me from the code read here.

### S7. Point 8: say that the deferral does not change the job, and to whom the one line goes

Where: the proposed rule "answer it in one line ('deferred: a step is in progress') without its look-ups".
Problem: the Frame manager wrote "I change the job only on the owner's word" [FM point 8]; the owner confirmed the job's
text [FM 20261206T185337Z]. Without saying so, a Frame manager reading literally may take a skipped run as a change of
the job and ask the owner mid-step. "Answer it" also leaves open whether the line goes to the coordinator; the job
"messages you only when something changed".
Replace the sentence with: "If it arrives between a step's first word and the end of that step's reading by the rule,
note the time in your session (message no one) and run its look-ups right after that reading, before the next first
word or in a break. This is when you do it, not a change of the job; do not ask the owner about it."

### S8. Point 4 and point 9: the new reading commands are not rehearsed and not marked so

Where: point 9's awk/grep and point 7's `ps … -C vrserver,vrcompositor,CameraControl`.
Problem: before-sending notes that the card's 34 command blocks are byte for byte the rehearsed ones; these are new, run
on no journal (the awk on six invented lines), and `CameraControl` as a `comm` name is inferred from the listener's name
(the provider's journal identifier is "sh" since the re-install, FM 20261206T183550Z:3). The analysis notes a fallback
for CameraControl and for the patterns but the card text does not tell the Frame manager that these blocks are not
rehearsed.
Add before the first of these blocks: "The blocks in this step are read-only and were not rehearsed (the cloud has no
journal and no camera service). If one prints nothing or an error, say so in the step's report and give the reading as
you made it on 2026-12-06; an empty or failing reading is not by itself rule (e)."

## note

- N1. Point 5's "about 7 [minutes] because the owner did not read the questions in the chat" is an inference: the Frame
  manager gives the 6 min 50 s to 8 min 22 s delay [FM 20261206T185337Z] and, for the positions run, that the owner "had
  not been reading the chat text" [FM 20261206T183110Z:35]. Mark it as the coordinator's reading. The estimate of 60 to
  75 minutes stands either way.
- N2. Point 5 lets the owner "ask for a pause between any two steps". It does not contradict rule 5 (a break after B4
  is possible), and a pause on the owner's asking is their comfort. Keep it, but say that a pause does not move the Stop
  run (rule 6: last).
- N3. Point 4 option C's "Stop here for today" is "the owner asking to stop", rule (b)'s last line; by the guide's
  reading of rules 1 and 6 the Stop run then does not run that day. Say so in C, so that the Frame manager does not offer
  it afterwards.
- N4. Point 8: the old scheduled task of 2026-11-24 (06:47 and 18:47 Eastern, allowing a pull) was to be disabled on the
  owner's answer (owner item 14). The card should not depend on it, but the coordinator should confirm it is disabled
  before the sitting.
- N5. Point 9 (2) counts minutes with any journal line; the minutes between steps come only from the whole-sitting run
  "After the sitting". Fine as proposed.
- N6. Point 14's insertion "runs the bridge without OpenVR" is right in effect (the bridge must report
  `runtime_initialized` false, overlay.py:387-388); "the validation bridge" is the same binary in its validation mode.
  Running `--validate` before the headset goes on is a good addition for heat.
- N7. Line references in the analysis (lc:859-861, lc:1461-1462) are off by one or two lines in tree2 (the rows are at
  lc:858-861 and lc:1460-1462); find them by their words.
