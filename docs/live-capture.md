# Current work and acceptance

The goal is to show the wearer a box and a name for each object that the left camera
sees, while the normal passthrough view stays as it is. This page says what comes
next, the rules of a session with the headset, and what each acceptance row asks.

[Status](status.md) says what works and on what evidence. [Scope](poc-scope.md) holds the
owner's decisions. [Architecture](architecture.md) explains the design, and
the [glossary](glossary.md) the words and codes.

## Current work order

**Where it stands.** Camera boxes have been shown in the headset in short runs. The plan now is
called "the running program": the runs get longer step by step, up to runs that last until the
wearer stops them. Seven sessions have run. The [Frame manager](glossary.md#people-and-sessions),
the agent session on the headset, reported them all:

- **Session 1,** 22 December 2026 ([E118](evidence/e118.md)): four runs of camera boxes in the
  older window, each set to at most 84 seconds. With a bottle, the project's test object, straight
  ahead, the wearer said that the height, the sideways place and the size of its box were right.
  Toward the edges, boxes sat too near the centre.
- **Session 2,** 24 December ([E119](evidence/e119.md)): the app's first six runs on the headset,
  the longest 4 min 53 s. Taking the headset off ended one, the wearer's Stop two. The wearer said
  that many boxes had no bottom line, that there were "a lot of false detects", and that the boxes
  seemed "jittery".
- **Session 3,** later that day ([E120](evidence/e120.md)): one run of 100 seconds, with gliding
  boxes and the other recognizer, `yolox-nano`. By the wearer's clicks the boxes moved "Smooth"
  and there were "Fewer" wrong names.
- **Session 4,** 25 December ([E121](evidence/e121.md)): the app with cyan and white boxes. After
  a run of 100 seconds the wearer could tell the two colours apart, and said that the boxes "do
  flicker and seem a little bit jittery". Then came 7 min 54 s of free use, "a very successful
  sample run", until SteamVR's compositor was killed and the view went blank. Whether the app
  caused that is not known.
- **Session 5,** 26 December ([E122](evidence/e122.md)): two runs of 100 seconds, and nothing
  crashed. In the first the box pictures went to SteamVR in a new way, in buffers it had been
  given once. The wearer saw old boxes stay in front of them. In the second each picture went as a
  copy, as before, and the boxes followed and cleared "as in the past".
- **Session 6,** 28 December ([E123](evidence/e123.md)): three runs, and nothing crashed. With two
  repaired ways of sharing the box pictures old boxes stuck in the wearer's view again. With
  copies the boxes followed and cleared, but flickered: "much better than the 2 tests". In that
  last run, of 100 seconds, the kernel reported two display errors, so no further run was started.
- **Session 7,** 1 January 2027 ([E124](evidence/e124.md)): the app [opened from its
  icon](#the-app-from-its-icon) for the first time, six runs, and nothing crashed. With the box
  pictures as ordinary Vulkan images old boxes stuck again. Of the four runs with copies the wearer
  typed "Snappy was the best", with "a little bit of flickering of the labels". The app itself ended
  two of these four, when the kernel reported a display error.

**Not seen yet:** a run of 10 minutes or more, boxes that follow without flicker, a final
alignment, and whether boxes near the edges sit on their things.

**Everything is stopped now.** Since session 7 ended, on 1 January 2027 at 17:58:49 UTC, no camera
run may start, and no displayed step (one that draws over the wearer's view). Only the owner's click
at the start of the next session reopens them, and for that session alone. There is one exception,
by the owner's decision of 27 December: in the app opened from its icon, the wearer's press on Start
approves the run it starts. That app is installed on the headset now, set to copies and 100 seconds.
The owner was asked to leave it closed until its new version is there.

Preparation that opens no camera and shows nothing is not stopped: offline tests, writing a
[checkpoint manifest](glossary.md#running-something-on-the-headset), `camera_hud --validate`,
pulling code and building. But every pull and every build on the headset needs the [owner's
word](glossary.md#people-and-sessions): a choice that the owner clicks in the Frame manager's
dialog.

**What the project may claim:** "live boxes are back, in short runs". Once the wearer has ended a
run of 10 minutes or more, "the program is running".

### What comes next

**Session 8** (item RP10) brings the app's new version (item L48) to the headset. It is built and
tested in the cloud, and has not run there. What is new:

- **The launch screen starts with Snappy,** as the owner liked it best.
- **Each box's name has the strength of its match after it,** in per cent. A choice on the launch
  screen leaves it out, and so does the option `--no-strength`.
- **Fewer pictures are sent.** One is drawn only when something in it can be seen to have changed,
  and at least about every half second while results come. Worked out in the cloud, that makes 12
  pictures a second in place of 18 when the wearer looks around.
- **A box no longer dims** when the detector misses its thing once or twice. That was part of the
  flicker, as far as the cloud can tell.
- **After a display error Start rests** for two minutes.
- **The report counts more,** to find out why old boxes stick: results on a camera picture that had
  come before, how far the camera's picture moved, box pictures that repeat the one before, and the
  pace of the camera service.

What session 7 showed for the items it tried ([E124](evidence/e124.md)):

- **The app from its icon** (item L45) works on the headset. The wearer called the experience with
  Snappy "pretty good". Started that way, the app takes less than half the time for each camera
  picture, most likely because the desktop lets it use faster processor cores.
- **Box pictures as an ordinary Vulkan image** (item L46) do not cure the old boxes. They stay
  available on request ([how](reference/overlay.md#vulkan-pictures-2026-12-28)).
- **The app ends a run itself** (item L47): it did so twice, half a second after a display error
  ([guide](guides/camera-hud.md#when-the-app-ends-the-run-itself)).

**Copies stay the standard way** (item L43), because with every other way tried old boxes stuck in
view. A camera run with copies ends after 100 seconds, whatever limit it was given.

**Against the flicker there is a second way to send copies** (item L49): on two panels in turn, so
that a picture is loaded before it is seen
([how](reference/overlay.md#copies-in-turn-2027-01-01)). It is built and tested in the cloud, and
used only when asked for. It needs the overlay bridge built anew on the headset and the icon set to
it. Session 8 tries it if the coordinator's page for it names it; otherwise the session after it
does. If the wearer finds it worse, the icon goes back to plain copies. By a public report SteamVR on
the Frame lets panels hide each other by how near they are. So the panel that waits for its picture
stands behind the wearer's head, and no longer in the same place as the other one.

**The display errors seem to go with the number of pictures sent:** about one error in 4,150
copies. That is an inference, not a proof. So fewer pictures would make errors rarer, not
impossible.

**Boxes that stay on their things while the head turns** (item L50) need fewer pictures too: in the
made-up room 8 a second in place of 12 ([how](reference/overlay.md#copies-in-room-2027-01-01)). They
are built and tested in the cloud, and used only when asked for. They read where the headset is and
which way it points, which the owner has
[allowed](poc-scope.md#the-heads-position-and-direction). They come after a good run with two panels
in turn.

**A panel for each box** (item L51) needs fewer still, and small ones: SteamVR moves a box, makes it
larger or fainter without a new picture
([how](reference/overlay.md#copies-by-box-2027-01-02)). In photographs of rooms that is 3 small
pictures a second in place of 9 as large as the view. It is built and tested in the cloud, and used
only when asked for. It stands in the room as well, so it comes after a good run with that.

Before the session:

1. The coordinator writes one page for the session and rehearses its commands in the cloud. The
   Frame manager works from that page. It names the checkout, its commit and the commands.
2. On the owner's word, the Frame manager brings the checkout to that commit and builds anew what
   the page names.
3. The Frame manager writes and verifies a new checkpoint manifest there, and
   [validates](guides/camera-hud.md#validate-in-the-cloud-or-on-the-frame). Without the new manifest
   the app refuses every Start. The icon stays as it is, unless a setting changes.
4. The first checkout, with the build made from commit `779f0e7`, stays untouched. It is the way
   back.
5. The Frame manager checks that the camera service is running: its
   [socket](guides/camera-probe.md#before-a-probe) must be there. If it is missing:
   - First the owner puts the headset on. After a restart the service may come back only then
     ([E107](evidence/e107.md)).
   - If it stays away, the Arcturus application has to be opened to bring it back, and closed
     again. Only the owner may do that, and [rule 5](#the-running-program-2026-12-22) says what
     has to follow. Opening it can also install an update that is waiting. Then the [four checks
     after an update](guides/camera-hud.md#after-an-update) come before the first run, among them
     a new manifest and a 10-second camera check.
6. The Frame manager reads how much memory is free, and how much SteamVR's compositor and server
   use.
7. Only before a run with Vulkan pictures: the Frame manager reads SteamVR's version. By public
   reports 2.19.3 to 2.19.6 for Linux crashed with Vulkan overlays, and 2.19.7 does not ([SteamVR
   for Linux #1078](https://github.com/ValveSoftware/SteamVR-for-Linux/issues/1078)).

The runs, once the owner has clicked:

1. **One run of 100 seconds as the app opens,** with copies and Snappy, which the wearer starts from
   the icon. They say whether the boxes follow and clear, whether the names flicker, and whether the
   number after each name can be read and helps.
2. **If the boxes are right and the view is normal:** free use, in runs of 100 seconds. After a
   display error the wearer waits until Start lights up again.

The Frame manager reads memory and the kernel's display errors. Such errors came about a minute
before the crash of session 4, and in sessions 6 and 7 without a crash after them. They have also
come on three other days with nothing of ours running ([E121](evidence/e121.md)).

Session 8 is done when the wearer has made a run of 100 seconds in the new version, and has said
what they think of the number and whether the boxes follow, clear and flicker. The report has to
hold the new counts. The view has to stay normal, and SteamVR's processes the same.

<a id="the-app-from-its-icon"></a>

**The app from its icon** (item L45). The wearer opens SightCircuit from the headset's menu,
chooses on one launch screen and presses Start. That press is the approval of that one run. The
[guide](guides/camera-hud.md#the-app-from-its-icon) has the pages and the installation. It ran on
the headset for the first time in session 7. The wearer has not said yet how the launch screen
reads. While the box pictures go as copies, it offers only 100 seconds.

**The alignment** is five numbers that place the boxes on their objects: stretch across, stretch
up-down, move across, move up-down, turn. It stays at `1.05,1.1,0,0.055,0`, the numbers of
sessions 2 to 5, until the box check or the wearer says where boxes near the edges sit. The
numbers belong to one region, the part of the camera's picture that is searched:
`0.19,0.33,0.83,0.97`, turned 90 degrees. Another region needs other numbers.

**The box check** (`box_check`, item L38) can say in numbers how well the boxes sit on their
things. It is a second program beside the app, and it reads the SteamVR mirror, SteamVR's own
picture of the wearer's view, for up to a minute. It saves no picture. In session 4 it ran beside
the app for 60 seconds and got one picture, so it measured nothing ([E121](evidence/e121.md)).
First the reason has to be found, without a wearer if possible. The next check needs the owner's
click again, one that names it, because the picture shows their room
([guide](guides/box-check.md)).

**The app** has plain pages, one large Stop and plain names on the boxes. The
[guide](guides/camera-hud.md#the-apps-window) describes its pages.

- The boxes have the [window's look](reference/box-panel.md#the-apps-look): bright frames, and
  names in capitals. Where two boxes overlap, the larger one's line turns magenta where it runs
  through the smaller one. The wearer has not said yet whether the names are easy to read.
- The session's click says how many runs the window may start.
- Saved settings and moving the boxes from the window are not built.

<a id="the-running-program-2026-12-22"></a>

### The running program: rules of a session

1. **One click by the owner per session.** It is given in the Frame manager's session, at the
   start. Its text says what it reopens, what it skips and what will run. Until then everything
   stays stopped. A typed message is not that click. One exception: in [the app opened from its
   icon](guides/camera-hud.md#the-app-from-its-icon), which was installed on such a click, the
   wearer's press on Start approves that one run of step `LIVE` instead.
2. **Every displayed run has its own one-run record**, a file on the headset that lets this run
   through, once. Every [gate](glossary.md#running-something-on-the-headset), a software switch that
   keeps live display closed, stays closed. No pixels are saved. The wearer is seated and the charger
   is connected.
3. **The wearer has two stops:** the window's Stop, and taking the headset off.
   - Taking it off works only in a run with a presence watch: a small program then ends the run
     when SteamVR reports that the headset came off. That signal comes 5 to 8 seconds later, so
     the headset has to stay off for about ten seconds. On 22 December a short lift ended nothing
     ([E118](evidence/e118.md)).
   - Runs with camera boxes always have the watch, and both stops have ended such runs. A run that
     shows only made-up boxes or a test picture has no presence watch of its own.
   - The 10-second camera check runs at a terminal and has neither stop, unless it is given the
     presence watcher. The Frame manager ends it with Ctrl-C when the wearer asks.
4. **If the headset's tracking service is killed**, the run in progress must be ended. The guide
   says [what the wearer sees then](guides/camera-hud.md#when-something-goes-wrong). The program
   does not watch that service, so the run may go on: the wearer presses Stop, or the Frame
   manager presses Ctrl-C. That run is discarded. After a run the wearer watches the view for 10
   or 30 seconds. If the kill comes then, that run is discarded too. The session goes on once the
   owner clicks that the view looks normal.

   These end the session: a crash of SteamVR's compositor or server; a view that turns green; a
   view that freezes; a view that stays black for more than a minute; any other unexplained change
   of the view. Camera runs and displayed steps are then stopped until the owner reopens them.
5. **If the Arcturus application was open**, the camera is used only once it has been closed
   for five minutes and the owner says the view looks normal.
6. **There is no temperature limit, but there are readings.** Before the first run and after
   each run the Frame manager reads temperature, throttling, battery, charger, and the
   process numbers and start times of SteamVR's compositor, server and tracking service.
   - If the headset is slowing itself down, no new run starts. It rests, off the head, until
     a reading is clear. If it is still not clear after ten minutes, the owner is asked by
     dialog whether to go on. This is a pause, not a stop.
   - A small program, [the sampler](reference/pipeline.md#run-context-sensor-sidecar), may also
     take readings every 10 seconds during the long runs, if the session's click names it. It did
     in session 2.
   - A second small reader may note, for one minute of a run, which processor cores the app's
     threads work on and how fast those cores run. The session's page gives this script in full. It
     reads `/proc` and `/sys` only and keeps numbers only. It too runs only if the session's click
     names it.
   - Between two runs of one app window, the app takes these readings itself. It starts no further
     run if the compositor or the server has changed or cannot be read, if the headset is slowing
     itself down, or if the charger is off. In the app opened from its icon a missing charger
     holds nothing back. Heat or charger values that it cannot read are only noted as missing in
     the report.
   - During a run the app reads every 15 seconds to show a warning. That stops nothing and is
     in no report.
   - The Frame manager still reads before that window's first run and after its last, and
     between runs whatever the app's reports leave out.
7. **After a change to how the boxes are drawn or sent, the first run on the headset is one of 100
   seconds.** Before any longer run at all, two things had to be seen there: that taking the headset
   off ends a displayed camera run, and that a 100-second run of camera boxes ends with SteamVR's
   compositor and server still the same processes. Both were seen in session 2. The program does not
   enforce this rule; the people do.
8. **The Frame manager works from one page** from the coordinator, sent only after its
   commands have been rehearsed once in the cloud. The evidence record of the session is
   written afterwards, from the saved reports. The next session does not wait for it.

**What one click covers.** The click covers that session and the runs its text names. It opens no
gate, accepts no acceptance row and does not carry over to another session. A run it does not name
needs a new approval. So does a repeat after a failure, unless the click's text already allows it,
as session 2's did ([E119](evidence/e119.md)). In the app opened from its icon each press on Start
approves its own run instead. A record that is [still
unspent](guides/camera-hud.md#is-the-record-spent) is used again, on the owner's word. The wearer
still presses Start for each run.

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
- After an update of SteamOS, SteamVR, Mesa (the graphics drivers) or the Arcturus application,
  four checks come before any other camera run or displayed step: the camera helper's
  `--describe`, its `--query-gpu`, a new manifest and one 10-second camera check
  ([how](guides/camera-hud.md#after-an-update)).
- After each run the wearer watches the view for 10 seconds. In the app opened from its icon one
  question takes the place of that watch, but only after a run that ended as planned. The watch is
  30 seconds for a displayed step that has had no clean run since 2 December 2026, and after a
  camera probe that hung (`watchdog_expired`). The app's step, `LIVE`, had its first clean run on
  24 December, so its watch takes 10 seconds.
- Only a change in the passthrough picture itself counts as a change of the view. Our own
  panel appearing, updating or expiring does not.

If something goes wrong, the wearer presses Stop. If they cannot see it, the headset comes off and
the Frame manager presses Ctrl-C. The guide has the
[signs and the steps](guides/camera-hud.md#when-something-goes-wrong).

### Open items

| Item | What is open | Who | Waits for |
| --- | --- | --- | --- |
| Set-up for session 8 (RP10) | The checkout at the commit that the coordinator's page names, what the page names built anew, a new manifest, the validation | Frame manager | The coordinator's page, and the owner's word for the pull and any build |
| Session 8 (RP10), with the app's new version (L48) | The runs above | Owner, Frame manager | The set-up and the owner's click |
| Copies on two panels in turn (L49) | A first run of 100 seconds on the headset, with the bridge built anew: whether the names still flicker. If it is good, it becomes the standard | Coordinator, then owner and Frame manager | The coordinator's page, and the owner's click for the session |
| Old boxes with shared and Vulkan pictures | Whether SteamVR shows old pictures of the boxes, or the camera's pictures stand still. The records lean to SteamVR and do not decide it ([E124](evidence/e124.md)) | Coordinator, Frame manager | The Frame manager's closer look at the records. A test run after that needs the owner's click |
| Boxes that stay on their things in a turn of the head (L50) | A first run of 100 seconds on the headset, with the bridge built anew: whether a box stays on its thing while the head turns, and with the head still sits as well as before; and how many pictures were sent | Coordinator, then owner and Frame manager | A good run with two panels in turn (L49); then the coordinator's page and the owner's click for the session |
| A panel for each box (L51) | A first run of 100 seconds on the headset, with the bridge built anew: whether the boxes look and sit as well as before, and glide as softly or better; how many pictures were handed over, and whether the display errors become rare | Coordinator, then owner and Frame manager | A good run with panels that stand in the room (L50); then the coordinator's page and the owner's click for the session |
| A long run (open since RP6) | A run of 10 minutes or more that the wearer ends | Owner, Frame manager | Box pictures without old boxes and with few display errors, or the owner's word on longer runs with copies |
| Box check (L38) | Why the mirror gave one picture in 60 seconds. Then one check of 30 to 60 seconds during a run of the app. An alignment it names is tried only in a later run, and the wearer says whether it is better | Coordinator, then owner and Frame manager | The reason, then the owner's click |
| Kills of the tracking service (L31) | Why it happens; whether it is a pattern that two of them came about 80 seconds after a run of ours had ended; whether our own code should watch for it. Sessions 2, 3 and 5 to 7 had none; before session 4 the service crashed twice with nothing of ours running | Coordinator | Nothing. Rule 4 covers it meanwhile |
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

**For session 8**

- The session click: which runs it names, and whether the sampler and the reader of the processor
  cores ([rule 6](#the-running-program-2026-12-22)) may take readings.
- In that click too, whether a run that goes wrong may be made once more, and whether the boxes
  may be moved a little between runs. The click for session 2 allowed both
  ([E119](evidence/e119.md)), the one for session 3 only the second ([E120](evidence/e120.md)).
  Without that, each needs another click.
- The final alignment, from what the wearer sees.

**After session 8**

- Whether runs longer than 100 seconds may use copies. No other way has shown the boxes right, and
  with copies display errors come ([E124](evidence/e124.md)).

**Whenever the owner wants**

- May a small "on" mark show in the headset while the boxes are on?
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

### Diagnostics that stay available

"Available" does not mean approved. These are stopped like everything else. The session's click
must name each run, and each run needs a record of its own:

- step L-D3, synthetic boxes without the camera;
- step L-D2, a picture on the panel to see whether the camera picks it up;
- step B4, target boxes that measure the alignment. It has never run on the headset. Session 1
  set the alignment by hand;
- the older edge strip with names only, which has no acceptance run of its own.

`mirror_recognize`, `mirror_check` and [`box_check`](guides/box-check.md) also stay, as
diagnostics that show nothing and open no camera. `box_check` needs the owner's click for that
check. Whether one of the other two may run while everything is stopped is not settled: ask the
coordinator first.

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
- **Labels fixed in the room, and depth,** come later. Boxes that stay on their things while the head
  turns are item L50 of the work order now.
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
| G7. presence stop and coverage (camera) | Taking the headset off ends a camera run that shows nothing, and the bottle is found | Met on 28 November 2026 ([E106](evidence/e106.md)). Not shown by it: detection at a true 1 m, and the same stop with a display, which session 2 has shown since ([E119](evidence/e119.md)) |
| G8. coexistence and no feedback (camera) | The camera does not see what the headset shows (step L-D2) | Open: not run |
| G9. real-output expiry and soak | Old boxes disappear on time through a longer run (step L-D3) | Open: run twice. The owner decides whether the first run meets it ([E116](evidence/e116.md)); the second does not count ([E117](evidence/e117.md)) |
| G10. combined camera HUD | The 60-second acceptance run (step L-D5) | Open: not run |

A run of the running program counts toward no row unless the owner later says so.

**The gates in the code.** [`sightcircuit/gates.py`](../sightcircuit/gates.py) holds four
gates. All are closed.

- Hardware mapping requires G4.
- Live image input is lifted by G4, G5 and G6. It keeps pictures that are not synthetic out of the
  generic live pipeline (`run_pipeline`), whatever their source, the camera included. It also
  keeps the mirror's pictures out of the HUD path.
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
- **Accuracy is not measured on the headset.** In session 2 the wearer said: "There's a lot of
  false detects." In session 3 they clicked "Fewer" for wrong names, compared with session 2. In
  every session other names than the bottle were shown, one for up to 84.7 seconds in a run
  ([E122](evidence/e122.md)). Nobody compared them with the room. After session 4 they typed that
  the app made "good identifications" ([E121](evidence/e121.md)). A name that the detector gives a
  thing in every picture stays up, right or wrong, also with the gliding boxes.
- **Boxes trail in a head turn**, by up to 400 ms, which is about 12 degrees at 30 degrees a
  second. So far a frame took 54 to 255 ms (medians) from the camera to the bridge's display
  call, 54 to 70 ms in session 7, with the app started from its icon ([E109](evidence/e109.md),
  [E118](evidence/e118.md) to [E124](evidence/e124.md)). The gentler gliding since #212 trails by
  some 30 ms more; that is worked out, not measured.
- **Boxes are off for things nearer or farther** than the alignment's distance, because the camera
  is not at the eye.
- **The headset's tracking service has been killed four times** around our sessions
  ([E116](evidence/e116.md), [E117](evidence/e117.md), [E118](evidence/e118.md)), never during a
  run and once in the watch after one. Each time SteamVR had it running again after 15 to 16
  seconds. The cause is unknown, and so is whether our runs contribute. Sessions 2, 3 and 5 to 7 had
  no kill. Half an hour before session 4's first run it crashed twice with nothing of ours
  running, once as the Arcturus application closed ([E121](evidence/e121.md)).
- **SteamVR's compositor was killed during a run,** on 25 December, after almost eight minutes of
  free use ([E121](evidence/e121.md)). The view went blank, and the session ended. The headset was
  hot and busy, and the kernel had logged display errors before it. Whether the app caused it is
  not known. It also crashed as the first camera-box run ended, on 28 November
  ([E109](evidence/e109.md)); that has not happened again since the bridge's ending was rebuilt.
  It has also ended without a displayed run of ours: on 22 December as the headset woke
  ([E118](evidence/e118.md)), and on 24 November and 25 December as the Arcturus application
  closed. On 25 December SteamVR's server was killed too, as the headset woke
  ([E121](evidence/e121.md)). On 26 December the compositor crashed while the headset was shutting
  down ([E123](evidence/e123.md)).
- **The kernel's display errors** came in 4 of the 19 camera runs with copies since session 1, and
  in none of the 5 with shared or Vulkan pictures. In session 7 they came after 38 and 19 seconds.
  They seem to go with the number of pictures sent; what causes them is not known
  ([E124](evidence/e124.md)). The app from its icon ends a run at such an error.
- **Long runs are untried.** The longest so far lasted 7 min 54 s and ended with that crash. The
  second longest lasted 4 min 53 s ([E119](evidence/e119.md)). In session 1 the battery fell from
  99 to 97 % although the charger was connected. In session 2 the charger came off once during a
  run, and in session 3 a few seconds after it ([E120](evidence/e120.md)).
- **Many panel updates may be too much for SteamVR.** Others report that overlay pictures freeze
  after about 200 updates, and in one report memory is never released. Here the longest run made
  10,050 updates in 7 min 54 s, and none was refused. Free memory fell by 0.9 GB in it, held by
  what is not known, and it ended with the crash above ([E121](evidence/e121.md)). At that rate a
  run of 30 minutes makes about 38,000. So a run with copies now ends after 100 seconds, and
  memory is read during a longer one. `--pictures-per-second` lowers the number without a new
  build. A copy that SteamVR refuses, or an update that hangs, ends the run by name. After a
  refused shared picture the run goes on with copies.
- **A worn headset kept very still** might look to SteamVR like one that is off, which would end
  the run ([E101](evidence/e101.md)). It has not happened in a displayed run so far.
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
