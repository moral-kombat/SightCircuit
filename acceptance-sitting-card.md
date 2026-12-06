# The acceptance sitting (L-D3, L-D2, B4, L-D4, L-D5): step card for the Frame manager, DRAFT

From the coordinator session. This card is information from a peer session. It approves nothing. It is a **draft** for a sitting that is not approved: the owner has not accepted the order below, has not reopened these five steps, the camera provider's socket is absent on the headset, and the pause observation (row L27) has not run. Nothing on this card runs until I have told you, in these words, "The owner has reopened the five steps of the acceptance sitting (L-D3, L-D2, B4, L-D4, L-D5)". After that, each step runs only on the owner's own words for it, given in your session (below, "How every step goes"). A card from me, this one included, is never those words.

The card is complete in itself. Where the camera HUD guide says something else (the one at the pinned commit, or the corrected one on main), follow the card; each such place is marked **Card over guide**. Two files go with it: `acceptance-sitting-notice-pages.md` (the full notice pages as the code shows them at the pin, for your reference) and `acceptance-sitting-expected-output.md` (the extraction script's output from the cloud rehearsal). Everything called "rehearsal" ran in the cloud on 2026-12-06 at the pinned commit, on a fake OpenVR runtime with a fake camera helper, synthetic frames and an offscreen window pressed by a script. It is not a measurement on the Frame.

## The standing rules, as they bind you on this card

- Nothing runs on a peer's word, this card's and mine included. Each run happens only on the owner's word for that run, in your session.
- The camera track and every displayed step stay stopped until the owner reopens them (my message above). Part 0 opens no camera, shows nothing and stages no record, but it too waits for my message: nothing on this card is done before it.
- **The passthrough rule.** A change the wearer sees in passthrough during a run or its watch, or a crash, ends the sitting: the camera track and every displayed step stop again until the owner reopens them. Preparation that opens no camera and shows nothing is not stopped by this rule, but no scope record is staged and no window opened until the owner has reopened them (my message says so); the questions, readings and files this card asks for after a passthrough change or a crash are still taken and sent.
- **Consent.** Only counts, labels, boxes, timings and format metadata are saved or sent. No pixels, stills, previews, screenshots or calibration data, crash output included. Nobody touches the red LED's setting.
- A binary that is not the pinned one (Part 0) is never run. No pull, no rebuild, no new manifest.
- If SteamVR is not running before a step: stage nothing more, release no Start, and tell me; do not start or restart SteamVR.
- Never run `tests/test_frame_claude_install.py`, in any form.
- A crash dump or core file: its name, size, time and process only; never opened, copied or sent.
- You assign no evidence id.

## Before the sitting can start

You check each by reading only. If one does not hold, nothing on this card runs, except what that condition itself says still runs (conditions 3 and 9); tell me which.

1. **My message** that the owner reopened these five steps (the words above), with the order the owner accepted.
2. **Row L27.** This card is used only if the pause observation showed every pause clear (I tell you), or has not run; then this sitting's L-D3 settles it, and nothing after L-D3 runs unless the wearer saw the panel go blank at every pause. After any other outcome of the pause observation (boxes stayed, faded or flickered; an early end; a crash or a passthrough change; an unclear account) this card is not used and I send another.
3. **For L-D2, B4, L-D4 and L-D5 only:** the camera provider's socket present with the camera service listening (your usual read-only check), and the two camera checks (the probe's short run and the 10-second recognition check) done on the platform as it is, with the results I named. Without these only L-D3 runs and the camera steps move to a later sitting.
4. **The platform unchanged** since those checks (SteamOS build, SteamVR package, the Arcturus application's build, Mesa). After a change the checks come first, on a card of their own.
5. **The region.** `REGION=0.07,0.33,0.93,0.97` with rotation 90 is **provisional**: I confirm or replace it before the sitting and say in my message which run it rests on; the blocks below change with it.
6. **The script's digest** for Part 0 step 7, from me.
7. **Decision 11** (the record rows L-D4 and G10 name for the box going): until my message says how it was answered, L-D4's `frame_expired` clause is read under rule (e) (Step 4). If my message says how the clause is read, that wait falls away.
8. **Rule (c).** Whether the owner accepted route step 6's rule that a failed step stops only the steps that depend on it: my message says so or not (rule (c) below reads it).
9. **Decision 12** (which of the solver's two solutions rows L-D4 and L-D5 name). This card stages L-D4 and L-D5 from the solve's `given` solution, and the canary looks through the same region; that is the documented procedure, option (a) of decision 12. If my message does not say that the owner chose option (a), only L-D3 runs on this card: under option (b) the hand-over and the record check change, and the canary, which runs before B4, would look through another region than the displayed runs (decision 12); I send another card for the camera steps.

## Pinned revision: no pull, no rebuild

`main` at `357b45b67ee69d30ab491575d555455eddaaaf89`, **as built on the Frame on 2026-12-03** (helper `d92eebc8…37c7`, bridge `f0d4ee72…d39f`), with the manifest written from those binaries on 2026-12-04 (Part 0 of that day's card). The guide's rebuild step is not done for this sitting: the build of 2026-12-03 stands. **Card over guide:** the guide at the pin says the helper and the bridge must be rebuilt, because the helper then lacked camera export v3 and the bridge lacked `--fixed-hud`; the build of 2026-12-03 has both (the corrected guide says so), and the corrected guide rebuilds all three whenever the approved revision changes, which it has not. Criterion SV7 of the proposed Stable version 1 (not yet accepted by the owner; decision 1) asks every counted run to be on one commit and one manifest digest; whether they stay on 357b45b is decision 9, and this card assumes they do. If the tree is not clean at that commit, the manifest does not verify, or a binary's digest differs, stop and tell me.

## What the wearer needs ready

- Seated for L-D2 (its picture is opaque and covers the middle of the view); standing or seated for the others, with room to turn the head.
- The printed seed picture (Part 0 step 5) face down beside the seat, for L-D2. One bottle, about 7 cm wide and 22 cm tall, within reach, for B4, L-D4 and L-D5.
- No screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it, during any run.
- The G2 recovery procedure (E79, rehearsed by the owner on 2026-11-03) at hand. Nothing else changed between runs.

The owner wears the headset; "the wearer" below is the owner. Rehearsal: the five windows took about 11 minutes; with the notice pages, the stagings and the questions, plan on 25 to 30 minutes. A break is possible after B4 (as route step 6 proposes); each record is staged just before its step, so a break costs nothing.

## Part 0: preparation (no camera, nothing displayed)

After my reopening message, do Part 0 before the owner sits down and report it to me in one message. You need not wait for a separate answer to your Part 0 report; the first step still waits for everything under "Before the sitting can start" and then for the owner's word. If anything in Part 0 differs from what is expected, wait for me. Work in the checkout (`/home/steamos/sightcircuit` by your notes). Window commands go in the **run terminal** (the tmux pane outside your own service unit, as on 2026-12-03); staging, the release, the extraction and the readings go in **your shell**. Never close the run pane or send it Ctrl-Z during a run.

1. **State:** boot, OS build, SteamVR package, the Arcturus application's build, the usual counts and the `record.sh` baseline.
2. **The tree** clean at the pin; expect `357b45b67ee69d30ab491575d555455eddaaaf89`:

   ```bash
   test -z "$(git status --porcelain)" && git rev-parse HEAD
   ```

3. **The manifest and the binaries.** Expect `"status": "verified"`, `"differences": []` and `"exit_code": 0` in the verification's output (the block's own exit status is the last `sha256sum`'s and says nothing about the verification); the helper `d92eebc8…37c7`, the bridge `f0d4ee72…d39f`, the watcher as in the manifest of 2026-12-04. Send me the manifest's SHA-256: every record of the sitting binds it.

   ```bash
   .venv-replay/bin/python scripts/checkpoint_manifest.py --verify artifacts/camera-hud/checkpoint-manifest.json
   sha256sum artifacts/camera-hud/checkpoint-manifest.json
   sha256sum artifacts/camera-helper/sightcircuit-camera-helper artifacts/overlay-bridge/sightcircuit-overlay-bridge artifacts/presence-watcher/sightcircuit-presence-watcher
   ```

4. **`--validate` in this boot.** Expect `validated`, exit 0 (rehearsal: 109 s on four cloud CPUs; allow several minutes). If not, keep the report and run it once more; if only its `camera` part failed the first time and the second says `validated` (the cold start known at this pin), send me both and carry on; otherwise send both and stop.

   ```bash
   .venv-replay/bin/python scripts/camera_hud.py --validate
   ```

5. **The seed picture.** Expect `c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4`. Print it on paper (a public test picture, not camera data) and lay the print face down beside the seat.

   ```bash
   sha256sum .cache/sightcircuit/evaluation/darknet-horses.jpg
   ```

6. **The sitting's folder**, empty (expect no output; `artifacts/` is ignored, so the tree stays clean):

   ```bash
   mkdir -p artifacts/camera-hud/acceptance && ls -A artifacts/camera-hud/acceptance
   ```

7. **The extraction script.** Save `extract_sitting.py` (sent with this card) as `~/acceptance-sitting/extract_sitting.py`, outside the checkout. It reads files and prints; it writes nothing and imports only the standard library. Check it against the digest I send; expect `extract_sitting.py: OK` and `check exit 0` (anything else, such as `FAILED` or `no properly formatted checksum lines found` with `check exit 1`, and the script is not used: tell me):

   ```bash
   (cd ~/acceptance-sitting && echo "SCRIPT_SHA256_FROM_THE_COORDINATOR  extract_sitting.py" | sha256sum -c -); echo "check exit $?"
   ```

8. **The run terminal's environment.** The pause observation of the 2026-12-04 card runs at the terminal, so the sitting's first window is the first `camera_hud --window` on the Frame (the guided window of `camera_guide` has opened there before: E100, E103, E105, E106). In the run terminal, compare with the guided-window runs of 2026-11-28 as your notes have them (the evidence records the gamescope session, `DISPLAY=:0`, for the guided window of 2026-11-19, opened from a detached tmux session, and `XDG_RUNTIME_DIR=/run/user/1000`, mode 0700). If they differ, tell me before the first step.

   ```bash
   echo "DISPLAY=$DISPLAY XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR"; test -d "$XDG_RUNTIME_DIR" && stat -c '%a %U' "$XDG_RUNTIME_DIR"
   ```

9. **The process reading** (criterion SV7, proposed): now, before each run, and after each watch; its values are what the template's four pid fields ask for (vrserver and vrcompositor before the run and after the watch). Two lines expected: process id, start time, name. (In the cloud it printed nothing, exit 1: no SteamVR there.) **After each watch** also read the journal, read only, from the release time you wrote down to now, for an exit, crash or restart of steamwebhelper, XRService or the session (process, signal, time, as in your reading of 2026-12-06). Any such line is rule (b).

   ```bash
   ps -o pid=,lstart=,comm= -C vrserver,vrcompositor
   ```

### The sitting's file names

All in `artifacts/camera-hud/acceptance/`. Nothing is overwritten: the tools refuse an existing record, report or release path, and the solver's block below refuses an existing solve.

| Step | Record (`--out`, `--scope-record`) | Report (`--report`) | Camera report | Release (`--hold-start`) | `--approval` |
| --- | --- | --- | --- | --- | --- |
| L-D3 | `scope-L-D3.json` | `l-d3.json` | none | `l-d3.go` | `acceptance-sitting-L-D3` |
| L-D2 | `scope-L-D2.json` | `l-d2.json` | `l-d2-camera.json` | `l-d2.go` | `acceptance-sitting-L-D2` |
| B4 | `scope-B4.json` | `b4.json` | `b4-camera.json` | `b4.go` | `acceptance-sitting-B4` |
| L-D4 | `scope-L-D4.json` | `l-d4.json` | none | `l-d4.go` | `acceptance-sitting-L-D4` |
| L-D5 | `scope-L-D5.json` | `l-d5.json` | none | `l-d5.go` | `acceptance-sitting-L-D5` |

B4's solve is `b4-solve.json`. **A later attempt** of a step uses the same names with `-2` before the suffix (`l-d3-2.json`, `l-d3-2.go`, `l-d2-camera-2.json`, `b4-solve-2.json`), then `-3`, the next number not yet used, in every command and extraction line that names them. A new record for a step that has not yet run (an expired record) takes `scope-<STEP>-2.json` with the same `--approval acceptance-sitting-<STEP>`, staged on the owner's first word; only a repeat after a spent record (rule (f), a new approval) also takes `--approval acceptance-sitting-<STEP>-2`.

**What the tools print.** The staging tool prints the record it wrote, and a run prints its report on the run terminal; both show the alignment's five numbers. That is expected: they are format metadata, in the record and the report, sent to me with them. Never copy numbers from the screen by hand; the card's blocks read them from the saved solve.

## How every step goes

The same for all five; each step's section gives only what differs.

1. **The owner's first word: to go on to this step.** On it, take the process reading, type the step's staging block in your shell, then the step's window block in the run terminal. Staging and opening the window start nothing.
2. **The first window of the sitting.** If no window appears in the headset within 30 seconds of the command, press Ctrl-C once in the run terminal and tell me. Nothing was launched before Start: the run ends `cancelled`, `signal`, exit 130, its report written, `scope_record` null, so the record is unspent; the window closes at once, and in a camera step the camera report is written too (`error`, `camera_half_not_started`, the helper not launched; rehearsal at L-D2). Open no further window until I have answered; the next one then uses the `-2` report and release names, on the owner's two words.
3. **The window.** The wearer presses "Colour, stable" only if the room is in colour and steady ("Something else" ends it unstarted). Then the notice pages, which **the owner reads in the window**; you do not read them out unless the owner asks (the full texts are in the notice pages file). Each page must be scrolled to its end before Next or Start can come on.
4. **The Start hold.** On the last page the line under the text reads "Start is off until the Frame manager says go. Please wait". The hold runs at most **600 s from the window's opening**, the starting-state page included. If no release comes in that time, the window ends `error`, `start_hold_not_released`, nothing launched, the record unspent; a retry is the same record with the `-2` report and release names, only as under "A retry with the record unspent" (ask the owner first why, and whether they wish to go on), and again on the owner's two words.
5. **The owner's second word: to release.** Only when the owner, having read the notice pages in the window, tells you to release, type the step's release line in your shell and write down the time. A word given before the pages were read, at staging included, is not this word. The line then reads "The Frame manager has said go. You can start in N s"; Start comes on about 1.2 to 1.6 s after the release (the window looks for it about every 0.25 s) and at least 5 s after the last page appeared.
6. **The owner's click on Start** starts the run. Nothing on this card starts it for them.
7. **During the run** the page shows "Step <the step>", first "Starting the display. The questions appear when the headset shows something", then, from the first frame the headset shows, "The run is on.", with a Stop button, any questions that can be answered during the run and, in a step that has them, the screen's cues and place questions. The run page does not repeat the Stop instruction: the last notice page told the wearer "Press Stop at any passthrough change, any green input, or if you want to stop." For a passthrough change, or a Stop for any reason, see "A passthrough change, or a Stop" below.
8. **After the run** the window asks the step's questions, then the watch: "Look around. Is the view through the headset the same as before the run?" (30 s in every step; "Taking the headset off" pauses it; "Passthrough unchanged" is offered only after the count; "Something changed" asks "You said the passthrough picture changed." / "Is that right?" with "Yes, it changed" / "No, it did not"). Then "Result" and Close. If the window asks "The run could not confirm that the panel was taken down. Is it gone from the headset?", the wearer answers what they see (it can come after a helper end although the bridge retired cleanly); for "It is still there" see rule (b). If a camera window says "The run was interrupted. Please wait until the camera reader is certain to have ended", the wearer waits (up to about 45 s).
9. **The questions after Close.** Right after the wearer has pressed Close, ask these, one at a time, in these words, and write each answer word for word with its time, and beside it the field and what it records (for example `green_input` false). The field is in the device report template's `wearer_observations.every_step`; you do not fill the template in (I fill it from what you send): the field only fixes what each answer means. **Card over guide:** the guide at the pin has no questions after Close; these are the corrected guide's words, identical to its table ("What the Frame manager asks the wearer after Close"). This card departs from it in three places: you write down both answers when a question is asked again; a No to question 2 or a Yes to question 5 ends the sitting (rule (b), by my ruling); and you do not fill a copy of the template, and send what "Send me" lists.

   | # | The question | Field | What is recorded | What follows |
   | --- | --- | --- | --- | --- |
   | 1 | "During the run, apart from what the run itself showed, did the passthrough stay as it was (no freeze, black, grey, green, colour change or judder)?" | `passthrough_unchanged_during_the_run` | true for Yes, false for No | a No is a passthrough change: rule (b) |
   | 2 | "During the run and the watch after it, did tracking stay normal?" | `tracking_normal_during_and_after` | true for Yes, false for No | a No: rule (b) (the reason is under rule (b)) |
   | 3 | "Did the Arcturus input itself turn green at any time (the boxes' green outlines do not count)?" | `green_input` | true for Yes (it turned green), false for No | a Yes is a passthrough change and aborts: rule (b) |
   | 4 | "Did you see the white service light on the headset?" (asked only after a step with a camera run: L-D2, B4, L-D4, L-D5) | `white_service_led_seen` | true for Yes, false for No | nothing; noted |
   | 5 | "After the run ended, did anything the run showed stay in view?" | `nothing_seen_after_the_run_ended` | **false for a Yes** (something stayed), true for a No | a Yes: rule (b); tell me what was seen and whether it is still there; if it is still there the wearer takes the headset off |

   Not read to the wearer: questions 1 and 3 are about the passthrough picture itself (the Arcturus input). What the run shows does not count: the boxes, whose outlines are green, and at L-D2 the canary's picture, which covers the middle of the view. If an answer is about those only, tell the wearer that what the run showed does not count, ask the question again in the same words, and write down both answers word for word with their times; the field records the second. Question 4: the light is expected to be lit only while the camera reader is active; "No" or "I could not see it" is written as given; after L-D3 it is not asked and its field stays null. The red LED: nothing is asked; it is a code property, not a wearer observation (the work order). The window's watch answer is `passthrough_unchanged_for_the_watch` (`window.watch.answer`: `unchanged` is true, `changed` is false).
10. **The process reading** again and the journal reading (Part 0 step 9), then the step's **extraction line**, then **the rule between steps** (next section) before anything else is staged or asked.
11. **Send me** after each step: the extraction's whole output (it prints each file's size and SHA-256); the answers after Close word for word with the questions, times, fields and what each records; the answer to the watch question asked after a signal, if one was asked; the readings before and after; the times of the release, of Start as the owner gives it, and of Close; anything the wearer said unprompted; for every refused or cancelled attempt, its files' extraction. **Card over guide:** the corrected guide's "What to send back, per step" asks for the report files themselves and a filled-in copy of the device report template per step; on this card you send the above and I fill the template; every file stays in the sitting's folder, and you send a report file itself when I ask.

## The rule between steps

The window's result page and the exit code do not show a wearer's No or a "changed" watch: in rehearsal both read as a clean run. So after every attempt you read the extraction's section A and the step's "Read by the rule" list, and apply this. Where (b) holds it governs, whatever else also applies. Where (e) holds, stage nothing more until I have answered, whatever (c) allows. **This reading is for the stop rule only; whether a row is met is the owner's to accept, afterwards.**

**(a) Which attempts it applies to.** Every attempt except these, which go to "A refusal, a retry, a spent record": Cancel on a notice page (`confirmation_declined`); the hold run out (`start_hold_not_released`); Ctrl-C before Start (`cancelled`, `signal`, `scope_record` null); a refusal at Start whose `command.refusal` is a `scope_…` name other than `scope_run_id_used`, with the record unspent. "Something else" at the starting state is (e). Every other attempt is read under this rule. One that shows `window.watch.state` `run_not_started` without being in that list (for example `window_worker_not_launched`), and any error end, is at least (e).

**(b) The sitting ends** (stage nothing more, restart nothing, tell me at once). For a passthrough change or a crash this is the passthrough rule: the camera track and every displayed step stop until the owner reopens them. For the other cases below, except the owner asking to stop, it is my ruling on this card, and I put to the owner whether the passthrough rule's stop applies. **Card over guide:** the corrected guide ends the sitting only for a passthrough change or a crash; for the other cases it says stage nothing more and ask the coordinator, and it lists the end after a No to the blank as proposed in route step 6, not accepted. The cases:

- `window.watch.answer` `changed` with `window.watch.confirmed` true (read the answer: `window.watch.state` can still say `held`), or a passthrough change the wearer reports during a run or its watch, or a No to question 1 after Close;
- a Yes to question 3 (green input): a passthrough change by the rule's own list (decision 7 of the camera display work order, the passthrough rule, names green), and any green input aborts a run;
- a No to question 2 (tracking): it is recorded as given and sent; tracking is a condition of rows G9 and G10, and whether a row is met is the owner's. The sitting ends by my ruling on this card, and I put to the owner whether the passthrough rule's stop applies to it. If the passthrough or the tracking is still not normal, after this case or any other of (b), the owner follows the G2 recovery procedure (E79's steps only, with no SteamVR restart and no reboot); you write down each step with its time and restart nothing; recovery does not make the run a pass;
- a crash or a restart: vrserver, vrcompositor, the tracking service (XRService), Steam's web helper or the session dying or restarting, or a process id of vrserver or vrcompositor that differs after a run with no planned standby (see "A crash or a restart");
- `window.panel_gone` `no` (the wearer pressed "It is still there"): the wearer takes the headset off. The window would go on to its questions and watch, and nobody answers them. Once the headset is off, press Ctrl-C once in the run terminal. The report is then written at once, with `panel_gone` `no` kept and `window.watch.state` `watch_skipped` (rehearsal, a helper killed in L-D4, then "It is still there": the window went on to its questions page; one Ctrl-C there ended it at once, exit 1, `error`/`helper_exit_code`, `panel_gone` `no`, `watch.state` `watch_skipped`, the window's own questions `unanswered`, L-D4's removal question `not_asked` since the run ended before its removal cue, the record spent). Then ask the questions after Close; question 5 is already answered by "It is still there". Or a Yes to question 5 after Close, when the window has already closed: the wearer takes the headset off if it is still there;
- at L-D3, a No to "Did the panel go blank in each pause?" (`window.final_answers.blank_in_each_pause` `no`);
- the owner asking to stop.

**(c) The step failed** if any line of its "Read by the rule" list does not hold as the report shows it. Unless my message before the sitting says the owner accepted route step 6's rule, after a failed step stage nothing more and ask me. If it says so, the steps that depend on the failed one are not staged (B4 needs L-D2; L-D4 needs L-D3, L-D2 and B4; L-D5 needs L-D4 and B4), and one that does not depend on it may still be offered, on the owner's words. Nothing after L-D3 runs unless its blank-in-each-pause answer is `yes` (Step 1).

**(d) Only reported:** the speed figures of criterion SV9 beyond the rows' own lines, the paced retirement's settles, a solver caution, `complete: false` on L-D2 with the lines of its list met, and anything the rows do not name. None of these stops anything.

**(e) Stage nothing and ask me:** a `window.watch.state` other than `held` after an attempt read under this rule; "Something else" at a starting state; a helper, watcher, bridge or worker death or any `error` end of a run (a helper killed in mid-run is this, not a crash under (b), unless (b) also holds); a vrserver or vrcompositor process id that changed after only the planned standby of L-D4 or L-D5 (criterion SV7: it is put to the owner); L-D4's `frame_expired` clause until decision 11 is answered (Step 4); a line you cannot read from the output; anything this section does not cover.

**(f) Repeats.** No repeat of L-D3 in this sitting after a No to the blank. Any other repeat of a step that started is a new approval under a new record (`-2` names, `--approval acceptance-sitting-<STEP>-2`), offered to the owner only after I have answered. At L-D4, a centre place answer `off`, or the answer "off" to the question after Close, is noted, not judged (row L-D4), and L-D5 is not staged: tell me and wait for my answer, whatever my message said about route step 6. Route step 6 proposes that B4 is then repeated first (a new approval, a new record) and that L-D5 waits; the owner had not accepted it when this card was written. A centre answer `no_box` is not this case: send it with the step's files; the step is read by its list as written (the list's line on the box is `boxed_and_named`).

## Step 1: L-D3, the synthetic boxes (rows L-D3 and G9; no camera)

Five named boxes at 5 updates a second for 90 s, with three pauses of 3 s in which the panel must go blank. With row L27 open, this run settles it (criterion SV1 of the proposed Stable version 1: the row closes in the evidence pull request on the wearer's recorded answers); you only send them. **Watch 30 s** (E110 is not counted as a clean run of this step).

Staging, in your shell (expect `"status": "written"`, `"step": "L-D3"`, `"max_seconds": 120`, exit 0; the record is valid 60 minutes):

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D3 \
  --layout head-fixed-box-panel-v1 \
  --approval acceptance-sitting-L-D3 --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/acceptance/scope-L-D3.json
```

The window, in the run terminal:

```bash
.venv-replay/bin/python scripts/camera_hud.py --synthetic-boxes --allow-hud-output \
  --scope-record artifacts/camera-hud/acceptance/scope-L-D3.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 90 --stops 3 --stop-seconds 3 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/acceptance/l-d3.go \
  --report artifacts/camera-hud/acceptance/l-d3.json
```

The release, in your shell, only on the owner's word to release:

```bash
touch artifacts/camera-hud/acceptance/l-d3.go
```

**The notice: one page.** It begins "camera_hud --synthetic-boxes: shows five named boxes on a transparent panel in the middle of the view in the headset, for the bounds shown below." and ends with "Bounds: 90 seconds, 5 updates a second, no camera."

**The window's questions.** From the first presented frame two can be answered during the run, and all four are asked after it: "Is the largest box, wider than tall, at the top left?" (`right_way_up`); "Can you see the room between and inside the boxes?" (`see_through`); "After the first pause, did the centre box's counter go up?" (`counter_advances`); "Did the panel go blank in each pause?" (`blank_in_each_pause`); each Yes / No, under `window.final_answers`. **The blank answer:** `yes`, the sitting goes on; `no`, rule (b); anything else (not asked, absent, or a `yes` from a run that ended early): nothing after L-D3 is staged, rule (e).

The extraction, in your shell (a later attempt: its `-2` name):

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/l-d3.json
```

**Read by the rule (L-D3):** `status` `completed`, `reason` `schedule`; `updates.acknowledged_presented` at least 375, `config.tile_px` 512,512; `stops.reached` 3, `stops.expired` 3, `frame_expired.count` 3; G9's "nothing displayed past its deadline": at every stop event `hide_called_within_poll`, `hide_returned_within_allowance`, `hide_ok` and `settled_within_allowance` true, with `stops.within_bound` true; `api_visible_after_hide` and `updates.expired_before_send` are sent beside them, not judged (on the Frame a hide takes effect asynchronously, so a good run can show `api_visible_after_hide` true); `cleanup.ok` true; the four answers `yes`; `window.watch.state` `held` and `window.watch.answer` `unchanged`.

**Rehearsal:** exit 0, `completed`/`schedule`, `complete` true, 405 requested and presented, 3 stops within bound, every line above as listed (`api_visible_after_hide` false at each stop, `updates.expired_before_send` 0); the window showed "The run ended on its bound. The display was taken down." Speed (SV9, reported): each stop's `hide_returned_after_deadline_ms`.

**Ends of its own:** `error`, `overlay_visible_after_hide`, exit 1, about 1.3 s into a pause (the hide is due 1 s after the last update, and the runtime did not confirm it within 250 ms of the hide's return): a result, not to be repeated; the record is spent. Bridge errors (`overlay_bridge_failed`, `overlay_bridge_ended`, `overlay_client_failed`): spent. Both are rule (e).

## Step 2: L-D2, the canary (rows L-D2 and G8; a camera run beside the picture, nothing camera-derived displayed)

The public picture of horses at the box panel's place and size for 130 s at 5 updates a second, with a 30-second camera run without display beside it, through the region the displayed runs use. B4 depends on it. Like every camera step on this card, it runs only if condition 9 holds (decision 12, option (a)). **Watch 30 s.** **Card over guide:** the guide at the pin gives the canary the first-light region 0.19,0.33,0.83,0.97 "until B4 has set the camera steps' region"; the documented procedure gives B4 its region as an input and row L-D2 asks for the region the displayed runs use, so the canary uses the sitting's one region (the corrected guide says the same).

Before the release, ask the owner "Is any screen showing the Frame's desktop, the window or the SteamVR mirror where the cameras can see it?" and note the answer (`operator_observations.no_screen_showing_the_frames_output_in_the_cameras_view`; G8's last clause is recorded by no run). Ask the same before each camera step's release. If the answer is Yes, do not release: tell the owner, and release only when the owner says that screen is out of the cameras' view or off and tells you to release; write down both answers with their times.

Staging (expect `written`, `L-D2`, `max_seconds` 180):

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D2 \
  --layout head-fixed-box-panel-v1 \
  --approval acceptance-sitting-L-D2 --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/acceptance/scope-L-D2.json
```

The window (the wearer seated, the print face down beside them; before it opens the window runs the helper's `--describe` once, offline, and nothing else):

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --synthetic-picture --allow-hud-output \
  --scope-record artifacts/camera-hud/acceptance/scope-L-D2.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 130 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/acceptance/l-d2.go \
  --report artifacts/camera-hud/acceptance/l-d2.json \
  --allow-camera-input --camera-report artifacts/camera-hud/acceptance/l-d2-camera.json \
  --camera-region "$REGION" --camera-rotation 90
```

The release, in your shell, only on the owner's word to release:

```bash
touch artifacts/camera-hud/acceptance/l-d2.go
```

**The notice: two pages.** Page 1, the helper's export notice, begins "sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them." Page 2, the picture's, begins "camera_hud --synthetic-picture: shows a public test picture on a panel in the middle of the view in the headset, for the bounds shown below, and the picture is gone about a second after its updates stop, at the end or in any scheduled pause." Both end with "Bounds of this run: 130 seconds, 5 updates a second, picture darknet-horses, 0 scheduled pauses. Bounds of the camera run beside it, without display: 150 frames, 30 seconds, 5 frames a second, cameras 0."

**The run:** the screen asks first for hands down, looking at the picture (about 14 s), then to hold the printed copy up so that it covers the headset's picture (about 10 s); the picture stays until 130 s. Stop only for a reason to stop: a display cut short does not reach 600 updates. **The window's questions:** "Was the picture of horses solid, hiding the room behind it?" (`picture_solid`); "Did you hold the printed picture up when the screen asked?" (`print_held`). The watch is also copied into the camera report (`guide.observations.passthrough_after`).

The extraction (a later attempt: `l-d2-2.json l-d2-camera-2.json`):

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/l-d2.json artifacts/camera-hud/acceptance/l-d2-camera.json
```

**Read by the rule (L-D2):** display report `status` `completed`, `reason` `schedule`; `updates.acknowledged_presented` at least 600, `updates.acknowledged_refused` 0, `updates.unacknowledged` 0; `window.paired.canary.label_frames_panel_only` 0 and `window.paired.canary.label_frames_print` at least 1 (`print_detected` true); `picture_solid` and `print_held` `yes`; display `cleanup.ok` true; camera report `status` `recognized`, `cleanup_ok` true, `inference_ms.p95` at most 200; the lines "all 2 files given were read = true" and "camera report named by l-d2.json is among the files given = true"; watch `held`/`unchanged`. `complete: false` with exit 1 and these lines met is only reported (the owner's reading of 2026-12-03).

**Rehearsal:** display `completed`/`schedule`, exit 0, `complete` true, 650 requested and presented; camera report `recognized`, `exit_code` 0, 150 of 150 frames, `helper_end.reason` `max_frames`; the result page's canary line "Picture only: 0 of 71 camera frames had a horse. Print held: 0 of 79. Outside the picture's time: 0." On the fake frames `label_frames_print` was 0, so the rehearsal does not meet the print line: there is no horse in synthetic frames. That is not a Frame expectation.

**Ends of its own:** `cancelled`, `camera_half_ended`, exit 1: the camera half failed or refused and the picture was taken down; the camera report says why; spent; rule (e). Bridge errors as in L-D3. Both reports are written in every case.

## Step 3: B4, the alignment targets (a camera run beside the targets; nothing camera-derived displayed)

B4's six pass conditions (the owner, 2026-12-02): (1) the targets' run complete; (2) the camera run beside it recognized with a clean helper end and the watch never lost; (3) the wearer's Yes to holding the bottle in each box; (4) passthrough unchanged through the watch; (5) the solver's result solved and for a scope record (a caution is reported, not a failure); (6) otherwise B4 is repeated under a new approval. It needs L-D2. **Watch 30 s.**

Staging (expect `written`, `B4`, `max_seconds` 120):

```bash
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step B4 \
  --layout head-fixed-box-panel-v1 \
  --approval acceptance-sitting-B4 --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/acceptance/scope-B4.json
```

The window:

```bash
REGION=0.07,0.33,0.93,0.97
.venv-replay/bin/python scripts/camera_hud.py --synthetic-targets --allow-hud-output \
  --scope-record artifacts/camera-hud/acceptance/scope-B4.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --seconds 110 --dwell-seconds 4 --stop-seconds 3 \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/acceptance/b4.go \
  --report artifacts/camera-hud/acceptance/b4.json \
  --allow-camera-input --camera-report artifacts/camera-hud/acceptance/b4-camera.json \
  --camera-region "$REGION" --camera-rotation 90
```

The release, in your shell, only on the owner's word to release:

```bash
touch artifacts/camera-hud/acceptance/b4.go
```

**The notice: two pages.** Page 1, the export notice, begins as in L-D2. Page 2 begins "camera_hud --synthetic-targets: shows one target box at a time on a transparent panel in the middle of the view in the headset, for the bounds shown below: centre, left, right, up, down, a few seconds each, then again after a pause in which the panel must go blank within about a second." Both end with "Bounds of this run: 110 seconds, 5 updates a second. Bounds of the camera run beside it, without display: 150 frames, 30 seconds, 5 frames a second, cameras 0."

**The run:** a box at five places in turn; the wearer holds the bottle inside each, nearer or farther until it just fills it from top to bottom, and keeps holding until the boxes stop. **The window's question:** "Did you hold the bottle inside each box, filling it from top to bottom?" (`held_in_each_box`). The result page adds the camera run's line and the window's own solve (rehearsal: "Alignment: refused (target_right_too_few_frames, target_down_too_few_frames)", since the fake frames hold no bottle). **Card over guide:** the guide (at the pin and on main) has the Frame manager copy the solve's `given` values into the commands; on this card nobody types them: when solved, the result page shows "For the L-D4 record: --region ... --alignment ...", and the hand-over reads the values from the saved solve.

### After B4: the solver first, then the extraction

The solver, in your shell (offline: it reads the two files and opens nothing). The block refuses to run if the solve's name is taken; a later B4 uses `b4-2.json`, `b4-camera-2.json` and `SOLVE=...b4-solve-2.json`:

```bash
REGION=0.07,0.33,0.93,0.97
SOLVE=artifacts/camera-hud/acceptance/b4-solve.json
if test -e "$SOLVE"; then echo "exists, the solver did not run: $SOLVE"; else
  (set -o noclobber; .venv-replay/bin/python scripts/camera_hud.py --solve-alignment \
    artifacts/camera-hud/acceptance/b4.json artifacts/camera-hud/acceptance/b4-camera.json \
    --region "$REGION" --rotation 90 > "$SOLVE"); echo "solver exit $?"
fi
```

"exists, the solver did not run" (or bash's "cannot overwrite existing file") means the name is taken and no solve was written: stop and ask me; that is not a refused solve. Otherwise `solver exit 0` with a solved result, `solver exit 1` with a refused one (rehearsal, on the real fake-frame report: exit 1, `"status": "refused"`, `"refusals": ["target_right_too_few_frames", "target_down_too_few_frames"]`, `"for_scope_record": false`, `"given": null`).

The extraction (a later attempt: its `-2` names):

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/b4.json artifacts/camera-hud/acceptance/b4-camera.json artifacts/camera-hud/acceptance/b4-solve.json
```

**Read by the rule (B4), its six conditions:** (1) display report `complete` true, `stops.within_bound` true, `cleanup.bridge_ok` true; (2) camera report `status` `recognized`, `cleanup_ok` true, `presence_watch.armed` true, `presence_watch.refusal` null, `presence_watch.cleanup_ok` true, `presence_watch.lost` null, and `presence_watch.state_known` not `false` (it prints `<absent>` in a clean run). **Card over guide:** the guide at the pin asks for `state_known` true, a key a clean run never writes (the corrected guide agrees with this card); (3) `held_in_each_box` `yes`; (4) watch `held`/`unchanged`; (5) the solve's `status` `solved` and `for_scope_record` true (a `caution` is sent, not a failure; the window's own solve, `window.paired.alignment.status`, is printed by the extraction under "B. step B4 (its six pass conditions), the display report", line (5): if it is not the solve's `status`, rule (e)); and the lines "all 3 files given were read", "camera report named by b4.json", "b4-solve.json inputs.display" and "inputs.recognition ... is among the files given", each `= true` (the solver itself does not compare its camera file with the one the display report names). (6) Otherwise B4 failed: L-D4 and L-D5 are not staged.

**Rehearsal:** display `completed`/`schedule`, exit 0, `complete` true, 480 requested and presented, 4 stops within bound; camera report `recognized`, 150 of 150 frames; the solver block printed `solver exit 1`, and typed again `exists, the solver did not run: artifacts/camera-hud/acceptance/b4-solve.json`; the extraction's four lines true. Condition (5) not met (the refused solve above). The solved hand-over below was shown only on a copy of the camera report rewritten in the cloud with the review's doctor script so that a bottle sits at each target: **not device data**, its numbers never to be used.

### The B4 hand-over to L-D4 and L-D5

Type this block **in your shell and in the run terminal**, after B4's reading by the rule found no failed line (whether B4 is met is the owner's). It reads B4's alignment and region from the saved solve (its `given` values); the reader prints nothing and exits non-zero unless the solve's `status` is `solved` and `for_scope_record` is true; the third line compares the card's `REGION` with the solve's and checks the rotation 90. A later B4: `SOLVE=artifacts/camera-hud/acceptance/b4-solve-2.json`. After a new shell, type it again.

```bash
SOLVE=artifacts/camera-hud/acceptance/b4-solve.json
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=$(.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py --given alignment "$SOLVE") &&
SOLVE_REGION=$(.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py --given region "$SOLVE") &&
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py --same-region "$SOLVE" "$REGION" &&
echo "hand-over set" || { ALIGNMENT=; SOLVE_REGION=; echo "hand-over NOT set: stage nothing, ask the coordinator"; }
```

Expect `REGION equals given.region = true; given.rotation is 90 = true` and `hand-over set`. Then check, in both shells, before each use:

```bash
printf 'SOLVE=%s region_numbers=%s alignment_numbers=%s check=%s\n' "$SOLVE" "$(printf '%s' "$SOLVE_REGION" | tr ',' '\n' | grep -c .)" "$(printf '%s' "$ALIGNMENT" | tr ',' '\n' | grep -c .)" "$(printf '%s|%s' "$SOLVE_REGION" "$ALIGNMENT" | sha256sum | cut -c1-16)"
```

Both shells must print the same line, with `region_numbers=4` and `alignment_numbers=5` and the same `check=`. A 0 means the hand-over is not set in that shell: stage nothing. The L-D4 and L-D5 blocks start with `test -n` on both values, so with an empty value they run nothing and print nothing. (Rehearsal: on the real refused solve, `hand-over NOT set` and `region_numbers=0 alignment_numbers=0` in both shells; the guarded L-D4 staging and window then printed nothing, exit 1, and wrote nothing. On the doctored solve, `hand-over set` and the same line with 4 and 5 and the same `check=` in both shells; a shell in which the block had not been typed printed `SOLVE= region_numbers=0 alignment_numbers=0`. With the doctored solve the record check printed one false line, `b4-solve-DOCTORED.json inputs.recognition is among the files given = false`, as it should: the doctored camera copy is not the camera report `b4.json` names. On the Frame there is no doctored file and every line must be true.)

## Step 4: L-D4, the first camera boxes (at most 40 s)

The bottle boxed and named; the box gone within about 2 s of each turn-away; on removal the run ends `presence_ended`, the panel hidden within 250 ms of SteamVR's signal or already blank at it; where the box sits noted, not judged; p95s within 200 ms. The first presence stop on the displayed path (SV5). It needs L-D3, L-D2 and B4. **Watch 30 s.**

Staging, in your shell, after the printf check (expect `written`, `L-D4`, `max_seconds` 40, `presence_watch` true, `rotation` 90):

```bash
test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D4 \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region "$SOLVE_REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --approval acceptance-sitting-L-D4 --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/acceptance/scope-L-D4.json
```

The record against the solve, in your shell (nothing in the code binds a record to a solve, so this check is yours). After a repeat of B4, its `-2` files and `SOLVE`; a later L-D4 record, `scope-L-D4-2.json`:

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/b4.json artifacts/camera-hud/acceptance/b4-camera.json "$SOLVE" artifacts/camera-hud/acceptance/scope-L-D4.json
```

In its last section, "== across the files given", these lines must be there, each `= true`: "all 4 files given were read"; "camera report named by b4.json is among the files given"; "b4-solve.json inputs.display is among the files given"; "b4-solve.json inputs.recognition is among the files given"; "scope-L-D4.json alignment equals b4-solve.json given.alignment"; the same for `region` and for `rotation`; and the SV7 line (later attempts: their `-2` names). A file printed as unreadable, or a line missing, false or "not checked": stage nothing more and ask me.

The window, in the run terminal, after the printf check there:

```bash
test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/acceptance/scope-L-D4.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D4 --seconds 40 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$SOLVE_REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/acceptance/l-d4.go \
  --report artifacts/camera-hud/acceptance/l-d4.json
```

The release, in your shell, only on the owner's word to release:

```bash
touch artifacts/camera-hud/acceptance/l-d4.go
```

A run whose region, rotation or alignment differs from its record is refused at Start (`scope_region_mismatch`, `scope_rotation_mismatch` or `scope_alignment_mismatch` in `command.refusal`), the record unspent.

**The notice: two pages.** Page 1, the export notice, begins as in L-D2 and ends "Bounds: 200 frames, 40 seconds, 5 frames a second, cameras 0." Page 2 begins "camera_hud: draws a box with a name around each detected object, on a transparent panel in the middle of the view in the headset, for the bounds shown below." and ends with the same bounds line.

**The run's cues**, from the first frame: 0 s "Hold the bottle in front of you, about half a metre away" (about 2 s later the place question: "On the bottle" / "Touching it" / "Off it" / "No box", `box_on_bottle_1_centre`); 5 s "Turn your head away from the bottle"; 8 s "Turn back to the bottle"; 10 s "Turn your head away again"; 13 s back; 15 s "Turn your head away a third time"; 18 s back; 20 s "Take the headset off now, and put it back on when you are ready". SteamVR's standby signal (5 to 8 s after removal) ends the run. **The window's questions:** "Was the bottle boxed and named while you held it?" (`boxed_and_named`); "Each time you turned away, was the box gone within about 2 seconds?" (`gone_on_turn_away`); "When you put the headset back on, was the panel blank?" (`panel_gone_after_removal`). The watch page first says "The run asked you to take the headset off. Put it back on, then press Headset back on"; the 30 s count starts from that press. **After Close**, besides the five questions, ask: "Where did the box sit relative to the bottle: on it, touching it, or off it?" (`l_d4_first_boxes.where_the_box_sat_relative_to_the_bottle`, noted, not judged).

The extraction (a later attempt: `l-d4-2.json`):

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/l-d4.json
```

**Read by the rule (L-D4):** `status` `presence_ended`, `reason` `standby` (an end on the 40 s bound, `completed`/`output_bound` with `presence_watch.ended_run` false, has not shown the removal condition: **L-D4 failed**, although the removal question is still asked, its cue being at 20 s); `presence_watch.armed` true, `presence_watch.ended_run` true, and `presence_watch.bridge_hide_after_signal_ms` at most 250 or `end.tile_already_down` true; `timings.inference_ms.p95` and `timings.processing_ms.p95` at most 200 (the row's "p95s"; capture to display is reported); `cleanup.ok` true; `boxed_and_named`, `gone_on_turn_away` and `panel_gone_after_removal` `yes`; watch `held`/`unchanged` with `started_after` `headset_back_on`. If the helper's own end came first (`status` `presence_ended` with `presence_watch.ended_run` false and `presence_watch.bridge_hide_after_signal_ms` null), the hide's time is `end.bridge_hide_after_end_ms` (section B2 prints it): send it; the list above does not hold, so it is rule (c), and how the row reads such an end is the owner's. A centre place answer `off`, or the answer "off" to the question after Close: rule (f).

**The row's "and `frame_expired`" (decision 11).** Until my message before the sitting says how decision 11 was answered, the row's `frame_expired` clause is read under (e): after L-D4 send the script's turn-away lines and `frame_expired.count`, and stage L-D5 only after I have answered. (If the owner has ruled before the sitting, my message says how the clause is read and this wait falls away.) Why it cannot be read alone: a result with other rows replaces the tile; a result with no rows takes the tile down at once (a hide request goes to the bridge, and no frame is sent for it), and the last tile's deadline still runs, so at that deadline, at most a second after that tile's frame, the bridge writes `frame_expired` (outcome `hidden`, `already_not_visible` true) for a tile already down, unless a newer result with rows reached it first (E109 recorded six such lines on the Frame, each 650 to 670 ms after a take-down, as E110 reads it). The line is also written during an upload, when the shown tile's deadline or the new frame's passes before the upload returns (`replaced`, `expired_before_show`), and when frames stop. So its count neither shows nor rules out that the box went at a turn. The script's turn-away lines give, for each `out_of_view` mark, its time from the run's start, the end of the bottle's interval running at that time (if any) and how many ms after the mark it ended, and how many of the bottle's intervals overlap the span from the mark plus 2,000 ms to the next `in_view` mark (a 0 shows, if the bottle left view at or after the cue, that the bridge took the bottle's box down, or replaced it, within about 2 s of the cue and did not show it again before the return cue). In a run by window the marks are the window's cues (`source cue`), the times the screen told the wearer to turn, so the 2 s include the wearer's own turn. They are the times the bridge's calls returned, not what the headset showed, and a later end does not by itself show that the box was late. Send them, do not judge them.

**Rehearsal:** `presence_ended`/`standby`, exit 0, the standby scripted at 26 s; `presence_watch` armed, `ended_run` true; `end.tile_already_down` true with `bridge_hide_after_signal_ms` null in this rehearsal (false in the two before it): the list above reads either; `frame_expired.count` 0; cleanup all true; the result page "The run ended when the headset came off, as planned. The display was taken down." The fake frames' "bottle" comes and goes at random, so the rehearsal's turn-away figures mean nothing for the Frame. Speed (SV9, reported): capture to display p50/p95/max, inference and processing p95, input age max, Start to the first box (any label and the bottle).

**Ends of its own:** `completed`/`output_bound`, exit 0 (above); `error`, `helper_exit_code`, exit 1 (the window may ask the panel question although the bridge retired cleanly: the wearer answers what they see): rule (e); `presence_watch_lost` or `watcher_exited`, exit 1: rule (e); `presence_watch_not_armed` (`headset_in_standby_at_start`, `watcher_error:vrserver_not_running` or `headset_not_connected`), exit 1: spent, nothing shown, rule (e). After a run that ended on the planned standby, a changed vrserver or vrcompositor process id is rule (e).

## Step 5: L-D5, the 60-second acceptance (row G10; bound 100 s)

Row G10 from the headset window. It needs L-D4 and B4; nothing depends on it. **Watch 30 s.** Before the release, besides the screen question, tell the wearer: "Keep the bottle within one metre, about arm's length, whenever you hold it." After Close ask "Was the bottle within one metre of you, about arm's length, whenever you held it? Yes or no." and note the answer (G10's "within 1 m" is recorded by no run).

Staging, in your shell, after the printf check (expect `written`, `L-D5`, `max_seconds` 100, `presence_watch` true, `rotation` 90):

```bash
test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
.venv-replay/bin/python scripts/stage_scope_record.py --step L-D5 \
  --layout head-fixed-box-panel-v1 --presence-watch required \
  --region "$SOLVE_REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --approval acceptance-sitting-L-D5 --valid-minutes 60 \
  --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
  --out artifacts/camera-hud/acceptance/scope-L-D5.json
```

The record against the solve (the same seven lines and "all 4 files given were read", each `= true`, with `scope-L-D5.json`, as for L-D4; later attempts, their `-2` names):

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/b4.json artifacts/camera-hud/acceptance/b4-camera.json "$SOLVE" artifacts/camera-hud/acceptance/scope-L-D5.json
```

The window, in the run terminal, after the printf check there:

```bash
test -n "$SOLVE_REGION" && test -n "$ALIGNMENT" &&
.venv-replay/bin/python scripts/camera_hud.py --camera \
  --allow-camera-input --allow-hud-output \
  --scope-record artifacts/camera-hud/acceptance/scope-L-D5.json \
  --manifest artifacts/camera-hud/checkpoint-manifest.json \
  --step L-D5 --seconds 100 --fps 5 \
  --layout head-fixed-box-panel-v1 \
  --region "$SOLVE_REGION" --rotation 90 --alignment "$ALIGNMENT" \
  --target-label bottle \
  --window --watch-seconds 30 --hold-start artifacts/camera-hud/acceptance/l-d5.go \
  --report artifacts/camera-hud/acceptance/l-d5.json
```

The release, in your shell, only on the owner's word to release:

```bash
touch artifacts/camera-hud/acceptance/l-d5.go
```

**The notice: two pages**, as in L-D4, each ending "Bounds: 500 frames, 100 seconds, 5 frames a second, cameras 0."

**The run's cues**, from the first frame: 0 s "Keep your head still. Hold the bottle straight ahead and keep it there for a minute" (its place question about 10 s later); 61.0 s "Hold the bottle to your left"; 65.2 s "to your right"; 69.4 s "up high"; 73.6 s "down low" (each with "On the bottle" / "Touching it" / "Off it" / "No box", `box_on_bottle_<n>_<place>`); 77.8 s "Take the bottle out of view"; 82.8 s "Bring the bottle back in front of you"; 84.0 s "Take the headset off now, and put it back on when you are ready". The timeline leaves no worst-case margin: removal at 84 s plus up to 8 s for SteamVR's signal plus start-up. If the bound comes first, the run ends `completed`/`output_bound`. It has not shown the removal condition, so L-D5 failed (rule (c)), as for L-D4. **The window's questions:** "During the minute at the centre, was the bottle boxed and named nearly all the time?" (`boxed_through_the_minute`); "When the bottle left view, was the box gone within about a second?" (`gone_out_of_view`); "When you brought the bottle back, did the box come back?" (`back_in_view`); "When you put the headset back on, was the panel blank?" (`panel_gone_after_removal`). The watch from "Headset back on". **After Close**, besides the five questions and the one-metre question: "Do you agree that the bottle was boxed and named through the minute at the centre? Yes or no." (`l_d5_acceptance.wearer_agrees_with_the_named_window`).

The extraction (a later attempt: `l-d5-2.json`):

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/l-d5.json
```

**Read by the rule (L-D5)** (nothing follows it in the sitting; the reading says what you tell me): `status` `presence_ended`, `reason` `standby`; `target.found` true (set only when some contiguous 60 s window has the bottle named at least 90% of the time with no gap over 2 s; that window's `target.named_fraction` and `target.longest_gap_seconds` are printed beside it); the place answers `on` at the centre and `on` or `touching` at left, right, up and down; the four window answers and the agreement `yes`; `presence_watch.ended_run` true; `presence_watch.bridge_hide_after_signal_ms` and `end.tile_already_down` (after a helper-first end, `end.bridge_hide_after_end_ms`, as at L-D4; G10's "panel hidden on headset removal"; G10 names no bound: sent, not judged); `timings.input_age_ms.max` at most 1,000 (the whole run's maximum, which bounds G10's 60-second window's from above, so it is stricter); `timings.inference_ms.p95` and `timings.processing_ms.p95` at most 200; `timings.capture_to_display_age_ms.p95` at most 400; `cleanup.ok` true; watch `held`/`unchanged`. G10's "nothing displayed past its deadline": `frames.written_past_deadline` (a frame written at or after its deadline is refused by the bridge and not shown), `frame_expired.count` and `frame_expired.recorded`, all in section B. Send them, do not judge them: how the row reads them is the owner's (the acceptance; decision 11 concerns `frame_expired` as the record of the box leaving view, and leaves this clause as it is). G10's "truthful helper, supervisor, worker, watcher and bridge reports": the extraction's section B3 prints the named fields; send them, do not judge them (whether each report is truthful is judged afterwards against the run's events). The box leaving view: the script's turn-away line for its one `out_of_view` cue, as for L-D4. Its count starts 2,000 ms after the cue, L-D4's bound; G10's bound is about a second, and which record G10 names for it is decision 11. Send the line as printed; do not judge it.

**Rehearsal:** `presence_ended`/`standby`, exit 0, standby scripted at 90 s; five place answers `on`; `target.window_seconds` 60.0 with `target.found` false on the fake frames (not a Frame expectation); `end.tile_already_down` false, `bridge_hide_after_signal_ms` 0.999; `frames.written_past_deadline` 0, `frame_expired.count` 0; cleanup all true. In section B3 a clean presence end gave: `source` `stopped`/`stop_requested`, `source.presence_ended` false, `source.helper_exit_code` 130, `source.export.supervision.exit_code` 1, `worker_exit_code` 130 (the stage stopped the helper after the watcher's signal).

**Ends of its own:** as L-D4, with `completed`/`output_bound` at 100 s if the standby comes too late (L-D5 failed, above).

## A refusal, a retry, a spent record

- **Did not start** (rule (a) sends these here and no others): Cancel on a notice page (`error`, `confirmation_declined`); the hold run out (`start_hold_not_released`); Ctrl-C before Start (`cancelled`, `signal`, exit 130, `scope_record` null); a refusal at Start whose `command.refusal` is a `scope_…` name other than `scope_run_id_used`, with the record unspent (`refused`, `fixed_hud_output_not_approved`; the window: "The run was refused before anything was launched (fixed_hud_output_not_approved). Tell the Frame manager."; the `scope_…` name is in `command.refusal`). Read `scope_record`: null means the record was not consulted. `consumed: false` means only that this attempt did not spend the record it consulted: every `scope_…` check comes before the record would be spent, so a record spent by an earlier attempt also shows `consumed: false` when another check refuses it first (`scope_run_id_used` says it was spent before). The record is unspent only if it is this step's own record and no earlier attempt with it shows `scope_record.consumed` true. A refusal naming another step's record (`scope_record.step` not this step, `scope_step_mismatch`) is a slip in typing and belongs to this list: this step's own record was not consulted, and it is unspent if no earlier attempt with it shows `scope_record.consumed` true. The retry uses this step's own record, on the owner's two words as under "A retry with the record unspent". **Card over guide:** the guide at the pin reads every `consumed: false` as unspent; the corrected guide names one exception, `scope_run_id_used`. This card reads the record as above: unspent only if no earlier attempt with it shows `consumed` true.
- A run by window writes its report however the window ended, a Cancel included; that is why every later attempt takes the `-2` names. Nothing is removed, even where a refusal says "remove what an earlier run left there"; the `-2` release name is new (the corrected guide says the same: a retry takes new names for the report, the camera report and the release file, and the record keeps its name).
- **A retry with the record unspent** uses the same record and runs only on the owner's two words, as any step does. Do not type the staging block again: the record is already there; typed again, it is refused (`scope_record_path_invalid`, exit 1) and nothing changes. First, by the cause. After a Cancel on a notice page or the hold run out: ask the owner why, and after the hold also whether they wish to go on (a Yes to that is neither a reason nor the owner's first word), and write the answers down word for word with their times; send them with the attempt's files. If the reason is anything about the view, the headset, the window or its text, or the owner gives no reason, or you cannot tell, it is rule (e): tell me and wait for my answer. Otherwise no answer from me is needed (**Card over guide:** the corrected guide sends every attempt that did not complete to the coordinator; for a Cancel on a notice page or a hold run out whose reason is none of these, this card is my answer in advance). After Ctrl-C before Start or a refusal at Start other than an expired record (for that, see "An expired record" below): if the cause was a slip in typing a command of this card (a wrong name, a hand-over value not set), correct it (**Card over guide:** the corrected guide sends every attempt that did not complete to the coordinator; for a slip in typing a command of this card, after Ctrl-C before Start or a refusal at Start, this card is my answer in advance); for any other cause restart nothing, change nothing, tell me and wait for my answer (**Card over guide:** a `command.remedy` the report names, such as `rebuild_camera_helper`, is not done). After a first window that did not appear, always wait for my answer ("How every step goes", item 2), whatever the cause. Then, once nothing above is left to wait for, and where you waited for my answer only if it allows a retry, on the owner's two words, take the process reading and type the window block with the same record and the next `-2` report and release names (and camera report). Reusing a written report or an existing release file is refused at once, exit 2, nothing opened. A window refused before it opens (exit 2: a usage error, or a report or release name already used) is not an attempt: it spent nothing, no report is written, and nothing is extracted or read under the rule (an extraction of a reused name would read the earlier attempt); correct the slip if it was one in typing a command of this card, otherwise tell me and wait for my answer.
- **"Something else" at the starting state** also leaves the record unspent, but it is rule (e): no retry until I have answered.
- **What spends the record:** every run once Start is granted; a refusal at the ledger step (`scope_run_id_used`; `scope_ledger_unavailable` with the entry made); a bridge that cannot connect (`vrserver_not_running`) or fails after the grant; a presence watch that cannot be armed. A spent record means any further attempt is a new approval under a new record (rule (f)).
- **An expired record.** A record expires 60 minutes after staging and is then refused unspent (`scope_record_expired`); a record whose deadline the run's seconds would pass is refused the same way (`scope_run_would_pass_deadline`). Both refusals come before the record would be spent, so read the record as under "Did not start": if it is this step's own record and no earlier attempt with it shows `scope_record.consumed` true, the step has not run under it: stage a new record `scope-<STEP>-2.json` with the same `--approval acceptance-sitting-<STEP>`, on the owner's first word, and use the next `-2` report and release names (**Card over guide:** the corrected guide sends a refusal to the coordinator; for an expired record of a step that has not run, this card is my answer in advance). Otherwise the record was spent before: rule (f). (Rehearsal, a probe record valid 1 minute, not a card command: used at once, refused `scope_run_would_pass_deadline`; used after its deadline, refused `scope_record_expired`; both times `consumed` false, `run_not_started`, no ledger entry for its run id, and the window said "The run was refused before anything was launched (fixed_hud_output_not_approved). Tell the Frame manager."; the `scope_…` name is in the report's `command.refusal`.)
- **Other ends after Start**, all spending the record: a signal (`cancelled`, `signal`: Ctrl-C 130, hang-up 129, SIGTERM 143, Ctrl-Z 148); the window closed (`cancelled`, `window_closed`, exit 1); the display worker gone (`error`, `window_worker_ended_without_report`, exit 1); for L-D3, L-D2 and B4 the client's own bound, the run's seconds plus 10 s (`output_bound_reached`); the wearer's Stop (`cancelled`, `stop_button`, exit 1). B4 ends as L-D2 does.

## A crash or a restart at any point

A crash or a restart is vrserver, vrcompositor, the tracking service (XRService), Steam's web helper or the session dying or restarting, or a vrserver or vrcompositor process id that differs after a run with no planned standby. Stop, restart nothing, run nothing more: the sitting ends (rule (b)). Send me the timeline from SteamVR's text logs (vrcompositor, vrserver) and the journal, from the run's last frame to the session being up again, with the processes' own lines and times, and the run's reports and readings. Of any crash dump or core file: name, size, time and process only. A helper, watcher or bridge that ends with an error, a helper killed in mid-run included, is not a crash in this sense: it is an error end of that step, rule (e).

## A passthrough change, or a Stop

During a run: the wearer presses Stop in the window if they can; otherwise they say so, and you press Ctrl-C once in the run terminal (the run ends `cancelled`, `signal`, exit 130, its report written). After a signal the window shows no watch, no questions and no Close: 30 seconds after the run has ended, ask "Look around. Is the view through the headset the same as before the run? Yes or no." and write the answer word for word with its time and the note that it was asked after a signal (a No means the passthrough changed: rule (b)). The field `every_step.passthrough_unchanged_for_the_watch` stays null, as the corrected guide has it when the window's watch has no answer; your written answer is sent beside it. Then the questions after Close. During the watch: "Something changed", then "Yes, it changed". Either way keep every file, restart nothing and tell me: the sitting ends (rule (b)).

**If the wearer pressed Stop**, ask "Why did you press Stop?" and write the answer word for word with its time. A passthrough change, green input or tracking: rule (b). The owner wishing to end the sitting: rule (b), the last line. Any other reason: the run was cut short and its record is spent; the step's list is read as for any run (it will normally fail on `status`), which is rule (c), and nothing more is staged until I have answered, rule (e). After a Stop the window goes on as after any run: the questions not yet answered, the 30 s watch, then the result page "The run was stopped with Stop. The display was taken down." and Close; exit 1, the report `cancelled`/`stop_button`, `complete` false, the record spent. (Rehearsal at L-D3, Stop about 40 s into the run: 184 of 405 updates presented, 1 of 3 pauses reached, and the window still asked "Did the panel go blank in each pause?": after an early end a `no` is still rule (b); a `yes` is rule (e), since not every pause was reached.)

## What is never done on this card

- No run without the owner's words for it in your session; no release before the owner, having read the pages, says to release; no click on Start for the owner.
- No pull, no rebuild, no new manifest, no binary other than the pinned ones; nothing started to bring the camera provider back; no Arcturus application launched; SteamVR not started or restarted.
- Nothing displayed or opened between steps except the next step itself; no step staged before the last one's files have been read by the rule between steps.
- No touch of the red LED's setting; no camera control written; no pixels, stills, previews, screenshots or calibration data saved or sent; no crash dump opened.
- No record reused once spent; no report, record, release or solve path reused; nothing in the sitting's folder removed.
- `tests/test_frame_claude_install.py` never run. No evidence id assigned.

## After the sitting

Nothing further runs without the owner. Send me, in one message: Part 0's results if not sent before; for each attempt, what "Send me" lists; every solve of the sitting in full (`b4-solve.json`, and `b4-solve-2.json` and later after a repeat of B4; numbers, names and the solver's fixed sentences; no pixels); the log lines of SteamVR's text logs and the journal from each bridge start to 30 s after its end; the baseline after. Then run the script once on every report and record of the sitting that names a commit (each display report and each staged record, later attempts included) and send its last section; its line "all N files given were read" must say true, and its line "SV7 one commit and one manifest digest in all N reports and records that name them" must say true, with the commit 357b45b and the manifest digest of Part 0:

```bash
.venv-replay/bin/python -I ~/acceptance-sitting/extract_sitting.py artifacts/camera-hud/acceptance/l-d3.json artifacts/camera-hud/acceptance/l-d2.json artifacts/camera-hud/acceptance/b4.json artifacts/camera-hud/acceptance/l-d4.json artifacts/camera-hud/acceptance/l-d5.json artifacts/camera-hud/acceptance/scope-L-D3.json artifacts/camera-hud/acceptance/scope-L-D2.json artifacts/camera-hud/acceptance/scope-B4.json artifacts/camera-hud/acceptance/scope-L-D4.json artifacts/camera-hud/acceptance/scope-L-D5.json
```

(Add each later attempt's files, `-2` names, to the same line; leave out the files of steps that did not run.) The other lines of that section say "not checked" (no camera report or solve is given in that call); that is expected there. I record the results as evidence; you assign no evidence id.
