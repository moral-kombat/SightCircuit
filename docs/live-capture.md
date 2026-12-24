# Current work and acceptance

The goal is to show the wearer a box and a name for each object that the left camera
sees, while the normal passthrough view stays as it is. This page says what comes
next, the rules of a session with the headset, and what each acceptance row asks.

[Status](status.md) says what works and on what evidence. [Scope](poc-scope.md) holds the
owner's decisions. [Architecture](architecture.md) explains the design, and
the [glossary](glossary.md) the words and codes.

## Current work order

**Where it stands.** Camera boxes have been shown in the headset in short runs. The plan
now is called "the running program": the runs get longer step by step, up to runs that last
until the wearer stops them. Its first session was on 22 December 2026
([E118](evidence/e118.md), reported by the [Frame manager](glossary.md#people-and-sessions),
the agent session on the headset):

- A 10-second camera check found the bottle, the project's test object, in all 50 frames.
  Then came four runs of camera boxes, each set to at most 84 seconds.
- SteamVR's compositor and server stayed up through all four. The window's Stop ended one
  run; the others reached their own limit.
- With a bottle straight ahead, the wearer said that the height, the sideways place and
  the size of its box were right. Toward the edges, boxes sat too near the centre.
  Sometimes there were false detections, "but not a lot".

**Not seen yet:** a displayed run ended by taking the headset off, a displayed camera run
longer than 84 seconds, a final alignment, and the app's own window.

**Everything is stopped now.** Since that session ended, no camera run may start, and no
displayed step (one that shows something in the headset). Only the owner's click at the start
of the next session reopens them, and for that session alone.

Preparation that opens no camera and shows nothing is not stopped: offline tests, writing a
[checkpoint manifest](glossary.md#running-something-on-the-headset), `camera_hud --validate`,
pulling code and building. But every pull and every build on the headset needs the
[owner's word](glossary.md#people-and-sessions): a choice that the owner clicks in the Frame
manager's dialog.

**What the project may claim:** until the second session has gone well, "live boxes are back,
in short runs". After it, "the program is running".

### What comes next

**Session 2** (item RP4) runs the app: camera boxes that stay until the wearer presses Stop or takes
the headset off, for at most 30 minutes (step `LIVE`). The app has a window of its own, and the boxes
are drawn in the look of that window. All of it (items L32 to L35) is merged and tested in the cloud.
None of it has run on the headset.

The owner decided on 24 December that this session uses the app, not the older window first. They
typed this decision. A typed message can set the plan, but it does not open a session: session 2 still
waits for their click. Before the session:

1. The coordinator writes one page for the session and rehearses its commands in the cloud. The
   Frame manager works from that page. It also says where the second checkout lies and how to set
   it up. Four things are not settled yet and belong on it:
   - which region of the picture the runs use;
   - whether a 10-second camera check comes first on the new build;
   - who ends the run of 100 seconds: the wearer, as in the plan, or its own limit. If the wearer
     stops it earlier, it is not settled whether it counts for
     [rule 7](#the-running-program-2026-12-22) below;
   - whether the wearer is asked the [five questions](guides/camera-hud.md#the-questions-after-close)
     once or for each run, when one window makes several.
2. On the owner's word, the Frame manager builds the camera helper, the overlay bridge and the
   presence watcher on the headset from the revision with #204 (`14967ff`), in a second checkout.
   The [guide](guides/camera-hud.md#the-operators-rebuild) has the build commands.
3. The Frame manager writes and verifies a new checkpoint manifest there. The helper's GPU
   query must pass.
4. The build that is on the headset now, made from commit `779f0e7`, stays untouched. It is
   the way back if the new build fails.
5. The Frame manager checks that the camera service is running: its
   [socket](guides/camera-probe.md#before-a-probe) must be there. If it is missing, the Arcturus
   application has to be opened to bring the service back. Only the owner may do that. Opening it
   also installs the update that is waiting. Then the [four checks after an
   update](guides/camera-hud.md#the-operators-rebuild) come before the first run, among them a new
   manifest and a 10-second camera check.

The runs. In the plan the wearer ends each of them:

1. A first run. The wearer takes the headset fully off for about ten seconds, and that must end
   the run.
2. A run of 100 seconds.
3. Free use, in runs of up to 12 minutes, so that the wearer's Stop can come after ten minutes. The
   wearer can start again from the app at most twice.
4. A longer run, if the owner wants one.

**The alignment** is five numbers that place the boxes on their objects: stretch across, stretch
up-down, move across, move up-down, turn. It starts at `1.05,1.1,0,0.055,0`. No run has used these
numbers yet. The coordinator chose them from two sets that the wearer [judged in session
1](reference/box-panel.md#the-alignment). At `1,1,0,0.05,0` boxes near the edges sat too near the
centre. At `1.1,1.1,0,0.055,0` they went too far out at the sides, but upward they were right. So
the stretch across is halfway between the two, and the rest is as in the second. The wearer judges
the new numbers in session 2. They belong to the region of session 1, `0.19,0.33,0.83,0.97` turned
90 degrees. Another region needs other numbers.

Session 2 is done when taking the headset off has ended the first run, and the wearer's Stop
has ended a run of 10 minutes or more with the view normal.

**The app** has plain pages, one large Stop and plain names on the boxes. The
[guide](guides/camera-hud.md#the-apps-window) describes its pages.

- The boxes have the [window's look](reference/box-panel.md#the-apps-look): cyan frames, and names in
  capitals. Where two boxes overlap, the larger one's line turns magenta where it runs through the
  smaller one. The wearer says whether the names are easy to read.
- The session's click says how many runs the window may start.
- Saved settings and moving the boxes from the window are not built.

**A third session** follows only if the boxes still sit too far off to be useful, or if
something fails.

<a id="the-running-program-2026-12-22"></a>

### The running program: rules of a session

1. **One click by the owner per session.** It is given in the Frame manager's session, at
   the start. Its text says what it reopens, what it skips and what will run. Until then
   everything stays stopped. A typed message is not that click.
2. **Every displayed run has its own one-run record**, a file on the headset that lets this run
   through, once. Every [gate](glossary.md#running-something-on-the-headset), a software switch that
   keeps live display closed, stays closed. No pixels are saved. The wearer is seated and the charger
   is connected.
3. **The wearer has two stops:** the window's Stop, and taking the headset off. The second works
   only in a run with a presence watch: a small program then ends the run when SteamVR reports
   that the headset came off. Runs with camera boxes always have one. A run that shows only
   made-up boxes or a test picture has none of its own. The 10-second camera check runs at a
   terminal and has neither stop, unless it is given the presence watcher. The Frame manager ends
   it with Ctrl-C when the wearer asks.
4. **If the headset's tracking service is killed**, the run in progress must be ended. The program
   does not watch that service, so the run may go on: the wearer presses Stop, or the Frame manager
   presses Ctrl-C. That run is discarded. If the kill comes during the watch after a run, that run
   is discarded too. The session goes on once the owner clicks that the view looks normal.

   These end the session: a crash of SteamVR's compositor or server; a view that turns green,
   freezes or stays black for more than a minute; any other unexplained change of the view.
   Camera runs and displayed steps are then stopped until the owner reopens them.
5. **If the Arcturus application was open**, the camera is used only once it has been closed
   for five minutes and the owner says the view looks normal.
6. **There is no temperature limit, but there are readings.** Before the first run and after
   each run the Frame manager reads temperature, throttling, battery, charger, and the
   process numbers and start times of SteamVR's compositor, server and tracking service.
   - If the headset is slowing itself down, no new run starts. It rests, off the head, until
     a reading is clear. If it is still not clear after ten minutes, the owner is asked by
     dialog whether to go on. This is a pause, not a stop.
   - In session 2 a small program may also take readings every 10 seconds during the long runs,
     if the session's click names it. The repository has [a sampler for
     this](reference/pipeline.md#run-context-sensor-sidecar), but no record shows it running on
     the headset.
   - Between two runs of one app window, the app takes these readings itself. It starts no
     further run if the compositor or the server has changed or cannot be read, if the
     headset is slowing itself down, or if the charger is off. Heat or charger values that
     it cannot read are only noted as missing in the report.
   - During a run the app reads every 15 seconds to show a warning. That stops nothing and is
     in no report.
   - The Frame manager still reads before that window's first run and after its last, and
     between runs whatever the app's reports leave out.
7. **No run longer than 100 seconds** starts until two things have been seen on the headset:
   taking the headset off ends a displayed camera run, and a 100-second run of camera boxes
   ends with SteamVR's compositor and server still the same processes. Neither has been seen
   yet. The program does not enforce this rule; the people do.
8. **The Frame manager works from one page** from the coordinator, sent only after its
   commands have been rehearsed once in the cloud. The evidence record of the session is
   written afterwards, from the saved reports. The next session does not wait for it.

**What one click covers.** The click covers that session and the runs its text names. It
opens no gate, accepts no acceptance row and does not carry over to another session. A run it
does not name needs a new approval. So does a repeat after a failure, with one exception: if its
record is [still unspent](guides/camera-hud.md#is-the-record-spent), that record is used again, on the
owner's word. The wearer still presses Start for each run.

**Whose rules these are** (the [scope page](poc-scope.md#architecture-decisions-2026-11-07) has the
decisions):

- The owner chose the one click per session, going on after a kill of the tracking service, the five
  minutes, and the short page with the record afterwards.
- The coordinator chose where the click is given and what it says, the seated wearer, the one-minute
  limit for a black view, discarding a run when the kill came in the watch after it, and rules 6
  and 7. In rule 8 the owner asked for "one quick check"; the rehearsal in the cloud is the
  coordinator's reading of that.
- Rules 2 and 3 and the rest of rule 4 are older.

**For every camera run and displayed step:**

- Nothing on the headset is run from the cloud.
- No screen that shows the headset's desktop, the replay window or the SteamVR mirror may be in
  the cameras' view.
- After an update of SteamOS, SteamVR, Mesa (the graphics drivers) or the Arcturus application, four
  checks come before any other camera run or displayed step: the camera helper's `--describe`, its
  `--query-gpu`, a new manifest and one 10-second camera check
  ([how](guides/camera-hud.md#the-operators-rebuild)).
- After each run the wearer watches the view for 10 seconds. The watch is 30 seconds for a displayed
  step that has had no clean run since 2 December 2026, such as `LIVE`, and after a camera probe that
  hung (`watchdog_expired`).
- Only a change in the passthrough picture itself counts as a change of the view. Our own
  panel appearing, updating or expiring does not.

If something goes wrong, the wearer presses Stop. If they cannot see it, the headset comes off and
the Frame manager presses Ctrl-C. The guide has the
[signs and the steps](guides/camera-hud.md#when-something-goes-wrong).

### Open items

| Item | What is open | Who | Waits for |
| --- | --- | --- | --- |
| Build for session 2 (L32 to L35) | The build and manifest described above | Frame manager | The coordinator's page, and the owner's word for the pull and the build |
| Session 2 (RP4) | The runs above. The first must end because the headset comes off, which has not been seen yet in a run that shows something | Owner, Frame manager | The build and the owner's click |
| Kills of the tracking service (L31) | Why it happens; whether it is a pattern that the last two came about 80 seconds after a run of ours had ended; whether our own code should watch for it | Coordinator | Nothing. Rule 4 covers it meanwhile |
| Acceptance rows G8, G9, G10 | The acceptance runs of [stable version 1](#stable-version-1) | Owner, Frame manager | The owner taking the acceptance up again |
| Opening the gates (L13) | A reviewed change of the gate table; not prepared | Coder session, owner | G7 to G10 accepted, then the owner |
| Update of the Arcturus application | It is waiting on the headset | Owner only | The owner's choice of day |
| Baseline recorder (L19): a script on the headset that notes what has changed there | It logs `unknown` for the program Camera Switch. It has to look where the camera service is started from. On 6 December that was the Arcturus application's own folder ([E111](evidence/e111.md)) | Frame manager | The owner's word |
| Small known defects (L12, L28) | Listed under [known limits](reference/camera-hud-command.md#known-limits), and one each with the [camera helper](reference/camera-helper.md#stops-and-hung-calls) and the [overlay bridge](reference/overlay.md#expiry). None blocks a step | Coder session | A later build |
| Install-script test (L12) | `tests/test_frame_claude_install.py` failed once on ARM64 CI: a temporary folder was left after a burst of signals. The cause is unknown. The owner left it parked | Not assigned | It fails again |
| Unit tests on the headset | The guarded agent's run was ended by its limit of 1,800 seconds before it printed a summary. Its output showed about 46 marks for failed tests, without the tests' names ([E118](evidence/e118.md)) | Not assigned | The coordinator |
| Second run of the agent guard test | A revised set of checks ([E92](evidence/e092.md)) | Owner, Frame manager | A new approval; not scheduled |
| Detector comparison (C5, C6) | Six stills so far ([E93](evidence/e093.md)) | Owner | On hold; the owner's word |

<a id="decisions-still-needed-from-the-owner"></a>

### Decisions waiting for the owner

**For session 2**

- The session click: which runs it names, how many runs the window may start, whether a longer run
  follows, and whether a small program takes readings during the long runs.
- The final alignment, from what the wearer sees.

**Whenever the owner wants**

- Three questions about the app:
  - May an icon open it, so that its Start counts as the approval of a run?
  - May one short notice page per session replace the two notice pages per run?
  - May a small "on" mark show in the headset?
- When the Arcturus application takes its waiting update, and whether updates are held back
  again after that.
- Whether the G9 run of 12 December ([E116](evidence/e116.md)) meets its row. For stable version 1
  the step has to run again in any case.
- When the acceptance of stable version 1 is taken up again.
- Whether our own code should watch the tracking service. It would cost a code change, a
  rebuild and a review.
- Whether the read-only check of the headset, twice a day, is set up again. It ended when the
  headset was restarted for its update.

**Later; none of these blocks a session**

- Opening the gates, asked again after stable version 1 is tagged. After that: a pause
  instead of an end when the headset comes off, and the use of the right-hand camera too.
- Taking up the detector comparison again. Its rule still speaks of a chair, not a bottle.
- Deleting the mirror route's mask code.
- From the camera SDK's terms, which ask that image processing stops when the headset comes off:
  what shows that somebody wears it, once nobody attends the runs? And do rehearsal recordings made
  with the Arcturus application count as Camera Data?
- Also from those terms: the long-term status of the mirror, and of the camera routes that do not
  use the SDK (the paused capture track and the shared-memory reader).
- Whether the camera helper may be built with another compiler than the headset's own, such as the
  one in the Steam Runtime 4 image
  ([question 8](history/2026-11-09-arcturus-sdk-input-review.md#owner-decisions-in-priority-order)).
- The old scheduled task "Frame update check". The owner wants it off. No record says that it
  is, and if it still runs it can pull new code onto the headset.

### Diagnostics that stay available

"Available" does not mean approved. These are stopped like everything else. The session's click
must name each run, and each run needs a record of its own:

- step L-D3, synthetic boxes without the camera;
- step L-D2, a picture on the panel to see whether the camera picks it up;
- step B4, target boxes that measure the alignment. It has never run on the headset. Session 1
  set the alignment by hand;
- the older edge strip with names only, which has no acceptance run of its own.

`mirror_recognize` and `mirror_check` also stay, as diagnostics that show nothing and open no
camera. Whether one may run while everything is stopped is not settled: ask the coordinator first.

### Stable version 1

**Suspended since 22 December 2026, not cancelled.** The coordinator did this on the owner's typed
direction; it is not one of the owner's decisions. This is the definition the owner accepted on 6
December, kept for when the acceptance is taken up again.

Stable version 1 is one frozen build, tagged `stable-1`, on which the owner has accepted rows
G8, G9 and G10, after step B4 and the first camera boxes (L-D4) have met their own conditions. It
would show that old boxes leave the view, that the panel does not freeze, that a bottle is named for
60 seconds with the head still, that taking the headset off ends a run, and that every end leaves
SteamVR running.

- Every counted run uses the same commit, manifest and platform, and starts from the headset
  window. Each run cleans up completely, and the bridge ends step by step [with its set
  waits](reference/overlay.md#how-a-run-ends).
- SteamVR's compositor and server stay the same processes through the watch after each run. If they
  change in L-D4 or L-D5 only because SteamVR went to standby after the headset came off, that is
  reported and the owner is asked again about those two runs.
- An update between counted runs means repeating the earlier ones.
- The commit is tagged with its checks green on x86_64 and ARM64, any retry reported. A note names the
  platform builds it was accepted on. The version in `pyproject.toml` stays 0.1.0.
- Speed is measured and reported, with no new limit. Making the boxes faster, for example with ten
  updates a second, is the first work after the tag and not before it: it would change what G8 and
  G9 were written for.
- The steps run in the order L-D3, L-D2, B4, L-D4, L-D5.
- It was to look through the region `0.07,0.33,0.93,0.97` turned 90 degrees, not the one session 1
  used.
- It would not show that the program works every time, after a later update, or while the head
  turns.

It stopped after two sittings. The first ran the synthetic boxes and a run ended by Stop
([E116](evidence/e116.md)). The second ended when the tracking service was killed, before
step L-D2 ([E117](evidence/e117.md)). No run counts for it today, because SteamOS has been updated
since both.

Set aside with it: the order of the steps, the rule of one sitting and one build, its cards, and
its checks after a platform change beyond the four named above.

Two of its answers still hold: only a choice clicked in the Frame manager's dialog is the owner's
word, and rule 5 above. The [acceptance steps](guides/camera-hud-steps.md#the-six-rules) keep its six
rules on what follows what.
The full plan is in the [snapshot](history/live-capture-2026-12-24.md#stable-version-1).

<a id="unchanged-or-held"></a>
<a id="lane-r-retiring-the-mirror-route"></a>

### Held and later

- **Opening the gates** (L13) would allow camera input and display output only for
  `camera_hud`, the left camera and the box panel. The mirror and hardware mapping stay closed. A run
  would then need no one-run record, but it would still be attended, limited in time and started by
  hand. Whether each run still needs the owner's word is part of that question.
- **Retiring the mirror route's code** waits until G10 is accepted and the gates are opened. In
  order: set `hud_marker_check`, `hud_marker_observer` and `fallback_measure` aside and make the live
  runtime refuse its mirror mode (R2); delete the mask code and the hardware-mapping gate, with the
  owner's go (R3); retire the documents (R4).
- **A smaller camera export** (N3), cropped or scaled down in the helper, is a candidate and not
  scheduled. A frame is about 18 MB today. It is the first thing to build if the runs' step times, the
  400 ms limit from capture to display, or heat call for it. It needs a rebuild and a review.
- **Boxes that stay put when the head turns** come first in the next phase. Labels fixed in the
  room and depth come later still.
- **The camera's own calibration data stays unused**, by the owner's decision. The question comes back
  only if the measured error of the boxes calls for it.
- **The capture-provider track** is [paused](reference/capture-provider.md).

<a id="camera-display-work-order-adopted-2026-11-16"></a>
<a id="lane-l-live-label-display-from-the-sdk-camera"></a>
<a id="box-display-scope-change-adopted-2026-11-24"></a>
<a id="lane-b-the-box-panel"></a>
<a id="engineering-assessment-work-order-lane-t-adopted-2026-12-03"></a>
<a id="architecture-plan-work-order-2026-11-07"></a>
<a id="implementation-and-evidence-reconciliation"></a>
<a id="offline-review-follow-ups"></a>

### Finished work orders

These are finished, or replaced by the running program. What is still open from them stands above,
under open items, decisions waiting for the owner, and held and later. The full text is in the
snapshot of 24 December.

| Work order | Outcome |
| --- | --- |
| [Camera display](history/live-capture-2026-12-24.md#camera-display-work-order-adopted-2026-11-16), lane L, 16 November | Built. The input is the left camera, in place of the SteamVR mirror |
| [Box panel](history/live-capture-2026-12-24.md#box-display-scope-change-adopted-2026-11-24), lane B, 24 November | Built. Boxes over the scene replace the edge strip |
| [Engineering assessment](history/live-capture-2026-12-24.md#engineering-assessment-work-order-lane-t-adopted-2026-12-03), lane T, 3 December | Done |
| [Architecture plan](history/live-capture-2026-12-24.md#architecture-plan-work-order-2026-11-07), 7 November | Done or retired. The tracking reporter was never merged; it is on the branch `work/native-tracking-reporter-unintegrated` |
| [Mirror route](history/live-capture-2026-12-24.md#the-mirror-route-history) | Replaced on 16 November. Its two diagnostics stay |

### After a merge

A pull request writes its own row on this page as it will read once merged, with what is next
for the item. What is learned only afterwards goes into the
[completion notes](history/work-order-completions.md), not here.

A device report, a reopening, a stop or a change of a gate also updates `current_account` in
`docs/status-data.json`, in the same pull request.

## Edge HUD acceptance gates

The title is older than the design: rows G7 to G10 are about the camera and the box panel. Each of
these four passes only on a report from the headset, recorded as a numbered evidence entry and
accepted by the owner. For them, offline tests, CI and a clean exit are not enough. A failed run
stays on record and is looked into before a changed run is proposed.

| Row | What it asks | State |
| --- | --- | --- |
| G1. synthetic mask and expiry | Mask and expiry work in software (mirror route) | Passes offline ([E69](evidence/e069.md), [E74](evidence/e074.md), [E78](evidence/e078.md)) |
| G2. lifecycle and cleanup | Runs end cleanly, reports are truthful, and the owner has rehearsed a recovery | Closed on 3 November 2026 ([E79](evidence/e079.md)). The cause of the green view is unknown, and the rehearsal does not prove that the recovery cures it |
| G3. mapping observed on Frame | The panel is found and measured in the mirror | Superseded. No attempt was accepted ([E75](evidence/e075.md), [E83](evidence/e083.md), [E89](evidence/e089.md), [E90](evidence/e090.md)) |
| G4. mapping qualified | The mirror mapping is proven | Superseded, never run |
| G5. feedback exclusion and physical expiry | The mirror route ignores its own output | Superseded, never run |
| G6. combined live HUD | The mirror route's 60-second run | Superseded by G10 |
| G7. presence stop and coverage (camera) | Taking the headset off ends a camera run that shows nothing, and the bottle is found | Met on 28 November 2026 ([E106](evidence/e106.md)). Not shown by it: detection at a true 1 m, and the same stop with a display |
| G8. coexistence and no feedback (camera) | The camera does not see what the headset shows (step L-D2) | Open: not run |
| G9. real-output expiry and soak | Old boxes disappear on time through a longer run (step L-D3) | Open: run twice. The owner decides whether the first run meets it ([E116](evidence/e116.md)); the second does not count ([E117](evidence/e117.md)) |
| G10. combined camera HUD | The 60-second acceptance run (step L-D5) | Open: not run |

A run of the running program counts toward no row unless the owner later says so.

**The gates in the code.** [`sightcircuit/gates.py`](../sightcircuit/gates.py) holds four
gates. All are closed.

- Hardware mapping requires G4.
- Live image input is lifted by G4, G5 and G6. It keeps out images that are not synthetic, from
  any source feeding the generic live pipeline (`run_pipeline`, which refuses the camera too)
  and from the mirror feeding the HUD path.
- Camera input, SDK camera frames feeding the HUD path, is lifted by G7, G8 and G10.
- Real HUD output is lifted by G8, G9 and G10.

Only a reviewed code change opens a gate, after its evidence exists. No flag, environment
variable, typed answer or edited file does. While the gates are closed, a
[one-run record](reference/one-run-record.md) lets one displayed run
through; a repeat needs a new record. The record guards against mistakes. The authority is the
owner's approval.

### What the open rows ask

These numbers are the owner's. If another page differs, this one counts.

**G8: the camera does not see what the headset shows** (step L-D2)

- The bridge shows a public picture of horses at the box panel's place and size, opaque: 0.9 m
  wide at 0.75 m, in the middle of the view. The wearer is seated. It updates 5 times a second
  for at least 120 seconds; the documented run is 130 seconds with 650 scheduled updates.
- The picture does not freeze: `updates.acknowledged_presented` is at least 600,
  `updates.acknowledged_refused` and `updates.unacknowledged` are 0, and the wearer says Yes to
  "Was the picture of horses solid, hiding the room behind it?" (`final_answers.picture_solid`).
- Some updates may be replaced by newer ones (`updates.replaced`). The report then says
  `complete: false` and the command exits 1. That alone does not fail the row. The same two signs
  can also come from an unclean end of the bridge, which fails the row, or from a run that ended
  early. For an early end the counts above decide.
- A camera run beside it, through the region and rotation of the displayed runs, reports no
  `horse` while only the panel shows the picture. It reports at least one `horse` when the same
  picture is put in the cameras' view for the last 10 seconds.
- That second picture is on a fixed monitor that shows nothing else, fed by another device. It
  stays black until the wearer's key presses at the window's second cue. How far away the wearer sits
  is set-up, not a condition. The last plan had 0.50 m, and never under 0.30 m. Before a later
  sitting the owner is asked again which monitor to use.
- Inference p95 is at most 200 ms with the bridge running. Both programs end cleanly. The
  passthrough around the picture is unchanged.

A pass holds for the scene and the panel that were tested.

**G9: old boxes disappear on time** (step L-D3, synthetic boxes, no camera)

- It counts only on the box panel: `camera_hud --synthetic-boxes`, 5 updates a second for at
  least 75 seconds, with at least 375 acknowledged updates at 512x512.
- The wearer confirms four things: the largest box is at the top left and wider than tall; the
  room is visible between the boxes; the counter in the centre goes on after the first stop; the
  panel is gone at each of the three stops.
- Each of the three stops has a `frame_expired` record. The hide is called within one 20 ms poll
  of the deadline, which is 1,000 ms after the last frame was observed. `hide_returned_ns` is within
  250 ms after the deadline, and `hide_ok` is true. The runtime's settled reading says that the panel
  is not visible (`settled_within_allowance`). The reading taken at once after the hide
  (`api_visible_after_hide`) may still say visible; it is reported and not judged.
- Nothing is displayed past its deadline. The cleanup is clean. Passthrough and tracking are
  normal during the run and the watch after it.

**G10: the 60-second acceptance run** (step L-D5)

- It counts only on the box panel, started from the headset window, after steps L-D4 and B4. It
  uses the region B4 was given and the alignment B4 found for it (its `given` solution).
- The bottle, within 1 m and inside that region, is boxed and named for at least 90% of 60 seconds in
  a row, with no gap over 2 seconds. The wearer agrees.
- With the head still, the wearer judges the box at five places: centre, left, right, up and down.
  It must be on the bottle at the centre, and on or touching it at the other four. "On" means that
  the bottle's middle is inside the box; "touching" means that they overlap.
- The box is gone within the one-second expiry when the bottle leaves the view, and the panel is
  hidden when the headset comes off. The report lists when the label was shown. That is compared with
  the time of the window's cue. If the list shows a late end, the wearer's answer decides.
- Nothing is displayed past its deadline. The input age is at most 1,000 ms, as a maximum over the 60
  seconds: no box is shown from a camera frame older than that. Inference and processing p95 are at
  most 200 ms each. Capture to display is at most 400 ms at p95.
- Passthrough and tracking are normal during the run and the watch. Every program ends cleanly
  with a truthful report. A green view aborts the run.

It claims nothing about head turns.

<a id="lane-l-device-steps"></a>

### The steps on the headset

| Step | What is shown | Camera | Longest run | Row |
| --- | --- | --- | --- | --- |
| L-D1, with its preparations L-D1a ([E101](evidence/e101.md)) and L-D1b ([E103](evidence/e103.md)) | Nothing | Yes | Finished; not repeated | G7 |
| L-D3 | Synthetic boxes | No | 120 s | G9 |
| L-D2 | A picture of horses | Yes, beside it | 180 s | G8 |
| B4 | Target boxes for the alignment | Yes, beside them | 120 s | None |
| L-D4 | The first camera boxes | Yes | 40 s | None |
| L-D5 | Camera boxes, the acceptance run | Yes | 100 s | G10 |
| `LIVE` | Camera boxes until the wearer stops them | Yes | 1,800 s | None |

In the acceptance, B4 needs L-D2; L-D4 needs L-D3, L-D2 and B4; L-D5 needs L-D4 and B4.

**L-D4** uses the region B4 was given, turned 90 degrees, and the alignment B4 found for it (its `given`
solution). It passes when:

- the bottle is boxed and named;
- the wearer turns away at least three times, and each time the box is gone within about 2 seconds. If
  the report shows a later end, the wearer's answer decides;
- the headset comes off once at the end, and the run ends as `presence_ended` with the panel hidden
  within 250 ms of SteamVR's signal or already blank (`end.tile_already_down`);
- the p95 times are at most 200 ms.

Where the box sits is noted, not judged. The run does not count as G10.

B4 has conditions of its own, in the
[acceptance steps](guides/camera-hud-steps.md#the-alignment-targets-by-window-b4).

### Acceptance evidence

The record of a counted camera run holds:

- the exact revision, the camera, the picture format and the panel's layout;
- how each program ended and cleaned up, apart from anything the wearer did to recover;
- the p50, p95 and maximum of input age, inference, processing and output age, with their unit and
  clock;
- the helper's ready and end records, format data only;
- the marks and the counts-only summaries (G7, G8);
- every `frame_expired` record with its hide times (G9, G10);
- the offset between the camera's exposure time stamp and the time the helper took the frame over. The
  two clocks differ, so this is not a delay;
- how long each name was shown, and the longest gap (G10);
- what the wearer saw.

It never holds a pixel, a still, a preview or a calibration value. The
[acceptance steps](guides/camera-hud-steps.md#what-to-send) say how to fill in the
[report template](templates/camera-hud-device-report.json). The older
[mirror template](templates/hud-device-validation-report.json) belongs to rows G3 to G6.

## Risks

- **Feedback is unproven** (G8). If the camera sees what the headset shows, the boxes feed back
  into the detection.
- **Accuracy is not measured.** After session 1 the wearer said: "Sometimes it's making false detects,
  but not a lot." Names other than the bottle were shown for up to 61 seconds in a run. Nobody
  compared them with the room.
- **Boxes trail in a head turn**, by up to 400 ms, which is about 12 degrees at 30 degrees a
  second. So far a frame took 159 to 255 ms (medians) from the camera to the bridge's display call
  ([E109](evidence/e109.md), [E118](evidence/e118.md)). Boxes are also off for things nearer or farther
  than the alignment's distance, because the camera is not at the eye.
- **Boxes low in the view are cut off at the bottom** ([E118](evidence/e118.md)). The coordinator reads
  this as the panel's lower edge. That has not been checked.
- **The headset's tracking service has been killed four times** around our sessions
  ([E116](evidence/e116.md), [E117](evidence/e117.md), [E118](evidence/e118.md)), never during a run
  and once in the watch after one. Each time SteamVR had it running again after 15 to 16 seconds. The
  cause is unknown, and so is whether our runs contribute.
- **SteamVR's compositor crashed** as the first camera-box run ended, on 28 November
  ([E109](evidence/e109.md)). It has not happened again at the end of a run since the bridge's ending
  was rebuilt. It did crash on 22 December as the headset woke, hours before the session and with no run
  of ours on record before it that day ([E118](evidence/e118.md)).
- **Long runs are untried.** Others report that overlay pictures freeze after about 200 updates.
  Here runs of 400 updates kept updating ([E81](evidence/e081.md), [E116](evidence/e116.md)), but
  nothing near 10 minutes has been tried. In session 1 the battery fell from 99 to 97 % although the
  charger was connected.
- **A worn headset kept very still** might look to SteamVR like one that is off, which would end the
  run ([E101](evidence/e101.md)). It did not happen in session 1's runs of 84 seconds.
- **A camera run was once ended by a click on Stop** that the wearer says they did not make, on 7
  December ([E115](evidence/e115.md)). Which inputs can click the window is unknown. It has not
  happened again.
- **If the overlay bridge itself is killed**, nothing of ours can take the panel down. Whether
  SteamVR removes it has not been seen.

## Earlier sections

<details>
<summary>Older links to this page lead here</summary>

From the page as it was on 24 December 2026:

- <a id="the-mirror-route-history"></a>[The mirror route](history/live-capture-2026-12-24.md#the-mirror-route-history)
- <a id="critical-path"></a>[Critical path of the mirror route](history/live-capture-2026-12-24.md#critical-path)
- <a id="camera-display-decisions-answered-2026-11-16"></a>[Camera display decisions](history/live-capture-2026-12-24.md#camera-display-decisions-answered-2026-11-16)
- <a id="progress-2026-11-07-evening"></a>[Progress on 7 November](history/live-capture-2026-12-24.md#progress-2026-11-07-evening)
- <a id="synthetic-input-and-feedback-contract-review"></a>[Synthetic input and feedback contract](history/live-capture-2026-12-24.md#synthetic-input-and-feedback-contract-review)
- <a id="choose-a-frame-provider"></a>[Choosing a frame provider](history/live-capture-2026-12-24.md#choose-a-frame-provider)
- <a id="vendor-interface-questions"></a>[Vendor interface questions](history/live-capture-2026-12-24.md#vendor-interface-questions)

From the page as it was on 7 November 2026:

- <a id="live-capture-plan"></a>[Live capture plan](history/live-capture-2026-11-07.md#live-capture-plan)
- <a id="scope-decision-2026-10-27"></a>[Scope decision, 27 October](history/live-capture-2026-11-07.md#scope-decision-2026-10-27)
- <a id="october-26-evening-handoff"></a>[Handoff, 26 October](history/live-capture-2026-11-07.md#october-26-evening-handoff)
- <a id="minimum-live-poc-and-october-26-target"></a>[Minimum live proof of concept](history/live-capture-2026-11-07.md#minimum-live-poc-and-october-26-target)
- <a id="offline-work-order"></a>[Offline work order](history/live-capture-2026-11-07.md#offline-work-order)
- <a id="next-deliverable-mirror-diagnostic"></a>[Mirror diagnostic](history/live-capture-2026-11-07.md#next-deliverable-mirror-diagnostic)
- <a id="next-dedicated-camera-deliverable-capture-only-reader"></a>[Capture-only reader](history/live-capture-2026-11-07.md#next-dedicated-camera-deliverable-capture-only-reader)
- <a id="offline-provider-work-while-the-frame-is-unavailable"></a>[Offline provider work](history/live-capture-2026-11-07.md#offline-provider-work-while-the-frame-is-unavailable)
- <a id="next-engineering-step-capture-worker-supervision"></a>[Capture worker supervision](history/live-capture-2026-11-07.md#next-engineering-step-capture-worker-supervision)
- <a id="steamvr-service-control-acceptance"></a>[SteamVR service control](history/live-capture-2026-11-07.md#steamvr-service-control-acceptance)
- <a id="producer-synchronization-review-and-next-checkpoint"></a>[Producer synchronization review](history/live-capture-2026-11-07.md#producer-synchronization-review-and-next-checkpoint)
- <a id="next-provider-step-query-gpu-capabilities"></a>[GPU capability query](history/live-capture-2026-11-07.md#next-provider-step-query-gpu-capabilities)
- <a id="first-live-device-trial"></a>[First live device trial](history/live-capture-2026-11-07.md#first-live-device-trial)
- <a id="connect-the-working-application"></a>[Connecting the working application](history/live-capture-2026-11-07.md#connect-the-working-application)

</details>
