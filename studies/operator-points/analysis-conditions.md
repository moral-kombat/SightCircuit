<!-- written by the coordinator's watcher from the agent's returned result (analyse:conditions); the agent could not save it itself -->

NOTE: I could not save analysis-conditions.md. The harness refused the Write ("Subagents should return findings as text"), so the full analysis is below. Nothing was changed in either checkout and no git command that writes was run. Nothing touched the headset.

Marks: [read] means I read it myself. card:N = line N of the draft acceptance-sitting-card.md. lc:N = docs/live-capture.md and hud:N = docs/guides/camera-hud.md, both in tree2 at 49dfc8a. Code is read at main f10b15e and at the built commit 357b45b. [FM] = the Frame manager's report, user-reported and not verified from the cloud (fm-all/<receipt time>). OA = owner-answers-2026-12-06.md. [not known] = nobody has recorded it.

== POINT 4: HEAT AND POWER ==
1. Draft: no line names a charger, battery, temperature, fan or load. The nearest are card:37-42 (what the wearer needs ready) and card:161, which reads: "(d) Only reported: the speed figures of criterion SV9 beyond the rows' own lines, ... and anything the rows do not name. None of these stops anything."

2. Facts.
Speed lines [read]:
- L-D3/G9: the hide called within one 20 ms poll of the deadline and returned within 250 ms (stops.within_bound); at least 375 updates (lc:859, lc:1461, card:210).
- L-D2/G8: camera p95 within 200 ms with the bridge running; at least 600 presented, none refused or unacknowledged (lc:858, card:264).
- B4 condition (1): complete true and stops.within_bound true (card:332).
- L-D4: "p95s within 200 ms", inference and processing (lc:860, card:417).
- L-D5/G10: inference and processing p95 at most 200 ms, capture to display p95 at most 400 ms, input age max at most 1,000 ms (lc:1462, lc:861, card:481).
- "The rows' numbers stay the only pass lines" (decision 7, lc:188-190). SV9 reports speed beside E109's; "no new line is drawn".
- No row or guide names a temperature, battery or charger condition. The only mention of heat is lc:904-906: cropping inside the helper is the first thing to build if "the worn headset's temperature call for it".
- Throttling and shutdown temperature: [not known].

Today [FM; also ev/e112.md:182-187, e113.md:88-126, e114.md:117-120]:
- 12:13 pause run: 84 C, load 4.23, battery 66 % charging on PD 15 V. After its watch: 93 C, load 4.97.
- Probe: 88/91 C before/at yes, 92 C after.
- 10-second check: 95/88 C before/at yes, load 6.58 at yes; 97 C after.
- Positions run: 90 C at the first word, 96 C at the release, 82 C at 13:30:11 and 79 C at 13:30:43 (headset off since 13:29:16).
- Earlier, at 12:35 with the headset off: 69 C.
- "three fan-at-maximum warnings since 13:00"; the fan controller's over-limit warnings peaked at 97.1 C during the positions run.
- Earlier records [read]: E108 94 C at the start; E109 80 to 91 C; E110 86 to 91 C, "discharging about 2 A while worn on the 900 mA supply" (e110.md:164-166).
- On the PD charger the battery rose from 66 % to 97 % worn [FM]. The Frame manager's "holds only on the 15 V charger" fits E110 and today's charging; it is user-reported.

Speed at that heat [FM]:
- 10-second check: inference p95 51.7 ms, processing p95 61.3 ms.
- Positions run: 41.3 / 51.7 ms; input age max 34 ms.
- Pause run: each hide called 10.8 to 13.0 ms after its deadline, against the 20 ms poll bound.
- E109 [read, lc:191]: capture to display p95 179.3 ms, against 400.
- Margins: about 4 times for the camera lines, about 2 times for capture to display, about 7 ms for L-D3's 20 ms poll.

What a hot device can change in a counted run:
- a p95 or the input age goes over its line (L-D2, L-D4, L-D5);
- a late hide poll makes stops.within_bound false, which fails L-D3 and B4 condition (1) (the Frame manager read this from the code too: fm-all 08:26:35, item 3);
- fewer presented updates, or the client bound is reached (card:495);
- L-D5's start-up gets slower, and its timeline "leaves no worst-case margin" (card:473);
- a shutdown counts as a crash, rule (b).

