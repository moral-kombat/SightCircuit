# SightCircuit

**Look at something. See what it is.**

SightCircuit is an open experiment in giving a Steam Frame a little sight of
its own. It reads the headset's passthrough camera, recognises everyday
objects right on the device, and is working toward one simple thing: a box
and a name drawn around each object in your view, as you look around the
room. No cloud service is involved, and a camera run saves no image. It
leaves counts, labels, boxes and timings, nothing else.

> **Where things stand.** The headset can already recognise objects from its
> own camera: that has run on a real Steam Frame. Drawing the results in your
> view is the part being built now. Boxes from the camera have been shown in
> the headset on six days, in runs of up to almost eight minutes, outside the
> steps that would accept them: on the first, SteamVR's compositor crashed as
> the run ended; on 2026-12-22 and 2026-12-24 eleven runs ended
> with it still running; on 2026-12-25 it was killed during the second of two
> runs, from what is not known; and on 2026-12-26 two runs and on 2026-12-28
> three ended with it running, all by the reports from the headset. Between sessions, camera and display runs stay stopped
> until the project's owner reopens them. The
> [current account](#current-account) below says plainly which result comes
> from where, so you always know what is real today.

Curious, sceptical or keen to help? You are welcome here. You can run the
whole camera-to-display path on your own Linux machine in a few minutes, no
headset required: see the [quick start](#quick-start).

```text
   .        *            .       +            .          *        .

 ○─────┐     _____ _       __    __  _______                 _ __    ┌────○
       └─── / ___/(_)___ _/ /_  / /_/ ____(_)___________  __(_) /_ ──┘
            \__ \/ / __ `/ __ \/ __/ /   / / ___/ ___/ / / / / __/ ────────●
 ●──────── ___/ / / /_/ / / / / /_/ /___/ / /  / /__/ /_/ / / /_ ─────┐
 ◉───┐    /____/_/\__, /_/ /_/\__/\____/_/_/   \___/\__,_/_/\__/      └───◉
     └────────── /____/    R7 ●──▐██▌──●     C3 ●──┤├──●

             U1 ┌─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┐
  ●─────────────┤•   OBJECT RECOGNITION FOR STEAM FRAME   ├──────────────●
                └─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┘

    *               ┌─ sun 0.99                       ─┐              +
                                  ▄▄▄▄▄▄▄▄
◄ person 0.91                 ████████████████                    dog 0.87 ►
                           ██████████████████████
               .         ██████████████████████████         *      ●
         ●              ████████████████████████████              / \
        / \            ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀            /   \
   ●   /   \   ●      ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀       ●  /     \  ●
  / \ /     \ / \    ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀     / \/       \/ \
 /   /       /   \  └─                                ─┘   /  /        /   \
════════════════════════════════════════════════════════════════════════════
__/__/__/__/___/__/__/__/__/___/__/___|__\__\___\__\__\__\__\___\__\__\__\__
     /     /      /     /      /      |     \      \     \      \     \
________/_________/________/__________|_________\________\_________\________
           /            /             |            \            \
     /               /                |               \               \
__________________/___________________|__________________\__________________
               /                      |                     \
```

## How it works

```text
 passthrough      camera        object        boxes and     overlay       drawn in
   camera    ──►  helper   ──►  detector ──►  names    ──►  bridge   ──►  your view
 (left, SDK)    (bounded,      (CPU, about   (one per      (each result
                 no pixels      36 ms a       object)       expires 1 s
                 saved)         frame)                      after its frame)
```

The detector already finds a box and a name for each object, many times a
second. What is left is the last step: drawing them where you are looking.

The display is the **box panel**: a transparent panel fixed in the middle of
your view, on which each object gets a box and its name. It replaced an
earlier, more modest strip of names at the edge of the view, a holdover from
a design that read frames back from the headset's mirror; the strip is still
in the code, and `camera_hud --camera` draws it when no `--layout` is named
(its default), while the box panel is `--layout head-fixed-box-panel-v1`. Putting a box over
the object it belongs to needs one more piece, matching a spot in the camera's
picture to the same spot on the panel; a step that shows target boxes and
solves for that matching is built and tested in the cloud and has not run on
the device.

Three rules shape everything, whichever display is showing:

- **Bounded.** Every camera run has a time limit and starts with a typed
  confirmation, or a press of Start in the headset window. With the presence
  watch armed, a run stops when the headset comes off: device reports show it
  for a camera run with nothing displayed, on SteamVR's standby signal 7.8
  seconds after the wearer's click to take it off
  ([E106](docs/evidence/e106.md)), and for one run with boxes displayed
  ([E119](docs/evidence/e119.md)).
- **Nothing stale.** A result carries the time its camera frame was taken. The
  display drops it one second later unless a newer frame confirms it.
- **Closed until proven.** Live display sits behind gates in
  [`sightcircuit/gates.py`](sightcircuit/gates.py). They open only after
  recorded headset results, never by a flag. Today all of them are closed.

## Project status

### Current account

<!-- BEGIN current-account: generated by scripts/generate_status.py; edit docs/status-data.json -->
Generated from the current account in the status data, reviewed on 2026-12-28. Cloud tests and CI
runs exercise the path against stand-ins and say nothing about the headset; a result on a Steam Frame is
stated only where a device report in the [evidence catalog](docs/evidence/README.md#catalog) holds it.

- **Active input:** the left passthrough camera, read through the Arcturus SDK by the camera helper in bounded runs that save no image. The SteamVR mirror, the earlier input, is kept as a diagnostic route only.
- **Display:** boxes and names on the box panel, a transparent panel fixed in the middle of the view (layout `head-fixed-box-panel-v1`), drawn by the overlay bridge; each box expires one second after its camera frame (on the device, in a synthetic run, the runtime confirmed the withdrawal of an expired panel at a pause and the wearer did not see it go blank, E110; in a synthetic run with eight pauses the runtime confirmed each hide and the wearer, asked afterwards, picked "4 to 7 times" for how often the boxes disappeared, E112; asked with E112, the owner said every pause they saw was blank and they only lost count, which closes row L27 by the owner's word; in step L-D3 of the first acceptance sitting the bridge's hide returned about 11 ms after each of three deadlines, the runtime's reading confirmed each withdrawal, and the wearer answered that the panel went blank in each pause, E116; L-D3 again in the second acceptance sitting had the hide return about 10 to 11 ms after each deadline, in a run its card does not count, E117).
- **Last device outcome:** 2026-12-28, [E123](docs/evidence/e123.md), a device report: session 6 of the running program, on the owner's session click in the Frame manager's session. The app ran three times and nothing crashed or restarted. In the first run, 100 seconds, and in the second, ended by the wearer's Stop after 70, its box pictures went to SteamVR in shared buffers, in the two repaired ways of work-order item L44: every call succeeded, and by the wearer's clicks old boxes stuck in front of them both times. In the third, 100 seconds, each picture went as a copy: by their clicks the boxes followed and went away, and flickered quickly; "it was much better than the 2 tests", they typed. During that run the kernel reported two display errors (vblank timeout), the first since session 4, and by the session's page no further run was started. Why the shared buffers show old pictures, and whether copies cause such errors, is not known. Copies stay the standard way, and an ordinary Vulkan image is the next to be tried (item L46). The app opened from its icon (item L45) was not offered and has not run on a Frame. The runs count toward no acceptance row. Recorded from the Frame project manager's reports; nothing about the runs was verified from the cloud.
- **Open acceptance rows on the camera route:** G8, G9 and G10: none met or accepted. G9 has had two runs, each under its own record: step L-D3 in the first acceptance sitting on 2026-12-12 (E116), read for the sitting's stop rule only: whether the row is met is the owner's to accept with the sitting's record; and L-D3 again in the second sitting on 2026-12-20 (E117), which by that sitting's card is not counted, because the tracking service was killed in its step; G8 and G10 have had no acceptance run; the displayed runs of 2026-11-28 (E108, E109), of 2026-12-03 (E110) and of 2026-12-06 (E112) count toward no row, nor do that day's camera checks and positions run (E113, E114), the preparation sitting of 2026-12-07 (E115), the run ended by Stop of 2026-12-12 (E116), the camera checks of 2026-12-20 (E117), the camera check and the four camera-boxes runs of session 1 on 2026-12-22 (E118), the camera check and the six runs of the app in session 2 on 2026-12-24 (E119), the app's one run in session 3 the same day (E120), the camera check and the two runs of the app in session 4 on 2026-12-25 (E121), its two runs in session 5 on 2026-12-26 UTC (E122) or its three in session 6 on 2026-12-28 (E123): by the work order the runs of the running program and its checks count toward no row ([acceptance gates](docs/live-capture.md#edge-hud-acceptance-gates)). Every production gate is closed.
- **Stopped:** camera runs and every displayed step, with or without the camera, since 2026-11-28, until the owner reopens them. The teardown check (30 seconds of synthetic boxes, no camera) ran on 2026-12-03 (E110). On 2026-12-04 the owner reopened three runs and nothing else: the two camera checks after the platform updates (camera on, nothing displayed) and one synthetic run of 110 seconds with eight pauses to observe whether a hidden panel leaves the wearer's view (no camera). On 2026-12-06 the owner reopened, for one acceptance sitting of stable version 1, the five displayed steps and a short synthetic run ended by the window's Stop, each under its own one-run record and on the owner's word at the time, the four camera steps only once the camera provider is back and the two camera checks are done; and approved one guided positions run that displays nothing, in the sitting of the two camera checks and after both, on the owner's word at the time; a change in passthrough during a run or its watch, or a crash, stops them again, and no gate opens. By the Frame project manager's reports, recorded since: the pause observation ran on 2026-12-06 (E112); the camera provider came back that day when the owner opened the Arcturus application (E111); the two camera checks then ran (E113), and after them the positions run (E114); row L27 is closed by the owner's word on E112; by the owner's answers to decisions 9 and 12 a preparation sitting with nothing displayed comes first (one update and rebuild with the bridge's fix, the two camera checks on the new build, a positions run through the picture's full height and a camera check at the canary's monitor, each run on the owner's word at the time), and the acceptance sitting's card goes to the Frame manager only after it (work order); the preparation sitting ran on 2026-12-07 (E115), each run on the owner's clicked word, and by its positions run the acceptance sitting uses the drafted region. On 2026-12-11 the owner split the acceptance sitting in two and reopened the four camera steps for the second sitting; the first sitting ran on 2026-12-12 (E116), L-D3 and the run ended by Stop, each on the owner's clicked word. After it the headset's tracking service was killed and restarted twice with no SightCircuit process running, which by the sitting's card (a crash or a restart at any point of a sitting) stopped the camera track and every displayed step again from 2026-12-12 11:52 EST. The owner reopened them the same day for the second sitting and nothing else: first the two short camera checks, each on the owner's click, then L-D3 again under a new record, then L-D2, B4, L-D4 and L-D5, in one sitting with long pauses, each run on the owner's clicked word at the time; a change in passthrough during a run or its watch, or a crash, stops them again, and no gate opens. The second sitting's card was issued on 2026-12-13 and replaced on 2026-12-20 UTC by a shorter one, on the owner's answers to a dialog on which checks to drop and their click to use it. The second sitting began on 2026-12-20 (E117): the 10-second camera check ran twice and L-D3 again, each on the owner's clicked word; about 80 seconds after L-D3's run, in its window's watch, the tracking service was killed a third time, which by the card ended the sitting before L-D2 and stopped the camera track and every displayed step again from 2026-12-20 17:41 EST. They were not reopened until the session click of 2026-12-22 (below). The owner chose that day to update SteamOS and the Arcturus application. On 2026-12-22, on the owner's typed direction and clicked answers of that day, the coordinator made the running program the route in place of the acceptance sitting (work order): the next session with the headset was planned to go straight to live camera boxes in runs of at most 100 seconds, if the owner clicks for it at the session's start in the Frame manager's session, and that click is also what reopens the camera track and the displayed steps, for that one session with the headset only; a kill of the headset's tracking service then ends the run in progress, if there is one, and that run, or the run in whose watch the kill came, is discarded, the session going on once the owner clicks that the view looks normal, while a crash of SteamVR's compositor or server or any other unexplained change of the view stops them again; and the owner allowed runs of up to 30 minutes ended by the wearer, through the step `LIVE` (work-order item L32, in the running program's table). Until a session's click they stay stopped, and no gate opens. The owner gave that click on 2026-12-22 in the Frame manager's session, by the Frame manager's report (E118): it reopened the camera track and the displayed steps for that one session with the headset, and session 1 ran, a 10-second camera check and four camera-boxes runs. They were stopped again from that session's end (23:40 UTC that day). The owner gave the next session's click on 2026-12-24 at about 04:09 UTC, by the Frame manager's report (E119), and session 2 ran, a 10-second camera check and six runs of the app. They were stopped again from that session's end (04:40 UTC that day). The owner gave the next click the same day at about 23:34 UTC, by the Frame manager's report (E120), and session 3 ran, one run of the app. They were stopped again from that session's end (by 23:41 UTC that day). The owner gave the next click on 2026-12-25 at about 21:01 UTC, by the Frame manager's report (E121), and session 4 ran, a 10-second camera check and two runs of the app. SteamVR's compositor was killed at 21:20:23 UTC that day, which ended the session. The owner gave the next click on a page that named that crash, on 2026-12-25 at about 23:50 UTC and, after they had restarted the headset, again on 2026-12-26 at about 06:09 UTC, by the Frame manager's report (E122), and session 5 ran, two runs of the app. They were stopped again from that session's end (06:20 UTC that day). The owner gave the next click on 2026-12-28 at 05:36 UTC, on a question that named a crash of SteamVR on 2026-12-26 while the headset was shutting down, by the Frame manager's report (E123), and session 6 ran, three runs of the app. They are stopped again since the end of its last window (about 05:48 UTC that day), until the owner's click for the next one, in the Frame manager's session; no gate opens. Preparation that opens no camera and shows nothing is not stopped.
- **Current approvals and next steps:** the [work order](docs/live-capture.md#current-work-order).
<!-- END current-account -->

### What has run where

| What | Where it has run | Evidence and limits |
| --- | --- | --- |
| Recognise objects from the headset camera, bounded, nothing displayed | **On a Steam Frame** (reported by the wearer) | 100 of 100 frames in a 20-second run, detection in about 39 ms at the 95th percentile, passthrough undisturbed. It missed a small bottle at a distance and reported one unlikely `car`; accuracy is not yet measured. [E99](docs/evidence/e099.md) |
| Replay a recording with labels, in a window and on a VR panel | **On a Steam Frame** | A 400-frame panel run updated to the end and shut down cleanly; label accuracy unevaluated. [E47](docs/evidence/e047.md), [E81](docs/evidence/e081.md) |
| Recognise objects in a short capture of the SteamVR mirror | **On a Steam Frame** | An earlier route, kept as a diagnostic. [E48](docs/evidence/e048.md), [E81](docs/evidence/e081.md) |
| Show what was recognised, in the headset: boxes and names on the box panel (`camera_hud`) | **Cloud tests and CI**; **on a Steam Frame in twenty-five runs**, none of them accepted (reported by the Frame project manager) | In the cloud and CI the whole path runs against stand-ins, including boxes expiring on a simulated VR runtime. On the device, synthetic boxes showed upright and see-through, and the run ended in error after 14.5 s, at its first pause, on the bridge's own hide check ([E108](docs/evidence/e108.md)); then in a 30-second run of camera boxes the bottle was boxed for about 17 seconds (17.253 s in 22 spells), the box overlapping it and offset upward by the wearer's account, and SteamVR's compositor crashed as the bridge disconnected at the end ([E109](docs/evidence/e109.md)); then, with the bridge's ending rebuilt, 30 seconds of synthetic boxes ran to the end and SteamVR survived it, while at the run's pause the runtime reported the panel hidden and the wearer saw no blank ([E110](docs/evidence/e110.md)); then 110 seconds of synthetic boxes with eight pauses ran to the end, the runtime reporting each hide, and the wearer, asked afterwards, picked "4 to 7 times" for how often the boxes disappeared; asked again, the owner said every pause they saw was blank and they had only lost count, which closed that question by the owner's word ([E112](docs/evidence/e112.md)); then, in the acceptance sittings of 2026-12-12 and 2026-12-20, the synthetic boxes of the first acceptance step ran twice to their end from the headset window and a short synthetic run was ended by the wearer's Stop ([E116](docs/evidence/e116.md), [E117](docs/evidence/e117.md)); then, on 2026-12-22, four runs of camera boxes, SteamVR's compositor and server unchanged through all four ends by the Frame project manager's reports, the wearer's Stop ending one and the headset-off stop not exercised ([E118](docs/evidence/e118.md)); then, on 2026-12-24, six runs of the app (SightCircuit with a window of its own in the headset), up to 4 min 53 s, one ended by taking the headset off and two by the wearer's Stop, nothing crashed or restarted, the boxes jittery and with many false names by the wearer's words ([E119](docs/evidence/e119.md)); then, later that day, one run of the app of 100 seconds with boxes that glide and a recognizer of 80 kinds of things, the movement smooth and the wrong names fewer by the wearer's clicks ([E120](docs/evidence/e120.md)); then, on 2026-12-25, the app for 100 seconds, its boxes flickering and a little jittery by the wearer's words, and for almost eight minutes of free use, until SteamVR's compositor was killed, from what is not known ([E121](docs/evidence/e121.md)); then, on 2026-12-26 UTC, the app twice for 100 seconds, nothing crashed: with box pictures handed over in a new way old boxes stayed in the wearer's view, with the way used before they followed and cleared ([E122](docs/evidence/e122.md)); then, on 2026-12-28, the app three times, nothing crashed: with two repairs of the new way old boxes stuck in the wearer's view again, with the way used before they followed and cleared but flickered ([E123](docs/evidence/e123.md)). No acceptance row is met or accepted. [Guide](docs/guides/camera-hud.md) |
| **The goal:** boxes drawn over the objects themselves, in your view | **Cloud tests only** | The matching from the camera's picture to the panel (the alignment targets step) is built and tested in the cloud and has not run on the device. Depth and splats come later still |

**What comes next** is a short series of headset sessions, each approved
separately by the project's owner. The one run the owner had reopened, the
teardown check (30 seconds of synthetic boxes with no camera), ran on
2026-12-03: SteamVR survived the bridge's rebuilt ending, which does not yet
show that the earlier crash is prevented, and the pause in it left an open
question about whether a hidden panel really leaves the wearer's view
([E110](docs/evidence/e110.md)). On 2026-12-04 the owner reopened three runs to
follow it: the two camera checks after the headset's software updates (nothing
displayed), and a longer synthetic run with eight pauses to settle that
question by the wearer's eye. By the Frame project manager's reports, the
synthetic run took place on 2026-12-06; by the coordinator's reading it left
the question open, and the owner's own word then closed it
([E112](docs/evidence/e112.md)); that day the camera link
came back ([E111](docs/evidence/e111.md)), the two checks ran
([E113](docs/evidence/e113.md)), and one recognition run looked through a
larger part of the picture ([E114](docs/evidence/e114.md)). On 2026-12-06 the
owner reopened, on conditions the work order gives, one acceptance sitting for
these steps: confirm the camera cannot see what the headset itself displays,
confirm boxes expire on the real display, match the camera's picture to the
panel, then show the first boxes from the camera and keep them on screen for
60 seconds. That sitting is no longer what comes next. Every camera run and
every displayed step was stopped again on 2026-12-20; the owner's click
reopened them for one session on 2026-12-22, for two on 2026-12-24, for one
on 2026-12-25, for one on 2026-12-26 UTC and for one on 2026-12-28, and they are stopped again since its end. Since 2026-12-22 the route is
[the running program](docs/live-capture.md#the-running-program-2026-12-22):
live camera boxes, shown again in a first session on 2026-12-22
([E118](docs/evidence/e118.md)); then the app, used on the headset in two sessions on
2026-12-24 ([E119](docs/evidence/e119.md), [E120](docs/evidence/e120.md)) and in
free use on 2026-12-25, for almost eight minutes, until SteamVR crashed
([E121](docs/evidence/e121.md)). Another way of handing over the box pictures, meant to
end their flicker, left old boxes in view on 2026-12-26 UTC
([E122](docs/evidence/e122.md)), and two repairs of it did so again on 2026-12-28
([E123](docs/evidence/e123.md)), so the app keeps the way before it, with which the boxes
flicker; next, a third way of handing them over, first for 100 seconds, and after
that runs that last until the wearer stops them. An icon
that opens the app on a [launch screen](docs/guides/camera-hud.md#the-app-from-its-icon),
where the wearer's press on Start approves the run, is built in the cloud and has not
run on a headset.
[Current work and acceptance](docs/live-capture.md) has the steps, their pass
marks and what is approved now; [capabilities and evidence](docs/status.md) has
the full record, including what failed.

## Quick start

### In the cloud or on Linux x86_64: development smoke check

No headset needed, and a good place to start. Install Python 3.12 or 3.14,
[uv](https://docs.astral.sh/uv/getting-started/installation/), and the Linux
libraries listed in [development setup](docs/development.md). From the
repository root:

```bash
bash scripts/setup.sh
.venv/bin/python scripts/smoke_check.py
```

A successful run reports `"status": "passed"` after decoding 12 generated
frames, running CPU inference, and rendering offscreen.

Want to see more? To watch the camera-to-display path run end to end on stand-ins (a fake camera,
a scripted detector and a bridge that displays nothing), set up the replay
environment as [development setup](docs/development.md) describes, then:

```bash
bash scripts/build_overlay_bridge.sh && bash scripts/build_camera_helper.sh --fake
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null   # the seed images, checksum-pinned
.venv-replay/bin/python scripts/camera_hud.py --validate
```

It prints one JSON report with `"status": "validated"`.

### On Steam Frame: recorded-video replay

The gentlest first run on the headset plays back a recording you already
have. Start with [device access and inventory](docs/on-device.md), then follow
the [recorded replay guide](docs/guides/replay.md); the
[VR panel guide](docs/vr-overlay.md) explains placement and shutdown.

Camera runs are deliberately more guarded. Read
[camera recognition](docs/guides/camera-recognize.md) and
[camera HUD](docs/guides/camera-hud.md) first: each is a procedure, not a
permission, and every device procedure keeps its own operating restrictions
(an early public camera probe interrupted passthrough, which is why).

## Design and next steps

- [Documentation index](docs/README.md): everything, grouped by what you want
  to do.
- [Architecture](docs/architecture.md): the data flow in detail.
- [POC scope](docs/poc-scope.md): the intended result and the decisions made
  along the way.
- [Current work](docs/live-capture.md#current-work-order): what is open and
  what each step must show.
- [Contributing](CONTRIBUTING.md): how to send a change, and what review
  looks for. Questions and small fixes are as welcome as big ones.
- [Project history](docs/project-history.md): how the project got here.

## License

[MIT](LICENSE); dependencies retain their [own terms](THIRD_PARTY.md).
Independent project; not affiliated with Valve or Arcturus Vision.
