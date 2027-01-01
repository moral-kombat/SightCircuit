# SightCircuit

**Look at something. See what it is.**

SightCircuit recognises everyday objects through a colour camera on the Steam Frame
headset and shows a box and a name for each one in your view. The camera is an
add-on, the [Arcturus Vision Camera](https://arcturus.vision/). Everything runs on the
headset: no cloud service takes part, and no camera picture is saved. It is an open
experiment, not a finished product.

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

<a id="project-status"></a>
<a id="what-has-run-where"></a>

## Does it work?

In runs of a few minutes, yes. Longer runs are still to come.

| What | Where it has worked |
| --- | --- |
| Recognise objects from the camera | **On the headset** ([E99](docs/evidence/e099.md)). How often it is right has not been measured. In one session the wearer saw "a lot of false detects" ([E119](docs/evidence/e119.md)). In the next, with a second detector and gliding boxes, they clicked "Fewer" for the wrong names ([E120](docs/evidence/e120.md)) |
| Show boxes and names for what the camera sees, in the wearer's view | **On the headset**, on seven days, last on 1 January 2027 ([E124](docs/evidence/e124.md)). The box on a bottle straight ahead was right; toward the edges boxes sat too near the centre ([E118](docs/evidence/e118.md)). On the first day SteamVR's compositor, the program that puts the headset's picture together, crashed as the run ended ([E109](docs/evidence/e109.md)). On 25 December it was killed during a run, from what is not known ([E121](docs/evidence/e121.md)) |
| The app: plain pages in a window of its own, and boxes until the wearer presses Stop | **On the headset**, for up to 7 min 54 s ([E121](docs/evidence/e121.md)). For now a run ends after 100 seconds |
| The app opened from an icon, with a [launch screen](docs/guides/camera-hud.md#the-app-from-its-icon) whose Start approves the run | **On the headset**, in six runs ([E124](docs/evidence/e124.md)). It ended two of them itself when the headset's display driver reported an error |
| Boxes that glide from place to place, and no box for a name that turns up only once | **On the headset**, for 100 seconds: the wearer clicked "Smooth" ([E120](docs/evidence/e120.md)). Since then they have seen the boxes flicker ([E121](docs/evidence/e121.md), [E123](docs/evidence/e123.md)), and last the names a little ([E124](docs/evidence/e124.md)) |
| Cyan boxes for the names the detector is sure of, white ones for the others | **On the headset**: the wearer could tell them apart ([E121](docs/evidence/e121.md)) |
| A number after each name that says how strong the match is | **In cloud tests only** |
| Play back a recording with labels | **On the headset** ([E47](docs/evidence/e047.md)) and on Linux |

"In cloud tests only" means it has run with stand-ins, such as a fake camera, and never
on a headset. The boxes have not passed their acceptance tests yet. The
[status page](docs/status.md) lists every capability with its evidence, including what
failed.

## How it works

```text
  add-on        camera        object        boxes and     overlay       drawn in
   camera   ──►  helper   ──►  detector ──►  names    ──►  bridge   ──►  your view
 (left one)    (time limit,  (on the       (one per      (each result
                nothing       headset's     object)       expires 1 s
                saved)        processor)                  after its frame)
```

The **camera helper** reads the left camera for a limited time. A small **detector**
finds the objects, in a tenth of a second a picture or less. The one in the app knows 80
kinds of object. The **overlay bridge** shows at most five boxes at a time, with names,
on a transparent panel fixed in the middle of your view. Afterwards a report holds
counts, labels, boxes and times, but no picture.

Three rules hold for the camera and for the display:

- **Every run ends.** It has a time limit, and a run started from a window also has a
  Stop button. A small program, the **presence watcher**, ends a run when SteamVR reports
  that the headset came off. Runs that show camera boxes must use it. Taking the headset off has
  ended a run that shows nothing ([E106](docs/evidence/e106.md)) and one that shows boxes
  ([E119](docs/evidence/e119.md)). A run that shows nothing may go without the watcher. Then
  the camera can go on until the time limit, even with the headset off
  ([E100](docs/evidence/e100.md)).
- **Nothing stale.** An object that is no longer found loses its box, at the latest one
  second after the last camera frame in which it was found. If no newer result comes, every
  box disappears by then.
- **Closed until proven.** Live display stays behind [software
  gates](sightcircuit/gates.py) that open only after recorded results on the headset.
  All of them are closed today. So each run that shows something needs the approval of
  the project's owner (in the app opened from its icon, their press on Start), and a
  file written for that run which lets it through once. A camera run that shows nothing
  needs the approval too.

<a id="quick-start"></a>
<a id="in-the-cloud-or-on-linux-x86_64-development-smoke-check"></a>

## Try it without a headset

There are two checks. The first needs Linux on x86_64 (it is not tested on ARM64),
Python 3.12 or 3.14, [uv](https://docs.astral.sh/uv/getting-started/installation/) and a
few system libraries. [Development setup](docs/development.md#prerequisites) has the
command that installs the libraries. Then get the code and run the first check:

```bash
git clone https://github.com/moral-kombat/SightCircuit.git && cd SightCircuit
bash scripts/setup.sh
.venv/bin/python scripts/smoke_check.py
```

This decodes a generated video, finds objects on the CPU and draws the result
offscreen. It ends with a report that says `"status": "passed"`.

The second check runs the whole path from camera to display with stand-ins: a fake
camera, a scripted detector and a bridge that shows nothing. It also needs a C++17
compiler, the Vulkan headers and Python's `venv` module (`g++`, `libvulkan-dev` and
`python3-venv` on Debian and Ubuntu). If your `python3` is neither 3.12 nor 3.14, write
`SIGHTCIRCUIT_PYTHON=python3.12 bash scripts/setup_window.sh` in place of the first line
below.

```bash
bash scripts/setup_window.sh
bash scripts/build_overlay_bridge.sh && bash scripts/build_camera_helper.sh --fake
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null   # the seed images, checksum-pinned
.venv-replay/bin/python scripts/camera_hud.py --validate
```

The last command takes about two minutes and prints one report with
`"status": "validated"`.

<a id="on-steam-frame-recorded-video-replay"></a>

## Try it on a Steam Frame

1. Read [device access](docs/on-device.md). It shows how to open a terminal on the
   headset, and how to be sure that a command runs there.
2. Play back a recording you already have, or the test picture if you have none, with
   the [recorded replay guide](docs/guides/replay.md). This is the gentlest first run.

Camera runs, and everything drawn over the wearer's view, are more guarded: an early
test of another camera interface turned the view black while it ran
([E3](docs/evidence/e003.md)). Their [guides](docs/README.md#use-steam-frame) are
procedures, not permission. In this project all of these runs are stopped until the
owner reopens them. Camera runs also need the add-on camera and its maker's SDK. The
SDK's library is not in this repository: you get your own copy from the maker, under
[its terms](third_party/arcturus-camera-sdk/README.md).

<a id="current-account"></a>

## Where the project stands

The [glossary](docs/glossary.md) explains codes such as G8 and E118, and words such as
Frame manager and session.

<!-- BEGIN current-account: generated by scripts/generate_status.py; edit docs/status-data.json -->
This summary was reviewed on 2027-01-01. A result counts as shown on the headset only when a device
report in the [evidence catalog](docs/evidence/README.md#catalog) says so. Cloud tests and CI use stand-ins.

- **Active input:** the left camera of the Arcturus Vision Camera, an add-on for the headset, read through its maker's SDK in runs with a time limit. No picture is saved.
- **Display:** a box and a name for each object on the box panel, a transparent panel fixed in the middle of the view.
- **Last device outcome:** 2027-01-01, [E124](docs/evidence/e124.md), a device report: session 7, six runs of the app, opened from its icon for the first time. Nothing crashed. In the first two, of 100 and 72 seconds, the box pictures went to SteamVR as ordinary Vulkan images, and by the wearer's click old boxes stuck again. In the other four each picture went as a copy. "Snappy was the best", the wearer typed, with "a little bit of flickering of the labels". The app is built to end a run when the kernel reports a display error, and it did so in two of these, after 38 and 20 seconds. What causes the old boxes and the errors is not known. Copies stay the standard.
- **Open acceptance rows on the camera route:** G8, G9 and G10: none is accepted yet. They ask that the camera does not see what the headset shows, that old boxes disappear on time, and that one 60-second run with camera boxes goes well ([what each row asks](docs/live-capture.md#edge-hud-acceptance-gates)). Every software gate is closed.
- **Stopped:** every camera run, and every run that shows something in the headset, since session 7 ended on 2027-01-01 at 17:58:49 UTC. Only the owner reopens them, with a click at the start of the next session, and for that session alone. One exception: in the app opened from its icon the wearer's press on Start approves the run it starts. That app is installed now, and the owner was asked to leave it closed until its next version is there. The click is given in the dialog of the Frame manager, the agent that runs the commands on the headset. Preparation that opens no camera and shows nothing is not stopped, but every pull and build on the headset needs the owner's word.
- **Current approvals and next steps:** the [work order](docs/live-capture.md#current-work-order).
<!-- END current-account -->

<a id="design-and-next-steps"></a>

## Find your way

| You want | Go to |
| --- | --- |
| Every page, by task | [Documentation index](docs/README.md) |
| What happens next | [Current work](docs/live-capture.md) |
| How it is built | [Architecture](docs/architecture.md) |
| What was decided, and what is out of scope | [Scope](docs/poc-scope.md) |
| What a word or a code such as G8 or E118 means | [Glossary](docs/glossary.md) |
| To send a change; questions and small fixes are welcome too | [Contributing](CONTRIBUTING.md) |
| How the project got here | [Project history](docs/history/README.md) |

## License

[MIT](LICENSE). Dependencies keep their [own terms](THIRD_PARTY.md). SightCircuit is
an independent project and is not affiliated with Valve or Arcturus Vision.