3. Options:
- A. Go on and report. Costs nothing; at worst a counted run fails on speed.
- B. Cool first at 90 C or more. Today the reading fell from 96 to 79 C within about 1.5 min of standby, but it rose from 90 to 96 C in the 42 s between the first word and the release, so the gain lasts about a minute of wearing.
- C. Ask the owner each time, as today.
- No hard temperature limit exists to set a stop at.
- Whether to wait for cooling is the owner's choice: their time, their device, the headset on their head.

4. Card text.
(a) New text after card:42:
"- **Power.** The Frame on the 15 V (USB-PD) charger, the reading `charger online` and the battery charging, before each step's first word. On 2026-12-06 it charged from 66 % to 97 % worn on that charger; on 2026-12-03, on the 900 mA supply, it discharged about 2 A worn (E110). If the charger is not online, tell the owner and stage nothing until it is online. If the owner wants to go on without it, stage nothing more and tell me.
- **Heat.** Read the hottest CPU zone and the load at each step's first word, at the release and after the watch, and the fan controller's warnings in the journal from the first word to the end of the watch (their number and the highest temperature they name). Send them with the step. HEAT_RULE"

HEAT_RULE, by the owner's answer:
- A: "Nobody waits for cooling: give the owner the readings at the first word in the dialog, and go on. The fan at its limit before a release is reported, not a reason to wait."
- B: "If the hottest zone reads 90 °C or more at the first word, tell the owner, and the owner takes the headset off until it reads 85 °C or less (read it every 30 s), at most 10 minutes; then the headset goes back on, you take the process reading once the counts are stable, and the first word is asked again. If it does not reach 85 °C in 10 minutes, stage nothing and tell me."
- C: "Before each first word give the owner the readings in a dialog with the choices "Go on now", "Cool first" and "Stop here for today". "Cool first": as B. "Stop here for today": the owner asking to stop, rule (b)."

(b) Replace card:161 with:
"**(d) Only reported:** the speed figures of criterion SV9 beyond the rows' own lines, the paced retirement's settles, a solver caution, `complete: false` on L-D2 with the lines of its list met, the heat, the load, the battery and the fan controller's warnings, the journal's camera lines (Part 0 step 9), and anything the rows do not name. None of these stops anything. A line of a step's list that is missed while the Frame is hot is missed like any other: rule (c). A repeat after cooling is a new approval under a new record, rule (f). If the Frame shuts itself down or SteamVR ends, that is a crash: rule (b)."

(c) In card:141, after "the readings before and after;" insert "the heat, load, battery and fan readings of the step;".

OWNER QUESTION: "The headset ran hot while you wore it today: its hottest processor reading was 84 to 97 °C, with the fan at its limit, and still every speed figure was well inside its pass line. In the acceptance sitting, what should happen when it is hot before a step?
1. Go on and report (Recommended): The Frame manager reads the temperature at each step and sends it with the results; nobody waits for it to cool. If a step misses a speed line while hot, it fails like any other and is repeated only on a new approval from you.
2. Cool first when hot: If the reading is 90 °C or more when a step is about to start, you take the headset off until it reads 85 °C or less (today it fell from 96 to 79 °C in about a minute and a half), then put it back on and go on. A few minutes per step; the heat comes back within about a minute of wearing.
3. Ask me each time: As today, before each step the Frame manager tells you the temperature and you choose "Go on now", "Cool first" or "Stop here for today". One more question per step."

5. To the Frame manager: The card adds a power condition: charger online and charging before each first word, otherwise nothing is staged. You read heat, load, battery and fan at each first word, at the release and after each watch; these are only reported. Whether to wait for cooling is the owner's answer to the question above. A speed line missed on a hot device is a failed line like any other (rule (c)), and a repeat after cooling is a new approval (rule (f)). Your battery observation agrees with E110.

== POINT 5: DURATION AND THE BREAK ==
1. Draft, card:44: "...Rehearsal: the five windows took about 11 minutes; with the notice pages, the stagings and the questions, plan on 25 to 30 minutes. A break is possible after B4 (as route step 6 proposes); each record is staged just before its step, so a break costs nothing."

