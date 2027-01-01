# Detection and model replacement

The detector finds objects in a picture and names them. This page describes the two detectors, what their
results mean, the project's score threshold and time budget, and how to add another model.

After `bash scripts/setup_window.sh`, you can try it on a test picture. Start `.venv-replay/bin/python`
in the repository root and enter:

```python
import cv2
from sightcircuit.detection import POC_THRESHOLD, annotate, create_detector

picture = cv2.imread(".cache/sightcircuit/assets/dog.jpg")
detector = create_detector("mobilenet-ssd")
result = detector.detect(picture, POC_THRESHOLD)

print(result.labels)          # ['bicycle', 'car', 'dog']
for item in result.detections:
    print(item.label, item.confidence, item.box_xyxy)

print(result.inference_ms)    # time in the model's forward call, in milliseconds
marked = annotate(picture, result)
```

`box_xyxy` is left, top, right and bottom, in pixels of the picture you passed in. `annotate` returns a
copy of the picture with the boxes and names drawn on it.

There are two detectors. Commands choose one with `--detector`. The default is `mobilenet-ssd`, except
in the app (step `LIVE` of `camera_hud`) and in `box_check`: there it is `yolox-nano`.

| | `mobilenet-ssd` | `yolox-nano` |
| --- | --- | --- |
| Names | 20, from Pascal VOC | 80, from COCO |
| Runs on | OpenCV DNN | ONNX Runtime, or OpenCV DNN if that is not installed |
| Input size | Stretched to 300 × 300 | Fitted into 416 × 416 without distortion; the rest, right and bottom, is gray 114 |
| Pixel values | BGR, `(pixel - 127.5) * 0.007843` on all three channels | BGR, unchanged |
| Score | The network's own; it drops everything below 0.25 | Objectness times class probability |
| Overlapping boxes | Removed by the network | Removed within one class, at IoU 0.45 |

