<a id="proof-of-concept-scope-and-decisions"></a>

# Scope and decisions

What this project tries to show, what it leaves out for now, and what its owner has decided.
[Current work](live-capture.md) says what comes next and what is stopped. [Status](status.md) says
what works. Dates without a year are in 2026.

**This page approves nothing.** A decision here opens no gate and proves nothing, and the approvals
of earlier runs are used up. Between sessions every camera run and every displayed step is stopped.
Only the owner's click at the start of a session, in the Frame manager's dialog, reopens them, and
for that session alone. The [app opened from its icon](#approvals-and-sessions) is the one exception.

<a id="decision"></a>

## The goal

Detect objects in the picture of the left camera, and draw a box with a name around each one, over
the scene (24 November). This happens in attended runs with a time limit. The display must
not feed back into the detection, and it must not disturb the normal passthrough view.

- The display is the box panel, a transparent panel fixed in front of the head.
- The claim: while the head is still, a box sits on its object, within a tolerance the wearer agrees
  to. While the head turns, the box trails. No position in the room is claimed.
- The older edge strip stays in the code, for names only and as a diagnostic. It has no acceptance
  run of its own.

The first proof of concept, recognition with nothing shown, worked on the headset on 15 November
([E99](evidence/e099.md)).

**The running program first** (22 December). The owner wants to go on from the first boxes in the
headset, with the program doing its job rather than more and more tests. They typed this. Only a
[click](#approvals-and-sessions) is an approval, so this is a direction. [Current
work](live-capture.md#what-comes-next) has the plan.

<a id="deferred-work-packages"></a>

## Out of scope for now

- Labels fixed in the room, stereo depth and Gaussian splats. Boxes that stay on their things while the
  head turns are [allowed since 1 January 2027](#the-heads-position-and-direction). On 24 November
  they had been kept for the next phase.
- The capture provider, a layer of our own inside SteamVR. It is
  [paused](reference/capture-provider.md). Its Vulkan import code may be reused in the camera helper
  (9 November).
- Names for objects at the edge of the view (20 November).
- Pausing a run when the headset comes off, and resuming it: a later decision (20 November).
- The native tracking reporter, a diagnostic of the mirror route. It was never merged, and is on the
  branch `work/native-tracking-reporter-unintegrated`.

<a id="constraints-that-shape-the-design"></a>

## Constraints

- Boxes expire on their own clock. No box stays longer than one second after the last camera frame
  in which its thing was found, so nothing stale stays up. In step `LIVE` a box stays through about
  half a second of misses. In every other run each newer result replaces the boxes at once.
- A green view aborts any run. The cause of the green view seen earlier is unknown. The owner
  rehearsed a recovery, which does not prove that it cures the fault ([E75](evidence/e075.md),
  [E79](evidence/e079.md)).
- The gates stay closed. A gate opens only through a reviewed change to `sightcircuit/gates.py` and
  its call sites, never through a flag or a setting (D3, 7 November).
- On the older mirror route only: the SteamVR mirror contains our own panel
  ([E18](evidence/e018.md)), so that route needs a [proven mask](hud-qualification.md). The rule
  against reusing an old mask is in the [HUD runtime
  reference](reference/hud-runtime.md#the-mirror-routes-mask).

## Acceptance

The final run has to show, on the headset:

- a bottle within 1 m (16 November), boxed and named on the panel for 60 seconds, with the box on it
  while the head is still;
- the box gone when the bottle leaves the view;
- no feedback, measured beforehand with a test picture, the canary (row G8, not run yet);
- normal passthrough and tracking during the run and after it;
- a clean shutdown with truthful reports, and a numbered evidence record apart from cloud results.

It claims nothing about accuracy beyond that bottle, about positions in the room, or about boxes
while the head turns.

Row G7 is met. G8, G9 and G10 are open. [What the open rows
ask](live-capture.md#what-the-open-rows-ask) has the exact conditions, and counts if this page
differs. A run of the running program counts toward no row unless the owner later says so.

<a id="architecture-decisions-2026-11-07"></a>
<a id="owner-decisions-2026-11-03"></a>

## Decisions in force

A decision is the owner's unless the text names the coordinator ([who is
who](glossary.md#people-and-sessions)). D1 to D8 are the architecture decisions of 7 November. D1
and D2 are [superseded](#superseded-decisions), and D3 is the rule on [gates](#constraints).

Programs, other pages and evidence records name some decisions by a title. Search this page for it.
The [full table of 24 December](history/poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)
has every decision, with the question as asked and the owner's words. "Owner decision 15" and other
numbers in the code mean the [list of 16
November](history/live-capture-2026-12-24.md#camera-display-decisions-answered-2026-11-16). In the
evidence records E111 to E117 they mean the list of [stable version
1](history/live-capture-2026-12-24.md#stable-version-1).

### Approvals and sessions

- **Who approves** (3 November). Only the owner approves a camera run or a displayed step. A
  changed step, or a run that the session's click does not name, needs a new approval. So does a
  repeat after a failure (16 November), unless the click's text already allows it, as session 2's
  did ([E119](evidence/e119.md)). A record that is [still
  unspent](guides/camera-hud.md#is-the-record-spent) is used again, on the owner's word.
- **One click per session** (22 December). The owner approves a session once, at its start. The
  Frame manager then goes through the runs in order and says what is next. The app opened from its
  icon is the exception, next.
- **The app opened from its icon** (27 December). There the wearer's press on Start is the
  approval of the one run it starts, of step `LIVE` only. The app writes that run's record at the
  press. Two lines under Start stand in place of the two notices, and they change only with the
  owner's approval. No question comes before Start. After a run that ended as planned with its
  boxes confirmed gone, one question, whether the room looks normal, takes the place of the timed
  watch. Everything else stays: the closed gates, one record a run, the limit of 30 minutes, the
  presence watch, both stops, and no saved picture. `LIVE` opened in any other way, every other
  step, and building, updating and installing on the headset, the icon included, still need the
  owner's click. The owner also said that they want no unnecessary warnings or waits, and a retro
  look of the 1980s.
- **Clicks only** (6 December). Only a choice clicked in the Frame manager's dialog is the owner's
  word. After a typed message the Frame manager asks again with the choices. This does not limit the
  wearer's two stops. It was asked about the acceptance sitting; the coordinator keeps it for every
  session.
- **One record per displayed run** (D3's "diagnostic tier", extended on 16 and 28 November), the
  canary included. The Frame manager writes this [one-run
  record](reference/one-run-record.md) on the headset. One session click may
  cover several runs, each with a record of its own.
- **The scope record binds what a displayed run may show** (25 November). "Scope record" is another
  name for the one-run record. It holds the layout, the region and rotation of the picture, the
  alignment, and whether the presence watch is required. A run that differs is refused, and its
  record stays unused. The record guards against mistakes; it is not an approval.
- **The record is used up before the presence watch is armed** (25 November, accepted for now). If
  the watch cannot be armed, nothing is shown, and another try needs a new record, and a new
  approval unless the click's text already allows the repeat. So check first that the headset is
  worn and awake.
- **Runs without a record** (6 December): not now. The coordinator asks again after the stable
  version is tagged.
- **Starting a run** (19, 20 and 28 November). The wearer presses Start under the full notice, in
  a window worked with the controller. At a terminal it is a typed yes. Neither is an approval,
  except in the app opened from its icon, above.
- **Camera checks that show nothing** (9 November) are outside the gate for live input: probes that
  read no picture, and recognition of at most 30 seconds that saves none. They still need the
  owner's approval.
- **Preparation** that opens no camera and shows nothing is not stopped between sessions: offline
  tests, a manifest, `--validate`, a pull, a build. This is how the project reads the stop of
  28 November, which followed the crash at the end of the first camera boxes
  ([E109](evidence/e109.md)). No answer of the owner is on record for it. Each pull and each build on
  the headset needs the owner's word.
- **Short checklist, record after** (22 December). A session has one page with one quick check. The
  detailed record is written afterwards and does not hold up the next session.
- **The Frame manager's session** (22 December, asked for the first live session) runs outside the
  project folder on the headset. Inside that folder the agent guard allows only the fixed task
  runner. By practice the owner confirms a new Frame manager session before anything is sent to it.
  The coordinator runs nothing on the headset.
- **Somebody is present** (16 November). The camera SDK's agreement asks that image processing stops
  when the headset comes off, unless the user knows that it goes on. For now the project meets this
  with attended runs that end when the headset comes off.

### Stopping and safety

- **The wearer has two stops:** the window's Stop, and taking the headset off. The second works only
  in a run with a presence watch. A run that shows only made-up boxes or a test picture has none of its
  own. A camera check at a terminal has no Stop button: the Frame manager ends it with Ctrl-C
  when the wearer asks.
- **The headset-off stop** (20 November) follows SteamVR's own signal that the headset came off. The
  program that listens for it, the presence watcher, reads presence only, no camera data. On the
  headset it has ended a run with nothing shown ([E106](evidence/e106.md)) and one with camera boxes
  ([E119](evidence/e119.md)).
- **Camera boxes never without the presence watch** (25 November). No run may show camera boxes or
  names without it, and no record for such a run can be written without it. A run that shows nothing
  may go without it, and then it can go on to its time limit even with the headset off.
- **The passthrough rule** (9, 16 and 24 November). Any change of the passthrough picture that the
  wearer sees during a run, or in the watch after it, stops the camera and every displayed step
  until the owner reopens them. What the program draws does not count: a box or panel that
  appears, moves or expires. After a planned removal the watch goes on once the headset is back
  on. The [guide](guides/camera-hud.md#the-passthrough-watch) has the full rule. In the app opened
  from its icon, the launch screen says so if SteamVR stopped during the last run, and a press on
  Start after that starts a new run. That follows from the decision on that Start; it was not put
  to the owner as a question of its own.
- **One exception** (22 December): the headset's own tracking service crashes or is killed. That run
  is ended and not counted. The session goes on once the owner clicks that the view looks normal. A
  crash of SteamVR's compositor or server, and any other change of the view, still stops everything.
- **The watch after a run** (28 November) lasts 10 seconds. The app opened from its icon asks one
  question instead, after a run that ended as planned. On 28 December the owner typed that they
  want to wait "at most 5 seconds" after a run, no longer 30 ([E123](evidence/e123.md)). By the
  coordinator's reading that holds for the app from its icon: after any end that still has a timed
  watch, it takes 5 seconds there. By the coordinator's call that app also [ends a run
  itself](guides/camera-hud.md#when-the-app-ends-the-run-itself) on a display error or falling
  memory, and the one question after that has no timed watch either. After a display error its Start
  then rests for two minutes, also by the coordinator's call (1 January 2027). The window opened with
  a staged record keeps 10 and 30 seconds, because its approved notice names them, and that notice
  changes only with the owner's approval. After a camera probe that hung, `watchdog_expired`, it
  lasts 30 seconds (1 December). It also lasts 30 seconds for a displayed step that has had no
  clean run since 2 December, because the way the overlay bridge ends had just been rebuilt then.
- **The Arcturus application between steps** (6 December). If it was open, the camera is used only
  once it has been closed for five minutes and the owner says the view looks normal. It must not be
  running during a run. This was asked about the acceptance sitting; the coordinator keeps it for
  every session.
- **Runs of up to 30 minutes** (22 December). With step `LIVE` the boxes may stay until the wearer
  stops them, for at most 30 minutes: 100 seconds first, then 10 minutes, then longer if the owner
  wants. Each session still needs the owner's approval.
- **No core files** (28 November). No process that holds camera pictures may leave a memory dump.
  This came from a review and was not put to the owner.

The coordinator has added rules for a session. One of them: after a change to how the boxes are
drawn or sent, the first run on the headset is one of 100 seconds. [Current
work](live-capture.md#the-running-program-2026-12-22) says whose each rule is.

<a id="what-may-be-shown"></a>

### What may be shown, saved and published

- **Boxes and names may be shown** (16 and 24 November) to the wearer, over the scene, in attended
  runs with a time limit.
- **May be saved on the headset and published** (9 November): counts, labels, scores, boxes, timings
  and format data, and since 24 November the five alignment numbers. Reports also hold the wearer's
  marks and answers.
- **Never saved or published** (9 November): pixels, stills and previews from the camera, and the
  camera SDK's calibration data. The calibration data is not used either (16 and 24 November).
- **The camera's red light** (9 November) is left as it is.
- **The camera guide window** (19 November) shows nothing taken from the pictures while the camera
  is read. Results come afterwards.
- **Notice wordings approved** (30 November; others from 25 November to 6 December). The owner has
  approved the words of the notices shown before a run, and is asked before they change. Three of these
  texts have a row of their own in the [full
  table](history/poc-scope-2026-12-24.md#architecture-decisions-2026-11-07): the watch sentence of
  the helper's notices (30 November), the pause clause of the synthetic notices, and the paired page
  of the canary and the alignment targets by window (both 1 December).
  Tests pin the display notices and the export notice word for word, but only parts of the camera
  helper's own notices. The window's first notice page also shows the run's limits (3 December).
- **The headset window's plan sentences are instructions** (3 December), not notices. An independent
  reviewer checks that they do not contradict the notice. Changes do not go to the owner.
- **The graphics driver's shader cache** (7 December) is switched off by the camera helper. So its
  notice stays exact: it "writes no file except one empty lock file" (6 December).
- **The canary's words** (6 December). The camera is also shown a second copy of the picture, on a
  monitor. The window calls it "the real copy". The report's field names still say `print`, as in
  `frames_print`.
- **The app's own window** (23 December). The owner asked for it, for a neon look, and for a minimal
  page while the program runs. With it the boxes of step `LIVE` get the same look: whole frames,
  with the larger box's line in magenta where it runs through a smaller box. All this was typed, as
  a direction for work in the cloud. It approves nothing on the headset and changes no approved
  notice. On 24 December the owner typed that session 2 should use the app, and it did
  ([E119](evidence/e119.md)).
- **How the app's boxes behave** (24 December). In session 2 ([E119](evidence/e119.md)) the owner
  typed that many boxes had no bottom line, that there were "a lot of false detects", and that the
  boxes should "flow from one position to the next". By click they preferred the camera looked at 8
  times a second to 5, and found that a stricter threshold (0.6) made "No difference". The typed
  words set the direction for [work in the cloud](live-capture.md#what-comes-next). They approve
  nothing on the headset. Two choices in that work are the coordinator's:
  - The threshold stays at 0.5. Instead, a box comes up only after more than one look.
  - The boxes' movement is worked out from the detector's boxes and the camera's picture. The
    direction of the head is not read. Boxes that stay on their things through a head turn are the
    next phase, and need the owner's own word.

  In session 3 the owner clicked "Smooth" for the movement and "Fewer" for the wrong names
  ([E120](evidence/e120.md)). After the session they typed: "The gliding was better but it could
  also be a little more pronounced". So a box now sets off and settles gently. For that it trails
  a turn of the head [a little more](reference/box-panel.md#how-the-apps-boxes-move). That way of
  doing it is the coordinator's choice. `--glide` sets how softly, for all runs of one command.
- **Sure boxes cyan, unsure ones white** (24 December, after session 3). In that session an unsure
  box was meant to look fainter than a sure one, and the owner clicked "I saw no difference"
  ([E120](evidence/e120.md)). Then they typed "Maybe sure vs unsure can be a color instead of
  opacity?" Shown violet, yellow and white for the unsure boxes, they clicked "White". This sets
  the direction for work in the cloud and approves nothing on the headset. In step `LIVE` a box is
  now [cyan when the recognizer is sure of its name, and white when it is
  not](reference/box-panel.md#sure-and-unsure-boxes). These choices in it are the coordinator's:
  - Where sure ends and unsure begins. Each recognizer has two scores of its own for this, read
    from how often its boxes were right on photographs. Between the two a box stays what it was.
  - A sure name has light cyan letters instead of nearly white ones, so that the name tells the
    two apart too.
  - A box has one colour or the other, and no shade for how sure it is. When it changes, one melts
    into the other in about a third of a second.
- **Snappy, and how strong a match is** (1 January 2027, after session 7). The owner typed: "Snappy
  was the best", and "Maybe it'd be nice to see a number that showed how strong our recognition was"
  ([E124](evidence/e124.md)). So the app opened from its icon now starts with SNAPPY, its briskest
  way of gliding. And in step `LIVE` each box's name has the strength of its match after it, in per
  cent. About "a little bit of flickering of the labels" they typed: "I'd rather deal with that than
  losing that performance." These words set the direction for work in the cloud. They approve nothing
  on the headset. That the number can be left out, on the launch screen or with `--no-strength`, is
  the coordinator's choice.
<a id="the-heads-position-and-direction"></a>
- **The head's position and direction** (1 January 2027). To "May the app use your head's position and
  direction?" the owner answered "Use head movement". They had been told what it is for: boxes that
  stay on their things while the head turns. They had also been told that the app uses it only in the
  moment and never saves or sends it, and that a box on something they carry trails for a moment in a
  turn. So the overlay bridge may ask SteamVR where the headset is, for [panels that stand in the
  room](reference/overlay.md#copies-in-room-2027-01-01), and for nothing else. To put this version on
  the headset still takes their click there.

### Camera and region

- **The input** (16 November) is the left camera of the Arcturus Vision Camera, an add-on for the
  headset, through its maker's SDK. The SteamVR mirror stays a diagnostic, and its gate stays closed
  even when the camera's opens.
- **The mirror as a check of the boxes** (24 December). The owner asked whether the mirror can
  show how well the boxes are drawn. The question set the direction for work in the cloud and
  approves nothing on the headset. The mirror is still no input of the app.
  [`box_check`](guides/box-check.md) reads it beside the app, for at most 60 seconds, and keeps
  numbers only. To run it on the headset takes the owner's click for that check, because the
  picture shows their room. For session 3 they gave it, "Yes, numbers only", and it did not come
  to run ([E120](evidence/e120.md)). For session 4 they gave it again; the check ran and got one
  picture ([E121](evidence/e121.md)). The next check needs a new click. To keep a picture would
  take another click.
- **The SDK agreement** (8 November) is accepted, version 2026-11-08. Its text and two public
  headers are [in the repository](../third_party/arcturus-camera-sdk/README.md). The client library
  is never committed, fetched or linked in CI. Whoever builds against it gets their own copy from
  Arcturus.
- **The region** (20 November). The detector looks at the middle of the wearer's view, enlarged. No
  decision fixes the exact region for the running program; the coordinator's page for a session
  names it.
- **The rotation** (28 November). The picture is turned 90 degrees clockwise before the detection
  ([E105](evidence/e105.md)).
- **The alignment** (28 November) is measured with step B4. The headset shows plain target boxes,
  the wearer holds the bottle in them, and the five numbers are computed afterwards. For the running
  program the coordinator adjusts them by hand instead, from the wearer's words.
- **A box's age** (16 November) counts from the moment our program got the camera frame. The
  exposure offset is reported beside it.
- **On the mirror route only** (3 November). The tracking tokens are bound when the source is made,
  and a session token that the observer did not see rejects the conversion ([HUD session
  identity](reference/hud-session.md)).

### Acceptance numbers

These are pass conditions, not approvals. Current work has those of the [open
rows](live-capture.md#what-the-open-rows-ask) and of the [first camera
boxes](live-capture.md#the-steps-on-the-headset) in full.

| Subject | The owner's choice | Date |
| --- | --- | --- |
| The canary (G8), synthetic boxes (G9), 60-second run (G10) and first camera boxes (L-D4) | Their conditions. The canary's picture fills the panel, and the wearer is seated | 26 November |
| The headset-off stop with nothing shown (G7) | The run ends within 10 seconds of the wearer's click, the camera helper at most 1.0 second and 5 frames after SteamVR's signal. Met ([E106](evidence/e106.md)); detection at a true 1 m is unproven | 20 and 28 November |
| Headset off at the first camera boxes | A panel that is already blank counts as hidden | 28 November |
| Longest runs | The first camera boxes (L-D4) 40 seconds, the 60-second run (L-D5) 100 seconds in all. SteamVR's signal, 5 to 8 seconds after the headset is off ([E101](evidence/e101.md), [E106](evidence/e106.md)), then falls inside the run | 29 November |
| G10's input age | No box from a camera frame older than 1,000 ms: a maximum, not an average | 2 December |
| L-D5 by window on the box panel | L-D5 counts only from the headset window. G9 and G10 count only on the box panel | 2 December |
| How the canary's "no freeze" is judged | At least 600 of 650 updates shown, none refused or unanswered, and the wearer's Yes to the solid picture | 3 December |
| What shows that the box is gone | The list of times the box was shown, compared with the time of the cue on the screen. If the list shows a late end, the wearer's answer decides | 6 December |
| Detection time | At most 200 ms at the 95th percentile | 7 November |

### Builds and updates

- **The Arcturus application** (6 and 20 December). Only the owner opens, updates or re-installs it.
  Nothing of ours runs in it or changes Steam's settings. Its updates have ended the camera link
  each time they came while the link was up ([E111](evidence/e111.md)).
- **Updates held until the tag** of stable version 1 (6 December): those of the Arcturus
  application, and of SteamOS and SteamVR where Steam allows it. On 20 December the owner chose to
  bring SteamOS and the Arcturus application up to date once. SteamOS 0.5.12 is in
  ([E118](evidence/e118.md)). The Arcturus update comes when that application is next opened,
  because the owner has set Steam to update it only then. Whether updates are held again after that
  was not asked.
- **The build with step `LIVE`** (22 December) was to be installed only after the first live session
  had gone well. That session was on 22 December ([E118](evidence/e118.md)), and the build was made on
  24 December ([E119](evidence/e119.md)), in a second checkout.
- **Scheduled checks on the headset** (6 December). Wanted: a read-only check twice a day that
  pulls, updates and starts nothing. It ended with the reboot of 20 December and returns only on
  the owner's word ([E117](evidence/e117.md)). Not wanted: the old task "Frame update check",
  which could pull code. It last ran on 7 December and is switched off; the list of scheduled
  tasks showed that on 24 December.

### The detector

- **No new default model yet** (D6, 7 November). First come at least twenty stills from the
  SteamVR mirror on the headset, with boxes drawn, showing the chair at several distances and in
  several lights. They are marked and scored on the device. Only results and digests leave it. An
  earlier change is the owner's to make, as they did for the app.
- **The app uses `yolox-nano`** (24 December, after session 3). Asked whether the better
  recognizer should become the app's standard, the owner clicked "Yes, make it standard". That is
  their own exception to D6, for step `LIVE` alone. Every other camera step and the recognition
  commands keep `mobilenet-ssd` and D6's rule. The [box check](guides/box-check.md), a tool, has
  used `yolox-nano` from the start.
- **How the default is then chosen** (D6): by how often the chair is found at the project's
  threshold, with the detection time inside its limit. The coordinator counts a box from an overlap
  (IoU) of 0.5.
- **On hold.** The object is a bottle now, and the owner has not restated the rule. The stills go on
  only if pictures from the mirror do not count as camera data under the SDK's agreement
  (16 November).
- **On the camera route** (16 November) the program counts how often it finds the object. There are
  no marked pictures to measure against, so the wearer confirms that the object was there.
- **The miss of [E61](evidence/e061.md)**, a television that neither detector found (D6). If the
  comparison of the detectors finds no cause, the miss is put down to the picture or the model, and the
  record says so.

### Tests, packaging and tooling

- **D4, supervision.** One supervision primitive in `sightcircuit/runtime` runs child processes.
  Python decides on escalation and on the cleanup verdict. The overlay bridge may end itself, on its
  watchdog or when its parent dies, but supervises nothing else.
- **D5, packaging.** One lock file with hashes for each set of requirements. The active programs are
  console commands, with their scripts kept as thin wrappers so that documented commands keep
  working. The paused capture-provider scripts stay where they are.
- **D7, the agent package.** `sightcircuit/agent` is operations tooling outside the gates, with its
  own evidence path and its own group in the checkpoint manifest.
- **D8, tests and CI.** The CI layout stays. The cancellation test that failed under load is never
  skipped, suppressed or quarantined. The test suite has a documented time budget.
- **The install-script test left parked** (3 December). Its one failure on ARM64 stays recorded and
  is looked at again if it comes back. Coder sessions do not run that test module.

### Retired outputs (2026-11-29)

Since that day `camera_hud` under a one-run record is the only way to show anything over the scene
in the headset. The older outputs are refused before anything starts. Their offline, validation and
cloud uses stay. Programs mean this decision when they print "docs/poc-scope.md, 2026-11-29".

| Retired output | Refused as |
| --- | --- |
| The replay's panel, `replay_window --overlay` | `replay_window_overlay_retired` |
| The mirror route's marker, `hud_marker_check` | `hud_marker_calibration_output_retired` |
| The live observer, `hud_marker_observer` | `hud_marker_observation_retired` |
| The device run of `fallback_measure` | `fallback_measure_device_run_retired` |
| The general overlay stream | `overlay_stream_real_output_retired` |
| The old still panel, since 28 November | `still_panel_real_output_retired_use_camera_hud_synthetic_picture` |
| The bridge's own test panel | No refusal name: the mode is gone |

<a id="open-questions-for-planners"></a>

## Not decided yet

[Current work](live-capture.md#decisions-still-needed-from-the-owner) lists what waits for the
owner: the runs of session 8, whether a small "on"
mark may show in the headset, the next Arcturus update and whether updates are held again, the
detector's rule for a bottle, whether the run of 12 December ([E116](evidence/e116.md)) meets row G9,
when the stable version is taken up again, and more.

## Suspended decisions

These belong to [stable version 1](live-capture.md#stable-version-1), which the coordinator set
aside on 22 December on the owner's typed direction. They are not cancelled, and not in force today.

- **The goal: stable version 1** (6 December): one tagged build on one platform, with rows G8, G9
  and G10 accepted.
- **The acceptance sitting's order** (6 December): synthetic boxes, canary, alignment targets, first
  camera boxes, 60-second run.
- **The acceptance sitting's rules** (6 December): [six
  rules](guides/camera-hud-steps.md#the-six-rules) on what follows what.
- **The alignment step's pass conditions** (2 December): [what B4 has to
  show](guides/camera-hud-steps.md#the-alignment-targets-by-window-b4).
- **The region of the camera steps** (6 December): one for the canary, the alignment targets, the first
  camera boxes and the 60-second run, `0.07,0.33,0.93,0.97` turned 90.
- **The canary's set-up and the bottle** (6 and 7 December). A fixed monitor shows the picture. It
  stays black until the wearer's key press and is never nearer than 0.30 m. A camera check comes
  first. The alignment and camera-box steps use the brown bottle of 6 December. The owner is asked again
  which monitor to use.
- **Screens at the camera-box steps** (6 December). The wearer faces away from them at the first
  camera boxes and the 60-second run.
- **What can click the window during a run** (8 December). A Stop that nobody can explain is dealt
  with by steps on the sitting's page of commands, not by a code change.

## Superseded decisions

| Earlier decision | Replaced by |
| --- | --- |
| D1: the edge strip is the product (7 November), with the arrows' tolerance and the strip's corner (3 November) | Boxes over the scene (24 November) |
| The object is a chair (4 November) | A bottle (16 November) |
| D2: the SteamVR mirror is the input, with a budget of marker attempts (7 November) | The left camera (16 November) |
| Attempt budget counting (coordinator, 7 November) | Nothing: the budget was used up ([E90](evidence/e090.md)) |
| The fallback: the strip is hidden during each capture (8 November) | The left camera (16 November) |
| The marker observer reads session tokens behind a flag (3 November) | Retired with the observer (29 November) |
| The canary runs first (28 November) | Synthetic boxes first (6 December) |
| A click before each run (6 and 20 December) | One click per session (22 December) |
| The acceptance in two sittings (11 December) | One sitting for what was left after the first (12 December) |
| How solid a box is: the less sure the recognizer, the fainter the box (24 December) | Sure boxes cyan, unsure ones white (24 December, after session 3) |

### Approvals that are used up

Older records name some of these by title. The linked record says what was done under each. None of
them permits anything today.

- First light on a shortcut path: [E107](evidence/e107.md), [E108](evidence/e108.md),
  [E109](evidence/e109.md)
- The pause observation by synthetic run: [E112](evidence/e112.md)
- The camera checks after the updates of 2026-12-03: [E113](evidence/e113.md)
- The camera provider and the camera checks after a re-install: [E111](evidence/e111.md),
  [E113](evidence/e113.md)
- A positions run through the larger region: [E114](evidence/e114.md)
- The build for the acceptance sitting: [E115](evidence/e115.md)
- The reopening after the tracking service was killed twice, and the second sitting in one sitting
  with pauses: [E116](evidence/e116.md), [E117](evidence/e117.md)
- The shorter second sitting, the new monitor and the update: [E117](evidence/e117.md)
- The acceptance sitting's steps reopened, its camera steps reopened again for the second sitting, and
  a run ended by the wearer's Stop: [E116](evidence/e116.md), [E117](evidence/e117.md)

## Work packages

The parts of the first plan. The numbers are names, not an order. Older pages and records use them.

| Package | Purpose | State |
| --- | --- | --- |
| WP1 | Explain the detector's miss of [E61](evidence/e061.md) | Open; waits for the detector comparison ([E80](evidence/e080.md)) |
| WP2 | Compare detectors on typical stills from the headset | Open, on hold ([E81](evidence/e081.md), [E93](evidence/e093.md)) |
| WP3, WP4, WP5, WP6, WP8 | Pose and time logging, projection, an overlay fixed in the room, tracking and smoothing, the live loop with it | Deferred: WP3 to WP5 until the next phase, WP6 and WP8 together with labels fixed in the room |
| WP7 | Keep the documentation easy to find and traceable | [Goes on](documentation-plan.md) |
| WP9 | Observe and qualify the strip in the mirror | Mirror route; no more work on the headset |
| WP10 | Clean lifecycle and recovery | Done with row G2 ([E79](evidence/e079.md)) |
| WP11 | No feedback, and expiry in the headset | Rows G8 and G9 ask this now |
| WP12 | The combined live display | Row G10 asks this now |

## Earlier sections

<details>
<summary>Older links to this page lead here</summary>

- <a id="upstream-reuse-plan-2026-10-31"></a>[Upstream reuse plan, 31
  October](history/poc-scope-2026-11-07.md#upstream-reuse-plan-2026-10-31)
- <a id="capture-supervisor-fix-2026-11-04"></a>[Capture supervisor fix, 4
  November](history/poc-scope-2026-12-24.md#capture-supervisor-fix-2026-11-04)
- <a id="poc-scope-fixed-edge-hud-on-live-mirror-input"></a>[Fixed edge HUD on live mirror
  input](history/poc-scope-2026-11-07.md#poc-scope-fixed-edge-hud-on-live-mirror-input)
- <a id="rules-kept-and-changed"></a>[Rules kept and
  changed](history/poc-scope-2026-11-07.md#rules-kept-and-changed)
- <a id="execution-checkpoint-2026-10-31"></a>[Execution checkpoint, 31
  October](history/poc-scope-2026-11-07.md#execution-checkpoint-2026-10-31)
- <a id="offline-handoff-delivery-2026-11-02"></a>[Offline handoff delivery, 2
  November](history/poc-scope-2026-11-07.md#offline-handoff-delivery-2026-11-02)
- <a id="priorities-for-the-current-poc"></a>[Priorities at that
  time](history/poc-scope-2026-11-07.md#priorities-for-the-current-poc)
- <a id="adoption-order-and-evidence"></a>[Adoption order and
  evidence](history/poc-scope-2026-11-07.md#adoption-order-and-evidence)
- <a id="later-work-and-frozen-provider-references"></a>[Later work and frozen-provider
  references](history/poc-scope-2026-11-07.md#later-work-and-frozen-provider-references)
- <a id="reviewed-source-revisions"></a>[Reviewed source
  revisions](history/poc-scope-2026-11-07.md#reviewed-source-revisions)

</details>