2. Facts:
- Today [FM]: the positions run took 13:27:15 to 13:30:43 (about 3.5 min, one page, a 30 s run). The pause run took 12:12:52 to 12:24:52 (12 min, about 7 of them because the owner did not read the questions in the chat).
- The acceptance steps carry more [read]: two notice pages each for L-D2, B4, L-D4 and L-D5; a 30 s watch; 5 to 7 questions after Close; the readings, the journal and the extraction; B4's solver, hand-over and printf check; the record checks before L-D4 and L-D5.
- My estimate: L-D3 10 min, L-D2 11, B4 13, L-D4 11, L-D5 11, the Stop run 6. That is 60 to 65 min without retries. The Frame manager's 60 to 75 is consistent.
- The break after B4 is now accepted (OA item S rule 5; hud:1759), so card:44's "proposes" is out of date.
- A headset still in standby at L-D4 or L-D5 refuses the watch (headset_in_standby_at_start, card:423), and that spends the record (card:493).
- The hand-over must be typed again in a new shell (card:338).

3. Options:
- Keep 25 to 30 min: wrong by about 2 times.
- State 60 to 75 min, with the break offered after B4 and a pause between any two steps on the owner's asking.
- Do not let the Frame manager break by itself: it offers and the owner chooses.

4. Replace card:44 with:
"The owner wears the headset; "the wearer" below is the owner. Plan on about 60 to 75 minutes for the five steps and the Stop run, without retries, plus any break. (The cloud rehearsal's five windows alone took about 11 minutes. On 2026-12-06 the positions run took about 3.5 minutes from the first word to the reading after it, and the pause run 12 minutes from headset on to the reading after it.) Tell the owner this estimate in the first dialog of the sitting.
**The break.** The owner accepted a break after B4 (rule (5) of route step 6). After B4's reading by the rule, offer it in a dialog, with the hottest CPU zone, the load and the battery beside it: "Take a break now" / "Go on now". Between any two other steps the owner may also ask for a pause; nothing is staged between steps, so a pause costs no record. During a break or a pause, and while you read a step's files, the wearer may take the headset off. Before the next step's first word: the headset is on and out of standby (the journal's leave-standby line after the last standby), the counts are stable again, and you take the process reading then. For L-D4 and L-D5 this matters: a run that starts with the headset in standby is refused at its watch (`headset_in_standby_at_start`) and spends its record. After a break in a new shell, type B4's hand-over block again and check the printf line in both shells before L-D4."

5. To the Frame manager: Yes. The card plans 60 to 75 minutes plus breaks, and you tell the owner at the start. You offer the break after B4 (accepted as rule 5) with heat, load and battery beside it; the owner may also pause between any two steps. Before L-D4 and L-D5 the headset must be out of standby, or the record is spent. Cooling is the owner's heat answer.

== POINT 6: THE OWNER OPENING ARCTURUS ==
1. Draft: only card:510, "no Arcturus application launched", and condition 4 (card:26). Nothing says what follows if the owner opens it.

2. Facts [FM]:
- First opening, 12:25:06 to 12:26:07: the camera service restarted from the bundle, version id b70c3ebb… became f8011c83…, pid 238694. XRService logged "Color passthrough cameras disconnected, switching Room View to use tracking cameras" at 12:25:11.526. The owner: "Went dark briefly; normal now".
- Second opening, 13:12:48 to 13:12:56: no service restart. The owner: "Went dark for a moment". At both closings the provider logged "Passthrough cameras paused/resumed".
- What was done today: a record, the coordinator's answer, then the probe at 13:17:58, at least 5 minutes after the 13:12:56 close. The 5 minutes are the owner's own condition (OA item 2).
- On 11-24 the application took the lease, and the session restarted at the close (fm-all 18:35:50).
- The card's passthrough rule covers "during a run or its watch" (card:11).
- A Ctrl-C before Start leaves the record unspent (card:122, card:489).

3. Options:
- Silence: the Frame manager improvises, and a hold could run out.
- Every opening ends the sitting: too costly between steps, when nothing of ours runs.
- Rule by when it happens (recommended).

