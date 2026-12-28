# Current work and acceptance

> Historical snapshot, kept word for word when the documentation was simplified on December 24, 2026.
> It holds the full reasoning, quoted answers and earlier plans; it is not a current work list or an approval.
> Use the [maintained page](../live-capture.md) and its [current work order](../live-capture.md#current-work-order).

The current goal is the camera display: object names, as boxes on the box
panel in the middle of the view, from the Frame's left camera through the
Arcturus camera SDK, while preserving normal passthrough (the
[camera display work order](#camera-display-work-order-adopted-2026-11-16),
rows G7 to G10). Since 2026-12-06 that goal has a named end,
[stable version 1](#stable-version-1), written on the owner's instruction
and accepted by them that day. The earlier goal, a fixed edge HUD fed from
the Steam Frame mirror, is kept below as history; its gates stay closed. On
2026-12-22, on the owner's typed direction and clicked answers of that day
([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), the coordinator
made [the running program](#the-running-program-2026-12-22) the route in
place of the acceptance sitting of [stable version 1](#stable-version-1):
live camera boxes, shown again in a first session on 2026-12-22
([E118](../evidence/e118.md)); then the app, used on the headset in two
sessions on 2026-12-24 ([E119](../evidence/e119.md), [E120](../evidence/e120.md)) and
in free use on 2026-12-25, until SteamVR crashed ([E121](../evidence/e121.md));
then for at most 100 seconds at a time, twice on 2026-12-26 UTC
([E122](../evidence/e122.md)) and three times on 2026-12-28 ([E123](../evidence/e123.md));
then runs of up to 30 minutes that last until the wearer stops them.

This page owns **what comes next and what must pass**. [Project status](status-2026-12-24.md)
owns verified capabilities and evidence; [POC scope](poc-scope-2026-12-24.md) owns scope
and accepted decisions; [architecture](architecture-2026-12-24.md) explains the design.

## Current work order

**What is current (2026-12-28).** [The running program](#the-running-program-2026-12-22)
below is the route: it replaces the acceptance sitting of
[stable version 1](#stable-version-1) as what comes next. Six sessions have
run, each on the owner's session click in the Frame manager's session (the
Frame manager's reports, nothing about the runs verified from the cloud).
Session 1, on 2026-12-22 ([E118](../evidence/e118.md)): four camera-boxes runs
of at most 84 seconds from the older window. Session 2, on 2026-12-24
([E119](../evidence/e119.md)): the app, step `LIVE` (item L32) with a window of
its own (items L33 and L34) and the boxes in its look (item L35), built on
the headset and used in six runs. Taking the headset off ended the first of
them and the wearer's Stop two more, the longest after 4 min 53 s; nothing
crashed or restarted. The runs count toward no acceptance row. The wearer
missed a bottom line on many boxes and asked for fewer false names and boxes
that flow from one place to the next: item L36, built in the cloud. Session 3,
later the same day ([E120](../evidence/e120.md)): the app with items L36 to L39,
named by the recognizer the owner chose in their click, `yolox-nano`, in one
run of 100 seconds. By their clicks the boxes moved smoothly, there were fewer
wrong names, and they saw no difference between sure and unsure boxes; they
ended the session there, before the long run and the box check. Session 4, on
2026-12-25 ([E121](../evidence/e121.md)): the app with white and cyan boxes (item
L40) for 100 seconds, after which the wearer said that the boxes "do flicker and
seem a little bit jittery", and then almost eight minutes of free use on
battery, "a very successful sample run" in their words, until SteamVR's compositor was killed and the view went blank. Whether
the app caused that is not known. Session 5, on 2026-12-26 UTC
([E122](../evidence/e122.md)): two runs of 100 seconds, nothing crashed. With the
box pictures in buffers that SteamVR was given once (item L42) the wearer saw
old boxes stay in front of them; with copies, as before, the boxes followed and
cleared "as in the past". Session 6, on 2026-12-28
([E123](../evidence/e123.md)): three runs, nothing crashed. With both repairs of the
shared buffers (item L44) old boxes stuck in front of the wearer again; with
copies the boxes followed and cleared but flickered, "much better than the 2
tests" in their words. In that last run the kernel reported two display errors, the
first since session 4, and by the page's rule no further run was started. Each click
reopened the camera track and the displayed steps for its session only:
since 2026-12-28, about 05:48 UTC, they are stopped again, and they reopen only by
the owner's click, in the Frame manager's session. The one exception, the
owner's decision of 2026-12-27, is the app opened from its icon (item L45),
where the press on Start approves the run it starts; it is built in the cloud
and not installed on the headset.
What comes next: the box pictures as an ordinary Vulkan image (item L46) and an
app that ends a run itself on a display error (item L47), both built in the
cloud; then session 7 (item RP9 in the table below), with the app from its icon.
Until then copies stay the standard way (item L43). The next paragraph is
the account up to 2026-12-20, kept as it was written. Two rules at its end
still hold: preparation that opens no camera and shows nothing is not
stopped, and a device report, a reopening, a stop or a change of gate state
also updates `current_account` in `docs/status-data.json` in the same pull
request.

**The account up to 2026-12-20.** The camera display work order below: row G7 is met (E106);
the displayed steps run in the order synthetic boxes (L-D3, row G9), canary
(L-D2, row G8), alignment targets (B4), first boxes (L-D4) and acceptance (L-D5,
row G10) (the owner's order of 2026-12-06), each a new approval through the
headset window. Under the passthrough rule, camera runs and every displayed
step, with or without the camera, are stopped since 2026-11-28 20:22 EST until
the owner reopens them (E109). The first run the owner reopened, the teardown
check (30 s of synthetic boxes, no camera; row L23), ran on 2026-12-03
([E110](../evidence/e110.md)): the application's cleanup was clean and SteamVR's
compositor survived the paced end, and at the pause the runtime confirmed the
hide while the wearer saw no blank (row L27). The Arcturus application
(27127636, by Steam's own update on 2026-12-03, not launched) and SteamOS
(`20261201.6121205`, applied after the check; the Frame manager's checks without
camera were clean after the reboot) changed around that run. On 2026-12-04 the
owner reopened three runs and nothing else
([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), each still run only
on their word in the Frame manager's session: the two camera checks that follow
a platform change (the probe's short run and the 10-second recognition check;
camera on, nothing displayed), and one synthetic run to observe the pause (110 s
with eight pauses of about ten seconds, no camera; row L27). The owner approved
the synthetic run "using what is already built there", and the coordinator keeps
that build (357b45b, with no pull and no rebuild) for the camera checks too. By
the Frame manager's reports, the pause observation ran on 2026-12-06 and
completed ([E112](../evidence/e112.md)); asked with E112 later that day, the
owner answered "Every pause was clear", which closes row L27 by the owner's
word (route step 3's first case). That day the owner opened and closed the Arcturus
application and the camera provider's socket came back, the camera service
having restarted from the application's own bundle, with no crash and no
SteamVR restart ([E111](../evidence/e111.md)). The owner's answer that the two
camera checks may follow in the same sitting was given for a re-install by the
owner (decision 5 of [stable version 1](#stable-version-1)), and this return
came, by the owner's later answer, without one; by the Frame manager's report
the owner confirmed in its session that day that the checks may follow in that
sitting, each still only on the owner's word at the time. On 2026-12-06 the
owner also reopened, for one acceptance sitting, the
five steps of [stable version 1](#stable-version-1) and a short synthetic run
ended by the window's Stop, each on the conditions that section gives and on
their word at the time, and added, in the sitting of the two camera checks and
after both, one guided positions run that displays nothing, on their word at the
time. The two camera checks each ran once that day, the probe ending `ok` and
the recognition check processing 50 of 50 frames ([E113](../evidence/e113.md)),
which by the coordinator's reading is route step 4's first case; then the
positions run ran once, nothing displayed ([E114](../evidence/e114.md)). Later
that day the owner answered decision 9 (one rebuild, with the bridge's fix,
before the acceptance sitting) and decision 12 (one more positions run,
through the picture's full height, before the region is named), and chose a
camera check at the canary's monitor before the sitting; by the
coordinator's plan these make up a preparation sitting with nothing displayed (route step 5), each run only on
the owner's word at the time. The preparation sitting ran on 2026-12-07,
each run on the owner's clicked word, nothing displayed
([E115](../evidence/e115.md)): the headset took 779f0e7 with every binary
rebuilt, the two camera checks on it ended as expected, the full-height
positions run named the drafted region by the rule, and the check at the
canary's monitor found the horses at 0.50 m in a run that a click on Stop (no key can
produce it) ended from a source not yet known (row L30: the acceptance card
carries steps for it, by the owner's answer of 2026-12-08, with no rebuild). On 2026-12-11 the owner split the
acceptance sitting in two ([stable version 1](#stable-version-1), route step 6).
Its first sitting ran on 2026-12-12, each run on the owner's clicked word
([E116](../evidence/e116.md)): step L-D3 with every line of the card's list
holding (read for the sitting's stop rule; whether row G9 is met is the
owner's to accept, afterwards) and the run ended by Stop in its designed case.
About five and about seven minutes after that run's window closed (by the
journal's lines), with no SightCircuit process running, the headset's tracking service was killed twice (signal 9,
by SteamVR's own text log) and restarted by SteamVR each time, and by the owner's typed
accounts the wearer saw passthrough go black and come back (row L31). By the card's rule for a crash or a restart at any point of a sitting
the camera track and every displayed step were stopped from then; the owner
reopened them the same day for the second sitting ("Reopen, camera checks
first (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)):
the two short camera checks, then L-D3 again, then L-D2, B4, L-D4 and L-D5,
in one sitting with long pauses, each run on the owner's clicked word at the
time. That second sitting began on 2026-12-20, on a shorter card that the owner
had asked for and confirmed by click ([E117](../evidence/e117.md)): the 10-second
camera check ran twice and L-D3 ran again, each on the owner's clicked word.
About 80 seconds after L-D3's run, in its window's watch, the tracking service
was killed a third time, which by the card ended the sitting before L-D2 and
stopped the camera track and every displayed step again (row L31). The owner
has not reopened them, and chose that day to update SteamOS and the Arcturus
application first ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07); route step 6 has what
follows). Every camera run and every displayed step is stopped.
For the watch after a run, the coordinator did not count E110 as a clean run of
the synthetic boxes while its pause was open (the rule is the owner's; this was
the cautious reading); L-D3 in the first acceptance sitting kept the 30 s watch
(E116: 30 s, held, unchanged), and the acceptance card has 30 s in every step.
Preparation that opens no camera and shows nothing is not stopped. Registering a
device report, reopening or stopping a step, or a change of gate state also
updates `current_account` in `docs/status-data.json` in the same pull request
(the current account in the README and the architecture overview is generated
from it).

**After a merge.** An implementation pull request writes its own row as it will
read once merged, with what is next for the item. What is learned only
afterwards (a later CI or ARM64 result, a follow-up's outcome that changes no
assignment) goes into the
[work-order completion notes](work-order-completions.md), not into
this page.

### The running program (2026-12-22)

**Status: the route since 2026-12-22.** That day the owner asked, in the
coordinator's session, for a council review of why progress had slowed and of
how to get the program running in as few steps as possible, and wrote: "i
want to continue from first light with the app actually running and working
rather than more and more tests" and "running means the program doing its
function not tests". Six independent reviewers deliberated in three rounds;
this section is their plan as the coordinator merged it. The owner's five
clicked answers of that day are in
[scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07) (row "The running
program first"). Nothing in this section opens a gate, accepts a row or
approves a run.

**Why the route changed.** In the 24 days after first light
([E109](../evidence/e109.md)) no camera box was shown in the headset again. The
acceptance sitting of stable version 1 put four other steps before the
60-second run, none of which the code requires for a camera-boxes run, and
neither of the two sittings got further than the first of them
([E116](../evidence/e116.md), which ran what was planned for it, and
[E117](../evidence/e117.md), which ended there when the tracking service was
killed). The order was the coordinator's proposal, which the owner accepted
on 2026-12-06 ("Yes, synthetic boxes first (Recommended)"). Cards
of 862 and 956 lines and records of about a thousand, each reviewed before
the next step, stood between the owner and every run, and the code did not
change after 2026-12-07.

**The route.** Sessions with the headset on: six have run, a seventh is next.

| Item | What | Who | Done when |
| --- | --- | --- | --- |
| RP1 | Done on 2026-12-22 ([E118](../evidence/e118.md); the Frame manager's reports, nothing on the headset verified from the cloud): the Frame manager's session, started that day outside the guarded checkout, read SteamOS 0.5.12 (build 20261214.6151335) with SteamVR package `r27305959+6968e2a5-1`, the checkout clean at caf833f (documents only since 779f0e7), the three programs of 2026-12-07 equal to their pinned digests, the camera provider's socket present, and the Arcturus application not running with its update pending; after the owner's session click it kept the old manifest as `checkpoint-manifest-before-0.5.12.json`, wrote a new one that verified, and the helper's GPU query passed. Nothing was rebuilt; the Arcturus application was not running at either of the Frame manager's readings (19:35 and 23:20) and, by the session click's text, was left closed. The item as it was planned: The headset ready after the SteamOS update the owner clicked to install on 2026-12-20 (0.5.12): a Frame manager session on the Frame outside the guarded checkout, our programs as built on 2026-12-07 (at 779f0e7, [E115](../evidence/e115.md)) starting with no rebuild, a new checkpoint manifest, and the camera provider's socket present (the Arcturus application is opened, by the owner only, only if the socket is absent; by the setting recorded on 2026-12-08 it takes its pending update when it is opened, so in that case the update the owner chose on 2026-12-20 comes before session 1 and the recognition check runs on the updated application; otherwise the update is left until after session 1. Not rebuilding and leaving that update both change what the owner clicked on 2026-12-20 (that option's steps had a rebuild of our programs after the SteamOS update, and the Arcturus application taking its pending build with the camera checks passing on it before any camera step), and the second also changes the council's plan, which had the owner open, update and close the application first. Both are the coordinator's proposal until the owner clicks the session click, whose text on the coordinator's page for session 1 reads "Two things differ from what you chose on 20 December: our programs are not rebuilt (they are unchanged and start), and Arcturus stays closed, its update waiting until after this session."; the owner clicked "Yes, this session", shown with that text, on 2026-12-22) | Owner, Frame manager | The manifest verifies, the helper's GPU query passes and the camera provider's socket is present |
| RP2 | Session 1, live boxes: one 10-second recognition check (camera on, nothing displayed), then up to four camera-boxes runs of at most 100 seconds each from the headset window (step L-D5's record and bound; the window's bottle cues are not followed), the alignment adjusted by hand between runs from the wearer's words; the last run to be ended by taking the headset off. It ran on 2026-12-22 on the owner's session click ([E118](../evidence/e118.md); the Frame manager's reports, nothing about the runs verified from the cloud): the check found the bottle in 50 of 50 frames, and four camera-boxes runs followed, each set to at most 84 seconds, three at the alignment 1,1,0,0.05,0 and the last at 1.1,1.1,0,0.055,0. Three ran to their own limit and the wearer's Stop ended the third; the last was to be ended by taking the headset off and was not (its presence watch saw no event; the wearer answered "Lifted it only briefly"). No alignment was chosen as final. The tracking service was killed once, before the first run's Start (row L31). The runs count toward no acceptance row | Owner, Frame manager | The wearer saw named boxes on real things, SteamVR's compositor and server outlived a run's end, and both of the wearer's stops ended a run. After session 1 (E118), as reported, the first two are met and the third in part: the wearer clicked the box on the bottle straight ahead "Right" for height, sideways and size and typed "It's detecting the proper things. Sometimes it's making false detects, but not a lot." (they named no label); SteamVR's compositor and server were the same processes through all four run ends; the window's Stop ended a run. The headset-off stop was not exercised (the wearer answered "Lifted it only briefly"), so that part moved to the first run of session 2 (RP4) and was shown there ([E119](../evidence/e119.md)) |
| L32 | Built in the cloud (#200): step `LIVE`, camera boxes until the wearer presses Stop or takes the headset off, through a one-run scope record exactly like L-D5 (the same gates, all closed; the same record, presence watch and notices), with a bound of 1,800 s (the owner's answer "Yes, up to 30 minutes"). Each run's record carries its own limit (`--max-seconds`), so one build serves runs of 100 seconds, 10 minutes and 30 minutes; the headset window's `LIVE` flow has no cues and no questions; a long run's report keeps each name's displayed time exact and stays under its size cap. It needs camera export version 4 (1,800 s, 18,000 frames) and a presence watcher that takes 1,820 s, so a helper built before it is not usable with this revision (it is refused by name), and a watcher built before it serves runs of at most 100 seconds (for a longer one it is refused by name before the window opens); L-D4 and L-D5 keep their bounds and flows ([guide](camera-hud-guide-2026-12-24.md#step-live-the-running-program)) | Coder session, coordinator, Frame manager | Merged with CI green: done with #200. Built on the Frame on 2026-12-24, after session 1 had gone well (the option the owner clicked reads "It is installed only after the first live session goes well."), in a second checkout at the revision merged with #204 with a new checkpoint manifest, the build at 779f0e7 kept as the way back; six runs that day, the longest 4 min 53 s ([E119](../evidence/e119.md)) |
| RP4 | Session 2, the app as merged with #204 (items L32 to L35). It ran on 2026-12-24 on the owner's session click ([E119](../evidence/e119.md); the Frame manager's reports, nothing about the runs verified from the cloud): six runs at the alignment below, the first ended by taking the headset off (SteamVR's signal, the hide 0.61 ms after it; the wearer clicked that it was off), three at their limit of 100 seconds and two by the wearer's Stop, after 4 min 53 s and after 58 s; SteamVR's compositor, server and tracking service the same processes from the click to the end. The wearer preferred 8 pictures looked at a second to 5, found a threshold of 0.6 to make "No difference", and asked for what item L36 is. Whether boxes near the edges sat on their things was not answered, so the alignment stays as it is. A run of up to 30 minutes was offered and not taken. The item as it was planned: until 2026-12-24 this row named the build of #200, which as far as the coordinator knows was never made on the Frame; asked "Should the next headset session use the new app right away, instead of the older window first?", the owner answered that day "Yes use the new app" (typed: the direction of the plan; the session itself waits for their click). First a run that the wearer ends by taking the headset fully off for about ten seconds (the part of RP2 that session 1 left open, [E118](../evidence/e118.md)), then a run of 100 seconds, then free use in runs of up to 12 minutes (so that a Stop can come after ten), which the wearer can start again from the app at most twice, then longer if the owner wants, each ended by the wearer. The alignment starts from the wearer's two judgements in session 1: at 1,1,0,0.05,0 the box on the bottle straight ahead was clicked "Right" for height, sideways and size and, by their typed words, boxes stayed nearer the centre toward the edges; at 1.1,1.1,0,0.055,0, typed, the boxes were "overcorrected" to the sides and "up was ok" (the Frame manager's reading, not checked: a sideways stretch between 1.0 and 1.1, and 1.1 up-down). The coordinator's choice of starting numbers, to be judged by the wearer again: `1.05,1.1,0,0.055,0` (sideways halfway between the two the wearer judged, up-down as in run 4, the middle of the panel kept where it is) | Owner, Frame manager | Taking the headset off ends the first run (moved here from RP2): shown. A run of 10 minutes or more of free use is ended by the wearer's Stop with the view normal: not yet, it moves to session 3 (RP5) |
| L33 | Built in the cloud (#202), on the owner's requests of 2026-12-23 ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The app's own window"): step `LIVE` by window opens the app, the same run behind pages made for the wearer ([guide](camera-hud-guide-2026-12-24.md#the-apps-window)). Home asks one question; the two approved notices follow, unchanged; the running page has the time and a large red Stop; the last page says in plain words what happened, what the boxes named and what to do. The look is an original neon one, drawn from the project's own letters. The boxes carry plain names ("tv", "dining table"), the reports the detector's. With further one-run records staged beforehand (`--next-record`) the last page offers Start again after a clean run; every further run has the question, both notices and a Start of its own. No gate, notice, bound or stop changed, and the other steps' windows are what they were. Not in it, each waiting for a decision of the owner's own: opening the app from an icon with its Start as the approval, one short notice page a session in place of two a run, and a small "on" mark in the headset. Not built yet: saved settings, and moving the boxes from the window | Coordinator, then Frame manager | Merged with CI green: done with #202. Used on the headset on 2026-12-24, with items L34 and L35, in five windows and six runs, one of them by Start again ([E119](../evidence/e119.md)); the wearer said nothing about the window |
| L34 | Built in the cloud (#203), on the owner's words after seeing item L33's pages, "how can this be less clunky i want the feel to go beyond the font color," and, on its first draft, "when the app is running it should be minimal" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The app's own window"): the same pages as one instrument ([guide](camera-hud-guide-2026-12-24.md#the-apps-window)). While the run is on, the page holds only the time under the words "BOXES ON", in a ring that closes towards the run's limit, one line on when to press Stop at once, and Stop. The heat, the charger and the battery show then only as warnings, large and amber, and for these the app reads them every 15 seconds, on a thread that never keeps Stop waiting. The other pages have a strip with the charger and the battery, and the run's number when the window may start more than one, and one framed panel, with a round dial except on the two notice pages, its light amber when something is wrong or has to be done first; tube letters of the project's own; glass buttons narrower than the page, which fill with light while a short wait runs; parts that arrive within a fifth of a second and then rest. The notices stand in two columns, their words unchanged, in type up to about a tenth smaller than item L33's. Stop is as wide as the page and keeps its place and its size from the run's first page to its last, and red is its alone. Beside those readings nothing of the run changed, and nothing of the notices' words, the gates, the bounds or the stops | Coordinator, then Frame manager | Merged with CI green: done with #203. Used on the headset on 2026-12-24 ([E119](../evidence/e119.md)) |
| L35 | Built in the cloud (#204), on the owner's words of 2026-12-23, "Can the boxes them selves have some of this theme" and, shown whole frames and corners alone, "I think full frames, otherwise it gets confusing when the overlap, maybe on overlapping linel goes magenta when they do?" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The app's own window"): in step `LIVE` the boxes on the panel are drawn in the app window's look ([the app's look](../reference/box-panel.md#the-apps-look)): one thin cyan line in a dark casing whose light gathers in two cut corners, and the name in the window's tube letters, in capitals, on dark glass. Where boxes overlap, the smaller one's frame stays whole and the larger one's line is magenta where it runs through it. Boxes stand where they stood and names go by the same rule, whole ones before cut ones; the panel, its size and its transparency are what they were, and it covers about as much of the view. Nothing the app draws is green now, so a view that turns green is always a reason to stop. Every other step draws the plain boxes, as before, the generated header and its digest are unchanged, so no bridge is rebuilt for it, and a run's report says which look it had (`config.box_look`) | Coordinator, then Frame manager | Merged with CI green: done with #204. Seen on the headset on 2026-12-24 ([E119](../evidence/e119.md)): the wearer missed the bottom line of boxes that reach the panel's lower edge (closed with item L36); whether the names can be read was asked and not answered |
| L36 | Built in the cloud (#207), on the owner's words in session 2 ([E119](../evidence/e119.md); [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "How the app's boxes behave"): "There's a lot of false detects", "I'd like to make the boxes move a little bit smoother", "Could they flow from one position to the next?", and boxes with "no bottom uh, boundary". In step `LIVE` on the box panel ([how the boxes move](../reference/box-panel.md#how-the-apps-boxes-move)): (1) a thing is followed from result to result: its box comes up once the detector has found it twice in a row, or more often when it is less sure, stays through a few missed results, and keeps one name; a name that turns up once is not shown. (2) Its box glides to each new place, in up to 30 pictures a second, and moves with the camera's picture while the head turns; small shakes of the detector are smoothed. (3) Every box has all four sides, also on the panel's edge. (4) The camera is looked at 8 times a second, the owner's choice, and each picture as it arrives: until now it waited for a second clock of the same rate, and 107 ms of the 193 between a camera picture and its box had gone by before it was looked at, at 8 a second. (5) The app's reports say whether the headset's tracking service stayed (`tracking_same` was null in session 2). On the cloud's benches, with the real detector at the same threshold: on public photographs seen as by a moving head, wrong names were up for 18 seconds instead of 54, 15 times instead of 156, and the right ones as long as before; on photographs of rooms they came less than a quarter as often and were up for as long as before (item L37 is for those); in a made-up room a name came up about a sixth as often, and a box at rest jumped by more than two pixels 0.5 times a second instead of 5; and with stand-ins for the camera, the detector and the bridge, which displays nothing, a box's picture is answered 65 ms after its camera picture instead of 125. Cloud numbers, not the headset's. Unchanged: the gates, the notices, the bounds, the stops, the second a box may stay up after it was last seen, how every other step draws its boxes (that a picture is looked at as it arrives holds for every camera step), and the bridge, the helper and the watcher, so nothing is built anew on the headset but the folder's Python files and the manifest. Not solved by it: in a fast head turn a box still trails its thing by what the turn does in the delay | Coordinator, then Frame manager | Merged with CI green: done with #207. Seen in session 3 ([E120](../evidence/e120.md)): the wearer clicked "Smooth" for how the boxes moved; a name came up 54 times in 100 seconds, 238 times in session 2 at the same rate, and one time for less than 0.3 s; from a camera picture to its box 179 ms at the median, 193 before |
| L37 | A better recognizer (#207), for the owner's words in session 2, "There's a lot of false detects" ([E119](../evidence/e119.md)). Compared in the cloud on 2026-12-24 on 725 public photographs of rooms ([numbers](../reference/detection.md#recognizers-compared-in-rooms-cloud-2026-12-24)): of the boxes of `mobilenet-ssd`, the app's, 19 in 100 had a wrong name, of those of `yolox-nano` 8 in 100. How much it helps depends on the room: with a couch, a TV or a computer's screen in the picture both gave about as many wrong names (9 and 7 in 100), in the others, mostly kitchens, bedrooms and bathrooms, 31 against 8, since `yolox-nano` knows 80 kinds of things and the other 20. It boxed 57 % of the larger things in view against 39 %, of the 20 kinds both know 62 % against 67 %. With gliding boxes and a moving view it halved the wrong names that were up at a time, all of it in those others; gliding alone made them come less often and stay as long. It is in the repository and in the app's folder on the headset, where it was also the faster of the two ([E103](../evidence/e103.md)); the app takes it by `--detector yolox-nano`, and ran with it from start to end on the stand-ins. Its threads now sleep between two pictures: the app's process took a third less processor time with it than with `mobilenet-ssd` on the cloud's bench. The default stays `mobilenet-ssd`: decision D6 allows no change of model before a set of boxed Frame stills exists, so an earlier change is the owner's to make | Owner, then Coordinator | In session 3 ([E120](../evidence/e120.md)) the owner chose it by click, and after the run clicked "Fewer" for its wrong names compared with session 2; the gliding boxes were new in that run too, so which part is whose is not known. Since the owner's click of 2026-12-24 ("Yes, make it standard (Recommended)") it is the default of step `LIVE` (item L40), with a row in scope |
| L38 | A check of how well the boxes sit, in SteamVR's own picture. Built in the cloud (#208), on the owner's question of 2026-12-24, "Can't we use that display now to troubleshoot and assess how well the boxes are drawn as a troubleshooting and diagnostic tool?" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The mirror as a check of the boxes"). The "mirror" is the video stream in which SteamVR publishes the wearer's view, the room with our boxes in it; that is why it was given up as the app's input, and what is needed here. `box_check`, the seventeenth command ([guide](../guides/box-check.md)), is a second program beside the app, read-only and at lower priority. It looks at that picture for 1 to 60 seconds and gives numbers ([how it measures](../reference/mirror.md#checking-the-apps-boxes)): how often a box is on its thing, with the head still and turning; how far off the boxes are straight ahead and toward the edges; how late they are when the head turns; and, told the run's alignment, one that would put the boxes where the things are. When it cannot tell, it says so: when alike things stand side by side, too few different things were seen, or the head hardly turned. It is meant to answer what session 2 left open, whether boxes near the edges sit on their things. It saves no picture and has no option to. On photographs of rooms in the cloud, with boxes drawn at known places, it found 93 to 98 of 100 again, to 0.03 degrees. In session 4 it ran beside the app for a minute and got one picture of SteamVR's view, so it measured nothing ([E121](../evidence/e121.md)). The picture is one eye's, and which eye is not known, so its sideways number cannot be taken as it is yet. Unchanged: the app, the gates, the notices, the bounds and the stops; nothing is built anew on the headset | Coordinator, then Owner, Frame manager | Merged with CI green: done with #208. The owner allowed it by click for session 3, "Yes, numbers only", and the session ended before the run it belongs to ([E120](../evidence/e120.md)). They allowed it again for session 4, where it got one picture in 60 seconds. Next: why the stream stood still, found without the headset's wearer if it can be; then their yes again, by click in the Frame manager's session, since the picture shows their room, and one check of 30 to 60 seconds during a run of the app. An alignment it names is tried only in a later run, and the wearer says whether it is better |
| L39 | A box as solid as its match is strong. Built in the cloud (#209), on the owner's words of 2026-12-24, "Can the opacity of the box indicate the strength of the match 100 percent opacity doesn't equal 100 per certainty" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "How solid a box is"). In step `LIVE` the room shows through a box the more, the less sure the recognizer is ([what became of it](../reference/box-panel.md#sure-and-unsure-boxes)). What a score is worth was counted first, on the 725 photographs of item L37 ([table](../reference/detection.md#what-a-score-is-worth)): `yolox-nano` was right 99 times in 100 from a score of 0.85 on, `mobilenet-ssd` only 87 times in 100 even from 0.95 on, so each has its own two scores between which a box goes from faint to solid. With gliding boxes and a moving view, of `yolox-nano`'s boxes that looked solid 1 in 100 had a wrong name, of those under half their strength 20 in 100. A box does not flicker with the score, a new one comes on within a fifth of a second, and one whose thing is lost fades before it goes. The fainter a box, the bluer it is, so that its line does not look green, the colour of the fault, before wood or cream paint. `--solid-boxes` draws every box solid, as before, and the report says which it was (`config.box_fade`). What comes up, where it stands and how long it stays are unchanged, as are the panel, the gates, the notices, the bounds and the stops; nothing is built anew on the headset. It is the first time that anything half clear is sent to the panel: how the Frame shows it is not known | Coordinator, then Owner, Frame manager | Merged with CI green: done with #209. In session 3 ([E120](../evidence/e120.md)) the wearer clicked "I saw no difference". The difference may be too small, there may have been few unsure boxes, or the Frame may not show a half-clear pixel as half clear: the report does not tell. Replaced by item L40, colour in place of opacity |
| L40 | Boxes that say by their colour whether they are sure, that glide more gently, and the better recognizer as the app's own. Built in the cloud (#212), on the owner's words of 2026-12-24, "Maybe sure vs unsure can be a color instead of opacity?", after they saw no difference in session 3 ([E120](../evidence/e120.md)), and on two clicks in the coordinator's session: "White" for the unsure boxes and "Yes, make it standard (Recommended)" for the recognizer ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "Sure boxes cyan, unsure ones white"). In step `LIVE` a box is cyan when the recognizer is sure of its name and white when it is not, its name's letters too, and both are solid ([the rules](../reference/box-panel.md#sure-and-unsure-boxes)); it seldom changes, about twice a minute on the cloud's bench, and then one colour melts into the other. There, of `yolox-nano`'s cyan boxes 1 in 100 had a wrong name, of its white ones 18 in 100, and 91 in 100 of all wrong names were white. The report says how many of the boxes sent were sure and how often one changed its colour, which the report of session 3 could not. On their further words, "The gliding was better but it could also be a little more pronounced", a box now sets off gently, settles gently and takes its speed along from one result to the next ([how the boxes move](../reference/box-panel.md#how-the-apps-boxes-move)): in a steady turn of the head it went by starts, eight times a second all but standing still and then at 2.6 times the turn's speed, and now keeps to 0.7 to 1.2 times; it trails the turn by 30 ms more for that. `--glide` makes it softer or brisker for one start of the app, Start again included, so that the wearer's word can be followed within a session. The app names things with `yolox-nano` unless `--detector` says otherwise; every other camera step keeps `mobilenet-ssd`, which stays the default of the recognition commands (`box_check` has used `yolox-nano` since item L38). Its threads sleep between two looks, as since item L37, but no longer in the middle of one, which had made each call a quarter longer in the cloud. On the Frame a call took 80 ms in session 3 where it was 26 in a check in November ([E103](../evidence/e103.md)); other things differed too; in session 4 it took 57 ms in the first run and 67 in the second (E121), with another version of the camera service too. The app's first page says what the colours mean, and that all are cyan in a run with one colour. `--one-colour` draws every box in cyan; `--solid-boxes` and `config.box_fade` of item L39 are gone. Unchanged: the rules by which a box comes up and how long it stays, the panel, the gates, the notices, the bounds and the stops; nothing is built anew on the headset | Coordinator, then Owner, Frame manager | Merged with CI green: done with #212. Session 4 ([E121](../evidence/e121.md)): asked whether the colours tell sure from unsure the wearer clicked "Yes", and on the gliding they typed "Glide seems okay, but they do flicker and seem a little bit jittery." (item L42) |
| RP5 | Session 3, the app with items L36 to L39. It ran on 2026-12-24 on the owner's session click ([E120](../evidence/e120.md); the Frame manager's reports, nothing about the run verified from the cloud): the first run, 100 seconds, with `yolox-nano`; nothing crashed or restarted, SteamVR took 2,458 box pictures and its memory grew by 1.4 MB at most. The owner ended the session after it, so the free use, its sampler and the box check did not run. The item as it was planned: the second checkout brought to the main branch as it is then (no program is built anew), a new checkpoint manifest, the validation; then, on the owner's session click and with the headset on, one run of 100 seconds to look at the boxes, and free use in runs of up to 30 minutes, each ended by the wearer. In that click the owner also chooses which recognizer names the things, the one used so far or `yolox-nano` (item L37), and whether the boxes are checked in SteamVR's own picture in the long run (item L38). No camera check before them, unless the platform has changed since session 2: the first run is short and says itself what the camera does. That run is also the first look at how SteamVR takes three to four times as many panel updates ([risks](#risks)): the Frame manager reads the memory of SteamVR's compositor and server before the session's click and before and after the run, the wearer says whether the boxes still moved at its end, and no longer run follows unless both are in order. The alignment stays 1.05,1.1,0,0.055,0 until the wearer says where boxes near the edges sit | Owner, Frame manager | The wearer says how the boxes move and whether the names are right more often than not: "Smooth", and "Fewer" wrong names than in session 2. A run of 10 minutes or more of free use is ended by the wearer's Stop with the view normal (from RP4): not yet, it moves to session 4 (RP6) |
| RP6 | Session 4, the app in free use. It ran on 2026-12-25 on the owner's session click ([E121](../evidence/e121.md); the Frame manager's reports, nothing about the runs verified from the cloud): 100 seconds to the limit, then 7 min 54 s until SteamVR's compositor was killed. The wearer tells the two colours apart ("Yes"), on the gliding they typed "Glide seems okay, but they do flicker and seem a little bit jittery."; the box check got one picture and measured nothing. A run of 10 minutes or more ended by the wearer is still open; it follows in item RP9. What it was to be: brought to the main branch as it is then, the manifest and the validation as in session 3; on the owner's session click and with the headset on, first one run of 100 seconds, since item L40 changed how the boxes are drawn (rule 7), then free use in runs of up to 30 minutes, each ended by the wearer, with the box check in the first of them if the owner allows it again. The Frame manager reads the memory of SteamVR's compositor and server before the click and every few minutes of a long run: 100 seconds of it left nothing behind, 30 minutes are not known ([risks](#risks)). Fewer dialogs than in session 3, where four questions, a request and notifications came at once. The alignment stays 1.05,1.1,0,0.055,0 until the check or the wearer says where the boxes sit | Coordinator, then Owner, Frame manager | A run of 10 minutes or more of free use is ended by the wearer's Stop with the view normal (from RP4 and RP5), and the wearer says whether the two colours tell sure from unsure and how the boxes glide (item L40) |
| L41 | The validation's stand-in for the presence watcher leaves on its stop signal wherever the signal lands. Found in the cloud after main's own check run of item L40's merge failed in one test of 2,858 on 2026-12-25 (`window_targets_failed` in the whole-path validation; the tree had passed before the merge, and the failed job's one re-run passed). The stand-in set its stop from its signal handler, the handler the stop relay replaced in November, and locks itself up when a SIGTERM lands inside its own wait: 66 times in 3,000 with its heartbeat shortened to 0.2 ms and none in 3,000 with the fix, at its real period of the order of 1 to 14 stops in 100,000 ([the record](../reference/development-checks.md#the-validation-stand-ins-stop-handler-2026-12-25)). The watch then kills it, the camera run reads `cleanup_failed` and the validation's part is not ok. The stand-in now takes its stop from the relay, as the guard's workers do; a test raises the signal at that very place; a test searches the checkout for a signal handler that sets an event itself, and the one other, in a test's worker, is gone; and the whole-path test's message for a failed validation carries the failed part as reported and how each camera pass's and each camera half's helper and watcher ended, which the failed run's did not. Whether that run failed in this way cannot be read from its log; its reason, its other parts and its time, close on eight seconds more, fit. A validation on the Frame uses the same stand-in (part B of a session's page), so one there can fail the same way until its checkout has this change, by the cloud's counts of the order of once in a thousand validations (the Frame's own rate is not measured); a second validation would then very likely pass, and a session's page stops on a failed one and asks the coordinator. Unchanged: the watcher itself, every device mode (none can launch the stand-in), the validation's own report, the gates, the notices, the bounds | Coordinator | Merged with CI green: done with this change. Next: nothing of its own; the Frame's checkout takes it with the update of the session after session 4 (RP6) |
| L42 | Box pictures that SteamVR is not given a copy of, and a window that ends with its desktop. Built in the cloud (#216), after session 4 ([E121](../evidence/e121.md)): the wearer saw the boxes flicker and jitter a little, and in the long run free memory fell and SteamVR's compositor was killed, neither shown to be the copies' doing. The bridge makes three buffers once, gives them to SteamVR once and writes each picture into the next of them ([how](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25)); where the headset does not take such buffers it goes on with copies, as before, says so in the report, and the run ends after 100 seconds. A box now rests while its thing does: what stays within the recognizer's own shaking moves nothing ([the rules](../reference/box-panel.md#how-the-apps-boxes-move)). The app's window no longer waits for a Close when the desktop it is on is gone. In session 5 ([E122](../evidence/e122.md)) SteamVR took the buffers and every call, and the wearer saw old boxes stay in front of them: this way is no longer used unless asked for (item L43). The resting boxes were on in both of that session's runs and stay | Coordinator | Independently reviewed and tested in the cloud; then session 5 (item RP7): the shared pictures did not hold there, the rest is in the app |
| RP7 | Session 5, the app with item L42. It ran on 2026-12-26 UTC on the owner's session click ([E122](../evidence/e122.md); the Frame manager's reports, nothing about the runs verified from the cloud): 100 seconds with shared pictures, in which the boxes "persisted much longer than they should have and didn't clear", and 100 seconds with copies, in which they followed and cleared, "Yes, as in the past". Nothing crashed or restarted during the runs. The free use of up to ten minutes was only for a run with shared pictures in order, so it did not run; asked whether the boxes flickered, the wearer answered with those words, and after the copies it was not asked | Owner, Frame manager | The wearer says whether the flicker and the jitter are gone, and a run of free use of up to ten minutes ends with the view normal: neither yet, both move to item RP8 |
| L43 | Copies are the standard way of the box pictures again. After session 5 ([E122](../evidence/e122.md)): SteamVR took the shared buffers of item L42 and answered every call, and the wearer saw old boxes. The bridge makes and names such buffers only when `SIGHTCIRCUIT_PICTURES` asks for them; otherwise its calls are those of the runs before item L42 ([how](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25)). A camera run still ends 100 seconds after the bridge is ready, because the crash of session 4 came in a longer run with copies and its cause is not known, and the app's last page says so in plain words. Next: item L44, a way to hand the pictures over that neither leaves old ones nor flickers, was tried in session 6 ([E123](../evidence/e123.md)) and does not work; item L46 is the next. In that session a run with copies had boxes that followed and cleared, and flickered ("Yes, quickly"), and two display errors of the kernel, so the bound of 100 seconds stays | Coordinator | Independently reviewed and tested in the cloud, a test that a run without the request makes no such buffer and copies and shows every picture; then session 6 (item RP8), where the boxes followed and cleared: done |
| L44 | Shared box pictures written the way another program for the Frame writes them. Tried in session 6 ([E123](../evidence/e123.md)), and it does not work: with `shared` and with `shared-shown` SteamVR answered every call and the wearer saw old boxes stuck in front of them. Why is not known. Both stay only as a request, until item L46 replaces them. As it was built: Frametop hands SteamVR three buffers once and names them in turn, as item L42 does, and by its own notes that ended the flicker of the copies there; it writes each picture through the graphics driver's mapping, where our bridge wrote past it. The bridge now writes through the driver too, never into the buffer named last, and goes on with copies when the driver does not map one or none is free ([how](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25)). That this was the cause of the old boxes is possible and not shown; the independent review doubts it, from the public driver sources, and nothing in the cloud can show it. Copies stay the standard; `SIGHTCIRCUIT_PICTURES=shared` asks for this way, `shared-shown` for the same with a show after every picture, in case SteamVR reads a buffer again only then | Coordinator | Independently reviewed and tested in the cloud on a pretend driver whose mapping reaches the buffer only when it is handed back; then session 6 (item RP8): neither way passed there, so it does not become the standard |
| L45 | The app opened from an icon, with a launch screen in a 1980s look and its Start as the approval of the run. Built in the cloud (#218), on the owner's words of 2026-12-27, "start launching without any unnecessary warnings or waits" and "Make it seem fun in the 80s retro vibe", and their "Yes" to a drawing of it ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The app's launch screen"; [guide](camera-hud-guide-2026-12-24.md#the-app-from-its-icon)). The launch screen offers the time (100 seconds, 5 minutes, 10 minutes, or open: until the wearer stops it, 30 minutes at most), the colours (cyan and white, or all cyan) and how the boxes move (snappy, smooth, dreamy); it names the recognition model, `yolox-nano`, with a button that lists the 80 things it knows, and shows the charger and the battery. Under Start stand two lines, how to stop and what the camera does, in place of the notices' pages. No question comes before Start, nothing has to be scrolled, and Start waits only 0.6 s after the page appears; Quit stands beside it, and Cancel while the run is made ready. At the press the app writes the one-run record of that run, for step `LIVE` alone; the run's own process verifies and spends it as before. After a run that ended as planned with its boxes confirmed gone, one page has the time, how many kinds of things were named and which the longest, and one question, whether the room looks normal, and leads back to the launch screen; the timed look around is gone there, and any other end keeps the earlier pages with their question and the look around. A press meant for Stop answers and starts nothing there: no answer lies where Stop was, and an early press starts the wait anew. If SteamVR stopped during the last run, or that run left no report, the launch screen says so before the next Start. One app is open at a time. The pages that open are drawn once and stand still, since the headset gets hot. While the box pictures go as copies (item L43), only 100 seconds are offered; the longer times were to come with shared pictures (item L44), which did not work in session 6 ([E123](../evidence/e123.md)); they come with another way once a session shows that it works (item L46), or with a decision on longer runs with copies. Unchanged: the gates, all closed; one record for each run; the presence watch; the wearer's two stops, Stop the largest button; the line on when to press Stop at once; no picture is saved; every other step and its approval; and `LIVE` by window with a staged record, its pages and Start again. Nothing of it has run on a Frame | Coordinator, then Owner, Frame manager | Independently reviewed twice and tested in the cloud, merged with CI green: done with #218. It was not offered in session 6. Next: item L47, then on the headset in session 7 (item RP9), installed on the owner's click in the Frame manager's session: the wearer opens the app from its icon, starts a run and ends it, says how the page reads and feels, and the view stays normal |
| RP8 | Session 6, the app with items L43 and L44, with the bridge built anew. It ran on 2026-12-28 on the owner's session click ([E123](../evidence/e123.md); the Frame manager's reports, nothing about the runs verified from the cloud): 100 seconds with `shared`, "No, old boxes stuck"; 70 seconds with `shared-shown`, ended by the wearer's Stop, "Old boxes stuck again"; and 100 seconds with copies, in which the boxes followed and went away and flickered, "Yes, quickly". Nothing crashed or restarted. In the last run the kernel reported two display errors (vblank timeout), and by the page's rule no further run was started, so there was no free use, and the app from its icon (item L45) was not offered. What it was to be: on the owner's session click and with the headset on: first one run of 100 seconds with the shared pictures as item L44 writes them (`SIGHTCIRCUIT_PICTURES=shared`), and the wearer says whether the boxes follow and clear, and whether they flicker. Their answer counts for the shared pictures only if the report says `way` `shared` with none copied; else it was a run with copies, and the reason is recorded. If they do not follow or clear, one more such run with `shared-shown`; if that fails too, the next runs use copies, staged at 100 seconds so that the notice names the time they take, as many as the owner likes with Start again. If they do and the view is normal, free use with the shared pictures follows, first for at most ten minutes. The Frame manager reads memory and the kernel's display errors as in session 5 | Coordinator, then Owner, Frame manager | The wearer says that the boxes follow and clear, and whether they flicker; the view stays normal and SteamVR's processes the same: done, with the result that neither shared way works and that copies follow, clear and flicker. A run of 10 minutes or more ended by the wearer moves to item RP9 |
| L46 | The box pictures as an ordinary Vulkan image, asked for with `SIGHTCIRCUIT_PICTURES=vulkan` ([how](../reference/overlay.md#vulkan-pictures-2026-12-28)). Built in the cloud (#221), after session 6 ([E123](../evidence/e123.md)): the shared buffers show old boxes in every form tried, and the copies flicker. This is the usual way of native overlays: the bridge uploads each picture to an image of its own and names it, and SteamVR's client library does the rest on the bridge's own queue. Any step that fails goes on with copies and says why. Whether SteamVR on the Frame takes it, shows the boxes rightly, in the same colours and without flicker, is not known. By public reports SteamVR 2.19.3 to 2.19.6 for Linux crashed with such overlays and 2.19.7 does not ([SteamVR for Linux #1078](https://github.com/ValveSoftware/SteamVR-for-Linux/issues/1078)), so the version on the headset is read before the first run. Copies stay the standard until it has passed there; then it takes the place of the two shared ways of item L44 | Coordinator, then Owner, Frame manager | Independently reviewed and tested in the cloud, merged with CI green: done with #221. Next: judged on the headset in session 7 (item RP9): the wearer says whether the boxes follow, clear and flicker |
| L47 | The app from its icon ends a run itself when something goes wrong beside it, and waits less afterwards. Built in the cloud (#221). In a session the Frame manager watches the kernel's display errors and the free memory and asks the wearer to press Stop; nobody watches beside the app opened from its icon (item L45). So during its runs that app follows the kernel's journal for the display driver's "vblank timeout" and reads the free memory every 5 seconds; the first such line, or a fall of more than 1 GB, ends the run as Stop does, and one page says why and asks whether the room looks normal ([guide](camera-hud-guide-2026-12-24.md#the-app-from-its-icon)). A watch that cannot be held ends nothing, and the report says so. After an end that still has a timed look around it takes 5 seconds there, on the owner's words of 2026-12-28, "I don't want to wait 30 seconds anymore at the end of the run. I'd like to make it at most 5 seconds." ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The wait after a run"); after a planned end that app has no timed look around. Unchanged: the window opened with a staged record and its 10 or 30 seconds, the wearer's two stops, the bounds and the gates. Whether the headset's journal can be followed from the app is not known before it has run there | Coordinator, then Owner, Frame manager | Independently reviewed and tested in the cloud, merged with CI green: done with #221. Next: in session 7 (item RP9), where a run's report says that both watches were held |
| RP9 | Session 7, the app from its icon. Next, once items L46 and L47 are merged; its result is not known. On the owner's session click in the Frame manager's session the app is brought up to date and its icon installed (items L45 and L47). Its first run is one of 100 seconds with the Vulkan pictures (item L46), and the wearer says whether the boxes follow and clear, and whether they flicker. Then it goes on as RP8 was to: if the boxes are right and the view is normal, free use follows, first for at most ten minutes; if boxes stick again, the next runs use copies, 100 seconds each | Coordinator, then Owner, Frame manager | The wearer opens the app from its icon, starts a run and ends it, and says how the page reads and feels; they say whether the boxes follow, clear and flicker with the Vulkan pictures; the view stays normal and SteamVR's processes the same. Still open from RP4 and RP6: a run of 10 minutes or more of free use that the wearer ends with Stop |

After RP2 the project says "live boxes are back, in short runs"; only after
a run of ten minutes or more that the wearer ends (RP4, then RP6, now RP9), "the
program is running". The first is said since session 1
([E118](../evidence/e118.md)), and since session 2 ([E119](../evidence/e119.md))
with both of the wearer's stops seen to end a run.

**Rules of a session.** Rule 1's one click, rule 4's first sentence, rule 5
(given on 2026-12-06 for the acceptance sitting and kept here by the
coordinator) and rule 8 are the owner's answers recorded in scope, with two
readings that are the coordinator's. In rule 4 the option the owner clicked
speaks of the run the kill ends ("That run is ended and not counted."); that
a run already ended is also discarded when the kill comes in its watch is
the coordinator's reading. In rule 8 the clicked option reads "A one-page
checklist per session with one quick check."; that the page is the Frame
manager's and the quick check one cloud rehearsal of its commands is the
coordinator's reading. Rules 2 and 3 and the rest of rule 4 are unchanged
from before, except the wearer seated in every run (the owner's answer of
2026-12-06 on screens had the wearer turn the chair or stand at the
camera-box steps) and the one-minute limit for a black view. Those two, the
place of the click, what session 1's click reopens and skips, and rules 6
and 7 are the coordinator's, from the council's plan, and are not the
owner's decisions.

1. One click per session, in the Frame manager's session, at the session's
   start. Its text says what it reopens, what it skips and what will run.
   Session 1's click reopens the camera track and the displayed steps for
   that session only, and goes to camera boxes without steps L-D3, L-D2, B4
   and L-D4 first. Until it is clicked everything stays stopped. A typed
   message is not that click. In the app that the wearer opens from its icon
   (item L45), once it is installed on such a click, the wearer's press on
   Start is the approval of that one run of step `LIVE` instead
   ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), row "The app's
   launch screen").
2. Every run is under its own one-run record and every gate stays closed. No
   pixels are saved. The wearer is seated and the charger is connected.
3. The wearer's two stops end any run: the window's Stop, and taking the
   headset off.
4. A kill of the headset's tracking service (row L31) ends the run in
   progress, if there is one, and that run, or the run in whose watch the
   kill came, is discarded (the three kills of 2026-12-12 and 2026-12-20
   came after a run's end, [E116](../evidence/e116.md),
   [E117](../evidence/e117.md); the fourth, on 2026-12-22, came after the
   camera check's end and before a run's Start,
   [E118](../evidence/e118.md); sessions 2 and 3 had none, [E119](../evidence/e119.md),
   [E120](../evidence/e120.md); before session 4 it crashed twice, once with
   the Arcturus application's closing, [E121](../evidence/e121.md)); the session continues
   once the owner clicks that the view looks normal. A crash of SteamVR's compositor or server, a
   view that turns green, freezes or stays black for more than a minute, or
   any other unexplained change of the view ends the session, and the camera
   track and the displayed steps are then stopped until the owner reopens
   them.
5. If the Arcturus application was open, the camera is used only once it
   has been closed for five minutes and the owner says the view looks normal
   (the owner's answer of 2026-12-06).
6. No temperature limit. The Frame manager reads temperature, throttling
   state, battery and charger, and the process numbers and start times of
   SteamVR's compositor, server and tracking service before the first run
   and after each run. If a reading shows the headset slowing itself, no new
   run starts and the headset rests, off the head, until a reading is clear;
   if it is still not clear after ten minutes the owner is asked by dialog
   whether to go on: a pause, not a stop. In a session a sampler may also read
   every 10 seconds during the long runs (session 2's click named it,
   [E119](../evidence/e119.md)), and a second small reader, a script that the
   session's page gives in full, may note for one minute of a run which
   processor cores the app's threads work on and how fast those cores run,
   reading `/proc` and `/sys` only and keeping numbers only; each only if that
   session's click names it. Between two runs started
   from one app window (item L33) the app takes these readings itself: it
   offers and starts no further run once the compositor or the server is not
   the process it was when the app opened, nor while it reads that the
   headset slows itself or that the charger is off (the app opened from its
   icon, item L45, does the same but for the charger, which holds nothing
   back there), and each run's report
   holds what it read. What it cannot read it does not judge (null in the
   report). During a run it also reads them every 15 seconds (item L34), only
   to show the wearer a warning: that stops nothing and is in no report. The
   Frame manager reads before the window's first run and after
   its last, and between two runs what the app's reports leave out.
7. No run longer than 100 seconds starts until two things have been seen on
   the headset: taking the headset off ends a displayed camera run, and a
   camera-boxes run of 100 seconds ends with SteamVR's compositor and server
   still the same processes. Both were seen in session 2
   ([E119](../evidence/e119.md)). After a change to how the boxes are drawn or
   sent, the first run on the headset is again one of 100 seconds.
8. The Frame manager works from one page from the coordinator, sent only
   after its commands have been rehearsed once in the cloud. The record of a session is
   written afterwards from its saved reports and does not hold up the next
   session.

**What this suspends.** The acceptance sitting of
[stable version 1](#stable-version-1) is no longer what comes next. Set
aside with it, until the acceptance is taken up again: the order of its five
steps; its rules of one sitting and one build; its cards; its route steps
from 6 on, except the owner's two answers recorded in step 6 that rules 1
and 5 rest on ("Clicks only" and "Go on after five minutes (Recommended)");
and the checks its decision 3 asks for after a platform change, except the
helper's description, its GPU query, the new manifest and the one
recognition check. Rows G8 to G10 stay open and
unclaimed; a run of this section counts toward no row unless the owner later
says so. Steps L-D3, L-D2 and B4 remain available as diagnostics, each under
its own record.

### Stable version 1

**Not the route since 2026-12-22.** That day the coordinator, on the owner's
typed direction, stopped treating this section's acceptance sitting as what
comes next; [the running program](#the-running-program-2026-12-22) lists what is
suspended. The definition the owner accepted on 2026-12-06 is unchanged and
is kept, should the acceptance be taken up again.

**Status: accepted on 2026-12-06.** The owner's instruction that day, in the
coordinator's session: "Make a goal to get to a stable version of the
application that runs as quickly as possible." The coordinator wrote this
section from it, after three independent proposals and two independent
critiques of them, and corrected it after four independent reviews of its
text. The same day the owner accepted the definition as the question summarised
it ("Yes, with one-build rule (Recommended)", decisions 1 and 7) and answered
the decisions listed at the end, by dialog in the coordinator's session
([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)); decisions 9 and 12
waited for results named under them and were answered later that day, and
decision 4 was not put and is not needed (route step 3). Nothing in this
section opens a gate, accepts a row or approves a run; what the owner reopened
is for one acceptance sitting, each run under its own one-run record and on
the owner's word at the time. On 2026-12-11 the owner split that sitting in
two ("Two shorter sittings (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)):
L-D3 and the run ended by Stop in a first sitting, with no camera, and L-D2,
B4, L-D4 and L-D5 in a second on a later day ("Yes, in sitting 2"), resting
on the first sitting's L-D3 if nothing changed since ("Count it if nothing
changed (Recommended)"; route step 6 has the conditions). The first sitting
ran on 2026-12-12 ([E116](../evidence/e116.md)). After it the headset's
tracking service was killed and restarted twice, which stopped the camera
track and the displayed steps until the owner reopened them; the owner
reopened them that day for a second sitting that starts with the two short
camera checks and L-D3 again ("Reopen, camera checks first (Recommended)").
The second sitting began on 2026-12-20, on a shorter card the owner asked for,
and ended before L-D2 when the tracking service was killed a third time in the
watch after L-D3 ([E117](../evidence/e117.md)): the camera track and the
displayed steps are stopped again and not reopened, and the owner chose to
update SteamOS and the Arcturus application before anything else ("SteamOS
and Arcturus app"), which changes decision 8 for those two updates.

The instruction is read both ways: reach a stable version by the shortest
route, and have the application itself start and follow quickly. As accepted,
stable version 1 is not made faster before its tag: it measures how
fast it is, and making it faster is the first work after the tag (part of
decision 1).

**The goal.** Stable version 1 is one frozen, tagged build of SightCircuit on
which the owner has accepted rows G8 and G10 as written and G9 as written or
as restated under decision 4 (G7 stands as accepted on
[E106](../evidence/e106.md), on an earlier build), from headset runs started
from the headset window and recorded as evidence entries, with B4's accepted
conditions and step L-D4's row met first. In every counted run SteamVR's
compositor and server kept running and passthrough was unchanged through the
watch, and in the runs that ask the wearer whether the boxes went (L-D3, L-D4
and L-D5) the expired boxes left the wearer's view. It is reached in the
fewest sittings the open results allow, by changing nothing that would reopen
evidence already gathered, and the application's speed is measured and
reported in every counted run.

A counted run is a run of L-D3, L-D2, B4, L-D4 or L-D5 under its own one-run
record, offered for criteria SV2 to SV6 below. The pause observation, the
camera checks, the positions run (route step 1) and the run ended by Stop
(decision 10) are not counted runs.

**What stable means**, as what the wearer can rely on:

- A box that has expired, been stopped or lost its object leaves the view, by
  the wearer's eye (row L27, G9, step L-D4).
- The panel keeps updating and does not freeze (G8).
- With the head still, the bottle within 1 m in the region of view is boxed
  and named for at least 90% of a contiguous 60 seconds, with no gap over
  2 s, and the wearer agrees. The box is on it at the centre and on or
  touching it at four other positions, in a run started from the headset
  window (G10, with B4's alignment). Nothing is claimed during head turns.
- Taking the headset off ends the run and hides the panel (L-D4, G10).
- Every end leaves SteamVR running and passthrough unchanged: the end of
  [E109](../evidence/e109.md) is not repeated.
- Nothing is saved beyond counts, labels, boxes, timings and format
  metadata.
- It is one named build, accepted on named builds of SteamOS, SteamVR, Mesa
  and the Arcturus application. After a platform update the checks this work
  order asks for (`--describe`, the offline tests and `--query-gpu`; and,
  after an Arcturus update, the two camera checks, each of those two on the
  owner's approval) show only whether the build and the camera path still
  work there. They display nothing: whether the displayed path still holds is
  not shown until a displayed step runs on the new platform.

What it does not show is that it works every time. Each step is shown once,
and each run needs the owner's approval and its own record. The runs that
display camera results last at most 40 s (L-D4) or 100 s (L-D5), on one
bottle, which G10 asks to be within 1 m; only L-D5 judges where the box sits,
with the head still at five positions. It does not show that the build keeps
working after a later reboot, standby or platform update, beyond the runs that
happen to follow one. Nor does it show an end by a signal on the headset. An
end of a displayed run by the window's Stop has been shown on the headset once,
in the short run the owner added for it (decision 10), on synthetic boxes with
no camera ([E116](../evidence/e116.md)). Every other displayed run there so far
ended on its schedule or in an error, the counted runs add the end on taking the
headset off, and the other ends are shown on the fake runtime only (row L12).

**Exit criteria.** They are numbered SV1 to SV9, to keep them apart from the
SDK lane's items S1 to S9 further down this page. The rows are cited, not
paraphrased, and none is weakened; SV2 names the one case in which the owner
may restate a row's condition, decision 7 was the only way a pass line could
be added to one (the owner added none), and decisions 11 and 12 and the
owner's answer of 2026-12-06 on the canary's copy are three cases in which,
on the owner's word, a row's wording may be edited by a reviewed edit: to
name the record that shows a condition, the condition staying as it is
(decision 11, so edited in rows L-D4 and G10 by the owner's decision of
2026-12-06), to say which solution of B4's step a run uses (decision 12,
answered on 2026-12-06 with its way (a); rows L-D4 and L-D5 took that
wording by a reviewed edit on 2026-12-08, before the runs they apply to), or to name what
shows the canary's positive control (rows L-D2 and G8: the same picture
shown on a fixed monitor in place of a printed copy held in view, the
condition staying as it is; [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)).

| # | Criterion | Shown by |
| --- | --- | --- |
| SV1 | Row L27 closed on the wearer's observation | The pause observation the owner approved on 2026-12-04, if every pause was seen to clear; otherwise the first L-D3 run that shows every pause clear. Met on 2026-12-06 by the pause observation ([E112](../evidence/e112.md)) and the owner's word on it: asked with E112, the owner answered "Every pause was clear", the option that read "You tell me now that every pause you saw was blank and you only lost count. The row closes on today's record." ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), so SV1 is met on E112's answers together with the owner's later word on them, rather than on the wearer's recorded answers alone, and row L27 is closed in this work order (route step 3); E112 is not changed. On the build the version uses it is shown again by G9's run, whose row asks the wearer at each stop |
| SV2 | G9 accepted as written, or as the owner restates it under decision 4 with a reviewed edit of the row before its run (step L-D3) | A headset run, its evidence entry and the owner's acceptance |
| SV3 | G8 accepted as written (step L-D2) | The same |
| SV4 | B4's pass conditions met as the owner accepted them on 2026-12-02, and its alignment used for L-D4 and L-D5 | A headset run, its two reports (the targets' and the camera run's), its evidence entry and the row's verdict in it |
| SV5 | Step L-D4's row met, with the first presence stop on the displayed path | A headset run, its report, its evidence entry and the row's verdict in it |
| SV6 | G10 accepted as written (step L-D5 from the headset window) | A headset run, its evidence entry and the owner's acceptance |
| SV7 | Stricter than the rows: every counted run on one commit and one manifest digest, and started from the headset window (of the rows only G10 says that a terminal run does not count; this work order already routes every displayed step through the window); in each, cleanup ok, the paced retirement complete, and vrserver and vrcompositor the same processes before the run and after its watch. No evidence entry records whether vrcompositor keeps its process through a standby with our bridge connected, as the one that ends L-D4 and L-D5. By the Frame manager's reports of 2026-12-06 it kept its process from the boot of 2026-12-03 through several standbys, none of them with our bridge connected ([E111](../evidence/e111.md), [E112](../evidence/e112.md), [E114](../evidence/e114.md)). If L-D4 or L-D5 shows a change of process that follows only the planned standby, it is reported, and this condition is put to the owner again for those two runs | Each run's report and the Frame manager's readings, as in [E110](../evidence/e110.md) |
| SV8 | That commit tagged `stable-1`, the checks green there on x86_64 and on an ARM64 run, any retry reported, and a note naming the platform builds it was accepted on. The tag is not a package version: `pyproject.toml` reads 0.1.0 on that commit and is not changed there | The cloud |
| SV9 | Speed reported for every counted run from the fields its report holds: for L-D4 and L-D5 capture to display, inference and processing, input age, and the time from Start to the first box; for L-D2 and B4 the camera run's inference and processing times; for L-D3 the time from each deadline to the hide's return. The extraction, from named report fields, is written into the step card before the run | The runs' reports |

The manifest records the SteamOS build, the kernel, the SteamVR package, the
Python identity and the versions of NumPy, OpenCV and ONNX Runtime (the only
packages it names) beside the commit and the files. A change in any of them
makes the old manifest fail verification, so a new one, with a new digest, is
written, and SV7 is then met only by repeating the counted runs made before it
(under decision 8 the owner decided on 2026-12-06 to hold updates until the
tag, where Steam allows it; the settings are the owner's to change, and no
record yet says they are set; on 2026-12-20 the owner chose to update SteamOS
and the Arcturus application once before the tag, with no counted run standing). A SteamVR update that leaves the package's
version unchanged is not seen, nor is a change to any other Python package,
PySide6 for the headset window among them. Mesa and the Arcturus application
are not in the manifest: after an Arcturus update this work order asks for the
two camera checks before any camera run.

**The application's speed.** It is measured in every counted run and reported
as SV9 lists. The rows' numbers stay the only pass lines, as the owner
decided (decision 7): G10's capture to display at most 400 ms and inference and
processing at most 200 ms, both at the 95th percentile, and its input age at
most 1,000 ms, the maximum over the 60-second window; and the 200 ms 95th
percentiles of G8 (the camera's inference with the bridge running) and of
L-D4. E109, a run started by typing, measured capture to display at a median
of 159.1 ms, 179.3 ms at the 95th percentile and 197.0 ms at most, from the
helper's acquire time to the bridge's present call returning and not at the
display, at five updates a second. Each counted run's figures are reported
beside these, so a slower build is seen; no new line is drawn. The time from
the window's Start to the first box is reported too, from fields the reports
already hold; no headset run has measured it from the window yet (the camera
HUD guide gives E109's first bottle box 478 ms after the run's start, which
counts from the bridge being ready and not from the typed start; E109's entry
does not record it), so it has no line. The paced end, the watches and every
bound stay as they are: the bounds cost nothing on a good run, and the paced
end takes about three quarters of a second after the panel is hidden. It is
the rebuilt bridge's end, and SteamVR survived it in E110, in E112 and in both runs of E116
(in E117's L-D3 vrserver and vrcompositor were the same processes after it too, and the
tracking service was killed 80 s after that run's end: row L31);
[E108](../evidence/e108.md)'s older end was survived too, and E109's was not.
What would make the display feel faster (ten updates a second, a shorter
display age) changes what G8 and G9 were written for and what the compositor
is asked to do, so it is the first work after the tag and not before it.

**Where it stands on 2026-12-06.**

- **Shown on the headset:** camera input and recognition
  ([E99](../evidence/e099.md), E100, E103, E105 to
  [E107](../evidence/e107.md), [E113](../evidence/e113.md) and
  [E114](../evidence/e114.md); E102's probes read metadata only, and E101 and
  E104 opened no camera); the presence stop without display (G7, E106); the
  box panel (E108, which ended in error at its pause) and the whole displayed
  path for 30 s (E109, at whose end SteamVR's compositor crashed); a clean
  paced end of a synthetic run (E110, and again in E112); two displayed runs
  started from the headset window, with the wearer's answer that the panel went
  blank in each pause of L-D3 (E116; G9 not accepted), and L-D3 once more from
  the window in a run its card does not count (E117).
- **Not shown:** that a hidden panel leaves the wearer's view, by any record
  (row L27 is closed by the owner's word: the observation the owner approved
  on 2026-12-04 ran on 2026-12-06 and completed ([E112](../evidence/e112.md)),
  the runtime confirmed each hide, and the owner, asked with E112, answered
  "Every pause was clear"; route step 3); an end like E109's on the rebuilt
  bridge;
  G8, B4, G9 and G10; step L-D4's row, with the presence stop on the displayed
  path.
- **The camera half.** By the Frame manager's reports the camera provider's
  socket, which every camera step needs, was absent from the Arcturus
  application's update of 2026-12-01, across four builds of it and one reboot,
  until 2026-12-06, when the owner opened and closed the Arcturus application
  and the socket came back, the camera service having restarted from the
  application's own bundle, with no crash and no SteamVR restart
  ([E111](../evidence/e111.md)). The owner's answer that the two camera checks may
  follow in the same sitting was given for a re-install by the owner (decision
  5), and this return came, by the owner's later answer, without one; by the
  Frame manager's report the owner confirmed in its session that day that the
  checks may follow in that sitting.
  Each check, and the positions run after both (route step 1), was to run only
  on the owner's word at the time. The two checks each ran once that day, the
  probe ending `ok` and the recognition check processing 50 of 50 frames
  ([E113](../evidence/e113.md); route step 4's first case, by the coordinator's
  reading), and then the positions run ran once, nothing displayed
  ([E114](../evidence/e114.md); the region and decision 12 wait for the owner,
  route step 1). Without the socket only L-D3 can run. The project does not
  control it. The goal is not redefined around it: while it is absent the
  camera half waits, and the record says so.
- **The build and the region.** Asked again later on 2026-12-06, the owner
  answered decision 9 "Fix first, one rebuild (Recommended)" and decision 12
  "Test full height first (Recommended)": the acceptance sitting runs wholly
  on one new build with the bridge's fix (its own reviewed change), and its region is named
  from one more positions run, through the picture's full height, in the
  preparation sitting before it (route step 5). That sitting ran on
  2026-12-07 ([E115](../evidence/e115.md)): the headset is on 779f0e7, and by
  the rule the region is the drafted one.

**The route.**

1. The sitting of 2026-12-06 was carded as the pause observation, then the two
   camera checks, each run only on the owner's word at the time in the Frame
   manager's session. By the Frame manager's reports, the pause observation
   ran that day and completed ([E112](../evidence/e112.md)), and the owner then
   opened and closed the Arcturus application and the provider's socket came
   back, with no crash and no SteamVR restart ([E111](../evidence/e111.md)). The
   owner's answer that the two camera checks may follow in the same sitting
   (decision 5) was given for a re-install by the owner, and this return came,
   by the owner's later answer, without one; by the Frame manager's report the
   owner confirmed in its session that day that the checks may follow in that
   sitting. Each check was still to run only on the owner's
   word at the time and on the conditions of decision 5 (the application closed,
   at least five minutes passed, the session up and passthrough normal as the
   owner saw it); a crash or a change in passthrough during a run of ours or its
   watch was to stop the camera track, the positions run below included, until
   the owner reopened it. The owner also approved, for that sitting and after
   both checks ("Yes, with the camera checks (Recommended)",
   [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), one guided
   positions run (`camera_guide --script positions`, nothing displayed) through
   the region the acceptance sitting's camera steps are drafted to use, on the
   owner's word at the time; if its window ended before the camera was opened,
   one second attempt in that sitting ("Yes, once (Recommended)"), after the
   Frame manager had told the coordinator what happened, again on the owner's
   word at the time. The positions run counts toward no acceptance row. The two
   camera checks each ran once that day ([E113](../evidence/e113.md); route step
   4), and then the positions run ran once, with nothing displayed
   ([E114](../evidence/e114.md)). By E114 the bottle was found in the centre,
   left, up and down intervals and in the right interval only in its first
   three frames; boxes lay at or within 0.01 of the region's upright left side
   in the left and right intervals, its upright top in the up interval, and
   its upright bottom in the down and out_of_view intervals; and in the down
   interval the box was shorter at the detector's input than in the other
   places' intervals. The coordinator therefore did not propose the drafted
   larger region as it stood; after an analysis in the cloud it proposed one
   more positions run, through the picture's full height, which the owner
   chose under decision 12 (route step 5). Nothing else was added to that
   sitting.
2. In parallel, in the cloud: the evidence record of that sitting (done:
   [E111](../evidence/e111.md) to [E114](../evidence/e114.md)); the review
   that row L12 asks for before each displayed step, for the steps of the
   acceptance sitting at the pinned build; the step card for that sitting (a
   reviewed draft exists and has not been sent). Row L13 is not prepared
   (decision 6). If that review finds a defect that needs a code change, coder
   time goes to it first; the fix means a new commit of main with every binary
   rebuilt and a new manifest, on the owner's word, before any counted run,
   and decision 9 is put again. A defect found in the cloud outside that
   review, in the bridge's bookkeeping of show and hide calls, is fixed by its own
   reviewed change before the acceptance sitting, by the owner's answer to decision 9
   (route step 5).
3. The pause observation decides (it ran on 2026-12-06,
   [E112](../evidence/e112.md); the coordinator's reading follows the cases):
   - every pause seen to clear: L27 closes (SV1) and the bridge does not
     change;
   - the boxes stayed, faded or flickered in any pause: a withdrawal that
     does not rely on the runtime's hide alone (row L27, its third step), as
     a reviewed native change, its design under decision 4. The headset then
     needs a pull and a rebuild, on the owner's word, and the change's own
     device check, as row L27 asks: if the owner agrees (decision 4), the
     first L-D3 on the changed bridge is both that check and G9's run;
     otherwise the check is its own approved run before L-D3, in the
     acceptance sitting or one before it;
   - the run ended itself at a pause (the runtime did not confirm the hide
     within 250 ms after the hide returned, and the run ended
     `overlay_visible_after_hide`, the reason E108 ended with on its older
     same-instant reading): the sitting's record, with what the wearer saw up
     to then, and a diagnosis in the cloud before any further displayed step
     is proposed; the next step is the owner's choice;
   - a crash or a change in passthrough during the run or its watch: the
     camera track and every displayed step stop until the owner reopens them,
     as after E109, whatever the pauses showed; whether the wearer's account
     still closes row L27 is put to the owner with the record; preparation
     that opens no camera and shows nothing goes on;
   - anything else (an incomplete run, an unclear or contradicting account):
     L27 stays open and the next step is put to the owner.

   By the coordinator's reading of E112: the run completed and did not end
   itself at a pause, with no crash and no passthrough change during the run or
   its watch, so the third and fourth cases do not apply; the runtime confirmed
   each of the eight hides about 10 ms after its call. There were no call-outs
   during the run; the wearer, asked by dialog about 6 min 50 s to 8 min 22 s
   after it, said that while the boxes were away they saw "Nothing", that the
   boxes vanished once before the first number appeared, that no number stood
   still, that the boxes went away at the end and that nothing went black,
   flickered or restarted, and picked "4 to 7 times" from the offered ranges
   for how often the boxes disappeared, where eight pauses were recorded. No
   answer reports a box staying, fading or flickering in any pause, though the
   count alone does not rule that out, so the second case (a changed
   withdrawal) is not taken and decision 4 is still not put. The count neither
   confirms nor rules out that every pause cleared, and the other answers bear
   on it; whether this account meets the first case or is the last case's
   unclear or contradicting account was put to the owner with E112. On
   2026-12-06 the owner answered "Every pause was clear", the option that
   read "You tell me now that every pause you saw was blank and you only lost
   count. The row closes on today's record." (the other options were
   "Unclear; sitting settles (Recommended)" and "Unclear; repeat the run";
   [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)).
   So the first case applies, on the owner's word: row L27 closes on E112 and
   SV1 is met for it, the bridge's withdrawal does not change for this, and
   decision 4 is not needed. That every pause the owner saw was blank is the
   owner's reading of E112, given afterwards, and not something the record shows (the runtime confirmed
   the hides; nothing on the Frame looks at the display); E112 is not
   changed. In the acceptance sitting L-D3 still asks the wearer at each stop
   (rows L-D3 and G9), and the first rule of step 6 stands.
4. The camera checks decide (they ran on 2026-12-06,
   [E113](../evidence/e113.md); by the coordinator's reading the first case
   applies, as said after the cases):
   - both end as the card expects: the camera steps of the acceptance sitting
     may go on its card (decision 3);
   - no provider: a read-only look at why, on the owner's word in the Frame
     manager's session, with nothing launched and nothing restarted, then the
     owner's choice of remedy (decision 5). Before 2026-12-01 the socket came
     back after a reboot ([E105](../evidence/e105.md)), when the headset was put
     on (E107) and when the owner opened the Arcturus application
     ([E100](../evidence/e100.md)); since then neither a reboot nor wearing the
     headset has brought it back. On 2026-12-06 it came back when the owner
     opened the Arcturus application, the camera service restarting from the
     application's own bundle ([E111](../evidence/e111.md); by E111 the return of
     2026-11-19 that E100 records was a start during a lease still held, not a
     recovery). Opening the Arcturus application is not a
     simple remedy. The probe guide asks that it is not running before a
     probe, which stays, and did not authorise running it in the same sitting
     until the owner set that aside for the sitting of the re-install on
     2026-12-06 (decision 5); it says the SDK admits one client, so with the
     application connected the helper ends `camera_busy`, and it gives closing
     it as the remedy. Under the build [E102](../evidence/e102.md) saw, the open
     application hosted the provider itself, which no camera run has covered,
     and closing it was followed on 2026-11-24 by a session crash whose cause
     is not known, and on 2026-11-18 by a SteamVR restart that, by the Frame
     manager's corrected reading of 2026-12-06 ([E111](../evidence/e111.md)),
     the application itself had asked for after a calibration, the
     compositor's crash line falling inside that stop. The owner chose the
     remedy on 2026-12-06 (decision 5): their own re-install in the vendor's
     application, after which the two camera checks may follow in the same
     sitting on the owner's conditions. Once a remedy brings the provider back,
     the two camera checks are run, each on the owner's word, before any camera
     step is proposed;
   - the provider present but a check not ending as the card expects, or the
     camera's format differing from E107's: no camera step is proposed; the
     reports are compared with E102 and E107 in the cloud; a repeat is a new
     camera run on the owner's word.

   By the coordinator's reading of E113, the first case applies: both checks
   ended as the card expected, the probe `ok` with the format signature equal
   to that of 2026-11-28 by the report, and the recognition check processing
   50 of 50 frames (E113 notes one confirmation of Developer camera access
   for both checks, where the recovery card asks for one before each). So the
   camera steps of the acceptance sitting may go on its card (decision 3).
   That approves no run: decision 3's conditions stand, each step on the
   owner's word at the time and under its own record. The card goes to the
   Frame manager only after the preparation sitting (route step 5): decision
   9's rebuild means that the two camera checks run again there, on the new
   build, and the region is filled in by the rule under decision 12.
5. The questions to the owner (below). They were put by dialog in the
   coordinator's session on 2026-12-06, decisions 3 and 5 among them, and
   answered that day; decision 4 was not put. Decision 9 was put again with
   the verdict of the check named under it, and decision 12 with the result
   of the positions run (step 1); both were answered later that day, with
   questions on the canary's monitor and on how the sitting is run
   ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). Nothing for row L13 is written
   (decision 6).

   **The preparation sitting**, before the acceptance sitting, with nothing
   displayed in the headset, by the owner's answers to decisions 9 and 12, with the
   check at the canary's monitor placed there by the coordinator's plan. Each run in it is on the owner's
   word at the time; the answers approve none by themselves, and none counts
   toward an acceptance row:
   - update and rebuild (decision 9): once the bridge's fix is merged (the
     camera helper's notice sentence "this helper writes no file except one
     empty lock file", with the graphics driver's shader cache set off, and
     the canary's neutral window words are merged with row L29), the headset
     takes one new commit of main with every
     binary rebuilt, a new manifest and the validation without camera; no
     camera is opened;
   - the two camera checks on that build (the probe's short run and the
     10-second recognition check), as after every new build (step 4);
   - one guided positions run (`camera_guide --script positions`, at most
     30 s) through the picture's full height, `0.00,0.33,1.00,0.97` turned 90,
     with the bottle of 2026-12-06; the sitting's camera steps then use that
     region if this run finds the bottle as well as the drafted region did in
     E114, otherwise the drafted region `0.07,0.33,0.93,0.97` (decision 12,
     with the rule stated there);
   - one camera check at the canary's monitor (`camera_guide --script canary
     --target-label horse`, at most 30 s, nothing displayed in the headset,
     counts, labels, scores, boxes, timings and format metadata kept as in
     every camera run, no pixels, by the owner's answer "Yes, as for other
     runs (Recommended)"), through the region the positions run gave,
     so that the distance or the screen is changed before the acceptance
     sitting if the horses are not found
     ([the canary by window](camera-hud-guide-2026-12-24.md#the-canary-by-window-l-d2-row-g8)).

   The sitting's card is the coordinator's, rehearsed and independently
   reviewed, and goes to the Frame manager only once the build it names is
   merged with its checks. The review under row L12 and the acceptance
   sitting's card look again at what that build changes.

   **Done on 2026-12-07** ([E115](../evidence/e115.md)), on the card and its
   three amendments, each run on the owner's clicked word, nothing displayed,
   counting toward no row: the update to 779f0e7 and its validation without
   camera as expected; the two camera checks on that build as expected (route
   step 4's first case on the new build, by the coordinator's reading); the
   positions run through the full height complete, with the bottle in 20 of
   20 centre, 12 of 20 up and 8 of 21 down frames, so by the rule under
   decision 12 the drafted region; and the check at the canary's monitor,
   through the drafted region at 0.50 m, with no horse in 71 frames before the
   mark and a horse in 44 of 62 from it, in a run ended at 26.57 s by a click on Stop (no key can produce it) from a source not yet known (by the
   owner's typed answer, not the trigger). The
   application's update to build 27221160 was pending at the sitting's end.
6. The acceptance sitting, on one card, once a review under row L12 finds the
   steps on it ready as documented at the pinned build (its fourth review, of
   2026-12-06 at 357b45b, found the code path ready for all five steps and
   each step "not ready as documented" on document findings alone; the guide
   and the template were corrected with #177, a reviewed draft of the
   sitting's card exists, and the review looks again at what changes), and
   once the card is rehearsed in the cloud and independently reviewed, with
   the preparation that opens no camera and shows nothing done before the
   owner sits down (the pull and rebuild of decision 9 are the preparation
   sitting's, step 5). The card goes to the Frame manager only once that
   sitting's rebuild and camera checks are in (decision 3); its region is the
   one the rule under decision 12 gives from that sitting's positions run: the
   drafted region `0.07,0.33,0.93,0.97` turned 90, with the canary's monitor
   at 0.50 m ([E115](../evidence/e115.md)). Since in E115 Stop was clicked by
   an unknown source, the card carries row L30's steps (a read-only reading
   of what can click the window, a line in every briefing, a question after
   each run, and a reading of a run ended by Stop), by the owner's answer of
   2026-12-08, with no rebuild. If the platform changed:
   the Frame manager's checks (`--describe`, the offline tests,
   `--query-gpu`), a new manifest where the old one no longer verifies and,
   after an Arcturus update, the two camera checks, each of those two on the
   owner's word. Then L-D3, L-D2, B4, L-D4 and L-D5 in that order, each under
   its own one-run record staged just before it, each on the owner's word in
   the Frame manager's session, each with its stop point. L-D2, B4, L-D4 and
   L-D5 follow only if that sitting's L-D3 showed the wearer the panel go
   blank at every stop (row L27 is closed already, by the owner's word on
   E112; this rule stands as the owner accepted it); otherwise the sitting
   ends after L-D3, its record is written and the
   next step is put to the owner. If a step fails, the steps that depend on it
   do not run in that sitting (B4 needs L-D2; L-D4 needs L-D3, L-D2 and B4;
   L-D5 needs L-D4 and B4). A crash, or a change in passthrough during a run
   or its watch, ends the sitting there whatever depends on what: the camera
   track and every displayed step stop until the owner reopens them;
   preparation that opens no camera and shows nothing goes on. A repeat is a
   new approval under a new record, and B4 is repeated as its condition (6)
   says. If the wearer says at L-D4 that the box is off the bottle, the
   alignment does not hold: B4 is repeated under a new approval, as the camera
   HUD guide says, before L-D4 is run again, and L-D5 waits. A failure that
   needs a code change means a new build, and under SV7 every counted run is
   then repeated on it. A break is possible after B4; on a day with L-D4 and
   L-D5 it is taken, and in it the wearer turns the chair or stands so as to
   see no screen during those two steps, the canary's monitor included (the
   owner's answer of 2026-12-06, "Face away from screens (Recommended)"). The short synthetic run
   ended by the wearer with the window's Stop (decision 10) comes last: after
   L-D5, or after L-D3 on a day without camera steps, so that it cannot hold
   up a counted run (the question's reason). That means after the last step
   that runs that day; after a sitting ended under the first rule (a No to the
   blank at L-D3) (the coordinator's reading of rules 1 and 6), by a crash or by
   a change in passthrough, it does not run that day. The last two, the crash
   and the change in passthrough, follow from the rules as accepted (the sitting
   ends; the passthrough rule stops every displayed step) and are not a new
   rule. Without the provider only L-D3 runs, followed by the run ended by Stop (rule 6), and the camera steps move to a
   later sitting, for which the owner is asked again (decision 3). On 2026-12-06
   the owner accepted the six rules of what follows what in this step, as the
   question put them ("Yes, those rules (Recommended)",
   [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)): the Frame manager
   follows them without asking the owner each time, and every run still starts
   only on the owner's word at the time. Also answered on 2026-12-06: only a
   choice the owner clicks in the Frame manager's dialog is the owner's word,
   and after a typed message the Frame manager asks again with the choices
   ("Clicks only"); and if the owner opens the Arcturus application between
   two steps, the Frame manager records what changed, the coordinator
   answers, and the next step waits at least five minutes after the
   application closed and until the owner says the view looks normal ("Go on
   after five minutes (Recommended)"). The rest of this step is the
   coordinator's procedure and was not put.

   **Two sittings (the owner's answers of 2026-12-11,
   [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)).** Told that
   the sitting is about 75 to 95 minutes worn after at least 20 minutes of
   set-up, the owner chose "Two shorter sittings (Recommended)", for the
   rule on L-D3 "Count it if nothing changed (Recommended)", for the camera
   steps on the later day "Yes, in sitting 2", and for the window's place at
   L-D2 "Compare on both days (Recommended)". So the acceptance
   sitting runs in two parts, on the same card with an amendment:
   - **Sitting 1:** L-D3, then the run ended by Stop (the sixth rule's "after
     L-D3 on a day without camera steps"). No camera is opened. The canary's
     monitor stands at its place with the chair at 0.50 m from it, set with
     the headset off; its page, the presenter and the dry run are not set up.
   - **Sitting 2, on a later day:** L-D2, B4, the break, L-D4 and L-D5 (as
     planned on 2026-12-11; since 2026-12-12 it starts with the two camera
     checks and L-D3 again, below).
     Decision 3 kept an asking-again for camera steps that move to a later
     sitting; asked on 2026-12-11 under the header "Camera day", the owner
     answered "Yes, in sitting 2": the four camera steps are reopened for the
     second sitting on the conditions of the reopening, each run on the
     owner's click, a change in passthrough or a crash stopping everything
     until the owner reopens it. The provider present, the two camera checks
     and the platform unchanged since them are read again before it, as
     before any sitting with camera steps.
   - **The window's place at L-D2 ("Compare on both days (Recommended)")**
     (as planned on 2026-12-11; with L-D3 run again in sitting 2 the
     comparison is not asked, below).
     L-D2's picture covers the middle of the view, and the window's text and
     its Stop must stay in sight beside it; the card checked that at L-D3,
     which is now on another day. So in sitting 1, after L-D3, the wearer
     answers where the window sits relative to the monitor's frame; at L-D2
     in sitting 2 the same question is put again, and L-D2 is released only
     if the two answers match.
   - **The first rule, as the owner changed it for this split:** sitting 2's
     camera steps rest on sitting 1's L-D3 if that run passed with the wearer
     seeing the panel go blank at every stop (rule 1's condition, unchanged)
     and nothing changed since. The
     option's words were "no update and no SteamVR restart since, and our
     software is the same"; the coordinator reads them as: the build of ours
     on the headset (779f0e7, its pinned digests), SteamOS, the SteamVR
     package, Mesa, the Arcturus application's installed build, the boot, and
     the SteamVR session (the vrserver and vrcompositor processes of sitting
     1's L-D3) all as they were at that run (the list is that of the first
     asking's option, which the owner did not choose; the boot is added by the
     coordinator). If any of them changed, or
     sitting 1's L-D3 did not pass, sitting 2 starts with L-D3 again, after
     the checks a platform change calls for (decision 3), under a
     new one-run record and on the owner's word, and the first rule then reads
     on that run; a change of our build or a manifest that does not verify
     stops the sitting. Within a sitting the rule is unchanged.
   - **The run ended by Stop runs once,** in sitting 1, and not again at the
     end of sitting 2. This is the coordinator's reading, not put to the
     owner as a question of its own: decision 10 added one such run, the
     sixth rule places it last "so that it cannot hold up a counted run", the
     option the owner chose described sitting 2 as "the four camera
     steps", and under "Stop in view" the owner did not choose the option that
     would have moved it to the start of sitting 2. If it does not run or does
     not complete in sitting 1, where it goes is put to the owner. A change
     in passthrough or a crash at it in sitting 1 stops sitting 2, as it stops
     every displayed step, until the owner reopens them.
   - What else holds is unchanged: every run under its own one-run record and
     on the owner's clicked word at the time; the dependencies between steps
     (L-D4 needs L-D3, L-D2 and B4, with L-D3 now the one the first rule
     names); a crash or a change in passthrough stops the camera track and
     every displayed step until the owner reopens them; and SV7, under which a
     platform update between the two sittings means repeating L-D3, a counted
     run, on the new platform. The answers approve no run and open no gate.

   **Sitting 1, done on 2026-12-12** ([E116](../evidence/e116.md)), on the card
   and its amendment 1, each run on the owner's clicked word, no camera.
   L-D3 ran to its bound with every line of the card's list holding: 405 of
   405 updates presented; at each of three stops the hide returned about
   11 ms after the deadline and settled by the runtime's reading; the
   wearer's four answers yes, the panel blank in each pause among them;
   passthrough and tracking normal by the wearer's answers; vrserver and
   vrcompositor the same processes. That reading is for the sitting's stop
   rule only: whether rows L-D3 and G9 are met is the owner's to accept
   (step 7). The run ended by Stop (decision 10) was ended by the wearer's
   click on Stop in the card's designed case, the boxes gone within about a
   second by the wearer's answer, with a clean retirement: it has been made
   once. The wearer answered "Yes" to the card's question on the window's
   place and "Over or touching it" to the amendment's on the monitor's
   frame. The input reading for row L30 found a gamepad and two keyboards
   paired over Bluetooth, none connected, and could not read which inputs
   bind to a click; the owner reported no unmeant input in either run.

   **After it: the tracking service killed twice, and the owner's reopening
   (2026-12-12).** About five and about seven minutes after the last run's
   window had closed (by the journal's lines), with no SightCircuit process
   running, the headset's tracking
   service was killed twice (signal 9 by vrserver's text log, each time
   just after a `SIGXCPU handler called` line in the journal), SteamVR
   restarting it each time after about 15 s,
   and by the owner's typed accounts the wearer saw the view go black, then
   the native black-and-white passthrough, then the Arcturus passthrough again
   (E116; row L31). By the
   card's rule for a crash or a restart at any point of a sitting that ended
   the sitting and, as the passthrough rule, stopped the camera track and
   every displayed step until the owner reopened them. Asked the same day,
   the owner answered "Reopen, camera checks first (Recommended)" and, for
   the second sitting's shape, "One sitting, long pauses (Recommended)"
   ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). So
   **sitting 2** is now, in one sitting in three blocks with the headset off
   between blocks for as long as the owner likes (which steps each block holds
   is the coordinator's to set on the card; the three items below are the
   order, not the blocks):
   - the two short camera checks (the probe's short run and the 10-second
     recognition check; camera on, nothing displayed), each on the owner's
     click;
   - L-D3 again, under a new one-run record and on the owner's approval of
     the repeat: the option the owner chose has "then the boxes test again",
     and by amendment 1's comparison (its second case: the tracking service's
     process differs; the coordinator's reading of what "changed" covers,
     wider than the list above, whose vrserver and vrcompositor did not
     change) sitting 1's L-D3 no longer counts for sitting 2; the first rule
     and the dependencies then read on that run;
   - L-D2, B4, the break, L-D4 and L-D5, as before.

   The window's place for L-D2 is then checked on the day by the card's
   question after L-D3, and the comparison of two days' answers is not
   asked (the coordinator's reading, by amendment 1's items 5 and 6; not put
   to the owner). The run ended by Stop is not run again (the coordinator's reading,
   as above). A single card for sitting 2 is prepared by the coordinator,
   rehearsed and independently reviewed, with what row L31 proposes for the
   sitting, and nothing of sitting 2 is called before it is issued. The
   reopening approves no run and opens no gate; a change in passthrough
   during a run or its watch, or a crash, stops everything again.

   **Sitting 2, begun on 2026-12-20 and ended under rule (b) before L-D2**
   ([E117](../evidence/e117.md)). The card for it was issued on 2026-12-13.
   Asked by the owner for a shorter sitting, the coordinator put the cuts to
   them by dialog on 2026-12-20 UTC ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)):
   the owner picked "One click per run", "Fewer dialogs, readings", "No break
   before last runs" and "Reuse an earlier set-up", and for the opening "Drop
   probe, keep boxes (Recommended)". A shorter card with those cuts was
   independently reviewed, issued, and confirmed by the owner's click in the
   Frame manager's session ("Yes, use the short card"); the wearer's two
   stops, the stop on a passthrough change or a crash, the charger and heat
   rules, one record per run and each run on the owner's clicked "Go" stayed.
   On the day the canary's monitor and seat were not available; asked by
   dialog, the owner answered "Sit at 0.50 m anyway" for a new, bigger monitor
   driven by "A separate computer". What ran, each on the owner's clicked
   word: the 10-second camera check twice (the bottle not held up in the
   first; in the second found in 45 of 50 frames, with the camera count, the
   controls digest and the calibration digest of 2026-12-07 both times), and
   L-D3 again under its own record, to its bound with 405 of 405 updates
   presented and the hide returned about 10 to 11 ms after each of three
   deadlines. 1 minute 19.6 seconds after that run's end, in the window's
   watch, the tracking service was killed a third time (row L31); the Frame
   manager's Ctrl-C came in the same second (the window had ended by
   17:42:03) and it restarted nothing; the wearer answered that the passthrough changed and tracking was not normal,
   and "No" on the window's place at the new seat. By the card the sitting
   ended there, the L-D3 run is not counted, and the camera track and every
   displayed step are stopped until the owner reopens them. They are not
   reopened. L-D2, B4, L-D4 and L-D5 have not run.

   **What follows (the owner's answer of 2026-12-20, "SteamOS and Arcturus
   app").** Asked what to update after the third kill, the owner chose both
   ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), which changes decision 8 for
   these two updates; by the Frame manager's report the owner clicked in its
   session the same evening to install the SteamOS update then offered
   (0.5.12) and reboot, and no record yet has the result. In order: (a) the
   SteamOS update, on the owner's click in the Frame manager's session; (b) on
   the coordinator's update card, on the pattern of the preparation sitting,
   nothing of it opening a camera: the state after that update, the Arcturus
   application opened by the owner only and its update, the state after it,
   the helper's description, the rebuild of our programs at 779f0e7 with a
   new manifest, the offline modules, the GPU query and the validation
   (decision 3's checks after a platform change); (c) the two camera checks
   of decision 3, which are camera runs and stopped with the camera track:
   they run only once the owner, asked by dialog in the coordinator's
   session, has reopened them, and then each on the owner's click; before
   them the update card places an optional ten quiet minutes (the headset
   worn, nothing of ours running, reported only); (d) with those results
   read, the question to the owner whether to reopen the displayed steps, and
   a card for a new sitting on the updated platform: L-D3 again, then L-D2,
   B4, L-D4 and L-D5, with the monitor and the seat asked again. Under SV7
   every counted run is then on the updated platform; none stands yet.
   Nothing in (b) to (d) is called before its card is issued, and no camera
   run, the two camera checks included, and no displayed step happens before
   the owner has reopened it.
7. The record of that sitting; the owner's acceptance of G8, G9 and G10; the
   rows' edit (their state in the acceptance table; no gate opens and
   `gates.py` is unchanged until row L13); the tag.
8. Stable version 1.1 is not prepared: the owner answered "Not now
   (Recommended)" to decision 6, and the coordinator asks again after the
   tag. If the owner then wants it: the lift merged, then, each on the
   owner's word at the time, a rebuild on the headset and at least one run on
   that build under the criteria decided with decision 6. The `stable-1` tag
   stays on the accepted build.

The preparation sitting ran ([E115](../evidence/e115.md)), the first of the
acceptance sitting's two parts ran ([E116](../evidence/e116.md)), and its second
part began and ended before L-D2 ([E117](../evidence/e117.md)). At best there
remain the updates the owner chose, with their checks and a rebuild, the two
camera checks once the owner has reopened them (route step 6), and one sitting on the updated platform with
L-D3, L-D2, B4, L-D4 and L-D5: the tracking service is not killed again, the
camera provider is back after the Arcturus update and every step passes. Each of these adds at least one
sitting: a further kill of the tracking service (row L31), the provider still absent, a failed step that needs a code change,
or a SteamOS, kernel or SteamVR update between counted runs (SV7). A
withdrawal change, or a code fix that the review under row L12 asks for, adds
coder and review time and a rebuild before the sitting, not a sitting. The
lift, if wanted, adds one.

This order puts L-D3 before L-D2. The order recorded with the owner's
decision of 2026-11-28 lists the canary first. No dependency forbids the
change. L-D3 needs no camera, so it can run while the provider is absent, and
row L27 had to be settled before any displayed step counted, the canary
included; it was, by the owner's word on E112 (route step 3). The owner accepted the change of order on 2026-12-06
("Yes, synthetic boxes first (Recommended)", decision 2).

**What is frozen and what waits until the tag.** The headset stays on one
build. Since the preparation sitting of 2026-12-07 ([E115](../evidence/e115.md)),
779f0e7 as built that day. Until then: 357b45b as built on 2026-12-03, which
the owner approved for the pause run only and which does not have #167 (the
first-use costs paid before anything is launched). By the owner's answer to
decision 9 the headset then takes, once, one new commit of main with every
binary rebuilt and a new manifest, which brings the bridge's fix, the
helper's notice sentence, the canary's neutral window words and every other
change merged since 357b45b; every counted run runs on it.
The tag goes on the commit the counted runs used, even if main has moved on.
The update rate, the display age, the retirement's settles, the watches and
every bound stay. The owner decided on 2026-12-06 to hold the Arcturus
application's updates, and SteamOS and SteamVR updates where Steam allows it,
until the tag (decision 8); the settings are the owner's to change, and no
record yet says they are set. A defect the review under row L12 finds holds
the steps it concerns until it is fixed. Since the owner accepted decision 1,
coder time goes first to that fix and to the changes of decision 9's rebuild
(the withdrawal change is not needed, route step 3); the lift is not prepared (decision 6);
and Lane R, the items row L12 left for later on 2026-12-02 (not its review
before each displayed step, which step 6 needs), items N1 to N3 and everything
on the mirror route wait.

**For the owner to decide.** The items were put as questions by dialog in the
coordinator's session on 2026-12-06 (decision 7 within decision 1's question;
the read-only look of decision 5(a) was not asked), except decision 4, which was
not put; the answer, as recorded in
[scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07), follows each item.
Decisions 9 and 12 waited for the results named under them and were answered
later on 2026-12-06.

1. This goal, including its reading of the instruction (stable first, speed
   measured, making it faster the first work after the tag), this definition
   of stable, and criterion SV7, which is stricter than the rows. Answered
   "Yes, with one-build rule (Recommended)": accepted, with SV7 (every
   counted run on one build of ours and one platform; an update of SteamOS or
   SteamVR between counted runs means repeating the earlier counted runs).
2. The order L-D3, L-D2, B4, L-D4, L-D5. Answered "Yes, synthetic boxes
   first (Recommended)": that is the order.
3. Reopening those five steps for the acceptance sitting; if the camera steps
   move to a later sitting, the owner is asked again for it. If SteamOS,
   SteamVR, Mesa or the Arcturus application changed before a sitting, the
   Frame manager's checks (`--describe`, the offline tests, `--query-gpu`)
   come first, and after an Arcturus update also the two camera checks, each
   of those two its own approval. Each run is still on the owner's word at
   the time; a change in passthrough during a run or its watch, or a crash,
   stops the camera track and every displayed step until the owner reopens
   them. Answered "Yes, on those conditions (Recommended)": the five steps
   and the run ended by Stop (decision 10) are reopened for one acceptance
   sitting, each under its own one-run record and on the owner's word at the
   time, the four camera steps only once the camera provider is back and the
   two camera checks are done; a change in passthrough during a run or its
   watch, or a crash, stops them again; if the camera steps move to a later
   sitting, the owner is asked again. On 2026-12-11 the owner split the
   sitting in two ("Two shorter sittings (Recommended)"), with L-D3 and the
   run ended by Stop in the first, and, asked again as this item requires
   (header "Camera day"), answered "Yes, in sitting 2": the four camera steps
   are reopened for the second sitting on the same conditions (route
   step 6, "Two sittings"). After the first sitting on 2026-12-12 the
   headset's tracking service was killed twice ([E116](../evidence/e116.md)),
   which by the sitting's card stopped the camera track and every displayed
   step; asked that day (header "Reopen"), the owner answered "Reopen,
   camera checks first (Recommended)": they are reopened for the second
   sitting, which starts with the two short camera checks, each on the
   owner's click, and L-D3 again (route step 6). The acceptance sitting's card went
   to the Frame manager on 2026-12-08, once decision 9 was settled and the
   preparation sitting's camera checks were in; the second sitting's card
   carries its two camera checks itself and is issued before anything of
   that sitting is called (route step 6). The second sitting ended on
   2026-12-20 when the tracking service was killed a third time
   ([E117](../evidence/e117.md)), which stopped the camera track and every
   displayed step again; the owner has not reopened them, and the checks this
   item names for a platform change come first after the updates the owner
   chose that day (route step 6). No gate
   opens. The checks after a platform change named in this item were not part of
   the question the owner answered; they stand as a rule of this work order
   (route step 6).
4. If the pause observation shows the boxes staying, fading or flickering in
   any pause: the withdrawal's design,
   where G9's 250 ms is then measured from (a restatement of the row, with a
   reviewed edit), and whether the first L-D3 on the changed bridge serves as
   both that change's device check and G9's run. Not put, and not needed: by
   the owner's answer on E112 that case did not occur (route step 3).
5. (a) Whether the Frame manager takes the read-only look of route step 4
   (nothing launched or restarted; it is not part of the sitting of 2026-12-06
   as carded), and then the remedy for the camera provider, if it is still
   absent. (b) If the remedy is opening the Arcturus application: whether it is
   opened in a sitting of its own and closed before the camera sitting; closed
   again before a camera run in the same sitting, which keeps the probe guide's
   "not running" but not its "not in the same sitting"; or left open for the
   sitting, which sets both aside (step 4 has what is known of each). Answered
   "I re-install it (Recommended)": the remedy is the owner's own re-install of
   the camera service in the vendor's application, in which nothing of ours
   runs. And "Yes, even after a crash (Recommended)": the two camera checks may
   follow in the same sitting once the application is closed, at least five
   minutes have passed, the session is up and the owner sees passthrough as
   normal, also after a crash that the application's closing brings; the probe
   guide's "not running" stays. That answer was given for a re-install by the
   owner; the provider came back on 2026-12-06 when the owner opened and
   closed the application, by their later answer without one
   ([E111](../evidence/e111.md)), and the owner confirmed in the Frame manager's
   session that day that the two checks may follow in that sitting, each still
   only on the owner's word at the time ([E113](../evidence/e113.md)). Whether the
   Frame manager takes the read-only look was not put as a question; by its
   report the Frame manager had already taken such a look that morning (read
   only and nothing run; what it read is listed in [E111](../evidence/e111.md)).
6. Whether the lift (row L13) follows the tag. Stable version 1 is the build
   on which G8 to G10 were accepted, and that build cannot be the lifted one,
   so a lifted build is a later version (1.1), with its own rebuild and, as
   proposed here, at least one run on it under criteria decided with this
   question. As the gate model stands (`gates.py`: the one-run record is the
   tier used while the gates are closed), the lift would let `camera_hud`
   open the left camera and the box panel without a one-run record for each
   run; row L13 does not say so, and its edit would have to. Runs stay
   attended, bounded and started by a typed start or the window's Start (row
   L13 names only the typed start; its edit would have to add the window). It
   would end, for that one route, the rule of one record per displayed step
   (decision 15 of 2026-11-16), which today binds a run's step, bounds,
   layout, region, rotation, alignment, presence watch, build and sitting to
   one approval and is spent by that run. It would also end the aim of the
   decision of 2026-11-29, that `camera_hud` under a one-run record is the
   only way to show anything, and the consent rule's "under a one-run record"
   as the coordinator states it. Whether each later run still needs the
   owner's word is part of this question. Without the lift, every run of
   stable version 1 still needs a record staged by the Frame manager.
   Answered "Not now (Recommended)": row L13 is not prepared; the
   coordinator asks again after the tag.
7. Whether the speed figures are only reported beside E109's, or
   some become pass lines beyond the rows' own; if so, the numbers are
   proposed as a separate question and written into the row by a reviewed
   edit before any run they apply to. Answered with decision 1: only
   reported; no new speed pass line.
8. Whether updates are held until the tag, where Steam allows it: (a) SteamOS
   and SteamVR, on which SV7 depends; (b) the Arcturus application, for which
   it reverses the owner's choice of 2026-11-07 to leave its automatic
   updates on ([E85](../evidence/e085.md)). Answered "Yes, hold them
   (Recommended)" to (a) and "Yes, hold until the tag (Recommended)" to (b):
   the owner decided on 2026-12-06 to hold the Arcturus application's
   updates, and SteamOS and SteamVR updates where Steam allows it, until the
   tag. The settings are the owner's to change, and no record yet says they
   are set. On 2026-12-20, after the tracking service had been killed a third
   time, the owner answered "SteamOS and Arcturus app" to the question what to
   update ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07);
   [E117](../evidence/e117.md)): both are updated once now, before the tag, which
   changes this decision for those two updates. The question did not name
   this decision or the hold; that the answer changes it is the coordinator's
   reading of what the answer does. Whether updates are held again
   afterwards was not asked.
9. Whether the counted runs and the tag stay on 357b45b, which the owner
   approved for the pause run only and on which the checks were green on both
   architectures on 2026-12-03, or move to a newer main by one pull and
   rebuild, with its checks, before the sitting. Since 357b45b main has two
   code changes. #167: the first-use costs are paid before anything is
   launched (by its own account a few milliseconds on a warm device route, and
   not measured on a Frame); it adds a `prime_ms` report field and an end
   reason, `camera_path_prime_failed`, and raises the recognition report's
   schema to 5 and the validation's to 9. And row L29's wording change: the
   camera helper's notices and usage line, and the canary's window words.
   Nothing native changes in #167; L29 changes the helper's notices and, by
   the owner's answer of 2026-12-07 "Turn the cache off (Recommended)", sets
   the graphics driver's shader cache off, so the helper compiles its shader
   in every run's GPU path (in the cloud on the test driver about 65 to 80 ms
   more for the first converted frame and 20 to 30 ms for the GPU query; not
   #167's prime, and not measured on a Frame). A new commit means the helper
   rebuilt and a new manifest; that rebuild carries the helper's corrected
   notices (the wording the owner chose on 2026-12-06). The rest is
   documents and CI. Answered first "Decide after that check (Recommended)".
   The check: on 2026-12-06 a design study on the fake runtime in the
   cloud found that the bridge's bookkeeping of show and hide calls goes wrong
   when a show is called before an earlier hide has taken effect and the
   runtime never answers that overtaken hide. The fake runtime does not answer
   it; whether the headset's runtime does is not known. A run can then end
   `cleanup_failure` (`retirement_hide_unconfirmed`) or stop early with
   `overlay_visible_after_hide`, on the fake runtime with the panel in fact
   hidden. The bookkeeping is the same in 357b45b and on main, so the finding
   bears on both builds. It has not been seen on the headset. The
   investigation's verdict, in the cloud on the fake runtime: the defect is in
   the bridge and not the fake's alone; whether the headset's runtime answers
   an overtaken hide is not known; at the hide lag seen on 2026-12-03 only
   rare timings reach it, and the first three steps of the sitting are not
   exposed. Put again with that verdict, decision 9 was answered "Fix first,
   one rebuild (Recommended)", the option that read "I finish the fix's review
   in the cloud. Then one short sitting with nothing displayed: update and
   rebuild on the headset, the two camera checks again. The acceptance sitting
   runs wholly on that build." The other option was "Stay on today's build".
   So the fix finishes its review and is merged, and the rebuild also carries the helper's notice
   sentence "this helper writes no file except one empty lock file" (the
   owner's answer "Names the lock file (Recommended)") and the canary's
   neutral window words (the owner's answer "Yes, neutral words
   (Recommended)"), both merged with row L29, which also sets the graphics
   driver's shader cache off (the owner's answer of 2026-12-07). Then comes a preparation
   sitting with nothing displayed: the update and rebuild, the two camera
   checks, a positions run through the picture's full height (decision 12)
   and a camera check at the canary's monitor, each run on the owner's word at
   the time (route step 5). The acceptance sitting runs wholly on that build,
   and the tag goes on its commit.
10. Whether the acceptance sitting also has one short synthetic run, no
    camera, that the wearer ends with the window's Stop, to show on the
    headset that the wearer's own stop leaves SteamVR running. No row asks
    for it; it would be its own approval under its own record. Answered "Yes,
    add it (Recommended)": one short synthetic run, no camera, ended by the
    wearer with the window's Stop, under its own one-run record and its own
    approval on the day; it counts toward no acceptance row and comes last in
    the sitting (route step 6). It ran once, on 2026-12-12 in the first of
    the two sittings ([E116](../evidence/e116.md)): ended by the wearer's click
    on Stop in the card's designed case, with a clean retirement and
    SteamVR's server and compositor the same processes afterwards. It is not
    run again in the second sitting (the coordinator's reading, route
    step 6).
11. Which record shows, in rows L-D4 and G10, that the box went when the
    bottle left view. Both rows named `frame_expired` for it until this
    change, and that line does not show it. Asked: (a) whether each row names,
    in place of `frame_expired`, the label's shown intervals against the
    out-of-view cues, beside the wearer; (b) when an interval ends later than
    the row's bound after its cue, whether the wearer's answer decides the
    clause or the clause is not met. Had the answer to (a) been no, the rows
    would have kept `frame_expired`, and in a working run no record would have
    shown the clause: the line comes only after a take-down to a view with
    nothing recognised, and its absence does not show that the box stayed.
    Answered "The list; late left to me (Recommended)": yes to (a), and under
    (b) the wearer's answer decides; rows L-D4 and G10 are edited so (below).

    Why the line does not show it. The bridge writes `frame_expired` when
    the deadline of the last tile it presented (at most a second after that
    tile's camera frame) passes before a newer frame has taken its place,
    whether or not that tile is still shown. At a turn-away, or with the
    bottle out of view, the camera keeps sending frames and the next result
    without the bottle removes its box. A result with other objects in it
    replaces the tile, and normally no `frame_expired` line follows. A
    result with nothing in it takes the tile down at once, and the line
    follows at that tile's deadline, for a tile that is already hidden,
    unless a result with an object in it comes first.
    [E109](../evidence/e109.md) recorded six such lines on the Frame, each 650
    to 670 ms after a take-down (as [E110](../evidence/e110.md) reads it). Row
    L12's fourth review recorded none on the fake runtime, whose synthetic
    scene always showed another object again within 0.62 s, so a new tile
    always came before the deadline (15 take-downs in the rehearsal's L-D4,
    51 in its L-D5 and 14 in the gap check's own L-D4).

    What the intervals show. The label's shown intervals against the
    out-of-view cues (in a run by window, the times the screen told the
    wearer to turn away or to take the bottle out of view) show when the
    bridge took the box down or replaced it. They are the times the bridge's
    calls returned, not what the headset showed (whether a hide alone takes
    the picture out of view is row L27). They count from the cue, not from
    the moment the bottle left view, so the wearer's reaction and movement
    are inside them. If the bottle left view at or after the cue, an
    interval of the bottle that ends within the row's bound of the cue, with
    none starting again before the return cue, shows that the bridge took
    the box down within that bound of the bottle leaving view. A later end
    does not show that the box was late. For L-D4 (about 2 s) the bound
    should leave room for the wearer's turn. For G10 (about 1 s) the time
    the wearer takes to move the bottle after the cue counts against that
    second, so a later end is likely in a working run, and the answer to (b)
    then decides the clause: under the answer that a late end fails it, G10
    could have failed in a run in which the box went in time.

    Decided for (a): yes. Row L-D4's "the box gone within about 2 s of each
    turn-away by the wearer and `frame_expired`" now reads "the box gone
    within about 2 s of each turn-away, by the wearer and the label's shown
    intervals against the turn-away cues (an interval that ends later than the
    bound after its cue leaves the clause to the wearer's answer)"; row G10's
    "by `frame_expired`, the presence watch and the wearer" now reads "by the
    label's shown intervals against the out-of-view cue (an interval that ends
    later than the bound after its cue leaves the clause to the wearer's
    answer), the presence watch and the wearer". Decided for (b): the wearer's
    answer decides, hence the parenthesis after "cues" (or "cue"). The other
    answer would have added "(an interval that ends later than the bound after
    its cue fails the clause)". `frame_expired` stays in the report, counted,
    for what it shows, a deadline that passed before a newer frame was
    presented. It is not a pass line in L-D4 (adding one would have been
    decision 7's case), and G10's "nothing displayed past its deadline" stays
    as it is. Under these answers the condition itself, the box gone within
    its bound of the bottle leaving view, stays as it is; the other answer to
    (b) would have timed the bound from the cue, which is stricter than the
    condition, and so would have restated it. The rows' wording is edited so
    in this page, by a reviewed edit, before the runs it applies to.
    (This item first said that a turn-away leaves no `frame_expired` line;
    the independent review of the guide's corrections, #177, found that
    false on 2026-12-06, before the question was put.)
12. Which region and alignment from B4's step rows L-D4 and L-D5 name. Row
    L-D4 says "through the region and with the alignment that B4's step
    measured". B4's solver gives two solutions. One is the alignment for a
    region it is given (`given`: that region and the alignment for it). The
    other is the panel's footprint in the camera's picture, clipped to the
    frame, with its own alignment, which is neutral or close to it when the
    footprint lies inside the frame (`clipped`). Read literally, "the region
    ... that B4's step measured" is the footprint: B4 measures where the
    panel lies, and the recommendation the owner accepted on 2026-11-28
    ("Yes go with B", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07))
    gave as one reason that "the same step shows where the looked-at region
    belongs and how large it must be". The documented procedure (the camera
    HUD guide, "Which solution stages L-D4") stages L-D4 from `given`
    instead: it uses one region that the coordinator is to name for the
    sitting's camera steps (the canary, B4, L-D4 and L-D5) on the sitting's
    step card, and reads `clipped` only to see where the panel lies. The
    options: (a) keep the procedure and edit the row to "through the region
    B4's solve was given and with the alignment that solve gave for it (its
    `given` solution)", so that B4 measures the alignment for a chosen
    region and does not choose the region; (b) keep the row and stage L-D4
    and L-D5 from `clipped` (its region and alignment), which changes the
    procedure and the guide, needs its own rehearsal and review, and leaves
    the canary, which runs before B4, looking through another region than
    the displayed runs, so that row L-D2's "through the region and rotation
    the displayed runs use" is not met in that sitting unless that row is
    also edited or the canary is repeated after B4. What speaks for (a): it is
    the procedure the reviews and the rehearsals ran. What speaks for (b): the
    detector then looks at exactly what the panel covers. That makes the bottle
    larger for it wherever the footprint is smaller than the named region, and
    under (a) any part of the panel outside the named region can show no box.
    How large the footprint is will be known only once B4 runs on the headset.
    If neither is chosen, the row and the procedure stay apart, and L-D4's
    record cannot be shown to meet the row as written. Row L-D5's "in the region
    of view, with the alignment the wearer set in B4's step" was written with
    the row's restatement for the box panel (#118, accepted on 2026-11-26),
    before B4 was restated on 2026-11-28 (the alignment found by matching, not
    set by the wearer). Under (a) it would read "in the region B4's solve was
    given, with the alignment that solve gave for it (its `given` solution)";
    under (b) "in the panel's footprint from B4's solve, with the alignment that
    solve gave for it (its `clipped` solution)". An edit of the rows' wording,
    reviewed, before the runs it applies to. Answered first "Decide after
    larger-part run (Recommended)": open until the positions run through the
    larger region (route step 1) had been read, the coordinator to ask again
    with its result, before the acceptance sitting. That run took place once on
    2026-12-06, with nothing displayed, and counts toward no acceptance row
    ([E114](../evidence/e114.md)): the bottle was found in the centre, left, up
    and down intervals and in the right interval only in its first three
    frames, and boxes lay at or within 0.01 of the region's upright left side
    in the left and right intervals, its upright top in the up interval, and
    its upright bottom in the down and out_of_view intervals. The coordinator
    therefore did not propose the drafted larger region as it stood. Put again
    with that result and an analysis in the cloud, decision 12 was answered
    "Test full height first (Recommended)", the option that read "One more
    30-second camera run through full height, nothing shown, in the short
    sitting before the acceptance sitting. Full height if the bottle is found
    there as well as today; otherwise the drafted part." The other options
    were "Full height now", "Keep the drafted part" and "Panel's own area".
    By the coordinator's draft of the
    question that is option (a): the written procedure, one region named on the card
    for the canary, B4, L-D4 and L-D5, with the alignment of B4's `given`
    solution; rows L-D4 and L-D5 take (a)'s wording by a reviewed edit before
    the runs they apply to. The region is `0.00,0.33,1.00,0.97` turned 90 (the
    picture's full height) if the preparation sitting's positions run finds
    the bottle as well as the drafted region did in E114, otherwise
    `0.07,0.33,0.93,0.97` turned 90 (the drafted region). The answer does not
    say how "as well as today" is judged; the coordinator's rule, stated before
    the run: the run is complete (`status` `recognized`, exit code 0, ended by
    the helper with no step left unreached, passthrough unchanged by the
    wearer's answer, the wearer's first two answers "Yes, it stayed as it was"
    and "Yes, tracking stayed normal" (or the same answers as the Frame manager
    words them), and at least 19 frames placed in each of the centre, up
    and down intervals), and the bottle is in at least 15 of the centre
    interval's frames and at least 12 of each of the up and down intervals'
    (E114 through the drafted region: 18, 15 and 18 of 20); otherwise the
    drafted region. The Frame manager states the result by the rule with the
    numbers, and the coordinator confirms it before anything uses it. The
    card's amendment 1 made the rule stricter (16, 13 and 16). The run of
    2026-12-07 ([E115](../evidence/e115.md)) was complete with 20, 12 and 8,
    which is the drafted region under either rule; the Frame manager applied
    it, as amendment 3 asked, and the coordinator confirmed it afterwards.
    Rows L-D4 and L-D5 took option (a)'s wording by a reviewed edit on
    2026-12-08, before the runs they apply to.

**What is not done on the way.** The pause observation is not counted as G9:
it was approved as an observation, and it schedules 150 updates where G9 asks
for at least 375. L-D4 is not run before B4. No row is accepted in advance,
the passthrough rule is not narrowed, no test is skipped or loosened, and no
record or watch is dropped unless the owner so decides (on records after the
tag the owner answered "Not now (Recommended)" to decision 6). No route is
planned around waiting for a vendor's update: the remedies the owner chooses
come first. If none brings the provider back, the camera half waits for it,
and the record says so. The goal is not redefined to pass around it.

### The mirror route (history)

The mirror route's work order, kept as it stood when the camera display
work order superseded it; nothing in it is the next work.

Lifecycle acceptance (G2) is closed on the owner-rehearsed recovery procedure.
The remaining sequence is marker observation → mapping qualification →
feedback/expiry validation → the combined live HUD run.
Image auditing and representative detector evaluation can advance alongside it.
Dedicated camera capture, world-locked labels, depth and splats remain deferred.

| Work | Implemented or recorded | Remaining acceptance |
| --- | --- | --- |
| Preprocessing audit (WP1) | Original E61 still found, digest verified and miss reproduced file-only on Frame; [E80](../evidence/e080.md) | Explain the miss or attribute it to the image/model with evidence. The audit variants produce identical model inputs on this still, so the re-run does not distinguish a cause |
| Detector evaluation (WP2) | Five unboxed Frame stills captured and evaluated; both detectors found the chair and missed the bottle; [E81](../evidence/e081.md) | Inspected boxes and more representative stills before choosing a detector default. The owner chose chair for the POC; five presence-only stills do not close WP2 |
| Lifecycle acceptance (WP10 / G2) | G2 closed on November 3 after log analysis and an owner-rehearsed recovery procedure; [E75](../evidence/e075.md), [E79](../evidence/e079.md) | None for G2. The green-input cause remains unknown; any green input still aborts a run |
| HUD mapping (WP9 / G3–G4) | The November 3 observer attempt stopped at the contour budget before any marker appeared, with clean cleanup; [E83](../evidence/e083.md). Scene statistics are implemented offline, and the file-only analysis of the chair still on Frame predicts that the O3 precondition passes ([E88](../evidence/e088.md)). The November 7 attempt showed the marker tile in the mirror for the first time and matched its whole pattern; the corner tags did not decode at the tile's mirror size, about 0.86 of native, so the frame was rejected and the attempt counts; [E89](../evidence/e089.md) | Reviewed scene-precondition change and a new run approval, then accepted observation, eye/composition and all-copy evidence, bounded motion/filter uncertainty, and reviewed mapping |
| Feedback and expiry (WP11 / G5) | Native masking, neutral fill, exclusion counters and report design tested offline; [E74](../evidence/e074.md), [E78](../evidence/e078.md) | Separately reviewed diagnostic, qualified mapping, physical feedback exclusion and expiry evidence |
| Combined live HUD (WP12 / G6) | Shared bounded synthetic pipeline and latency reporting; production gates closed | G2–G5 and the 60-second headset acceptance run |

Documentation work (WP7) previously delivered per-entry evidence and generated
summaries. Its continuing maintenance is described in the
[documentation plan](../documentation-plan.md); it does not produce device evidence.

### Critical path

1. Review the observer scene-precondition change offline, then obtain a new
   approval for a bounded marker observation. The previous attempts are consumed.
2. Qualify the complete mapping after an accepted observation.
3. Validate feedback exclusion and physical expiry with that mapping.
4. Run the combined live HUD acceptance procedure using the chosen chair.

The [HUD checkpoint](../guides/hud-checkpoint.md) owns the operator procedure.
The [qualification design](../hud-qualification.md) states what an observation
cannot prove and what qualification still requires. Existing commands and
historical one-run approvals are not new device authorization.

### Camera display work order (adopted 2026-11-16)

**Status: adopted by the owner on 2026-11-16** (requested 2026-11-15, after the
proof of concept, [E99](../evidence/e099.md)). The owner's answers are recorded in
[scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07) and
[below](#camera-display-decisions-answered-2026-11-16). This section supersedes
lane F's remaining device work and the mirror-input parts of the lanes below,
as lane R records; nothing here authorises a device step, and every gate stays
closed until its row is accepted and a reviewed edit lands.

**Why the plan changes.** E99 proved the input half on the Frame: SDK camera
frames reached the detector through the helper's GPU import, with inference
p95 39.3 ms and processing p95 51.6 ms against the 200 ms budget, and
passthrough unchanged. The output half (tile rendering, `fixed-edge-hud-v1`,
the overlay sink, the bridge's visibility opcode, the one-second display age)
exists but is checked mostly in the cloud. The mask, mapping and marker work
(G3, G4, WP9, lane A) and the time-multiplexed fallback (F3 to F8) exist
because the mirror contains our own panel ([E18](../evidence/e018.md)). SDK
frames image the room before compositing, so on the camera route that
machinery has no job. That is the 2026-11-09 review's statement, not device
evidence, so it becomes a measured row (G8) rather than an assumption.

**What is missing.** The joint between the halves (a frame source around the
helper, a mask-free row selector, real-output expiry and a runner); device
proof of five things never run (the helper and the bridge together, expiry
in real output, which the bridge reports only under `--validate-stdin`, an
overlay update soak at HUD size, the stop on headset removal, and the absence
of feedback); and a governance path, since showing camera-derived labels is
gated live input and HUD output. The E48-pattern classification covers only
bounded recognition without display.

**The object is a bottle.** No chair is available at the device, so the owner
chose the bottle (2026-11-16). E99 did not detect it: it was small or far and
the scene was not controlled. Bottle coverage, held close, is first measured
in L-D1; if it misses its threshold, L14's remedies apply before any displayed
step.

#### Lane L, live label display from the SDK camera

Cloud items run in parallel with the two out-of-gate device steps L-D1 and
L-D2. G-numbers G1 to G6 keep their meaning as mirror rows; G7 to G10 are new.

Progress (2026-11-16): L1, L2, L3's rows, L4, L5, L6, L7, L8, L11 and L15 are
merged, with R0 and R1. L10 (#91) and L9 (#92) followed, so every build item of the lane is
merged. Open before any displayed device step: L12, the rehearsal and the
independent review of the whole path. The
presence stop's timing for L-D1: the helper ends a run after a 2.0 s gap in
frames plus the acquire timeout, so the 3.0 s criterion is read from an
operator key mark made once the headset is off, with the cue as the prompt;
the report carries both.

Progress (2026-11-20): L-D1's run 1 ran through the guided window
([E100](../evidence/e100.md)). The window is the way to run tests from here on
(the owner's words in that record). G7 is not met: the bottle was never
detected, so L14 is no longer held, and the camera service kept delivering
frames after SteamVR's standby, so the helper's frame-gap stop cannot meet
the 10 s limit. The owner decided both the same day (2026-11-20, scope row
of that date): the detector looks at the centre of the view (L14) and the
stop listens to SteamVR's signal (L16). Both are merged for runs without
display (#99, #100), each independently reviewed; nothing in them has run on
the Frame. The owner approved two device steps the same day, L-D1a (the
watcher alone, no camera) and L-D1b (one scan run), and accepted G7's
restated timing. L-D1's removal and positions runs follow the scan's result,
each a new approval; the displayed path waits for L17.

Progress (2026-11-24): the owner made boxes over the scene this phase's
product ([the scope change](#box-display-scope-change-adopted-2026-11-24));
lane B's B1 and B2 (#106) and B3 (#107) are merged, so the box panel exists in the contract, the renderer, the mapping and the bridge, shown so far only to the test runtime. On the
Frame, after an OS update to 0.5.10, two SteamVR session crashes and a power
loss, the probes were clean ([E102](../evidence/e102.md)) and the scan found
the bottle ([E103](../evidence/e103.md)): the left camera's image is a quarter
turn from upright, and the centre half turned 90 degrees is the view for
L-D1's two runs. The device's offline tests are from now on run on the
charger, one module at a time on two cores. New from that evening: L18 and L19. The owner approved L-D1's positions and removal runs on 2026-11-24 for a later sitting. By 2026-11-25 the scope record binds what a displayed run may show (#111, B5 part 1), the stage and the command take the box layout and the region (#114, B5 part 2a), the presence watch is on the displayed path and required for every camera display record (#116, B5 part 2b, merged 2026-11-26), L18 is merged (#110), and three test-health defects are fixed (#108: a relay thread left by four tests, and two faults of a bridge test helper, one of them only under the Frame's Python 3.14) On 2026-11-26 lane B's cloud work reached its hold: B5 and L17 are complete (#116), the box panel's acceptance rows and device steps are restated with the owner's numbers (B6, #118), and the canary's driver takes the box layout (B6a, #119). What remains in the cloud waits on the Frame: L-D1's positions and removal runs come first, then the alignment step (B4) is designed with the owner and built, and L12's review of the whole display path precedes the first displayed step. Since 2026-11-26 coder sessions run on Opus, with the coordinator and the reviews on Fable (the owner: "Yes, coders on Opus (Recommended)"), after the weekly Fable limit was reached on 2026-11-25. The Frame manager's check of 2026-11-26 ([E104](../evidence/e104.md)) found a tracking-service crash from the morning of 2026-11-25 with no SightCircuit process running, the camera provider's socket gone since, and SteamOS 0.5.11 on offer; the owner's two decisions of that day are in L-D1's row. On 2026-11-28 the positions run ran on the updated checkout with the Start hold ([E105](../evidence/e105.md)): the turn is 90, the wearer's centre is 0.18 of the frame left of the picture's middle, and the removal run is approved with the region moved there; two offline tests that fail only on the Frame are fixed in the cloud (#123). The removal run followed the same afternoon ([E106](../evidence/e106.md)) and row G7 is met and accepted; L-D1 is done. Next on the camera route: L12's review of the whole display path, then the displayed steps L-D2 to L-D5, each a new approval, with the alignment step (B4) between the first boxes and the acceptance run; where the displayed panel's region belongs and how large it must be is open. After the runs the Frame pulled to 7d97cb1 and the two modules that had failed there pass (`tests.test_hud_qualification` 20, `tests.test_camera_guide` 123; the Frame manager's report), so #123 is confirmed on the Frame; SteamOS 0.5.11 was installed on the owner's word and applies at the next reboot, after which the no-camera checks come first and any camera probe is a new approval. The owner chose the alignment step's design the same day ("Yes go with B": matching drawn targets, B4's row), which puts the displayed steps in the order canary, synthetic boxes, alignment, first boxes, acceptance; L12's independent review of the whole display path is done once, on the commit that includes B4. L12's first review ran that evening on main with B4's build: the record-gated path held, and the path is not ready as documented; the owner answered its four questions and shortened the after-run watch, and items L20 to L22 follow from it. No camera run takes place on the Frame before L22 is merged and pulled. Late on 2026-11-28 the owner asked for a first look that night and chose a shortcut path ("Yes, first light tonight (Recommended)"), outside the acceptance order and counting toward none of rows G8 to G10: on main at abd0ef2 (L22 merged), after the no-camera checks and the two camera probes on SteamOS 0.5.11, a 30 s run of the synthetic boxes under an L-D3 record and then a 30 s camera display on the box panel under an L-D4 record with the presence watch armed, through a region estimated from E105 and E106 (`0.19,0.33,0.83,0.97`, turned 90) with the neutral alignment; operated from the terminal, the Frame manager typing each start on the owner's word, with no Stop button (the wearer takes the headset off, or the run ends on its bound); the canary and the alignment are not done first. Each step is still confirmed by the owner in the Frame manager's session. First light ran that evening on the Frame: the preparation and both camera checks were clean on SteamOS 0.5.11 ([E107](../evidence/e107.md)); the synthetic boxes showed upright and transparent for 14 s and ended at their pause on the bridge's same-instant hide check ([E108](../evidence/e108.md)); and, on the owner's renewed word after that error, the first camera boxes ran their 30 s with a box overlapping the bottle, offset upward, the same size, capture to display 179 ms at p95 ([E109](../evidence/e109.md)). Within about 100 ms of that run's normal end SteamVR's compositor crashed and the session restarted. **Under the passthrough rule the camera track and every displayed step are stopped since 2026-11-28 20:22 EST until the owner reopens them**; preparation that opens no camera and shows nothing is not stopped. The bridge's hide confirmation and retirement are item L23. The acceptance steps and item L20 follow after it.

| Item | Work | Kind | Depends on |
| --- | --- | --- | --- |
| L1 | Done (2026-11-16, this change). Record the owner's answers as dated scope rows, quoting the owner: the SDK camera (left, index 0) supersedes the mirror as the display's input; displayed labels are gated use; the diagnostic tier as decided; the passthrough definition; the presence interim; the consent answer for display; the calibration answer; the contract bound; F3's disposition. Superseded sentences are marked, not deleted (including the 2026-11-08 ordering clause that SDK probes follow F3 and C5/C6). No row opens a gate or authorises a device run | S, docs | the owner's answers |
| L2 | Done (2026-11-16). Truth fixes, independent of the decisions: the S2 row's "no probe has run" and the helper reference's "unverified on the device" paragraph now cite E95 to E99 (the foreign-queue acquire and DMA-BUF sync observed working, not verified in general); the recognition guide's "nothing here is a device result"; the lane S heading's "cloud-only"; a `gates.py` docstring naming bounded camera recognition as an out-of-gate use (docstring only) | S, docs | none |
| L3 | Rows done (2026-11-16): G7 to G10 are in the [acceptance table](#edge-hud-acceptance-gates) and the scope's acceptance is restated; the report template and the docs test pinning `gates.py`'s G-numbers follow L8 and L10. Reviewed acceptance-row edit (F6's role): mark G1 to G6 mirror route, G2 carrying over closed; add G7 to G10 with numeric criteria and the evidence type (headset report, distinct from cloud and CI); restate the scope's acceptance for camera input; a camera-HUD device-report template; rewrite the work-order intro, critical path and risks; a docs test pins every G-number `gates.py` names to the table | M, docs and decision | L1 |
| L4 | Done (#80, 2026-11-16): the two versions refuse each other on the first packet with an instruction to rebuild, so the Frame's helper is rebuilt before any camera run. Camera export contract v2: `max_seconds` 1 to 90 and `max_frames` 1 to 900 (fps 1 to 10 unchanged), protocol `camera-export/2` so an old helper is refused, a regenerated header, a revised wearer-facing notice that says labels are shown; `camera_recognize` keeps its 30 s and 300 frames | S to M, cloud | owner decision 4 |
| L5 | Done (#83, landed on `main` by #89, 2026-11-16), independently reviewed: the source acts on the presence end when the end packet is accepted, a stop clears the sinks without waiting for the helper's teardown, `drive` raises the source's failure, and a non-zero helper exit after a presence end reports a failed cleanup. `CameraHelperSource`: a pipeline frame source around the export reader; left camera only; `headset_removed` and `standby` end the run as `presence_ended`, never retried; acquire-time `observed_ns`; the exposure-minus-acquire offset reported as a timing, never as calibration; a test that no pixel array or intrinsics field reaches a report or log; `run_pipeline` still refuses the source | M, cloud | none (L4 beyond 600 frames) |
| L6 | Done (#84, 2026-11-16): `sightcircuit/hud/camera.py`, with the image-to-view orientation an explicit argument that a device step sets. Mask-free `camera_rows`: the sanitising, dedupe and row cap extracted from `HudMask.select` into a shared helper; direction per owner decision 3, a 3x3 cell from the box centre over the full frame (thresholds 0.4 and 0.6) or names only; no calibration; digest-pinned tile output | S, cloud | none (decision 3 picks the default) |
| L7 | Done (#81, 2026-11-16), independently reviewed against a fake OpenVR runtime: frames in this mode are observed frames (a new opcode with a frame identity and the observation time), so only a newer observation extends a tile; both deadlines are re-read after a late upload before any show; each expiry records when the hide was called and returned and whether the runtime still reports the tile visible. Stated limit: one thread, so a tile that is up stays up while a runtime call blocks (bounded by the 5 s step watchdog); the still panel for L-D2 takes a seed image id only. Not run against SteamVR. Bridge `--fixed-hud` real-output mode: geometry pinned to the HUD contract, no settings packets, the expiring-frame opcode accepted only here and under `--validate-stdin`, the deadline cleared within one poll with a `frame_expired` record, a retransmission never renewing a deadline; every other mode keeps refusing the opcode | M, native | none |
| L8 | Done (#88, 2026-11-16), independently reviewed on the validation bridge and a fake runtime: every newer result with rows is sent as an observed frame (the bridge renews nothing older, so the earlier "submit on change, refresh" rule is dropped); the end of a run latches the client so nothing follows the final hide; a dead bridge stops the run; the bridge acknowledges each frame it presents or refuses, the display ledger books only acknowledged frames, and `named_in_window` evaluates G10's rule from the report's intervals. Stated limits, to be measured on the device: the end-of-run hide cannot overtake a frame already in the pipe, and a stalled upload holds a tile past its deadline. `CameraHudStage`: frame, detector, rows, tile, then submit with `expires_ns = observed_ns + 1 s`; clear on end. Report p50, p95 and max of input age, inference, processing, output age and capture-to-display age with declared timebases; per-label display seconds and longest gap; the helper's ready and end records; no pixels or calibration values | M, cloud | L5, L6, L7 |
| L9 | Done (#92, 2026-11-16), independently reviewed: a device mode runs only under a scope record for the step it names, launches only the binaries the manifest pins, checks its cheap preconditions (the report path, the helper's lock directory) before the record is consulted and leaves its own report after any number of signals; a terminal's Ctrl-C is a cancelled run; the target label has its own interval budget; the export notice says a display command saves only the report you name (the contract digest moved, the protocol version did not); with the guide and the device report template (L3's remaining part). `camera_hud`, the fifteenth command, with `--validate` (fake producer, validation bridge, in CI), `--synthetic-rows` (G9's driver, camera never opened) and `--camera` (at most 90 s); a typed informed start that never creates a scope record; the supervision primitive and G2's green-input abort; never routed through `ReplayWorker`. The terminal confirmation moves from `camera_recognize` into a shared module. Guide `guides/camera-hud.md`; the command count in CLAUDE.md flagged for an owner-reviewed edit | M to L, cloud and docs | L4, L8 (L10 for device use) |
| L10 | Done (#91, 2026-11-16), independently reviewed and accepted by the owner ("Yes, accept the edit (Recommended)"): the record also binds the step and the run's actual bounds, is re-checked at the start, is revoked by a refused or failed run, and requires a manifest that carries the camera group (schema 3, which also pins the inference runtime); the writer is `scripts/stage_scope_record.py`, outside the operator commands. Reviewed `gates.py` edit 1, no gate opens: a new `LIVE_CAMERA_INPUT` lifted by G7, G8 and G10; `LIVE_HUD_OUTPUT` lifted by G8, G9 and G10; `LIVE_IMAGE_INPUT` (the mirror) and `HARDWARE_MAPPING` unchanged. A one-run scope record consulted only by `camera_hud`, written by the Frame manager when staging an approved step, bound to the revision, the manifest digests, a run id, an absolute deadline, the source and the geometry. This is a procedural control against mistakes, not a cryptographic one: anyone who can run the writer on the Frame can write a record, so the owner's approval in the Frame manager's session stays the authority. Tests refuse a missing, expired, mismatched or reused record, the mirror, both cameras, other geometry and other runners | M, cloud and decision | L3, L7, L8, decisions 1, 2 and 15 |
| L11 | Done (#85, 2026-11-16). Close the replay window's ungated live-source hook (input review finding 1): `ReplayWorker` accepts recorded sources only | S, cloud | none |
| L12 | First review done on 2026-11-28 by two independent reviewers on the candidate commit (main with B4's build, #126): no defect in the record-gated path (15 of 15 wrong records refused with nothing launched, 23 reports with nothing beyond counts, labels, boxes and timings, every stop and expiry taking the display down), and "not ready as documented": the displayed steps assume an operator at a keyboard (L20), the canary shows real output on one flag and has no written procedure (L21), a core file could hold camera pixels (L22), and B4's solver and procedure need a fix round. The review is repeated for what changes before the first displayed step. Second review on 2026-11-29, of the changes since (#128, #129, #130): the record gate held again (177 of 177 wrong records refused with nothing launched, 72 of 72 crossings of one step's record with another's mode refused) and the three earlier findings are closed as worded; still "not ready as documented" for every step: a terminal hang-up or Ctrl-Z that reaches the bridge leaves the panel up (L23), the alignment solver accepted what its guide said it refuses (#135), the written procedures for L-D4 and L-D5 on the panel and the report template are stale (with L20), and older command lines (`replay_window --overlay`, the calibration marker, the bridge's test panel) show something in the headset with no record, which waits for the owner's decision. Third review on 2026-12-02, by two independent reviewers on main 4daa084 (the displayed path after L20 to L26, and the written procedures), in the cloud on the fake runtime: the record gate held (371 of 371 wrong-record attempts refused with nothing launched and the record unspent), all 40 endings that leave a report showed the paced retirement in order and none left a process, there were no pixels in about 740 reports and no process that could hold frames could write a core file, and the teardown check's card ran as written (31 s, the notice identical to the card's). Verdict: the teardown check ready as documented, the later steps "not ready as documented". Two defects for steps run by window: Ctrl-Z on the terminal of a window suspended the window with the panel up to its bound, and in the paired windows a helper of another contract was refused only after the record was spent and the picture had been up for about a second. The written procedures were stale: the first-boxes commands used the view from before alignment, the 60-second run on the box panel had no written command, no guide told the operator to confirm the helper after a rebuild, and the report template was the strip's. Follow-through: #149 (the procedures, the template and the owner's answers of 2026-12-02), #150 (the code, independently reviewed four times, merged on 2026-12-02) and #151 (three low items from its last check, merged on 2026-12-02). Left for later by the coordinator's decision, none of them gating a step: a window gives its signal handlers back before its process exits, so a further Ctrl-Z after the report is written can suspend the leaving process (`fg` lets it exit); the terminal `--camera` path still spends the record on a helper of another contract digest, with only `--describe` launched and nothing shown; and a Ctrl-Z or hang-up at the very start of a paired window is reported by the camera half as the window's stop with the signal beside it; the camera helper's watchdog end packet does not say which window it fired in (the bridge's watchdog line names its phase), which is a contract change for a later helper change with a rebuild, after the teardown check; and the install-script test's cause is not found: it is parked by the owner's decision of 2026-12-03 (asked "A test of the Frame's Claude install script failed once on ARM64 CI (a temporary folder left after a burst of signals). The coder's session is not permitted to run that test, so the cause is unknown. What should happen?", answered "Leave it parked (Recommended)": "It passed on every other run and touches no device step. It stays recorded as open in the work order and is looked at again if it recurs.") and is looked at again if it recurs. ARM64: #150 was merged on x86_64 results; main's ARM64 run for it passed on the third attempt after two failures on slow runners in timing-sensitive tests. #152 ties the stage tests that assumed a detector call was under way at a fixed time to that call's start, and raises the suite budget by measurement for the modules #150 and #151 grew; the install-script test's failure under a burst of signals is still open. The teardown check ran on 2026-12-03 ([E110](../evidence/e110.md)): SteamVR's compositor survived the paced end of a synthetic run; unproven still is an end like E109's, after repeated hides and shows and with the camera side ending (L23, L27). Fourth review on 2026-12-06, by three independent reviewers on 357b45b, the commit built on the headset, each finding checked again by a challenger (re-run where it could be, otherwise read) and a gap check after them, in the cloud on the fake runtime, for the five steps of the acceptance sitting by window (L-D3, L-D2, B4, L-D4, L-D5; [stable version 1](#stable-version-1)). The code path was found ready for all five: 371 of 371 wrong-record attempts across eleven modes refused with nothing launched and the ledger unchanged; a helper of another contract digest refused before the window in 4 of 4, the record unspent; 88 endings, of which 82 retired the panel in the paced order and 6 were kills of the bridge itself, which nothing can retire from inside, with no process left in any; no pixels in 572 reports and every gate claim in them false; no process that could hold frames able to write a core file; the third review's two defects closed. The five steps were rehearsed in that order, each under its own record, in about 11 minutes of window time (for the wearer, with the notices and the stagings, about 25 to 30 minutes, an estimate). Verdict: each of the five steps "not ready as documented", on document findings alone; none needs a code change or a new build. The findings: B4's pass condition 2 is mapped in the guide to a report key that a clean run never writes; the canary's documented camera region is not the one B4 and the camera display are documented to use, because B4 sets no region (the fix: the coordinator names one region for the sitting's camera steps, on the card; which of the two solutions of B4's solver the rows name is decision 12 of stable version 1, which the owner deferred on 2026-12-06 until the positions run through the larger region had been read and answered later that day with its option (a), the region named after one more positions run through the picture's full height); the report template lacks the canary's inference figures; no document says who asks the wearer about tracking (rows G9 and G10), green input (row G10) and the LED, when, or in what words; a wearer's No, and a passthrough change reported in the watch, leave the window's result page and exit code those of a clean run, so the card and the guide have to tell the Frame manager to read those answers before staging the next step, and what follows from them as route step 6 of stable version 1 has it (a reported passthrough change ends the sitting, a No to the blank at L-D3 ends it after L-D3, and any other failed step stops the steps that depend on it); rows L-D4 and G10 named `frame_expired` for the box going when the bottle leaves view, a line whose presence or count does not show when the box went: the next result without the bottle removes the box, and the line normally follows only when that result had nothing in it, at that tile's deadline and for a tile already hidden (six such lines in [E109](../evidence/e109.md); none in this review's runs, whose synthetic scene always showed another object again within 0.62 s); the label's intervals against the out-of-view cues show when the bridge took the box down or replaced it (the times its calls returned, not what the headset showed, counted from the cue, so the wearer's reaction is inside them), and the rows' wording, with what a late reading means, was put to the owner as decision 11 of stable version 1, and the owner ruled on it on 2026-12-06 (by that decision both rows now name those intervals beside the wearer); G10's "truthful helper, supervisor, worker, watcher and bridge reports" names no field; the sitting had no step card yet, which this item asks for (a reviewed draft of the card now exists on the coordinator's card branch and has not been sent); and smaller corrections of the guide (what `consumed: false` means under a record already spent, what a retry after a refusal needs, stale sentences). Follow-through: the guide and the template (corrected with #177), the sitting's step card (the coordinator, independently reviewed; not sent) and the owner's rulings (decision 11 ruled on 2026-12-06; decision 12 deferred, then answered that day); the review looks again at what changes. Left for a later build, none of them gating a step once the documents say what to read: the alignment solver does not compare the camera file it is given with the display report's record of its paired camera report; after a helper death with a clean bridge end the window still asks the wearer whether the panel went; a refused report carries `cleanup.ok` false with nothing launched; the result page and exit code do not show a wearer's No or a reported passthrough change; and staging does not check that a record's alignment comes from a solved B4, so the order of the steps is held by procedure and by each record's approval. Left for the next rebuild of the camera helper, by the owner's answer of 2026-12-06 ("Guide now, notice later (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)): the pinned helper's notices say "this helper writes no file" although it creates one empty lock file (the [probe guide](../guides/camera-probe.md) says so). The owner chose the wording on 2026-12-06, "Names the lock file (Recommended)" ("'this helper writes no file except one empty lock file'. Short and exact; the guide says where it lies and that it stays empty."); the source, the probe guide and the two sentences of the [camera helper reference](../reference/camera-helper.md) that said the helper writes no file carry it since row L29, which also sets the graphics driver's shader cache off by the owner's answer of 2026-12-07 so that the sentence is exact on the GPU path. It reaches the headset only with decision 9's rebuild, with no rebuild for this alone (a move to a newer build under decision 9 of stable version 1 rebuilds the helper and is that rebuild). The same rebuild carries the canary window's neutral words, by the owner's answer "Yes, neutral words (Recommended)", which replaces the later build the canary's copy row named; the source carries them since row L29. Not shown by any review in the cloud, which ran a fake runtime, a fake-backend helper and synthetic frames: whether SteamVR removes the panel of a bridge that was killed, the real helper against the camera, the real presence watcher against SteamVR's standby signal, whether SteamOS honours a zero core limit, SteamVR's processes surviving each end, any reading of the horse, the print or the bottle, any timing on the Frame, and everything row L27 asks. The item as written: pre-sitting rehearsal before each displayed device step (L-D3 included): the full pre-push list on the pinned commit plus ARM64 on demand, an independent review against this order and the consent rules, the Frame manager's manifest and step cards; afterwards evidence entries and a verdict per row stating what stays unproven | S, cloud and docs | L9, L10, L11 |
| L13 | Since 2026-11-24 the lift names the box panel's geometry, not `fixed-edge-hud-v1` (B6). Reviewed `gates.py` edit 2, the lift, only after G7 to G10 are accepted and the owner decides: the camera input and HUD output gates open for `camera_hud`, the left camera and `head-fixed-box-panel-v1` only (restated with B6 on 2026-11-26). The gate model has no notion of a gate open for a named runner today, so this edit specifies that mechanism and its tests. Mirror input and hardware mapping stay closed; bounded attended runs and the typed start stay | M, cloud and decision | L-D1 to L-D5 accepted |
| L14 | Done for runs without display (#99, 2026-11-20), independently reviewed, after [E100](../evidence/e100.md) (coverage 0 of 16 windows) and the owner's choice of the centre of view: a region of the frame cropped before the resize and optionally turned by quarter turns, boxes mapped back to one whole-frame space; `--region` and `--rotation` on `camera_recognize` and `camera_guide`; and the guided window's `scan` script, which sees each frame through a schedule of six windows at four rotations with both detectors and tallies where the target was found. A scan gives the image's axis and not which way up, and reports no coverage figure. `camera_hud` is not wired (L17). The helper-side crop stays held. The original text: held remedies if a device step shows processing p95 over 200 ms, a stalled consumer or coverage short of its threshold: downscale or crop inside the helper (frames are 18,213,888 bytes), or preprocessing changes | M, held | a failing device result |
| L15 | Done (#82, 2026-11-16), independently reviewed: `--cue`, `--key-marks` and `--mark-labels`, `--target-label` with a single camera, coverage bounded by scheduled cue times, one removal entry per `remove` mark; without the new options the terminal is never read after the confirmation. Make L-D1 measurable: `camera_recognize` records a wall-clock time beside each frame's monotonic time and accepts operator marks (removal, cue positions), counts only; the arrow side checked on both axes, with the camera image's orientation confirmed by a cue | S, cloud | none |
| L16 | Done for runs without display (#100, 2026-11-20), independently reviewed, on the owner's decision of that day after [E100](../evidence/e100.md) (N1's presence source brought forward for the stop only; resume stays in lane N): `sightcircuit-presence-watcher` joins a running SteamVR as a background application, reads presence events only (no overlay, no setting, no camera interface) and `--presence-watcher` on `camera_recognize` and `camera_guide` ends the run on SteamVR's standby event. A run that names the watcher does not read the camera unless the watch is armed, and stops if it is lost; a click made after the signal, or a helper that reached its bound, is never a presence stop. The faster signals (proximity, activity level) are recorded, not acted on, until seen on the Frame. Nothing has run against SteamVR. `camera_hud` is not wired (L17) | M, cloud | E100, decision of 2026-11-20 |
| L17 | Done in the cloud: the region on the displayed path for both layouts (#114, 2026-11-25, B5 part 2a) and the presence watch on it (#116, 2026-11-26, B5 part 2b). After L-D1b's result, and landing on the box panel's layout (B5) since 2026-11-24: the region of view and the presence watch on the displayed path. `CameraHudStage` takes a region and passes the mapped box space to `camera_rows`; `camera_hud --camera` runs the watch beside the bridge and the helper, and a watch-ended run hides the tile and reports the signal-to-hide time; the watcher's binary and sources join the manifest's `camera_hud` group; the scope record binds the region and rotation if the owner so decides; `--validate` gets a watcher stand-in | M, cloud and decision | L14, L16, L-D1b |
| L18 | Done (#110, 2026-11-25), independently reviewed: `camera_guide --hold-start PATH`, off by default; the release starts nothing and the wearer's click still does; the export notice stays fully visible. The item as written: the guided window's Start stays disabled until the operator releases it (a signal or a file the Frame manager writes once a run's companions are up), with the release recorded in the report; so a run cannot begin before its watcher and samplers. From [E103](../evidence/e103.md), where the owner clicked Start before the operator's word and the observing watcher never ran | S, cloud | E103 |
| L19 | Device-side, not a cloud item: the recorder is not in the repository (confirmed over every ref and the history, #110), so the Frame manager changes it on the device on the owner's word there. The Frame's baseline recorder reads the Camera Switch hash from a directory that Arcturus 26826366 no longer uses (it installs under `~/.local/share/ArcturusVisionCamera/<hash>/`), so the baseline logs `unknown`; teach the recorder both locations. From [E102](../evidence/e102.md) | S, cloud | E102 |
| L20 | Part 1 done in the cloud (#133, reviewed four times and merged on 2026-11-30: `camera_hud --window` for the synthetic boxes and the camera display on the box panel; nothing run on a Frame); part 2 done in the cloud (#142, independently reviewed in four rounds and merged on 2026-12-01; nothing run on a Frame): the canary and the alignment targets by window, the display half first under its own record and the camera half (`camera_guide`'s worker, no display, presence watch armed) started from the display's first presented update, one Stop ending both with the display first, two report files, and after the run the canary's counts or the solver's staging line. The paired last notice page, a variant derived from the approved notice, was approved by the owner on 2026-12-01 ("Yes, approve them (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). In work since 2026-11-28 (first part: the window for the synthetic boxes and the camera display; second part: the canary and the alignment targets, each with its camera run under one Start). From L12's review and the owner's answer of 2026-11-28 ("Build the headset window (Recommended)"): the guided window for the displayed steps, so that the wearer runs each alone as the camera runs were run. Start after the notices in place of the typed yes, a Stop button in place of Ctrl-C, cues as text in place of the bell, the wearer's answers as buttons (L-D3's three checks; on, touching, off at L-D5's five positions) recorded in the report, the Start hold, and the passthrough pages with the after-run watch as a parameter. It drives the synthetic boxes, the alignment targets together with their camera run, and the camera display. Every display notice gains the owner's sentence on the ledger ("The approval record is marked as used (run id, step and time; no camera data)."), which reads "(run id, step, time and process id; no camera data)" since 2026-11-30. Starts when B4's fix round is merged | M, cloud | B4, L12 |
| L21 | Built for the display side (#130, reviewed and merged on 2026-11-28: `camera_hud --synthetic-picture` under an L-D2 record with its notice and its report's times; the still panel's real output is retired; the written procedure asks for 130 s); the camera-side script (`camera_guide --script canary`: the panel alone about 14 s, then the print about 10 s) runs in the headset window beside the picture since L20's second part (#142, merged on 2026-12-01). From L12's review and the owner's answer of 2026-11-28 ("Yes, record and notice (Recommended)"): the canary (L-D2) runs under a one-run scope record of its own step with a notice, in place of decision 6's "named one-run use outside the gate", which was taken for a strip at the edge of the view. Its report gains the times of what it showed, so that "no horse while only the panel shows it" can be tied to the recognition report; the guided window gets its camera-side script (the panel alone, then the print held in view); the procedure is written, with a run of at least 130 s (120 s asks for exactly 600 updates, no margin) and a print held near enough to match the picture's size | S to M, cloud | L20 |
| L22 | Done in the cloud (#128, reviewed and merged on 2026-11-28; the helper, the bridge, the presence watcher and the shm reader are rebuilt on the Frame before their next use; the Frame's own core settings are unproven until the Frame manager reports them). From L12's review: no process that holds camera frames may leave a core file (the helper disables core dumps for itself; the Python commands did not, and the Frame collects core files), and Ctrl-\\ ends a run like every other signal, with the display taken down first. No further camera run on the Frame before this is merged and pulled | S, cloud | none |
| L23 | Done in the cloud (#137, reviewed four times and merged on 2026-11-30; the bridge, watcher, helper, probe and shm reader are rebuilt on the Frame before their next use). The teardown check the owner approved ("Yes, one synthetic run (Recommended)") ran on 2026-12-03 ([E110](../evidence/e110.md)): the paced retirement ran in full on the Frame (the hide confirmed within 10.1 ms, then 250 ms before each of clear, destroy and `VR_Shutdown`) and SteamVR's compositor survived the end, once. In work since 2026-11-28, from the second review and from [E108](../evidence/e108.md) and [E109](../evidence/e109.md): the bridge confirms a hide within a stated bound in place of the same-instant reading that ended E108; a paced retirement at every end of real output (hide, confirmed, a settle, clear, destroy, shutdown, each timed in the report) after the compositor's crash at E109's end; the bridge and the watcher take a hang-up like every other stop, and Ctrl-Z cannot leave a panel up; a stop during the bridge's start is a cancellation; the bridge and the watcher clear the dumpable flag themselves; `--validate` applies the protection it reports; the canary shows one documented picture. The helper is unchanged; the bridge and the watcher are rebuilt on the Frame. What that run does not show: E108's synthetic run, which ended in error at its first pause, did not crash the compositor before the change either, and E109's end had what this one did not, the cycling before it (22 hides, 21 shows and 6 clears, against one withdrawal, one show at the next update and the final hide here) and the camera side ending (the helper's release and the presence watcher's shutdown between the disconnect and the crash). Whether the retirement prevents that crash needs an end like E109's: a synthetic run can give the repeated hides and shows (L27's device observation) and cannot give the camera side | M, cloud, then device | L22 |
| L24 | The Python routes done (#138, reviewed and merged on 2026-11-30, with a route guard in `tests/test_scope_record.py`); the bridge's own `--test-panel` removed from the bridge (#141, reviewed and merged on 2026-12-01: no step needs it on a real runtime, so the production build has no such mode and no test-only build exists; the bridge is rebuilt on the Frame before its next use). Third part done in the cloud (#144, independently reviewed and merged on 2026-12-01; in review the bridge from before it and the one after it made the same OpenVR calls in the same order for `--fixed-hud` on a fake runtime in 31 scenarios): the stream's real output (`--stdin`) and the calibration marker's (`--calibration-marker --seconds N --allow-calibration-output`), which the binary started by hand with SteamVR running still showed with no record, are removed from the binary; every spelling is an unknown mode, exit 64 before any OpenVR call, and `--allow-calibration-output` is gone. What remains by hand: `--fixed-hud`, the product's route, which needs a running SteamVR and observed, expiring frames (opcode 6) on its stdin, and shows each tile only until its deadline; the binary itself checks no record, which is checked in Python before the one gated launch (`camera_hud` through `ObservedFrameClient`). The validation modes, the marker renderer and the read-only view record stay and show nothing. The bridge is rebuilt on the Frame before its next use. From L12's second review and the owner's answer of 2026-11-29 ("Yes, retire them (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)): every command line that shows something in the headset with no one-run scope record has its headset output retired, as was done for the old still panel, so that `camera_hud` under a one-run record is the only way to show anything. Retired and refused by name before anything is launched: `replay_window --overlay` (`replay_window_overlay_retired`; `--validate-overlay` keeps the panel's transport check) and the `overlay` stage of `frame_session.sh`, the stream client's real output (`overlay_stream_real_output_retired`), the calibration marker's real output (`hud_marker_calibration_output_retired`), the fallback measurement's device run (`fallback_measure_device_run_retired`) and the marker observer's device trial (`hud_marker_observation_retired`); then the bridge's `--test-panel`. Their offline, validation and cloud uses stay. A route guard in `tests/test_scope_record.py` fails on a new literal spelling of a real-output mode, a new use of a listed bridge name, a changed number of direct calls of the listed launchers (the standard library's and the repository's own `supervise` family) in a file that names either, a new class deriving from the stream client, or a shell line that spells a mode or builds an option, each outside its lists; it misses launchers passed as values, `functools.partial`, `importlib` and names it does not list; what it does not catch is stated in [the overlay reference](../reference/overlay.md#connect-order-output-and-watchdog-package-k-2026-11-04) | S, cloud | L12 |
| L25 | Done in the cloud (#139, reviewed and merged on 2026-11-30: camera export v3, L-D5 at 100 s, L-D5 by window enabled; the helper is rebuilt on the Frame before its next use, and an unrebuilt helper is refused by name). Since 2026-11-29. The owner's decision of that day, in the coordinator's session: "Yes, add 10 s to each (Recommended)": step L-D4's bound from 30 to 40 s (in #133, with L20) and step L-D5's from 90 to 100 s, so that SteamVR's standby signal, 5 to 8 s after the headset comes off, lands inside the run. L-D5's cannot be raised without the camera export contract, which capped every run at 90 s and 900 frames: camera export v3 (`camera-export/3`) raises `max_seconds` to 100 and `max_frames` to 1000 (100 s at 10 frames a second) in the Python contract and the generated header, and changes nothing else (the layout, the header fields and the notice text stay; the contract digest moves); the helper accepts up to 100 s; `camera_hud`'s camera bound and the scope record's L-D5 bound are 100 s; `camera_recognize` and `camera_guide` keep 30 s and 300 frames. A version 2 helper is refused by a version 3 reader on its first packet (`unsupported_version`), so a Frame not rebuilt fails closed. The helper is rebuilt on the Frame before its next use | S, cloud, then device | owner decision of 2026-11-29 |
| L26 | Done in the cloud (#145, independently reviewed three times and merged on 2026-12-01; the camera helper is rebuilt on the Frame before its next use). From the review of #143 (the watch sentence of the helper's notices, the owner's decisions of 2026-11-30): a change of notice wording moves the contract digest without moving the version, and a version 3 helper built from a checkout with other contract text was accepted by the reader. Coordinator's decision of 2026-12-01, in line with the rule that an unrebuilt helper is refused by name: fail closed on the digest. The helper's `--describe` states its contract digest (no connect, no camera, no SDK call) and every command that exports frames compares it before the export is launched; the `ready` packet's digest is the second line, checked before any frame is read. A helper that states another digest, or none (every helper built before this change), is refused `contract_digest_mismatch` with nothing launched for the export. In `camera_hud --camera` the describe is asked only after the record is checked and spent, after the watcher's own digest check and only of a helper whose file digest equals the manifest's pin; a run refused this way starts nothing else (no watcher, no bridge, no export) and its report carries the remedy `rebuild_camera_helper`. Since L12's third review (#150) a camera window (the canary, the targets, `--camera --window` for L-D4 and L-D5) whose record would be granted, checked without being spent, also asks the pinned helper's describe once before the window opens and refuses another contract digest there with the record unspent; the terminal `--camera` keeps the order above. No binary that is not the pinned one is executed in any mode; both orderings are pinned by tests. The contract version (3), the digest and every notice are unchanged. The helper's own `--hello` and `--probe-frames` are run by hand only, so for them the rebuild step stays the protection ([helper reference](../reference/camera-helper.md)) | S, cloud | L25 |
| L27 | Closed on 2026-12-06 by the owner's word on [E112](../evidence/e112.md) ("Every pause was clear"; route step 3 of [stable version 1](#stable-version-1)). Open since 2026-12-03, from [E110](../evidence/e110.md): at the teardown check's pause the bridge's expiry hide was confirmed by the runtime's reading and by its event at the bridge's next look, within 10.1 ms of the call, no frame was presented for about 2.2 s, and the wearer said the panel "Never went blank". Step L-D3's acceptance needs the wearer to see the panel blank and nothing displayed past its deadline, so this comes before any displayed step that counts. Step (1), the analysis in the cloud, is done (2026-12-04, from the bridge's code, the fake runtime's call log and the OpenVR header): the bridge has one overlay; a take-down and an expiry's withdrawal make the same `HideOverlay` call and neither changes the texture, the alpha or a flag; nothing of ours can bring the picture back in a pause (the keepalive's show request becomes a hide); the header promises nothing about when a hide takes effect on the display or about a hidden overlay's last picture; and no run on the Frame shows the hide alone taking the picture out of view, because E109's bridge cleared the texture at each expiry about 0.65 s after a take-down, E108's destroy followed its hide at once, and since L23 nothing clears the texture at a withdrawal. In E110 the picture was the same from the first update to the pause, so a hide that left it in view would have looked like nothing happening. If that is what happens, then since L23 an expired or taken-down panel's last picture stays in the wearer's view until the next frame or the end. Step (2), the device observation by synthetic run, no camera, approved by the owner on 2026-12-04 ("Yes, eight pauses (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), ran on 2026-12-06 to completion ([E112](../evidence/e112.md)), under a new L-D3 record at the built commit with no code change: `camera_hud --synthetic-boxes --seconds 110 --stops 8 --stop-seconds 10`, planned as eight pauses of about ten seconds in which the panel was to be hidden for about nine, the wearer to be told the number and length of the pauses beforehand and to call out when the boxes went, came back, or stayed with the counter stopped, and fixed questions to be asked at once afterwards; it was also to end after eight hides and shows, the closest a synthetic run comes to E109's end (it cannot test the camera side; L23). By E112 the runtime confirmed each of the eight hides about 10 ms after its call; there were no call-outs during the run, and the wearer, asked by dialog about 6 min 50 s to 8 min 22 s after it, said that while the boxes were away they saw "Nothing", that the boxes vanished once before the first number appeared, that no number stood still, that the boxes went away at the end and that nothing went black, flickered or restarted, and picked "4 to 7 times" from the offered ranges for how often the boxes disappeared, where eight pauses were recorded. The record of step (2) is [E112](../evidence/e112.md); by the coordinator's reading no answer reported a box staying, though the count alone did not rule that out, and whether the account showed every pause seen to clear (route step 3's first case) or was its last case's unclear account was put to the owner with E112. The owner answered "Every pause was clear", the option that read "You tell me now that every pause you saw was blank and you only lost count. The row closes on today's record." The other options were "Unclear; sitting settles (Recommended)" and "Unclear; repeat the run" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). So route step 3's first case applies, on the owner's word: the row closes on E112 and SV1 is met for it. That every pause the owner saw was blank is the owner's reading of E112, given afterwards, and not something the record shows (the runtime confirmed the eight hides; nothing on the Frame looks at the display); E112 is not changed. Step (3), a withdrawal that takes stale content out of the wearer's view without the runtime's hide alone, is not needed: the bridge's withdrawal does not change for this, and decision 4 is not needed. The fix of the bridge's bookkeeping under decision 9 is a separate change. In the acceptance sitting L-D3 still asks the wearer at each stop (rows L-D3 and G9) | M, cloud, then device | L23 |
| L28 | Done in the cloud (2026-12-06; nothing ran on a headset; a Frame build at this commit needs the bridge rebuilt). Found on 2026-12-06 in the cloud, by a design study and then an investigation on the fake runtime: when a hide takes effect late (answered by the bridge's next look, within about 10 ms, on the Frame, [E110](../evidence/e110.md), [E112](../evidence/e112.md)), a `ShowOverlay` called after an entered hide and before that hide took effect can leave the hide unanswered for good, since the OpenVR header promises no event for a hide that a show overtakes and the fake runtime cancels it. The bridge's record of outstanding calls then never credits a later hide, and the run ends `cleanup_failure` (`retirement_hide_unconfirmed`), or stops early with `overlay_visible_after_hide` at a later expiry, although the panel went. It also failed when the fake sends events only on a change, so it is not the fake's alone; the native code was the same in 357b45b and on main. The change: before a packet that leads to a `ShowOverlay` (a frame while the panel is wanted visible, or a show request with a picture; the fixed HUD takes no settings packet), the bridge awaits the answer of every hide still outstanding, looking every 1 ms in one wait of at most 250 ms (or until 25 ms before a pending withdrawal's bound), during which a shown tile is still withdrawn at its deadline and a signal ends the run at once with no show after it, and judges the deadlines again after the wait, so a frame whose life ends meanwhile is refused or withdrawn and nothing is shown past its deadline; a hide still unanswered when a wait reaches its limit is marked waited out and not waited for again, so later frames are not held by it (a hide called after it is awaited in its own right, for the full bound while the record stays stuck on the earlier hide, which then ends the run unconfirmed). Every hide the bridge decides on is still called at once, but input is not read during the wait, so a take-down, a stop packet, the client's final hide or a settings packet that arrives then is acted on when the wait ends: after the earlier hide's answer (within about 10 ms on the Frame), at most 250 ms for each wait it is queued behind when that hide stays unanswered (on the fake runtime about 180 ms with a 200 ms hide lag and about 231 ms with a hide never answered behind one wait, about 425 ms behind two, and up to about 830 ms under take-downs and show requests alternating every 5 ms). The counting rules, the retirement, the bounds and every fail-closed end are unchanged, and a hide never answered still ends the run unconfirmed ([overlay reference](../reference/overlay.md#expiry)). A frame that arrives while a withdrawal settles now usually lets it settle by its own answer, so `settled_by` `next_frame` becomes rarer. The fake runtime gained three settings (hidden events only on a change, every hide answered before a later show, events late) and the bridge's tests ten cases: five failing on the bridge before the change, among them a tile whose deadline passes while a show waits is withdrawn at its deadline, and five that pass on it and guard what the wait must keep (a hide waited out once holds no later show, frames after a hide unanswered past the bound are shown at once with no tile past its deadline, a signal during the wait ends the run with no show after it, a stale answer after a later hide settles nothing, a frame on a panel set hidden is uploaded without waiting for the take-down's hide); two tests changed with the contract. Not handled: the mirror case, a hide called over a show still unanswered, which matters only if shows also take effect late on the headset; no record says whether they do. With this change the first show after such a hide waits up to the 250 ms bound and is otherwise as before. What is next: by the owner's answer to decision 9 of [stable version 1](#stable-version-1) ("Fix first, one rebuild"), the headset moves to the commit of main that carries this change and the other reviewed changes of that rebuild, in the preparation sitting (route step 5): a pull, every binary rebuilt and a new manifest, each on the owner's word; before it, the review under row L12 for what changed (the bridge's show path and the documents of the withdrawal contract) and a rehearsal of the five displayed steps on the fake runtime with the hide lag at that commit. | S, cloud, then device | L23, L27 |
| L29 | Done in the cloud (this change; no headset was touched and nothing ran on one). Two wording changes for the one rebuild of decision 9 of [stable version 1](#stable-version-1), by the owner's answers of 2026-12-06 (recorded in the [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07) row "The build for the acceptance sitting (2026-12-06)"). (1) The camera helper's notice: by "Guide now, notice later (Recommended)" its sentence on writing no file was to be corrected at the next rebuild with the new wording put to the owner first, and the owner chose "Names the lock file (Recommended)" ("'this helper writes no file except one empty lock file'. Short and exact; the guide says where it lies and that it stays empty."). The notices of `--hello`, `--probe-frames` and `--export-frames` (whose "This helper saves nothing and writes no file" now ends "except one empty lock file") and the usage line say "writes no file except one empty lock file"; the [probe guide](../guides/camera-probe.md) quotes the new notices, says where the lock file lies and that it stays empty, and that a helper built earlier still says "writes no file"; the two sentences of the [camera helper reference](../reference/camera-helper.md) that said the helper writes no file are brought in line. The camera contract and its digest do not change: the contract's export notice (`contract.EXPORT_NOTICE`, the parent's) has no sentence on files, and the helper's own notices are not in the contract. Found in the cloud after the answer, by this change's review: on the GPU path (`gpu_convert`, or `auto` when it picks the GPU) and in `--query-gpu` the Vulkan driver wrote its own on-disk shader cache (with the fake helper on lavapipe: 11 files for a `gpu_convert` export, 8 for `--query-gpu`, none on `cpu_linear`; compiled shaders, no camera data), so the chosen words were not exact there. The owner chose on 2026-12-07 "Turn the cache off (Recommended)" ("The helper tells the driver not to keep a cache, so the sentence you chose is exact. The driver then recompiles on each run; I measure what that costs before merging, and the preparation sitting shows it on the headset.", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07) row "The graphics driver's shader cache (2026-12-07)"): the helper now sets `MESA_SHADER_CACHE_DISABLE=true` (with the older `MESA_GLSL_CACHE_DISABLE=true` and NVIDIA's `__GL_SHADER_DISK_CACHE=0`) first thing in `main()`, in its own environment only, before anything can open the Vulkan loader; the export tests run a `gpu_convert` export, an `auto` export that picks the GPU and `--query-gpu` with empty `HOME` and `XDG_CACHE_HOME` and find nothing written but the lock file (they fail without the change). Measured cost in the cloud (x86_64, lavapipe, five runs each, two batches): the first frame of a `gpu_convert` export after a median of 133 and 138 ms with the cache off against 58 ms with a warm cache, the same as a first run with an empty cache before (132 and 139 ms), and `--query-gpu` 76 and 89 ms against 53 and 57 ms; nothing per frame changes. That is not a Frame measurement: Turnip, also a Mesa driver, compiles for the Adreno GPU, and the preparation sitting shows the cost on the headset ([camera helper reference](../reference/camera-helper.md#import-strategies-and-the-gpu-query)). (2) The canary's window words: by "Yes, neutral words (Recommended)" they name no kind of copy, so that a print and a screen read the same. The run screen says "Keep your hands down and look straight ahead at the picture. Do not show the real copy yet", then the owner's example word for word, "Now show the cameras the real copy of the picture, straight ahead of you, and keep it there"; the question after the run is "Did you show the real copy when the screen asked?"; the result page says "Real copy shown: N of M" and the plan before Start "...; then show the cameras the real copy of the picture.", by the owner's later answer "Yes, the same rebuild (Recommended)" ("e.g. '...then show the real copy of the picture' and 'Real copy shown: N of M'. Reviewed like the rest; nothing in the report changes."); the plans' other sentences and the start reminder ("Keep the real copy of the picture out of the cameras' view when you click Start.") are worded by this change and, as the first answer says, "Reviewed and tested like any change"; the headset window's plan sentences are instructions in any case (scope row "The headset window's plan sentences are instructions (2026-12-03)"). The report's keys stay (`frames_print`, `label_frames_print`, `print_detected`, `print_held`). The tests pin the new words. Both changes reach the headset only with the one rebuild of decision 9, which rebuilds the helper; a helper and a checkout built before it keep the old words. Rows L-D2 and G8 are not changed here; the [camera HUD guide](camera-hud-guide-2026-12-24.md#the-canary-by-window-l-d2-row-g8) quotes the new words beside the old ones of 357b45b | S, cloud | owner's answers of 2026-12-06, decision 9 |
| L30 | Answered by card steps, no rebuild (2026-12-08, read in the cloud); the card's steps were taken in the first acceptance sitting on 2026-12-12 (E116). Found in the preparation sitting of 2026-12-07 ([E115](../evidence/e115.md)): the check at the canary's monitor was ended at 26.57 s by `ended_by` `stop_button`; at 779f0e7 the window's Stop is a pointer-only button (`PointerButton` in `sightcircuit/commands/camera_guide.py` ignores keys and takes no focus), so a pointer click ended it. The owner answered that the run ended by itself and, asked afterwards by typed chat, "No, I didn't press the trigger". The window's records and the journal give no source. A reading of the code in the cloud found that only a left press and release on Stop itself sets `stop_button` (a press begun on Start, on another band of the window, cannot end on Stop; touch or a pinch delivered as a mouse would count), that Stop stays live after the canary's last cue while the screen says "That is all. The run ends by itself", and that the click came about 1.8 s after that text; the most likely source is a controller input bound to a left click, then a hand-tracking or gaze pinch, then another pointer device, and the report records no click time, button or device that would separate them. The owner answered on 2026-12-08 "Card steps only (Recommended)" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)): no code change and no rebuild; the acceptance sitting's card carries a read-only reading, on the owner's click, of which inputs give the window a click, a line in every briefing (the controller pointed at the window only to answer it or press Stop; "That is all" is not the end), a question after each run on unmeant input, and a reading of a run ended by Stop (each step's list holds as written; for the record a Stop after the last cue's recording is read on its counts). The source of E115's click stays unknown. The card was issued with these steps on 2026-12-08. In the first acceptance sitting on 2026-12-12 ([E116](../evidence/e116.md)) the read-only reading, on the owner's click, found a gamepad ("Pro Controller") and two keyboards paired over Bluetooth, none connected, and no input device with a mouse handler; which controller inputs bind to a left click and whether hand tracking is on could not be read without opening a settings page and stay unknown. The owner was asked to keep the paired devices off, the connected Bluetooth devices were read before each release and after each run (none), and after both runs the owner answered "No" to unmeant input; the run ended by Stop was ended by the wearer's meant click. A lead from the Frame manager's read-only look at the journal that day, its reading and not proven: the eye tracker logs a "Usercal click" line at clicks on the interface, with a time and no device or hand. One such line stands at 23:15:08 on 2026-12-07, at E115's unexplained Stop, with none in the 27 s before it back to Start: it fits the click on Stop that E115's report shows, and does not say which input made it. In E116's L-D3 the Frame manager counts four such lines inside the run, where the window offers two of its four questions during the run and the owner reported no unmeant input; by the report's own time from Start to the first presented frame the first of them (11:37:37) stands in the second of the Start click, before any answer button is shown, and the line at 11:37:27 that the Frame manager took as Start came before it, so the lines cannot yet be matched to presses (the report files keep each answer's time on the window's clock; not relayed). And not every click writes a line: the Start click of E116's Stop run wrote none, so a stretch without lines does not show that nothing was clicked. The card for the second sitting had the Frame manager report these lines between Start and each run's end beside the wearer's answer on unmeant input, reported only. In the second sitting on 2026-12-20 ([E117](../evidence/e117.md)) the input reading found the same paired devices, none connected at any reading, and again could not read the bindings or hand tracking; by the owner's answer "One click per run" the card had no second dialog before a run, the Frame manager releasing the window after the owner's clicked "Go" and the wearer clicking Start. In L-D3 the click lines fell where clicks are expected: at 17:39:01 and 17:39:02, just before the bridge's first connect line (17:39:02.847; the window's pages and Start), two during the run (the two questions that can be answered in it), three after its end (the questions after the run), and none in the window's watch; the wearer answered "Ended by itself, nothing unmeant". The Frame manager's check of the first sitting's journal for that card puts the bridge's first connect line of E116's L-D3 at 11:37:37.995, which fits the reading above that Start fell in that second. Which inputs can click the window, and the source of E115's click, stay unknown. Next: the lines are reported again on the next sitting's card. | S, cloud | E115 |
| L31 | Open (four kills on three days as of 2026-12-24: three before the SteamOS update the owner chose on 2026-12-20 and one after it; none in session 2 on 2026-12-24, through six runs of the app and 11 camera-timing lines of the kind that stood before each kill, [E119](../evidence/e119.md); none in session 3 the same day, through one run and 12 such lines, [E120](../evidence/e120.md)). Since 2026-12-22 what a kill does in a session is rule 4 of [the running program](#the-running-program-2026-12-22); the "Next" at the end of this row (an update card, a rebuild, the two camera checks reopened by dialog in the coordinator's session, a card for a new sitting) is kept as written on 2026-12-20 and is not the route. Found after the first acceptance sitting ([E116](../evidence/e116.md)): 4 minutes 52 seconds and 7 minutes 19 seconds after the last run's window had closed, with no SightCircuit process running, the headset's tracking service (XRService 2.19.5) was killed: each time the journal has `SIGXCPU handler called on thread TrackingCamPoll` and vrserver's own text log, about 0.2 s later, "XRService has been terminated by an external signal: Process was killed by signal 9 (Killed)" (the journal's own line, "Process exited gracefully", is wrong about it), and SteamVR restarted the service after about 15 s in its 3DoF fallback; by the owner's two typed accounts (relayed by the Frame manager; not clicked answers) the wearer saw the view go black, then the native black-and-white passthrough, then the Arcturus passthrough again, and the camera provider's pipeline lease was released and granted anew each time (generations 2 and 3). vrserver, vrcompositor, the camera service and the boot did not change, and neither log has such a line earlier in this boot (since 2026-12-03). The Frame manager's reading, not a proven cause: the service has a realtime CPU-time limit (RLIMIT_RTTIME, 100 ms soft and 200 ms hard) and the named thread runs under a realtime policy, so the kernel sends SIGXCPU when the thread has used 100 ms of CPU without blocking and kills the process at 200 ms, which is the pair the two logs show; the headset was at 95 to 96.5 °C with its fan controller logging readings over its 95 °C limit (23 warnings between 11:42:49 and 11:57:32 EST, none during a run or its watch), and by the owner's typed account a video was playing in the browser. A Steam web helper process at about 46 % of a CPU has, by its lifetime average (45.9 % over six days and ten hours; the Frame manager's reading), used about that much all along, so it is not new that day. By the sitting's card the two kills stopped the camera track and every displayed step until the owner reopened them, which the owner did the same day for the second sitting (route step 6 of [stable version 1](#stable-version-1)). What is to be done: (1) in the cloud, from the code and the fake runtime: whether anything of ours can hold or load the tracking service (the bridge and the watcher while connected to vrserver, the helper while it reads the provider; vrserver's text log has an "Old connection found … Forcing it to disconnect" error at the bridge's second connect of each run, to be read against the bridge's connect as a Background probe and then as an Overlay application) or stays behind after a run's end, and what a displayed run of ours does if the tracking service is killed during it (the helper's end when frames stop, the bridge's deadlines, the presence watch), with the report's lines that would show it; (2) on the headset, read only, by the Frame manager: whether a further kill follows (its regular checks), with the journal and SteamVR's text log around any; its reading of 2026-12-12 already gave the busy processes and the provider's warning at each lease grant, which stands at every grant read and is not new; (3) proposed for the second sitting's card, the owner deciding at each first word as before: the owner asked to close browser pages and videos before the sitting (the Frame manager closes and restarts nothing), the busiest processes read by name in Part 0, and the hottest zone, the load and the fan controller's warnings of the last minutes read before each first word and shown in its dialog, and, where a part needs the headset off, that asked by dialog (by the Frame manager's reading the headset was most likely worn through the first sitting's input reading and set-up, which its card placed with the headset off; standby lines do not show it); the two short camera checks come first by the owner's reopening. Done since: (1) was read in the cloud (the study `studies/row-l31-tracking-exit/study.md` on the card branch `teardown-check-card`: a reading of the code at 779f0e7, nothing run): no code of ours asks for realtime scheduling, a priority, an affinity or locked memory, and after a run only a lock file, the ledger entry and the reports stay; nothing of ours watches the tracking service; if it is killed in mid-run, the camera checks and L-D4 and L-D5 end or go blank by themselves, while L-D3, and L-D2 and B4 once their camera half has ended, would not notice and rest on the operator and the wearer; it recommended no code change before the acceptance runs. The second sitting's cards carried (3) and the study's rule for the operator (a fixed search for the service's exit lines before every release, and one Ctrl-C if such a line appears during a step). **The third kill (2026-12-20, [E117](../evidence/e117.md)).** In the second sitting, 1 minute 19.6 seconds after the end of L-D3's run and in its window's watch, the service was killed again (the SIGXCPU line on the same thread, and signal 9 by vrserver's text log 0.7 s later) and restarted by SteamVR 15 s later, the lease granted anew (generation 4); the Frame manager's Ctrl-C came in the same second (the window had ended by 17:42:03) and nothing was restarted; the wearer answered that the passthrough changed and tracking was not normal. By the card the sitting ended before L-D2 and the camera track and every displayed step are stopped; the owner has not reopened them. The Frame manager's read-only look afterwards, its readings and not proven: before each of the three kills the journal's SIGXCPU line follows by 0.14 to 0.18 s a camera-timing line of the tracking service's own ("ISP to kernel offset has changed by" a value the size of the largest 64-bit number, with a "Late WM_DONE ISR" line to match), a kind of line the journal holds at 31 listed times since 2026-11-24, usually without a kill and several at a camera stream's start or as the headset is put on, so it reads as a forerunner that looks necessary and is not sufficient; within the six boots and the text logs the headset still holds, the service was killed by signal 9 only on these two days, each time within minutes after a displayed run of ours (6 min 16.6 s, 8 min 44.5 s and 1 min 19.6 s after the bridge's end), beside one SIGXCPU line on another thread at a shutdown (2026-11-24) and the known abort of 2026-11-25; the hottest zone read 91.9 to 96.5 °C from 11:33 to 11:57 on 2026-12-12 (E116) and 88.4 to 96.6 °C from 17:15 to the release on 2026-12-20, but there was no fan warning in the five minutes before the third kill, no throttling line, and afterwards every frequency limit at its maximum and no cooling device active; the restarted process has the same limit and policy. So the mechanism, as far as the logs show it, is inside the tracking service; whether SightCircuit's runs contribute, through heat or load they leave behind or otherwise, is not known, and three of three kills followed a displayed run within minutes. Asked that day what to update, the owner answered "SteamOS and Arcturus app" ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)); by the Frame manager's report the owner clicked in its session to install the SteamOS update then offered (0.5.12) and reboot, and no record yet has the result. **The fourth kill (2026-12-22, [E118](../evidence/e118.md)).** On SteamOS 0.5.12, which by the Frame manager's readings of that day the headset now runs with a newer SteamVR package (the restarted service's start-up line reads XRService 2.19.7; the Arcturus application's update is still pending), the service was killed again in session 1 of the running program: the journal's SIGXCPU line on the same thread at 23:23:35.98 UTC, 134 ms after a camera-timing line of the same kind, and the service running again 16 seconds later, vrserver and vrcompositor unchanged (SteamVR's own text logs were not read, so the signal-9 line was not looked for). It came about 82 seconds after the end of the 10-second camera check and about 30 seconds after the window command for the first run was typed, before its Start: no run and no watch was open, and no displayed run of ours had run in that session before it. A camera-timing line of that kind stands twice at that day's 23:19 wake without a kill, each time followed by a line of the offset coming back; in the 134 ms before the kill none came back. The session went on and four camera-boxes runs followed with no further kill; the owner's click that the view looked normal came after the first of them. Whether SightCircuit's runs contribute is still not known. The coordinator will look at whether the two intervals (about 80 seconds after a run's end on 2026-12-20, about 82 seconds after the camera check's end on 2026-12-22) are a pattern; nothing changes on its account meanwhile. Next: the coordinator's update card, nothing of it opening a camera (the state after the SteamOS update; the Arcturus application opened by the owner only, its update and the state after it; the helper's description, the rebuild at 779f0e7 with a new manifest, the offline modules, the GPU query and the validation); then the two camera checks, which are camera runs and stopped with the camera track: they run only once the owner, asked by dialog in the coordinator's session, has reopened them, and then each on the owner's click, the update card placing an optional ten quiet minutes before them (the headset worn, nothing of ours running, reported only); then, with those results read, the question to the owner whether to reopen the displayed steps, and a card for a new sitting on the updated platform that keeps the search for the exit lines and has the camera-timing lines read beside it. Under SV7 every counted run is then on the updated platform; none stands yet. If the service is killed again on the updated platform, this row stays open and the study's later step, a watch of the tracking service in our own code, is put to the owner with its cost (a code change, a rebuild and a review). | S, cloud, then device | E116, E117, E118, E119 |

#### Lane L device steps

Each step needs the owner's explicit approval, staged by the Frame manager,
which confirms in its own session; nothing runs from the cloud. The owner may
name adjacent steps for one sitting, each with its stop point. If SteamOS,
SteamVR, Mesa or the camera software (Arcturus) changed since the last step,
the Frame manager re-runs `--describe`, the offline tests and `--query-gpu`
before continuing, as it did for E99; after an Arcturus update the camera
checks (the probe and the
[10 s recognition check](../guides/camera-recognize.md#the-10-second-camera-check))
are repeated before any camera run (the coordinator's rule after Arcturus
went from 26826366 to 27049788 on 2026-12-01). No screen showing the Frame's desktop, the replay window or the
SteamVR mirror may be in the cameras' view during a run.

| Step | What runs | Acceptance (proposed numbers in decision 9) | Depends on |
| --- | --- | --- | --- |
| L-D1 | G7 and coverage, no display of camera results, out of gate as in E99: two bounded recognition runs of at most 30 s, left camera, 5 fps, through the guided window ([`camera_guide`](../guides/camera-guide.md), #96; the owner's choice of 2026-11-19 after the terminal runs could not be operated without a keyboard). Run 1 (`removal`): the bottle held at about 0.5 m at Start, then about 1 m, then one click, "I am taking it off now", and the headset comes off. Run 2 (`positions`): the bottle held where the screen shows (centre, left, right, up, down). Approved by the owner on 2026-11-19; the helper was rebuilt and its offline tests passed on the Frame on 2026-11-18 (the Frame manager's report). Run 1 ran on 2026-11-19 and did not meet G7 ([E100](../evidence/e100.md)); run 2 was held and did not run. Since [E103](../evidence/e103.md) both runs use `--region 0.25,0.25,0.75,0.75 --rotation 90`: `positions` settles 90 against 270 by its up and down marks, and `removal` runs with the presence watcher armed. The owner approved both on 2026-11-24 ("Yes, approve it (Recommended)" to each), positions first, for a later sitting ("Both later." in the Frame manager's session); the removal run's rotation follows the positions result by a stated rule, or waits if that result is unclear. On 2026-11-26 ([E104](../evidence/e104.md)) the camera provider's socket was gone after a crash of the tracking service with nothing of SightCircuit's running, so the runs' listener condition is not met until it returns. The owner decided that day that the Frame's checkout is updated to `main` and the helper rebuilt, with its offline tests, before the two runs, so that they use the Start hold of L18 ("Yes, update and rebuild first (Recommended)"), and that SteamOS 0.5.11, on offer, waits until both runs are done ("Yes, runs first, update after (Recommended)"); each step is confirmed by the owner in the Frame manager's session. E105 and E106 are reserved for the positions and removal runs. The positions run ran on 2026-11-28 ([E105](../evidence/e105.md)): the turn is settled at 90 (the owner: "Yes, 90 is settled (Recommended)"; the rule relayed on 2026-11-24 read the turned picture and is replaced by E105's reading of the picture as exported), and the bottle was found in 8 of 8 windows at centre and right but in 12 of 20 over the five positions, because the wearer's centre lay in the corner of the region. The owner approved the removal run the same day with the region moved to the centre hold, `--region 0.30,0.43,0.80,0.93 --rotation 90`, everything else as approved ("Yes, approve it (Recommended)"); it ran that afternoon ([E106](../evidence/e106.md)): the armed watch ended the run on SteamVR's standby signal 7.8 s after the click, the bottle was in 11 of 13 windows, and the owner accepted row G7 as met ("Yes, G7 is met (Recommended)"), with detection at a true 1 m recorded as unproven. L-D1 is done. Any run beyond these two is a new approval | the run ends by itself on the presence watch's signal or the helper's own presence stop at most 10 s after the click, the helper's end at most 1.0 s and 5 frames after SteamVR's signal, the watch armed and not lost (row G7 as restated on 2026-11-20); the bottle in at least 80% of in-view 1-s windows within 1 m; p95s within 200 ms; the offline side matches the shown position in the majority of each position's frames, or decision 3 falls to names only | L1, L15, #96, approval |
| L-D1a | The presence watcher alone, no camera, no helper, no window: `sightcircuit-presence-watcher --watch --seconds 60` with SteamVR running; the wearer wears the headset about 20 s, takes it off about 20 s and puts it back ([the guide's step](../guides/camera-recognize.md#the-watcher-alone-the-first-device-step-for-this-item)). Approved by the owner on 2026-11-20 ("Yes, approve it (Recommended)"). Ran on 2026-11-20 ([E101](../evidence/e101.md)): the standby event reached the watcher twice, each within 3 ms of the XRService line and 5.03 s after `user_interaction_ended`; exit 0; passthrough unchanged. Not shown: whether a worn, still headset goes to standby | a `ready` line with the activity level while worn; whether `enter_standby_event` reaches a background application and how long after removal; which faster signals exist; exit 0; passthrough unchanged. A finding, not a pass or fail of G7 | L16, approval |
| L-D1b | One scan run through the guided window, out of gate as E100: `camera_guide --script scan`, left camera, 5 fps, 30 s, both detectors, the bottle held upright and still, straight ahead at about 0.5 m. After E101 the scan runs without the armed watch, since a wearer keeping still might be read as idle; the watcher runs beside it by itself, observing only, to answer that. Approved by the owner on 2026-11-20 ("Yes, approve it (Recommended)") and for SteamOS 0.5.10 on 2026-11-24, after two probes ([E102](../evidence/e102.md)). Ran on 2026-11-24 ([E103](../evidence/e103.md)): 150 frames, passthrough unchanged, processing p95 76 ms with both detectors; the bottle found on the 90 and 270 axis only (26 of 75 for each detector, none at 180), 7 of 7 through the centre half at 90 for both. The image is a quarter turn from upright, which explains E100. The watcher did not run beside it: the owner clicked Start before the operator's word | the bottle found by at least one detector through at least one window, with the axis and the median box that give L-D1's `--region` and `--rotation`; processing p95 within 200 ms with both detectors, or the scan repeated with one; passthrough unchanged. No coverage figure and no G7 verdict come from a scan | L14, L-D1a, approval |
| L-D2 | Restated for the box panel on 2026-11-26 (lane B, item B6; the owner: "Yes, full panel size, seated (Recommended)"). G8, coexistence and the canary: the bridge shows the public seed fixture with horses (a class absent from the room) at the box panel's position and size (0.9 m wide at 0.75 m, the middle of the view, about 62 degrees wide, opaque), updated at 5 Hz for at least 120 s, during one `camera_recognize` run through the region and rotation the displayed runs use; the wearer is seated; the same picture put in the cameras' view for the last 10 s as the positive control, by the owner's decisions of 2026-12-06 shown on a fixed monitor that shows only that picture from another device, black until the wearer's presses at the window's second cue ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), in place of a printed copy held in view. No camera-derived output is shown. Since 2026-11-28 it runs under a one-run record with a notice and through the guided window (L20, L21), for at least 130 s. The still panel driver takes the box layout since #119 (B6a): `--layout head-fixed-box-panel-v1` | no horse while only the panel shows it; the monitor's picture detected at least once; at least 600 acknowledged updates, no freeze; "no freeze" (the panel's own picture) is judged in the picture report by `updates.acknowledged_presented` at least 600, `updates.acknowledged_refused` 0 and `updates.unacknowledged` 0, and the wearer's Yes to the window's question "Was the picture of horses solid, hiding the room behind it?" (`final_answers.picture_solid` in the report's window block); updates the sender replaced (`updates.replaced`) are allowed within that margin and reported with the result, beside `updates.requested`, the scheduled count (650 for the documented 130 s run) (the owner, 2026-12-03, asked "Asked again, corrected: the canary's "no freeze" is about the panel's own picture (horses, 5 updates a second), not the passthrough, which stays a separate condition. The 130 s run schedules 650 updates and the row asks for at least 600. How should "no freeze" be judged?", answered "At least 600 of 650 (Recommended)": "At least 600 updates presented, none refused or unacknowledged by the bridge, and the wearer's Yes to "Was the picture of horses solid, hiding the room behind it?". A few late updates the sender replaced are allowed; that margin is why the run is 130 s. No code change."). The picture report's `complete` and the command's exit code are stricter than this reading (every scheduled update presented and none replaced): a canary run with some updates replaced but at least 600 presented and none refused or unacknowledged reports `complete: false` and exits 1, which alone does not fail "no freeze"; both are reported with the result. `complete: false` can also signal an unclean bridge end, which fails the row's "both cleanups clean", or a run that did not end on its bound, which the counts above judge; the canary by window takes no stops, so no stop can make it false; camera p95 within 200 ms with the bridge running; both cleanups clean. Measured for this scene and panel only | L1, decisions 6 and 7, L-D1, B6a, approval |
| L-D3 | Restated for the box panel on 2026-11-26 (lane B, item B6; the owner: "Yes, accept them (Recommended)"). G9, real-output expiry and soak, no camera: `camera_hud --synthetic-boxes` on the rebuilt bridge under one scope record that names the box panel; the five named boxes of the orientation scene at 5 Hz for at least 75 s with three stops | at least 375 acknowledged updates at 512x512; each stop gives a `frame_expired` record with the hide called within one 20 ms poll of the deadline and returned within 250 ms after it (row G9's bound; this row's earlier "1,000 ms plus one poll" was the wording G9 replaced on 2026-11-16) and the wearer sees the panel blank; the wearer confirms that the largest box is at the top left and wider than tall, that the room is visible between the boxes, and that the centre's counter advances after the first stop; nothing displayed past its deadline; passthrough normal during the run and for the watch after the run (10 s since 2026-11-28, 30 s on the first run of each displayed step; the next run of each displayed step, the synthetic boxes L-D3 and the first boxes L-D4 included, keeps 30 s once more and later runs of a step take 10 s after a clean run of it: the owner, 2026-12-02, [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)) | L7, L9, L10, L12, B5, approval |
| L-D4 | Restated for the box panel on 2026-11-26 (lane B, item B6; the owner: "Yes, accept them (Recommended)"). First displayed boxes: `camera_hud --camera` on the box panel, at most 40 s (30 s until the owner's decision of 2026-11-29), on the bottle, through the region B4's solve was given and with the alignment that solve gave for it (its `given` solution) (decision 12, option (a), since 2026-12-08; from 2026-11-28 "through the region and with the alignment that B4's step measured"; before, L-D1's region with the neutral alignment), turned 90, and the presence watch armed, as every camera display has it; the wearer turns away at least three times; the headset removed once at the end. A separate entry; it does not count as G10 | the bottle boxed and named; the box gone within about 2 s of each turn-away, by the wearer and the label's shown intervals against the turn-away cues (an interval that ends later than the bound after its cue leaves the clause to the wearer's answer); on removal the run ends `presence_ended` and the panel is hidden within 250 ms of SteamVR's signal, or was already blank at it (`end.tile_already_down`; the owner on 2026-11-28, "Blank already counts (Recommended)": the signal comes 5 to 8 s after removal and a box lives about 1 s, so the hide is timed only if something was still shown); where the box sits relative to the bottle is noted, not judged (B4's alignment is already applied since 2026-11-28; the judging is L-D5's five positions); p95s within 200 ms | L-D1 to L-D3, B4, L4, L9, L10, L12, B5, approval |
| L-D5 | Restated for the box panel on 2026-11-26 (lane B, item B6; the owner: "Yes, accept them (Recommended)"). G10, the 60-second acceptance with boxes (formerly F7 and WP12): `camera_hud --camera` on the box panel, run from the headset window only (`--window --step L-D5`; a terminal run or a run on the strip does not count: the owner, 2026-12-02, "Yes, window and box panel (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), 100 s bound (90 s until the owner's decision of 2026-11-29, item L25, so that SteamVR's standby signal lands inside the run), the bottle within 1 m in the region B4's solve was given, with the alignment that solve gave for it (its `given` solution) (decision 12, option (a), since 2026-12-08; before, "in the region of view, with the alignment the wearer set in B4's step"); with the head still the bottle is held at five cued positions (centre, left, right, up, down), then taken out of view for 5 s and back; the headset removed at the end. No claim is made during head turns | the bottle boxed and named for at least 90% of a contiguous 60 s window, no gap over 2 s, and the wearer agrees; at each of the five positions the wearer says on (the bottle's middle inside the box), touching (the box overlaps the bottle, its middle outside) or off (no overlap), and the result is on at the centre and on or touching at the other four; the box gone within the expiry, about 1 s, when the bottle leaves view, and the panel hidden on removal; capture-to-display p95 at most 400 ms; input age at most 1,000 ms, the maximum over the window (the owner, 2026-12-02, [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)); passthrough and tracking normal during the run and for the watch after the run (10 s since 2026-11-28, 30 s on the first run of each displayed step; the next run of each displayed step, the synthetic boxes L-D3 and the first boxes L-D4 included, keeps 30 s once more and later runs of a step take 10 s after a clean run of it: the owner, 2026-12-02, [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)); clean shutdown; green input aborts (G2) | L-D4, B4, approval |

The red LED is a code property (no software path touches it), not a wearer
observation; the step cards say so.

#### Lane R, retiring the mirror route

| Item | Work | Depends on |
| --- | --- | --- |
| R0 | Done (2026-11-16): the Frame manager withdrew the staging (files kept, not runnable) and applied the owner-approved revision of the scheduled task's prompt; the lane F rows below carry the dispositions. Cancel F3 without running it and withdraw its staging in the Frame manager's session; update the "Frame update check" scheduled task's prompt if it names F3; freeze F3a, F3b and their guide; hold F4 to F8 as superseded by lane L; record the E100 to E103 disposition | decision 5 |
| R1 | Done (2026-11-16). Mark A6 and A9 retired; a "mirror route, not current" banner on the HUD checkpoint, qualification and fallback-measurement pages; WP9, G3 and G4 have no further device work | L1 |
| R2 | Quarantine the mirror HUD commands in place (`hud_marker_check`, `hud_marker_observer`, `fallback_measure`) and refuse the live runtime's HUD mirror mode | G10 accepted, L13 merged |
| R3 | Delete the dead mask stack, with the list recounted from today's tree (the F-lane instruments included), and `HARDWARE_MAPPING` with its last call sites; mirror recognition stays as decided | R2, the owner's go |
| R4 | Documentation retirement under the [documentation plan](../documentation-plan.md): the HUD runtime page, the overlay page's planned HUD, the architecture's camera boundary, the camera page's D2 sentence; the plan's procedure and containment rows name the camera-HUD guide | R3 |

#### Unchanged or held

Kept: G2 (closed, carries over), F1 and F2, lanes B, C1 to C4, C7, C8, P and
E, WP1 with C6 off the critical path, `mirror_recognize` and `mirror_check` as
E48 diagnostics, never a HUD input. Held for decision 12 of 2026-11-16: WP2
and C5's boxed half; C5's timing half becomes a camera p95. Deferred:
calibrated projection and world-locked labels (WP3 to WP8). After the lift,
each its own decision:
N1, presence and resume (a pause state instead of ending, or a proximity
source for the agreement's section 3.2 beyond attended runs); N2, longer runs,
the right camera and a soak past 600 updates. The capture-provider track stays
paused. Also open: the offline helper test that failed on the Frame at E99 is
fixed in the cloud (#76) and unverified on Turnip; offline review follow-up 2
(the bridge's six-second connection budget) needs its device check, now on the
helper-plus-bridge path.

Candidate, not scheduled (the owner, 2026-11-28: "Yes note it as a
candidate"): N3, a smaller camera export. The camera service delivers both
colour cameras as a set, 2464 by 2464 each, 60 sets a second
([E97](../evidence/e097.md), [E102](../evidence/e102.md)). The helper releases
every set and converts only the left image of one set in twelve (5 a second),
so the right camera costs no conversion today and there is nothing to save by
"using one camera". What is moved is large all the same: each exported frame
is the whole image in BGR3, about 18 MB, so about 91 MB a second, of which
`region.prepare` keeps the centre half and resizes it to at most 960 pixels.
Cropping to the region and downscaling inside the helper's conversion step
would cut the exported data by four times or more. The time budget as measured
does not need it ([E103](../evidence/e103.md): input age p95 24.8 ms and one
detector's inference p95 27.6 to 35.4 ms, against 200 ms). It is the first
thing to build if the displayed runs' step timings, the 400 ms
capture-to-display bound or the worn headset's temperature call for it. It
changes the export contract, so the helper is rebuilt and the change
independently reviewed; nothing more would be saved or shown than today.

#### Camera display decisions (answered 2026-11-16)

The owner took every recommended answer ("Yes, take all (Recommended)"),
allowed display (decision 14, "Yes, allow display (Recommended)"), accepted one
record per displayed step (decision 15, "Yes, one per step (Recommended)"),
and for decision 9 answered that no chair is available and chose the bottle.
The list keeps each question as it was put.

1. **Input and gates.** The left SDK camera supersedes the mirror as the
   display's input, and displayed labels are gated use: new rows G7 to G10,
   one-run scope records for the device steps, a lift only after acceptance.
   Recommended: yes.
2. **Gate structure.** A new `LIVE_CAMERA_INPUT` gate, so the mirror stays
   closed after the lift. Recommended: yes.
3. **Tile content.** Coarse arrows from the box position, or names only.
   Recommended: arrows if L-D1's offline check passes, else names only.
4. **Contract bound.** Raise the export contract to 90 s and 900 frames, so
   G10's 60 s window has margin; the operator rebuilds the helper.
   Recommended: yes.
5. **Lane F.** Cancel F3 and release E100 to E103; park F4 to F8 and the mask
   stack until G10, then retire them. Recommended: yes.
6. **L-D2's class.** The replay-panel pattern (E47) with a bounded
   recognition run and no camera-derived output shown, a named one-run use
   outside the gate. Recommended: yes.
7. **Passthrough rule.** It applies to every lane L device step, not only SDK
   probes; only a change in the passthrough image itself counts (freeze,
   black, grey, green, colour change, judder, lost "Colour, stable"), not our
   tile appearing, updating or expiring; during a planned headset removal the
   watch resumes when the headset is back on, and the 30 s after count from
   then. Recommended: yes.
8. **Presence.** Operator-attended bounded runs with the helper ending on
   removal, as the agreement's interim; one typed start per launch.
   Recommended: yes.
9. **Object and numbers.** Is a chair available where the Frame is used? No:
   the bottle, held within 1 m. The thresholds, as proposed: removal stop within 3.0 s; coverage at least 80%; G10
   at least 90% of 60 s with no gap over 2 s; capture-to-display p95 at most
   400 ms; expiry within 1,000 ms plus one poll.
10. **Age clock.** Ages and expiry from the host acquire time, at 1 s, with
    the exposure offset (about 241 to 245 ms, E97) reported beside them.
    Recommended: yes.
11. **Calibration.** No calibration used in this phase; the helper keeps
    discarding it. Calibrated projection needs a new consent answer.
    Recommended: yes.
12. **Evaluation.** Recall measured as counts-only coverage with
    wearer-confirmed presence (L-D1); C5's boxed mirror stills continue only
    if mirror stills are not treated as camera data. Recommended: yes.
13. **Mirror's future.** Bounded mirror recognition stays as a diagnostic;
    the mirror is retired only as a HUD input. Recommended: yes.
14. **Consent for display.** The 2026-11-09 consent covers what may be saved
    or published. Showing camera-derived labels and arrows in the headset to
    the wearer, with nothing saved beyond counts, labels, boxes, timings and
    format metadata, needs its own answer. Recommended: yes, for attended
    bounded runs.
15. **Diagnostic tier.** D3 allowed one diagnostic scope for the 60-second
    acceptance run. This order uses one per displayed step (L-D3, L-D4, L-D5)
    and needs a rule for a re-run after a failure: each re-run is a new
    approval with a new record. Recommended: yes.

### Box display scope change (adopted 2026-11-24)

Drafted at the owner's request on 2026-11-24 and adopted the same day: the
owner answered its seven questions, each with the recommended answer, and
the [scope](poc-scope-2026-12-24.md#decision) carries the result. The answers are at the
end of this section. Adoption opens no gate and approves no device step; the
box display's acceptance numbers are settled with lane B's work order.

**Why.** The goal the owner states for the product is a box and a name drawn
around each recognised object in view (the README, #95). The fixed strip at
the edge of the view answered a problem of the mirror route: the mirror showed
our own output, so the output had to stay in a masked footprint outside the
scene. Since 2026-11-16 the input is the SDK camera, which images the room and
not the display. That is the 2026-11-09 review's statement and row G8 is its
device test; if G8 holds, nothing confines the output to the edge.

**What changes.** The scope's Decision (names with direction arrows in a
fixed strip at the edge, no label crossing the scene) and D1 (the fixed edge
HUD as this phase's product) are superseded by: detect objects in the
left SDK camera's image and draw a box with a name around each, over the
scene. Unchanged: the SDK camera as input, the region of view, the presence
stop, attended bounded runs, the one-run record, the passthrough rule, what
may be saved, and every gate closed until its rows are accepted.

**Three levels, each a larger claim.**

| Level | What it is | What it needs | What it can claim |
| --- | --- | --- | --- |
| 1. Head-fixed box panel | A transparent panel fixed in front of the head, as the strip is today, covering the region of view; each box drawn where a fixed mapping puts its image position | The region and orientation from L-D1b and L-D1; an alignment by the wearer (scale and offset, found once with the bottle held still); a second panel geometry in the bridge and the HUD contract. No head pose and no calibration data | The box sits on the object while the head is still, within a tolerance the wearer agrees. During a head turn it trails by the display age (up to 400 ms, so about 12 degrees at 30 degrees a second), and away from the alignment's distance it is off by parallax, because the camera is not at the eye |
| 2. Rotation-compensated | The same box placed in the room for its lifetime: the head's pose at the frame's capture time fixes its direction, so it stays put while the head turns | Level 1; a pose history in the bridge on the host clock (WP3), an approximate projection from the alignment (part of WP4), an overlay placed in tracking space (WP5) | The box stays on a still object through head rotation. It drifts when the head moves sideways, since the distance is assumed |
| 3. Calibrated | Boxes projected with the camera's own intrinsics, extrinsics and distortion, and distance from the two cameras | Level 2; the full projection (WP4) from the SDK's calibration data, used in memory; both cameras and the deferred stereo depth | Position without a wearer's alignment, across the whole image and at any distance |

The helper already receives the SDK's calibration and reports only its size
and SHA-256. Level 3 would need the consent rule "no calibration data
anywhere" and the 2026-11-16 decision that no calibration is used in this
phase changed, and whether the SDK agreement allows that use is the owner's
to check. Levels 1 and 2 need neither.

**Adopted.** Level 1 is this phase's display, accepted with the still-head
claim. Level 2 is the first item of the next phase. Calibration data stays
unused; the question returns only if Level 1's error, measured on the Frame,
calls for it.

**The strip.** The displayed steps are retargeted; the strip is not finished
first. L-D2 (the canary) shows its panel at the box panel's position and
size, L-D3 (expiry) runs on the box panel, L-D4 shows the first boxes and
L-D5 is the acceptance run with boxes. The strip stays in the code as the
names-only fallback and a diagnostic, with no acceptance run of its own.
This costs the build work of lane B and saves the sittings that the strip's
own L-D2 to L-D5 would take before the same four are repeated for boxes.

#### Lane B, the box panel

Cloud items, each a reviewed pull request against `main`; none needs the
Frame. B1 to B3 do not depend on the scan and can start at once; B4 and B5
need the region and orientation from L-D1b and L-D1.

| Item | Work | Kind | Depends on |
| --- | --- | --- | --- |
| B1 | Done (#106, 2026-11-24), independently reviewed: `head-fixed-box-panel-v1`, 512 x 512 with binary alpha, 0.9 m wide at 0.75 m, at most five boxes, names drawn from a bitmap font the project owns so one digest holds on every build. A second geometry in the HUD contract, the box panel: its size and head-fixed placement, per-pixel transparency, a thin outline and a name per box, a cap on the number of boxes; its renderer and digests; the strip's geometry and digests unchanged | M, cloud | the decision of 2026-11-24 |
| B2 | Done (#106, 2026-11-24), independently reviewed. `camera_boxes` beside `camera_rows`: mapped boxes in the whole-frame space to panel pixels through an alignment (scale and offset on each axis and the quarter turn, at most five numbers); boxes outside the region dropped; the alignment a validated, reported value | S, cloud | B1, L14 |
| B3 | Done (#107, 2026-11-25), reviewed in three independent rounds: `--fixed-hud --layout`, the safety loop untouched and shared, expiry within one 20 ms poll for either layout in the cloud; real output is refused for any layout but the strip before the scope record is consulted, which closed a gap where a strip's record would have admitted another layout; the bridge binary itself has no gate for the layout, so the control stays procedural. Unproven on the Frame: row direction, per-pixel alpha, and the time of a one-megabyte update. The bridge shows the box panel as a second fixed geometry of its real-output mode, with the same observed-frame protocol, expiry, acknowledgements and hide; tested on the fake runtime | M, cloud, native | B1 |
| B4 | Built (#126, #129, reviewed; nothing run on a Frame; its notice approved by the owner on 2026-11-30; its device step's pass conditions accepted by the owner on 2026-12-02, "Yes, accept them (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07): (1) the targets' report says the run was complete: every scheduled update presented, every pause blank within its bound, a clean bridge end; (2) the camera run beside it ends recognized with a clean helper end and the headset-off watch never lost; (3) the wearer answers Yes to "Did you hold the bottle inside each box, filling it from top to bottom?"; (4) passthrough unchanged through the watch; (5) the solver's result is solved, usable for staging first boxes; a caution (worst-case landing error larger than the bottle on an axis) is reported to the owner and does not fail the step; (6) otherwise B4 is repeated under a new approval; no gate changes); its procedure is the headset window's, one Start for the targets and their camera run with the presence watch armed (#142; the two-terminal form is the earlier form, kept in the guide), restated on 2026-11-28 by the owner's choice of design ("Yes go with B"): the alignment is found by matching, not by nudging a live box. The headset shows a plain target box, not derived from the camera, at five known places of the panel in turn (centre, left, right, up, down; `camera_hud --synthetic-targets` under its own one-run record); the wearer holds the bottle inside it, nearer or farther until it just fills the box from top to bottom; a camera run without display beside it (`camera_guide --script targets`) records where the bottle is in the camera's picture; an offline solver computes the alignment's numbers and the panel's footprint in the picture from the two reports. Nothing camera-derived is displayed in the step, so it comes before the first boxes (L-D4) and after the canary (L-D2), on which it depends: if the camera saw the display the targets could confuse recognition. The numbers are saved on the Frame and reported as format metadata, and bound in the scope records of the runs after it (the owner, 2026-11-24). The earlier wording, kept for the record: the wearer sets the alignment in a guided, displayed run with the bottle held still. Why not that: it shows camera-derived boxes while they are still wrong, needs new controls in the headset or many separately approved runs, and changing the numbers during a run would reopen the record's binding of them. A device step of two runs side by side, each its own approval | M, cloud and decision | B2, B3, B5, L-D1, L-D2 |
| B5 | Part 1 done (#111, 2026-11-25), reviewed by five independent reviewers and accepted by the owner ("Yes, accept the edit (Recommended)"): the scope record (schema 2) binds the layout by id and digest, the region, the rotation, the alignment and whether the presence watch is required; the one permission site reads the scope once and admits real output only when record, request and client name the same layout and every bound field matches; a mismatch leaves the record unspent; the stopgap is removed; the manifest (schema 4) pins the watcher and each layout's digest. `gates.py` unchanged. Part 2a done (#114, 2026-11-25), reviewed by two independent reviewers, no blocker: `CameraHudStage` and `camera_hud` take the layout, the region, the rotation and the alignment (`--layout --region --rotation --alignment`); the stage's view is read-only and is what the permission sites compare; a detection whose box is not a valid box in the detector's input is dropped and counted before any mapping, on both layouts; `--validate` runs the panel through the fake path; the report gains the `view`, `boxes` and `steps_ms` blocks; the box panel's notice is pinned sentence for sentence as the owner accepted it. The whole-frame unturned strip is unchanged. With `--rotation` the strip's arrows stay in the unturned frame unless the paired `--orientation` is given; the panel applies the rotation. Part 2b done (#116, 2026-11-26), independently reviewed, no blocker, the review's items fixed: `camera_hud --camera` always holds the presence watch on the watcher the manifest pins, for both layouts, with no option that turns it off; a watch that cannot be armed ends the run with nothing launched (`presence_watch_not_armed`), the standby signal ends it `presence_ended` with the display taken down at once, a lost watch ends it `presence_watch_lost`; the stage takes only an unused watch of the exact type and requires it armed with a running watcher; a camera display record that does not require the watch is refused by name (`scope_presence_watch_required`) by the writer, the staging tool, the record check and the run's request; `--synthetic-boxes` shows the orientation scene on the panel with no camera, detector or watch; the export notice's one clause is changed (camera contract digest `9ff5ff5f…3196`; the helper is rebuilt before its next use on a checkout that has the change); the guide has the panel's staging and run commands. Owner decisions of 2026-11-25 in it: the record is verified and used up before the watch is armed, so a run whose watch cannot be armed has spent its record (accepted for now; the guide says to start only with the headset worn and awake); the synthetic boxes' notice accepted with its third sentence made clearer. Unproven on the Frame: everything on this path, including whether SteamVR accepts the watcher beside the bridge's overlay application. What part 1 was given to carry from #107: the permission site must compare the record's layout with the client's (`layout_output_permitted` is a stopgap that admits the strip only); `camera_hud` must treat `fixed_hud_layout_not_approved` as a refusal; `SyntheticRows.run` must withdraw on a refused start; the static scans that prove nothing else selects the panel have known blind spots (aliased subclasses that do not name the client, keyword writes of `_layout`, re-exports by annotated or tuple assignment) and are replaced by the binding. `camera_hud` takes the layout; the scope record and the manifest bind the layout and the alignment; L17 (the region and the presence watch on the displayed path) lands on this | M, cloud | B2, B3, L17 |
| B6 | Done (2026-11-26, this change): rows G8 to G10 and steps L-D2 to L-D5 restated for the box panel with the owner's numbers, four answers of 2026-11-26 recorded in the [scope document](poc-scope-2026-12-24.md); L13's lift names the box geometry | S, docs and decision | L-D1b, B1 to B5 |
| B6a | Done (#119, 2026-11-26), built by a coder on Opus and read, probed and tested by the coordinator without a separate reviewer (the display path is reviewed again as a whole under L12): the still panel driver (`sightcircuit/hud/still_panel.py`, the canary's picture) takes the contract's layout ids with `--layout`. The strip stays the default and is byte for byte what it was; on the box panel the picture is letterboxed into 512 x 512 with transparent bars and is opaque where it is (512 x 339 for the default seed image), at the placement the contract gives the box panel. Unproven on the Frame | S, cloud | B1 |

Later, for Level 2 and not in this lane: the pose history, then placement in
tracking space.

**Proposed acceptance for Level 1** (G10 restated; proposals until B6, by
the owner's answer 7; accepted as proposed on 2026-11-26, and the rows now
state it): the bottle, held within 1 m in the region of view, boxed and named
for at least 90% of a contiguous 60 s with no gap over 2 s; with the head
still, the wearer answers at each of five cued positions (centre, left,
right, up, down) whether the box is on the bottle, touching it or off it,
and the result is on at the centre and on or touching at the other four; the
box gone within the expiry when the bottle leaves view and on headset
removal; capture-to-display p95 at most 400 ms; the passthrough behind the
panel unchanged. No claim is made during head turns.

**Risks.** G8 is unproven: if the camera does see what the headset displays,
boxes over the scene would feed back into detection and the strip's reasoning
returns. A panel over the centre of view sits where the wearer looks, so it
is outlines only and runs stay attended and bounded. Boxes make a wrong label
more visible than a name in a strip does, and [E100](../evidence/e100.md) holds
a false animal label at a confidence of 1.0. At 5 frames a second a box
moves in steps.

**The owner's answers (2026-11-24).**

1. Goal: boxes and names over the scene replace the edge strip as this
   phase's product. "Yes, boxes are the goal (Recommended)".
2. The strip: the remaining displayed steps are retargeted to the box panel.
   "Yes, retarget to boxes (Recommended)".
3. First claim: Level 1, the box on the object while the head is still, with
   Level 2 next. "Yes, still-head first (Recommended)".
4. Calibration data stays unused. "Yes, keep it unused (Recommended)".
5. Consent: boxes and names may be shown to the wearer over the scene in
   attended bounded runs, with nothing more saved than today, and the
   passthrough rule's exception for the tile extends to the box panel (only a
   change in the passthrough image itself counts). "Yes, allow boxes
   (Recommended)".
6. The alignment's numbers, which are ours and set by the wearer, not the
   SDK's calibration, may be saved on the Frame and published as format
   metadata. "Yes, save and publish (Recommended)".
7. The acceptance numbers are settled when the work order's rows are restated
   (B6), after L-D1b has shown the region. "Settle them later (Recommended)".

### Engineering assessment work order (lane T, adopted 2026-12-03)

Five improvements from the engineering assessment of 2026-12-02 ([dated
record](2026-12-02-engineering-assessment.md), merged in #155). The
coordinator listed the assessment's items 1, 3, 4, 5 and 6 and gave an order
(5 first, then 1, then 3, 4 and 6); the owner answered, in the coordinator's
session on 2026-12-03: "Do all of them in your prio". The
assessment's item 7 was done in #156; its item 2 goes into the evidence
write-up. Cloud items only: none touches a gate, a notice, a contract or a
device procedure, and none changes the teardown check's pinned commit. One
reviewed pull request each, in this order, each from the then-current main,
each checked independently and run on ARM64 on demand before it is merged.

| Item | Work (the assessment's item) | Depends on | Status |
| --- | --- | --- | --- |
| T1 | Publish per-module timings from both budgeted CI runs as artifacts, also when a run fails or goes over budget, with a documented way to compare two runs (item 5) | none | Done in the cloud (#158, merged 2026-12-03) |
| T2 | One current account of the system in the README and the architecture overview, as blocks the status generator writes and checks (item 1) | none | Done in the cloud (#159) |
| T3 | The minimal decoder contract as its own parallel CI job on the no-skip runner, with nothing dropped from the suite (item 3) | T1 merged (same workflow files) | Done in the cloud (#160) |
| T4 | Table-test the HUD report decisions, keeping one full-path success, one full-path failure and the real-time tests (item 4) | none | Done in the cloud (#161) |
| T5 | Fewer work-order updates that trigger the full suite: a proposal first, as a draft pull request, before any content moves (item 6) | T1 merged (same workflow files) | Done in the cloud (#162) |

### Implementation and evidence reconciliation

The checkout already contains packages A–H, the mirror session tokens and
neutral fill, and observer token recording. The November 6 merges also contain
bridge lifecycle/context-sensor/prediction work (#22), supervisor cancellation
fixes (#24), and observer scene statistics/file analysis (#25). Do not redo
those tasks from the archived handoffs. Their code being present does not
supply device acceptance or fill missing evidence records.

[SightCircuit PR #1](https://github.com/moral-kombat/SightCircuit/pull/1) has
merged the E79–E84 records carried over from the former repository. They establish
G2 closure by recovery rehearsal, the E61 file-only re-run, the catch-up session
and chair decision, the guarded setup installation, the failed G3 precondition,
and the November 6 cloud review. Installation in [E82](../evidence/e082.md) is not
a Frame run of the task runner or a live test of the guard's enforcement.
The old “pending PR #23” handoff no longer describes these committed records.

SightCircuit PRs [#2](https://github.com/moral-kombat/SightCircuit/pull/2)
(agent runner, guard and installer follow-ups) and
[#3](https://github.com/moral-kombat/SightCircuit/pull/3) (package O3, the
observer scene precondition) merged on 2026-11-07. Their code is cloud-checked
only; none of it has run on the Frame. The native tracking reporter remains on
`work/native-tracking-reporter-unintegrated`, awaiting integration and review as
detailed in the
[November 7 handoff](coder-handoff-2026-11-07.md#item-3-the-native-tracking-reporter-carried-over-unfinished).

The native tracking reporter remains absent from this checkout. Observer
budget changes still require the scene evidence described in the
[observation reference](hud-observation-2026-12-24.md#observer-scene-precondition-2026-11-04).
These existing follow-ups do not change the acceptance order.

### Offline review follow-ups

The November 6 review left the following work, in its recorded order. The
[full review notes](coder-handoff-2026-11-07.md#ship-pipeline-follow-ups-2026-11-06)
preserve exact findings and limits; [E84](../evidence/e084.md) records what merged.

1. Capture supervisor: simultaneous pending SIGINT/SIGTERM cleanup, replay of a
   default signal disposition, and duplicated signal/mask handling remain open
   on the paused provider track.
2. Bridge: the six-second connection budget needs its listed device check;
   geometry clipping and sampler-bound checks have simplification follow-ups.
3. Observer: review scene-budget validation, repeated contour work and reporting
   cleanup with the pending scene-precondition work; a new device attempt needs
   the reviewed change and a new approval.
4. Agent runner: consolidate the signal hold/start/resume protocol through its
   own review. The former #27 is now open SightCircuit PR #2, not merged code.
5. CI: investigate the load-dependent cancellation test failure; do not suppress
   it as a substitute for fixing the race.

These five map onto the work order below: 1 to B6, 2 to A3 and E1, 3 to A3 and
A5, 4 to B4, 5 to B1 and B3.


### Architecture plan work order (2026-11-07)

The [architecture decisions](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)
produce five lanes (A, B, C, P and E; the letter D is kept for the decisions);
lane F, the fallback build, opened on 2026-11-08 at the D2 exit; lane S, the
SDK camera-input lane, opened cloud-only the same night (the letter G is the
gates').
Sizes are S, M or L. "Device" marks a step that runs on the
Frame and needs the owner's approval for that specific run; a historical
approval does not carry over. Items without a dependency can start now, in
parallel coder sessions. The acceptance order of the gates is unchanged.

**Lane A, the HUD path (critical path).**

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| A1 | Record the decisions, the planned structure and this work order | S | none (this change) |
| A2 | File-only still analysis of the planned view with `--analyze-still`, recorded as an evidence entry | S, device | approval |
| A3 | Pre-attempt offline review of the stops before a marker: the bridge's connect budget against the marker's ready wait, the incomplete-marker tolerance, the `--record-session-tokens` choice | M | none |
| A4 | G3 attempt on a checkout containing package O3, with a manifest pinning that checkout | S, device | A2, A3, approval |
| A5 | Only if A4 stops at the precondition: schema-3 scene limits from the run's recorded statistics, with the documentation table and boundary tests, then at most one more attempt | S to M, then device | A4 |
| A6 | Calibration record version 2 carrying the mirror's native format metadata. Retired (2026-11-16): it served the mirror mask, which the camera route does not use | M, retired | none |
| A7 | Superseded on 2026-11-08 by the fallback (D2 exit, [E90](../evidence/e090.md)): diagnostic gate table, scope record and call-site changes for the mask path; not started | M | superseded |
| A8 | Superseded with A7 (mask path) | M | superseded |
| A9 | Tracking reporter integration behind its flag (a D1 diagnostic, not on the fallback's path; deferred, not superseded). Retired (2026-11-16): it existed for the mapping's tracking tokens, and the camera route has no mapping | L, retired | none |
| A10 | Superseded with A7; the 60-second run is F7 on the fallback path | M | superseded |
| A11 | Fallback design document and bridge event contract (time-multiplexed exclusion); done (#16). The build is lane F below, opened on 2026-11-08 when the D2 budget was exhausted | S, done | none |

**Lane B, lifecycle and tests.**

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| B1 | Flake diagnostics: print the report on the cancellation assertion and add per-module durations to the no-skip runner | S | none |
| B2 | Normalise the SIGINT disposition for the suite's children; document the runner's inherited-ignore policy | S | none |
| B3 | The supervision primitive in `sightcircuit/runtime`, seeded from the guard, fixing the race | M | B1 |
| B4 | The agent runner adopts it; the agent package becomes its own checkpoint-manifest group | M | B3 |
| B5 | The live pipeline launcher and the mirror launcher adopt it; progress streaming lets `runtime/process.py` retire | M | B3 |
| B6 | The capture supervisor adopts it (paused track, last) | S | B3 |
| B7 | Suite time budget enforced in CI | S | B1 |
| B8 | Agent documentation and installer follow-ups from [E86](../evidence/e086.md): the workspace trust dialog that the Phase 2 enforcement test depends on, in `docs/guides/frame-sessions.md`; the installer summary reporting its own channel default instead of the installed setting | S | none |
| B9 | The held-signal flake of `test_supervision` (checks run 90 on #29 and, found by the coder, run 93 on main at `1889e56`): reproduced at 1 in 1600 under CPU stress, root-caused to the worker's stop handler calling `Event.set()` on the main thread, fixed by a stop relay thread woken through the process's wakeup descriptor (#40, 2026-11-08); two deterministic tests fail on main and pass after; `tests/stress_supervision.py` re-runs the loop. The "race fixed" call is met: the ARM64 run on main at `b4cb2d4` passed on 2026-11-08 | S to M, done | B3 |
| B10 | Phase 2 guard-enforcement test scope for the agent runner. Done (#42, 2026-11-08): [the guide](../guides/agent-enforcement-test.md) with the trust precondition, the 95-case matrix over every refusal class and every Tier B and C id, refusals observed from the hook, the saved verbose session transcript and the run directory, the counts-only reports, and `sightcircuit-agent-enforcement-check` (the twelfth command) driving the real guard offline. The device run is a separate approval; the guard stays at version 4 | S, done | B8 |

**Lane C, detector evaluation.**

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| C1 | One named POC threshold constant and one named live-budget constant; commands import them | S | the owner's budget number |
| C2 | A test that `evaluation/local/` stays ignored | S | none |
| C3 | Box entry in the session manifest helper, with documentation | S | none |
| C4 | Per-label box recall and a basename-only input path in the report | S | C3 |
| C3b | A Qt box-annotation tool that writes the manifest's objects entries, so the owner can draw the boxes on the Frame desktop | S to M | C3 |
| C5 | The representative evaluation session: at least twenty boxed chair stills, scored file-only, plus one `mirror_recognize` run per detector for inference p95. Part one on 2026-11-08: six lamps-on stills, presence-only, paused by the owner ([E93](../evidence/e093.md)); resumes under the same approval with the lamps-off stills, the boxing and the timing runs | M, device, in progress | C1 to C4, approval |
| C6 | WP1: a native-resolution colour still of the E61 scene evaluated beside the grey preview | S, device | approval; shares C5's session |
| C7 | Stale script names in E8, E67 and E69 | S | none |
| C8 | The E80 re-run manifest records its input by the pre-move absolute path, so a repeat with `--require-input-digests` fails; make the recorded path relative and document the repeat ([E86](../evidence/e086.md)) | S | none |

**Lane P, packaging.**

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| P0 | Python 3.14 on the Frame after SteamOS 0.5.8: pin review, 3.14 pins behind markers, setup scripts accept 3.12 and 3.14 (added 2026-11-07 when the update removed Python 3.12, [E85](../evidence/e085.md)) | M | none |
| P1 | Hashed locks for the three requirement sets; add the missing `av` pin to the dev set; setup scripts use the locks | M | P0 |
| P2 | Active command bodies move into the package with thin script wrappers and console entry points; validator references and manifest pins follow | M | P1 |
| P3 | A bounded retry with backoff in `sightcircuit/assets.fetch` for transient network errors on the pinned fixture downloads. Done (#45, 2026-11-08): four attempts with 2, 4 and 8 s between them on timeouts, resets, incomplete reads, HTTP 429 and 5xx; a wrong digest is never retried; no partial file is left; constants and the 254 s per-asset bound pinned by `tests/test_assets.py`. Three CI re-runs that day were caused by one release download timing out on the runner | S, done | none |

**Lane E, native bridge.**

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| E1 | Split `tools/overlay_bridge.cpp` into lifecycle, rendering, reporting and sensing units; move the source-text tests and manifest pins. Done (#38, 2026-11-08): one shared header and five translation units, compared offline against the single-file build; the Frame rebuilds the bridge before its next bridge step | L, done | none |

**Lane F, fallback input by time-multiplexed exclusion (opened 2026-11-08).**

Built because the D2 budget is exhausted ([E90](../evidence/e090.md)) and the
owner chose the fallback; the design and costs are in the
[fallback reference](hud-fallback-2026-12-24.md#work-breakdown), which owns the
step definitions. Sizes as there. "Device" steps need the owner's approval for
that run.

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| F1 | Bridge visibility opcode with a cycle number and the timestamped visibility lines (`hide_requested`, `hide_returned`, `overlay_hidden`, the show counterparts, `visibility_event_missing`); header regeneration, rebuild, packet and source-text tests. Done (#41, 2026-11-08): the returned line names the OpenVR call made, every request ends in exactly one terminal line, the 250 ms bound is a cloud default pinned by a test and unmeasured on the Frame; no `overlay_hidden` line has ever been produced (no runtime in the cloud) | M, done | E1 |
| F2 | `OverlayClient` event queue and a cycle API on the sink. Done (#48, 2026-11-08): every visibility line kept by cycle, a pure outcome reading confirmed only by the runtime's event, a derived 320 ms deadline (cloud default, unmeasured on the Frame), `OverlaySink.hide` and `show` failing closed; no runtime event has ever been produced | S, done | F1 |
| F3a | The marker bridge mode accepts the visibility opcode while the marker is displayed and writes the seven lines, so the measurements use the one tile the device is approved to show and the one pattern the mirror can be read for (the coordinator's call, 2026-11-08). Done (#50): a run that receives nothing is the observer's run, measured identical; only the visibility request is accepted on stdin; the bridge must be rebuilt on the Frame before any run that uses it | S, done | F1 |
| F3b | `fallback_measure`, the thirteenth command: the marker bridge in that mode driven for N bounded cycles through the F2 API while the mirror is read at full rate and `locate_copies` tells presence from absence; one report with a section per measurement, counts and nanoseconds only; validate mode, opt-in flags and the checkpoint manifest as the observer has them. Done (#51): margins taken from the bridge's own display deadline, a cycle starts only with room for both requests, a capture failure ends the cycling; [guide](../guides/fallback-measurement.md) | M, done | F3a, F2 |
| F3 | The device measurements themselves: hide-to-absence latency, hidden-event delivery, loopback repeats, show-to-visible; one `fallback_measure` run of 20 s and five cycles would have given four evidence entries. **Cancelled without a run** (owner, 2026-11-16, the camera route): the bound it measures matters only when the mirror carries the tile; the Frame manager withdrew its staging the same day and the E100 to E103 reservation is released | S, device, cancelled | none |
| F4 | Capture window and admission rule in the pipeline, with rejection counters and boundary tests | M, superseded by lane L, retained until R2 | none (owner, 2026-11-16) |
| F5 | The fallback stage: hide, window, infer, show on `_run_latest`; tile rendering without a mask; run reports | M, superseded by lane L (L6, L8), retained until R2 | none |
| F6 | Acceptance rows and gate references for the fallback, a reviewed edit to scope, this work order and `sightcircuit/gates.py` | S, superseded by L3 and L10 | none |
| F7 | Command and operator guide; the 60-second run under the diagnostic tier's scope record | M, then device; superseded by L9, L-D4 and L-D5 | none |
| F8 | Retire or quarantine the dead mask stack and its documentation | M, becomes R2 to R4 | G10 accepted and L13 merged |

Lane A's device steps consume the D2 attempt budget: A4 is the first counted
attempt, A5 the second and last. An attempt counts when the observer judged the
scene (a precondition rejection, or anything after the marker tile appears); a
stop caused by connectivity or preparation never counts, whatever its position
in the run. The [counting rule](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)
and the [operator table](../guides/hud-checkpoint.md) carry the full list.

**Lane S, SDK camera input (opened cloud-only; device steps S4 to S9 ran 2026-11-11 to 15, E95 to E99).**

Opened on 2026-11-08 at night after the owner obtained the Arcturus Vision
Camera Preview SDK ([scope row](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07));
the [dated input review](2026-11-09-arcturus-sdk-input-review.md#migration-plan)
owns the step definitions, the device phases and the owner decisions. The
public headers and the agreement are vendored (#54); the client library is
never committed, fetched or linked in CI, and only the fake backend is built
there. The owner's own session wrote the lane's implementation on branch
`sdk-helper/metadata-probe` (107c893, from `de2523b`), adopted by the owner
over the coder's parallel draft; the coder reviews it, re-authors it onto main
as one PR and fixes what the review finds. Its fake build and 38 tests passed
on the Frame on 2026-11-08 (21:26 to 21:28 EST, a throwaway worktree, no SDK
library, no camera action; the Frame manager's report at the SDK session's
request, with the owner's approval in the Frame manager's session). That run
is a note, not a work-order step and not evidence: nothing on the device
changed and nothing was observed. No gate, pinned file or constant changes in
this lane before the owner's gate classification.

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| S1 | Containment and build: `scripts/build_camera_helper.sh` (`--fake`, `--sdk DIR` outside the work tree, release and header verification, a symbol allow-list per object), the SightCircuit-owned backend interface with no SDK type, the fake backend driving every outcome, the source-text and symbol tests in the dependency-free job. Done (#61, 2026-11-09): the owner's 107c893 re-authored onto main, with SIGPIPE ignored, a named fake-build CI step and the [helper reference](../reference/camera-helper.md); an independent review found no containment violation and two defects to fix before any SDK device run (the time bound under a stalled consumer; fake scenarios missing for some outcomes), assigned as a follow-up PR | M, done | the review's finding 5 |
| S2 | `sightcircuit-camera-helper`, the one binary that links the client library: `--describe` (no connect), `--hello` (connect, handshake and control state, reader off) and `--probe-frames N --max-seconds S` (format metadata, planes, timestamps against host clocks, sequence gaps, standby and control drift; no pixel read, no control change, no exclusive request); typed confirmation, runtime-directory lock, signals held around SDK calls, a watchdog with a prepared final record. Done (#61, 2026-11-09), cloud-checked only; the fake build and tests passed on the Frame on 2026-11-08 (user report, not evidence); its probes have since run on the Frame ([E95](../evidence/e095.md) to [E97](../evidence/e097.md)) | M, done | S1 |
| S3 | The operator procedure for the two probe phases in the device guides: preparation, the passthrough observation as an operator field, the headset-removal sub-step, the G2 recovery procedure ready, the report fields. Done (#57, 2026-11-09): [camera probe guide](../guides/camera-probe.md), written against the helper as it is on the owner's branch; its flag names, bounds and record fields follow the S1/S2 review | S, done | S2 merged |
| S4 | Phase A on the Frame: connect, handshake and control state with the reader never activated; the wearer watches passthrough during the run and for 30 s after | S, device | S3, approval |
| S5 | Phase B on the Frame: the reader active for at most 10 s, metadata for a few frame sets, the passthrough observation repeated with headset removal; answers linear or UBWC, standby behaviour and the passthrough question that holds F4 to F8 | S, device | S4, approval |

On 2026-11-09 (02:40Z) the owner set the goal of a working proof of concept
using the helper: camera frames from the SDK reaching the detectors in a
bounded run without display, the [E48](../evidence/e048.md) pattern on the camera
route. The items below were added for it; S6 and S7 proceed in parallel with
S1 to S3 and depend on no device result (the pixel path's UBWC branch is
unverified until S5 answers linear or UBWC). The later steps of the review's
migration plan (the acquisition module and the replay, identity and frame-set
findings) follow lane F and are not scheduled.

| Item | Work | Size | Depends on |
| --- | --- | --- | --- |
| S6 | The helper's `--export-frames` mode: BGR3 frames to the parent over stdout under the camera export protocol (version 1: `SCCF` packets, a `ready`, `frame` and `end` header vocabulary, bounded sizes), paced at 1 to 10 frames a second for at most 60 s or 600 frames; two pixel paths behind one interface, `cpu_linear` (mmap of linear DMA-BUF planes and a tested YCbCr conversion) and `gpu_convert` (Vulkan import by DRM modifier and conversion, allowed to adapt the frozen capture track's import code); ends on headset removal or standby; never writes a pixel anywhere; the fake backend serves memfd-backed linear frames for the tests. Done (#63, 2026-11-09): independently reviewed; one protocol writer for records and packets; the UBWC import failed on the device as first written ([E98](../evidence/e098.md)) and ran after #75 ([E99](../evidence/e099.md)) | L, done | S1, S2 |
| S7 | The Python side: the camera contract as data with a generated C++ header pinned by a test, a strict export-stream reader producing `Frame`s, a `camera_helper` source launching the helper through the runtime primitive, and `camera_recognize`, the fourteenth command: bounded recognition without display, structured as `mirror_recognize`, at most 30 s and 300 frames, a validate mode against a fake producer, labels, boxes and timings in the report and never pixels; a guide. Done (#62, 2026-11-09): independently reviewed; cloud-checked against the fake producer; it has since run against the helper and the camera on the Frame ([E99](../evidence/e099.md)) | M, done | none (tests use a fake producer) |
| S8 | Pixel path on the Frame without saving: `--export-frames` into the reader's validate path, counts and timings only, the passthrough observation as in S5. Done (E98, then E99, 2026-11-13 to 15): the first check failed at the GPU import; after #75 the check passed with 10 frames processed | S, device, done | S5, S6, S7, approval |
| S9 | Bounded camera recognition on the Frame: one `camera_recognize` run of at most 30 s on the chair scene, no display, counts, labels, boxes and timings in the report; the proof of concept the owner asked for. Done ([E99](../evidence/e099.md), 2026-11-15): 100 frames from the left camera through the GPU YCbCr-sampler import to MobileNet-SSD, labels and boxes reported, inference p95 39.3 ms, passthrough unchanged; the proof of concept | S, device, done | S8, approval |

Evidence identifiers for S4 to S9 were allocated when each ran (the E100 to
E103 reservation for F3 was released on 2026-11-16). Phase A ran on 2026-11-11 ([E95](../evidence/e095.md)):
the pinned SDK verified, the linked helper built and passed its tests on the
Frame, and its single connect ended `provider_unreachable` because the camera
service is absent until Camera Switch is reinstalled from Arcturus Vision
Camera's feedback branch; passthrough unchanged. The second Phase A run, after the owner moved
Arcturus Vision Camera to the feedback branch and reinstalled Camera Switch,
connected on 2026-11-13 ([E96](../evidence/e096.md)): handshake, two cameras,
the control state read (60 frames a second, 8-bit, sRGB, BT.709, BT.601), the
reader never on, passthrough unchanged. Phase B ran the same day ([E97](../evidence/e097.md)): the reader delivered
NV12 UBWC frame metadata (modifier `0x0500000000000001`, 2464 by 2464, 60
sets a second) with passthrough unchanged, so pixel steps take the
`gpu_convert` path; standby on headset removal is still untested. The pixel-path check (S8)
followed ([E98](../evidence/e098.md)): the command, the supervised launch, the
export stream and the clean stop all worked against the real service, and the
first GPU import of the UBWC buffer was refused by the Turnip driver
(`VK_ERROR_FORMAT_NOT_SUPPORTED` at the image-format query), so no frame
reached the detector and S9 was not run; the import fix is cloud work and a
new run is a new approval. After the import fix (#75), the proof of concept
ran on 2026-11-15 ([E99](../evidence/e099.md)): SDK camera frames reached the
detector in a bounded run without display, with passthrough unchanged. The
merged chain ran end to end in the cloud against the fake backend on
2026-11-09 ([E94](../evidence/e094.md)): twenty synthetic frames exported by the
helper, confirmed on a terminal, read, recognised and reported without a
pixel; a fit check, not a device result.

#### Progress (2026-11-07, evening)

Merged on main, cloud-checked only, none run on the Frame: A1 (#5), A3 (#10),
A6 (#11), B1 and B2 (#9), B3 (#12; its ARM64 run on main, run 16 at `e4019a4`, is green, which completes the "race fixed" acceptance), C1 to C4
(#8), P0 (#7). Evidence E85 (the SteamOS 0.5.8 update and the Python 3.12
removal) and E86 (the installer run and the guard version 4 disclosure) are
recorded. The installer step that the plan listed as a separate approval
turned out to be none: guard version 4 became active with the pull to
`45771fe`, and the installer run at `6e648c7` wrote nothing under `.claude/`
([E86](../evidence/e086.md)). The replay environment was rebuilt on the Frame
under Python 3.14 at `544cf34` ([E87](../evidence/e087.md)) and A2 ran on the
chair still: the O3 precondition is predicted to pass on all five limits, with
about a tenth of the frame near saturation under the lamps
([E88](../evidence/e088.md)). A4 ran on `6f44260` with the lamps off: the marker
tile appeared in the mirror for the first time, its whole pattern matched, and
the corner tags did not decode at about 0.86 of native size, so the attempt
was rejected and counts as the first of two ([E89](../evidence/e089.md)). The
owner accepted that evening that the marker or decode change is the one
reviewed change the budget allows before the last attempt
([D2 refinement](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). A5 ran on
`1889e56` late on November 8 with the lamps off: the decode worked, one
complete copy at 0.885 of native passed every check and was accepted as the
first marker sample on the Frame, and the next read 0.2 s later found the copy
about 45 px to the right while the wearer turned, so the run was rejected on
the 8 px sampled-drift limit. The marker appeared, so the attempt counts as the
second and last of the D2 budget; the exit rule is reached
([E90](../evidence/e090.md)). The owner
also launched the Arcturus app at 18:36 EST that evening, which the baseline
recorded as the first run since October 26; recorded here for the G2 timeline,
not as evidence. Also merged since: B4 (#19), B7 (#18), B8 (#17), P1 (#15), P2
(#22), A11 (#16). Merged on 2026-11-08 (UTC): A3b (#23, the manifest's
SteamVR package reader), B5 (#27, the launchers on the primitive and
`runtime/process.py` retired), B6 (#28, the capture supervisor's record-and-poll
policy under the unchanged quarantine rule), C7 and C8 (#31), C3b (#30, the
box-annotation window the C5 session needs; exercised offscreen only), the C8
follow-up (#33), and A5 (#29, main `0233b12`: the stage-two decode at the
mirror's scale, the one reviewed change allowed before the last budgeted G3
attempt; cloud-checked only, nothing run on the Frame). Lanes B and P are
complete. The last budgeted G3 attempt ran ([E90](../evidence/e090.md)): the
decode passed and the run rejected on marker movement; the D2 exit rule is
reached and the owner chose the fallback ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)).
E1 (#38), F1 (#41), F2 (#48), F3a (#50), F3b (#51), B9 (#40), B10 (#42) and
P3 (#45) merged on 2026-11-08; lanes B and P are complete and lane F's cloud
work up to the device measurements is done. Open, all waiting on the owner: F3
(device, approval, with the first bridge rebuild since E1), C5 with C6
(begun, six stills, [E93](../evidence/e093.md); resumes on the owner's word). The
Phase 2 enforcement run is done ([E92](../evidence/e092.md)). After F3: F4 to F8, held until the SDK
lane's Phase B probe (S5) answers the passthrough question (owner decision,
2026-11-08). Lane S opened cloud-only that night; the owner's implementation
(branch `sdk-helper/metadata-probe`, 107c893) was adopted over the coder's
draft and awaits its review and PR. A9 deferred; A7, A8 and A10 superseded. The Frame's built bridge predates E1 and F1 and is rebuilt only
when a device step needs it (F3), under that step's approval. The council's
hypothesis for the cancellation race was wrong; the recorded cause is the
readiness probe firing on the worker before it had exec'd
([checks reference](../reference/development-checks.md)). The held-signal flake
seen in #29's first replay run (checks run 90) and on main at `1889e56` (run
93) was reproduced under CPU stress, root-caused and fixed in B9 (#40):
the worker's stop event is now set by a relay thread, never by the signal
handler on the main thread ([checks reference](../reference/development-checks.md#held-signal-flake-root-cause-2026-11-08)).

### Decisions still needed from the owner

- Whether the fallback's tile keeps the arrows, which depend on the capture
  layout, or shows names only; decided when F5 is specified (the capture-layout
  and 300-second mapping-lifetime questions of the mask path lapsed with the
  fallback decision).
- The Phase 2 guard-enforcement run happened on 2026-11-08 and passed with
  reduced coverage ([E92](../evidence/e092.md)): the guide is revised for what
  the device showed (no Glob tool in print mode; a deny-rule Read refused
  before the hook). A second run with the revised set is a new approval,
  not scheduled.
- Decided 2026-11-08: the fallback (D2 as written; [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)),
  C5 with C6 approved (begun, E93), the Phase 2
  test scheduled and run ([E92](../evidence/e092.md)). Next device approvals,
  each separate: the owner's resumption of the C5/C6 sitting (approved and
  confirmed; part one is E93), the F3 measurement run (staged, not approved,
  with the bridge rebuild; E100 to E103). Superseded on 2026-11-16: F3 is
  cancelled and C5/C6 is on hold, as the entry of that date says.
- Decided 2026-11-08, night: the SDK camera-input lane is open, cloud-only
  (the review's decision 1); F4 to F8 are held until S5 answers the
  passthrough question; the owner's helper branch is the lane's code.
- Decided 2026-11-09 (02:45Z), from the [review's list](2026-11-09-arcturus-sdk-input-review.md#owner-decisions-in-priority-order)
  and recorded in [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07):
  the passthrough rule (each phase approved separately; any wearer-visible
  passthrough change during a probe or in the 30 s after it is a disturbance,
  and one disturbance stops the SDK track until the owner reopens it); the
  gate classification (the no-pixel probe modes and bounded camera recognition
  without display are confirmed uses outside the live-input gate, the E48
  pattern; every gate stays closed); the frozen capture track's import code
  may be adapted into the SDK helper where it helps, the track itself staying
  paused; consent (counts, labels, boxes, timings and format metadata may be
  saved locally and published; no pixels, stills, previews or calibration data
  anywhere; the red LED untouched). Still open, none blocking S1 to S9: the
  presence source for the agreement's section 3.2 (operator-attended bounded
  runs are the interim), whether Arcturus-app rehearsal recordings count as
  Camera Data, the long-term status of the private camera routes and mirror
  input, and the toolchain beyond the host compiler the build script uses.
  Next device approvals on this lane, each separate, after the S1 to S3 PRs
  merge: S4, then S5, then S8, then S9.
- Decided 2026-11-16: the [camera display work order](#camera-display-work-order-adopted-2026-11-16)
  is adopted with all fifteen answers (scope row of that date): the SDK camera
  becomes the display's input, display to the wearer is allowed in attended
  bounded runs, one record per displayed step, F3 cancelled and E100 to E103
  released (lane R's R0 records it in this page), and the bottle replaces the
  chair as the object. Next device approvals on that lane, each separate:
  L-D1, then L-D2, then L-D3 to L-D5 after their cloud items.
- Decided 2026-11-24: the [box display scope change](#box-display-scope-change-adopted-2026-11-24)
  is adopted with all seven answers (scope row of that date): boxes and names
  over the scene are this phase's product, as a head-fixed panel accurate
  while the head is still; the displayed steps L-D2 to L-D5 are retargeted
  to it; calibration data stays unused; the alignment's numbers may be saved
  and published. Still to settle, with B6: the box display's acceptance
  numbers.
- The Frame rebooted into SteamOS 0.5.8 ([E85](../evidence/e085.md)); a Frame
  manager session exists and the "Frame update check" scheduled task was
  rebound to it on 2026-11-07, with the old task left disabled as a record.

## Edge HUD acceptance gates

A gate passes only on its required evidence. Offline tests, ARM64 CI and a
successful process exit are not headset acceptance. A failed device run remains
recorded; investigate it before proposing a changed run.

Since 2026-11-16 the live display's input is the left SDK camera
([work order](#camera-display-work-order-adopted-2026-11-16)). G1 to G6 are
the mirror route's rows: they keep their numbers and their recorded state, G2
carries over closed, and G3 to G6 have no further device work. G7 to G10 are
the camera route's rows; each is accepted only on a headset report recorded
as a numbered evidence entry, distinct from cloud checks and CI results.

| Gate | Required evidence | Accepted state in this checkout |
| --- | --- | --- |
| G1. synthetic mask and expiry | Native full-footprint masking, margins/eye union, changed-context rejection and independent stale expiry | Passes offline; [E69](../evidence/e069.md), [E74](../evidence/e074.md), [E78](../evidence/e078.md) |
| G2. lifecycle and cleanup | Explained software termination, truthful cleanup reports, and physical recovery evidence; the accepted alternative permits an owner-rehearsed recovery procedure when the cause remains unknown | **Closed November 3, 2026**, on the owner’s confirmation after rehearsal; [E79](../evidence/e079.md). The green-input cause remains unknown, and the clean rehearsal does not prove the procedure cures green input |
| G3. mapping observed on Frame | Bounded marker/observer report ending `observed_unqualified`, with clean cleanup and normal passthrough confirmed | Open. V4 was rejected; the November 3 attempt stopped at `observer_contour_budget` before any marker was shown ([E83](../evidence/e083.md)); the November 7 attempt passed the precondition, showed the marker and matched its whole pattern, then rejected on the tag decode at the mirror's scale ([E89](../evidence/e089.md)); the November 8 attempt, after the reviewed decode change, accepted one complete decoded copy at 0.885 of native and then rejected on marker movement of about 45 px between two reads 0.2 s apart while the wearer turned, against the 8 px sampled-drift limit ([E90](../evidence/e090.md)). The D2 budget is exhausted; the exit rule is reached and the owner's decision is pending |
| G4. mapping qualified | Reviewed evidence for eye composition, all HUD copies, conservative margins, operating limits and exact context | Proposed method; device qualification pending |
| G5. feedback exclusion and physical expiry | HUD visible during head motion with no detections from its footprint; independently observed expiry within the declared bound | Not run in committed evidence |
| G6. combined live HUD | The [60-second POC acceptance](poc-scope-2026-12-24.md#acceptance), with the report fields below | Not run. The POC object is chair; the 400-frame replay panel continued updating on the tested device/runtime, but that is not combined live acceptance; [E81](../evidence/e081.md). Mirror route: superseded by G10 |
| G7. presence stop and coverage (camera) | Step L-D1, no display of camera results: a bounded recognition run through the guided window ends by itself, `presence_ended` with reason `standby` from the armed presence watch or `headset_removed` or `standby` from the helper, at most 10 s after the wearer's "I am taking it off now" click (made just before the headset comes off, with about 17 s of the run left, so a run that only ends on its bound fails; a click made after SteamVR's signal is not a removal); the helper's end record at most 1.0 s after SteamVR's signal with at most 5 frames received after it; the watch armed and not lost; the bottle, within 1 m, detected in at least 80% of the in-view 1-second windows; inference and processing p95 at most 200 ms; passthrough unchanged during the run and for 30 s after the headset is back on | Met on 2026-11-28 by the removal run ([E106](../evidence/e106.md), a device report) and accepted by the owner that day ("Yes, G7 is met (Recommended)"): `presence_ended` with `standby` from the armed watch, the signal 7.8 s after the click, the helper's end 19.6 ms and 0 frames after the signal, the watch not lost, the bottle in 11 of 13 windows (0.846), p95 35.2 and 43.1 ms, passthrough unchanged. Recorded with it as unproven: detection at a true 1 m (the far hold was about arm's length) and the presence stop on the displayed path. No gate opens by this row alone. Before it: the positions run of that day ([E105](../evidence/e105.md)) settled the camera's turn at 90 and showed the first region off the wearer's centre, so the removal run used the region moved to the centre hold (`0.30,0.43,0.80,0.93`). The scan of 2026-11-24 ([E103](../evidence/e103.md)) found the bottle once the image was turned a quarter turn, and the watcher received SteamVR's standby event alone ([E101](../evidence/e101.md)); neither is a G7 run. Not met on the first run ([E100](../evidence/e100.md), 2026-11-19, a device report): the guided window worked and passthrough was unchanged, but the bottle was detected in none of 150 frames, and the run ended on its frame bound 13.3 s after the click, not on a presence stop (SteamVR logged standby 7.0 s after the click and frames kept arriving for the 6.3 s left). L14 and L16 come before a re-run, which is a new approval; the timing was restated on 2026-11-20 with L16 (the owner: "Yes, accept it (Recommended)"), replacing the frame-gap stop's "at most 3.0 s after the last frame the helper received"; the 1.0 s and 5 frames are first estimates to be brought back if the Frame's helper needs longer to stop. Before it, the proof of concept ([E99](../evidence/e099.md)) did not exercise removal and did not detect the bottle at distance. The limits were revised by the owner on 2026-11-19 ("Yes, accept them (Recommended)"): the first wording timed the stop from a key press made once the headset was off, which a wearer without a keyboard could not give |
| G8. coexistence and no feedback (camera) | Restated for the box panel (owner, 2026-11-26, item B6: "Yes, full panel size, seated (Recommended)"). Step L-D2: with the bridge showing a public seed image of horses at the box panel's position and size (0.9 m wide at 0.75 m in the middle of the view, about 62 degrees wide, opaque; the wearer seated), updated at 5 Hz for at least 120 s (at least 600 acknowledged updates, no freeze; "no freeze" (the panel's own picture) is judged in the picture report by `updates.acknowledged_presented` at least 600, `updates.acknowledged_refused` 0 and `updates.unacknowledged` 0, and the wearer's Yes to the window's question "Was the picture of horses solid, hiding the room behind it?" (`final_answers.picture_solid` in the report's window block); updates the sender replaced (`updates.replaced`) are allowed within that margin and reported with the result, beside `updates.requested`, the scheduled count (650 for the documented 130 s run) (the owner, 2026-12-03, asked "Asked again, corrected: the canary's "no freeze" is about the panel's own picture (horses, 5 updates a second), not the passthrough, which stays a separate condition. The 130 s run schedules 650 updates and the row asks for at least 600. How should "no freeze" be judged?", answered "At least 600 of 650 (Recommended)": "At least 600 updates presented, none refused or unacknowledged by the bridge, and the wearer's Yes to "Was the picture of horses solid, hiding the room behind it?". A few late updates the sender replaced are allowed; that margin is why the run is 130 s. No code change."). The picture report's `complete` and the command's exit code are stricter than this reading (every scheduled update presented and none replaced): a canary run with some updates replaced but at least 600 presented and none refused or unacknowledged reports `complete: false` and exits 1, which alone does not fail "no freeze"; both are reported with the result. `complete: false` can also signal an unclean bridge end, which fails the row's "both cleanups clean", or a run that did not end on its bound, which the counts above judge; the canary by window takes no stops, so no stop can make it false), one bounded camera run without display (`camera_guide`'s worker beside the picture in the headset window, which runs `camera_recognize`'s recognition) reports no `horse` while only the panel shows it and at least one `horse` when the same picture is put in the cameras' view (the positive control: by the owner's decisions of 2026-12-06 shown on a fixed monitor that shows only that picture from another device, black until the wearer's presses at the window's second cue ([scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)), in place of a printed copy held in view); camera inference p95 at most 200 ms with the bridge running; both cleanups clean; passthrough unchanged around the picture; no screen showing the Frame's output in the cameras' view | Not run. That the camera images the room before compositing is the 2026-11-09 review's statement, not device evidence; a pass holds for the scene and panel tested. The still panel driver can show the box panel's geometry since #119 (B6a), in cloud checks only |
| G9. real-output expiry and soak | Restated for the box panel (owner, 2026-11-26, item B6: "Yes, accept them (Recommended)"). It counts only on the box panel: a run on the strip does not count for it (the owner, 2026-12-02, [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). Step L-D3, no camera: the synthetic boxes (`camera_hud --synthetic-boxes`) through the `--fixed-hud` bridge on the box panel at 5 Hz for at least 75 s (at least 375 acknowledged updates at 512x512); the wearer confirms that the largest box is at the top left and wider than tall (the panel is the right way up), that the room is visible between the boxes (the panel is see-through), and that the centre's counter advances after the first stop; at each of three stops a `frame_expired` record whose hide was called within one 20 ms poll of the deadline (1,000 ms after the last frame's observation) and whose `hide_returned_ns` is within 250 ms after the deadline, `hide_ok` true and the runtime reporting the panel not visible, and the wearer sees the panel gone; nothing displayed past its deadline; cleanup clean; passthrough and tracking normal during the run and for the watch after the run (10 s since 2026-11-28, 30 s on the first run of each displayed step; the next run of each displayed step, the synthetic boxes L-D3 and the first boxes L-D4 included, keeps 30 s once more and later runs of a step take 10 s after a clean run of it: the owner, 2026-12-02, [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)) | Run twice, neither accepted; the second is not counted. Step L-D3 ran in the first acceptance sitting on 2026-12-12 ([E116](../evidence/e116.md), a device report), from the headset window under its own one-run record at 779f0e7; by the Frame manager's relayed report: 405 of 405 updates acknowledged and presented at 512x512 over 90 s; at each of three stops a `frame_expired` record with the hide called within the poll and returned 11.7, 11.1 and 10.9 ms after the deadline, `hide_ok` true and the withdrawal settled within the allowance by the runtime's reading (`settled_by` `api_reading`; the reading taken at once after each hide still said visible, `api_visible_after_hide` true, which the card sends and does not judge); the wearer's four answers yes, the panel blank in each pause among them; cleanup clean; passthrough and tracking normal by the wearer's answers through the 30 s watch. That reading was made for the sitting's stop rule only: whether the row is met is the owner's to accept with the sitting's record (route step 7 of [stable version 1](#stable-version-1)), and L-D3 ran again in the second sitting on 2026-12-20 ([E117](../evidence/e117.md), a device report), after the 10-second camera check: by the relayed report 405 of 405 updates presented, the hide returned 10.3, 10.2 and 11.1 ms after the three deadlines and settled by the runtime's reading, and the window's four answers yes; 1 minute 19.6 seconds after the run's end, in the window's watch, which was never answered, the headset's tracking service was killed, and the wearer answered afterwards that the passthrough changed and tracking was not normal, so by that sitting's card the run is not counted. L-D3 is run again in the next sitting, on the updated platform (route step 6). Before the first of these runs the mode had run on the headset only in runs that count toward no row (the synthetic boxes under L-D3 records in E108, E110 and E112, and the camera boxes of E109); in tests it meets a fake runtime (#81; on the box panel #107 and #116). The bound was revised by the owner on 2026-11-16 ("Yes, use 1.25 s (Recommended)"): the first wording, hide returned within 1,000 ms plus one poll, measured 1,007 to 1,015 ms on a fake runtime whose calls cost nothing, so a working headset would have failed it |
| G10. combined camera HUD | Restated for the box panel (owner, 2026-11-26, item B6: "Yes, accept them (Recommended)"). It counts only on the box panel and, for L-D5, only when run from the headset window (the owner, 2026-12-02, [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)). The [60-second POC acceptance](poc-scope-2026-12-24.md#acceptance) on the camera route with boxes, step L-D5 after a first-boxes run (L-D4) and the alignment step (B4): the bottle, within 1 m in the region of view, boxed and named for at least 90% of a contiguous 60 s window with no gap over 2 s, and the wearer agrees; with the head still, at each of five cued positions (centre, left, right, up, down) the wearer says whether the box is on the bottle (its middle inside the box), touching it (overlapping, its middle outside) or off it, and the result is on at the centre and on or touching at the other four; the box gone within the expiry when the bottle leaves view and the panel hidden on headset removal, by the label's shown intervals against the out-of-view cue (an interval that ends later than the bound after its cue leaves the clause to the wearer's answer), the presence watch and the wearer; nothing displayed past its deadline; input age at most 1,000 ms, the maximum over the 60 s window (no box shown from a camera frame older than one second; the owner, 2026-12-02, "Yes, the maximum (Recommended)", [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)); inference and processing p95 at most 200 ms and capture-to-display p95 at most 400 ms; passthrough and tracking normal during the run and for the watch after the run (10 s since 2026-11-28, 30 s on the first run of each displayed step; the next run of each displayed step, the synthetic boxes L-D3 and the first boxes L-D4 included, keeps 30 s once more and later runs of a step take 10 s after a clean run of it: the owner, 2026-12-02, [scope](poc-scope-2026-12-24.md#architecture-decisions-2026-11-07)); clean shutdown with truthful helper, supervisor, worker, watcher and bridge reports; green input aborts the run (G2). No claim is made during head turns | Not run |

[`sightcircuit/gates.py`](../../sightcircuit/gates.py) is the code's single gate
table, and since work-order item L10 (its reviewed edit 1) it has four gates.
Hardware mapping requires G4. Live image input is lifted by G4, G5 and G6: it
closes non-synthetic images from any source feeding the generic live pipeline
(`run_pipeline`, which refuses the camera source too), and from any source
other than the SDK camera, which is the mirror, feeding the HUD path. Camera
input, SDK camera frames feeding the HUD path, is a gate of its own, lifted by
G7, G8 and G10, so the mirror stays closed whatever happens to the camera
route. Real HUD output is lifted by G8, G9 and G10. All four remain
closed and every claim they report is false; a test pins that each G-number
the table names is a row above. The numbers in G7 to G10 are the owner's
accepted thresholds of 2026-11-16 (decision 9). Lifting a gate requires a
reviewed code change after its evidence exists (item L13 for the camera
route); no configuration flag, environment variable, typed answer or
hand-edited candidate opens one.

The displayed device steps (L-D3, L-D4, L-D5) collect that evidence while the
gates are closed, under the diagnostic tier the owner decided on 2026-11-16
(decision 15): one
[one-run scope record](camera-hud-reference-2026-12-24.md#the-one-run-scope-record) per
step, a re-run being a new approval with a new record. The record is checked
at the two permission sites, real HUD output and camera input to the display,
and nowhere else. It is a procedural control against mistakes, not a
cryptographic one: the owner's approval in the Frame manager's session is the
authority. The mirror route's separately scoped diagnostic in the
[qualification design](../hud-qualification.md#separately-scoped-device-validation)
was never implemented and has no further device work.

### Acceptance evidence

Record the combined run as a numbered evidence entry separate from cloud checks,
using the [device report template](../templates/hud-device-validation-report.json):

- Exact revision, source identity, native format, HUD configuration and mapping.
- Native mask regions and zero detections overlapping the masked footprint.
- Frame/result identities and original-frame expiry events.
- Supervisor, worker and native API cleanup, separate from physical recovery.
- p50, p95 and maximum input age, inference, processing and output age, using
  the report's declared units and timebase.
- Wearer observations of the HUD, arrow direction, object-leaving-view expiry,
  and normal passthrough/tracking during the run and for the watch after it
  (10 s; 30 s on the first run of each displayed step, the owner's rule of
  2026-11-28; 30 s once more on the next run of each displayed step, then 10 s
  after a clean run of it, the owner's answer of 2026-12-02).

For the camera rows the entry carries no mask regions and no mapping. It adds
the helper's ready and end records (format metadata only), the marks and the
counts-only summaries of the recognition report (G7, G8), every
`frame_expired` record with its hide times (G9, G10), the exposure-minus-acquire
offset as a timing, per-label display seconds and the longest gap (G10), and
the wearer's observations. No pixel, still, preview or calibration value is
recorded anywhere. The
[camera-HUD device report template](../templates/camera-hud-device-report.json)
follows the stage's report (work-order items L8 and L9); the
[camera HUD guide](camera-hud-guide-2026-12-24.md) owns the operator procedure.

## Risks

The mirror contains our output and has unverified physical-camera identity,
field of view and exposure timing. A mask must cover the complete HUD footprint;
it is not compositor exclusion. Arrows remain approximate.

Detection quality on representative Frame input remains unproven. Both models
missed the expected TV in E61, neither has a rug class, and a successful capture
or preview does not establish accuracy. Physical green-input failures also
remain unexplained in committed evidence.

Third-party reports describe `SetOverlayRaw` freezing after about 200 updates,
one of them with memory that is never released.
[E81](../evidence/e081.md) records a 400-frame replay-panel run that kept updating
to the end with clean cleanup. In session 2 the box panel took 838 updates in
one run and 131 to 567 in the five others; none was refused in the five runs
whose count was relayed ([E119](../evidence/e119.md)). These observations do not
resolve the upstream reports. Item L36 sends more, up to 30 a second. In
session 3 the panel took 2,458 in 100 seconds, none refused, the boxes still
moved smoothly at the end by the wearer's click, and SteamVR's compositor held
1.4 MB more after it, its server nothing more ([E120](../evidence/e120.md)). At
that rate a run of 30 minutes sends about 44,000: how SteamVR takes that on
the Frame was not known, so its memory was read during the long run of session
4: 10,050 updates in 7 min 54 s, none refused, while free memory fell by 0.9 GB,
held by what is not known, and in the end the compositor was killed, from what
is not known either ([E121](../evidence/e121.md)); after the 100 seconds before it
the wearer had spoken of flicker. Item L42 replaced the copies by shared buffers,
and the wearer then saw old pictures stay ([E122](../evidence/e122.md)), with both repairs of item
L44 too ([E123](../evidence/e123.md)), so copies are the
standard again (item L43) and end real output after 100 seconds; one such run of
2,621 had two display errors of the kernel in it, and whether copies cause them is not
known;
`--pictures-per-second` lowers the number without another build, and an upload that is refused or hangs ends the run by
name (the bridge's `SetOverlayTexture` or `SetOverlayRaw` error, its watchdog). The
[dated risk analysis](live-capture-2026-11-07.md#risks) preserves source pins;
keep upload changes evidence-led.

## Synthetic input and feedback contract review

The offline HUD loop accepts generated input, applies the native mask before
resize, keeps one pending frame, rejects stale/changed context and uses native
validation output only. It rejects real source/HUD use before opening it.
The [HUD runtime reference](../reference/hud-runtime.md) owns these contracts;
[development](../development.md#offline-foundation-for-the-minimum-live-poc)
owns the runnable checks.

## Choose a frame provider

The existing SteamVR mirror is the selected input for the fixed HUD, conditional
on qualification. If it is unavailable or unsuitable, record the limit and
continue independent offline work and replay. This does not reopen dedicated
capture.

A supported vendor interface is preferred for future dedicated capture. The
experimental metadata-only provider remains paused because it lacks a
coordinated producer handoff. Keep metadata inspection, GPU capability queries
and image ownership distinct. See the [camera reference](../steam-frame-camera.md)
and the preserved [synchronization review](live-capture-2026-11-07.md#producer-synchronization-review-and-next-checkpoint).

## Vendor interface questions

The useful interface question is whether a supported ARM64 API exposes camera
frames while XRService preserves tracking and passthrough. A usable answer
must cover source identity, pixel/color layout, lifetime, synchronization,
timestamps, calibration, permissions and supported runtime versions. No support
message is sent by this documentation work.

## Earlier sections

The complete earlier text is preserved in a [dated snapshot](live-capture-2026-11-07.md).
These links retain previous section addresses; use the current sections above for guidance.

<details>
<summary>Historical section links</summary>

<a id="live-capture-plan"></a>
- [Live capture plan](live-capture-2026-11-07.md#live-capture-plan)

<a id="scope-decision-2026-10-27"></a>
- [Scope decision (2026-10-27)](live-capture-2026-11-07.md#scope-decision-2026-10-27)

<a id="october-26-evening-handoff"></a>
- [October 26 evening handoff](live-capture-2026-11-07.md#october-26-evening-handoff)

<a id="minimum-live-poc-and-october-26-target"></a>
- [Minimum LIVE POC and October 26 target](live-capture-2026-11-07.md#minimum-live-poc-and-october-26-target)

<a id="offline-work-order"></a>
- [Offline work order](live-capture-2026-11-07.md#offline-work-order)

<a id="next-deliverable-mirror-diagnostic"></a>
- [Next deliverable: mirror diagnostic](live-capture-2026-11-07.md#next-deliverable-mirror-diagnostic)

<a id="next-dedicated-camera-deliverable-capture-only-reader"></a>
- [Next dedicated-camera deliverable: capture-only reader](live-capture-2026-11-07.md#next-dedicated-camera-deliverable-capture-only-reader)

<a id="offline-provider-work-while-the-frame-is-unavailable"></a>
- [Offline provider work while the Frame is unavailable](live-capture-2026-11-07.md#offline-provider-work-while-the-frame-is-unavailable)

<a id="next-engineering-step-capture-worker-supervision"></a>
- [Next engineering step: capture worker supervision](live-capture-2026-11-07.md#next-engineering-step-capture-worker-supervision)

<a id="steamvr-service-control-acceptance"></a>
- [SteamVR service-control acceptance](live-capture-2026-11-07.md#steamvr-service-control-acceptance)

<a id="producer-synchronization-review-and-next-checkpoint"></a>
- [Producer synchronization review and next checkpoint](live-capture-2026-11-07.md#producer-synchronization-review-and-next-checkpoint)

<a id="next-provider-step-query-gpu-capabilities"></a>
- [Next provider step: query GPU capabilities](live-capture-2026-11-07.md#next-provider-step-query-gpu-capabilities)

<a id="first-live-device-trial"></a>
- [First live device trial](live-capture-2026-11-07.md#first-live-device-trial)

<a id="connect-the-working-application"></a>
- [Connect the working application](live-capture-2026-11-07.md#connect-the-working-application)

</details>
