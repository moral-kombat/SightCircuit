# Detector evaluation reference

How to compare the detectors on labeled pictures and read the result. This page has the command, the
format of the list of pictures, the report's fields and the pinned result that CI checks.

To take such pictures on the headset, follow the
[mirror guide](../guides/mirror-recognition.md#compare-detectors-on-frame-stills). For the setup, see
[development](../development.md).

## Detector evaluation

`scripts/evaluate_detectors.py` runs each detector on the same pictures. It prepares them as the
application does, with a longer side of at most 960 pixels. Then it compares the results with a manifest,
a file that says what is in each picture.

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch --expect evaluation/seed-expected.json
.venv-replay/bin/python scripts/evaluate_detectors.py --manifest evaluation/local/frame.json \
  --detector yolox-nano --threshold 0.5 --report /tmp/evaluation.json
```

The first command, which CI runs too, downloads six outdoor photos into `.cache/sightcircuit/evaluation/`
and uses the manifest `evaluation/seed.json`. The second scores your own pictures.

**The seed photos check the wiring:** model input, names and gross mix-ups. They say nothing about
pictures from the headset, and they do not choose a detector.

| Option | Meaning |
| --- | --- |
| `--manifest FILE` | The list of pictures. Repeatable; default `evaluation/seed.json` |
| `--detector NAME` | One [detector](detection.md). Repeatable; default all |
| `--threshold N` | The lowest score that counts, above 0 and at most 1; default 0.5 |
| `--iou N` | The overlap at which a box matches, above 0 and at most 1; default 0.5 |
| `--fetch` | Download the missing pictures that the manifest pins |
| `--report FILE` | Also save the JSON report, as a new file |
| `--require-input-digests` | Refuse a picture whose entry has no SHA-256 |
| `--expect PIN` | Fail if the result is worse than a [pinned one](#pinned-seed-counts) |
| `--audit-preprocessing`, `--audit-variant NAME` | [Look at the detector's input](#audit-the-preprocessing) |

The JSON report goes to standard output. One line for each detector and a table with a row for each name
go to standard error. Each detector first makes one run that is not timed.

Exit code 0 means evaluated and no worse than the pin. 1 means an error or a worse result. 2 means wrong
options.

### Manifest format

A manifest is a JSON file with `"schema_version": 1` and a list `images`. One entry:

```json
{
  "id": "chair-near",
  "path": "chair-near.png",
  "present": ["chair", ["tv", "laptop"]],
  "absent": ["dog"],
  "objects": [{"label": "chair", "box_xyxy": [412, 300, 900, 980], "confusable": ["couch"]}],
  "boxes_complete": false
}
```

| Field | Meaning |
| --- | --- |
| `id` | A name that is unique in the file |
| `path` | The picture, relative to the manifest |
| `file`, `url`, `sha256` | Instead of `path`: a picture to download |
| `sha256` | The picture's checksum. Optional beside `path`, but always checked when it is there |
| `present` | Names that must be found. A list inside the list accepts any one of its names |
| `absent` | Names that must not be reported |
| `objects` | Optional boxes, in the picture's own pixels, matched at `--iou`. A detection with a `confusable` name that overlaps the box by 0.3 or more is a confusion |
| `boxes_complete` | `true` only if every object that a detector could name has a box. Only then are false alarms and precision counted |

- Use COCO names such as `couch` and `tv`. The evaluation translates the detectors' own names into them.
- A name may stand only once in `present` and once in `absent`. `sofa` and `couch` are one name here.
- A name that a detector does not know counts as unsupported, not as missed.
- `scripts/frame_session_manifest.py` and the box window `scripts/annotate_boxes.py` write entries for
  you. An entry made with the capture's report also gets `sha256` from it, and a `capture` block that the
  evaluation ignores.
- Keep private pictures in `evaluation/local/`. Git ignores that folder.

### Read the report

For each detector the report (`schema_version: 6`) has `totals`, the printed table as `labels`, and a
list `images`. In `totals`:

| Field | Meaning |
| --- | --- |
| `present_hits`, `present_misses` | Expected names that were found, or missed |
| `absent_clean`, `absent_violations` | Absent names that were not reported, or were |
| `confusions` | Objects reported under a confusable name |
| `box_recall` | The share of the drawn boxes that were found |
| `box_recall_by_label` | The same for each name: `true_positives`, `false_negatives`, `box_recall` |
| `false_positives`, `box_precision` | Reported boxes that match no drawn one, and the share that does. Only from pictures with `boxes_complete` |
| `annotation_coverage` | How many checks and boxes the manifest had |
| `mean_inference_ms`, `maximum_inference_ms` | The model's time for a picture |
| `mean_processing_ms` | The whole time for a picture, with scaling and decoding of the boxes |

In `images`, for each picture:

| Field | Meaning |
| --- | --- |
| `label_outcomes`, `box_outcomes` | What happened to each expected name and box |
| `best_below_threshold` | For each name, the best score that stayed under the threshold |
| `input_path` | The file name only, so a report from the headset holds no path of the device |
| `input_sha256` | The checksum of the file that was read |
| `input_digest_provenance` | `manifest_verified`, or `computed_only`, which does not prove that it is the original picture |
| `input_path_resolution` | `recorded`, `beside_manifest` ([see below](#repeat-a-recorded-run)) or `download` |

- **The rule for the default detector** reads `box_recall_by_label.chair`. No picture from the headset
  has a box yet ([E93](../evidence/e093.md)), so it has not been measured. See
  [the rule](detection.md#poc-threshold-and-live-budget).
- **A manifest with `present` alone** measures neither false alarms nor where the boxes are.
- **`best_below_threshold`** comes from an extra call at 0.05 that is never counted or timed.
  MobileNet-SSD keeps nothing below 0.25, so its `null` means "below 0.25". In the printed table,
  `best miss` is the highest such score where a name was missed. `best clean` is the highest where an
  absent name stayed clean.
- **Which code ran.** The report has the Git revision, the versions, and the checksums of the manifest,
  the models, the runtimes and the source files. If `working_tree_dirty` is `true`, the commit does not
  identify the code. Then keep your uncommitted change too; the report holds only its checksum.
- **A manifest's own path** is recorded as you typed it, so type a relative one.

### Audit the preprocessing

Use this when a detector misses something and you want to know what it was given. `--audit-preprocessing`
adds checksums, value ranges and geometry for each step, and no pixels. Each `--audit-variant` repeats
the run with one thing changed. Use only pictures you are allowed to use.

```bash
.venv-replay/bin/python scripts/evaluate_detectors.py --manifest evaluation/local/frame.json \
  --threshold 0.5 --require-input-digests --audit-preprocessing --audit-variant swap-rb \
  --audit-variant gray-replicated --audit-variant native-size --audit-variant mirror-preview \
  --report /tmp/frame-audit.json
```

| Variant | What changes |
| --- | --- |
| `swap-rb` | Red and blue are swapped |
| `gray-replicated` | The picture becomes gray, in all three channels |
| `native-size` | The 960-pixel limit is left out |
| `mirror-preview` | The picture becomes the small gray preview of `mirror_check`, at most 640 pixels |

It has been used on the headset once, on a gray still whose TV both detectors had missed
([E61](../evidence/e061.md), [E80](../evidence/e080.md)). They missed it again. That still is already
gray and small, so every variant gave the same input. The cause is not known.

### Repeat a recorded run

`scripts/frame_session_manifest.py` names each picture relative to the manifest, so the folder can be moved
as a whole. If an entry has a path that no longer exists, the evaluator takes the file of the same name
beside the manifest. It says so on standard error and records `beside_manifest`. If the entry has a
checksum, that still decides whether it is the right picture. Without one, nothing checks it.

The headset has such a case: its checkout was renamed after E80 ([E86](../evidence/e086.md)). To repeat
[E80](../evidence/e080.md):

1. Run its recorded command unchanged in the present checkout, with `--require-input-digests` and a new
   `--report` path. Move nothing and edit nothing.
2. In the new report, `input_path_resolution` is `beside_manifest`, or `recorded` if the manifest was
   rewritten since. `input_digest_provenance` is `manifest_verified`, and `input_sha256` is the one in
   E80's report.

**This is a run on the headset. It needs its own approval, and it has not been done.**

### Pinned seed counts

[`evaluation/seed-expected.json`](../../evaluation/seed-expected.json) holds the counts from
[E73](../evidence/e073.md):

| Detector | Names found | False alarms |
| --- | --- | --- |
| `mobilenet-ssd` | 7 of 9 | 2 |
| `yolox-nano` | 12 of 12 | 0 |

The detectors know different names, so this does not compare them. With `--expect`, the evaluator:

- **refuses to start** if the manifest's checksum, the threshold or the IoU differ from the pin's, or if
  there is more than one manifest;
- **fails** if a pinned detector was not run, finds fewer names, has more false alarms or confusions, or
  makes a different number of checks. A change to a detector's list of names causes the last;
- **passes a better result** and lists it. Then update the pin, in a reviewed change that explains the
  new counts. A detector without a pin is listed too.

The verdict is on standard error and in the report's `expectation` block. The pin holds counts, not
scores, so small differences between processors do not move it. The closest case was a score of 0.437
against the threshold of 0.5.

CI runs this check on its own machines before the tests. `tests/test_seed_pin.py` proves that two swapped
names fail it. `tests/test_observer_scene_seed.py` uses the same six photos.

### Tests that need downloaded assets

Some tests need the models, `dog.jpg` or the seed photos. If one is missing, the test skips. The skip
line names the file and the command that fetches it: `bash scripts/setup_window.sh`, or
`scripts/evaluate_detectors.py --fetch` for the seed photos. `tests/asset_gate.py` holds this rule.

A file with the wrong contents fails the test. In CI a missing file is a failure too, because
`scripts/run_tests_no_skips.py` runs these tests there.