4. New section after card:501-505:
"## If the owner opens the Arcturus application
You never ask or suggest anything that sends the owner into the Arcturus application. In the first dialog of the sitting, tell the owner once: "If you want to open the Arcturus application during the sitting, please tell me first. Opening or closing it during a run or the 30-second check after it ends the sitting under the passthrough rule (today the view went dark for a moment each time it closed). Between steps it costs at least five minutes and a check by the coordinator." The owner decides; you only record.
You learn of an opening from the owner or from the journal (the application running). Then, by when it happened:
- **During a run or its watch:** rule (b). If the wearer reports a dark moment or any other change, it is a passthrough change; if not, the sitting still ends, by my ruling, and I put to the owner whether the passthrough rule's stop applies.
- **During a window before Start** (a notice page or the hold): do not release. Press Ctrl-C once in the run terminal: the window ends `cancelled`, `signal`, exit 130, the record unspent (in a camera step the camera report says `camera_half_not_started`). Then as between steps.
- **Between steps** (or after that Ctrl-C): stage nothing. Write the record as on 2026-12-06: the application's start and end lines; the camera service's process id, start time and version id; the lease lines; the socket and its listener; any crash or restart line; vrserver and vrcompositor; the counts. Ask the owner by dialog what they did in it and what they saw when it closed. Send it to me and wait for my answer.
After my answer: if the camera service's version id changed, condition 4 holds no longer and the camera steps stop on this card. If its process changed in the same boot, it is rule (e) and my answer says what follows. Otherwise the next first word comes no earlier than five minutes after the application's close by the journal, the owner having told you that passthrough looks normal, and the step (or the retry, under the same unspent record and the next `-2` names) goes on the owner's two words. A crash or a restart at any point is rule (b)."
In card:510, replace "no Arcturus application launched;" with "no Arcturus application launched by you (if the owner opens it: "If the owner opens the Arcturus application");".

5. To the Frame manager: Yes, today's rule applies, organised by when the opening happens. During a run or its watch it ends the sitting; the dark moment at the close is a passthrough change, and without one the sitting ends by my ruling. During a window before Start: Ctrl-C, record unspent, then treat it as between steps. Between steps: a record, my answer, and the next first word at least 5 minutes after the close, with passthrough normal by the owner. A new version id stops the camera steps. You tell the owner once at the start.

== POINT 7: THE PLATFORM CONDITION AND THE CAMERA SERVICE'S IDENTITY ==
1. Draft:
- card:25: "...the camera provider's socket present with the camera service listening (your usual read-only check), and the two camera checks ... done on the platform as it is, with the results I named..."
- card:26: "4. The platform unchanged since those checks (SteamOS build, SteamVR package, the Arcturus application's build, Mesa). After a change the checks come first, on a card of their own."
- card:50: "1. State: boot, OS build, SteamVR package, the Arcturus application's build, the usual counts and the `record.sh` baseline."

2. Facts:
- The checks tested build 27155510, version id f8011c83…, process 238694 (fm-all 18:22:37) [FM].
- The positions card already read the service's pid and version id, the listener, any application process, vrserver and vrcompositor (wide-region-positions-card.md:58) [read].
- The service changes with an opening, not only with a build (first opening yes, second no). In the 12-03 boot the service ran idle with no lease after an update [FM].
- record.sh does not flag a re-install (its service-hash field reads unknown) [FM].
- The usual counts today [FM]: IPE 5, colour 1/1, ownership 1, iova 0, ICP 0, suspend exits 0, failed recoveries 0, stable over 15 s. IPE rose at headset-on; colour and ownership rose at the opening.
- The listener's name is CameraControl.
- The old install folder and the white-light lines are gone.

3. Options:
- Platform only: misses a re-install.
- Add the version id: a new service binary, which puts the checks first.
- Also the pid and start time: a restart in the same boot is unexplained, so ask. A new pid after a reboot with the same version id is expected, and the socket check suffices (the documented checks follow platform changes, not reboots).

4. Card text.
Replace card:25 with:
"3. **For L-D2, B4, L-D4 and L-D5 only:** the provider's socket present with the camera service listening, and the two camera checks done on the platform and the camera service as they are now, with the results I named. The checks ran on 2026-12-06 (the probe at 13:17:58, the 10-second check at 13:21:04 EST) with the application's build 27155510 and the camera service's process 238694 (started 12:25:09), version id `f8011c83…`. **Your read-only check of the provider** is: the socket file exists; the process listening on it is CameraControl with the camera service's process id; the last lease line since boot is "Granted the provider's pipeline lease" with no "Provider released its pipeline lease" after it; no process of the application runs. Without these only L-D3 runs and the camera steps move to a later sitting."

