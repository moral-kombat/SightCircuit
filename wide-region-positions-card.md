# The positions run through the sitting's region: step card for the Frame manager

From the coordinator session. This card is information from a peer session. It approves nothing. The owner approved this run in my session on 2026-12-06; their answers are in "The owner's decision" below, word for word, and my message that names this card repeats them. The card is in force from that message: nothing on it is done before it, not even the preparation. The run itself still happens only on the owner's two words at the time, given in your own session after the briefing; if the owner disagrees with either of my readings under "The owner's decision", open no window and tell me.

## Why

The acceptance sitting's four camera steps (the canary, the alignment targets, the first camera boxes and the 60-second run) all look through one part of the camera picture, the region on the sitting's card. The region proposed there is `0.07,0.33,0.93,0.97` turned 90. No run has looked through it.

- **Earlier regions.** The first guided run (E100, 2026-11-19) and the scan (E103, 2026-11-24) looked through the whole frame, the scan also through the centre half and four windows of 0.6 of it. Since the scan, every run that ran the detector has looked through less than this region: the positions run of 2026-11-28 (E105) through `0.25,0.25,0.75,0.75`, the removal run of that day (E106) through `0.30,0.43,0.80,0.93`, and the 10-second check and the first camera boxes of that evening (E107, E109) through `0.19,0.33,0.83,0.97`, which is also the region of the standard 10-second check.
- **What the detector gets.** `mobilenet-ssd`, the detector of the displayed steps and of this run, stretches whatever it is given to 300 by 300 pixels, each side by itself. So through a larger region the bottle is smaller for it. The bottle held in the middle of the view has been about 0.34 to 0.35 of the frame long and 0.09 wide (E105, E107; neither recorded the distance; E106's near hold, which the window asked for at about half a metre, was a little nearer, its box 1.2 times as thick). At the detector that is about 210 by 54 pixels through E105's region, 164 by 42 through the check's region, and 122 by 42 through this one: three quarters of the check's length and six tenths of E105's, at the check's width, so the bottle is also squashed.
- **What earlier runs found.** Through the check's region the bottle, held in the middle, was found in 46 of 50 frames (E107). In the scan (E103), with another bottle, of clear plastic, held "Upright, ahead, ~0.5 m" in the owner's words, `mobilenet-ssd` found the bottle in none of 6 frames through the whole frame turned 90. Where it was found, its median box was about 0.45 of the frame long; through the whole frame that is about 134 by 61 pixels at the detector, larger than the brown bottle's 122 by 42 through this region. Turned 90, it was found in 7 of 7 frames through the centre half and in 6 of 6 through `lower_left`, one of the four windows of 0.6 (over all four turns the other three windows found it in 3, 1 and 3 of 25 frames).
- **Whether the five places fit.** The region was chosen in the cloud from E105's and E106's recorded holds. At their median boxes it holds E105's centre hold and both of E106's holds with at least 0.17 of the frame to spare on every side (two of those boxes were cut by their own run's region, E105's centre at its raw bottom and E106's near hold at its raw left, the upright top, so there the true room is less). E105's right hold, at its median box, reaches 0.005 of the frame beyond the region's raw y0 side (the upright right, the wearer's right), so at the right place some boxes are expected to lie against that side. E105's left, up and down boxes were cut by that run's own region, so whether those places fit is not known.

The alignment step and the 60-second run both need the bottle found through this region, at the centre and at the other places. This run shows beforehand, place by place and with nothing displayed in the headset, whether it is found and where it lies. It cannot show that the 60-second run will reach its 90%. It is the run on which I propose the sitting's region to the owner.

## The owner's decision

Given by dialog in my session on 2026-12-06 (the run between 17:19 and 17:21 UTC, the second attempt between 17:21 and 17:27 UTC), after the owner wrote "Ask me the open questions now". Word for word:

- **The run.** My question ended: "Do you want to add one 30-second recognition run through the larger part, nothing shown in the headset, with the bottle held at the five places the screen shows, after the two camera checks?" The owner chose "Yes, with the camera checks (Recommended)", an option that read: "In the same sitting as the two camera checks, on your word at the time. It shows before the acceptance sitting, place by place, whether the bottle is found and where it lies. I then propose the part of the picture for the sitting to you on its result. About half a minute of camera." The other options were "Yes, in a later sitting" and "No".
- **A second attempt.** My question: "For the larger-part run you have just added: if its window ends before the camera is opened (for example a Cancel, or a file name that is already taken), may the window be opened once more for it in the same sitting, on your word at the time?" The owner chose "Yes, once (Recommended)", an option that read: "No camera was opened by the first try. The Frame manager still tells me what happened and asks you before going on." The other option was "No".

So: one run, in the same sitting as the two camera checks and after both, and not in a later sitting: the owner did not choose that option, so if that sitting ends without this run, the card lapses and I ask the owner again. One second attempt, in the same sitting, as "A second attempt" below has it. "The larger part" in my question is this card's region.

Two readings of mine, not the owner's words. Tell the owner both after the briefing and before their first word ("The run" below says where); if they say otherwise to either, open no window and tell me:

- The owner also decided on 2026-12-06 (question 2 of that day's dialog) that the two camera checks may follow their re-install of the camera service in the same sitting: "Yes, even after a crash (Recommended)", an option that read: "Also if the session crashed and restarted when the app closed, once it is back and passthrough is normal: that crash then does not stop the checks. Quickest. Each check still runs only on your word at the time." Your record of the re-install reports no crash and no restart, only the view going dark for a moment at the application's closing (the owner told you at 12:28 EST "Went dark briefly; normal now"). I read the owner's two answers together: this run follows the two checks in that sitting, and that dark moment, which came before this card was named, does not stand in its way. The owner's answer did not name a dark moment, so tell them it is my reading. Anything of that kind from my message that names this card on makes the card lapse, as "How long this card holds" says: a crash, a restart of SteamVR or of the headset, or a passthrough change, a dark moment when something is closed later included.
- The second attempt is for an end with no camera opened, as "If it did not start" lists them. After the Start click there is none.

## What the run is

One guided recognition run, the `positions` script of `camera_guide`: the window on the Frame's desktop, the left camera, the detector `mobilenet-ssd`, 5 frames a second, at most 30 seconds and 150 frames, nothing displayed in the headset, no overlay opened. Nothing is saved but the report (counts, labels, scores, boxes, timings and format metadata; no image).

- **Like E105, and unlike it.** It is the script of the positions run of 2026-11-28 (E105). It differs from that run in the region, in the build and the platform (357b45b as built on 2026-12-03, on the SteamOS and Arcturus builds of the camera checks), in the watch (10 seconds; it was 30 then), in the briefing below, and in that nothing runs beside it.
- **Nothing beside it.** No presence watcher, armed or observing, no bridge, no `camera_hud`, no recorder beyond `record.sh` as at the camera checks. (In E105 an observe-only watcher ran although none was relayed.)
- **The build:** `main` at `357b45b67ee69d30ab491575d555455eddaaaf89` as built on the Frame on 2026-12-03, the same helper as for the camera checks. No pull, no rebuild. The guided window has not been opened on the Frame at this build (E105 and E106 ran at 4aad81a); Preparation step 6 is for that.
- **When:** only after both camera checks of the card of 2026-12-04, run after the re-install under `camera-provider-recovery-card.md` and after my answer to your record of it, have ended as those cards expect: the probe's short run with exit 0, outcome `ok`, `cleanup_ok` true, the reader activated and deactivated, at least one frame set, `format_changed` false, `core_limit_zero` and `not_dumpable` true, and a format signature equal to that of 2026-11-28 (fewer than 10 passes or 10 frame sets does not hold this run back: report it); the 10-second recognition check with `status: recognized`, exit 0, `cleanup_ok` true, 50 frames processed of its bound of 50 and the helper's end `max_frames` (frames processed, not frames with the bottle found: in how many of them the bottle was found does not decide this run); and passthrough unchanged through each watch. vrserver and vrcompositor must be the same processes from the first check's "before" state to this run's Preparation step 1 (compare the process ids). The recovery card's conditions before each camera check apply to this run too: no process of the Arcturus application running and the owner not saying that it is still open (if they say so while no process of it runs, ask them what they still see open, write down their answer, open no window and tell me), Developer camera access on as the owner confirms it, and the application's build and the camera service's version id told to the owner before their first word and sent with the result. Only in the same sitting as the two checks ("The owner's decision" above). Otherwise do not run it and tell me.
- **Once.** Anything after the wearer has clicked Start is the run, however it ends, and it is not repeated on this card. A second run is another camera run and needs the owner's new approval.
- **How long this card holds.** It is for one run, in the sitting of the two camera checks. It lapses when that run has happened, when I withdraw it, when that sitting ends without it, or after a pull, a rebuild, a platform change (a change of the camera service's version id included), a passthrough change, a crash, or a restart of SteamVR or of the headset, at any time from my message that names this card until the run. If you are unsure whether the sitting of the two checks is still going on (for example after a break with the headset off), ask the owner before the briefing whether it is, write down their answer word for word, and if it is not, open no window and tell me.

## Stop rules

- **A passthrough change.** Any change the wearer sees in passthrough during the run or in the watch after it stops everything; the passthrough turning green is such a change. During the run the wearer presses Stop; the window then shows the watch, and there, as after a run that ended by itself, the answer is "Something changed", then "Confirm". The window's result page and the exit code do not show that answer (a confirmed change after a full run still ends `recognized`, exit 0): it is in the summary's `guide.observations.passthrough_after`. Restart nothing and tell me what was seen. The camera track and every displayed step are then stopped again until the owner reopens them.
- **Stop, not the window's close button.** The wearer ends a run with Stop in the window, never with the window frame's close button. If the wearer cannot press Stop, they say so and you press Ctrl-C once in the run terminal. Never close that pane and never send it Ctrl-Z. After a close or a Ctrl-C the window is gone at once, with no watch and no result page. The report is still written: `stopped` with `guide.ended_by` `window_closed`, exit 1, or `cancelled` with `signal`, exit 130; its `guide.watch` then reads `run_not_started` although the camera was read. Ask the owner about 10 seconds after the window has gone "Look around. Is the view through the headset the same as before the run?" and write the answer word for word with its time.
- **Tracking.** If the wearer says tracking was not normal during the run or the watch: restart nothing and tell me.
- **If the view stays wrong.** If the passthrough or the tracking is still not normal afterwards, the owner follows the G2 recovery procedure (E79's steps only, with no SteamVR restart and no reboot); write down each step with its time and restart nothing.
- **The headset off.** If the headset comes off during the run, the wearer presses Stop if they can. No presence watcher runs, so SteamVR's standby signal does not end the run. The helper ends it by itself only if no camera frame comes for 2 seconds (its end then reads `headset_removed` or `standby`); in E100 frames kept coming with the headset off and the run went to its bound. Either way it is the run and is not repeated. Tell me.
- **The processes.** If vrserver or vrcompositor is not the same process after the watch as before the run, that is a restart: the next rule applies.
- **A crash or a restart at any point:** stop, restart nothing, and send me the timeline from SteamVR's text logs and the journal, with the processes' own lines and times. Of any crash dump or core file send only its name, size, time and the process it belongs to; never open, copy or send its contents.
- **The red light.** Nothing is asked about it: no software path touches it. If the owner says they saw it lit, that stops everything too.
- If SteamVR is not running, or the provider's socket is absent: open no window and tell me. Do not start or restart SteamVR and do not launch the Arcturus application.
- **Any other end than the expected one, with passthrough unchanged:** keep everything, send it to me, and do not repeat the run.

## Preparation (no camera, nothing displayed)

Begin the preparation only after both camera checks have ended as "When" requires: not while the recovery card holds everything of ours back, not before the checks and not between them. Step 6 alone may be done earlier, with the camera checks' own preparation after my answer to your record and only if my message that names this card has come by then, if you run it the same way as that preparation's test modules; then report its result with that preparation and do not repeat it here. Work in the checkout's top directory. The window command goes in the **run terminal** (the tmux pane outside your own service unit, as for the camera checks); everything else goes in **your shell**. Report the preparation to me in one message; if everything is as expected you need not wait for my answer, and if anything differs, wait.

1. **State**, as before each camera check: boot, OS build, SteamVR package, Mesa, the Arcturus application's installed build, the camera service's process id and version id (the version id only, as in the recovery card), whether any process of the application is running, the provider's socket and which process listens on it, the usual counts and the `record.sh` baseline, and the process ids of vrserver and vrcompositor.
2. **The tree and the manifest.** Expect `357b45b67ee69d30ab491575d555455eddaaaf89`, then `"status": "verified"` with no differences, for `artifacts/camera-hud/checkpoint-manifest.json`, the manifest you wrote in the 12-04 card's Part 0 and verified again in the checks' preparation today. Anything else: stop and tell me.

   ```bash
   test -z "$(git status --porcelain)" && git rev-parse HEAD
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --verify artifacts/camera-hud/checkpoint-manifest.json
   ```

3. **The summary script.** Save `positions_summary.py` (sent with this card) as `~/acceptance-sitting/positions_summary.py`, outside the checkout (make the directory first if it is not there: `mkdir -p ~/acceptance-sitting`). It reads one file and prints; it writes nothing and imports only the standard library. Check it against the digest in the command below; expect `positions_summary.py: OK` and `check exit 0` (anything else, such as `FAILED` or `no properly formatted checksum lines found` with `check exit 1`, and the script is not used: tell me):

   ```bash
   mkdir -p ~/acceptance-sitting && (cd ~/acceptance-sitting && echo "cfc9e7322d87ae8f4ff16199228b2105ee9910191f1cf5218d9d477dd024bc47  positions_summary.py" | sha256sum -c -); echo "check exit $?"
   ```

4. **The names are free**, the first attempt's and a second attempt's. Expect `names free`:

   ```bash
   mkdir -p artifacts/camera && test ! -e artifacts/camera/wide-region-positions-01.json && test ! -e artifacts/camera/wide-region-positions-01.go && test ! -e artifacts/camera/wide-region-positions-02.json && test ! -e artifacts/camera/wide-region-positions-02.go && echo "names free" || echo "a name is taken: stop and tell me"
   ```

5. **The run terminal's environment.** In the run terminal. Compare with the guided-window runs of 2026-11-28 as your notes have them (the evidence records the gamescope session, `DISPLAY=:0`, for the guided window of 2026-11-19; the helper needs `XDG_RUNTIME_DIR` set to a directory of this user with mode 700), and expect `QT_QPA_PLATFORM=unset` at the end of the first line and a second line `700` followed by your user name. No second line means the directory does not exist; another number or another name means the helper will refuse it. If anything differs, tell me before the window is opened: without the runtime directory the helper refuses at once and the one run is spent, and with an offscreen platform the window opens where nobody can see it.

   ```bash
   echo "DISPLAY=$DISPLAY XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR QT_QPA_PLATFORM=${QT_QPA_PLATFORM-unset}"; test -d "$XDG_RUNTIME_DIR" && stat -c '%a %U' "$XDG_RUNTIME_DIR"
   ```

6. **The guided window's offline tests**, because the window has not been opened on the Frame at this build: the module `tests.test_camera_guide`, once, on the charger, on two cores, as you ran the offline modules for the camera checks, with `QT_QPA_PLATFORM=offscreen` set for the command (not only left to the module's default, so that no test window can open on the desktop). It opens no camera and shows nothing in the headset. It builds a stand-in helper with g++ in a temporary directory outside the checkout; that is part of the test, not a rebuild, and the pinned helper is not touched. Expect `Ran 132 tests` and then `OK` (`OK (skipped=2)` means there is no g++: report it and go on); it took 90 seconds on two cores in the cloud, so allow several minutes. If a test fails, send me the failing tests' names and open no window until I have answered; a failure here holds back only this run, not the camera checks. Never `tests/test_frame_claude_install.py`.

## The run

The headset on, the wearer seated as for the camera checks, the brown glass bottle of 2026-11-28 in the hand. **Read this to the wearer before you ask for their first word** (it says what will happen and how to hold the bottle; the window does not say it):

> "This run takes about 30 seconds and shows nothing in the headset. After Start the window shows where to hold the bottle, with a dot: centre, left, right, up and down, about four seconds each. Hold the bottle upright, as far from your face as you held it in the 10-second check (about half a metre, or a little more), and at the same distance at each place. Keep your head still, as it is when you click Start, and move only the bottle. Then the window asks you to take the bottle out of view, and after that it says 'That is all. The run ends by itself': keep the bottle out of view and wait about seven seconds; do not press Stop then. Press Stop only if the passthrough changes or you want to stop. Afterwards the window counts ten seconds while you watch the passthrough. The report that is saved holds counts, labels, scores, boxes, timings and format metadata, and no image. No screen showing the Frame's desktop, this window or the SteamVR mirror may be where the cameras can see it."

**Then tell the owner my two readings** under "The owner's decision", in your own words, and write down their answer with its time. If they say otherwise to either, open no window and tell me.

**Then, as the recovery card asks before each camera check:** tell the owner that the camera service has changed since they reopened the camera checks on 2026-12-04, and name the application's build and the camera service's version id this run will use; confirm with the owner that Developer camera access is on, as they set it; and check that no process of the Arcturus application is running. If either is not so, open no window and tell me.

**The owner's first word** is the word to go on to this run, given in your session after the briefing, the two readings and the points that follow them. A word given before the briefing is not this word. It allows opening the window and nothing else; it starts nothing. On it, open the window with the Start hold, in the run terminal:

```bash
.venv-replay/bin/python scripts/camera_guide.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --script positions --target-label bottle \
  --region 0.07,0.33,0.93,0.97 --rotation 90 \
  --report artifacts/camera/wide-region-positions-01.json \
  --hold-start artifacts/camera/wide-region-positions-01.go; echo "window exit $?"
```

The run terminal shows nothing while the window is open. If no window appears in the headset within 30 seconds, press Ctrl-C once in the run terminal and tell me; open no further window except as "A second attempt" allows: see "If it did not start". If the command prints at once and opens no window (about 200 lines), it refused before the window: see "If it did not start".

**The window.** The wearer presses "Colour, stable" only if the room is in colour and steady ("Something else" ends it there with nothing launched). The second page says what will happen; the wearer presses Next. The third page is headed "Please read"; the owner reads it in the window. It must show this notice, word for word:

> sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step.

and under it these lines: "At most 30 seconds and 150 frames, 5 frames a second, the left camera."; "Looking for: bottle. Guide: positions."; "The report will be saved to: artifacts/camera/wide-region-positions-01.json" (`-02` on a second attempt); "Clicking Start starts this one run. It is a start, not an approval: the run was approved before this window was opened."; "Have the bottle in your hand when you click Start."; "Start is off until the Frame manager says go. Please wait". If the owner reads anything else there, release nothing and tell me.

**The owner's second word** is the word to release, given after they have read that page in the window (on 2026-11-28: "Ready, release Start"). A word given before that is not this word. On it, type the release in your shell and write down the time:

```bash
touch artifacts/camera/wide-region-positions-01.go
```

The page then says "The Frame manager has said go. You can start in 2 s", then "... You can start now", and Start comes on. **The wearer's click on Start starts the run.** Do not prompt the wearer during it.

**What to expect** (from the cloud rehearsal on a stand-in helper; a different value is not by itself a reason to stop: report it). The run page shows "Starting the camera reader. Please wait" for a moment, then the five places for about 4 seconds each, "Take the bottle out of view" for 3 seconds, then "That is all. The run ends by itself" for about 7 seconds. The run ends by itself about 30 seconds after the Start click. Then the watch: "Look around. Is the view through the headset the same as before the run?", 10 seconds, after which "Passthrough unchanged" can be chosen. Then the result page, which shows the wearer in how many frames the bottle was seen at each place, and Close, which comes on 3 seconds later. The page's words "in the image: down" (or up, left, right) are sides of the camera picture as exported, as its next line says, not the places; under the 90 turn "down" there is the wearer's left. They are not a fault. When the window closes, the run terminal prints the whole report (about 10,000 lines; it scrolls past everything) and then `window exit 0`. Do not send that print-out; the summary below reads the same file.

**If it did not start.** These end with no camera opened: a refusal before the window (a name that exists, a path refused), "Something else" at the first page, Cancel on the "Please read" page, a hold that ran out (10 minutes from the window's opening), or your Ctrl-C because no window appeared. A window that opened still writes its report. So does the command after your Ctrl-C, even if you saw no window (`error`, with `guide.ended_by` `signal` and `window exit 1`). After such an end ask the owner the first question under "Afterwards" (for the time the window was open), do its steps 2 and 4, run the summary on that report (it ends `summary exit 3`) and send its output. A refusal writes no report, so then run no summary (a file of that name, if there is one, is not this attempt's) and send me the `status`, `reason` and `error` lines the command printed, leaving out any path, with the exit line. Remove the release file only if you made it.

**A second attempt** is allowed once, in the same sitting, by the owner's decision above. It goes ahead only after you have told me what happened and I have answered, and then only after you have asked the owner whether they wish to go on, read the briefing, my two readings and the points that follow them to them again, and they have given their first and second words again. My answer is not an approval. It takes the names `wide-region-positions-02.json` and `wide-region-positions-02.go` in the window block, in the line on the "Please read" page, in the release, in the summary line and in the removal. There is no third attempt on this card.

**If it started but did not run to its end.** The wearer pressed Stop; or the result page says "The run did not work" and "Tell the Frame manager" (no camera frame was read; no watch is asked); or the window showed "Please wait" with a count before the watch; or the window was closed or ended by Ctrl-C (stop rules). That was the run. It is not repeated. Do the steps under "Afterwards" as written and send everything.

## Afterwards

1. Ask the owner, in these words, and write each answer word for word with its time: "During the run and the ten seconds after it, did the passthrough stay as it was (no freeze, black, grey, green, colour change or judder)?"; "During the run and the watch, did tracking stay normal?"; "Did you see the white service light on the headset?" (written as given; "I could not see it" is an answer); "About how far from your face was the bottle?"; "Did you hold it the same way at each place?"; "Did you press Stop, or wait until the run ended by itself?", and if they pressed Stop, "Why did you press Stop?".
2. The process ids of vrserver and vrcompositor, the provider's socket and the baseline again.
3. The summary, in your shell, with the name of the attempt that ran. It prints no sentence and nothing with a slash in it:

   ```bash
   .venv-replay/bin/python -I ~/acceptance-sitting/positions_summary.py artifacts/camera/wide-region-positions-01.json; echo "summary exit $?"
   ```

   `summary exit 0`: the report was read and every count, label and total agrees with the report's own. `summary exit 3`: it was read, but it has no marks (a run that never started has none) or something disagrees. `summary exit 2`: the script did not understand the file. In every case send me the output as it is and change nothing.
4. Remove the release file if you made it, and keep the report:

   ```bash
   rm -f artifacts/camera/wide-region-positions-01.go
   ```

**What to expect in the summary** after a run that ended by itself (again: report a different value, do not act on it). `status: recognized`, `reason: <absent>`, `exit_code: 0`, `helper_end.reason: max_frames` (or `max_seconds`), `frames_received` and `frames_processed` 150 or a few less, `elapsed_seconds` about 30; `cleanup_ok`, `core_limit_zero` and `not_dumpable` true; `pixels_in_report`, `images_saved`, `display_started` and `overlay_requested` false; `capture.stream.ready.backend: sdk`, the build commit `357b45b…` and `build_dirty: false`; `presence_watch.requested: false`; `view.region: 0.07,0.33,0.93,0.97`, `view.rotation: 90`, `view.crop_native_xyxy: 172,813,2292,2390`, `view.resized_size: 960,714`; `guide.ended_by: helper`, `guide.watch: held`, `passthrough_after: unchanged`, `watch_completed: true`, `start_hold.released: true`, `timed_out: false`, `guide.steps_not_reached: none`; six steps reached with marks 1 to 6; six intervals, centre, left, right, up, down and out_of_view, the first five about 4,000 ms with 20 frames each and the last the rest of the run (about 6 to 10 seconds), each with "the same as the report's own counts and label: true"; then "all frames placed: <the same number as frames_processed>, ... (the same as the report's own totals: true)" and the last line "every interval placed and every count, label and total the same as the report's own: true". After a Stop: `stopped`, `stop_requested`, exit code 1 and fewer frames (124 in E105).

## What to send me

- The summary's whole output and its exit line, and the window's exit line.
- The times, on your clock: the owner's two words, when you typed the window block, the release, and when the prompt came back (the window closed). The Start click is not visible to you; the summary's `guide.start_hold.release_to_start_click_ms` gives it from the release.
- The owner's answers to the questions, word for word, and their two words as given.
- The state before and after: boot, builds, the camera service's version id, the socket and its listener, the process ids, the baselines.
- The preparation's results, and anything that did not go as this card says.

Send no image and no part of one; the report holds none. Do not judge the result and do not assign an evidence id: I read it and record it.

## What I read from it (for your information; nothing here is yours to decide)

For each of the five places: in how many of its frames and of its four one-second windows the bottle was found, and in which frames in order (the first frames of a place are the bottle on its way there); how sure the detector was; where the bottle's box lay in the camera picture; how large it was, in camera pixels and at the detector; and whether a box lay against a side of the region (a bottle partly outside it). The interval called out_of_view runs to the end of the run. From that I propose the region for the sitting to the owner, this one or another, and tell them what the result means for the alignment step and the 60-second run before they decide on the sitting.
