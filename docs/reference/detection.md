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

There are two detectors. Commands choose one with `--detector`:

| | `mobilenet-ssd` (default) | `yolox-nano` |
| --- | --- | --- |
| Names | 20, from Pascal VOC | 80, from COCO |
| Runs on | OpenCV DNN | ONNX Runtime, or OpenCV DNN if that is not installed |
| Input size | Stretched to 300 × 300 | Fitted into 416 × 416 without distortion; the rest, right and bottom, is gray 114 |
| Pixel values | BGR, `(pixel - 127.5) * 0.007843` on all three channels | BGR, unchanged |
| Score | The network's own; it drops everything below 0.25 | Objectness times class probability |
| Overlapping boxes | Removed by the network | Removed within one class, at IoU 0.45 |

Both run on the CPU with two threads. Their files are checked against a pinned SHA-256 before they load.
YOLOX-Nano is the 0.1.1rc0 ONNX export of [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX), whose
source is Apache-2.0.

- **Neither model knows a rug.** A rug that is called a sofa is a false alarm. It has happened
  ([E15](../evidence/e015.md)).
- **A score is not a probability**, and it says nothing about accuracy.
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

Three helpers in [`sightcircuit/detection.py`](../../sightcircuit/detection.py) describe a detector by
its name, without loading it: `class_names()`, `model_files()` and `preprocessing()`. For a loaded one,
`describe()` gives the fields a report needs. `require_result()` refuses a malformed result before it
reaches an output.

## POC threshold and live budget

Two constants in `sightcircuit/detection.py` hold the project's numbers, so that no command or module
repeats them:

| Constant | Value | Meaning |
| --- | --- | --- |
| `POC_THRESHOLD` | 0.5 | The lowest score a detection needs |
| `LIVE_INFERENCE_P95_BUDGET_MS` | 200 | The longest time the model may take, in milliseconds: five pictures a second |

- **The threshold** is the default of every command, of `Pipeline`, of the smoke check and of the mask
  fill evaluation. The seed pin was recorded at it.
- **The budget** is the owner's, accepted on 7 November 2026. It applies to the 95th percentile of the
  inference time (`pipeline.inference_ms.p95`) in a `mirror_recognize.py` run on the headset.
- The reports of mirror and camera recognition give `inference_p95_budget_ms` and
  `inference_p95_within_budget`. The second is `null` until a frame has been timed.
- **Only a run on the headset measures the budget.** A run in the cloud or with a stand-in is no evidence
  for it.
- To change a value, edit the constant and this table in a reviewed change, not an option of a command.
  `tests/test_detection.py` checks that no default repeats the number.

**The rule for choosing the default detector** (D6) uses both numbers. It asks for chair recall, box by
box at IoU 0.5, on at least twenty stills from the headset with boxes drawn, with the model's time inside
the budget. The default, `DEFAULT_DETECTOR` in the same file, does not change before that.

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
   `name`, `classes`, `runtime`, `detect`, `prepare_input`, `model_files` and `preprocessing`. Register it
   in `DETECTORS`, and a new runtime in `RUNTIME_MODULES`. Pin its files in `scripts/smoke-assets.json`.
   The evaluator, the smoke check and the asset tests need nothing else.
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