Replace card:26 with:
"4. **The platform and the camera service unchanged** since those checks: SteamOS build, SteamVR package, Mesa, the Arcturus application's build, and the camera service's version id (its version file, read by hand: the baseline tool does not show a re-install). After a change of any of these, the checks come first, on a card of their own, and only L-D3 runs on this card. The camera service's process id and start time: if they differ from those at the checks in the same boot (the service restarted without a reboot), stage no camera step and tell me (rule (e)). If the boot changed and the version id did not, a new process id is expected: read condition 3 again, go on if it holds, and give me the new values in Part 0's report. Read this before the first camera step's first word and again before each later camera step's first word."

Replace card:50 with:
"1. **State:** boot id; OS build; SteamVR package; Mesa; the Arcturus application's installed build; whether any process of the application runs; the camera service's process id, start time and version id; the socket, its listener and the last lease line (condition 3); vrserver and vrcompositor; the usual counts and the `record.sh` baseline; charger, battery, load and the hottest CPU zone. **The usual counts** are the seven of your readings of 2026-12-06, stable over 15 s: IPE failures, colour connects / disconnects, ownership requests, iova faults, ICP IRQ, suspend exits, failed recoveries. Expected, as at 13:30:43 on 2026-12-06 unless I tell you of a change: boot `ca8b1f76`; SteamOS 20261201.6121205; SteamVR package r26931722+6968e2a5-1; Mesa 27.0.0_devel+git4e819fca-2; application 27155510, no process of it; camera service 238694 (started 2026-12-06 12:25:09), version id `f8011c83…`, listener CameraControl 238694, lease granted 12:25:11.6 and not released; vrserver 2273 and vrcompositor 2394; counts IPE 5, colour 1/1, ownership 1, the rest 0. A rise of IPE at a headset-on, and of colour or ownership at an opening of the application, is reported only; a rise of any other count during a step is rule (e)."

In card:98 the reading becomes `ps -o pid=,lstart=,comm= -C vrserver,vrcompositor,CameraControl` with "Three lines expected". Note on the card: the name CameraControl is from the Frame manager's reports; if that line is missing, condition 3's listener check decides, and the Frame manager says so.

5. To the Frame manager: Yes. A new version id puts the checks first, and only L-D3 runs. A pid or start time that changed in the same boot is rule (e). A new pid after a reboot with the same version id is expected, and condition 3 is read again. The card spells out the provider check and the seven counts with expected values, and says which count changes are only reported.

== POINT 8: THE SCHEDULED READ-ONLY CHECK ==
1. Draft: nothing. The check was set up after the draft, at 13:53 EST.

2. Facts:
- OA item 14b: read-only, twice a day, in the Frame manager's session.
- [FM 18:53:37]: it runs at 06:48 and 18:48, shifted by up to half an hour (about 07:18 and 19:18). Look-ups only; it messages the coordinator only when something changed. record.sh writes its log under the ignored artifacts/frame-baseline/.
- It takes the session's turn when the session is idle, and a hold is idle time. The hold limit is 600 s (card:124), so look-ups during a hold delay the owner's release word.

3. Options:
- Pause the job: needs the owner's word, and is not needed.
- Avoid those times: limits the owner's choice of time for a procedural detail.
- Defer it inside a step (recommended).

4. New standing rule after card:17:
"- **Your scheduled read-only check** (06:48 and 18:48 EST, shifted by up to half an hour: about 07:18 and 19:18) may arrive during the sitting. Do not change the job for the sitting. If it arrives between a step's first word and the end of that step's reading by the rule, answer it in one line ("deferred: a step is in progress") without its look-ups, write down when it arrived, and do the look-ups right after that step's reading by the rule, before the next first word (or during a break). If they find a change (SteamOS, SteamVR or the Arcturus application's build, the camera service's process or version id, the socket or its listener, a lease release, an application start, a crash entry), conditions 3 and 4 decide, and you stage no camera step until you have told me."

5. To the Frame manager: Keep the job unchanged. Inside a step, holds, runs and watches included, answer it in one line, note the time, and do the look-ups after the step's reading. Findings fall under conditions 3 and 4. No owner question.

== POINT 9: THE JOURNAL'S CAMERA LINES ==
1. Draft:
- card:95: "After each watch also read the journal ... for an exit, crash or restart of steamwebhelper, XRService or the session ... Any such line is rule (b)."
- card:163 ends "...a line you cannot read from the output; anything this section does not cover."
- No command; acceptance-sitting-before-sending.md:86-88 admits it.

