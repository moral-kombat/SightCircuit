# The platform update of December 2026: SteamOS 0.5.12 and the Arcturus application, our programs rebuilt, the two camera checks: update card for the Frame manager

From the coordinator session. This card is information from a peer session. It approves nothing; no gate opens and no row is accepted by anything on it. It is **not a sitting**: nothing is displayed in the headset, no window of ours is opened, no scope record is staged and no acceptance run is made. The camera track and every displayed step were stopped by rule (b) on 2026-12-20, when the tracking service was killed during the watch after L-D3, and they **stay stopped** until the owner reopens them; nothing on this card reopens them. The two camera checks of Part U4 are camera-only checks with nothing displayed. They are the checks the owner's update answer names as the condition for any camera step ("the camera checks must pass on it before any camera step"), and each still needs its own clicked approval at the time; that they may run on this card under that answer is my reading, and each check's dialog says so to the owner.

**It is in force only once I have told you, in these words, "This update card is issued", naming this card's SHA-256.** Until then nothing on it is done. Each part is done only on the owner's clicked approval for that part, in your session, at the time. A typed message is never the owner's word; a message of mine is never the owner's approval.

**Slots.** Values written `<FM: …>` are yours: I fill them from your reading of the new boot before I issue the card, and any that is still a slot when the card is issued is my error: do not use the step that holds it, and tell me. `<N>` and `<on / off>` are your readings at the time. `SINCE` and `DIR` are words of the blocks (the journal's start time; the SDK directory you built from on 2026-12-03 and 2026-12-07).

## Why

- **Three kills of the tracking service.** XRService 2.19.5 was killed by the kernel on 2026-12-12 at 11:52:39 and 11:55:07 EST (E116) and on 2026-12-20 at 17:41:53 EST, each time with the journal's "SIGXCPU handler called on thread TrackingCamPoll" and, in vrserver's own text log, "XRService has been terminated by an external signal: Process was killed by signal 9 (Killed)". Each came within minutes after a displayed run of ours had ended (about 6 and 9 minutes after the Stop run's bridge ended on 2026-12-12, with no process of ours running; 80 s after L-D3's bridge ended on 2026-12-20, while our window was in its watch and showed nothing in the headset).
- **Your lead, a reading and not a proven cause.** Each kill stands 0.14 to 0.18 s after a line "ISP to kernel offset has changed by -9223372028706128.0 us …" (a value the size of the largest 64-bit number) with "Late WM_DONE ISR by > 1 ms (-9223372045002.60 ms)". Such lines also stand at many other times without a kill, so they look necessary and not sufficient. The service has a realtime CPU-time limit (100 ms soft, 200 ms hard) and the named thread runs under a realtime policy. The cloud's reading of our code (row L31's study) found nothing of ours that asks for realtime scheduling or could pre-empt that thread.
- **So the platform is brought current.** The tracking service is part of SteamOS and SteamVR. No counted run stands (L-D3 of 2026-12-12 and of 2026-12-20 are not counted), so criterion SV7 costs nothing now: every counted run will be made on the platform and the build this card leaves.

## The owner's words

