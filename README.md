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
> view is the part being built now: boxes have been shown on the device
> twice, synthetic ones and then boxes from the camera, outside the steps that
> would accept them. The second run ended with SteamVR's compositor crashing,
> and camera and display runs are stopped until the project's owner reopens
> them. The [current account](#current-account) below says plainly which
> result comes from where, so you always know what is real today.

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
  watch armed, a run stops when the headset comes off: one device report shows
  that for a camera run with nothing displayed, on SteamVR's standby signal
  7.8 seconds after the wearer's click to take it off
  ([E106](docs/evidence/e106.md)); on the displayed path it has met only a
  stand-in.
- **Nothing stale.** A result carries the time its camera frame was taken. The
  display drops it one second later unless a newer frame confirms it.
- **Closed until proven.** Live display sits behind gates in
  [`sightcircuit/gates.py`](sightcircuit/gates.py). They open only after
  recorded headset results, never by a flag. Today all of them are closed.

## Project status

### Current account

<!-- BEGIN current-account: generated by scripts/generate_status.py; edit docs/status-data.json -->
Generated from the current account in the status data, reviewed on 2026-12-06. Cloud tests and CI
runs exercise the path against stand-ins and say nothing about the headset; a result on a Steam Frame is
stated only where a device report in the [evidence catalog](docs/evidence/README.md#catalog) holds it.

- **Active input:** the left passthrough camera, read through the Arcturus SDK by the camera helper in bounded runs that save no image. The SteamVR mirror, the earlier input, is kept as a diagnostic route only.
- **Display:** boxes and names on the box panel, a transparent panel fixed in the middle of the view (layout `head-fixed-box-panel-v1`), drawn by the overlay bridge; each box expires one second after its camera frame (on the device, in a synthetic run, the runtime confirmed the withdrawal of an expired panel at a pause and the wearer did not see it go blank, E110).
- **Last device outcome:** 2026-12-03, [E110](docs/evidence/e110.md), a device report: the teardown check, the one run the owner reopened after the stop: 30 seconds of synthetic boxes with one pause, no camera, on the bridge rebuilt with the paced retirement, counting toward no acceptance row. All 135 updates were presented, the application's cleanup was clean and SteamVR's compositor survived the end; E108's synthetic run did not crash it before the change either, and E109's end followed repeated hides and shows with the camera side ending, so this does not show that E109's crash is prevented. At the pause the runtime confirmed the hide within 10.1 ms and the wearer said the panel never went blank. Recorded from the Frame project manager's reports; nothing in it was verified from the cloud.
- **Open acceptance rows on the camera route:** G8, G9 and G10: none met and none given an acceptance run; the displayed runs of 2026-11-28 (E108, E109) and of 2026-12-03 (E110) count toward no row ([acceptance gates](docs/live-capture.md#edge-hud-acceptance-gates)). Every production gate is closed.
- **Stopped:** camera runs and every displayed step, with or without the camera, since 2026-11-28, until the owner reopens them. The teardown check (30 seconds of synthetic boxes, no camera) ran on 2026-12-03 (E110). On 2026-12-04 the owner reopened three runs and nothing else: the two camera checks after the platform updates (camera on, nothing displayed) and one synthetic run of 110 seconds with eight pauses to observe whether a hidden panel leaves the wearer's view (no camera). On 2026-12-06 the owner reopened, for one acceptance sitting of stable version 1, the five displayed steps and a short synthetic run ended by the window's Stop, each under its own one-run record and on the owner's word at the time, the four camera steps only once the camera provider is back and the two camera checks are done; and approved one guided positions run that displays nothing, in the sitting of the two camera checks and after both, on the owner's word at the time; a change in passthrough during a run or its watch, or a crash, stops them again, and no gate opens. No run after E110 is recorded in the evidence catalog yet. Preparation that opens no camera and shows nothing is not stopped.
- **Current approvals and next steps:** the [work order](docs/live-capture.md#current-work-order).
<!-- END current-account -->

### What has run where

| What | Where it has run | Evidence and limits |
| --- | --- | --- |
| Recognise objects from the headset camera, bounded, nothing displayed | **On a Steam Frame** (reported by the wearer) | 100 of 100 frames in a 20-second run, detection in about 39 ms at the 95th percentile, passthrough undisturbed. It missed a small bottle at a distance and reported one unlikely `car`; accuracy is not yet measured. [E99](docs/evidence/e099.md) |
| Replay a recording with labels, in a window and on a VR panel | **On a Steam Frame** | A 400-frame panel run updated to the end and shut down cleanly; label accuracy unevaluated. [E47](docs/evidence/e047.md), [E81](docs/evidence/e081.md) |
| Recognise objects in a short capture of the SteamVR mirror | **On a Steam Frame** | An earlier route, kept as a diagnostic. [E48](docs/evidence/e048.md), [E81](docs/evidence/e081.md) |
| Show what was recognised, in the headset: boxes and names on the box panel (`camera_hud`) | **Cloud tests and CI**; **on a Steam Frame three times**, outside the acceptance steps (reported by the Frame project manager) | In the cloud and CI the whole path runs against stand-ins, including boxes expiring on a simulated VR runtime. On the device, synthetic boxes showed upright and see-through, and the run ended in error after 14.5 s, at its first pause, on the bridge's own hide check ([E108](docs/evidence/e108.md)); then in a 30-second run of camera boxes the bottle was boxed for about 17 seconds (17.253 s in 22 spells), the box overlapping it and offset upward by the wearer's account, and SteamVR's compositor crashed as the bridge disconnected at the end ([E109](docs/evidence/e109.md)); then, with the bridge's ending rebuilt, 30 seconds of synthetic boxes ran to the end and SteamVR survived it, while at the run's pause the runtime reported the panel hidden and the wearer saw no blank ([E110](docs/evidence/e110.md)). None counts toward an acceptance row. [Guide](docs/guides/camera-hud.md) |
| **The goal:** boxes drawn over the objects themselves, in your view | **Cloud tests only** | The matching from the camera's picture to the panel (the alignment targets step) is built and tested in the cloud and has not run on the device. Depth and splats come later still |

**What comes next** is a short series of headset sessions, each approved
separately by the project's owner. The one run the owner had reopened, the
teardown check (30 seconds of synthetic boxes with no camera), ran on
2026-12-03: SteamVR survived the bridge's rebuilt ending, which does not yet
show that the earlier crash is prevented, and the pause in it left an open
question about whether a hidden panel really leaves the wearer's view
([E110](docs/evidence/e110.md)). On 2026-12-04 the owner reopened three
runs to follow it: the two camera checks after the headset's software updates
(nothing displayed), and a longer synthetic run with eight pauses to settle
that question by the wearer's eye. Everything else stays stopped until the
owner reopens it. Once the runs are reopened: confirm
the camera cannot see what the headset itself displays, confirm boxes expire
on the real display, match the camera's picture to the panel, then show the
first boxes from the camera and keep them on screen for 60 seconds.
[Current work and acceptance](docs/live-capture.md) has the steps, their
pass marks and what is approved now; [capabilities and evidence](docs/status.md)
has the full record, including what failed.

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