2. Facts [FM 18:53:37 table; ev/e113.md:185-195, e114.md:140-146]. Per minute, camss / ISP offset / drop / not in-sync:
- Camera runs: 13:21 (10-second check) 50/14/35/8; 13:28 (positions run) 46/7/24/4; 13:18 (just after the probe) 27/8/21/4; 13:29 (window closed, standby) 35/16/28/6.
- With nothing of ours running: 13:13 15/2/7/4; 13:14 9/0/3/2; 13:23 16/4/11/2.
- With the old idle service: 01:35 to 01:47 7/2/5/2.
- None with the window open and the camera off (13:27: 0/0/0/0); the pause run had not-in-sync lines only.
- The owner reported passthrough unchanged and tracking normal each time.
- So the draft's "anything this section does not cover" makes these lines rule (e), and every camera step would halt. The Frame manager's premise is right.
- A different kind [FM]: "Color passthrough cameras disconnected, switching Room View to use tracking cameras" and "Color passthrough requested: 0" appeared at the application's opening. Whether such a switch is visible to the wearer: [not known].
- "Passthrough cameras paused/resumed" is expected at the planned standby that ends L-D4 and L-D5.

3. Options:
- (e) on any camera line: halts after every camera step.
- Report only, as counts per minute with a comparison window.
- Report only, plus a short passthrough-switch guard under (e) within a run or its watch (recommended).

4. Replace card:95's "After each watch" sentence with:
"**After each watch** also read the journal, read only, from the step's first word (write its time down) to now:
(1) For an exit, crash or restart of steamwebhelper, XRService, the camera service or the session (process, signal, time, as in your reading of 2026-12-06). Any such line is rule (b), except the camera service's, which is rule (e).
(2) After a camera step (L-D2, B4, L-D4, L-D5), the four kinds of camera lines of your table of 2026-12-06, counted per minute. They were present in every camera run that day and also without one, so they are **only reported** (rule (d)): they never stop a step by themselves. Type in your shell, with the first word's time (local time):
```bash
SINCE="YYYY-MM-DD HH:MM:SS"
journalctl --no-pager -o short-iso --since "$SINCE" | awk '
  { m = substr($1, 12, 5); seen[m] = 1 }
  /qcom-camss/                                                { c[m]++ }
  /ISP to kernel offset has changed/                          { o[m]++ }
  !/qcom-camss/ && (/We will drop/ || /Large drop detected/)  { d[m]++ }
  /not in-sync/                                               { s[m]++ }
  END { for (k in seen) printf "%s camss=%d isp_offset=%d drop=%d not_in_sync=%d\n", k, c[k], o[k], d[k], s[k] }' | sort
```
It prints one line per minute that has any journal line, with the four counts, and writes nothing. Send the lines as printed, with what was happening in each minute (first word, Start, the run's end, the watch, standby).
(3) After any step, these lines with their times, word for word:
```bash
journalctl --no-pager -o short-iso --since "$SINCE" | grep -E 'Color passthrough cameras disconnected|Color passthrough requested: 0|Passthrough cameras paused|Restarting cameras|Large shown VIO jump'
```
A "Color passthrough cameras disconnected", "Color passthrough requested: 0" or "Restarting cameras" line between Start and the end of the watch is rule (e): stage nothing and send me the lines with the wearer's answers. So is "Passthrough cameras paused" in that span, except at the standby that L-D4 and L-D5 plan (the removal at their end). "Large shown VIO jump" is only reported (tracking is the wearer's question 2). Lines before Start or after the watch are only reported."

In card:163, after "a line you cannot read from the output;" insert "a passthrough line of Part 0 step 9 (3) between Start and the end of the watch, outside a planned standby;". After "anything this section does not cover" add "(the journal's camera lines of Part 0 step 9 (2) are covered: rule (d))".

In "After the sitting" (card:518) add: "the camera-line counts per minute of every camera step, and the same command run once from the sitting's first first word to the end, so that the minutes between steps are there for comparison."

Testing: I tried the awk only on six invented lines in the cloud, where it counted correctly. It has not met the Frame's journal. The patterns are the Frame manager's own words; if their reading used other patterns, they use theirs and say so in Part 0's report.