Both run on the CPU with two threads. Their files are checked against a pinned SHA-256 before they load.
YOLOX-Nano is the 0.1.1rc0 ONNX export of [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX), whose
source is Apache-2.0. In ONNX Runtime the two threads [sleep between two calls](#how-long-a-call-takes).

- **Neither model knows a rug.** A rug that is called a sofa is a false alarm. It has happened
  ([E15](../evidence/e015.md)).
- **A score is not a probability.** [How often boxes of each score were right](#what-a-score-is-worth)
  was counted on photographs.
- **The names differ.** One model's `sofa` is the other's `couch`. Reports keep each model's own names;
  the evaluation compares COCO names.

## From picture to result

1. A picture from any source becomes BGR and is scaled down until its longer side is at most 960 pixels.
2. The camera commands can cut out a region (`--region`) before that scaling, and turn the result
   (`--rotation`). The left camera's picture lies on its side and needs a turn of 90 degrees
   ([E105](../evidence/e105.md)).
3. The detector does its own resize, runs the model and maps the boxes back to the picture it was given.
   Boxes from a region are then mapped to the whole picture.
4. The [pipeline](pipeline.md#how-frames-move) draws the boxes on a copy. It passes on the frame, the
   detections, the marked copy and the times.

A detector accepts a `uint8` picture that is not empty and has three BGR channels, and a threshold from 0
to 1. It refuses any other.

Four helpers in [`sightcircuit/detection.py`](../../sightcircuit/detection.py) describe a detector by
its name, without loading it: `class_names()`, `model_files()`, `preprocessing()` and `sure_scores()`.
For a loaded one, `describe()` gives the fields a report needs. `require_result()` refuses a malformed
result before it reaches an output.

## POC threshold and live budget

Two constants in `sightcircuit/detection.py` hold the project's numbers, so that no command or module
repeats them:

| Constant | Value | Meaning |
| --- | --- | --- |
| `POC_THRESHOLD` | 0.5 | The lowest score a detection needs |
| `LIVE_INFERENCE_P95_BUDGET_MS` | 200 | In 95 of 100 pictures the model may take this many milliseconds at most: enough for five pictures a second |

- **The threshold** is the default of every command that has `--threshold`, of `Pipeline`, of the smoke
  check and of the mask fill evaluation. The [pinned results](detector-evaluation.md#pinned-seed-counts)
  for the public test pictures were recorded at it.
- **In two programs weaker detections count too.** The app's [gliding
  boxes](box-panel.md#how-the-apps-boxes-move) look at those from 0.2 under the threshold, which keep a
  box up and bring none up. The [box check](../guides/box-check.md) has no `--threshold`. It compares a
  box with a thing from a score of 0.45.
- **The budget** is the owner's, accepted on 7 November 2026. It applies to the 95th percentile of the
  inference time (`pipeline.inference_ms.p95`) in a `mirror_recognize.py` run on the headset.
- The reports of mirror and camera recognition give `inference_p95_budget_ms` and
  `inference_p95_within_budget`. The second is `null` until a frame has been timed.
- **Only a run on the headset measures the budget.** A run in the cloud or with a stand-in is no evidence
  for it.
- To change a value, edit the constant and this table in a reviewed change, not an option of a command.
  `tests/test_detection.py` checks that no default repeats the number.

**The rule for choosing the default detector** (D6) uses both numbers. It asks for chair recall, box by
box at IoU 0.5, on at least twenty stills from the headset with boxes drawn, with the model's time
inside the budget. The default, `DEFAULT_DETECTOR` in the same file, does not change before that unless
the owner says so. For the app they have said so: there it is `yolox-nano`
([scope](../poc-scope.md#the-detector)).

The comparison is on hold. Its rule still speaks of a chair, although the camera tests use a bottle. See
the [decision](../poc-scope.md#the-detector) and
[what is still open](../live-capture.md#decisions-still-needed-from-the-owner).

## Recorded Frame evaluation

The main results from the headset. None of them chooses a default detector.

| Record | Input | Result |
| --- | --- | --- |
| [E61](../evidence/e061.md), [E80](../evidence/e080.md) | One gray still with a TV | Both missed the TV. The best YOLOX score for it was 0.427. The cause is not known |
| [E81](../evidence/e081.md) | Five stills, no boxes drawn | Both found the chair and missed the bottle and the sofa. The owner then chose the chair as the object to find |
| [E93](../evidence/e093.md) | Six stills of a chair, no boxes drawn | `mobilenet-ssd` found the chair in 4, `yolox-nano` in 3 |
| [E99](../evidence/e099.md) | 100 camera frames | `mobilenet-ssd` took 39.3 ms at the 95th percentile |
| [E103](../evidence/e103.md) | 150 camera frames with a bottle | Both found it, almost only in pictures turned by 90 or 270 degrees |

## Recognizers compared in rooms (cloud, 2026-12-24)

In session 2 the owner found "a lot of false detects" ([E119](../evidence/e119.md)). To see how much of
that comes from the recognizer, four of them were compared. This was done in a cloud container on public
photographs, not on pictures from the headset.

**The app uses `yolox-nano` since #212.** The owner chose it for session 3 and clicked "Fewer" for the
wrong names there. The boxes glided for the first time in that session too, and the two sessions' views
were not the same. So it is not known what made the difference ([E120](../evidence/e120.md)). The owner
then made it the app's standard. `--detector mobilenet-ssd` is the way back. For every other command the
default has not changed: by [the rule for choosing it](#poc-threshold-and-live-budget) (D6) that waits
for stills from the headset with boxes drawn on them.

**One look at each photograph:**

| | `mobilenet-ssd` | `yolox-nano` | YOLOX-Tiny | YOLOX-S |
| --- | --- | --- | --- | --- |
| Boxes | 1,103 | 1,733 | 2,102 | 2,367 |
| Boxes with a wrong name | 205 (19 %) | 134 (8 %) | 148 (7 %) | 193 (8 %) |
| … in the 295 pictures with a couch, a TV or a computer's screen | 52 (9 %) | 58 (7 %) | 64 (6 %) | 82 (8 %) |
| … in the other 430 | 153 (31 %) | 76 (8 %) | 84 (8 %) | 111 (9 %) |
| Larger things that got their box, of the 20 kinds of Pascal VOC | 67 % | 62 % | 69 % | 65 % |
| … of all 80 kinds of COCO | 39 % | 57 % | 64 % | 63 % |
| Time of one call here (median) | 28 ms | 17 ms | 42 ms | 165 ms |

**Through the app's [gliding boxes](box-panel.md#how-the-apps-boxes-move),** with a made-up head that
looks around, at 8 results a second. Every sixth of the pictures, six seconds each:

| | `mobilenet-ssd`, drawn as in session 2 | `mobilenet-ssd`, gliding | `yolox-nano`, gliding | YOLOX-Tiny, gliding |
| --- | --- | --- | --- | --- |
| Right names up at a time | 0.89 | 0.89 | 1.43 | 1.76 |
| Wrong names up at a time | 0.29 | 0.30 | 0.16 | 0.17 |
| … in the 55 pictures with a couch or a screen | 0.18 | 0.18 | 0.18 | 0.17 |
| … in the others | 0.39 | 0.40 | 0.14 | 0.16 |
| Wrong names that came, a minute | 28.0 | 6.2 | 3.1 | 3.8 |

What this says:

- **Following things from result to result makes wrong names come less often.** A wrong name that is
  found in most pictures stays up all the same. Against those only another recognizer helps.
- **How much `yolox-nano` helps depends on the room.** With a couch, a TV or a computer's screen in the
  picture, both give about as many wrong names, and `yolox-nano` more right ones: 1.69 at a time against
  1.21. The other pictures are mostly kitchens, bedrooms and bathrooms. There `mobilenet-ssd` names
  things that it has no name for: a microwave is a "tv", a bed a "sofa", an oven a "chair".
- **Of its own 20 kinds `mobilenet-ssd` finds a few more:** 67 % against 62 % here. On the headset it
  found a held bottle in 29 of 150 frames, and `yolox-nano` in 26 ([E103](../evidence/e103.md)).
- **A stricter threshold does less.** At 0.7 `mobilenet-ssd` gives about as few wrong names in one look
  as `yolox-nano` at 0.5 (139 and 134). But with gliding boxes 0.78 right and 0.21 wrong names are then
  up at a time, against 1.43 and 0.16.
- **`yolox-nano` takes less processor time.** With gliding boxes at 8 results a second the app's process
  took 42 % of one core in the container, and 63 % with `mobilenet-ssd`. Drawn as in session 2,
  `mobilenet-ssd` took 58 %, and 38 % at 5 results a second. On the headset one call took 26 ms with
  `yolox-nano` and 34 ms with `mobilenet-ssd` in a check without boxes (medians,
  [E103](../evidence/e103.md)). In the app `yolox-nano` [took longer](#how-long-a-call-takes).

How it was done:

- **The pictures** are the 725 of COCO val2017 that show a home by their own labels: at least one couch,
  bed, TV, laptop, microwave, oven, refrigerator, sink, toilet, keyboard, mouse, remote or toaster, at
  least two kinds of furniture, kitchen, electronic, appliance or indoor things, and nothing of a
  street. COCO calls a TV and a computer's screen both "tv".
- **Each recognizer got** the middle square of the picture at 640 × 640 pixels. Its five best boxes at
  threshold 0.5 counted, as many as the app draws.
- **A name is wrong** when nothing of that name is labelled in the square.
- **A larger thing** fills at least 4 % of the square, with at least half of itself in it. It got its
  box when the two overlap by IoU 0.3 or more.
- **YOLOX-Tiny and YOLOX-S** are the ONNX exports of the release that `yolox-nano` comes from. They are
  not in the repository, and neither are the scripts.

**Limits.** The photographs are sharper and better lit than the headset's camera pictures of a room, and
a program moved the view over them. COCO's labels miss some things, so a few names counted as wrong are
right. The YOLOX models were trained on other pictures labelled by the same rules.

## What a score is worth

A score is not how often a box is right. So that was counted in the cloud, on the 725 photographs of the
comparison above: the eight best boxes of each recognizer in each photograph, by their score. A box is
right when something of its name is labelled where it is (IoU 0.3 or more).

| Score | `yolox-nano`: right | `mobilenet-ssd`: right |
| --- | --- | --- |
| 0.45 to 0.5 | 63 % of 220 | 52 % of 60 |
| 0.5 to 0.6 | 65 % of 341 | 51 % of 108 |
| 0.6 to 0.7 | 78 % of 356 | 59 % of 95 |
| 0.7 to 0.8 | 87 % of 415 | 68 % of 95 |
| 0.8 to 0.9 | 97 % of 540 | 60 % of 131 |
| 0.9 to 0.95 | 98 % of 190 | 80 % of 113 |
| 0.95 and over | all of 10 | 87 % of 588 |

So 0.9 from `yolox-nano` is worth more than 0.95 from `mobilenet-ssd`. Two scores for each were taken
from this table (`sure_scores` in `sightcircuit/detection.py`). From the higher one on the app's box is
sure and cyan, under the lower one it is unsure and white ([the
rules](box-panel.md#sure-and-unsure-boxes)):

| Recognizer | Unsure under | Right from 0.5 to there | Sure from | Right from there on |
| --- | --- | --- | --- | --- |
| `mobilenet-ssd` | 0.8 | 59 % of 298 | 0.95 | 87 % of 588 |
| `yolox-nano` | 0.6 | 65 % of 341 | 0.75 | 95 % of 960 |

**Through the app's gliding boxes,** with the moving view of the comparison above (121 pictures, six
seconds each). There a name must be found more than once, and its score is evened out:

| | `yolox-nano` | `mobilenet-ssd` |
| --- | --- | --- |
| Boxes that are cyan | 59 in 100 | 45 in 100 |
| Wrong names among the cyan ones | 1 in 100 | 11 in 100 |
| Wrong names among the white ones | 18 in 100 | 30 in 100 |
| Of all wrong names, those in white | 91 in 100 | 76 in 100 |
| Of all right names, those in white | 37 in 100 | 49 in 100 |

These too are photographs, not the headset's pictures.

## How long a call takes

The call is the model's own work on one picture. For `yolox-nano` in ONNX Runtime it depends on what the
two threads do while they have nothing to do:

- **Between two calls they sleep** (`session.force_spinning_stop`). By ONNX Runtime's default they would
  wait busily, which at 8 pictures a second costs as much processor time as the calls themselves.
- **Within a call they wait busily,** as ONNX Runtime does by default. From #207 to #211 they slept
  there too, and each call took longer for it: 17.6 ms instead of 13.8 in a cloud container (median, 8
  calls a second), at no less processor time.

**On the headset** a call took 80 ms in session 3, when the threads still slept within it, and 26 ms in
an earlier scan with both recognizers (medians, [E120](../evidence/e120.md),
[E103](../evidence/e103.md)). The sleeping is probably not the whole reason. It does not concern
`mobilenet-ssd`, and yet a whole look at a picture with that one took 70 to 78 ms in session 2
([E119](../evidence/e119.md)), where it had taken 44 to 47 in the camera checks before
([E113](../evidence/e113.md) to [E115](../evidence/e115.md)). Since the threads wait busily again, a
call took 57 and 67 ms in session 4 (medians, [E121](../evidence/e121.md)). The camera service was
another version by then too.

**Started from its icon, the app is faster.** In session 7 a call took 25 to 29 ms, where session 6,
started from a terminal, had 59 to 73 (medians, [E124](../evidence/e124.md)). The likely reason is the
processor cores. A program that the headset's desktop starts may run on cores 3 to 7, one from a
terminal there only on cores 0 to 4, two of them slow. Which cores the app itself had was not read. And
the earlier scan was started from a terminal too, so this may not be the whole reason.

## Candidate models

None of these is installed or measured. Check the license of the exact weights you pick; the license of
their repository does not settle it.

| Candidate | Why consider it | What it needs |
| --- | --- | --- |
| [YOLO11n](https://docs.ultralytics.com/models/yolo11/) | Small, 80 COCO names, an established export | Export away from the headset; AGPL-3.0 or a commercial license |
| [EfficientDet-Lite0](https://ai.google.dev/edge/litert/libraries/task_library/object_detector) | Made for mobile devices, with quantized versions | A LiteRT adapter and an ARM64 runtime; its accuracy measured |
| [Grounding DINO](https://github.com/IDEA-Research/GroundingDINO) or [OWLv2](https://huggingface.co/docs/transformers/model_doc/owlv2) | Finds what a text names, a rug for example | Much more computing; try it offline or on a second computer first |
| A small model trained for our objects | The best way if rugs or certain household objects matter | Labeled color and gray camera pictures, a held-out test set, training away from the headset |

- COCO has no rug or carpet, so another COCO model does not add one.
- A segmentation model adds outlines, not names.
- The CPU is the established way to run a model. An [ncnn Vulkan](https://github.com/Tencent/ncnn)
  adapter is possible later. A model on the GPU may take time from the camera and from SteamVR's
  compositor, so measure the camera alone first.

## Replacement procedure

1. **Agree on what it must find.** Collect labeled pictures from the headset, with the things that were
   confused before, such as rugs. See
   [how to take them](../guides/mirror-recognition.md#compare-detectors-on-frame-stills) and
   [how to label them](detector-evaluation.md#manifest-format). The public seed pictures are outdoor
   photos and only catch regressions.
2. **Write the class** with the same interface as the two above: a constructor that takes the name, and
   `name`, `classes`, `runtime`, `detect`, `prepare_input`, `model_files`, `preprocessing` and
   [`sure_scores`](#what-a-score-is-worth). Register it in `DETECTORS`, and a new runtime in
   `RUNTIME_MODULES`. Pin its files in `scripts/smoke-assets.json`. The evaluator, the smoke check and
   the asset tests need nothing else.
3. **Do the model's own work inside the class:** resize, color order, normalization, decoding, score
   filter and removal of overlapping boxes. Map the boxes back to the picture that came in. A new weight
   file alone is not enough.
4. **Test it:** decoding, class numbers, finite scores, coordinates, empty results and shutdown. Keep
   MobileNet-SSD as the comparison. Add the new detector's counts to `evaluation/seed-expected.json` in a
   reviewed change, so that CI notices a later regression.
5. **Compare on the same pictures, then measure on the headset**, with the owner's approval: start time,
   memory, time per picture, input age, heat and passthrough. Begin at five pictures a second, and drop
   old input instead of queueing it.

Pin the versions of the model and its runtime, and record its names, input format and license. Add a new
runtime only to the environment that needs it. ONNX Runtime is in the window environment for YOLOX.
