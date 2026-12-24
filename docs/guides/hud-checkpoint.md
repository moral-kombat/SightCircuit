<a id="prepare-a-bounded-hud-calibration-check"></a>

# HUD checkpoint (retired)

**This test is over. The commands that showed something in the headset are refused.**

The HUD checkpoint showed a marker in the headset and looked for it in the SteamVR mirror. It was part of
the mirror route, which ended on 16 November 2026: the live input is now the Arcturus camera. This page
keeps what the test was, the checks that still run with nothing shown, and how to read the scene numbers
of a saved picture.

| Command | State |
| --- | --- |
| `hud_marker_check.py --validate` | Works, and shows nothing |
| `hud_marker_observer.py --analyze-still` | Works, and reads one saved picture |
| `hud_marker_check.py` with `--calibrate` or `--allow-calibration-output` | Refused: `hud_marker_calibration_output_retired` |
| `hud_marker_observer.py` with `--observe-calibration`, `--allow-mirror-observation`, `--allow-calibration-output`, `--device`, `--bridge` or `--record-session-tokens` | Refused: `hud_marker_observation_retired` |

A refused command ends with exit 2 before anything starts. The owner retired these outputs on
29 November 2026 ([scope](../poc-scope.md#retired-outputs-2026-11-29)). No more headset work is
planned here. The code stays until the mirror route's code is
[retired](../live-capture.md#held-and-later).

<a id="next-device-checkpoint"></a>
<a id="before-the-device-run"></a>
<a id="approved-run"></a>

## Bounded edge HUD calibration checkpoint

### What the test was

The display of that time was a strip of names at the edge of the view. The mirror contained that strip
too, so the software had to know exactly where it appeared there. The test put a marker in the strip's
place: a fixed tile of 320 x 128 pixels with a coded tag in each corner. It read the mirror up to five
times a second, for up to 20 seconds. It measured every complete copy of the marker and how far the copy
moved.

A clean run would have ended `observed_unqualified` with exit 2, and would have allowed nothing. The test
could not say which eye it saw, whether a copy was hidden, or when the panel really left the wearer's
view. [HUD qualification](../hud-qualification.md) explains what was still missing.

| Trial | Result |
| --- | --- |
| 24 October 2026 ([E75](../evidence/e075.md)) | The marker's tags could not be read. Afterwards the wearer saw a green view; its cause is still unknown |
| 3 November, twice ([E83](../evidence/e083.md)) | Stopped before any marker was shown: more bright spots in view than the limit of that time |
| 7 November, first counted attempt ([E89](../evidence/e089.md)) | The marker appeared, but its tags could not be read at the mirror's scale |
| Later that night, second and last attempt ([E90](../evidence/e090.md)) | The marker was read once. Then it moved about 45 pixels between two reads while the wearer turned; the limit was 8 |

### Check the marker with nothing shown

The bridge can still draw the marker in its validation mode, which never starts VR. Use a cloud checkout
where [`setup_window.sh`](../development.md#run-the-development-checks) has run, and change the path below if
yours is elsewhere. On the headset every build needs the owner's word, and every run there is pinned to one
build.

1. Build the bridge and write a [checkpoint manifest](../reference/hud-development.md#checkpoint-artifact-manifest):

   ```bash
   cd "$HOME/sightcircuit"
   bash scripts/build_overlay_bridge.sh
   mkdir -p artifacts/hud-calibration
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --write artifacts/hud-calibration/checkpoint-manifest.json
   ```

   Expect `"status": "written"`, `"dirty": false` and an empty `problems` list. The command refuses a
   checkout with uncommitted changes. It never overwrites an older manifest, so move that aside first.

2. Verify the manifest, then run the marker for three seconds:

   ```bash
   cd "$HOME/sightcircuit"
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --verify artifacts/hud-calibration/checkpoint-manifest.json &&
     .venv-replay/bin/python scripts/hud_marker_check.py --validate --seconds 3
   ```

   Expect `"status": "verified"`, then `"status": "completed"`, `"exit_code": 0` and
   `"cleanup_ok": true`. If anything differs from the manifest, the marker does not start.

The tests of this code:

```bash
cd "$HOME/sightcircuit"
QT_QPA_PLATFORM=offscreen .venv-replay/bin/python -m unittest \
  tests.test_hud_marker_check tests.test_hud_marker_observer tests.test_hud_mask \
  tests.test_checkpoint_manifest
```

### The retired command, for the record

The trials of November 2026 ran this command. It is refused now, with `hud_marker_observation_retired`:

```bash
.venv-replay/bin/python scripts/hud_marker_observer.py --observe-calibration \
  --allow-mirror-observation --allow-calibration-output \
  --device /dev/video99 --seconds 20
```

The old procedure around it, with the reason for each option, is at
`git show 4508b5b:docs/guides/hud-checkpoint.md`.

## Reading the result

The two marker commands use these codes. Today only the offline check still runs:

| Exit code and status | Meaning |
| --- | --- |
| `0`, `completed` | The offline check passed |
| `3`, `not_run` | No option was given |
| `1`, `error` or `timed_out` | It did not run, or took too long. For example, the bridge is not built |
| `2`, `observed_unqualified` | A clean run. No trial on the headset got this far |
| `1`, `rejected` | Stopped by a check. `reason` names it ([all reasons](../reference/hud-observation.md#a-marker-run-and-its-reasons)) |
| `1`, `native_failed` or `cleanup_failed` | The bridge or the cleanup failed |
| `130` or `143`, `cancelled` | Stopped by Ctrl-C (130) or SIGTERM (143) |

**A clean report describes our own processes and calls. It never shows that the headset recovered or what
the wearer saw.** That is why the wearer was asked after every run.

## Measure the observer's scene precondition on saved stills

The observer refused a scene with too many bright spots. `--analyze-still` runs the same check on a saved
picture and prints the numbers. It reads files only and opens no camera, mirror, bridge or VR.

**The pictures in `evaluation/local/` are private and stay on the headset.** Run this there, with the
owner's approval: a person does it, or a session the owner has approved for it. `mirror_recognize.py
--still` wrote these pictures.

```bash
(
  set -u
  cd "$HOME/sightcircuit"
  out="artifacts/scene-analysis/$(date -u +%Y%m%dT%H%M%SZ)"
  mkdir -p "$out"
  git rev-parse HEAD > "$out/revision.txt"
  .venv-replay/bin/python -c "import cv2, numpy; print(cv2.__version__, numpy.__version__)" > "$out/versions.txt"
  shopt -s nullglob
  stills=(evaluation/local/*.png)
  [ ${#stills[@]} -gt 0 ] || echo "No PNG stills in evaluation/local/: nothing to analyze"
  for still in "${stills[@]}"; do
    .venv-replay/bin/python scripts/hud_marker_observer.py --analyze-still "$still" \
      > "$out/$(basename "$still" .png).json"
    echo "$still: exit $?"
  done
)
```

- Exit 0 means analysed, even if the scene would be refused. Exit 1 means the file was refused.
- A report holds counts, the file's SHA-256 and its size. It holds no pixels and no path.
- [The O3 rule](../reference/hud-observation.md#the-o3-rule-2026-11-06) explains the numbers.
- `provenance_verified` is always `false`: the command cannot tell where a file came from. A report counts
  as a mirror read only if its `source.sha256`, `source.width` and `source.height` match the still's own
  record. That record is `still_sha256`, `still_width` and `still_height` in the `still-<id>.json` that
  `frame_session.sh` keeps, or the `sha256` in `evaluation/local/frame.json`.
- Other pictures, such as the grey 640 x 360 scene check, are not mirror reads.

Give the reports, `revision.txt` and `versions.txt` to the coordinator as the analysis of a file. They say
nothing about the mirror or the camera at work, and they open no gate.

This ran on the headset once, on 7 November 2026: a saved picture of a chair passed every limit
([E88](../evidence/e088.md)).