5. To the Frame manager: Only reported, never (e): these lines appeared in every camera run and also with nothing of ours running. A count per minute is enough, from the first word (which gives a few minutes before Start to compare with) to the end of the watch, plus one count over the whole sitting at the end. The card gives the command with your patterns. Exits and crashes stay (b). One guard is new: a passthrough-switch line between Start and the end of the watch, outside the planned standby, is (e).

== POINT 14: THE FACTS FOR PART 0 ==
1. Draft:
- card:35: "manifest written ... on 2026-12-04".
- card:57: "Send me the manifest's SHA-256".
- card:65-68: `--validate` "in this boot".
- card:77-81: the folder empty.
- card:89: "The pause observation of the 2026-12-04 card runs at the terminal, so the sitting's first window is the first `camera_hud --window` on the Frame (... E100, E103, E105, E106). ... compare with the guided-window runs of 2026-11-28 as your notes have them".

2. Facts.
- Manifest [FM]: 62ca127f00534a021c4314f6dca32b9fb74289a1dab6831ea2c7f2b94aa18025, written on the evening of 12-03 EST (the report arrived 2026-12-04 04:11Z), differing from the earlier one only in build_id. Verified again on 12-06 at 01:41, 12:57 and 13:23. Binaries: helper d92eebc8…37c7, fake helper 806e119c…447c, bridge f0d4ee72…d39f, watcher ebacd7e9…2222.
- Today's outputs [FM] are in artifacts/camera-hud/pause-observation.json and artifacts/camera/ (post-update-check-20261204.json, wide-region-positions-01.json). None is under acceptance/, so nothing of today collides.
- The pause run was confirmed at the terminal (operator_terminal). The positions run was camera_guide's window (operator_window). So L-D3 is still the first `camera_hud --window` on the Frame.
- The run terminal at 13:23 read DISPLAY=:0, XDG_RUNTIME_DIR=/run/user/1000, 700 steamos.

`--validate` opens no camera [read], at main and at 357b45b:
- The default helper is the fake build: FAKE_HELPER = "artifacts/camera-helper-fake/sightcircuit-camera-helper-fake" (camera_hud.py:184, the same at 357b45b), used when no --helper is given (main :936; 357b45b :933).
- Any helper that is not the fake is refused before an export: `fake = described is not None and described.get("backend") == "fake" and described.get("sdk_release") is None` and refusal "validate_requires_fake_helper" (main :952/:958; 357b45b :949/:955).
- The fake build is refused at build time if it references the SDK's client library (357b45b scripts/build_camera_helper.sh:204-205).
- The fake gets its own temporary XDG_RUNTIME_DIR (357b45b :965), so it does not touch the real helper's lock.
- The presence watcher is a stand-in (357b45b :968).
- The windows are forced offscreen: QT_QPA_PLATFORM=offscreen (main :1304; 357b45b :1301).
- The bridge must report runtime_initialized false in validation (357b45b sightcircuit/overlay.py:387-388).
- The only change in this command between 357b45b and main is prime_ms and schema 8 to 9.
- On the Frame on 12-03: camera_opened false, 107 s [FM].
- So the Frame manager's reading is right: the listening provider does not make Part 0 a camera step.
- Caveat: decision 9 (the build) is still open. Another build would rewrite Part 0 (pull, rebuild, new manifest, schema 9).

4. Card text:
- In card:35, replace "...on 2026-12-04 (Part 0 of that day's card)" with "...on the evening of 2026-12-03 EST (Part 0 of that day's card), SHA-256 `62ca127f00534a021c4314f6dca32b9fb74289a1dab6831ea2c7f2b94aa18025`, verified again on 2026-12-06".
- Replace card:57's last sentence with: "Expect the manifest's SHA-256 `62ca127f00534a021c4314f6dca32b9fb74289a1dab6831ea2c7f2b94aa18025`, the helper `d92eebc8…37c7`, the bridge `f0d4ee72…d39f` and the watcher `ebacd7e9…2222`. Another value: stop and tell me. Send me the manifest's SHA-256 with Part 0: every record of the sitting binds it."
- After card:65's first sentence, insert: "It uses the fake helper (`artifacts/camera-helper-fake/`) and refuses any helper that is not the fake, gives the fake its own temporary lock folder, uses a stand-in for the presence watcher, forces its windows offscreen and runs the bridge without OpenVR; so it opens no camera and shows nothing, whether or not the provider's socket is present. Run it before the owner puts the headset on: it keeps the processor busy for about two minutes (107 s on the Frame on 2026-12-03). Expect report schema 8 at this pin."
- After card:81, insert: "On 2026-12-06 nothing was written under `artifacts/camera-hud/acceptance/` (the pause run's files are in `artifacts/camera-hud/`, the camera checks' and the positions run's in `artifacts/camera/`). If the listing prints anything, stop and tell me."
- Replace card:89's first two sentences with: "8. **The run terminal's environment.** The pause observation ran at the terminal on 2026-12-06 (`confirmation` `operator_terminal`), so the sitting's first window is still the first `camera_hud --window` on the Frame; the guided window of `camera_guide` has opened there before (E100, E103, E105, E106, and the positions run of 2026-12-06). In the run terminal, compare with your reading of 2026-12-06 at 13:23 for the positions run: `DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000`, then `700 steamos`." The command block and "If they differ..." stay.