- **In my session, by dialog, 2026-12-20, answered at 22:50:35 UTC (17:50:35 EST).** Header "Update". The question: "You asked the Frame manager to update the headset and then patch from what we see. The logs now point at the headset's own tracking service (part of SteamOS/SteamVR): each of the three kills came 0.2 s after a bad camera timestamp inside it. An update is the best chance of a fix, and it costs little now because no counted run stands yet. What should be updated?" The owner clicked **"SteamOS and Arcturus app"**, the option that read "As above, and also let the Arcturus app take its pending test-branch build. That branch changes several times a week, so it adds a second unknown, and the camera checks must pass on it before any camera step." ("As above" refers to the first option's text.) The other options were "SteamOS check first (Recommended)", which read "The Frame manager checks for a SteamOS update (it carries SteamVR and the tracking service). If one exists, I lay out the steps: install on your click, rebuild our programs (about 30 minutes, headset off), re-run the checks, then a new sitting. The Arcturus app stays as it is.", and "No update for now", which read "Keep the headset as it is. I keep investigating and propose other precautions (cooling, no 'look around' prompt changes) before asking you to reopen."
- **In your session, typed, about 17:46 EST (not the owner's word):** "I'd like to run updates and get the system current and then patch based on what we see after that."
- **In your session, by dialog, as you reported them.** 17:48 EST, "Updates": "Check what is available (Recommended)" (offered with "Wait for the coordinator's plan" and "Not now"). 17:50 EST, "SteamOS": "Install 0.5.12 and reboot" (offered with "Install it, but I reboot later" and "Wait for the coordinator's plan").
- **Still in force from earlier answers:** only a clicked choice is the owner's word ("Clicks only", 2026-12-06); what a camera run saves ("Yes, as for other runs (Recommended)": counts, labels, scores, boxes, timings, format metadata; no pixels); after the Arcturus application has closed, the next camera run waits at least five minutes and until the owner says the view looks normal ("Go on after five minutes (Recommended)").

## Part U1, done before this card: the SteamOS update (a record)

Nothing in this section is to be done; it records what happened before the card, as you reported it.

- **The check** (on the owner's click of 17:48 EST): `atomupd-manager check` printed "Updates available: ID 20261214.6151335, version 0.5.12, variant vr, branch beta, estimated_size 1125514276" (about 1.1 GB); tracked branch beta.
- **The state before** (your readings of 17:43 to 17:51 EST): boot `ca8b1f76`; SteamOS `20261201.6121205`; SteamVR package `r26931722+6968e2a5-1`, the SteamVR application at 27305959; XRService 2.19.5, process 1538417 since the restart of 17:42; vrserver 2273, vrcompositor 2394; camera service 238694, version id `f8011c83516f`; lease generation 4; counts IPE 5, colour 3/3, ownership 3, the rest 0; `record.sh` baseline unchanged; tree `779f0e76767c9c8f356990fae70d338829fa856e`, clean; manifest `ed4521f0fc4da8b2f91fe52ca65a80640d587e2d0a89ec64a7a0718f49d6822a`; Arcturus application installed 27194690, StateFlags 6, the feedback branch's build 27457948 pending; battery 100 %, charger on.
- **The install** (on the owner's click of 17:50 EST, "Install 0.5.12 and reboot"): `atomupd-manager update 20261214.6151335`, which writes the other partition slot (A/B, RAUC) and does not restart the headset by itself; then the restart, which applies it. How long it took: `<FM: the install's and the restart's times>`.
- **Going back.** By your account the previous image (20261201.6121205) should stay in the other slot until the next update, so a return to it from the boot menu should remain possible; that has not been tried on this Frame, and the boot menu's entries read `<FM: the boot menu's entries, or "not read">`. Nothing on this card goes back. If the owner asks for it, do nothing and tell me.

## The standing rules on this card

- Nothing runs on a peer's word, this card's and mine included. Each part runs only on the owner's clicked word for it, at the time, in your session.
- Every gate stays closed. Nothing is displayed in the headset: no overlay, no bridge run, no `camera_hud` window, no `camera_guide` window. No scope record is staged.
- **Consent.** Of the cameras' data only counts, labels, scores, boxes, timings and format metadata are saved or sent. No pixels, stills, previews, screenshots or calibration data (the calibration's byte count and digest only), crash output included. Nobody touches the red LED's setting; if the owner says they saw it lit, stop everything and tell me.
- **The passthrough rule, during a camera check or its watch** (from the typed `yes` to the end of the watch): any change of the passthrough picture, one the wearer reports or one the journal shows (block R7), ends the camera checks: nothing further that opens a camera is done; restart nothing and tell me.
- **A kill, crash or restart at any point of the card** (the tracking service, vrserver, vrcompositor, Steam's main web helper, the session, or the headset restarting by itself): "If the tracking service is killed" below. Restart nothing.
- **Only the pinned binaries run.** Until Part U3's builds: the binaries of 2026-12-07 (helper `08adc4002aa26c8855c6d9fca513ee43fa3e6d65cba6b89bae3c940dbd6c942f`, bridge `e0d1e8cc662e4b53de460c9dc258c00a090a8d026293e2e1287b8f5125c533e3`, watcher `ebacd7e9c3bd115af1218ab9e88f521efcd16ef7bf11fdbd90aca5ce69352222`), and of them only the helper's `--describe` and `--query-gpu` (step U3.3). From U3.4 on: the binaries U3.4 built, whose digests you report; any later difference from them is a stop.
- **Nothing is pulled, installed or upgraded** by you. The checkout stays at `779f0e76767c9c8f356990fae70d338829fa856e` (main has only documents since; do not fetch). No package is installed or upgraded, and `.venv-replay` is not rebuilt on this card: if Python or a tool is missing after the update (U3.1), stop and tell me.
- **The Arcturus application.** You launch nothing of it. Part U2 is the one place where the owner is asked to open it, by their answer "SteamOS and Arcturus app". Outside Part U2 the rule of the earlier cards holds: you ask nothing that sends the owner into it, Developer camera access included (the socket, its listener and the lease stand in for that question).
- **No screen showing the Frame's output in the cameras' view** during a camera check (asked in each check's dialog).
- Never run `tests/test_frame_claude_install.py`, in any form. A crash dump or core file: its name, size, time and process only. You assign no evidence id.
- **Your twice-daily read-only check** ended with the restart. It is re-created only on the owner's word (U0.4).

## How words and answers are given

1. **By dialog, clicks only.** Every word and answer of the owner is a clicked label in a dialog in your session. A dialog has at most four questions, each with two to four labels, and each question a header of 12 characters or fewer (given below). A typed message is written down and the same dialog is put up again; act only on the label clicked. One exception: a typed message that asks to stop, or says that the passthrough or tracking changed, is acted on at once, because stopping needs no word.
2. **A time after every dialog.** Write down when it returned, every label offered and the one clicked, and any words typed.
3. **No dialog while something of ours can be running:** none is open from typing a build, test or validation block until its prompt is back (Part U3), nor from pasting a camera check's block until its prompt is back and its watch has passed (Part U4).
4. **Asking again.** After "Wait: ask me in five minutes" or "Not now", or when nothing was clicked: put the dialog up again after five minutes or when the owner writes that they are ready, at most four times; then tell me.
5. **Long texts.** A text beside one label that would pass about 30 lines is split beside the labels of the same question as "(1 of 3)", "(2 of 3)" and so on; the card says where for the two camera checks.
6. **Waiting for me.** Where the card says "tell me and wait", tell the owner by chat that you are waiting for the coordinator and that they may take the headset off.
7. **The headset.** Whether it is on is asked by dialog where it matters and checked by the standby test (block R6): the headset's standby is XRService's "[UserPresence] Received onEnterStandby"; back on is "onLeaveStandby"; vrserver's line counts only as "0 - entering standby".

## The readings (blocks R1 to R11)

Read-only, in your shell. Each is used where a part names it. Where a block comes from an earlier card it is unchanged and ran on the Frame as written; `changes-and-sources.md` lists each block's origin.

**R1, the processes** (three lines expected), **R2, the tracking service**, **R3, Steam's main web helper**, **R4, the session:**

```bash
ps -o pid=,lstart=,comm= -C vrserver,vrcompositor,CameraControl
```

```bash
p="$(pgrep -f '^XRService ' | head -1)"; if [ -n "$p" ]; then echo "XRService $(ps -o pid=,lstart= -p "$p")"; else echo "XRService: not found"; fi
```

```bash
found=0; for w in $(pgrep -x steamwebhelper); do pp="$(ps -o ppid= -p "$w" 2>/dev/null | tr -d ' ')"; if [ -n "$pp" ] && [ "$(ps -o comm= -p "$pp" 2>/dev/null)" = steam ]; then echo "main steamwebhelper $(ps -o pid=,lstart= -p "$w") (child of steam $pp)"; found=1; fi; done; [ "$found" = 1 ] || echo "main steamwebhelper: not found"
```

```bash
ps -o pid=,lstart=,comm=,args= -C gamescope-wl,Xwayland | cut -c1-110
```

"XRService: not found": read once more after 20 seconds; still not found, or a process id or start time that differs from the last reading without a restart of the headset between, is a restart: "If the tracking service is killed". Only Xwayland `:0` is compared; `:1` is reported.

**R5, the fixed search for the tracking service's kills and restarts** (`SINCE` as the step says):

```bash
SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --since "$SINCE" | grep -E 'SIGXCPU handler called on thread|\[XRServiceManager\] Process exited|Clearing application system\.generated\.xrservice PID because|Attempting an XRService process restart|XRService [0-9.]+ startup with PID='
```

Since the boot it prints the service's own start-up line ("XRService <version> startup with PID="), which is expected once; any other line, or a second start-up line, is a kill or a restart. Beside it read vrserver's text log for "killed by signal", as you read it on 2026-12-20. On the new version the lines' words may differ: if the service's process changes (R2) and this search prints nothing, send me the lines the journal has around that time.

**R6, the standby test** and **R7, the passthrough lines:**

```bash
SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --since "$SINCE" | grep -E '\[UserPresence\] Received on(Enter|Leave)Standby|(^|[^0-9])0 - entering standby|HMD (off|on)'
```

```bash
SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --since "$SINCE" | grep -E 'Color passthrough cameras disconnected|Color passthrough requested: 0|Passthrough cameras paused|Restarting cameras|Large shown VIO jump|Game process added'
```

Between a check's typed `yes` and the end of its watch: "Color passthrough cameras disconnected" is a passthrough change whatever the wearer answered; "Color passthrough requested: 0" or "Restarting cameras": nothing further that opens a camera, tell me; "Passthrough cameras paused" the same when no standby of the headset stands in the 10 s before it. "Large shown VIO jump" is only reported. Printing nothing, exit 1, means no such line; "Failed to parse timestamp" means `SINCE` still holds the letters.

**R8, the connected Bluetooth devices** (names only; the paired ones are "Bluetooth Keyboard", "Pro Controller" and "Bluetooth 5.1 Keyboard"):

```bash
if command -v bluetoothctl >/dev/null; then bluetoothctl devices Connected | cut -d' ' -f3-; echo "connected exit $?"; else echo "bluetoothctl not found"; fi
```

**R9, load and heat:** the five busiest processes by name and share only, and the fan controller's over-limit warnings of the last ten and the last two minutes; with them your reading of the hottest zone, the load, the battery and the charger:

```bash
top -b -n 2 -d 3 -o %CPU -w 160 | awk '/^top - /{n++} n==2' | awk 'NR>7 && NR<=12 {print $9 " % " $12}'
```

```bash
journalctl --no-pager --since "-10min" | grep -cE 'temperature (of )?[0-9.]+ greater than max'
journalctl --no-pager --since "-2min" | grep -cE 'temperature (of )?[0-9.]+ greater than max'
```

**R10, the tracking service's limits and its camera thread** (new on this card; your reading of 2026-12-20 as one block). Expected as on 2026-12-20 unless the update changed them: "Max cpu time" unlimited; "Max realtime priority" 0; "Max realtime timeout" 100000 and 200000 us; the thread TrackingCamPoll under SCHED_RR (with SCHED_RESET_ON_FORK) at priority 30; then `sched_rt_runtime_us` -1 and the period 1000000. A difference is reported, not a stop:

```bash
p="$(pgrep -f '^XRService ' | head -1)"; if [ -n "$p" ]; then grep -E '^Max (cpu time|realtime priority|realtime timeout|nice priority)' "/proc/$p/limits"; for t in /proc/"$p"/task/*; do if [ "$(cat "$t/comm" 2>/dev/null)" = TrackingCamPoll ]; then if command -v chrt >/dev/null; then chrt -p "${t##*/}"; else grep -E '^(policy|prio) ' "$t/sched"; fi; fi; done; cat /proc/sys/kernel/sched_rt_runtime_us /proc/sys/kernel/sched_rt_period_us; else echo "XRService: not found"; fi
```

If it prints the limits and no line for the thread, the thread has another name on this version: say so and give the service's thread names (names only).

**R11, the journal per minute** (new on this card; for Part U5 and after any kill). Per minute, for the minutes that have any such line: `wm` "Late WM_DONE ISR", `isp` every "ISP to kernel offset has changed", `big` those of them whose value has 13 or more digits (the 64-bit-sized ones), `drop` "We will drop", `sync` "not in-sync", `fan` the fan controller's warnings, `kill` the SIGXCPU and killed-by-signal lines:

```bash
SINCE="YYYY-MM-DD HH:MM:SS"; journalctl --no-pager -o short-iso --since "$SINCE" | awk '
{ m = substr($1, 12, 5) }
/Late WM_DONE ISR/ { wm[m]++; s[m] = 1 }
/ISP to kernel offset has changed/ { isp[m]++; s[m] = 1 }
/ISP to kernel offset has changed by -?[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]/ { big[m]++; s[m] = 1 }
/We will drop/ { drop[m]++; s[m] = 1 }
/not in-sync/ { sync[m]++; s[m] = 1 }
/temperature (of )?[0-9.]+ greater than max/ { fan[m]++; s[m] = 1 }
/SIGXCPU handler called on thread|killed by signal/ { ko[m]++; s[m] = 1 }
END { for (m in s) printf "%s wm%d isp%d big%d drop%d sync%d fan%d kill%d\n", m, wm[m], isp[m], big[m], drop[m], sync[m], fan[m], ko[m] }' | sort
```

It prints nothing when no such line stands. If the new version words these lines differently, the counts read zero while the lines exist: look at the journal's XRService lines of one minute and tell me their kinds.

## Part U0: the state of the new boot (read-only; no camera, nothing displayed)

You sent me a first reading of the new boot; the expected values below are from it. At the card's start read it again, so that the card begins from what is there now.

U0.1. **State.** Expected: boot `<FM: boot id>`; SteamOS `<FM: SteamOS build and version>` (the update's ID 20261214.6151335, version 0.5.12); kernel `<FM: kernel>`; SteamVR package `<FM: SteamVR package>` and the SteamVR application `<FM: SteamVR application build>`; XRService's version, from R5's start-up line and vrserver's text-log line "Updated XRService version string to" as you read it on 2026-12-12: `<FM: XRService version and version string>` (before the update: 2.19.5, "2026-11-23 19:22:42 61f11d7b48"); Mesa `<FM: Mesa>`; the Arcturus application's manifest: installed `<FM: Arcturus installed build>`, StateFlags `<FM: Arcturus StateFlags>`, AutoUpdateBehavior `<FM: Arcturus AutoUpdateBehavior>`, the feedback branch's pending build `<FM: Arcturus pending build>`, no process of it; the camera service after a boot in which the application was not opened: `<FM: camera service: running or not; process id, start time, version id; the socket and its listener; the last lease line>`; R1 to R4: vrserver `<FM: vrserver pid>`, vrcompositor `<FM: vrcompositor pid>`, XRService `<FM: XRService pid and start>`, the main steamwebhelper `<FM: steamwebhelper pid>`, gamescope-wl `<FM: gamescope-wl pid>`, Xwayland `:0` `<FM: Xwayland :0 pid>`; the usual counts, stable over 15 s: `<FM: counts>`; `record.sh`: `<FM: record.sh lines that differ>`; charger, battery, load and the hottest zone. A value that differs from these: tell me in the U0 report; you need not wait unless the boot id, the SteamOS build or the tree differs.

U0.2. **The boots, the space, the fixed search, the limits.** The list of boots and the free space (new block; in the cloud it has no journal to list), R5 with `SINCE` the boot's time (expected: the start-up line only), and R10:

```bash
journalctl --list-boots --no-pager | tail -n 4; df -h --output=target,avail,pcent / /home 2>/dev/null
```

U0.3. **The checkout and what is kept.** The tree (expect `779f0e76767c9c8f356990fae70d338829fa856e`; no commit line means it is not clean: stop and tell me), and that the files of the earlier sittings are still there after the restart (names only): the acceptance folder's nine names, `artifacts/camera/prep-check-01.json` (`568c3455c8b6805ede226acde91b0339074b9bde62c2d918852dce8c1b700952`), your kept journal and text-log excerpts of the three kills (name and size only), and `~/acceptance-sitting/query-gpu-779f0e7.json` (6,297 bytes, SHA-256 `bf0afb95…7183`):

```bash
test -z "$(git status --porcelain)" && git rev-parse HEAD
```

```bash
ls -A artifacts/camera-hud/acceptance; sha256sum artifacts/camera/prep-check-01.json; wc -c < "$HOME/acceptance-sitting/query-gpu-779f0e7.json"; sha256sum < "$HOME/acceptance-sitting/query-gpu-779f0e7.json"
```

U0.4. **The twice-daily check.** One dialog, header "Daily check": "The twice-daily read-only check of the headset (06:48 and 18:48) ended with the restart. It only reads; it starts and changes nothing. Re-create the twice-daily read-only check?" - "Yes, re-create it" / "Not now". On "Yes, re-create it" re-create it as it was and tell me its times; on "Not now" leave it and tell me.

U0.5. **Report U0** to me in one message. If the boot id, the SteamOS build and the tree are as expected, go on without waiting.

## Part U2: the Arcturus application takes its pending build (the owner opens it; you launch nothing)

By the owner's answer "SteamOS and Arcturus app". The application updates when it is launched (AutoUpdateBehavior 1, the owner's own setting, which this card does not change). Parts U2 and U3 may be done in either order, one at a time; Part U4 needs both.

U2.1. **Before.** U0.1's readings for the application and the camera service again, R1 to R4, R9, the standby test. The power rule: only with the charger online and the battery at 50 % or more; otherwise ask nothing yet, and put up the "Power" dialog of "If the tracking service is killed, and other stops".

U2.2. **The owner's word.** One dialog, one question, header "Arcturus": "Next is the Arcturus app's update, which you chose on 20 December ('SteamOS and Arcturus app'). I open nothing. Please put the headset on, open the Arcturus app yourself and let Steam install its pending test-branch build; wait until the app has started and shows its view; change no setting in it; then close it. Nothing of SightCircuit runs meanwhile. When it has closed, do nothing more: I see it in the headset's log and ask you what happened. Closing the app has darkened the view for a moment before; that is expected. The headset's hottest reading is <N> °C and the battery <N> % (charger <on / off>). Do you want to do it now?" Labels: "Go: I open the app now" / "Wait: ask me in five minutes" / "Not today". On "Not today": Part U2 is not done; tell me; Part U3 may still run, and Part U4 waits for my answer.

U2.3. **While the owner does it** you only read, with no dialog open: the journal for the application's start ("Game process added" and its start line), any update line, and its end line; the process table for a process of it; R5 since the click. If no start line has come 15 minutes after "Go", put the dialog of U2.2 up again. If the application still runs 20 minutes after its start line, one dialog, header "Arcturus": "Is the Arcturus app still updating or open?" - "Still updating" (ask again after ten minutes, at most twice; then tell me) / "It is open; I close it now" / "Something is wrong" (tell me and wait).

U2.4. **At once when it has closed** (its end line and no process of it), one dialog of three questions. Header "App result": "The Arcturus app has closed. What happened in it?" - "It updated, started, and I closed it" / "It started without updating" / "It did not start or showed an error" / "Something else". Header "Settings": "Did you change any setting in it?" - "No, none" / "Yes". Header "View after": "When it closed, did the view through the headset change?" - "No, it stayed the same" / "Yes, for a moment" / "Yes, and it still looks different". The owner may type more with a click; send it with the labels.

U2.5. **The readings after.** The application's start, update and end lines with their times; the manifest: installed build, StateFlags, AutoUpdateBehavior, the pending build; the camera service's process id, start time and version id (its version file, read by hand); the socket, its listener and the lease lines since the boot; the counts; R1 to R4 (compare with U2.1); R5 and R7 since the click of "Go"; any crash entry.

U2.6. **Five minutes, then the view.** Not sooner than five minutes after the application's end line, one dialog, header "View now": "Does the view through the headset look normal now?" - "Yes, it looks normal" / "No, it looks different". On "No, it looks different": tell me and wait; Part U4 does not run.

U2.7. **As expected** means all of: "It updated, started, and I closed it"; "No, none"; the view "No, it stayed the same" or "Yes, for a moment"; "Yes, it looks normal"; the installed build is no longer 27194690 (write the new build down; if the branch already offers a newer one, that is reported); no process of the application; the camera service runs and its version id is read (write it down, whatever it is); the socket is present, its listener is CameraControl with the camera service's process id, and the last lease line is "Granted the provider's pipeline lease" with no release after it; R1 to R4 unchanged from U2.1 and R5 without a kill line. **Anything else** (the build unchanged, the socket absent, no lease, a setting changed, a view that still looks different, a process that changed): tell me and wait before Part U4. Do not ask the owner to go back into the application; I answer what follows.

U2.8. **Report U2** to me in one message. If it is as expected, go on without waiting.

## Part U3: our programs on the new platform (no camera, nothing displayed; the headset need not be worn)

As Part A of the preparation sitting's card (2026-12-07), without its fetch: the same commit, every binary this work uses rebuilt on the updated system, a new manifest, the checks the work order asks for after a platform change (`--describe`, the offline modules, `--query-gpu`) and the validation without camera. On the charger. Work in the checkout's top directory, in your shell.

**The owner's word.** One dialog, header "Rebuild": "Next, SightCircuit's own programs are rebuilt on the updated system from the same code as before (commit 779f0e7; nothing is downloaded), a new manifest is written, and the checks without camera run. Nothing is shown and no camera is opened. It takes about 15 to 30 minutes, and you need not wear the headset; please leave it on its charger. Do you want to go on to it?" - "Go: rebuild and check" / "Not now".

**Stop rule for Part U3.** Any step that does not end as expected: stop there, change nothing further, send me what it printed (no path beyond what the step names) and wait. Do not repeat a step on your own reading, except U3.9 as it says. If Part U3 stops between U3.4 and U3.9 there is no build in place: Part U4 does not run.

U3.1. **Python and the tools after the update** (new block). Expect `python` and a version (3.14 by the project's record of 2026-11-07; give the version it prints), `python exit 0`, and seven lines ending `ok`. A failure of the first line means the update removed or replaced the interpreter that `.venv-replay` points at, as on 2026-11-07; a `MISSING` tool means a build would fail. In either case stop and tell me: nothing is installed or rebuilt on this card.

```bash
.venv-replay/bin/python -c 'import sys; print("python", sys.version.split()[0])'; echo "python exit $?"
for t in g++ python3 sha256sum nm realpath cmp git; do command -v "$t" >/dev/null && echo "$t ok" || echo "$t MISSING"; done
```

U3.2. **The tree** (U0.3's first block): expect `779f0e76767c9c8f356990fae70d338829fa856e`.

U3.3. **Before the rebuild: what the old build says on the new platform** (new block). It writes the four digests to a file and prints them (expect the manifest `ed4521f0…822a` and the three binaries of 2026-12-07; a binary that differs: stop). It verifies the old manifest against the new platform: expect `verify exit 1` and `"status": "differs"`, with the platform's fields among the differences (the SteamOS build, the kernel, perhaps the SteamVR package and Python); send me the "field", "expected" and "actual" lines. Then the old helper's `--describe` and `--query-gpu`, which connect to nothing and read no camera: the byte count, the SHA-256 and whether the bytes equal the record of 2026-12-07. An old helper that does not run on the new system (an exit other than 0, a loader error) is reported and is not a stop: the rebuild follows.

```bash
mkdir -p ~/acceptance-sitting
sha256sum artifacts/camera-hud/checkpoint-manifest.json artifacts/camera-helper/sightcircuit-camera-helper artifacts/overlay-bridge/sightcircuit-overlay-bridge artifacts/presence-watcher/sightcircuit-presence-watcher | tee "$HOME/acceptance-sitting/update-digests-before.txt"
.venv-replay/bin/python scripts/checkpoint_manifest.py --verify artifacts/camera-hud/checkpoint-manifest.json > "$HOME/acceptance-sitting/update-manifest-verify-before.json"; echo "verify exit $?"; grep -E '"status"|"field"|"expected"|"actual"' "$HOME/acceptance-sitting/update-manifest-verify-before.json"
artifacts/camera-helper/sightcircuit-camera-helper --describe > "$HOME/acceptance-sitting/update-describe-old-binary.json"; echo "describe exit $?"
artifacts/camera-helper/sightcircuit-camera-helper --query-gpu > "$HOME/acceptance-sitting/update-query-gpu-old-binary.json"; echo "query-gpu exit $?"; wc -c < "$HOME/acceptance-sitting/update-query-gpu-old-binary.json"; sha256sum < "$HOME/acceptance-sitting/update-query-gpu-old-binary.json"; cmp -s "$HOME/acceptance-sitting/query-gpu-779f0e7.json" "$HOME/acceptance-sitting/update-query-gpu-old-binary.json" && echo "query-gpu: same bytes as 2026-12-07" || echo "query-gpu: differs from 2026-12-07"
```

U3.4. **Rebuild every binary**, one line at a time, each expected to end with its exit 0 line, as on 2026-12-07 (the preparation card's A4, unchanged). `DIR` is the SDK directory you built from then:

```bash
date +%T; bash scripts/build_camera_helper.sh --sdk DIR; echo "sdk helper exit $?"; date +%T
```

Expect `SDK verified: source_revision 536217eb…, agreement_version …; headers match the vendored copies.`, the `Built …` line, the reminder that the linked binary and the Client Library are never committed, uploaded or shared, and `sdk helper exit 0`. If the SDK no longer verifies or links on the new system, stop and tell me; do not fetch another SDK. Then, read only, the OpenVR copy the next builds use; expect `0924064316de3effbcd1acf1e309182a2deb1c05`, anything else or an error: stop (the builds would download OpenVR, which this card does not name):

```bash
git -C .cache/openvr rev-parse HEAD
```

```bash
date +%T; bash scripts/build_camera_helper.sh --fake; echo "fake helper exit $?"; date +%T
date +%T; bash scripts/build_overlay_bridge.sh; echo "bridge exit $?"; date +%T
date +%T; bash scripts/build_presence_watcher.sh; echo "watcher exit $?"; date +%T
date +%T; bash scripts/build_shm_reader.sh; echo "shm reader exit $?"; date +%T
```

Expect each build's lines as on 2026-12-07 and `fake helper exit 0`, `bridge exit 0`, `watcher exit 0`, `shm reader exit 0`. The bridge's "Validation check" line and the watcher's "Offline check" line are hints the scripts print: do not run them. Then the six checksums, to send me, with a word on whether each of the helper, the bridge and the watcher equals its digest of 2026-12-07 (either way not a stop: the system's compiler and libraries may have changed):

```bash
sha256sum artifacts/camera-helper/sightcircuit-camera-helper artifacts/camera-helper-fake/sightcircuit-camera-helper-fake artifacts/overlay-bridge/sightcircuit-overlay-bridge artifacts/presence-watcher/sightcircuit-presence-watcher artifacts/shm-reader/sightcircuit-shm-reader artifacts/shm-reader/sightcircuit-shm-fixture
```

U3.5. **Describe and the graphics query, without connecting** (the preparation card's A5 with new file names and a comparison). Expect from the helper one record with `"backend":"sdk"`, `"build_commit":"779f0e76767c9c8f356990fae70d338829fa856e"`, `"build_dirty":false`, `"contract_digest":"947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b"` (unchanged, since the code is unchanged) and `sdk_release` naming source revision 536217eb… (a `"backend":"fake"` is the test build: stop); from the watcher one `describe` record as on 2026-12-07; then `query-gpu exit 0`, the byte count, the SHA-256 and one of the two comparison lines. "differs from 2026-12-07" is expected if Mesa or the driver changed and is not a stop: send me the second block's lines (the differing lines of the two files, at most 80; they name the graphics driver and its versions and no private data):

```bash
artifacts/camera-helper/sightcircuit-camera-helper --describe
artifacts/presence-watcher/sightcircuit-presence-watcher --describe
artifacts/camera-helper/sightcircuit-camera-helper --query-gpu > "$HOME/acceptance-sitting/update-query-gpu.json"; echo "query-gpu exit $?"; wc -c < "$HOME/acceptance-sitting/update-query-gpu.json"; sha256sum < "$HOME/acceptance-sitting/update-query-gpu.json"; cmp -s "$HOME/acceptance-sitting/query-gpu-779f0e7.json" "$HOME/acceptance-sitting/update-query-gpu.json" && echo "query-gpu: same bytes as 2026-12-07" || echo "query-gpu: differs from 2026-12-07"
```

```bash
diff <(.venv-replay/bin/python -m json.tool "$HOME/acceptance-sitting/query-gpu-779f0e7.json") <(.venv-replay/bin/python -m json.tool "$HOME/acceptance-sitting/update-query-gpu.json") | head -80; echo "diff exit ${PIPESTATUS[0]}"
```

U3.6. **The offline modules**, on the charger, one module at a time, each once, on two cores at nice 10 (the preparation card's A6 with new file names). Expect seven lines, each `exit 0` with `Ran N tests` and `OK`, N in order 16, 32, 17, 99, 35, 33, 133 as on 2026-12-07 (`OK (skipped=N)` is fine: give N). They open no camera and show nothing. If a module fails, send me the failing tests' names and lines from its file, and do not go on:

```bash
mkdir -p ~/acceptance-sitting; for m in tests.test_coredump tests.test_camera_export tests.test_presence_watcher_native tests.test_scope_record tests.test_fixed_hud_runtime tests.test_hud_box_panel tests.test_camera_guide; do QT_QPA_PLATFORM=offscreen nice -n 10 taskset -c 0,1 .venv-replay/bin/python -m unittest $m > /dev/null 2> "$HOME/acceptance-sitting/offline-update-$m.txt"; rc=$?; echo "$(date +%T) $m exit $rc: $(grep -E '^Ran |^OK|^FAILED' "$HOME/acceptance-sitting/offline-update-$m.txt" | tr '\n' ' ')"; done
```

U3.7. **A new manifest** (the preparation card's A7 with a new name for the kept one). The old manifest is kept beside it under the name of the platform it recorded, then the new one is written and verified. Expect from the write `"status": "written"`, `"commit": "779f0e76767c9c8f356990fae70d338829fa856e"`, `"dirty": false`, `"problems": []` and `"manifest_sha256"`; `write exit 0`; from the verify `"status": "verified"`, `"differences": []`, `"exit_code": 0` and the same digest; `verify exit 0`. The new digest differs from `ed4521f0…822a`: that is expected; send it to me. If the first line prints only `write exit 1`, the kept name was taken: stop and tell me:

```bash
test ! -e artifacts/camera-hud/checkpoint-manifest-779f0e7-os20261201.json && mv artifacts/camera-hud/checkpoint-manifest.json artifacts/camera-hud/checkpoint-manifest-779f0e7-os20261201.json && .venv-replay/bin/python scripts/checkpoint_manifest.py --write artifacts/camera-hud/checkpoint-manifest.json --camera-hud; echo "write exit $?"
.venv-replay/bin/python scripts/checkpoint_manifest.py --verify artifacts/camera-hud/checkpoint-manifest.json; echo "verify exit $?"
```

U3.8. **The public seed images** (checksum-pinned; the preparation card's A8, unchanged). Expect six lines "Verified cached fixture: darknet-….jpg", a short table of the seed evaluation (about 25 lines; not needed) and `fetch exit 0`; the command downloads only a missing one, and its JSON report is discarded by the block:

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null; echo "fetch exit $?"
```

U3.9. **The validation without camera, in the new boot** (the preparation card's A9 with new file names). It uses only the fake helper, a stand-in watcher, offscreen windows and the bridge without OpenVR: it opens no camera and shows nothing. Expect `validate exit 0`, `"status": "validated"`, report schema `9`, and thirteen parts each `"ok": true` (107 s on the Frame on 2026-12-07). If it does not say `validated`: keep the file and run the block once more with `-2` in both file names. If the first failed only in its `camera` part with that part's reason `consumer_stalled` or its `frames_sent` 0, and the second says `validated`, that is the cold start known since 2026-12-03: send me both and go on. In every other case send me both and stop:

```bash
.venv-replay/bin/python scripts/camera_hud.py --validate > "$HOME/acceptance-sitting/validate-update-1.json"; echo "validate exit $?"
grep -m1 '"status"' "$HOME/acceptance-sitting/validate-update-1.json"; grep -m1 '"schema_version"' "$HOME/acceptance-sitting/validate-update-1.json"
```

U3.10. **Report U3** to me in one message: U3.1's lines; the digests before; the old manifest's differing fields; the old helper's describe and query lines; each build's exit line and times; the OpenVR revision; the six checksums and which equal 2026-12-07's; the new helper's `build_commit`, `build_dirty`, `contract_digest` and `sdk_release`, and the watcher's describe; the query's byte count, SHA-256 and comparison, with the differing lines; the seven modules' lines; the manifest's write and verify results and its SHA-256; the fetch and validation lines with each part's `ok`; R1 to R4 after. From here on the binaries of U3.4 and the manifest of U3.7 are the pinned ones. If everything is as this part expects, with `query-gpu` the same or differing only as the driver's versions, go on without waiting; if anything else differs, wait.

## Part U4: the two camera checks (camera on, nothing displayed; each on its own clicked approval)

The probe's short run and the 10-second recognition check, once each, as in Part B of the preparation sitting's card with its amendments, in the one-dialog form the owner chose for sitting 2 on 2026-12-20 ("One click per run"); using that form here is my choice, since that answer was given for the sitting's card. The probe runs because the camera service is new. Nothing is shown in the headset, no window is opened and no scope record is used: each check prints its notice on the run terminal and asks there for a typed `yes`, which you type on the owner's click once the notice equals the text shown in the dialog.

**When.** Only after Part U2 and Part U3 have both ended as expected (or after my answer where one did not); not sooner than five minutes after the Arcturus application closed and after "Yes, it looks normal" (U2.6); the provider present (the socket; its listener CameraControl with the camera service's process id; the last lease line a grant with no release after it; no process of the application): without all four, no check runs, nothing is launched to bring it back, and you tell me. The headset on (one dialog, header "Headset": "Please have the headset on now and sit down, with the bottle within reach." - "The headset is on" / "Not yet"), and the standby test's last line `onLeaveStandby`. Take the "before" counts once they have stopped moving. **The run terminal** did not survive the restart: open it again as on 2026-12-03 (a tmux pane outside your own service unit) and check its environment there with the first block below; expect `DISPLAY=:0 XDG_RUNTIME_DIR=/run/user/1000` and then `700 steamos`, anything else: stop and tell me (without the runtime directory the helper refuses with `runtime_dir_missing` and opens nothing, as a cloud rehearsal showed). Before the probe's dialog, the tree and the helper (expect `779f0e76767c9c8f356990fae70d338829fa856e` and the helper's digest of U3.4; anything else, or no commit line: stop and tell me):

```bash
echo "DISPLAY=$DISPLAY XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR"; test -d "$XDG_RUNTIME_DIR" && stat -c '%a %U' "$XDG_RUNTIME_DIR"
```

```bash
test -z "$(git status --porcelain)" && git rev-parse HEAD; sha256sum artifacts/camera-helper/sightcircuit-camera-helper
```

**Before each check's dialog:** R9 (heat, load, the fan warnings of the last two minutes), the charger and the battery, R1 to R4. The power rule: the charger not online or the battery under 50 %: put up no check dialog; the "Power" dialog below. **The fan-limit sentence**, added to the dialog's text when the hottest reading is 95 °C or more or there was a warning in the last two minutes: "The headset is at its fan limit; waiting is recommended." After "Wait: ask me in five minutes" picked at a dialog that carried it, put the dialog up again when the hottest zone reads under 93 °C or after five minutes, whichever comes first.

**Before you paste**, on a check's "Go": the standby test since the dialog went up; R5 and R7 since the last reading; R2 compared; R8 (a name: paste nothing, and the "Device on" dialog below); a "Game process added" line or a process of the Arcturus application (paste nothing; tell me and wait); heat, battery and charger. On a standby: paste nothing; once the journal shows `onLeaveStandby`, put the check's dialog up again. On a line of R5, a "Color passthrough cameras disconnected" line, or a process that differs: paste nothing; "If the tracking service is killed".

**No dialog while a check can be running:** none is open from pasting a check's block until its prompt is back and its watch has passed. In that time a standby of the headset, a chat message that asks to stop or names a passthrough or tracking change, or a line of R5: press Ctrl-C once in the run terminal if the check's process still runs, write down the time, and follow that check's "Every other end" (for R5's line: "If the tracking service is killed").

**The rule for Part U4.** Any change of the passthrough picture during a check or its watch: the passthrough rule; the next check does not run. A check that ends in any other way than expected, or with a value that differs from the expected end: keep everything, send it to me, do not repeat it, and wait. The 10-second check runs only if the probe ended as expected.

### U4.1. The probe's short run (about two seconds of the reader, metadata only)

**The probe's one dialog.** Question 1, header "Probe", its text in three parts. "(1 of 3)" beside "Go: on to the probe": "The camera work is stopped since the tracking service was killed on 20 December, and this check reopens nothing: it is the first of the two camera checks your update answer asks for before any camera step. The probe's short run is next: about two seconds of the camera reader, metadata only, the first contact with the updated camera service. Saved: the cameras' format and control settings and the calibration's byte count and digest, never the calibration itself; no image is read. Nothing is shown in the headset. The headset's hottest reading is <N> °C and the battery <N> % (charger <on / off>); the fan controller gave <N> over-limit warnings in the last two minutes. <The fan-limit sentence, when it applies.> Do you want to go on to it?"; "(2 of 3)" beside "Wait: ask me in five minutes": "How it goes: after you click 'Go' I type yes on the terminal only if it shows the notice beside the third answer, word for word. Sit as you are and watch the passthrough during it and for ten seconds after; I will ask you then. If the passthrough changes, or you want it stopped, take the headset off. Do not press the thumbsticks during a run or its watch (it switches the camera)."; "(3 of 3)" beside "Not today": the notice below, word for word. Labels: "Go: on to the probe" (on it you paste and type `yes`) / "Wait: ask me in five minutes" / "Not today" (no check runs; tell me). Question 2, header "Screens": "Is any screen showing the Frame's desktop, a window of it or the SteamVR mirror where the cameras can see it?" - "No screen in the cameras' view" / "Yes, a screen is in view". On "Yes": paste nothing, even after "Go"; ask "Please turn that screen off or out of the cameras' view." (header "Screens") with "Done: it is off or out of view" / "Not today"; on "Done", put the probe's dialog up again.

**The notice:**

> sightcircuit-camera-helper --probe-frames: activates this client's frame reader for both passthrough cameras (avCam0 and avCam1) and reads the metadata of up to 10 frame sets within 10 seconds, one pass every 200 ms. Metadata only; no images are read; this helper writes no file except one empty lock file; anything you redirect or publish falls under the owner's consent decision (licence section 3.2); if you remove the headset during the run, metadata reading continues until the time bound. Watch passthrough during the run and for at least 10 seconds afterwards.

**The command.** In the run terminal (the tmux pane outside your own service unit), the command block of "Phase B: the reader active for at most 10 seconds, metadata only" in the checkout's own `docs/guides/camera-probe.md`, with `--probe-frames 10 --max-seconds 10`; not the headset-removal sub-step. It is printed here as the guide has it at `779f0e7`, and it ran as written on the Frame on 2026-12-06 and 2026-12-07:

```bash
(
  set -e
  cd "$HOME/sightcircuit"
  test -z "$(git status --porcelain)"
  test -x artifacts/camera-helper/sightcircuit-camera-helper
  test -d "$XDG_RUNTIME_DIR"
  mkdir -p artifacts/camera-probe
  run="$(mktemp -d "$PWD/artifacts/camera-probe/phase-b-XXXXXX")"
  git rev-parse HEAD > "$run/revision.txt"
  cp artifacts/camera-helper/build-report.json "$run/"
  artifacts/camera-helper/sightcircuit-camera-helper --describe > "$run/describe.json"
  date -u +%Y-%m-%dT%H:%M:%S.%NZ > "$run/started.txt"
  set +e
  artifacts/camera-helper/sightcircuit-camera-helper \
    --probe-frames 10 --max-seconds 10 > "$run/probe.ndjson"
  echo "$?" > "$run/exit-code.txt"
  date -u +%Y-%m-%dT%H:%M:%S.%NZ > "$run/ended.txt"
  echo "Saved $run"
)
```

Paste the block alone, with nothing after it in the same paste: the helper takes the next line it reads as the typed answer. Compare the notice it prints with the text above. If equal, type `yes` at once and write down the time; if it differs, type `no` (the helper declines and reads nothing) and tell me. The block makes its own new run directory, so nothing of 2026-12-07 is touched.

**The watch.** 10 s after the block prints `Saved …`. No dialog before the prompt is back and the 10 s have passed. If the probe exits 124 (`watchdog_expired`), the watch is 30 s and the second check does not run.

**At once after the watch, one dialog:** header "Passthrough": "During the probe and the ten seconds after it, did the passthrough stay as it was (no freeze, black, grey, green, colour change or judder)?" - "Yes, it stayed as it was" / "No, it changed" (the passthrough rule). Header "Tracking": "During it, did tracking stay normal?" - "Yes, normal" / "No, not normal" (restart nothing; tell me and wait). Header "Headset off": "Did you take the headset off during it?" - "No" / "Yes".

**Then the readings:** R1 to R4; R5 and R7 with `SINCE` the time the dialog went up; R8; heat and load.

**Expected end** (as on 2026-12-07, E115): the block's `Saved` line and the run directory's `exit-code.txt` 0; in `probe.ndjson` the final record outcome `ok`, `exit_code` 0, `cleanup_ok` true, `passes` 10, `frame_sets` 10, `format_changed` false, `reader_activated` and `reader_deactivated` true, `pixels_read`, `images_saved`, `controls_written` and `led_written` false; the hello record's `core_limit_zero` and `not_dumpable` true; one format signature equal to that of 2026-12-07 (2 cameras, each `nv12_ubwc`, 2464 x 2464, `drm_format` 0x3231564e, modifier `0x0500000000000001`, 2 planes: offset 0, size 6,348,800, stride 2,560; offset 6,348,800, size 3,215,360, stride 2,560; lens model `kb_polar_spline`); the sequence step 12 at every gap; the controls digest `273bb3fd…7f22` at start and end and `red_recording_led_enabled` 0 at start and end; the calibration 4,181 bytes, SHA-256 `8d009df9…8f8b`. The digests' full values are in your record of 2026-12-07 (run directory `phase-b-kkTGe0`): compare with them.

**A value that differs, with a clean end** (the outcome `ok` with every claim as above, but a format, a sequence step, a controls digest or a calibration value other than 2026-12-07's): the updated camera service may give other values. It is not a failure of the probe, and it is waited on: send me the values, and do not run the second check until I have answered.

**Every other end.** Exit 1 with outcome `provider_unreachable` (the socket gone, or the updated service refusing this client): no pass and no frame set. Any other exit or outcome, `format_changed` true, or a claim other than above: keep the run directory and send me what is listed. In each case the second check does not run: tell me and wait. Do not ask the owner to open the application or its settings.

**Send me for the probe:** the values above and whether each equals 2026-12-07's; the run directory's name; the socket and its listener before and after, and the last lease line; the dialogs with their times; the time of `yes`; heat, load and battery before, at the `yes` and after; the readings listed; R11 from the dialog's time to the end of the watch.

### U4.2. The 10-second recognition check (nothing displayed)

Only if the probe ended as expected with every value equal to 2026-12-07's (or after my answer), and passthrough stayed unchanged through its watch.

**The check's one dialog.** Question 1, header "Check", in three parts. "(1 of 3)" beside "Go: on to the check": "The second camera check your update answer asks for is next; it reopens nothing else. The 10-second recognition check: the camera reader for 10 seconds, looking for the bottle through the region of the standard check, nothing shown. Saved: counts, the labels, scores and boxes it detects, timings and format metadata; no image. After you click 'Go', hold the bottle upright in the middle of your view, about half a metre (about 20 inches) away, and keep it there, still, until my next question appears, about 25 seconds after 'Go'. The headset's hottest reading is <N> °C and the battery <N> % (charger <on / off>); the fan controller gave <N> over-limit warnings in the last two minutes. <The fan-limit sentence, when it applies.> Do you want to go on to it?"; "(2 of 3)" beside "Wait: ask me in five minutes": "How it goes: I type yes on the terminal only if it shows the notice beside the third answer, word for word. Watch the passthrough during the check and for ten seconds after; if it changes, or you want it stopped, take the headset off. Do not press the thumbsticks during a run or its watch."; "(3 of 3)" beside "Not today": the notice below, word for word, and its bounds line. Labels: "Go: on to the check" / "Wait: ask me in five minutes" / "Not today". Question 2, header "Screens": the screen question of the probe, with its labels and its "Yes" branch.

**The notice:**

> sightcircuit-camera-helper --export-frames: activates this client's frame reader for the selected passthrough cameras and exports their frames, within the frame and time bounds shown below, to the parent process, which runs object detection on them. Detections are Camera Data. A recognition command saves counts, labels, boxes and timings only to the report you name and shows nothing; a display command shows the names of detected objects in the headset, with approximate arrows or as boxes drawn around them, and saves only the report you name (counts, labels, boxes and timings). Neither saves an image and neither shows a camera image. No camera control is written and the recording LED is untouched. The export ends on its bound, on a stop signal, when the headset is removed or on standby. Watch passthrough during the run and for at least 10 seconds afterwards, 30 seconds on the first run of a displayed step. Type yes to continue.

followed on the terminal by "Bounds: 50 frames, 10 seconds, 5 frames a second, cameras 0."

**The command**, in the run terminal (the short sitting-2 card's block with a new report name). The second line checks the name first:

```bash
mkdir -p artifacts/camera
test ! -e artifacts/camera/update-check-01.json &&
.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --seconds 10 --max-frames 50 --fps 5 --cameras 0 \
  --region 0.19,0.33,0.83,0.97 --rotation 90 --target-label bottle \
  --report artifacts/camera/update-check-01.json; echo "check exit $?"
```

If it prints only `check exit 1` at once with no notice, the name exists and nothing was launched: tell me, and do not run the check under another name. Otherwise compare the notice and the bounds line with the text shown in the dialog. If equal, type `yes` at once and write down the time; if not, type `no` and tell me. The run terminal then prints the report and `check exit 0`; do not send that print-out.

**The watch.** 10 s after `check exit`. No dialog before.

**At once after the watch, one dialog:** the probe's three questions with "the check" for "the probe" (headers "Passthrough", "Tracking", "Headset off"), and, header "Bottle": "When did you have the bottle up in the middle of your view?" - "From before I picked Go to the end" / "I raised it after picking Go" / "It was not up all the time" / "Not at all".

**Then the readings:** as soon as the prompt is back `pgrep -af -- '[-]-export-frames'; echo "pgrep exit $?"` (expect no line and `pgrep exit 1`); R1 to R4; R5 and R7 since the dialog went up; R8; heat and load.

**Expected end** (as on 2026-12-07 and 2026-12-20): `status: recognized`, no reason, `exit_code` 0; `frames_received` and `frames_processed` 50 with `helper_end.reason` `max_frames`, or 45 to 49 with an end at `max_seconds` and the bottle found in at least one frame (fewer than 45 frames is "Every other end"); `capture.helper_exit_code` 0; `cleanup_ok`, `core_limit_zero` and `not_dumpable` true; `images_saved`, `pixels_in_report`, `display_started` and `overlay_requested` false; report schema `5`; `prime_ms` a number; `capture.stream.ready.pixel_path` `gpu_convert`; `capture.stream.ready.build.build_commit` `779f0e76767c9c8f356990fae70d338829fa856e` and `build_dirty` false; `capture.contract_digest` checkout and helper both `947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b`. In how many frames the bottle was found is reported (2026-12-07: 44 of 50; 2026-12-20, the repeat: 45 of 50); a bottle not held up, by the owner's answer, is reported and decides nothing.

**The values the report shares with the probe** (the short card's block with this card's file name): expect two lines; say whether the second equals the first (cameras 2, controls `273bb3fd…7f22` at start and end, calibration `8d009df9…8f8b`) and whether it equals this card's probe. A value that differs from 2026-12-07's is waited on, as at the probe:

```bash
.venv-replay/bin/python -I -c 'import json,sys
for f in sys.argv[1:]:
    r=json.load(open(f)); s=(r.get("capture") or {}).get("stream") or {}; b=(s.get("ready") or {}).get("build") or {}; d=(s.get("end") or {}).get("digests") or {}
    print(f.split("/")[-1], "cameras", b.get("hello_camera_count"), "controls", d.get("controls_start"), d.get("controls_end"), "calibration", d.get("offline_cal"))' artifacts/camera/prep-check-01.json artifacts/camera/update-check-01.json
```

**Every other end** (any other status, exit or frame count, a `pixel_path` other than `gpu_convert`, with passthrough unchanged): keep the report, send me what is listed, and wait. No repeat on this card, except one on the owner's own asking when the bottle was not held up: then put the check's dialog up once more with its first sentence reading "The 10-second recognition check once more, this time with the bottle held up:" and the report name `update-check-02.json` in the command and the comparison; no third run.

**Send me for the check,** from the report, no pixels: status, reason, exit code, frames; `helper_end.reason` and `capture.helper_exit_code`; `pending_frames_replaced`, `stale_inputs_skipped`, `prime_ms`; `cleanup_ok`, `core_limit_zero`, `not_dumpable`; the detector; in how many frames the bottle was found and in which, its confidence range and the range of its boxes; `labels_seen`; `pixel_path` and `pixel_path_facts`; `capture.contract_digest`; the inference, processing and input-age p50, p95 and max; the wait for the first frame in ms (2026-12-07: 232.3 ms); the report's size and SHA-256; the comparison block's lines; the dialogs with their times; the time of `yes`; heat, load and battery; the readings listed; R11 from the dialog's time to the end of the watch. If a diagnostic line holds a file path, leave the path out.

**After Part U4,** report both checks to me in one message. Whatever their result, nothing further that opens a camera or displays anything is done: the camera track and the displayed steps stay stopped until the owner reopens them, which I put to the owner after reading your reports.

## Part U5, optional: ten quiet minutes on the updated platform (reported only; no camera of ours, nothing displayed)

I ask for it so that the updated platform can be laid beside 2026-12-12 and 2026-12-20 with nothing of ours running. It decides nothing and the owner may skip it.

U5.1. **The owner's word.** One dialog, header "Quiet watch": "One more thing, if you have ten minutes; you may skip it. Nothing of SightCircuit runs in it: no camera of ours and nothing shown. Please keep the headset on for ten minutes with the browser and any video closed, and just look around the room now and then, as in the 'look around' check after a run. I only read the headset's log for the lines that stood before each kill of the tracking service. If the view goes black or looks wrong, tell me afterwards; taking the headset off is always fine. The headset's hottest reading is <N> °C. Do you want to do it?" - "Go: ten quiet minutes" / "Skip it" / "Not now". On "Skip it": Part U5 is not done; say so in the report.

U5.2. **The ten minutes.** Write down the time of "Go" as `SINCE`. No dialog is needed open; read heat once a minute (your reading) and R2 at the start and the end. If a line of R5 appears: "If the tracking service is killed" (there is nothing of ours to stop).

U5.3. **After ten minutes,** one dialog: header "View": "During the ten minutes, did the view through the headset stay normal?" - "Yes, normal throughout" / "No, it changed" (the owner may type what they saw; send it); header "Headset": "Did you keep the headset on the whole time?" - "Yes" / "No, I took it off for a while".

U5.4. **Send me:** R11 since `SINCE`; R5 and R6 since `SINCE`; R9 at the start and the end; your heat readings by minute; R2 at the start and the end; the two answers. For comparison, your counts of 2026-12-12 and 2026-12-20 are in your message of 2026-12-20 (item b).

## If the tracking service is killed, and other stops

- **A kill or a restart** (a line of R5 beyond the boot's own start-up line, "killed by signal" in vrserver's text log, R2's process changed, or the owner's account of a black view) at any point of the card: if something of ours runs (a camera check, a build, a test, the validation), press Ctrl-C once in its terminal and write down the time; send no other signal, never `kill -9`; restart nothing (not SteamVR, not the tracking service, not the headset, not the step). Then, once the prompt is back and the journal shows the service up again or 60 s have passed, one dialog: header "View now": "Is the view through the headset the same as before?" - "Yes, the same as before" / "No, it changed" / "The headset is off; I cannot tell". Send me: the lines around the kill from the journal and vrserver's text log (the 64-bit-sized offset line and the "Late WM_DONE" line before it, if they stand), R11 for the ten minutes before it, R9, R10 for the new process, what ran in the ten minutes before, and the answer. Then wait for me: no further part is done. A kill on the updated platform is the most useful single fact this card can bring; say plainly what of ours had run since the boot.
- **Power**, before a part or a check with the charger not online or the battery under 50 %: one dialog, header "Power": "The headset is not charging, or its battery is under 50 %. Please put it on the charger." - "Done: it is charging" / "Not today". On "Done", read again.
- **A Bluetooth device connected** before a check's paste: paste nothing; one dialog, header "Device on": "A Bluetooth device, <its name>, is connected to the headset. Please switch it off." - "Done: it is off" / "Not today". On "Done" read R8 again; the name gone: put the check's dialog up again. A name other than the three paired ones, or a name still listed after a second showing: tell me and wait.
- **"Not today"** at any dialog: that part and those after it are not done today; nothing is staged or left running; tell me. The card stays in force for another day unless I say otherwise; on that day Part U0's readings are taken again first.
- **The headset restarts by itself, or a second update is offered or installs:** do nothing; tell me.

## What you report, and what waits for me

One message after each part: U0 (with the answer on the twice-daily check), U2, U3, U4 (both checks), U5. You go on without waiting when a part ends as it expects. You wait for my answer: after U0 if the boot id, the SteamOS build or the tree differs; after U2 before Part U4 if anything is not as U2.7 expects; at any stop in Part U3; after the probe if it did not end as expected or a value differs from 2026-12-07's; after the 10-second check in every case (nothing follows it but Part U5); after a kill or a restart; and wherever a step says "tell me and wait". After the card: the camera track and the displayed steps stay stopped; a new sitting needs my reading of these reports, the owner's reopening by dialog, and a card for the new platform's values.

## What is never done on this card

- Nothing displayed in the headset; no window of ours opened; no scope record staged; no acceptance run; no camera opened except by the two checks of Part U4, each on the owner's clicked "Go".
- No Arcturus application launched by you; outside Part U2 nothing asked that sends the owner into it. No setting of the headset, of Steam or of the application changed by you. No update checked, installed or rolled back; no restart of the headset, SteamVR, the tracking service or any process.
- No fetch, no pull, no package installed or upgraded, `.venv-replay` not rebuilt, no SDK fetched; no binary run other than the pinned ones.
- No dialog open while a build, a test, the validation or a camera check runs.
- No touch of the red LED's setting; no camera control written; no pixels, stills, previews, screenshots or calibration data saved or sent; no crash dump opened.
- `tests/test_frame_claude_install.py` never run. No evidence id assigned.

## Where the values come from

- The kills, their times, the lead and the limits: your reports of 2026-12-12 (E116) and 2026-12-20.
- The update's check, the state before, the two clicked dialogs and the mechanics: your message of 2026-12-20 beginning "the owner has already clicked here".
- The binaries' and the manifest's digests, the validation's time and the seven modules: Part A of the preparation sitting on 2026-12-07 (E115) and Part 0 of 2026-12-20.
- The probe's and the check's expected values: 2026-12-07 (E115: run directory `phase-b-kkTGe0`, `prep-check-01.json`) and the checks of 2026-12-20 (`sitting-2-check-01.json`, `sitting-2-check-02.json`).
- The blocks: `changes-and-sources.md` beside this card lists each block's origin and what was rehearsed; `rehearsal.md` has the cloud's results (not the Frame's).
