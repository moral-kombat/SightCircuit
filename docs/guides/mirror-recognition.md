# Recognize objects from the SteamVR mirror

The SteamVR mirror is a copy of the picture that SteamVR shows. These steps find it, look at its picture,
recognize objects in it for a few seconds, and save pictures from it to compare the detectors.

It is a diagnostic. The HUD uses the [camera](camera-hud.md), not the mirror. Nothing is shown while a
run lasts; you see the result afterwards.

**This page approves nothing.** A run opens no camera, but it needs someone in the headset, and their
agreement before every capture. What may run is in
[current work](../live-capture.md#diagnostics-that-stay-available).

Before you start:

- Use a terminal on the headset ([device access](../on-device.md)). To find and read the mirror you need
  only Python. Everything else needs `bash scripts/setup_window.sh` once, and again when its packages
  change.
- **Close replay windows, result windows and opened pictures.** Our own output can be in the mirror, and
  the program would then look at itself.

## Check an existing SteamVR mirror

**1. Find it.** This opens no device:

```bash
cd "$HOME/sightcircuit"
python3 scripts/mirror_check.py
```

`status` is `discovery_only` and the exit code 0 even if there is no mirror. So look at
`discovery.status`. If it is `candidates_found`, `discovery.candidates` has the device. On the project's
headset that was `/dev/video99` ([E10](../evidence/e010.md)). Check it every time, because the number can
change.

**2. Read it for ten seconds:**

```bash
python3 scripts/mirror_check.py --capture --seconds 10
```

If there are several candidates, add `--device` with the right one. The command reads at most 10 pictures
a second, changes nothing on the device, and never takes a physical camera instead. Expect
`status: captured`.

**3. Save one picture**, to see what the mirror shows. It is gray and at most 640 × 640 pixels:

```bash
mkdir -p artifacts/mirror-check
python3 scripts/mirror_check.py --capture --seconds 10 \
  --preview artifacts/mirror-check/new-preview.png
xdg-open "file://$HOME/sightcircuit/artifacts/mirror-check/new-preview.png"
```

Take a new name each time; existing files are never replaced. Check that you recognize the room and that
it is the right way up. If the picture does not open, fix the path or the viewer before you capture
again.

**Ask the wearer whether the view and the tracking stayed normal**, during the run and after it. No
report can show that. It cannot say either which camera the picture comes from, or when it was taken.

| Exit code | Meaning |
| --- | --- |
| 0 | It looked for the mirror, or it read pictures and ended cleanly. `status` says which |
| 1 | No mirror, no pictures, an unsupported format, a time-out or another error |
| 2 | Wrong options. Nothing was started |
| 130, 143 | Stopped with Ctrl-C or with SIGTERM |

Keep the report of a failed run. `cleanup_ok: false` means that it did not end cleanly, for example
because the reader had to be killed.

## Run recognition on the saved mirror image

This uses the picture you have saved. It opens no device and shows nothing in the headset:

```bash
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python scripts/replay_window.py \
  artifacts/mirror-check/new-preview.png --max-frames 1 \
  --preview artifacts/mirror-check/scene-detections.png \
  --report artifacts/mirror-check/scene-detections.json
xdg-open "file://$HOME/sightcircuit/artifacts/mirror-check/scene-detections.png"
```

Take new names here too. Expect `status: finished` and `images_saved: true`. The new picture shows the
[replay window](replay.md#open-the-annotated-replay-window) with the boxes.

A result without boxes can be right: `mobilenet-ssd`, the default here, knows only 20 kinds of things.
It does not know a rug, and once called one a sofa ([E15](../evidence/e015.md)). The percentages are
scores, not probabilities. The saved picture is gray, so the detector gets no color either.

## Run bounded recognition from the mirror

1. Check that the mirror is still `/dev/video99` ([above](#check-an-existing-steamvr-mirror)).
2. The wearer looks at something the detector knows, such as a chair, and keeps it in view until the end.
3. Run:

```bash
(
  set -e
  cd "$HOME/sightcircuit"
  mkdir -p artifacts/poc
  sightcircuit_demo_dir="$(mktemp -d "$PWD/artifacts/poc/live-XXXXXX")"
  .venv-replay/bin/python scripts/mirror_recognize.py --capture \
    --device /dev/video99 --seconds 10 --max-fps 5 \
    --preview "$sightcircuit_demo_dir/detections.png"
  xdg-open "file://$sightcircuit_demo_dir/detections.png"
)
```

It loads the detector first and then reads the mirror for ten seconds. Afterwards the last picture opens,
with its boxes. Compare it with the real objects.

**Expect** `status: recognized`, exit code 0, `cleanup_ok: true` and a `frames_processed` above 0.
`display_started` and `overlay_requested` are `false`.

- **`labels_seen` covers the whole run; the picture and `last_result` show only the last frame.** So the
  picture can be empty although `labels_seen` has names.
- If the last frame is older than one second at the end, no picture is saved.
- Ctrl-C stops the run at any time. If it has not finished 15 seconds after the ten, it is ended.
- The exit codes are those of the table above.
- Write down what the wearer says about the view and the tracking, apart from the report.

On the headset this ran at about 5 pictures a second ([E17](../evidence/e017.md)), and the names and the
box matched the objects ([E48](../evidence/e048.md)). It worked again later ([E81](../evidence/e081.md)).
No accuracy has been measured. The [reference](../reference/mirror.md) has all options, limits and
refusals.

## Compare detectors on Frame stills

The recognition commands use `mobilenet-ssd` by default. `yolox-nano`, which the app uses by [the
owner's choice](../poc-scope.md#the-detector), is the candidate to replace it there too. Compare them on
labeled pictures from the headset, not on the outdoor photos that the tests use.

**This work is on hold** until the owner takes it up again.
[The rule](../reference/detection.md#poc-threshold-and-live-budget) asks for at least twenty boxed
pictures of a chair, at several distances and in different light. There are six, and none has a box yet
([E93](../evidence/e093.md)).

**Pictures of a room stay on the headset.** Keep them, their reports and the list in `evaluation/local/`,
which Git ignores. The stages `stills` and `evaluate` of the
[session script](frame-sessions.md#run-a-guided-shell-session) can do the first and the last step below.

### Save a picture and add it to the list

Change `--present` and `--absent` to what is in the scene and what is not, with commas between the names:

```bash
(
  set -e
  cd "$HOME/sightcircuit"
  mkdir -p evaluation/local
  sightcircuit_still="evaluation/local/room-$(date +%Y%m%d-%H%M%S)"
  .venv-replay/bin/python scripts/mirror_recognize.py --capture --device /dev/video99 \
    --seconds 5 --detector yolox-nano --still "$sightcircuit_still.png" > "$sightcircuit_still.json"
  .venv-replay/bin/python scripts/frame_session_manifest.py --manifest evaluation/local/frame.json \
    --id "${sightcircuit_still##*/}" --image "$sightcircuit_still.png" \
    --still-report "$sightcircuit_still.json" --present chair --absent couch
)
```

`--still` saves the last frame without boxes, in the mirror's own size. The second command adds it to the
list `frame.json`, together with its checksum from the report. It refuses a picture that no longer
matches the report.

### Draw the boxes

Run this in a terminal on the headset's desktop:

```bash
.venv-replay/bin/python scripts/annotate_boxes.py evaluation/local --label chair
```

It shows the pictures of that folder one after the other, but not those of folders inside it. For those, name
the inner folder instead. Choose the name of the object at the top and drag a box around it.

| Key or control | What it does |
| --- | --- |
| Right arrow, Space, N or **Next** | Saves, then shows the next picture |
| Left arrow, P or **Previous** | Saves, then shows the previous picture |
| Z, Backspace or **Undo box** | Removes the last box |
| **Boxes complete** | Tick it only if every object that a detector could name has a box. Any other detection then counts as a false alarm |
| **Absent** | Names of things that are not in the picture, with commas between them |

- Closing the window saves too. It writes only the list and never changes a picture.
- Keep the report of each picture beside it, under the same name with `.json`. Without it, an entry that
  has a checksum is not changed.
- A boxed name also counts as present. One that is boxed and listed as absent is refused.

You can also give the corners yourself, in the picture's own pixels: left, top, right, bottom. Put the
picture's name without `.png` in the first line:

```bash
sightcircuit_still="evaluation/local/REPLACE"
.venv-replay/bin/python scripts/frame_session_manifest.py --manifest evaluation/local/frame.json \
  --id "${sightcircuit_still##*/}" --image "$sightcircuit_still.png" \
  --still-report "$sightcircuit_still.json" --present chair --absent couch \
  --object chair:412,300,790,690 --boxes-complete --replace
```

Use one `--object` for each object. A box outside the picture is refused; the report has its size as
`still_width` and `still_height`. `--replace` writes the whole entry anew, so give `--present`,
`--absent` and `--still-report` again. Leave out `--boxes-complete` if not everything is boxed.

### Compare the detectors

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --manifest evaluation/local/frame.json \
  --require-input-digests --report "evaluation/local/report-$(date +%Y%m%d-%H%M%S).json"
```

- `--require-input-digests` refuses an entry without a checksum. The session script's `evaluate` stage
  does not.
- Use COCO names such as `couch`, `tv` and `dining table`. A name that a detector does not know is
  reported apart from a miss.
- Pictures without boxes do not show whether a detector finds the right place.

[Read the report](../reference/detector-evaluation.md#read-the-report) explains the result.

## Check whether the VR panel appears in mirror input

It does ([E18](../evidence/e018.md)), so there is no need to repeat this check. The
[old procedure](../history/mirror-procedures.md#check-whether-the-vr-panel-appears-in-mirror-input) is
history: the test panel that it used has been removed.