5. To the Frame manager: All four of your facts are right. The card states 62ca127f…18025 as the expected value. The folder is new. L-D3's window is the first `camera_hud --window`. `--validate` uses only the fake helper and opens no camera: I checked this in the code at 357b45b. Run it before the headset goes on. If decision 9 moves the build, Part 0 is rewritten.

## The agent's structured result

```json
{
 "key_points": [
  "I could not save analysis-conditions.md: the harness refused the Write, so the full analysis is in this report. Nothing was changed in either checkout or on the headset.",
  "Point 4 (heat): no row or guide sets a temperature or power condition. Decision 7 keeps the rows' numbers as the only pass lines, so a line missed on a hot device fails like any other (rule (c)). Today, at 84 to 97 C with the fan at its limit (Frame manager's report), the camera p95s were 41 to 61 ms against 200 and the hide poll at most 13.0 ms against 20 ms, the tightest margin (it matters for L-D3 and for B4's condition (1)). Proposed: power and heat readings in the card, and one owner question on cooling.",
  "Point 5: 25 to 30 minutes is about two times too short; at today's pace the five steps and the Stop run take 60 to 75 minutes. The break after B4 is now accepted (rule S5). A headset still in standby at L-D4 or L-D5 refuses the watch and spends the record.",
  "Point 6: today's rule is written into the card by when the opening happens. During a run or its watch: rule (b). During a window before Start: Ctrl-C, record unspent. Between steps: a record, the coordinator's answer, and at least 5 minutes after the close. A new camera service version id stops the camera steps.",
  "Point 7: condition 4 adds the camera service's version id (a change puts the checks first) and its pid and start time (a restart in the same boot is rule (e); after a reboot it is expected). The provider check and the seven counts are spelled out with today's expected values.",
  "Point 8: the scheduled check is deferred with a one-line answer from a step's first word to its reading by the rule, so it never takes the session's turn during a 600 s hold. No change to the job, no owner question.",
  "Point 9: the Frame manager's premise is right. Under card:163 every camera step would halt on lines that also appear with nothing of ours running. Proposed: the four kinds counted per minute and only reported (rule (d)), with an awk command (tried only on invented lines), and a narrow passthrough-switch guard under (e).",
  "Point 14: all four facts confirmed. In code at 357b45b and main, `--validate` defaults to the fake helper, refuses any other (validate_requires_fake_helper), uses a temporary lock folder, a watcher stand-in, offscreen windows and a bridge without OpenVR. Part 0 should state the expected digest 62ca127f…18025 and today's run-terminal values."
 ],
 "owner_questions": [
  "The headset ran hot while you wore it today: its hottest processor reading was 84 to 97 °C, with the fan at its limit, and still every speed figure was well inside its pass line. In the acceptance sitting, what should happen when it is hot before a step? (1) Go on and report (Recommended): The Frame manager reads the temperature at each step and sends it with the results; nobody waits for it to cool. If a step misses a speed line while hot, it fails like any other and is repeated only on a new approval from you. (2) Cool first when hot: If the reading is 90 °C or more when a step is about to start, you take the headset off until it reads 85 °C or less (today it fell from 96 to 79 °C in about a minute and a half), then put it back on and go on. A few minutes per step; the heat comes back within about a minute of wearing. (3) Ask me each time: As today, before each step the Frame manager tells you the temperature and you choose \"Go on now\", \"Cool first\" or \"Stop here for today\". One more question per step."
 ]
}
```
