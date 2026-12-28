# Replay a recording

Play a finished video in a window, with a box and a name on every object that the program recognizes. A
picture works too. This is the easiest way to try SightCircuit: it uses no camera and no SteamVR, and
your file is only read, never changed.

## Before you start

- **On a Linux computer** you need Python 3.12 or 3.14 and the libraries for Qt, the toolkit that draws
  the window. The [prerequisites](../development.md#prerequisites) have the command that installs these libraries.
- **On the headset** you need a terminal on its desktop and a checkout in `~/sightcircuit`. See
  [device access](../on-device.md).
- **If your `python3` is neither 3.12 nor 3.14**, the setup refuses it. Put `SIGHTCIRCUIT_PYTHON=python3.12` in
  front of `bash` in the setup command.

## Try it with the test picture

You need no recording for this. The setup downloads the test picture and the models that recognize
objects. From the repository root:

```bash
bash scripts/setup_window.sh
.venv-replay/bin/python scripts/replay_window.py .cache/sightcircuit/assets/dog.jpg
```

A window shows a dog, a bicycle and a car, each in a green box with its name. Close the window to end.

With your own recording, take the next three steps in order. The last one also works alone. The first two
tell you whether a problem comes from the file.

## Prepare a recording for replay

1. Record a short clip in the Arcturus app, and stop the recording so that the file is complete. On the
   project's headset, [only the owner opens that app](../on-device.md#then-verify-camera-access).
2. Find the file. Headset recordings are expected in `~/Videos/ArcturusVisionCamera`, with names that end
   in `_stereo.mp4`. That comes from [another project's script][recording-folder]; your version of the
   app may do it differently.
3. Look into the file. Put its name in place of `REPLACE_stereo.mp4`:

```bash
python3 scripts/recording_check.py "$HOME/Videos/ArcturusVisionCamera/REPLACE_stereo.mp4"
```

This needs only Python. It lists the video and sound tracks, with their size and length.

**For a headset recording, expect `"status": "unsupported"` with `fragmented_mp4`.** Your file is not
broken. This small tool just cannot follow the way it is built ([E4](../evidence/e004.md)). Go on to the
next step.

`"status": "error"` means that the file could not be read, and `error` says why.

If you leave out the path, this command takes the newest recording in that folder. So do the commands of
the next two steps.

On the headset, you can check the newest recording and list what the headset has in one go. This only
reads:

```bash
cd "$HOME/sightcircuit"
bash scripts/frame_replay_check.sh
```

## Decode one recorded video track

This step tells you whether the pictures in the file can be read. Leave out what does not fit, here and in
the next step:

- **In a checkout that was prepared for a headset session,** leave out `git pull`. It must stay at its
  commit. On the project's headset any other pull
  [needs the owner's word](../on-device.md#obtain-the-repository).
- **On a Linux computer,** leave out the lines with `cd` and `git pull`, and use the path of your own video.

```bash
(
  set -e
  cd "$HOME/sightcircuit"
  git pull --ff-only
  bash scripts/setup_replay.sh
  .venv-replay/bin/python scripts/replay_decode_check.py \
    "$HOME/Videos/ArcturusVisionCamera/REPLACE_stereo.mp4"
)
```

The setup downloads a ready-made decoder into the folder `.venv-replay` of the checkout. It changes
nothing in the system. The check then reads up to three pictures, saves none of them, and ends after 45
seconds at the latest.

**It worked if the report says `"status": "decoded"`.** That is true for these pictures, not for the
whole file or its speed.

- A headset recording has two video tracks. The check reads the first; add `--video-stream 1` for the
  second. The number does not say which one is left or right.
- If the setup does not accept the existing `.venv-replay`, move that folder aside and run it again.
- If `venv` is missing on Debian or Ubuntu, install the package `python3-venv`. On the headset, keep the
  message and ask the [coordinator](../glossary.md#people-and-sessions) before you try another way.

## Open the annotated replay window

On the headset, run this in a terminal on its desktop:

```bash
(
  set -e
  cd "$HOME/sightcircuit"
  git pull --ff-only
  bash scripts/setup_window.sh
  .venv-replay/bin/python scripts/replay_window.py \
    "$HOME/Videos/ArcturusVisionCamera/REPLACE_stereo.mp4"
)
```

**What you see:**

- Your recording, with a green box, a name and a score in percent for each object.
- Below it, the names once more. "No objects above threshold" is a normal result: the standard model
  knows only 20 kinds of things, such as person, chair and bottle.
- **Pause**, **Replay** to start again, and **Loop**, which is on at first.

A headset recording plays in slow motion, because every picture is processed. Add `--realtime` to keep
its speed; some pictures are then left out.

**Close the window to end.** The terminal then shows a report with `"status": "closed"` and all names
that were seen. No picture is saved.

### Change what it does

Add these at the end of the last command:

| Option | What it does |
| --- | --- |
| `--realtime` | Keeps the recording's speed |
| `--detector yolox-nano` | Uses the other model, which knows 80 kinds of things |
| `--threshold 0.3` | Also shows results it is less sure of. The normal value is 0.5 |
| `--max-fps 20` | Processes up to 20 pictures a second. The normal value is 10 |
| `--preview view.png` | Saves the window's last picture as a new file |
| `--report report.json` | Saves the report as a new file |

The [reference](../reference/replay.md#annotated-replay-window) has all options and explains the report.

### If the window does not open

| Message | What to do |
| --- | --- |
| `No display session found` | The terminal has no desktop, for example over SSH. Use one on the desktop |
| `Window dependencies unavailable` | Run `bash scripts/setup_window.sh` |
| `Qt X11 libraries are missing` | See below the table |
| `Output already exists` | Choose a new name for `--preview` or `--report` |
| `replay_window_overlay_retired` | Leave out `--overlay`. It showed the replay in the headset's view and is [retired](../vr-overlay.md) |

**If Qt libraries are missing on the headset,** report the message before you change any system package.

**On a Linux computer** with Debian or Ubuntu, install them:

```bash
sudo apt-get install -y libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
  libxcb-render-util0 libxcb-util1 libxcb-xkb1 libxkbcommon-x11-0
```

## How well it works

On the headset, the window and its controls worked ([E6](../evidence/e006.md)). One replay showed the
names over 576 pictures ([E47](../evidence/e047.md)). With `--realtime`, 8.4 pictures a second were
processed ([E81](../evidence/e081.md)).

How often the names are right has not been measured. Once a rug was called a sofa
([E15](../evidence/e015.md)).

[recording-folder]: https://github.com/thunderheronight/splat-workshop/blob/a4ef32f28aab0b8372c09a8c221ef0f59bfeff4a/scripts/splat.sh#L35
